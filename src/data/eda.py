"""Raw-data audit and caption-pool preparation, independent of model features."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from src.data.nextml import COUNTS, RAW, EVEN_EXPOSURE_CONTESTS, cartoon_path, list_summaries, read_summary
from src.utils.stats import allocation_stats, zscore_within
from src.utils.text import has_text, n_words

REFERENCE = "Approximately uniform exposure"
EXTENSION = "Predominantly uneven exposure"
RANDOM = "Random sampling · Contest 540"
SNAPSHOTS = {643: 644, 646: 647, 655: 656}
CACHE = Path("data/interim/eda")


def label_cohorts(frame):
    """Use exposure labels when reading the immutable v1.0 bundle or earlier CPU caches."""
    if "cohort" in frame:
        frame = frame.copy(deep=False)
        frame["cohort"] = frame.cohort.astype("string").replace({
            "Original sample": REFERENCE, "Other course pools": EXTENSION, "Random check (540)": RANDOM})
    return frame


def human_descriptions(raw=RAW):
    """Available human descriptions, without filling missing scenes with generated text."""
    path = Path(raw, "hessel/hessel_annotations.csv")
    if not path.exists():
        return pd.Series(dtype="string", name="description")
    frame = pd.read_csv(path).set_index("contest_number")
    return (frame.image_description.fillna("") + " " +
            frame.image_uncanny_description.fillna("")).str.strip().rename("description")


def _signature(raw, files):
    """Content hashes invalidate the cache when inputs or preparation code change."""
    paths = [Path(p) for p in files.path]
    paths += sorted(Path(raw, "course/images").glob("*.jpg"))
    paths += [Path(raw, "course/contests.json"), Path(raw, "hessel/hessel_annotations.csv")]
    paths += [Path(__file__), Path(__file__).with_name("nextml.py"),
              Path(__file__).parents[1] / "utils/text.py", Path(__file__).parents[1] / "utils/stats.py"]
    return {str(p.relative_to(raw)) if p.is_relative_to(raw) else p.name:
            hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()}


def _check_snapshot(early, late):
    """Replace a snapshot only when captions match and every category count increases."""
    a = early.set_index("caption")[COUNTS].sort_index()
    b = late.set_index("caption")[COUNTS].sort_index()
    if not a.index.is_unique or not a.index.equals(b.index) or not b.ge(a).all().all():
        raise ValueError("The recorded cumulative snapshots no longer match; review the source files.")


def prepare_corpus(raw=RAW, cache=CACHE):
    """Return usable captions and a register of every source, keeping raw files untouched.

    Captions retain source-row IDs. Three verified cumulative exports are replaced;
    repeated submission text is retained. Missing images/descriptions never remove text.
    The optional, pinned 540_Random source is kept as a separate cohort.
    """
    raw, cache = Path(raw), Path(cache)
    files = list_summaries(raw).assign(origin="course")
    extra = raw / "nextml/summaries/540_Random.csv"
    if extra.exists() and 540 not in set(files.contest):
        files = pd.concat([files, pd.DataFrame([dict(file="540_Random", contest=540,
                            label="Random", path=str(extra), origin="nextml")])], ignore_index=True)
    signature = _signature(raw, files)
    stamp = cache / "corpus_inputs.json"
    if (stamp.exists() and json.loads(stamp.read_text()) == signature
            and (cache / "captions.parquet").exists() and (cache / "sources.parquet").exists()):
        return pd.read_parquet(cache / "captions.parquet"), pd.read_parquet(cache / "sources.parquet")

    reference = {int(stem.split("_")[0]): (c, stem, official)
                 for c, (stem, official) in EVEN_EXPOSURE_CONTESTS.items()}
    descriptions = human_descriptions(raw)
    frames, rows, earlier = [], [], {}
    for f in files.sort_values("contest").itertuples():
        original, clean = pd.read_csv(f.path), read_summary(f.path)
        if f.contest in SNAPSHOTS:
            earlier[SNAPSHOTS[f.contest]] = clean
        if f.contest in earlier:
            _check_snapshot(earlier.pop(f.contest), clean)
        image_id, stem, official = reference.get(f.contest, (f.contest, f.file, pd.NA))
        if f.file == "540_Random":
            official = 540
        cohort = REFERENCE if f.contest in reference else RANDOM if f.file == "540_Random" else EXTENSION
        kept = f.contest not in SNAPSHOTS
        image = Path(cartoon_path(image_id, raw))
        try:
            with Image.open(image) as im:
                im.verify()
            image_ok = True
        except (OSError, ValueError):
            image_ok = False
        valid_text = clean.caption.map(has_text)
        valid_counts = clean.votes.notna()
        eligible = valid_text & valid_counts & clean.votes.gt(0)
        captions = original.caption.astype("string")
        rows.append(dict(
            source_id=f.contest, source_file=Path(f.path).name, file=stem, origin=f.origin,
            cartoon=image_id, official=official, cohort=cohort, kept=kept,
            replaced_by=SNAPSHOTS.get(f.contest, pd.NA), captions=len(original),
            usable=int(eligible.sum()) if kept else 0, raw_votes=int(original.votes.sum()),
            null_captions=int(captions.isna().sum()), blank_captions=int(captions.str.strip().eq("").sum()),
            no_text=int((~valid_text).sum()), invalid_counts=int((~valid_counts).sum()),
            zero_votes=int(clean.votes.eq(0).sum()), one_vote=int(clean.votes.eq(1).sum()),
            repeated_text=int(captions.dropna().duplicated().sum()),
            repeated_rows=int(original.drop(columns="rank", errors="ignore").duplicated().sum()),
            votes_off=int(original.votes.ne(clean.votes).sum()),
            large_mean_difference=int(original["mean"].sub(clean.score).abs().gt(.05).sum()),
            image_ok=image_ok, image_sha256=hashlib.sha256(image.read_bytes()).hexdigest() if image_ok else None,
            image_link_checked=f.contest in reference or f.file == "540_Random",
            human_description=image_id in descriptions.index and has_text(descriptions.loc[image_id]),
            **{k: v for k, v in allocation_stats(clean.loc[valid_counts & clean.votes.gt(0), "votes"],
                                               clean.loc[valid_counts & clean.votes.gt(0), "score"]).items()
               if k not in ["n_captions", "total_votes"]},
        ))
        if kept:
            frame = clean.loc[eligible].copy()
            frame["file"], frame["cartoon"], frame["source_id"], frame["cohort"] = stem, image_id, f.contest, cohort
            frame["caption_id"] = stem + ":" + frame.source_row.astype(str)
            frame["n_words"] = frame.caption.map(n_words)
            frame["z"] = zscore_within(frame.score, np.zeros(len(frame)))
            frame["caption"] = frame.caption.astype("string[pyarrow]")
            frame["caption_id"] = frame.caption_id.astype("string[pyarrow]")
            frames.append(frame)
    sources = pd.DataFrame(rows).set_index("source_id").sort_index()
    sources["official"] = sources.official.astype("Int64")
    sources["replaced_by"] = sources.replaced_by.astype("Int64")
    hashes = sources.loc[sources.kept & sources.image_ok, "image_sha256"]
    shared = set(hashes[hashes.duplicated(keep=False)])
    sources["shared_image"] = sources.image_sha256.isin(shared) & sources.kept
    sources = sources.join(course_metadata(raw), how="left")
    corpus = pd.concat(frames, ignore_index=True)
    for column in ["file", "cohort"]:
        corpus[column] = corpus[column].astype("category")
    if not corpus.caption_id.is_unique:
        raise ValueError("Source-row caption IDs must be unique.")
    cache.mkdir(parents=True, exist_ok=True)
    corpus.to_parquet(cache / "captions.parquet", index=False)
    sources.to_parquet(cache / "sources.parquet")
    stamp.write_text(json.dumps(signature, indent=2) + "\n")
    return corpus, sources


def course_metadata(raw=RAW):
    records = json.loads(Path(raw, "course/contests.json").read_text())
    return pd.DataFrame([
        dict(cartoon=r["contest_id"], metadata_available=r["metadata"] is not None,
             descriptions=len((r["metadata"] or {}).get("image_descriptions", [])))
        for r in records
    ]).set_index("cartoon")


def audit_course(raw=RAW):
    """Register of course exports; raw counts include superseded snapshots."""
    return prepare_corpus(raw)[1].query("origin == 'course'")


def sample_flow(sources):
    """Non-overlapping steps from course exports to usable caption submissions."""
    course = sources.query("origin == 'course'")
    kept = course[course.kept]
    return pd.DataFrame([
        dict(stage="Original course exports", caption_pools=len(course), captions=int(course.captions.sum())),
        dict(stage="Keep latest cumulative snapshot", caption_pools=len(kept), captions=int(kept.captions.sum())),
        dict(stage="Keep usable text and rating counts", caption_pools=len(kept), captions=int(kept.usable.sum())),
    ]).set_index("stage")


def corpus_tables(corpus, sources):
    """Compact scope and audit summaries; issue categories can overlap."""
    scope = corpus.groupby("cohort", observed=True).agg(
        caption_pools=("file", "nunique"), captions=("caption_id", "size"), ratings=("votes", "sum"),
        median_words=("n_words", "median"), median_ratings=("votes", "median"))
    course = sources.query("origin == 'course'")
    labels = {"no_text": "No letter or digit", "repeated_text": "Repeated text within an export",
              "repeated_rows": "Repeated rows (ignoring rank)", "votes_off": "Stored vote total differs from counts",
              "large_mean_difference": "Stored mean differs by more than 0.05", "one_vote": "Only one rating (SE unavailable)",
              "invalid_counts": "Invalid category counts", "zero_votes": "No ratings"}
    issues = pd.DataFrame({"Rows in original exports": course[list(labels)].sum().rename(index=labels)})
    return scope.reindex([c for c in [REFERENCE, EXTENSION, RANDOM] if c in scope.index]), issues


def rating_curves(df, column):
    """Within-pool rating means by percentile band, invariant to row order within ties."""
    group = df[["file", column, "z"]].copy()
    rank = group.groupby("file", observed=True)[column].rank(method="average", pct=True)
    group["bin"] = np.minimum(np.floor(rank * 10).astype(int), 9)
    return group.groupby(["file", "bin"], observed=True).z.mean().unstack().reindex(columns=range(10))


def cluster_examples(df, number=8, seed=7):
    """Random groups and captions, without using ratings to choose examples."""
    sizes = df.groupby("cluster").size()
    chosen = sizes[sizes > 1].sample(min(number, (sizes > 1).sum()), random_state=seed).index
    rows = []
    for label in chosen:
        group = df[df.cluster == label]
        sample = group.sample(min(4, len(group)), random_state=seed)
        rows.append(dict(cartoon=int(group.cartoon.iloc[0]), cluster=int(label), size=len(group),
                         captions="\n".join(sample.caption), same_joke="", reviewer=""))
    return pd.DataFrame(rows)


def cartoon_correlations(df, columns):
    rows = []
    for cartoon, group in df.groupby("cartoon"):
        for column in columns:
            rows.append(dict(cartoon=cartoon, feature=column,
                             rho=group[column].corr(group.z, method="spearman")))
    return pd.DataFrame(rows)
