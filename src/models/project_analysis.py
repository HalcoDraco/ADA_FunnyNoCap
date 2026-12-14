"""CPU analysis of the saved caption features. No neural models load by default."""

import hashlib
import json
from pathlib import Path
from time import monotonic

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import t
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from statsmodels.stats.multitest import multipletests
from threadpoolctl import threadpool_limits

from src.models.wording import (FEATURES, feature_design, same_joke_pairs,
                               surface_features, proper_name_count, within_cluster_ols)
from src.utils.stats import binned_means, icc_oneway, partial_spearman

BUNDLE = Path("data/interim/corpus_bundle")
CACHE = Path("data/interim/project_p3")
LM_FEATURES = ["surprisal", "end_surprisal", "scene_fit"]
STYLE_FEATURES = [f for f in FEATURES if f not in LM_FEATURES]


def load_data(bundle=None, cartoons=None, lean=False):
    """Load saved features only; downloading and inference are handled before this step."""
    bundle = Path(bundle) if bundle is not None else BUNDLE
    if not (bundle / "manifest.json").exists():
        raise FileNotFoundError("Missing features. Use expanded_analysis.ensure_features first; see docs/reproduction.md.")
    manifest = json.loads((bundle / "manifest.json").read_text())
    frames = [load_pool(part, bundle, lean) for part in manifest["parts"]
              if cartoons is None or part["cartoon"] in cartoons]
    df = pd.concat(frames, ignore_index=True)
    if not df.caption_id.is_unique:
        raise ValueError("Caption IDs must be unique across the bundle.")
    df["se_z"] = df.se / df.groupby("cartoon").score.transform("std")
    return df, manifest


def load_pool(part, bundle=None, lean=True):
    """Load one pool's saved features with exact source-row joins."""
    bundle = Path(bundle) if bundle is not None else BUNDLE
    from src.data.eda import label_cohorts
    frame = label_cohorts(pd.read_parquet(bundle / part["captions"]))
    if lean:
        keep = ["caption_id", "cartoon", "official", "file", "source_row", "caption", "votes", "score",
                "se", "z", "n_words", "cohort", "description", "description_source", "image_link_checked", "shared_image"]
        frame = frame[[c for c in keep if c in frame]]
        for column in ["caption_id", "caption", "description"]:
            if column in frame:
                frame[column] = frame[column].astype("string[pyarrow]")
    for stage in ["clip", "lm"]:
        features = pd.read_parquet(bundle / "results" / stage / str(part["cartoon"]) / "features.parquet")
        frame = frame.merge(features, on=["caption_id", "cartoon", "file", "source_row"],
                            validate="one_to_one", sort=False)
    assert len(frame) == part["rows"] and frame.caption_id.is_unique
    frame["se_z"] = frame.se / frame.score.std()
    return frame


def _key(manifest, tag):
    model = json.loads((BUNDLE / "results/minilm" / str(manifest["parts"][0]["cartoon"]) / "complete.json").read_text())["model"]
    signature = json.dumps([manifest, model, tag], sort_keys=True).encode()
    return hashlib.sha256(signature).hexdigest()[:12]


def geometry(df, manifest, k=10):
    """Blockwise FP32 cosine neighbours; save 5/10/20 scores in one pass per pool."""
    from scipy.sparse import load_npz
    maximum = max(20, k)
    folder = CACHE / ("geometry_" + _key(manifest, f"blocks-v3-top{maximum}-fp32"))
    folder.mkdir(parents=True, exist_ok=True)
    frames, pairs = [], []
    with threadpool_limits(limits=2):
        for c, g in df.groupby("cartoon", sort=False):
            start = monotonic()
            path, pair_path = folder / f"{c}.parquet", folder / f"{c}_pairs.parquet"
            if not path.exists():
                x = np.load(BUNDLE / f"results/minilm/{c}/text.npy").astype("float32")
                if len(x) != len(g):
                    raise ValueError("Embedding/input row mismatch")
                x = x / np.linalg.norm(x, axis=1, keepdims=True)
                lexical_path = BUNDLE / f"results/tfidf/{c}/matrix.npz"
                tfidf = load_npz(lexical_path) if lexical_path.exists() else TfidfVectorizer(
                    ngram_range=(1, 2), sublinear_tf=True).fit_transform(g.caption)
                if tfidf.shape[0] != len(g):
                    raise ValueError("TF-IDF/input row mismatch")
                counts = sorted({5, 10, 20, k})
                near, lexical = {n: [] for n in counts}, {n: [] for n in counts}
                nearest, lexical_nearest = [], []
                for a in range(0, len(g), 256):
                    b = min(a + 256, len(g))
                    sim = x[a:b] @ x.T
                    sim[np.arange(b-a), np.arange(a, b)] = -np.inf
                    nearest.extend(sim.argmax(axis=1))
                    top = min(maximum, len(g)-1)
                    best = np.sort(np.partition(sim, -top, axis=1)[:, -top:], axis=1)[:, ::-1]
                    for n in counts:
                        near[n].extend(best[:, :min(n, top)].mean(axis=1))
                    sim = (tfidf[a:b] @ tfidf.T).toarray().astype("float32")
                    sim[np.arange(b-a), np.arange(a, b)] = -np.inf
                    lexical_nearest.extend(sim.max(axis=1))
                    best = np.sort(np.partition(sim, -top, axis=1)[:, -top:], axis=1)[:, ::-1]
                    for n in counts:
                        lexical[n].extend(best[:, :min(n, top)].mean(axis=1))
                nearest = np.asarray(nearest)
                f = g[["caption_id"]].copy()
                for n in counts:
                    f[f"density_{n}"], f[f"tfidf_density_{n}"] = near[n], lexical[n]
                f["nearest_row"] = nearest
                f["nearest_similarity"] = np.einsum("ij,ij->i", x, x[nearest])
                f["nearest_tfidf_similarity"] = lexical_nearest
                f.to_parquet(path, index=False)
                rng = np.random.default_rng(42 + int(c))
                a = rng.integers(len(g), size=1500)
                b = (a + rng.integers(1, len(g), size=len(a))) % len(g)
                pd.DataFrame(dict(cartoon=c, minilm=np.einsum("ij,ij->i", x[a], x[b]),
                    tfidf=np.asarray(tfidf[a].multiply(tfidf[b]).sum(axis=1)).ravel())).to_parquet(pair_path, index=False)
                print(f"Neighbours {c}: {len(g):,} captions, {monotonic()-start:.1f}s", flush=True)
            frames.append(pd.read_parquet(path))
            pairs.append(pd.read_parquet(pair_path))
    out = df.merge(pd.concat(frames), on="caption_id", validate="one_to_one", sort=False)
    out["density"], out["tfidf_density"] = out[f"density_{k}"], out[f"tfidf_density_{k}"]
    return out, pd.concat(pairs, ignore_index=True)


# Display names of the three cuts, matching family_counts and the notebook text.
CUT_LABELS = {"Broad": "Broader", "Primary": "Main", "Strict": "Stricter"}


def calibration(df):
    """Outcome-blind working cuts, not a learned definition of 'the same joke'."""
    # Give each cartoon the same influence on the calibration distribution.
    sample = df.groupby("cartoon", group_keys=False).sample(n=1000, random_state=42)
    quantiles = {"Broad": .75, "Primary": .90, "Strict": .97}
    return pd.DataFrame([dict(resolution=name, quantile=q,
                             similarity=float(sample.nearest_similarity.quantile(q)),
                             distance=float(1-sample.nearest_similarity.quantile(q)))
                         for name, q in quantiles.items()]).set_index("resolution")


def density_checks(df, manifest):
    """Check 5/10/20 neighbours and adjust rank correlations for word count."""
    path = CACHE / ("density_checks_" + _key(manifest, "length-and-k-v1") + ".parquet")
    if path.exists():
        return pd.read_parquet(path)
    rows = []
    for k in [5, 10, 20]:
        values = df if k == 10 else geometry(df[["caption_id", "cartoon", "caption", "z", "n_words"]], manifest, k=k)[0]
        for c, group in values.groupby("cartoon"):
            for column, name in [("density", "MiniLM"), ("tfidf_density", "TF-IDF")]:
                rows.append(dict(cartoon=c, neighbours=k, representation=name,
                    rho=group[column].corr(group.z, method="spearman"),
                    length_adjusted=partial_spearman(group[column], group.z, group.n_words)))
    result = pd.DataFrame(rows)
    CACHE.mkdir(parents=True, exist_ok=True)
    result.to_parquet(path, index=False)
    return result


def neighbour_examples(df, cartoon=636):
    """Two geometry-selected pairs for a short, readable inspection table."""
    group = df[df.cartoon == cartoon].reset_index(drop=True)
    rows = []
    for target in [.55, .93]:
        row = group.iloc[(group.nearest_similarity-target).abs().argsort().iloc[0]]
        other = group.iloc[int(row.nearest_row)]
        rows.append({"Similarity": row.nearest_similarity, "Caption": row.caption,
                     "Nearest caption": other.caption})
    return pd.DataFrame(rows)


def family_counts(df):
    rows = []
    for name, column in [("Broader", "cluster_broad"), ("Main", "cluster"), ("Stricter", "cluster_strict")]:
        sizes = df.groupby(column).size()
        families = sizes[sizes > 1]
        rows.append({"Grouping": name, "Families (2+ captions)": len(families),
                     "Captions included": int(families.sum()), "Share of captions": families.sum()/len(df),
                     "Largest family": int(sizes.max())})
    return pd.DataFrame(rows).set_index("Grouping")


def families(df, manifest, cuts):
    """Compute each full hierarchy once, then cut it at all candidate resolutions."""
    folder = CACHE / ("trees_" + _key(manifest, "scipy-average-cosine-v1"))
    folder.mkdir(parents=True, exist_ok=True)
    labels = {name: np.empty(len(df), dtype="int64") for name in cuts.index}
    with threadpool_limits(limits=2):
        for c, g in df.groupby("cartoon", sort=False):
            path = folder / f"{c}.npy"
            if path.exists():
                try:
                    tree = np.load(path)
                    if tree.shape != (len(g)-1, 4):
                        raise ValueError("Incomplete saved hierarchy")
                except (ValueError, EOFError):
                    path.unlink()
            else:
                tree = None
            if not path.exists():
                start = monotonic()
                x = np.load(BUNDLE / f"results/minilm/{c}/text.npy").astype("float32")
                distances = cosine_distances(x)
                tree = linkage(distances, method="average")
                temporary = path.with_suffix(".npy.tmp")
                with temporary.open("wb") as handle:
                    np.save(handle, tree)
                temporary.replace(path)
                print(f"Families {c}: {len(g):,} captions, {monotonic()-start:.1f}s; saved", flush=True)
                del distances
            for name, cut in cuts.iterrows():
                labels[name][g.index] = int(c)*1_000_000 + fcluster(tree, cut.distance, criterion="distance")
    out = df.copy(deep=False)
    for name, values in labels.items():
        out["cluster_" + name.lower()] = values
    out["cluster"] = out.cluster_primary
    return out


def cosine_distances(vectors, block=256):
    """Condensed float64 cosine distances, using bounded BLAS matrix products."""
    x = np.asarray(vectors, dtype="float64")
    x = x / np.linalg.norm(x, axis=1, keepdims=True)
    n = len(x)
    distances = np.empty(n*(n-1)//2, dtype="float64")
    for start in range(0, n, block):
        stop = min(start+block, n)
        similarity = x[start:stop] @ x[start+1:].T
        for local, row in enumerate(range(start, stop)):
            offset = n*row-row*(row+1)//2
            distances[offset:offset+n-row-1] = np.clip(1-similarity[local, local:], 0, 2)
    return distances


def family_summary(df, cuts):
    """Coverage and per-cartoon ANOVA ICC; shuffled values are diagnostics, not p-values."""
    rows = []
    for name, cut in cuts.iterrows():
        col = "cluster_" + name.lower()
        for c, g in df.groupby("cartoon"):
            sizes = g.groupby(col).size()
            rng = np.random.default_rng(42 + int(c))
            has_families = sizes.gt(1).any()
            null = [icc_oneway(rng.permutation(g.z), g[col])["icc"] for _ in range(10)] if has_families else [np.nan]
            rows.append(dict(resolution=name, cartoon=c, similarity=cut.similarity,
                coverage=float(g[col].map(sizes).gt(1).mean()), groups=len(sizes),
                max_size=int(sizes.max()), icc=icc_oneway(g.z, g[col])["icc"] if has_families else np.nan,
                null_icc=np.mean(null)))
    return pd.DataFrame(rows)


def add_surface_features(df, cache_path=None, seed_cache=None):
    """Validate cached text and compute only missing or whitespace-repaired observations."""
    path = Path("data/interim/wording/ch2_base.parquet")
    columns = [f for f in STYLE_FEATURES if f != "log_words"]
    cached = Path(cache_path) if cache_path is not None else CACHE / "surface_features.parquet"
    source = cached if cached.exists() else Path(seed_cache) if seed_cache is not None else path
    if source.exists():
        base = pd.read_parquet(source)
        if "caption_id" not in base:
            base["caption_id"] = base.file + ":" + base.source_row.astype(str)
        base = base.set_index("caption_id").reindex(df.caption_id)
        missing = base.caption.isna().to_numpy()
        mismatch = (~missing) & base.caption.fillna("").ne(df.caption.to_numpy()).to_numpy()
        if mismatch.any():
            normalise = lambda text: " ".join(str(text).split())
            if not np.array_equal(base.caption.iloc[np.flatnonzero(mismatch)].map(normalise),
                                  df.caption.iloc[np.flatnonzero(mismatch)].map(normalise)):
                raise ValueError("Surface features do not match the captions. Remove only the stale surface cache.")
        update = missing | mismatch
        if update.any():
            texts = df.loc[update, "caption"]
            corrected = surface_features(texts).drop(columns="n_words")
            corrected["names"] = proper_name_count(texts)
            base.loc[update, columns] = corrected[columns].to_numpy()
        out = df.copy(deep=False)
        out[columns] = base[columns].to_numpy()
    else:
        f = surface_features(df.caption)
        f["names"] = proper_name_count(df.caption)
        out = pd.concat([df.reset_index(drop=True), f.drop(columns="n_words")], axis=1)
    cached.parent.mkdir(parents=True, exist_ok=True)
    out[["caption_id", "caption", *columns]].to_parquet(cached, index=False)
    return out.assign(log_words=np.log(out.n_words.clip(lower=1)))


def wording_effects(df, cluster="cluster", weighted=False):
    """Exploratory within-family associations, with cartoon-clustered uncertainty."""
    grouping = "drawing_group" if "drawing_group" in df else "cartoon"
    columns = list(dict.fromkeys(["z", "se_z", *FEATURES, cluster, grouping]))
    data = df[columns].copy()
    data["cluster"] = df[cluster]
    data["weight"] = 1 / data.se_z.pow(2)
    data = data.replace([np.inf, -np.inf], np.nan).dropna(subset=["z", *FEATURES, grouping])
    if weighted:
        data = data.dropna(subset=["weight"])
    result = within_cluster_ols(data, "z", FEATURES, "cluster", grouping,
                                weights="weight" if weighted else None)
    result["p_holm"] = np.nan
    estimated = result.p.notna()
    result.loc[estimated, "p_holm"] = multipletests(result.loc[estimated, "p"], method="holm")[1]
    critical = t.ppf(.975, result.attrs["inference_df"])
    result["low"] = result.beta - critical*result.se
    result["high"] = result.beta + critical*result.se
    return result


def prediction(df, manifest, folds=None, test_cartoons=None):
    """Three simple models on identical pairs; all learned preprocessing is fold-specific."""
    from sklearn.model_selection import GroupKFold
    signature = _key(manifest, f"prediction-v3-{folds}-{test_cartoons}-" + hashlib.sha256(
        pd.util.hash_pandas_object(df[["caption_id", "cluster", *FEATURES]], index=False).values.tobytes()).hexdigest())
    path = CACHE / f"prediction_{signature}.parquet"
    if path.exists():
        return pd.read_parquet(path)
    complete = np.isfinite(df[["z", "se_z", *FEATURES]].to_numpy(dtype=float)).all(axis=1)
    eligible = df.loc[complete & df.groupby("cluster").cluster.transform("size").gt(1)].reset_index(drop=True)
    pairs = same_joke_pairs(eligible, "cluster", "z", "se_z", max_per_cluster=10, seed=42)
    a, b = pairs.win.to_numpy(), pairs.lose.to_numpy()
    held = eligible.cartoon.to_numpy()[a]
    grouping = eligible.drawing_group.to_numpy() if "drawing_group" in eligible else eligible.cartoon.to_numpy()
    if folds is None:
        selected = sorted(set(held)) if test_cartoons is None else test_cartoons
        splits = [(np.flatnonzero(~np.isin(grouping, grouping[eligible.cartoon.eq(c)])),
                   np.flatnonzero(np.isin(grouping, grouping[eligible.cartoon.eq(c)]))) for c in selected]
    else:
        splits = list(GroupKFold(n_splits=folds).split(eligible, groups=grouping))
    confident = (eligible.z.to_numpy()[a]-eligible.z.to_numpy()[b]) > 2*np.hypot(eligible.se_z.to_numpy()[a], eligible.se_z.to_numpy()[b])
    rows = []
    with threadpool_limits(limits=1):
        for fold, (train_positions, test_positions) in enumerate(splits):
            train_rows = np.zeros(len(eligible), dtype=bool)
            train_rows[train_positions] = True
            train, test = train_rows[a], ~train_rows[a]
            vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=3, max_features=12000)
            lexical = vec.fit(eligible.caption[train_rows]).transform(eligible.caption)
            designs = {"TF-IDF": lexical,
                "Style": feature_design(eligible, STYLE_FEATURES)(train_rows),
                "Style + LM": feature_design(eligible, FEATURES)(train_rows)}
            for name, x in designs.items():
                delta = x[a]-x[b]
                from scipy.sparse import issparse, vstack
                training = vstack([delta[train], -delta[train]]) if issparse(delta) else np.vstack([delta[train], -delta[train]])
                labels = np.r_[np.ones(train.sum()), np.zeros(train.sum())]
                model = LogisticRegression(C=1, fit_intercept=False, solver="liblinear", max_iter=1000, random_state=42)
                model.fit(training, labels)
                decision = model.decision_function(delta[test])
                hit = (decision > 0).astype(float) + .5*(decision == 0)
                for c in np.unique(held[test]):
                    for kind, clear in [("All pairs", np.ones(test.sum(), dtype=bool)), ("Clearer pairs", confident[test])]:
                        mask = (held[test] == c) & clear
                        rows.append(dict(cartoon=int(c), model=name, subset=kind, fold=fold,
                            accuracy=float(hit[mask].mean()) if mask.any() else np.nan, pairs=int(mask.sum())))
            print(f"Prediction fold {fold+1}/{len(splits)}: {test.sum():,} held-out pairs; three models complete", flush=True)
    result = pd.DataFrame(rows)
    result.to_parquet(path, index=False)
    return result


def correlations(df, columns):
    return pd.DataFrame([dict(cartoon=c, feature=col, rho=g[col].corr(g.z, method="spearman"))
                        for c, g in df.groupby("cartoon") for col in columns])


def deciles(df, column):
    return binned_means(df[column], df.z, df.cartoon)


def mean_interval(values):
    values = pd.Series(values).dropna()
    mean = values.mean()
    error = t.ppf(.975, len(values)-1)*values.sem()
    return mean, mean-error, mean+error


# --- Chapter 3: the outside world -------------------------------------------------------------
# Lexicon, validation sample and image cues come from Zhiqian's Chapter 3 exploration.
# The lexicon was frozen before ratings were examined.

LEXICON = Path("data/lexicon/world_topics_v1.json")
LEXICON_DRAFT = Path("data/lexicon/world_topics_v1_draft.json")
VALIDATION = Path("data/lexicon/validation_sample.csv")
TOPICAL_KINDS = ["news_event", "persistent_politics", "persistent_issue"]
KIND_LABELS = {"news_event": "Dated news event", "persistent_politics": "Persistent politics",
               "persistent_issue": "Persistent issue", "pop_culture": "Control: pop culture",
               "brand": "Control: brand"}
TOPIC_LABELS = {"shutdown": "Government shutdown", "border_wall": "Border wall", "us_elections": "US elections",
                "kavanaugh": "Kavanaugh", "amazon_hq2": "Amazon HQ2", "kondo": "Marie Kondo",
                "fyre": "Fyre Festival", "polar_vortex": "Polar vortex", "brexit": "Brexit", "banksy": "Banksy",
                "anti_vax": "Measles / anti-vax", "trump": "Trump", "mueller_russia": "Mueller / Russia",
                "trump_taxes": "Trump's taxes", "fake_news_media": "Fake news / media",
                "climate": "Climate change", "metoo": "#MeToo", "game_of_thrones": "Game of Thrones",
                "dating_apps": "Dating apps", "amazon": "Amazon"}
WORLD_GROUPS = {"topical": "All topical", "free": "Free references", "image": "Image-triggered",
                "control": "Controls"}
# Words of a drawing's human description that can call a topic into the captions.
IMAGE_CUES = {
    "trump": [r"shredder"], "mueller_russia": [r"shredder"], "trump_taxes": [r"shredder"],
    "banksy": [r"shredder"], "us_elections": [r"shredder"], "climate": [r"earth", r"tornado"],
    "polar_vortex": [r"tornado"], "fake_news_media": [r"television", r"tv"], "fyre": [r"island"],
    "anti_vax": [r"mosquito"], "amazon": [r"drones?"], "game_of_thrones": [r"armor"],
    "dating_apps": [r"date"], "metoo": [r"date"], "kavanaugh": [r"date"], "border_wall": [r"roped off"],
}
# Untagged captions containing this vocabulary formed the "near" validation stratum.
NEAR = (r"president\w*|congress\w*|senat\w*|republican\w*|democrat\w*|gop|liberals?|conservatives?|politic\w*|"
        r"government|white house|news|media|tweet\w*|twitter|walls?|border|mexic\w*|immigra\w*|russia\w*|vot\w+|"
        r"elections?|obama|hillary|clinton|pelosi|impeach\w*|tax\w*|weather|warm\w*|environment\w*|freez\w*|"
        r"tidy|joy|festival|harass\w*|consent|fox|prime|dating|swip\w*|profile|dragons?|thrones?|vaccin\w*|"
        r"brit\w*|europe\w*|shut|banks|auction\w*|donald|america\w*|fake|hoax|cnn|netflix|amazon|apps?")
# The shutdown article was renamed; views are summed over the titles that redirect to it.
SHUTDOWN_TITLE = "United_States_federal_government_shutdown_of_2018–2019"


def contest_windows(df):
    """One row per drawing in date order. Captions are assumed written in the six days before the deadline."""
    from src.data.nextml import load_official
    dates = load_official().set_index("official")[["issue_date", "submission_end", "voting_end"]]
    out = df.groupby("official").agg(cartoon=("cartoon", "first"), captions=("caption", "size"))
    out = out.join(dates, validate="one_to_one")
    for column in ["submission_end", "voting_end"]:
        out[column] = pd.to_datetime(out[column])
    out["sub_start"] = out.submission_end - pd.Timedelta(days=6)
    return out.sort_values("submission_end")


def add_columns(df, columns):
    """``df`` plus ``columns`` (name -> values, or a frame on df's index), without copying df's own columns.

    Unlike ``df.copy()`` or, before pandas 3, ``df.assign``, the result shares df's data: only the new
    columns are allocated, and df itself is left unchanged.
    """
    out = df.copy(deep=False)
    for name, values in columns.items():
        out[name] = values
    return out


def world_flags(df, variant="default"):
    """Boolean caption groups from the lexicon (``variant``: 'default' or 'strict'), on df's index.

    topical: any news-event / persistent-politics / persistent-issue topic; image: a topical topic in a
    drawing whose description calls it (``IMAGE_CUES``, share at least 3x the other drawings'); free:
    topical but not image; control: only pop-culture or brand topics, split the same way into
    control_image / control_free; plain: no topic; then one column per topical kind (kinds may overlap).
    Returns (flags, details); ``details`` holds lexicon, tags (caption x topic), kinds, windows,
    share (topic x drawing), image_pairs {(topic, official)}, in_image (caption x topic) and official.
    """
    from src.models import world
    lexicon = world.load_lexicon(LEXICON)
    tags = world.tag_captions(df, lexicon, variant=variant)
    kinds = pd.Series({topic: spec["kind"] for topic, spec in lexicon.items()})
    windows = contest_windows(df)
    share = tags.groupby(df.official).mean().T[windows.index]
    triggered = world.image_triggered(share, df.groupby("official").description.first(), IMAGE_CUES, min_ratio=3)
    pairs = {(t, c) for t in triggered.index for c in triggered.columns if triggered.at[t, c]}
    in_image = pd.DataFrame({t: df.official.isin([c for u, c in pairs if u == t]) for t in tags}, index=df.index)
    topical = kinds.index[kinds.isin(TOPICAL_KINDS)]
    other = kinds.index.difference(topical)
    flags = pd.DataFrame(index=df.index)
    flags["topical"] = tags[topical].any(axis=1)
    flags["image"] = (tags[topical] & in_image[topical]).any(axis=1)
    flags["free"] = flags.topical & ~flags.image
    flags["control"] = tags[other].any(axis=1) & ~flags.topical
    flags["control_image"] = flags.control & (tags[other] & in_image[other]).any(axis=1)
    flags["control_free"] = flags.control & ~flags.control_image
    flags["plain"] = ~tags.any(axis=1)
    for kind in TOPICAL_KINDS:
        flags[kind] = tags[kinds.index[kinds == kind]].any(axis=1)
    return flags, dict(lexicon=lexicon, tags=tags, kinds=kinds, windows=windows, share=share,
                       image_pairs=pairs, in_image=in_image, official=df.official)


def world_tags(df):
    """Tag captions with the frozen lexicon; split topical references into image-triggered and free.

    Returns (df plus the boolean columns topical, image, free, control and plain; the ``details`` dict
    of ``world_flags``). The new columns are added without copying df (see ``add_columns``).
    """
    flags, details = world_flags(df)
    return add_columns(df, flags[["topical", "image", "free", "control", "plain"]]), details


def topic_table(world):
    """Captions, drawings and the image-triggered share of each topic."""
    tags = world["tags"]
    table = pd.DataFrame({"Kind": world["kinds"].map(KIND_LABELS), "Captions": tags.sum(),
                          "Drawings": (tags.groupby(world["official"]).sum() > 0).sum(),
                          "Share in image-triggered drawings": (tags & world["in_image"]).sum() / tags.sum().clip(lower=1)})
    return table.rename(index=TOPIC_LABELS).rename_axis("Topic")


def pooled_precision_recall(result):
    """Pool per-topic results: precision = ΣTP / Σtagged and recall = ΣTP / Σ(TP + FN)."""
    tp = (result.precision * result.n_tagged).sum(min_count=1)
    return tp / result.n_tagged[result.precision.notna()].sum(), tp / (tp + result.fn_estimate.sum())


def lexicon_validation(df):
    """Pooled precision and recall on the stratified sample, before the fixes and for the frozen lexicon.

    Each lexicon is scored against the LLM draft labels (``label``) and against the blind human labels
    (``label_check``: two annotators, disagreements adjudicated). ``attrs`` holds the per-topic table
    for the frozen lexicon against human labels, the agreement between labellers (Cohen's kappa), and
    95% intervals for that pooled precision/recall (``world.pooled_interval``), for all 20 topics and for
    the 17 topical ones (controls excluded, as in the topical vs plain comparison).
    """
    from sklearn.metrics import cohen_kappa_score
    from src.models import world
    draft = world.expand_lexicon(world.load_lexicon(LEXICON_DRAFT))
    frozen = world.load_lexicon(LEXICON)
    sample = pd.read_csv(VALIDATION, keep_default_na=False)
    sample = sample[sample.label_check != ""]
    first = world.tag_captions(df, draft)
    near = world.tag_captions(df, {"near": NEAR})["near"] & ~first.any(axis=1)
    sizes = {f"topic:{t}": int(first[t].sum()) for t in frozen}
    sizes.update(near=int(near.sum()), rest=int((~first.any(axis=1) & ~near).sum()))
    rows, per_topic, intervals = [], None, {}
    topical = [t for t, spec in frozen.items() if spec["kind"] in TOPICAL_KINDS]
    for reference, column in [("LLM draft labels", "label"), ("Human labels", "label_check")]:
        truth = world.labels_to_frame(sample[column], list(frozen))
        for name, lexicon in [("Before fixes", draft), ("Frozen (fixes chosen on LLM labels)", frozen)]:
            result = world.precision_recall(sample.stratum, world.tag_captions(sample, lexicon), truth, sizes,
                                            world.tag_captions(df, lexicon).sum())
            precision, recall = pooled_precision_recall(result)
            rows.append({"Reference": reference, "Lexicon": name, "Precision": precision, "Recall": recall})
            if column == "label_check" and lexicon is frozen:
                per_topic = result
                pred, n_tagged = world.tag_captions(sample, lexicon), world.tag_captions(df, lexicon).sum()
                for scope, cols in [("All topics", list(frozen)), ("Topical only", topical)]:
                    intervals[scope] = world.pooled_interval(sample.stratum, pred[cols], truth[cols], sizes,
                                                             n_tagged[cols])
    table = pd.DataFrame(rows).set_index(["Reference", "Lexicon"])
    kappa = {"Annotator 1 vs 2": cohen_kappa_score(sample.label_check_1, sample.label_check_2),
             "LLM vs final human": cohen_kappa_score(sample.label, sample.label_check)}
    table.attrs.update(rows=len(sample), per_topic=per_topic, kappa=kappa,
                       intervals=pd.concat(intervals, names=["Topics", "Method"]),
                       annotators_disagree=int((sample.label_check_1 != sample.label_check_2).sum()),
                       llm_corrected=int((sample.label != sample.label_check).sum()))
    return table


def topic_attention(world, start="2018-10-01", end="2019-04-30"):
    """Mean daily Wikipedia views (thousands) of each topic's article in each submission window.

    Requests are cached in data/raw/wikipedia; only the first run needs an internet connection.
    """
    from src.data.wikipedia import pageviews
    from src.models.world import window_mean
    windows = world["windows"].reset_index()[["official", "sub_start", "submission_end"]]
    views = {}
    for topic, spec in world["lexicon"].items():
        if topic == "shutdown":
            series = pageviews(SHUTDOWN_TITLE, start, end, redirects_too=True)
        elif spec.get("wiki"):
            series = pageviews(spec["wiki"], start, end)
        else:
            continue
        views[topic] = window_mean(series, windows)
    return pd.DataFrame(views).reindex(world["windows"].index) / 1e3


def attention_table(world, attention):
    """Spearman rho between a topic's caption share and its Wikipedia views over the 22 windows."""
    from src.models.world import rho_table
    table = rho_table(world["share"], attention, world["image_pairs"], world["kinds"])
    return table.assign(kind=table.kind.map(KIND_LABELS))


def _matched_polarization(d, group, min_n, bins=20):
    """Topical minus plain polarization within score bins of the same drawing (no model)."""
    rows = {}
    for c, g in d[d[group] | d.plain].groupby("official"):
        if g[group].sum() < min_n:
            continue
        b = pd.qcut(g.score.rank(method="first"), bins, labels=False)
        means = g.groupby([b, g[group]]).polar.mean().unstack().dropna()
        counts = g[g[group]].groupby(b[g[group]]).size().reindex(means.index).fillna(0)
        if counts.sum() > 0:
            rows[c] = np.average(means[True] - means[False], weights=counts)
    return pd.Series(rows)


def world_scores(df, min_n=5):
    """Per drawing and group of ``WORLD_GROUPS``: group minus plain captions, in tidy rows.

    Outcomes: rating z, extreme-vote share adjusted for rating ('polar_adjusted', quadratic within the
    drawing) and within rating bins ('polar_matched'); drawings with < ``min_n`` group captions are
    dropped. ``attrs``: Spearman rho of score and extreme share, vote shares of plain and topical captions.
    """
    from src.models import world
    # Only the columns used below: the row subsets taken per group then stay narrow.
    cols = ["official", "plain", *WORLD_GROUPS, "z", "score", "votes", *world.VOTE_COLS]
    d = add_columns(df[cols], {"polar": world.polarization(df)})
    d["polar_adjusted"] = world.residual_within(d, "polar", "score", degree=2)
    rows = []
    for group in WORLD_GROUPS:
        for outcome in ["z", "polar_adjusted"]:
            diff = world.diff_vs_plain(d, group, value=outcome)
            diff = diff[diff.n_topical >= min_n]
            rows += [dict(group=group, outcome=outcome, official=c, diff=v) for c, v in diff["diff"].items()]
        rows += [dict(group=group, outcome="polar_matched", official=c, diff=v)
                 for c, v in _matched_polarization(d, group, min_n).items()]
    scores = pd.DataFrame(rows)
    scores.attrs["spearman_score_polar"] = float(d.score.corr(d.polar, method="spearman"))
    scores.attrs["votes"] = pd.DataFrame({g: world.vote_shares(d, g) for g in ["plain", "topical"]}).T
    return scores


def world_summary(scores, outcomes=("z",)):
    """Drawings, how many are above plain captions, and the equal-drawing mean with its interval."""
    names = {"z": "Rating z", "polar_adjusted": "Extreme-vote share · rating-adjusted",
             "polar_matched": "Extreme-vote share · same rating bin"}
    rows = []
    for outcome in outcomes:
        for group, label in WORLD_GROUPS.items():
            values = scores.query("outcome == @outcome and group == @group")["diff"]
            mean, low, high = mean_interval(values)
            rows.append({"Outcome": names[outcome], "Group": label, "Drawings": len(values),
                         "Above plain": int(values.gt(0).sum()), "Median": values.median(),
                         "Mean": mean, "Low": low, "High": high})
    return pd.DataFrame(rows).set_index(["Outcome", "Group"])


def summary_tables(df, audit):
    """Compact inventory, audit and selected-sample descriptions."""
    inventory = pd.DataFrame([
        ["Course archive", len(audit), int(audit.captions.sum()), int(audit.raw_votes.sum())],
        ["Main sample", df.cartoon.nunique(), len(df), int(df.votes.sum())]],
        columns=["Scope", "CSV sets / cartoons", "Caption rows", "Recorded ratings"])
    issues = audit[["null_captions", "blank_captions", "repeated_text", "repeated_rows", "votes_off", "large_mean_difference"]].sum()
    issues.index = ["Missing text", "Blank text", "Repeated text within a file", "Repeated rows (excluding rank)",
                    "Stored vote totals disagree with counts", "Stored mean differs by >0.05"]
    return inventory.set_index("Scope"), issues.to_frame("Rows (overlapping categories)")
