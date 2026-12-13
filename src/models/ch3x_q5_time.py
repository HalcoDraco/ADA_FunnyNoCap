"""Chapter 3 extension, Q5: does the effect change over time, and does the extension code reproduce the core?

Helpers for ``src/scripts/ch3x_q5_time.py`` (design docs/ch3_extension_design.md, "Q5 Time and the
core" and change log):
- ``window_groups``: topical / plain flags for one step of the core -> extension path on 635-659
  (which topics, date gate on or off, which topics keep a caption out of ``plain``);
- ``cell_summaries``: ``ch3x_effects.summarize`` per cell of one or more contest attributes
  (e.g. epoch x regime), keeping cells with enough cartoons;
- ``as_reference``: another group as the reference instead of plain (for the Q2/Q3 estimators);
- ``meta_regression``: per-cartoon effects on time (and regime indicators), random-effects weights
  1 / (se^2 + tau^2) with tau^2 by the method of moments on the residuals (descriptive only);
- ``topical_shares`` / ``top_topics``: what "topical" means in each period (counts only).
All regime / epoch differences are descriptive.
"""

import numpy as np
import pandas as pd
from scipy import stats

from src.models import ch3x_effects as fx

COVID_TOPICS = ("covid", "covid_vaccine")  # COVID super-event (remote_work is exploratory: never topical)
COVID_EPOCHS = ("P3", "P4")
KINDS = ("news_event", "persistent_politics", "persistent_issue")
REGIME_ORDER = ("U", "A1", "A2", "A3")
EPOCH_ORDER = ("P0", "P1", "P2", "P3", "P4", "P5", "P6")
REGIME_COLORS = {"U": "#257DE0", "A1": "#00B894", "A2": "#F2A600", "A3": "#EE7FAC"}  # validated CVD-safe
REGIME_MARKERS = {"U": "o", "A1": "s", "A2": "D", "A3": "^"}  # secondary encoding
GROUP_COLORS = {"topical": "#E07A5F", "plain": "#8D99AE", "image": "#3D405B", "free": "#F2CC8F",
                "control": "#81B29A"}
KIND_COLORS = {"news_event": "#E07A5F", "persistent_politics": "#3D405B", "persistent_issue": "#81B29A"}


def window_groups(tags, inside, topical_topics, plain_topics, gate=True):
    """Topical and plain flags for one decomposition step.

    topical: a match of ``topical_topics`` (in window if ``gate``, any date otherwise);
    plain: no match of ``plain_topics`` at any date. A caption can be neither (out of window,
    or matched only by topics that are not topical).
    """
    src = inside if gate else tags
    topical = src[list(topical_topics)].any(axis=1).to_numpy()
    plain = ~tags[list(plain_topics)].any(axis=1).to_numpy()
    return topical, plain


def cell_summaries(per_cartoon, contests, keys, min_cartoons=fx.MIN_N, value="diff", se="se",
                   contest_col="official"):
    """``fx.summarize`` per cell of the contest attributes ``keys``; cells with < ``min_cartoons`` are dropped."""
    table = contests if contests.index.name == contest_col else contests.set_index(contest_col)
    joined = per_cartoon.join(table[list(keys)], how="left")
    rows = []
    for cell, g in joined.groupby(list(keys)):
        if len(g) < min_cartoons:
            continue
        cell = cell if isinstance(cell, tuple) else (cell,)
        rows.append({**dict(zip(keys, cell)), **fx.summarize(g, value, se).to_dict()})
    return pd.DataFrame(rows)


def as_reference(d, group, reference, keep=("official", "score", "polar")):
    """Narrow frame where ``reference`` captions play the role of ``plain`` for ``group``.

    Columns ``keep`` + ``g`` (the group) + ``plain`` (reference and not in the group); all rows are
    kept, so ``fx.top_share_diffs`` still ranks a caption among all captions of its cartoon.
    Use with ``fx.matched_diffs(frame, "g")`` or ``fx.top_share_diffs(frame, "g")``.
    """
    g = d[group].to_numpy()
    frame = pd.DataFrame({c: d[c].to_numpy() for c in keep})
    frame["g"], frame["plain"] = g, d[reference].to_numpy() & ~g
    return frame


def meta_regression(y, se, X, names):
    """Random-effects meta-regression (method-of-moments residual tau^2), descriptive.

    Fits y = X b with weights 1/se^2, estimates tau^2 = max(0, (Q_E - (k - p)) / (sum w - tr((X'WX)^-1 X'W^2X))),
    refits with weights 1 / (se^2 + tau^2). Returns (coefficient table, dict with tau2, Q_E, k).
    """
    y, se, X = np.asarray(y, float), np.asarray(se, float), np.asarray(X, float)
    ok = np.isfinite(y) & np.isfinite(se) & (se > 0) & np.isfinite(X).all(axis=1)
    y, se, X = y[ok], se[ok], X[ok]
    k, p = X.shape
    w = 1 / se ** 2
    xtw = X.T * w
    b = np.linalg.solve(xtw @ X, xtw @ y)
    q_e = float(np.sum(w * (y - X @ b) ** 2))
    denom = w.sum() - np.trace(np.linalg.solve(xtw @ X, (X.T * w ** 2) @ X))
    tau2 = max(0.0, (q_e - (k - p)) / denom)
    wr = 1 / (se ** 2 + tau2)
    xtw = X.T * wr
    cov = np.linalg.inv(xtw @ X)
    b = cov @ (xtw @ y)
    s = np.sqrt(np.diag(cov))
    z = b / s
    table = pd.DataFrame({"term": names, "coef": b, "se": s, "low": b - 1.96 * s, "high": b + 1.96 * s,
                          "p": 2 * stats.norm.sf(np.abs(z))})
    return table, dict(tau2=tau2, q_e=q_e, k=k)


def topical_shares(d, columns, contest_col="official"):
    """Per contest: share of all captions flagged by each column (rows = contests)."""
    return d.groupby(contest_col)[list(columns)].mean()


def top_topics(inside, epoch, topics, n=5):
    """Per epoch: the ``n`` topics with most in-window caption matches (topic, captions)."""
    counts = inside[list(topics)].groupby(np.asarray(epoch)).sum()
    rows = []
    for e, row in counts.iterrows():
        for rank, (topic, c) in enumerate(row.sort_values(ascending=False).head(n).items(), 1):
            if c > 0:
                rows.append(dict(epoch=e, rank=rank, topic=topic, captions=int(c)))
    return pd.DataFrame(rows)
