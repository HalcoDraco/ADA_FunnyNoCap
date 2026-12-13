"""Chapter 3 extension: POST HOC sensitivity of Q2 / Q3 to the human check of the lexicon.

docs/ch3_extension_design.md, change log "Human check (13 Dec 2026)", bullet "Sensitivity (post hoc,
labelled as such; no threshold was pre-registered)", and "Human check, adjudication (13 Dec 2026)"
(headline = adjudicated label; the earlier strict-label runs are kept as separate rows):
  (a) disattenuation bound: topical - plain differences divided by the human in-window precision;
  (b) Q2 / Q3 without topics whose human precision is < 0.75;
  (c) Q2 / Q3 without every topic with at least one human-rejected in-window match.

This module holds the small, testable pieces (precision from the validation sample, drop sets,
disattenuation, the two ways of removing topics); ``src/scripts/ch3x_human_sensitivity.py`` runs the
Q2 / Q3 estimators of ``ch3x_effects`` on the whole archive with them.

Human labels (``data/lexicon/validation_ext_sample.csv``, rows with stratum ``inwin:<topic>``):
``label_check_1`` / ``label_check_2`` are the two reviewers' topic sets (";"-separated, "none" = no
topic) and ``label_check`` the adjudicated label (agreed label, or the team's adjudication of a
disagreement). A row is correct if its stratum topic is in the label; adjudicated = in
``label_check`` (headline), strict = both reviewers keep it, lenient = at least one does.
"""

import numpy as np
import pandas as pd

PREFIX = "inwin:"
THRESHOLD = 0.75  # (b): post hoc, no threshold was pre-registered


def _keeps(labels, topics):
    """Boolean array: topic t is in the ";"-separated label (empty / "none" = no topic)."""
    return np.array([t in str(lab).split(";") for lab, t in zip(labels, topics)], dtype=bool)


def human_rows(sample, prefix=PREFIX):
    """``inwin:<topic>`` rows with topic, kept_1, kept_2, adjudicated, strict, lenient and kept_llm columns."""
    s = sample[sample["stratum"].astype(str).str.startswith(prefix)].copy()
    s["topic"] = s["stratum"].str[len(prefix):]
    s["kept_1"] = _keeps(s["label_check_1"], s["topic"])
    s["kept_2"] = _keeps(s["label_check_2"], s["topic"])
    s["kept_llm"] = _keeps(s["label"], s["topic"])
    s["adjudicated"] = _keeps(s["label_check"], s["topic"])
    s["strict"] = s["kept_1"] & s["kept_2"]
    s["lenient"] = s["kept_1"] | s["kept_2"]
    return s


def topic_precision(rows):
    """Per topic: checked rows, adjudicated / strict / lenient / LLM precision and the number of
    adjudicated and strict rejections."""
    g = rows.groupby("topic")
    out = pd.DataFrame({"checked": g.size(), "adjudicated": g["adjudicated"].mean(), "strict": g["strict"].mean(),
                        "lenient": g["lenient"].mean(), "llm": g["kept_llm"].mean(),
                        "rejected_adjudicated": g["adjudicated"].apply(lambda x: int((~x).sum())),
                        "rejected_strict": g["strict"].apply(lambda x: int((~x).sum()))})
    return out


def pooled_precision(per_topic, sizes, col="adjudicated", topics=None, prefix=PREFIX):
    """Pooled in-window precision over ``topics`` (default: all of ``per_topic``).

    weighted: sum_t N_t p_t / sum_t N_t with N_t = ``sizes[prefix + t]`` (in-window tagged count of
    the topic, as the LLM score); unweighted: mean of p_t over topics. Returns (weighted, unweighted).
    """
    p = per_topic[col] if topics is None else per_topic.loc[list(topics), col]
    w = np.array([sizes[f"{prefix}{t}"] for t in p.index], float)
    return float(np.sum(w * p.to_numpy()) / w.sum()), float(p.mean())


def drop_sets(per_topic, col="adjudicated", threshold=THRESHOLD):
    """(b) topics with ``col`` precision < threshold; (c) topics with >= 1 rejection under the same
    label (column ``rejected_<col>``). Sorted lists. ``col``: "adjudicated" (headline) or "strict"."""
    low = sorted(per_topic.index[per_topic[col] < threshold])
    rejected = sorted(per_topic.index[per_topic[f"rejected_{col}"] > 0])
    return low, rejected


def disattenuate(value, precision):
    """Topical - plain difference divided by the precision.

    If a share 1 - p of the topical captions is wrongly tagged and those behave like plain captions,
    observed = p * true + (1 - p) * 0, so true = observed / p. A bound under that assumption; recall
    (topical captions counted as plain) is not corrected and the uncertainty of p is not propagated.
    """
    if not 0 < precision <= 1:
        raise ValueError(f"precision must be in (0, 1], got {precision}")
    return value / precision


def mixed_precision(news_precision, share_news_only):
    """Caption-level precision when only captions whose sole topical match is a news_event topic can be
    wrong (persistent matches, not human-checked, taken as correct): 1 - share_news_only * (1 - p)."""
    return 1 - share_news_only * (1 - news_precision)


def exclude_captions(topical, plain, hit):
    """Captions matched by a dropped topic (``hit``) leave both groups (Q4 "without Trump" style:
    for the matched estimator this equals dropping the rows; for Q2 the ranking pool is unchanged)."""
    hit = np.asarray(hit, bool)
    return np.asarray(topical, bool) & ~hit, np.asarray(plain, bool) & ~hit


def topical_composition(frame):
    """Shares of topical captions with a news_event match only, a persistent match only, or both
    (``frame``: caption groups with topical, news_event, persistent_politics, persistent_issue)."""
    t = frame[frame["topical"]]
    news = t["news_event"].to_numpy(bool)
    pers = (t["persistent_politics"] | t["persistent_issue"]).to_numpy(bool)
    n = len(t)
    return dict(topical=n, news_only=float((news & ~pers).mean()) if n else np.nan,
                persistent_only=float((pers & ~news).mean()) if n else np.nan,
                both=float((news & pers).mean()) if n else np.nan,
                any_news=float(news.mean()) if n else np.nan)
