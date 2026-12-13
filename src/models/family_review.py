"""Reproducible, rating-hidden semantic checks of the main caption families."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.eda import REFERENCE, EXTENSION, RANDOM, label_cohorts

QUOTAS = {EXTENSION: 20, REFERENCE: 2, RANDOM: 2}
REVIEW = Path("reports/review/family_review.csv")


def select_families(candidates, seed=42):
    """Sample without replacement within source groups, using family size as the weight."""
    candidates = candidates.sort_values(["cartoon", "cluster"])
    selected = []
    for cohort, number in QUOTAS.items():
        group = candidates[candidates.cohort.eq(cohort)]
        if group.empty:
            continue
        positions = np.random.RandomState(seed).choice(len(group), size=min(number,len(group)),
            replace=False, p=group["size"].to_numpy(dtype=float)/group["size"].sum())
        selected.append(group.iloc[positions])
    return pd.concat(selected, ignore_index=True)


def prepare(bundle, cache):
    """Save complete sampled families and blank review fields; preserve existing judgements."""
    if REVIEW.exists():
        return pd.read_csv(REVIEW, keep_default_na=False)
    bundle, cache = Path(bundle), Path(cache)
    manifest = json.loads((bundle / "manifest.json").read_text())
    candidates = []
    for part in manifest["parts"]:
        frame = label_cohorts(pd.read_parquet(cache / "family_inputs" / f"{part['cartoon']}.parquet",
                                            columns=["cluster", "cohort"]))
        sizes = frame.groupby("cluster").size()
        sizes = sizes[sizes.gt(1)]
        if len(sizes):
            candidates.append(pd.DataFrame(dict(cluster=sizes.index, size=sizes.values,
                cartoon=part["cartoon"], cohort=str(frame.cohort.iloc[0]))))
    candidates = pd.concat(candidates, ignore_index=True)
    selected = select_families(candidates)
    selected.insert(0, "case_id", range(1, len(selected)+1))
    captions, ids = [], []
    for row in selected.itertuples():
        labels = pd.read_parquet(cache / "assignments" / f"{row.cartoon}.parquet",
                                 columns=["caption_id", "cluster"])
        text = pd.read_parquet(bundle / "inputs" / f"{row.cartoon}.parquet",
                               columns=["caption_id", "caption"])
        group = text[text.caption_id.isin(labels.loc[labels.cluster.eq(row.cluster), "caption_id"])]
        captions.append("\n".join(group.caption))
        ids.append("\n".join(group.caption_id))
    selected["captions"], selected["caption_ids"] = captions, ids
    for column in ["proposed_label", "reason", "human_label", "reviewer"]:
        selected[column] = ""
    REVIEW.parent.mkdir(parents=True, exist_ok=True)
    selected.to_csv(REVIEW, index=False)
    details = dict(seed=42, replacement=False, weights="family size", quotas=QUOTAS,
        family_pool="Main average-linkage cut; families of at least two captions",
        candidate_families=candidates.groupby("cohort").size().to_dict(),
        candidate_captions=candidates.groupby("cohort")["size"].sum().to_dict(),
        sampled_families=len(selected), sampled_captions=int(selected["size"].sum()),
        note="Weights favour larger families. Quotas are deliberate; unweighted label counts are not population purity estimates.")
    (REVIEW.parent / "sampling.json").write_text(json.dumps(details, indent=2) + "\n")
    return selected


def summary():
    """Use confirmed assessments where available, recording confirmation counts separately."""
    frame = pd.read_csv(REVIEW, keep_default_na=False)
    frame["label"] = frame.human_label.where(frame.human_label.ne(""), frame.proposed_label)
    return frame.groupby("cohort", sort=False).agg(
        Families=("case_id", "size"), Captions=("size", "sum"),
        Same_punchline=("label", lambda s: s.eq("same_punchline").sum()),
        Contrastive=("label", lambda s: s.eq("shared_topic_only").sum()),
        Uncertain=("label", lambda s: s.eq("uncertain").sum()),
        Human_confirmed=("human_label", lambda s: s.ne("").sum()))
