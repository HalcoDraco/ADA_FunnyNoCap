"""Chapter 3 extension: scoring the human check of the extension lexicon.

Rules (docs/ch3_extension_design.md, change log "Human check" and "Human check, adjudication",
13 Dec 2026):
- each checked row was sampled as an in-window match of one news_event topic (stratum
  ``inwin:<topic>``); it is *correct* when that topic is in the human label;
- headline: the *adjudicated* label (``label_check``: the agreed label, or the team's
  adjudication where the two reviewers disagree);
- two reviewers: the *strict* bound counts a row as correct only if both keep the topic, the
  *lenient* bound if either keeps it (bounds of the reviewer disagreement; the adjudicated
  label lies between them);
- pooled precision = sum_t w_t p_t / sum_t w_t over topics, with p_t the share of correct rows
  of topic t and w_t the topic's in-window tagged count (weighted) or 1 (unweighted);
- 95% interval: stratified bootstrap, rows resampled with replacement within each topic;
- agreement: raw percent agreement and Cohen's kappa.
Pure functions; reading and writing files is in ``src/scripts/ch3x_human.py``.
"""

import numpy as np
import pandas as pd

N_DRAWS, SEED, LEVEL = 2000, 2026, 0.95


def label_set(label):
    """Set of topics of a ';'-joined label ('none' or '' = empty set)."""
    return {p.strip() for p in str(label).split(";") if p.strip() and p.strip() != "none"}


def topic_kept(labels, topics):
    """Boolean array: row i's own topic ``topics[i]`` is in ``labels[i]``."""
    return np.array([t in label_set(lab) for lab, t in zip(labels, topics)], dtype=bool)


def bounds(kept_1, kept_2):
    """Strict (both reviewers keep the topic) and lenient (either keeps it) row correctness."""
    k1, k2 = np.asarray(kept_1, dtype=bool), np.asarray(kept_2, dtype=bool)
    return k1 & k2, k1 | k2


def topic_precision(correct, topics):
    """Per topic: share of correct rows (``precision``) and number of rows (``n``)."""
    d = pd.DataFrame({"topic": np.asarray(topics), "c": np.asarray(correct, dtype=float)})
    g = d.groupby("topic", sort=True)["c"]
    return pd.DataFrame({"precision": g.mean(), "n": g.size()})


def pooled(prec, weights=None):
    """Weighted mean of per-topic precisions (Series or DataFrame with topics as columns).

    ``weights``: Series topic -> weight (e.g. in-window tagged count); None = equal weights.
    Topics without a weight get weight 0.
    """
    topics = prec.index if isinstance(prec, pd.Series) else prec.columns
    w = pd.Series(1.0, index=topics) if weights is None else pd.Series(weights, dtype=float).reindex(topics).fillna(0.0)
    if isinstance(prec, pd.Series):
        return float((prec * w).sum() / w.sum())
    return prec.to_numpy() @ w.to_numpy() / w.sum()


def bootstrap_topic_means(values, topics, n_draws=N_DRAWS, seed=SEED):
    """Stratified bootstrap of per-topic means.

    ``values``: dict name -> row array (e.g. strict / lenient / LLM correctness of the same rows).
    The same resampled rows are used for every name (paired comparison). Returns dict
    name -> DataFrame (n_draws x topics, topics sorted), deterministic for a given seed.
    """
    topics = np.asarray(topics)
    names = list(values)
    arrays = {k: np.asarray(v, dtype=float) for k, v in values.items()}
    rng = np.random.default_rng(seed)
    out = {k: {} for k in names}
    for t in sorted(set(topics)):
        pos = np.flatnonzero(topics == t)
        idx = pos[rng.integers(0, len(pos), size=(n_draws, len(pos)))]
        for k in names:
            out[k][t] = arrays[k][idx].mean(axis=1)
    return {k: pd.DataFrame(v) for k, v in out.items()}


def interval(draws, level=LEVEL):
    """Percentile interval (low, high) of bootstrap draws."""
    a = (1 - level) / 2
    return float(np.quantile(draws, a)), float(np.quantile(draws, 1 - a))


def cohen_kappa(a, b):
    """Cohen's kappa of two label sequences (any hashable labels); nan if chance agreement is 1."""
    a, b = pd.Series(list(a)).astype(str), pd.Series(list(b)).astype(str)
    if len(a) != len(b) or len(a) == 0:
        raise ValueError("label sequences must be non-empty and of equal length")
    po = float((a.to_numpy() == b.to_numpy()).mean())
    pa, pb = a.value_counts(normalize=True), b.value_counts(normalize=True)
    pe = float(pa.mul(pb.reindex(pa.index).fillna(0.0)).sum())
    return np.nan if np.isclose(pe, 1.0) else (po - pe) / (1 - pe)


def agreement(a, b):
    """Raw percent agreement and Cohen's kappa of two label sequences."""
    a, b = list(a), list(b)
    return dict(n=len(a), percent_agreement=float(np.mean([x == y for x, y in zip(a, b)])), kappa=cohen_kappa(a, b))


def coverage(checked, unchecked):
    """Caption counts by validation status, from two boolean arrays of the same captions.

    ``checked``: caption has an in-window match of a human-checked topic; ``unchecked``: of a
    topic validated by the LLM only. Returns counts and shares of the captions with either.
    """
    c, u = np.asarray(checked, dtype=bool), np.asarray(unchecked, dtype=bool)
    n = {"human-checked topics only": int((c & ~u).sum()), "both": int((c & u).sum()),
         "LLM-only topics only": int((~c & u).sum())}
    total = sum(n.values())
    rows = [dict(category=k, captions=v, share=v / total if total else np.nan) for k, v in n.items()]
    rows.append(dict(category="any human-checked topic", captions=n["human-checked topics only"] + n["both"],
                     share=(n["human-checked topics only"] + n["both"]) / total if total else np.nan))
    rows.append(dict(category="total", captions=total, share=1.0 if total else np.nan))
    return pd.DataFrame(rows)


def md_table(df, floatfmt="{:.3f}"):
    """Markdown table of a DataFrame (no external dependency)."""
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else floatfmt.format(v)
        return str(v)
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines) + "\n"
