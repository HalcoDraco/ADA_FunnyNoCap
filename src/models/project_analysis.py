"""CPU analysis of the saved caption features. No neural models load by default."""

import hashlib
import json
from pathlib import Path
from time import monotonic

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from scipy.stats import t
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from statsmodels.stats.multitest import multipletests
from threadpoolctl import threadpool_limits

from src.models.wording import (FEATURES, feature_design, same_joke_pairs,
                               surface_features, proper_name_count, within_cluster_ols)
from src.utils.stats import binned_means, icc_oneway, partial_spearman

BUNDLE = Path("data/interim/gpu_bundle")
CACHE = Path("data/interim/project")
LM_FEATURES = ["surprisal", "end_surprisal", "scene_fit"]
STYLE_FEATURES = [f for f in FEATURES if f not in LM_FEATURES]


def load_data(build_missing=False, bundle=BUNDLE):
    """Load exact observation IDs; model inference requires explicit opt-in."""
    from src.models import gpu_preparation as prep
    bundle = Path(bundle)
    if not (bundle / "manifest.json").exists():
        if not build_missing:
            raise FileNotFoundError("Missing GPU bundle. See docs/development.md; alternatively set BUILD_MISSING_FEATURES=True on a configured CUDA machine.")
        prep.prepare_data(bundle, scope="uniform")
    manifest = json.loads((bundle / "manifest.json").read_text())
    status = prep.status(bundle)
    if not status[["minilm", "clip", "lm"]].all().all():
        if not build_missing:
            raise FileNotFoundError("Incomplete feature bundle. Restore the prepared results or explicitly enable BUILD_MISSING_FEATURES.")
        for part in manifest["parts"]:
            scene = pd.read_parquet(bundle / part["captions"], columns=["description"]).description
            if scene.isna().any() or scene.str.strip().eq("").any():
                raise ValueError("Prepared inputs need human scene descriptions. Add the pinned annotations with src/scripts/download_v3_sources.py and rerun prepare_data before model stages.")
        for stage in ["minilm", "clip", "lm"]:
            prep.run_stage(bundle, stage)
        prep.export_tables(bundle)
    frames = []
    for part in manifest["parts"]:
        frame = pd.read_parquet(bundle / part["captions"])
        for stage in ["clip", "lm"]:
            features = pd.read_parquet(bundle / "results" / stage / str(part["cartoon"]) / "features.parquet")
            frame = frame.merge(features, on=["caption_id", "cartoon", "file", "source_row"],
                                validate="one_to_one", sort=False)
        assert len(frame) == part["rows"] and frame.caption_id.is_unique
        frames.append(frame)
    df = pd.concat(frames, ignore_index=True)
    if not df.caption_id.is_unique:
        raise ValueError("Caption IDs must be unique across the bundle.")
    df["se_z"] = df.se / df.groupby("cartoon").score.transform("std")
    return df, manifest


def _key(manifest, tag):
    model = json.loads((BUNDLE / "results/minilm" / str(manifest["parts"][0]["cartoon"]) / "complete.json").read_text())["model"]
    signature = json.dumps([manifest, model, tag], sort_keys=True).encode()
    return hashlib.sha256(signature).hexdigest()[:12]


def geometry(df, manifest, k=10):
    """Blockwise cosine neighbours; each cartoon is saved independently."""
    folder = CACHE / ("geometry_" + _key(manifest, f"blocks-v2-k{k}"))
    folder.mkdir(parents=True, exist_ok=True)
    frames, pairs = [], []
    with threadpool_limits(limits=1):
        for c, g in df.groupby("cartoon", sort=False):
            start = monotonic()
            path, pair_path = folder / f"{c}.parquet", folder / f"{c}_pairs.parquet"
            if not path.exists():
                x = np.load(BUNDLE / f"results/minilm/{c}/text.npy")
                if len(x) != len(g):
                    raise ValueError("Embedding/input row mismatch")
                x = x / np.linalg.norm(x, axis=1, keepdims=True)
                tfidf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit_transform(g.caption)
                near, nearest, lexical, lexical_nearest = [], [], [], []
                for a in range(0, len(g), 256):
                    b = min(a + 256, len(g))
                    sim = x[a:b] @ x.T
                    sim[np.arange(b-a), np.arange(a, b)] = -np.inf
                    nearest.extend(sim.argmax(axis=1))
                    near.extend(np.partition(sim, -k, axis=1)[:, -k:].mean(axis=1))
                    sim = (tfidf[a:b] @ tfidf.T).toarray().astype("float32")
                    sim[np.arange(b-a), np.arange(a, b)] = -np.inf
                    lexical_nearest.extend(sim.max(axis=1))
                    lexical.extend(np.partition(sim, -k, axis=1)[:, -k:].mean(axis=1))
                nearest = np.asarray(nearest)
                f = g[["caption_id"]].copy()
                f["density"], f["tfidf_density"] = near, lexical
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
    return df.merge(pd.concat(frames), on="caption_id", validate="one_to_one", sort=False), pd.concat(pairs, ignore_index=True)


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
    with threadpool_limits(limits=1):
        for c, g in df.groupby("cartoon", sort=False):
            path = folder / f"{c}.npy"
            if path.exists():
                tree = np.load(path)
            else:
                start = monotonic()
                x = np.load(BUNDLE / f"results/minilm/{c}/text.npy")
                distances = np.maximum(pdist(x, metric="cosine"), 0)
                tree = linkage(distances, method="average")
                np.save(path, tree)
                print(f"Families {c}: {len(g):,} captions, {monotonic()-start:.1f}s; saved", flush=True)
                del distances
            for name, cut in cuts.iterrows():
                labels[name][g.index] = int(c)*1_000_000 + fcluster(tree, cut.distance, criterion="distance")
    out = df.copy()
    for name, values in labels.items():
        out["cluster_" + name.lower()] = values
    out["cluster"] = out.cluster_primary
    return out


def family_summary(df, cuts):
    """Coverage and per-cartoon ANOVA ICC; shuffled values are diagnostics, not p-values."""
    rows = []
    for name, cut in cuts.iterrows():
        col = "cluster_" + name.lower()
        for c, g in df.groupby("cartoon"):
            sizes = g.groupby(col).size()
            rng = np.random.default_rng(42 + int(c))
            null = [icc_oneway(rng.permutation(g.z), g[col])["icc"] for _ in range(10)]
            rows.append(dict(resolution=name, cartoon=c, similarity=cut.similarity,
                coverage=float(g[col].map(sizes).gt(1).mean()), groups=len(sizes),
                max_size=int(sizes.max()), icc=icc_oneway(g.z, g[col])["icc"], null_icc=np.mean(null)))
    return pd.DataFrame(rows)


def review_examples(df, number=24):
    """Write an outcome-blind review sheet without overwriting human annotations."""
    sizes = df.groupby("cluster").size()
    chosen = sizes[sizes > 1].sample(min(number, (sizes > 1).sum()), random_state=42).index
    rows = []
    for label in chosen:
        g = df[df.cluster == label]
        rows.append(dict(cartoon=int(g.cartoon.iloc[0]), cluster=int(label), size=len(g),
            captions="\n".join(g.sample(min(4, len(g)), random_state=42).caption),
            same_joke="", reviewer=""))
    table = pd.DataFrame(rows)
    folder = Path("reports/review")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "semantic_families_review.csv"
    if not path.exists():
        table.to_csv(path, index=False)
    return table


def add_surface_features(df):
    """Reuse prior text-only features only after validating IDs and exact caption text."""
    path = Path("data/interim/wording/ch2_base.parquet")
    columns = [f for f in STYLE_FEATURES if f != "log_words"]
    cached = CACHE / "surface_features.parquet"
    source = cached if cached.exists() else path
    if source.exists():
        base = pd.read_parquet(source)
        if "caption_id" not in base:
            base["caption_id"] = base.file + ":" + base.source_row.astype(str)
        base = base.set_index("caption_id").reindex(df.caption_id)
        mismatch = base.caption.to_numpy() != df.caption.to_numpy()
        if mismatch.any():
            normalise = lambda text: " ".join(str(text).split())
            if base.caption.isna().any() or not np.array_equal(base.caption.map(normalise), df.caption.map(normalise)):
                raise ValueError("Surface features do not match the captions. Remove only the stale surface cache.")
            # Unicode whitespace differs in a few exports. Recompute only those rows.
            texts = df.loc[mismatch, "caption"]
            corrected = surface_features(texts).drop(columns="n_words")
            corrected["names"] = proper_name_count(texts)
            base.loc[mismatch, columns] = corrected[columns].to_numpy()
        out = df.copy()
        out[columns] = base[columns].to_numpy()
    else:
        f = surface_features(df.caption)
        f["names"] = proper_name_count(df.caption)
        out = pd.concat([df.reset_index(drop=True), f.drop(columns="n_words")], axis=1)
        CACHE.mkdir(parents=True, exist_ok=True)
        out[["caption_id", "caption", *columns]].to_parquet(cached, index=False)
    CACHE.mkdir(parents=True, exist_ok=True)
    out[["caption_id", "caption", *columns]].to_parquet(cached, index=False)
    return out.assign(log_words=np.log(out.n_words.clip(lower=1)))


def wording_effects(df, cluster="cluster", weighted=False):
    """Exploratory within-family associations, with cartoon-clustered uncertainty."""
    data = df.copy()
    data["cluster"] = data[cluster]
    data["weight"] = 1 / data.se_z.pow(2)
    result = within_cluster_ols(data, "z", FEATURES, "cluster", "cartoon",
                                weights="weight" if weighted else None)
    result["p_holm"] = multipletests(result.p, method="holm")[1]
    critical = t.ppf(.975, result.attrs["inference_df"])
    result["low"] = result.beta - critical*result.se
    result["high"] = result.beta + critical*result.se
    return result


def prediction(df, manifest):
    """Three simple models on identical pairs; all learned preprocessing is fold-specific."""
    signature = _key(manifest, "prediction-v2-" + hashlib.sha256(
        pd.util.hash_pandas_object(df[["caption_id", "cluster", *FEATURES]], index=False).values.tobytes()).hexdigest())
    path = CACHE / f"prediction_{signature}.parquet"
    if path.exists():
        return pd.read_parquet(path)
    eligible = df[df.groupby("cluster").cluster.transform("size") > 1].reset_index(drop=True)
    pairs = same_joke_pairs(eligible, "cluster", "z", "se_z", max_per_cluster=10, seed=42)
    a, b = pairs.win.to_numpy(), pairs.lose.to_numpy()
    held = eligible.cartoon.to_numpy()[a]
    confident = (eligible.z.to_numpy()[a]-eligible.z.to_numpy()[b]) > 2*np.hypot(eligible.se_z.to_numpy()[a], eligible.se_z.to_numpy()[b])
    rows = []
    with threadpool_limits(limits=1):
        for c in np.unique(held):
            train_rows = eligible.cartoon.ne(c).to_numpy()
            train, test = held != c, held == c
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
                for kind, mask in [("All pairs", np.ones(test.sum(), dtype=bool)), ("Clearer pairs", confident[test])]:
                    rows.append(dict(cartoon=int(c), model=name, subset=kind,
                        accuracy=float(hit[mask].mean()) if mask.any() else np.nan, pairs=int(mask.sum())))
            print(f"Prediction {c}: {test.sum():,} held-out pairs; three models complete", flush=True)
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
