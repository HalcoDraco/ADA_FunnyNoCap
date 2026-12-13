"""Chapter 3 extension, Q4: checks of the Q3 result (docs/ch3_extension_design.md, "Q4 Checks").

Q3 estimator: ``ch3x_effects.matched_diffs(d, "topical")`` on captions with >= 20 votes (per cartoon,
topical minus plain extreme-vote share in 20 within-cartoon score bins), mean over cartoons.
This module holds the pieces the checks need beyond the shared modules:

- ``score_bins`` / ``fixed_bin_diffs`` / ``permute_within``: the matched estimator with the score
  bins held fixed, vectorised so that labels can be shuffled thousands of times (label-permutation
  null within score bins; randomised labels in the replay);
- ``hyper_draw``, ``replay``: replay of adaptive vote allocation on uniform contests, subsampling
  each caption's real votes without replacement (lil-KLUCB-like, A3-like floor + boosted top, and a
  uniform subsample of the same size as reference);
- ``length_matched``: the matched estimator within (length tercile x score bin) cells.
"""

import numpy as np
import pandas as pd
from scipy import stats

from src.models import ch3x_effects as fx

COUNTS = ["not_funny", "somewhat_funny", "funny"]
REWARD = np.array([0.0, 0.5, 1.0])  # rating 1/2/3 mapped to [0, 1] for the bandit bounds


# --------------------------------------------------------------------------------------------
# Matched estimator with fixed score bins (permutations)
# --------------------------------------------------------------------------------------------


def score_bins(score, contest, bins=fx.BINS):
    """Within-contest score bin of each row, exactly as ``ch3x_effects._matched_one`` forms them
    (``pd.qcut`` of the first-method rank into ``bins`` bins); pass group + plain rows only."""
    s = pd.Series(np.asarray(score, float))
    c = pd.Series(np.asarray(contest))

    def one(x):
        if len(x) < 2:
            return pd.Series(0, index=x.index)
        return pd.Series(pd.qcut(x.rank(method="first"), bins, labels=False), index=x.index)
    return s.groupby(c, sort=False).transform(one).to_numpy(np.int64)


class FixedBins:
    """Cells (contest x score bin) of the group + plain rows, for repeated label evaluations.

    ``diffs(label)`` returns the per-contest matched difference for a boolean label vector (group =
    True, plain = False) and is identical to ``matched_diffs`` when the bins are those of the
    observed scores (bin differences weighted by the group count, bins with both sides only).
    """

    def __init__(self, contest, bins, polar, n_bins=fx.BINS):
        self.codes, self.contests = pd.factorize(np.asarray(contest), sort=True)
        self.cell = self.codes * n_bins + np.asarray(bins, np.int64)
        self.n_cells = len(self.contests) * n_bins
        self.cell_contest = np.arange(self.n_cells) // n_bins
        self.polar = np.asarray(polar, float)
        self.n_tot = np.bincount(self.cell, minlength=self.n_cells).astype(float)
        self.s_tot = np.bincount(self.cell, self.polar, minlength=self.n_cells)

    def diffs(self, label, min_n=fx.MIN_N):
        label = np.asarray(label, float)
        n_g = np.bincount(self.cell, label, minlength=self.n_cells)
        s_g = np.bincount(self.cell, label * self.polar, minlength=self.n_cells)
        n_p = self.n_tot - n_g
        ok = (n_g > 0) & (n_p > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            d = np.where(ok, s_g / n_g - (self.s_tot - s_g) / n_p, 0.0)
        w = np.where(ok, n_g, 0.0)
        k = len(self.contests)
        num = np.bincount(self.cell_contest, w * d, minlength=k)
        den = np.bincount(self.cell_contest, w, minlength=k)
        n_group = np.bincount(self.codes, label, minlength=k)
        with np.errstate(invalid="ignore", divide="ignore"):
            out = num / den
        out[(n_group < min_n) | (den == 0)] = np.nan
        return pd.Series(out, index=self.contests)


def permute_within(label, strata, rng, stable=None):
    """Labels shuffled within each stratum (counts per stratum kept); ``stable`` = the stable argsort
    of ``strata`` (pass it when calling many times)."""
    label = np.asarray(label)
    stable = np.argsort(strata, kind="stable") if stable is None else stable
    shuffled = np.argsort(np.asarray(strata, float) + rng.random(len(label)))
    out = np.empty_like(label)
    out[shuffled] = label[stable]
    return out


def t_test(values):
    """Mean over cartoons, two-sided t p-value, number of cartoons (NaN dropped)."""
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    if len(v) < 2:
        return np.nan, np.nan, len(v)
    return v.mean(), stats.ttest_1samp(v, 0.0).pvalue, len(v)


# --------------------------------------------------------------------------------------------
# Replay of adaptive allocation (subsampling real votes without replacement)
# --------------------------------------------------------------------------------------------


def hyper_draw(rng, remaining, k):
    """Multivariate hypergeometric draw of ``k`` votes from ``remaining`` counts (..., 3), vectorised."""
    remaining = np.asarray(remaining, np.int64)
    k = np.minimum(np.asarray(k, np.int64), remaining.sum(-1))
    out = np.zeros_like(remaining)
    rest = remaining.sum(-1)
    left = k.copy()
    for j in range(remaining.shape[-1] - 1):
        rest = rest - remaining[..., j]
        out[..., j] = rng.hypergeometric(remaining[..., j], rest, left)
        left = left - out[..., j]
    out[..., -1] = left
    return out


def kl_ucb(mean, n, beta, iters=16):
    """Largest q in [mean, 1] with n * KL(mean, q) <= beta (Bernoulli KL), by bisection."""
    p = np.clip(mean, 1e-9, 1 - 1e-9)
    lo, hi = p.copy(), np.ones_like(p)
    target = beta / np.maximum(n, 1)
    for _ in range(iters):
        q = (lo + hi) / 2
        kl = p * np.log(p / q) + (1 - p) * np.log((1 - p) / np.clip(1 - q, 1e-12, None))
        above = kl > target
        hi = np.where(above, q, hi)
        lo = np.where(above, lo, q)
    return hi


def lil_beta(n, delta=0.1):
    """lil-style exploration threshold log(log2(2 n) / delta): depends on the caption's own count only."""
    return np.log(np.log2(2 * np.maximum(n, 1)) / delta)


def _index(drawn, kind, delta):
    t = drawn.sum(-1)
    mean = (drawn @ REWARD) / np.maximum(t, 1)
    if kind == "klucb":
        return kl_ucb(mean, t, lil_beta(t, delta))
    return mean  # "a3": greedy on the current mean rating


def replay(counts, kind, budget, n_rep, rng, start=3, batch=0.01, delta=0.1):
    """Replay ``n_rep`` allocations of ``budget`` votes over the captions of one contest.

    ``counts``: (N, 3) real counts (not / somewhat / funny), or (n_rep, N, 3) for a different count
    table per replay; a caption never gets more votes than it really had, and each vote it gets is
    drawn without replacement from its own votes. ``budget``: total votes per replay.
    ``kind``: 'klucb' (``start`` votes each, then rounds giving one vote to each of the ``batch``
    share of captions with the highest lil-KL upper confidence bound on the mean rating), 'a3'
    (a floor of ``start`` votes each, then rounds giving one vote to the captions with the highest
    current mean) or 'uniform' (every caption keeps about the share budget/total of its votes).
    Returns drawn counts (n_rep, N, 3).
    """
    counts = np.asarray(counts, np.int64)
    full = np.broadcast_to(counts, (n_rep, *counts.shape[-2:]))
    n = full.sum(-1)  # (n_rep, N): the most votes each caption can get
    if kind == "uniform":
        share = budget / n.sum(1, keepdims=True)
        k = np.floor(n * share + rng.random(n.shape)).astype(np.int64)
        return hyper_draw(rng, full, k)
    drawn = hyper_draw(rng, full, np.full(n.shape, start))
    b = max(1, int(round(batch * n.shape[1])))
    rows = np.arange(n_rep)[:, None]
    index = _index(drawn, kind, delta)
    index[drawn.sum(-1) >= n] = -np.inf
    while True:
        need = budget - drawn.sum((1, 2))
        if (need <= 0).all():
            break
        k = int(min(b, need.max()))
        pick = np.argpartition(-index, k - 1, axis=1)[:, :k]
        active = (np.arange(k)[None, :] < need[:, None]) & np.isfinite(index[rows, pick])
        if not active.any():
            break
        rem = full[rows, pick] - drawn[rows, pick]
        u = rng.random(pick.shape) * rem.sum(-1)
        cat = (u >= rem[..., 0]).astype(np.int64) + (u >= rem[..., 0] + rem[..., 1])
        add = np.zeros_like(rem)
        np.put_along_axis(add, cat[..., None], active[..., None].astype(np.int64), axis=-1)
        drawn[rows, pick] += add
        sub = drawn[rows, pick]
        new = _index(sub, kind, delta)
        new[sub.sum(-1) >= n[rows, pick]] = -np.inf
        index[rows, pick] = new
    return drawn


def spread(votes):
    """Allocation spread of one contest: Gini, median/mean votes, share < 20 votes, median votes."""
    from src.utils.stats import gini
    v = np.asarray(votes, float)
    return dict(gini=gini(v), med_mean=np.median(v) / v.mean(), lt20=float((v < fx.MIN_VOTES).mean()),
                median=float(np.median(v)), mean=float(v.mean()))


# --------------------------------------------------------------------------------------------
# Length-adjusted matching
# --------------------------------------------------------------------------------------------


def length_matched(d, group="topical", min_n=fx.MIN_N, bins=fx.BINS, terciles=3):
    """Matched difference within (length tercile x score bin) cells of each cartoon.

    Length terciles of ``n_words`` (first-method rank) over the group + plain captions of the
    cartoon; inside each tercile the usual ``bins`` score bins (``_matched_one``); tercile results
    are combined with the group counts as weights. Cartoons need ``min_n`` group captions in all.
    """
    keep = (d[group] | d["plain"]).to_numpy()
    sub = pd.DataFrame({"c": d["official"].to_numpy()[keep], "s": d["score"].to_numpy()[keep],
                        "p": d["polar"].to_numpy()[keep], "g": d[group].to_numpy()[keep],
                        "w": d["n_words"].to_numpy()[keep]})
    rows = {}
    for c, g in sub.groupby("c"):
        if g["g"].sum() < min_n:
            continue
        t = pd.qcut(g["w"].rank(method="first"), terciles, labels=False).to_numpy()
        num = den = 0.0
        for k in range(terciles):
            part = g[t == k]
            if part["g"].sum() == 0 or (~part["g"]).sum() == 0:
                continue
            diff, _, w = fx._matched_one(part["s"].to_numpy(), part["p"].to_numpy(), part["g"].to_numpy(), bins)
            if np.isfinite(diff) and w > 0:
                num, den = num + w * diff, den + w
        if den > 0:
            rows[c] = num / den
    return pd.DataFrame({"diff": pd.Series(rows, dtype=float)}).rename_axis("official")
