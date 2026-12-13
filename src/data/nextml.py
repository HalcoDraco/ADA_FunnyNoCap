"""Load and curate the NextML New Yorker Caption Contest data (raw files: ``data/raw``).

Identifiers used across the project:
  file       stem of a NextML vote-summary CSV, ``summaries/<n>[_<algorithm>].csv``.
  cartoon    NextML number of the cartoon *image*; also the key of the Hessel et al. and
             GPT-4o descriptions. Equal to the file number except where noted in EVEN_EXPOSURE_CONTESTS.
  official   The New Yorker's contest number (needed for dates). It differs from the NextML
             number for files 644-659 (verified by locating the official finalists).
"""

import glob
import json
import os
import re

import numpy as np
import pandas as pd

from src.utils.stats import allocation_stats, zscore_within
from src.utils.text import has_text, n_words

RAW = os.path.join("data", "raw")
COUNTS = ["not_funny", "somewhat_funny", "funny"]

# P2 reference sets with approximately even observed exposure, keyed by cartoon.
# The upstream KLUCB labels do not establish a uniform allocation mechanism.
# cartoon -> (summary file stem, official contest number).
# - 644/647/656 are later cumulative snapshots of 643/646/655 (same captions, every count
#   >= the earlier file), so the later, larger snapshot is used for those cartoons.
# - 657.csv holds the captions of cartoon 656; the image 657.jpg has no caption data.
# - Official contests 646, 656 and 659 have no caption data in the repo.
EVEN_EXPOSURE_CONTESTS = {
    635: ("635_lil-KLUCB", 635), 636: ("636_lil-KLUCB", 636), 637: ("637_lil-KLUCB", 637),
    638: ("638_lil-KLUCB", 638), 639: ("639_lil-KLUCB", 639), 640: ("640_lil-KLUCB", 640),
    641: ("641_lil-KLUCB", 641), 642: ("642_lil-KLUCB", 642), 643: ("644_lil-KLUCB", 643),
    645: ("645_lil-KLUCB", 644), 646: ("647_lil-KLUCB", 645), 648: ("648_lil-KLUCB", 647),
    649: ("649_lil-KLUCB", 648), 650: ("650_lil-KLUCB", 649), 651: ("651_lil-KLUCB", 650),
    652: ("652_lil-KLUCB", 651), 653: ("653_lil-KLUCB", 652), 654: ("654_lil-KLUCB", 653),
    655: ("656_lil-KLUCB", 654), 656: ("657_lil-KLUCB", 655), 658: ("658_lil-KLUCB", 657),
    659: ("659_lil-KLUCB", 658),
}
# Contest 540 was run with random sampling only and has a full caption pool.
RANDOM_CONTESTS = {540: ("540_Random", 540)}


def list_summaries(raw=RAW):
    """One row per summary CSV: file stem, NextML contest number, algorithm label, path."""
    rows = []
    course = glob.glob(os.path.join(raw, "course", "data", "*.csv"))
    paths = course or glob.glob(os.path.join(raw, "nextml", "summaries", "*.csv"))
    for path in sorted(paths):
        stem = os.path.basename(path)[:-4]
        number, _, label = stem.partition("_")
        rows.append(dict(file=stem, contest=int(number), label=label or None, path=path))
    return pd.DataFrame(rows)


def summary_path(stem, raw=RAW):
    """Prefer the supplied course data; extra contests can come from pinned NextML files."""
    course = os.path.join(raw, "course", "data", stem.split("_")[0] + ".csv")
    return course if os.path.exists(course) else os.path.join(raw, "nextml", "summaries", stem + ".csv")


def read_summary(path):
    """Read one summary CSV with votes, score and standard error recomputed from the counts.

    Columns: caption, multiline, not_funny, somewhat_funny, funny, votes, score, se.
    ``score`` is the mean rating (unfunny=1, somewhat=2, funny=3) and ``se`` its standard
    error with NextML's formula (their ``precision`` column). Recomputing fixes the
    off-by-one ``votes`` and stale ``mean`` values found in some files from 665 on.
    Whitespace is collapsed; ``multiline`` flags entries that contained line breaks (some
    pack several alternative captions into one entry).
    """
    original = pd.read_csv(path)
    df = original[["caption"] + COUNTS].copy()
    df["source_row"] = np.arange(len(df))
    for old, new in [("mean", "raw_mean"), ("votes", "raw_votes"), ("precision", "raw_precision")]:
        df[new] = original[old]
    caption = df["caption"].astype("string")
    df.insert(1, "multiline", caption.str.contains("\n").fillna(False).astype(bool))
    df["caption"] = caption.str.replace(r"\s+", " ", regex=True).str.strip()
    n = df[COUNTS].sum(axis=1)
    s1 = df["not_funny"] + 2 * df["somewhat_funny"] + 3 * df["funny"]
    s2 = df["not_funny"] + 4 * df["somewhat_funny"] + 9 * df["funny"]
    valid = (df[COUNTS].notna().all(axis=1) & np.isfinite(df[COUNTS]).all(axis=1)
             & df[COUNTS].ge(0).all(axis=1) & df[COUNTS].mod(1).eq(0).all(axis=1))
    df["votes"] = n.where(valid)
    df["score"] = (s1 / n.where(n > 0)).where(valid)
    # A single rating defines a mean, but cannot estimate its standard error.
    denominator = ((n - 1) * n).where(valid & n.gt(1))
    df["se"] = np.sqrt(np.maximum(1, s2 - s1**2 / n.where(n > 0)) / denominator)
    return df


def allocation_table(raw=RAW):
    """Vote-allocation statistics of every summary file (see ``allocation_stats``)."""
    files = list_summaries(raw)
    stats = []
    for path in files.path:
        df = read_summary(path)
        stats.append(allocation_stats(df["votes"], df["score"]))
    return pd.concat([files.drop(columns="path"), pd.DataFrame(stats)], axis=1)


def load_even_exposure(raw=RAW, extra=False):
    """Caption-level table of the approximately even-exposure reference cartoons.

    Drops captions without any letter or digit, and adds the within-cartoon z-score of the
    score (``z``) and the number of words (``n_words``). ``extra=True`` adds contest 540.
    """
    sets = {**EVEN_EXPOSURE_CONTESTS, **(RANDOM_CONTESTS if extra else {})}
    frames = []
    for cartoon, (stem, official) in sets.items():
        df = read_summary(summary_path(stem, raw))
        frames.append(df.assign(cartoon=cartoon, official=official, file=stem))
    df = pd.concat(frames, ignore_index=True)
    df = df[df["caption"].map(has_text)].reset_index(drop=True)
    df["z"] = zscore_within(df["score"], df["cartoon"])
    df["n_words"] = df["caption"].map(n_words)
    cols = ["cartoon", "official", "file", "source_row", "caption", "multiline", "votes", *COUNTS, "score", "se",
            "z", "n_words"]
    return df[cols]


def cartoon_path(cartoon, raw=RAW):
    """Path of the cartoon image (contest 890's file in the repo is a broken placeholder)."""
    course = os.path.join(raw, "course", "images", f"{cartoon}.jpg")
    return course if os.path.exists(course) else os.path.join(raw, "nextml", "cartoons", f"{cartoon}.jpg")


def load_descriptions(raw=RAW):
    """Cartoon descriptions from every source, one row per cartoon.

    ``description`` is the first available of: Hessel et al. human description (with the
    uncanny description appended), GPT-4o description (Zhang et al.), NextML one-liner;
    ``description_source`` records which ("hessel", "gpt4o", "nextml").
    """
    hessel = pd.read_csv(os.path.join(raw, "hessel", "hessel_annotations.csv"))
    hessel = hessel.rename(columns={"contest_number": "cartoon"}).set_index("cartoon")
    hessel = hessel.add_prefix("hessel_")
    gpt = pd.concat([pd.read_json(p, lines=True) for p in
                     sorted(glob.glob(os.path.join(raw, "humor_in_ai", "*.jsonl")))])
    gpt = gpt.rename(columns={"contest_number": "cartoon"}).set_index("cartoon").add_prefix("gpt4o_")
    gpt["gpt4o_entities"] = gpt["gpt4o_entities"].map("|".join)
    oneliner = pd.read_csv(os.path.join(raw, "nextml_legacy", "descriptions.txt"))
    oneliner = oneliner.rename(columns={"contest": "cartoon", "description": "nextml_oneliner"})
    df = hessel.join(gpt, how="outer").join(oneliner.set_index("cartoon"), how="outer")

    sources = {
        "hessel": df["hessel_image_description"] + " " + df["hessel_image_uncanny_description"],
        "gpt4o": df["gpt4o_canny"] + " " + df["gpt4o_uncanny"],
        "nextml": df["nextml_oneliner"],
    }
    df["description"], df["description_source"] = pd.NA, pd.NA
    for name, text in sources.items():
        fill = df["description"].isna() & text.notna()
        df.loc[fill, "description"] = text[fill]
        df.loc[fill, "description_source"] = name
    return df


def load_official(raw=RAW):
    """Official New Yorker contests 615-831: dates and finalist captions (rank 1 = winner)."""
    with open(os.path.join(raw, "nextml", "nyc_winners2.json")) as f:
        data = json.load(f)
    rows = []
    for title, entry in data.items():
        cartoon = entry["cartoon"]
        finalists = sorted(cartoon.get("contestFinalists") or [], key=lambda x: x.get("rating", 9))
        rows.append(dict(
            official=int(re.search(r"\d+", title).group()),
            issue_date=cartoon.get("issueDate"),
            submission_end=(cartoon.get("contestSubmissionEndDate") or "")[:10] or None,
            voting_end=(cartoon.get("votingEndDate") or "")[:10] or None,
            finalists=[x["text"].strip("“”\"' ") for x in finalists],
        ))
    return pd.DataFrame(rows).query("official < 1000").sort_values("official").reset_index(drop=True)
