"""Chapter 3 extension: one curated row per contest of the whole NextML archive (2016-2024).

The core Chapter 3 analysis uses only the 22 uniform-exposure contests (635-659). The
extension (docs/ch3_extension_design.md) reuses its methods on every usable contest. This
module decides which summary file represents each cartoon, its official contest number, its
vote-allocation regime, its news epoch, its submission date (and how sure we are of it) and
the source of its description. Nothing here changes the core Chapter 3 functions.

Regimes (how votes were allocated):
  U   uniform (round robin / random): every caption gets about the same number of votes
  A1  mild adaptive (LilUCB), 510-558
  A2  strong adaptive (KL-LUCB), 559-634 and 660-740
  A3  "floor plus boosted top", 741-895 (seen in the data, not documented)
``regime`` is the documented block (file label and contest range). ``regime_rule`` is the
data-driven check from the vote spread: "U" (equal exposure), "mild" (bounded spread, as in
A1 and A3), "strong" (heavy-tailed, as in A2) or "X" (broken counts). The spread alone cannot
tell A1 from A3; the range does.

Epochs (news periods, from breaks in the caption vocabulary; see the design document):
  P0 2016 campaign | P1 Trump early 2017-18 | P2 Trump late 2019 | P3 COVID acute
  P4 vaccines and reopening 2021 | P5 inflation, Musk, Ukraine 2022 | P6 AI and pop 2023-24
"""

import json
import os
import re

import numpy as np
import pandas as pd
import yaml

from src.data.nextml import COUNTS, RAW, EVEN_EXPOSURE_CONTESTS, load_descriptions, read_summary
from src.utils.stats import gini, zscore_within
from src.utils.text import has_text, n_words

OUT = os.path.join("reports", "ch3_extension")
CONTESTS = os.path.join(OUT, "contests.csv")
# Dates recovered from public sources for contests the repo has no date for (written by the
# Phase 1 date step); used before any interpolation when present.
EXTERNAL_DATES = os.path.join("data", "lexicon", "contest_dates_ext.csv")

BROKEN = {591: "corrupted counts", 592: "corrupted counts", 599: "corrupted counts", 600: "corrupted counts"}
# Earlier cumulative snapshots of the same caption pool (the later file is used, as in EVEN_EXPOSURE_CONTESTS).
SNAPSHOTS = {"643_lil-KLUCB", "646_lil-KLUCB", "655_lil-KLUCB"}
# Contests with two or three files for one caption pool: the file used for each.
PREFERRED = {**{n: f"{n}_RoundRobin" for n in range(510, 520)}, 559: "559_lil-KLUCB"}
LOW_VOTES = 17  # median votes per caption at or below this marks an incomplete snapshot
EPOCHS = [  # (label, first cartoon, last cartoon, name)
    ("P0", 510, 552, "2016 campaign"),
    ("P1", 553, 643, "Trump early (2017-18)"),
    ("P2", 644, 699, "Trump late (2019)"),
    ("P3", 700, 740, "COVID acute (2020)"),
    ("P4", 741, 795, "Vaccines and reopening (2021)"),
    ("P5", 796, 831, "Inflation, Musk, Ukraine (2022)"),
    ("P6", 832, 895, "AI and pop (2023-24)"),
]
EPOCH_NAMES = {label: name for label, _, _, name in EPOCHS}
REGIME_NAMES = {"U": "uniform", "A1": "mild adaptive (LilUCB)", "A2": "strong adaptive (KL-LUCB)",
                "A3": "floor + boosted top"}


def epoch_of(cartoon):
    """News epoch label of a cartoon number."""
    for label, first, last, _ in EPOCHS:
        if first <= cartoon <= last:
            return label
    return None


def regime_block(cartoon, label):
    """Documented allocation block of a chosen file."""
    if label in ("RoundRobin", "Random") or 635 <= cartoon <= 659:
        return "U"
    if label == "LilUCB":
        return "A1"
    return "A3" if cartoon >= 741 else "A2"


def spread_stats(votes, score):
    """Vote-spread statistics of one file (used by ``regime_rule``)."""
    votes = np.asarray(votes, dtype=float)
    low = np.sort(votes)[: max(2, int(0.8 * len(votes)))]
    p90, p10 = np.percentile(votes, [90, 10])
    # A constant score or exposure has no defined rank correlation.
    rho = pd.Series(votes).corr(pd.Series(score), method="spearman") if np.ptp(votes) and np.ptp(score) else np.nan
    return dict(n_captions=len(votes), total_votes=int(votes.sum()), median_votes=float(np.median(votes)),
                gini=gini(votes), gini80=gini(low), p90_p10=p90 / max(p10, 1),
                rho=rho, mean_score=float(np.nanmean(score)))


def regime_rule(s):
    """Data-driven allocation class of one file from ``spread_stats`` (U, mild, strong, X)."""
    if s["mean_score"] < 1.05:
        return "X"
    if s["gini"] < 0.07 and abs(s["rho"]) < 0.1:
        return "U"
    if (s["gini80"] < 0.12 and s["p90_p10"] < 3) or s["gini"] < 0.3:
        return "mild"
    return "strong"


def nextml_summaries(raw=RAW):
    """One row per pinned NextML summary CSV (file stem, contest number, algorithm label, path).

    The extension always reads these files, even where the course export is present: the course
    copies of 510-519 are the LilUCB runs, while the extension uses the RoundRobin runs.
    """
    folder = os.path.join(raw, "nextml", "summaries")
    rows = []
    for name in sorted(os.listdir(folder)):
        if name.endswith(".csv"):
            number, _, label = name[:-4].partition("_")
            rows.append(dict(file=name[:-4], contest=int(number), label=label or None,
                             path=os.path.join(folder, name)))
    return pd.DataFrame(rows)


def chosen_files(raw=RAW):
    """One summary file per cartoon: (cartoon, official, file, label, path, excluded reason)."""
    files = nextml_summaries(raw)
    files = files[~files.file.isin(SNAPSHOTS)]
    by_file = {stem: cartoon for cartoon, (stem, _) in EVEN_EXPOSURE_CONTESTS.items()}
    official = {cartoon: off for cartoon, (_, off) in EVEN_EXPOSURE_CONTESTS.items()}
    rows = []
    for contest, group in files.groupby("contest"):
        stem = PREFERRED.get(contest, group.file.iloc[0])
        if len(group) > 1 and contest not in PREFERRED:
            raise ValueError(f"contest {contest} has several files: {list(group.file)}")
        row = group.set_index("file").loc[stem]
        cartoon = by_file.get(stem, contest)
        rows.append(dict(cartoon=cartoon, official=official.get(cartoon, contest), file=stem,
                         label=row["label"], path=row["path"], excluded=BROKEN.get(contest)))
    out = pd.DataFrame(rows).sort_values("cartoon").reset_index(drop=True)
    if out.cartoon.duplicated().any():
        raise ValueError("two files map to one cartoon")
    return out


def sunday_on_or_before(dates):
    """Snap dates to the Sunday on or before them (contest deadlines are Sunday evenings)."""
    dates = pd.to_datetime(pd.Series(dates)).dt.normalize()
    return dates - pd.to_timedelta((dates.dt.day_of_week + 1) % 7, unit="D")


def nearest_sunday(dates):
    """Snap dates to the nearest Sunday (for interpolated or extrapolated dates)."""
    dates = pd.to_datetime(pd.Series(dates)).dt.normalize()
    shift = (dates.dt.day_of_week + 1) % 7  # days since the last Sunday
    return dates - pd.to_timedelta(np.where(shift <= 3, shift, shift - 7), unit="D")


def official_deadlines(raw=RAW):
    """Official submission deadlines (615-831) as New York dates.

    ``load_official`` keeps the UTC date of the timestamp, which is a Monday for deadlines
    after 8 pm in New York; every deadline is a Sunday in New York time.
    """
    with open(os.path.join(raw, "nextml", "nyc_winners2.json")) as f:
        data = json.load(f)
    rows = []
    for title, entry in data.items():
        cartoon = entry["cartoon"]
        number = int(re.search(r"\d+", title).group())
        if number >= 1000:
            continue
        local = {}
        for key in ["contestSubmissionEndDate", "votingEndDate"]:
            value = cartoon.get(key)
            local[key] = pd.Timestamp(value).tz_convert("America/New_York").tz_localize(None).normalize() if value else pd.NaT
        rows.append(dict(official=number, submission_end=local["contestSubmissionEndDate"],
                         voting_end=local["votingEndDate"]))
    return pd.DataFrame(rows).sort_values("official").reset_index(drop=True)


def known_dates(raw=RAW):
    """Submission deadline (a Sunday, New York time) of every contest dated in the repo.

    615-831: official ``contestSubmissionEndDate`` in New York time ("exact"); 793's is a
    typo (it precedes 792's), replaced by voting end - 14 days, the usual gap ("corrected").
    512-586: the Sunday before the NextML voting start ("derived"; voting opened the day
    after the Sunday deadline, or two days after for the 11 Tuesday starts). Keyed by
    official contest number. External dates (``EXTERNAL_DATES``) fill contests without one.
    """
    off = official_deadlines(raw)
    off["date_quality"] = "exact"
    bad = off["official"] == 793
    off.loc[bad, "submission_end"] = off.loc[bad, "voting_end"] - pd.Timedelta(days=14)
    off.loc[bad, "date_quality"] = "corrected"
    with open(os.path.join(raw, "nextml", "info-510-thru-659.yaml")) as f:
        info = yaml.safe_load(f)
    early = pd.DataFrame([dict(official=int(k), start=pd.Timestamp(str(v["start"]))) for k, v in info.items()])
    early["submission_end"] = sunday_on_or_before(early["start"] - pd.Timedelta(days=1)).to_numpy()
    early["date_quality"] = "derived"
    dates = pd.concat([early.drop(columns="start"), off[["official", "submission_end", "date_quality"]]],
                      ignore_index=True)
    if os.path.exists(EXTERNAL_DATES):
        ext = pd.read_csv(EXTERNAL_DATES, parse_dates=["submission_end"])
        ext = ext[~ext.official.isin(dates.official)][["official", "submission_end", "date_quality"]]
        dates = pd.concat([dates, ext], ignore_index=True)
    return dates.sort_values("official").reset_index(drop=True)


def fill_dates(table, dates):
    """Add ``submission_end`` and ``date_quality`` to a contest table, filling gaps.

    Gaps between two known contests are linearly interpolated on the contest number
    ("interpolated"); contests after the last known one are extrapolated at the median weekly
    pace of the known dates ("approx"); same before the first. Filled dates are snapped to the
    nearest Sunday.
    """
    t = table.merge(dates, on="official", how="left")
    known = t.dropna(subset=["submission_end"])
    x = known["official"].to_numpy(float)
    epoch = pd.Timestamp("2000-01-01")
    y = ((pd.to_datetime(known["submission_end"]) - epoch) / pd.Timedelta(days=1)).to_numpy(float)
    pace = np.median(np.diff(y) / np.diff(x))
    miss = t["submission_end"].isna()
    xi = t.loc[miss, "official"].to_numpy(float)
    yi = np.interp(xi, x, y)
    yi = np.where(xi > x.max(), y[-1] + (xi - x.max()) * pace, yi)
    yi = np.where(xi < x.min(), y[0] - (x.min() - xi) * pace, yi)
    t.loc[miss, "submission_end"] = nearest_sunday(epoch + pd.to_timedelta(np.round(yi), unit="D")).to_numpy()
    inside = (xi > x.min()) & (xi < x.max())
    t.loc[miss, "date_quality"] = np.where(inside, "interpolated", "approx")
    t["submission_end"] = pd.to_datetime(t["submission_end"])
    t["sub_start"] = t["submission_end"] - pd.Timedelta(days=6)
    return t


def contest_table(raw=RAW):
    """The curated contest table (slow: reads every chosen summary file once)."""
    table = chosen_files(raw)
    stats = [spread_stats(*read_summary(p)[["votes", "score"]].T.to_numpy()) for p in table.path]
    table = pd.concat([table, pd.DataFrame(stats)], axis=1)
    table["regime"] = [regime_block(c, lab) for c, lab in zip(table.cartoon, table.label)]
    table["regime_rule"] = [regime_rule(s) for s in stats]
    expected = table["regime"].map({"U": "U", "A1": "mild", "A2": "strong", "A3": "mild"})
    table["regime_agrees"] = table["regime_rule"] == expected
    table["epoch"] = table["cartoon"].map(epoch_of)
    table["low_votes"] = table["median_votes"] <= LOW_VOTES
    table = fill_dates(table, known_dates(raw))
    desc = load_descriptions(raw)
    table["description_source"] = table["cartoon"].map(desc["description_source"])
    no_desc = table["description_source"].isna() | table["cartoon"].isin([605, 890])
    table.loc[no_desc, "description_source"] = pd.NA  # 605's image is a copy of 607's, 890 is broken
    table.loc[table["excluded"].isna() & (table["regime_rule"] == "X"), "excluded"] = "corrupted counts"
    return table.drop(columns="path")


def load_contests(path=CONTESTS):
    """Read the saved contest table (written by ``python -m src.scripts.ch3x_contests``)."""
    return pd.read_csv(path, parse_dates=["submission_end", "sub_start"])


def load_all(contests=None, raw=RAW, include_excluded=False):
    """Caption-level table of every usable contest, like ``load_even_exposure`` for the whole archive.

    Votes, score and SE are recomputed from the counts (``read_summary``); captions without
    any letter or digit are dropped. ``caption_id`` = "<file>:<row>" is the join key. ``z``
    is the within-cartoon z-score (only meaningful for uniform contests). Contest columns
    (regime, epoch, dates, flags) are attached.
    """
    contests = load_contests() if contests is None else contests
    if not include_excluded:
        contests = contests[contests["excluded"].isna()]
    frames = []
    for row in contests.itertuples():
        df = read_summary(os.path.join(raw, "nextml", "summaries", row.file + ".csv"))
        frames.append(df.assign(cartoon=row.cartoon, official=row.official, file=row.file))
    df = pd.concat(frames, ignore_index=True)
    df = df[df["caption"].map(has_text)].reset_index(drop=True)
    df["caption_id"] = df["file"] + ":" + df["source_row"].astype(str)
    df["z"] = zscore_within(df["score"], df["cartoon"])
    df["n_words"] = df["caption"].map(n_words)
    keep = ["cartoon", "regime", "epoch", "submission_end", "sub_start", "date_quality", "low_votes",
            "description_source"]
    df = df.merge(contests[keep], on="cartoon", how="left", validate="many_to_one")
    cols = ["caption_id", "cartoon", "official", "file", "source_row", "caption", "multiline", "votes", *COUNTS,
            "score", "se", "z", "n_words", *keep[1:]]
    return df[cols]
