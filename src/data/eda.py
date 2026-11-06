"""Small tables for the supplied data audit and the notebook's sample selection."""

import json
from pathlib import Path

import pandas as pd
from PIL import Image

from src.data.nextml import COUNTS, RAW, UNIFORM, cartoon_path, list_summaries, read_summary, summary_path
from src.utils.stats import allocation_stats
from src.utils.text import has_text


def course_metadata(raw=RAW):
    records = json.loads(Path(raw, "course/contests.json").read_text())
    return pd.DataFrame([
        dict(cartoon=r["contest_id"], metadata_available=r["metadata"] is not None,
             descriptions=len((r["metadata"] or {}).get("image_descriptions", [])))
        for r in records
    ]).set_index("cartoon")


def audit_course(raw=RAW):
    """Read every original CSV once. Never repair or discard rows in this audit."""
    cache = Path("data/interim/eda/course_audit.parquet")
    if cache.exists():
        return pd.read_parquet(cache)
    rows = []
    for f in list_summaries(raw).itertuples():
        original = pd.read_csv(f.path)
        clean = read_summary(f.path)
        captions = original.caption.astype("string")
        difference = (original["mean"] - clean.score).abs()
        image = Path(cartoon_path(f.contest, raw))
        try:
            with Image.open(image) as im:
                width, height = im.size
                im.verify()
            image_ok = True
        except (OSError, ValueError):
            width = height = 0
            image_ok = False
        rows.append(dict(
            cartoon=f.contest, captions=len(original), raw_votes=int(original.votes.sum()),
            null_captions=int(captions.isna().sum()),
            blank_captions=int(captions.str.strip().eq("").sum()),
            repeated_text=int(captions.dropna().duplicated().sum()),
            repeated_rows=int(original.drop(columns="rank", errors="ignore").duplicated().sum()),
            votes_off=int((original.votes != original[COUNTS].sum(axis=1)).sum()),
            mean_off=int((difference > 1e-8).sum()),
            large_mean_difference=int((difference > .05).sum()),
            with_rank="rank" in original, image_ok=image_ok, width=width, height=height,
            **{k: v for k, v in allocation_stats(clean.votes, clean.score).items()
               if k not in ["n_captions", "total_votes"]},
        ))
    table = pd.DataFrame(rows).set_index("cartoon").join(course_metadata(raw), validate="one_to_one")
    cache.parent.mkdir(parents=True, exist_ok=True)
    table.to_parquet(cache)
    return table


def sample_flow(raw=RAW):
    all_files = [read_summary(summary_path(f"{c}_lil-KLUCB", raw)) for c in range(635, 660)]
    selected = [read_summary(summary_path(stem, raw)) for stem, _ in UNIFORM.values()]
    return pd.DataFrame([
        dict(stage="25 source tables", cartoons=25, captions=sum(map(len, all_files))),
        dict(stage="22 distinct cartoon sets", cartoons=22, captions=sum(map(len, selected))),
        dict(stage="Usable text", cartoons=22,
             captions=sum(int(frame.caption.map(has_text).sum()) for frame in selected)),
    ])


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
