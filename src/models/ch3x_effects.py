"""Chapter 3 extension: shared estimators for Q2-Q5 (docs/ch3_extension_design.md, "Analyses").

Every comparison is within a cartoon (a group's captions vs the plain captions of the same
drawing), then summarised over cartoons:
- ``matched_diffs``: extreme-vote share difference at equal rating (score bins within the
  cartoon), the core ``project_analysis._matched_polarization`` estimator, with a per-cartoon
  standard error for the meta-analysis;
- ``eb_shrink`` and ``top_share_diffs``: Q2 share in the top 10% by an empirical-Bayes score;
- ``summarize``: mean over cartoons with a t-interval, sign count and a DerSimonian-Laird
  random-effects meta-analysis.
"""

import os

import numpy as np
import pandas as pd
from scipy import stats

from src.models.polarization_checks import COUNTS, score_polar

CAPTIONS = os.path.join("data", "interim", "ch3_extension", "captions.pkl")
MIN_VOTES, MIN_N, BINS, TOP = 20, 5, 20, 0.10
UNIFORM_ANCHOR = tuple(range(635, 660)) + (540,)  # cartoon numbers (design: 635-659 and 540)


def load_captions(path=CAPTIONS):
    """Caption table of the extension (``ch3x_build captions``) with votes, score and polar recomputed."""
    d = pd.read_pickle(path)
    d["votes"], d["score"], d["polar"] = score_polar(d[COUNTS].to_numpy())
    return d


def vote_sample(d, min_votes=MIN_VOTES):
    """Captions with at least ``min_votes`` votes (Q3 and the split-vote check use the same sample)."""
    return d[d["votes"] >= min_votes]


def _matched_one(score, polar, in_group, bins=BINS):
    """Matched difference and its SE for one cartoon (rows = group or plain captions)."""
    b = pd.qcut(pd.Series(score).rank(method="first"), bins, labels=False).to_numpy()
    frame = pd.DataFrame({"b": b, "g": in_group, "p": polar})
    stats_ = frame.groupby(["b", "g"])["p"].agg(["mean", "var", "count"]).unstack("g")
    stats_ = stats_.dropna(subset=[("mean", True), ("mean", False)])
    if stats_.empty:
        return np.nan, np.nan, 0
    w = stats_[("count", True)].to_numpy(float)
    diff = stats_[("mean", True)].to_numpy() - stats_[("mean", False)].to_numpy()
    # a side with < 2 captions in a bin has no variance of its own: use the bin's pooled variance
    pooled = frame.groupby("b")["p"].var().reindex(stats_.index).to_numpy()
    var_g = stats_[("var", True)].to_numpy()
    var_p = stats_[("var", False)].to_numpy()
    var_g = np.where(stats_[("count", True)].to_numpy() < 2, pooled, var_g)
    var_p = np.where(stats_[("count", False)].to_numpy() < 2, pooled, var_p)
    var = (np.nan_to_num(var_g) / stats_[("count", True)].to_numpy()
           + np.nan_to_num(var_p) / stats_[("count", False)].to_numpy())
    wn = w / w.sum()
    return float(np.sum(wn * diff)), float(np.sqrt(np.sum(wn ** 2 * var))), int(w.sum())


def matched_diffs(d, group, min_n=MIN_N, bins=BINS, score=None, polar=None, contest_col="official"):
    """Per cartoon: (group - plain) extreme-vote share at equal rating (``bins`` score bins).

    Same estimator as the core ``_matched_polarization`` (bins over the group + plain captions of
    the cartoon, bin differences weighted by the group's count). ``score``/``polar`` default to
    the columns of ``d`` (pass split-vote halves to override). Returns a frame indexed by contest
    with diff, se, n_group; cartoons with fewer than ``min_n`` group captions are dropped.
    """
    score = d["score"].to_numpy(float) if score is None else np.asarray(score, float)
    polar = d["polar"].to_numpy(float) if polar is None else np.asarray(polar, float)
    keep = (d[group] | d["plain"]).to_numpy()
    sub = pd.DataFrame({"c": d[contest_col].to_numpy()[keep], "s": score[keep], "p": polar[keep],
                        "g": d[group].to_numpy()[keep]})
    rows = {}
    for c, g in sub.groupby("c"):
        if g["g"].sum() < min_n:
            continue
        rows[c] = _matched_one(g["s"].to_numpy(), g["p"].to_numpy(), g["g"].to_numpy(), bins)
    return pd.DataFrame.from_dict(rows, orient="index", columns=["diff", "se", "n_group"]).rename_axis(contest_col)


def eb_shrink(score, se, contest, min_tau2=1e-6):
    """Empirical-Bayes shrunk score within each contest (normal prior, moments).

    shrunk = mu + (score - mu) * tau2 / (tau2 + se^2), with mu the contest mean and
    tau2 = var(score) - mean(se^2) over captions with a finite se. Returns (shrunk, estimable):
    captions with a missing or infinite se (< 2 votes) get NaN; contests where tau2 <= ``min_tau2``
    are not estimable (shrinkage would rank by se, not score): their captions keep the raw score
    and ``estimable`` is False.
    """
    frame = pd.DataFrame({"s": np.asarray(score, float), "se": np.asarray(se, float), "c": np.asarray(contest)})
    frame.loc[~np.isfinite(frame["se"]), ["s", "se"]] = np.nan
    g = frame.groupby("c")
    mu = g["s"].transform("mean")
    tau2 = g["s"].transform("var") - g["se"].transform(lambda x: np.nanmean(x ** 2))
    estimable = (tau2 > min_tau2).to_numpy()
    shrunk = mu + (frame["s"] - mu) * tau2 / (tau2 + frame["se"] ** 2)
    out = np.where(estimable, shrunk, frame["s"])
    return out, estimable


def rank_frame(d, contest_col="official"):
    """Q2 ranking table: ``shrunk`` EB score; drops captions with < 2 votes (no se) and every
    caption of non-estimable contests (tau2 <= 1e-6, design change log). ``attrs['dropped_contests']``
    lists the contests left out."""
    shrunk, ok = eb_shrink(d["score"], d["se"], d[contest_col])
    keep = ok & np.isfinite(shrunk)
    dropped = sorted(set(d.loc[~ok, contest_col]))
    out = d.loc[keep].assign(shrunk=shrunk[keep])
    out.attrs["dropped_contests"] = dropped
    return out


def top_share_diffs(d, group, top=TOP, min_n=MIN_N, rank_col="shrunk", contest_col="official"):
    """Per cartoon: share of the group's captions in the top ``top`` of ALL the cartoon's captions
    (by ``rank_col``) minus the same share for plain captions. Pass ``rank_frame(d)`` (Q2 primary)."""
    rank = d.groupby(contest_col)[rank_col].rank(ascending=False, pct=True, method="first")
    is_top = (rank <= top).to_numpy()
    frame = pd.DataFrame({"c": d[contest_col].to_numpy(), "top": is_top,
                          "g": d[group].to_numpy(), "p": d["plain"].to_numpy()})
    out = {}
    for c, g in frame.groupby("c"):
        n_g, n_p = g["g"].sum(), g["p"].sum()
        if n_g < min_n or n_p == 0:
            continue
        a, b = g.loc[g["g"], "top"].mean(), g.loc[g["p"], "top"].mean()
        # pooled-proportion SE: the unpooled one is ~0 when no group caption reaches the top
        pool = (a * n_g + b * n_p) / (n_g + n_p)
        out[c] = (a - b, np.sqrt(pool * (1 - pool) * (1 / n_g + 1 / n_p)), int(n_g))
    return pd.DataFrame.from_dict(out, orient="index", columns=["diff", "se", "n_group"]).rename_axis(contest_col)


def random_effects(diff, se):
    """DerSimonian-Laird random-effects mean, its SE, tau^2 and two-sided p."""
    diff, se = np.asarray(diff, float), np.asarray(se, float)
    ok = np.isfinite(diff) & np.isfinite(se) & (se > 0)
    diff, se = diff[ok], se[ok]
    if len(diff) < 2:
        return dict(re_mean=np.nan, re_se=np.nan, tau2=np.nan, re_p=np.nan)
    w = 1 / se ** 2
    fixed = np.sum(w * diff) / w.sum()
    q = np.sum(w * (diff - fixed) ** 2)
    tau2 = max(0.0, (q - (len(diff) - 1)) / (w.sum() - np.sum(w ** 2) / w.sum()))
    wr = 1 / (se ** 2 + tau2)
    mean = np.sum(wr * diff) / wr.sum()
    s = np.sqrt(1 / wr.sum())
    return dict(re_mean=mean, re_se=s, tau2=tau2, re_p=2 * stats.norm.sf(abs(mean / s)))


def summarize(per_cartoon, value="diff", se="se"):
    """Mean over cartoons with t-interval and p, sign count, and the random-effects meta-analysis."""
    v = per_cartoon[value].dropna().to_numpy(float)
    n = len(v)
    if n < 2:
        return pd.Series(dict(cartoons=n, mean=v.mean() if n else np.nan))
    m, s = v.mean(), v.std(ddof=1) / np.sqrt(n)
    t = stats.t.ppf(0.975, n - 1)
    out = dict(cartoons=n, mean=m, low=m - t * s, high=m + t * s, p=2 * stats.t.sf(abs(m / s), n - 1),
               above=int((v > 0).sum()))
    if se in per_cartoon:
        out.update(random_effects(per_cartoon[value], per_cartoon[se]))
    return pd.Series(out)


def summarize_by(per_cartoon, contests, by, value="diff", se="se", contest_col="official"):
    """``summarize`` for each level of a contest attribute (e.g. regime, epoch), plus 'all'.

    ``contests``: contest table with ``contest_col`` as a column or as the index.
    """
    table = contests if contests.index.name == contest_col else contests.set_index(contest_col)
    joined = per_cartoon.join(table[[by]], how="left")
    if joined[by].isna().any():
        raise ValueError(f"{int(joined[by].isna().sum())} cartoons have no '{by}' in the contest table")
    rows = {"all": summarize(joined, value, se)}
    for level, g in joined.groupby(by):
        rows[level] = summarize(g, value, se)
    return pd.DataFrame(rows).T.rename_axis(by)


def anchor_mask(d, cartoon_col="cartoon"):
    """Captions of the uniform anchor (cartoons 635-659 and 540; not the whole regime U)."""
    return d[cartoon_col].isin(UNIFORM_ANCHOR).to_numpy()
