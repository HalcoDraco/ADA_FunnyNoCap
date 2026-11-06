"""Small CPU checks for grouping and evaluation; no neural models or downloads."""

import numpy as np
import pandas as pd
import pytest
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score

from src.models import project_analysis as analysis


def test_missing_bundle_requires_explicit_opt_in(tmp_path):
    with pytest.raises(FileNotFoundError, match="BUILD_MISSING_FEATURES"):
        analysis.load_data(False, tmp_path / "missing")


def test_calibration_ignores_ratings():
    df = pd.DataFrame(dict(cartoon=np.repeat([1, 2], 1200),
        nearest_similarity=np.linspace(.2, .99, 2400), z=np.arange(2400)))
    first = analysis.calibration(df)
    df.z = -df.z
    pd.testing.assert_frame_equal(first, analysis.calibration(df))
    assert first.loc["Primary", "distance"] == pytest.approx(1-first.loc["Primary", "similarity"])
    assert first.loc["Broad", "distance"] > first.loc["Strict", "distance"]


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


def test_complete_bundle_does_not_run_models_when_opted_in(tmp_path, monkeypatch):
    import json
    from src.models import gpu_preparation as prep
    inputs = pd.DataFrame(dict(caption_id=["1:0", "1:1"], cartoon=1, file="1", source_row=[0, 1],
        caption=["First", "Second"], score=[1.2, 1.8], se=.1))
    inputs.to_parquet(tmp_path/"inputs.parquet")
    (tmp_path/"manifest.json").write_text(json.dumps({"parts":[{"cartoon":1,"rows":2,"captions":"inputs.parquet"}]}))
    for stage in ["clip", "lm"]:
        folder=tmp_path/f"results/{stage}/1";folder.mkdir(parents=True)
        features=inputs[["caption_id","cartoon","file","source_row"]].copy()
        features[stage+"_value"]=0.
        features.to_parquet(folder/"features.parquet")
    monkeypatch.setattr(prep,"status",lambda _:pd.DataFrame({"minilm":[True],"clip":[True],"lm":[True]}))
    def must_not_run(*args,**kwargs):
        raise AssertionError("A complete bundle must not execute model workers")
    monkeypatch.setattr(prep,"run_stage",must_not_run)
    data, _=analysis.load_data(True,tmp_path)
    assert data.caption_id.tolist()==["1:0","1:1"]


def test_rebuild_checks_descriptions_before_model_workers(tmp_path, monkeypatch):
    import json
    from src.models import gpu_preparation as prep
    pd.DataFrame({"description":[None]}).to_parquet(tmp_path/"inputs.parquet")
    (tmp_path/"manifest.json").write_text(json.dumps({"parts":[{"cartoon":1,"captions":"inputs.parquet"}]}))
    monkeypatch.setattr(prep,"status",lambda _:pd.DataFrame({"minilm":[False],"clip":[False],"lm":[False]}))
    def must_not_run(*args,**kwargs):
        raise AssertionError("Missing descriptions must be caught before model inference")
    monkeypatch.setattr(prep,"run_stage",must_not_run)
    with pytest.raises(ValueError,match="human scene descriptions"):
        analysis.load_data(True,tmp_path)
