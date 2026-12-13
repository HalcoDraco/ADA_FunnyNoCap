"""Small CPU checks for grouping and evaluation; no neural models or downloads."""

import numpy as np
import pandas as pd
import pytest
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score

from src.models import project_analysis as analysis


def test_missing_bundle_requires_explicit_opt_in(tmp_path):
    with pytest.raises(FileNotFoundError, match="ensure_features"):
        analysis.load_data(tmp_path / "missing")


def test_calibration_ignores_ratings():
    df = pd.DataFrame(dict(cartoon=np.repeat([1, 2], 1200),
        nearest_similarity=np.linspace(.2, .99, 2400), z=np.arange(2400)))
    first = analysis.calibration(df)
    df.z = -df.z
    pd.testing.assert_frame_equal(first, analysis.calibration(df))
    assert first.loc["Primary", "distance"] == pytest.approx(1-first.loc["Primary", "similarity"])
    assert first.loc["Broad", "distance"] > first.loc["Strict", "distance"]


def test_pooled_precision_recall_uses_estimated_counts():
    result = pd.DataFrame(dict(precision=[1., .5], n_tagged=[1, 9], fn_estimate=[9., 0.]))
    precision, recall = analysis.pooled_precision_recall(result)
    assert precision == pytest.approx(5.5 / 10)
    assert recall == pytest.approx(5.5 / 14.5)


def test_saved_hierarchy_matches_original_average_linkage(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "BUNDLE", tmp_path / "bundle")
    monkeypatch.setattr(analysis, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(analysis, "_key", lambda manifest, tag: "toy")
    frames = []
    for c in [1, 2]:
        x = np.random.default_rng(c).normal(size=(30, 8))
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        path = analysis.BUNDLE / f"results/minilm/{c}"
        path.mkdir(parents=True)
        np.save(path / "text.npy", x)
        frames.append(pd.DataFrame(dict(cartoon=c, caption_id=[f"{c}:{i}" for i in range(30)])))
    df = pd.concat(frames, ignore_index=True)
    cuts = pd.DataFrame(dict(distance=[.6]), index=["Primary"])
    out = analysis.families(df, {}, cuts)
    for c in [1, 2]:
        x = np.load(analysis.BUNDLE / f"results/minilm/{c}/text.npy")
        expected = AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average", distance_threshold=.6).fit_predict(x)
        assert adjusted_rand_score(expected, out.loc[out.cartoon == c, "cluster"]) == 1
    assert set(out.loc[out.cartoon == 1, "cluster"]).isdisjoint(out.loc[out.cartoon == 2, "cluster"])
    pd.testing.assert_frame_equal(out, analysis.families(df, {}, cuts))


def test_neighbours_exclude_self_and_keep_lexical_baseline(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "BUNDLE", tmp_path / "bundle")
    monkeypatch.setattr(analysis, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(analysis, "_key", lambda manifest, tag: "toy")
    path = analysis.BUNDLE / "results/minilm/1"
    path.mkdir(parents=True)
    x = np.eye(15)
    x[1] = x[0]
    np.save(path / "text.npy", x)
    df = pd.DataFrame(dict(cartoon=1, caption_id=[str(i) for i in range(15)],
        caption=["Same joke", "Same joke"]+[f"Different captionnumber{i}" for i in range(13)]))
    result, pairs = analysis.geometry(df, {})
    assert result.loc[0, "density"] == pytest.approx(.1)
    assert result.loc[0, "nearest_row"] == 1
    assert result.loc[0, "nearest_similarity"] == pytest.approx(1)
    assert result.loc[0, "nearest_tfidf_similarity"] == pytest.approx(1)
    assert np.isfinite(result[["density", "tfidf_density"]]).all().all()
    pd.testing.assert_frame_equal(result, analysis.geometry(df, {})[0])


def test_prediction_detects_transferable_lm_signal(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "CACHE", tmp_path)
    monkeypatch.setattr(analysis, "_key", lambda manifest, tag: "toy")
    rng = np.random.default_rng(42)
    df = pd.DataFrame(rng.normal(size=(320, len(analysis.FEATURES))), columns=analysis.FEATURES)
    df["cartoon"] = np.repeat(np.arange(4), 80)
    df["cluster"] = np.repeat(np.arange(80), 4)
    df["caption"] = [f"same funny caption joke number {i%8}" for i in range(len(df))]
    df["caption_id"] = [str(i) for i in range(len(df))]
    df["z"], df["se_z"] = df.surprisal, .1
    scores = analysis.prediction(df, {})
    assert scores.query("model == 'Style + LM' and subset == 'All pairs'").accuracy.mean() > .9
    assert scores.query("model == 'TF-IDF' and subset == 'All pairs'").accuracy.mean() < .65
    counts = scores.query("subset == 'All pairs'").groupby("cartoon").pairs.nunique()
    assert counts.eq(1).all()


def test_surface_cache_repairs_only_unicode_whitespace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(analysis, "CACHE", tmp_path / "cache")
    path = tmp_path / "data/interim/wording/ch2_base.parquet"
    path.parent.mkdir(parents=True)
    columns = [f for f in analysis.STYLE_FEATURES if f != "log_words"]
    old = pd.DataFrame(dict(caption_id=["1:0", "1:1"], caption=["First caption", "Other caption"]))
    old[columns] = 1.
    old.to_parquet(path)
    new = old[["caption_id", "caption"]].copy()
    new.loc[1, "caption"] = "Other\u00a0caption"
    new["n_words"] = 2
    seen = []
    def recompute(texts):
        seen.extend(texts)
        return pd.DataFrame({c: [2.] * len(texts) for c in ["n_words", *columns] if c != "names"})
    monkeypatch.setattr(analysis, "surface_features", recompute)
    monkeypatch.setattr(analysis, "proper_name_count", lambda texts: np.ones(len(texts))*2)
    result = analysis.add_surface_features(new)
    assert seen == ["Other\u00a0caption"]
    assert result.names.tolist() == [1., 2.]
    analysis.add_surface_features(new)
    assert len(seen) == 1


def test_density_checks_distinguish_length_from_neighbour_association(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "CACHE", tmp_path)
    monkeypatch.setattr(analysis, "_key", lambda manifest, tag: "toy")
    rng = np.random.default_rng(3)
    length = rng.uniform(1, 50, 3000)
    df = pd.DataFrame(dict(cartoon=np.repeat([1, 2, 3], 1000), caption_id=np.arange(3000),
        caption="Caption", n_words=length, z=length+rng.normal(size=3000),
        density=length+rng.normal(size=3000), tfidf_density=length+rng.normal(size=3000)))
    monkeypatch.setattr(analysis, "geometry", lambda values, manifest, k: (df, None))
    out = analysis.density_checks(df, {})
    assert set(out.neighbours) == {5, 10, 20}
    assert out.rho.mean() > .98
    assert abs(out.length_adjusted.mean()) < .15
    pd.testing.assert_frame_equal(out, analysis.density_checks(df, {}))


def test_block_cosine_distances_match_scipy_across_block_edges():
    from scipy.spatial.distance import pdist
    x = np.random.default_rng(42).normal(size=(27, 16)).astype("float16")
    actual = analysis.cosine_distances(x, block=5)
    np.testing.assert_allclose(actual, pdist(x.astype("float64"), metric="cosine"), atol=2e-15, rtol=0)


def test_grouped_prediction_keeps_repeated_images_in_one_test_fold(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "CACHE", tmp_path)
    monkeypatch.setattr(analysis, "_key", lambda manifest, tag: "grouped-toy")
    rng = np.random.default_rng(42)
    df = pd.DataFrame(rng.normal(size=(240, len(analysis.FEATURES))), columns=analysis.FEATURES)
    df["cartoon"] = np.repeat(np.arange(4), 60)
    df["drawing_group"] = df.cartoon.replace({1: 0})
    df["cluster"] = np.repeat(np.arange(60), 4)
    df["caption"] = [f"same caption joke number {i%8}" for i in range(len(df))]
    df["caption_id"] = df.index.astype(str)
    df["z"], df["se_z"] = df.surprisal, .1
    original = analysis.feature_design
    checked = []
    def design(frame, columns):
        transform = original(frame, columns)
        def run(train):
            assert set(frame.loc[train, "drawing_group"]).isdisjoint(frame.loc[~train, "drawing_group"])
            checked.append(True)
            return transform(train)
        return run
    monkeypatch.setattr(analysis, "feature_design", design)
    result = analysis.prediction(df, {}, folds=2)
    folds = result.groupby("cartoon").fold.first()
    assert folds[0] == folds[1]
    assert result.groupby("cartoon").fold.nunique().eq(1).all()
    assert len(checked) == 4


def test_surface_cache_computes_missing_rows_without_losing_known_rows(tmp_path, monkeypatch):
    columns = [c for c in analysis.STYLE_FEATURES if c != "log_words"]
    cached = pd.DataFrame({"caption_id": ["1:0"], "caption": ["Existing caption"]})
    cached[columns] = 1.
    seed = tmp_path / "seed.parquet"
    cached.to_parquet(seed)
    frame = pd.DataFrame({"caption_id": ["1:0", "1:1"], "caption": ["Existing caption", "New caption"], "n_words": 2})
    seen = []
    def features(texts):
        seen.extend(texts)
        return pd.DataFrame({c: [2.] * len(texts) for c in ["n_words", *columns] if c != "names"})
    monkeypatch.setattr(analysis, "surface_features", features)
    monkeypatch.setattr(analysis, "proper_name_count", lambda texts: np.ones(len(texts)) * 2)
    result = analysis.add_surface_features(frame, cache_path=tmp_path/"pool.parquet", seed_cache=seed)
    assert seen == ["New caption"]
    assert result.names.tolist() == [1., 2.]
