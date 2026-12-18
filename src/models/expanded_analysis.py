"""Pool-by-pool P3 analyses using the validated features for all data."""

import argparse
import hashlib
import json
from pathlib import Path
from time import monotonic

import numpy as np
import pandas as pd

from src.data.eda import REFERENCE, EXTENSION, RANDOM, label_cohorts
from src.models import project_analysis as analysis
from src.utils.stats import partial_spearman

BUNDLE = Path("data/interim/corpus_bundle")
CACHE = Path("data/interim/project_p3")
COHORTS = [REFERENCE, EXTENSION, RANDOM]


def configure():
    """Use separate P3 caches and the completed FP16 feature bundle."""
    analysis.BUNDLE, analysis.CACHE = BUNDLE, CACHE
    CACHE.mkdir(parents=True, exist_ok=True)
    raw = (BUNDLE / "manifest.json").read_bytes()
    expected = dict(method="p3-ch12-v1", manifest_sha256=hashlib.sha256(raw).hexdigest())
    marker = CACHE / "analysis_inputs.json"
    if marker.exists() and json.loads(marker.read_text()) != expected:
        raise ValueError(f"Analysis inputs changed. Move {CACHE} aside before rebuilding CPU results.")
    marker.write_text(json.dumps(expected, indent=2))
    return json.loads(raw)


def ensure_features(build_missing=False, download_missing=False):
    """Reuse local features; downloading or rebuilding missing stages requires opt-in."""
    import subprocess
    import sys
    from pyarrow.parquet import read_schema
    from src.models.gpu_preparation import _ready

    if build_missing and download_missing:
        raise ValueError("Choose either DOWNLOAD_FEATURES or BUILD_MISSING_FEATURES, not both.")

    manifest_path = BUNDLE / "manifest.json"
    if download_missing:
        from src.scripts.share_corpus_features import download_features
        complete = False
        if manifest_path.exists():
            saved = json.loads(manifest_path.read_text())
            complete = all(_ready(BUNDLE / "results" / stage / str(p["cartoon"]), p, stage)
                for p in saved["parts"] for stage in ["minilm", "clip", "lm"])
            complete &= all((BUNDLE / "results/tfidf" / str(p["cartoon"]) / name).exists()
                for p in saved["parts"] for name in ["complete.json", "matrix.npz"])
            complete &= all((BUNDLE / p["captions"]).exists() and
                "caption" in read_schema(BUNDLE / p["captions"]).names
                for p in saved["parts"] if "captions" in p)
        if not complete:
            download_features(BUNDLE)

    def run(stage):
        subprocess.run([sys.executable, "-u", "-m", "src.models.corpus_features", stage,
                        "--output", str(BUNDLE)], check=True)

    if not (BUNDLE / "manifest.json").exists():
        if not build_missing:
            raise FileNotFoundError("Features are missing. Set DOWNLOAD_FEATURES=True to restore the "
                "pinned public release, or BUILD_MISSING_FEATURES=True on a configured CUDA machine.")
        run("prepare")
    manifest = configure()
    if any("caption" not in read_schema(BUNDLE / p["captions"]).names
           for p in manifest["parts"] if "captions" in p):
        raise FileNotFoundError("Caption text has not been restored. Enable DOWNLOAD_FEATURES "
                               "or run python -m src.scripts.share_corpus_features restore.")
    missing = [stage for stage in ["minilm", "clip", "lm"]
               if any(not _ready(BUNDLE / "results" / stage / str(p["cartoon"]), p, stage)
                      for p in manifest["parts"])]
    if any(not (BUNDLE / "results/tfidf" / str(p["cartoon"]) / name).exists()
           for p in manifest["parts"] for name in ["complete.json", "matrix.npz"]):
        missing.append("tfidf")
    if missing and not build_missing:
        raise FileNotFoundError(f"Incomplete stages: {missing}. Enable DOWNLOAD_FEATURES to restore "
            "the public release, or BUILD_MISSING_FEATURES on a configured CUDA machine.")
    for stage in missing:
        run(stage)
    return manifest


def read_result(name):
    """Read a saved CPU table with the current exposure terminology."""
    return label_cohorts(pd.read_parquet(CACHE / name))


def ensure_results():
    """Resume missing CPU analyses, keeping separate per-pool intermediate results."""
    configure()
    if not all((CACHE / name).exists() for name in ["neighbour_checks.parquet", "random_pairs.parquet"]):
        neighbours()
    if not all((CACHE / name).exists() for name in ["family_counts.parquet", "family_summary.parquet", "cuts.parquet"]):
        families()
    if not all((CACHE / name).exists() for name in ["prediction_summary.parquet", "effects_original.parquet",
            "effects_other.parquet", "wording_checks.parquet", "wording_fits.parquet", "wording_eligibility.parquet",
            "wording_inputs.parquet"]):
        wording()
    review_sheet()


def neighbours():
    """Calculate all three neighbourhood sizes in one pass, preserving pool boundaries."""
    manifest = configure()
    target = CACHE / "neighbour_checks"
    target.mkdir(exist_ok=True)
    for number, part in enumerate(manifest["parts"], 1):
        path = target / f"{part['cartoon']}.parquet"
        if path.exists() and (target / f"{part['cartoon']}_pairs.parquet").exists():
            continue
        start = monotonic()
        data = analysis.load_pool(part)
        data, pairs = analysis.geometry(data, manifest)
        cohort = str(data.cohort.iloc[0])
        rows = []
        controls = data[["n_words", "surprisal"]].to_numpy()
        for model, prefix in [("MiniLM", "density"), ("TF-IDF", "tfidf_density")]:
            for k in [5, 10, 20]:
                x = data[f"{prefix}_{k}"]
                rows.append(dict(cartoon=part["cartoon"], cohort=cohort, representation=model,
                    neighbours=k, rho=x.corr(data.z, method="spearman"),
                    length_adjusted=partial_spearman(x, data.z, data.n_words),
                    fluency_adjusted=partial_spearman(x, data.z, controls)))
        pd.DataFrame(rows).to_parquet(path, index=False)
        pairs["cohort"] = cohort
        pairs.to_parquet(target / f"{part['cartoon']}_pairs.parquet", index=False)
        print(f"Neighbour analysis {number}/{len(manifest['parts'])}: {part['cartoon']}, {monotonic()-start:.1f}s", flush=True)
    checks = label_cohorts(pd.concat([pd.read_parquet(target / f"{p['cartoon']}.parquet") for p in manifest["parts"]], ignore_index=True))
    checks.to_parquet(CACHE / "neighbour_checks.parquet", index=False)
    pairs = label_cohorts(pd.concat([pd.read_parquet(target / f"{p['cartoon']}_pairs.parquet") for p in manifest["parts"]], ignore_index=True))
    pairs.to_parquet(CACHE / "random_pairs.parquet", index=False)
    return checks, pairs


def reference():
    """Load the original sample from the new bundle, with its cached neighbour scores."""
    from src.data.nextml import EVEN_EXPOSURE_CONTESTS
    manifest = configure()
    data, _ = analysis.load_data(bundle=BUNDLE, cartoons=set(EVEN_EXPOSURE_CONTESTS), lean=True)
    return analysis.geometry(data, manifest)[0], manifest


def neighbour_table(checks, k=10):
    """Compare equally weighted per-pool correlations within each data source."""
    selected = checks[checks.neighbours.eq(k)]
    table = selected.groupby(["cohort", "representation"], observed=True).agg(
        pools=("cartoon", "nunique"), rho=("rho", "median"),
        length_adjusted=("length_adjusted", "median"),
        fluency_adjusted=("fluency_adjusted", "median"),
        positive=("rho", lambda x: int(x.gt(0).sum())))
    return table.reindex(pd.MultiIndex.from_product([COHORTS, ["MiniLM", "TF-IDF"]], names=table.index.names))


def families():
    """Apply reference-calibrated cuts to saved trees and export family-only inputs."""
    data, manifest = reference()
    cuts = analysis.calibration(data)
    cuts.to_parquet(CACHE / "cuts.parquet")
    target = CACHE / "family_inputs"
    assignments = CACHE / "assignments"
    target.mkdir(exist_ok=True)
    assignments.mkdir(exist_ok=True)
    summaries = []
    counts = []
    for number, part in enumerate(manifest["parts"], 1):
        path = target / f"{part['cartoon']}.parquet"
        summary_path = assignments / f"{part['cartoon']}_summary.parquet"
        if not path.exists() or not summary_path.exists():
            pool = analysis.load_pool(part)
            pool = analysis.families(pool, manifest, cuts)
            summary = analysis.family_summary(pool, cuts)
            summary["cohort"] = str(pool.cohort.iloc[0])
            summary.to_parquet(summary_path, index=False)
            columns = ["caption_id", "cartoon", "cluster", "cluster_broad", "cluster_primary", "cluster_strict"]
            pool[columns].to_parquet(assignments / f"{part['cartoon']}.parquet", index=False)
            broad = pool.groupby("cluster_broad").cluster_broad.transform("size").gt(1)
            pool.loc[broad].to_parquet(path, index=False, compression="zstd")
        else:
            summary = label_cohorts(pd.read_parquet(summary_path))
        summaries.append(summary)
        grouped = pd.read_parquet(assignments / f"{part['cartoon']}.parquet")
        for name, column in [("Broader", "cluster_broad"), ("Main", "cluster"), ("Stricter", "cluster_strict")]:
            sizes = grouped.groupby(column).size()
            multi = sizes[sizes.gt(1)]
            counts.append(dict(cartoon=part["cartoon"], cohort=summary.cohort.iloc[0], resolution=name,
                captions=len(grouped), families=len(multi), members=int(multi.sum()),
                median_size=float(multi.median()), largest=int(sizes.max())))
        print(f"Family analysis {number}/{len(manifest['parts'])}: {part['cartoon']}", flush=True)
    result = pd.concat(summaries, ignore_index=True)
    result.to_parquet(CACHE / "family_summary.parquet", index=False)
    pd.DataFrame(counts).to_parquet(CACHE / "family_counts.parquet", index=False)
    return result, cuts


def wording():
    """Compute missing surface features and fit each exposure cohort independently."""
    manifest = configure()
    sources = pd.read_parquet(BUNDLE / "sources.parquet")
    kept = sources[sources.kept]
    image_groups = kept.groupby("image_sha256", dropna=True).cartoon.min()
    drawing_groups = {int(row.cartoon): int(image_groups.get(row.image_sha256, row.cartoon))
                      for row in kept.itertuples()}
    surface = CACHE / "surface"
    surface.mkdir(exist_ok=True)
    frames = []
    for number, part in enumerate(manifest["parts"], 1):
        data = label_cohorts(pd.read_parquet(CACHE / "family_inputs" / f"{part['cartoon']}.parquet"))
        if data.empty:
            continue
        data = analysis.add_surface_features(data, cache_path=surface / f"{part['cartoon']}.parquet",
                                            seed_cache=Path("data/interim/project/surface_features.parquet"))
        data["drawing_group"] = drawing_groups[part["cartoon"]]
        columns = ["caption_id", "cartoon", "drawing_group", "caption", "cohort", "z", "se_z", "n_words",
                   "cluster", "cluster_broad", "cluster_strict", *analysis.FEATURES]
        frames.append(data[list(dict.fromkeys(columns))])
        print(f"Surface features {number}/{len(manifest['parts'])}: {part['cartoon']}", flush=True)
    all_families = pd.concat(frames, ignore_index=True)
    all_families.to_parquet(CACHE / "wording_inputs.parquet", index=False, compression="zstd")
    fits, checks, predictions = [], [], []
    eligibility = []
    for cohort in [REFERENCE, EXTENSION]:
        data = all_families.loc[all_families.cohort.eq(cohort)].reset_index(drop=True)
        available = np.isfinite(data[["z", "se_z", *analysis.FEATURES]].to_numpy(dtype=float)).all(axis=1)
        eligibility.append(dict(cohort=cohort, broad_family_members=len(data), complete_features=int(available.sum()),
                                pools=data.cartoon.nunique(), complete_pools=data.loc[available].cartoon.nunique()))
        result = analysis.wording_effects(data)
        result.to_parquet(CACHE / ("effects_original.parquet" if cohort == REFERENCE else "effects_other.parquet"))
        fits.append(dict(cohort=cohort, captions=result.attrs["n"], families=result.attrs["clusters"],
                         r2=result.attrs["r2_within"], inference_groups=result.attrs["inference_df"]+1))
        for name, cluster, weighted in [("Main", "cluster", False), ("Broader groups", "cluster_broad", False),
                                        ("Stricter groups", "cluster_strict", False), ("Precision weighted", "cluster", True)]:
            fit = result if name == "Main" else analysis.wording_effects(data, cluster, weighted)
            out = fit.reset_index(names="feature")
            out["cohort"], out["specification"] = cohort, name
            checks.append(out)
        scores = analysis.prediction(data, manifest, folds=None if cohort == REFERENCE else 5)
        scores["cohort"] = cohort
        predictions.append(scores)
    confirmation = all_families.loc[all_families.cohort.isin([REFERENCE, RANDOM])].reset_index(drop=True)
    scores = analysis.prediction(confirmation, manifest, test_cartoons=[540])
    scores["cohort"] = RANDOM
    predictions.append(scores)
    pd.DataFrame(fits).to_parquet(CACHE / "wording_fits.parquet", index=False)
    pd.DataFrame(eligibility).to_parquet(CACHE / "wording_eligibility.parquet", index=False)
    pd.concat(checks, ignore_index=True).to_parquet(CACHE / "wording_checks.parquet", index=False)
    pd.concat(predictions, ignore_index=True).to_parquet(CACHE / "prediction_summary.parquet", index=False)
    return all_families


def rating_sensitivity(excluded, manifest):
    """Repeat the uneven-exposure analyses without contests flagged in Chapter 3."""
    checks = read_result("neighbour_checks.parquet")
    checks = checks.query("cohort == @EXTENSION and representation == 'MiniLM' and neighbours == 10")
    rho = checks.loc[~checks.cartoon.isin(excluded), "rho"].median()
    inputs = read_result("wording_inputs.parquet")
    kept = inputs.loc[inputs.cohort.eq(EXTENSION) & ~inputs.cartoon.isin(excluded)].reset_index(drop=True)
    fit = analysis.wording_effects(kept)
    scores = analysis.prediction(kept, manifest, folds=5)
    accuracy = scores.query("subset == 'All pairs' and model == 'Style + LM'").accuracy.mean()
    return rho, fit.attrs["r2_within"], accuracy


def precision_table():
    """Summarise the recorded storage check on 100 anchors per original cartoon."""
    report = json.loads(Path("reports/fp16_storage_validation.json").read_text())
    manifest = configure()
    return pd.DataFrame([dict(Model=name, **{
        "FP32 text vectors (GiB)": manifest["rows"] * dimensions * 4 / 2**30,
        "FP16 text vectors (GiB)": manifest["rows"] * dimensions * 2 / 2**30,
        "Max cosine difference": report["summary"][key]["max_cosine_error"],
        "Top-10 overlap": report["summary"][key]["mean_top10_overlap"]})
        for name, key, dimensions in [("MiniLM", "minilm", 384), ("CLIP", "clip", 512)]]).set_index("Model")


def family_table():
    """Counts by cohort with the same frozen anchors for every pool."""
    table = read_result("family_counts.parquet")
    result = table.groupby(["cohort", "resolution"], observed=True).agg(
        pools=("cartoon", "nunique"), families=("families", "sum"), members=("members", "sum"),
        captions=("captions", "sum"), largest=("largest", "max"))
    result["coverage"] = result.members / result.captions
    return result


def review_sheet():
    """Reuse the size-weighted semantic audit, keeping human labels separate."""
    from src.models.family_review import prepare
    return prepare(BUNDLE, CACHE)


def prediction_table(scores):
    """Equal-pool held-out accuracies, with their available comparison counts."""
    table = scores[scores.subset.eq("All pairs")].groupby(["cohort", "model"], observed=True).agg(
        accuracy=("accuracy", "mean"), pools=("cartoon", "nunique"), pairs=("pairs", "sum"))
    return table.reindex(pd.MultiIndex.from_product([COHORTS, ["TF-IDF", "Style", "Style + LM"]], names=table.index.names))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["neighbours", "families", "wording"])
    args = parser.parse_args()
    if args.stage == "neighbours":
        neighbours()
    elif args.stage == "families":
        families()
    else:
        wording()
