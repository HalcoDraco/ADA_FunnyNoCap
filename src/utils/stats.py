"""Statistics shared by the analyses: vote allocation, reliability, variance decomposition."""

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr


def gini(x):
    """Gini coefficient of non-negative values (0 = all equal)."""
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum()))


def allocation_stats(votes, score):
    """How votes were spread over the captions of one contest.

    Under uniform random allocation the votes per caption are ~Poisson: ``dispersion``
    (variance / mean) is ~1, ``gini`` is ~1/sqrt(pi * mean) and ``rho`` (Spearman between
    votes and score) is ~0. Adaptive (bandit) allocation gives funnier captions more votes:
    gini >> 0.1 and rho -> 1.
    """
    votes = np.asarray(votes, dtype=float)
    return dict(n_captions=len(votes), total_votes=int(votes.sum()), median_votes=np.median(votes),
                gini=gini(votes), dispersion=votes.var(ddof=1) / votes.mean(),
                rho=spearmanr(votes, score).statistic)


def is_uniform(gini_value, rho, gini_max=0.1, rho_max=0.1):
    """Classify a contest file as uniformly allocated from its allocation statistics."""
    return (gini_value < gini_max) & (np.abs(rho) < rho_max)


def reliability(score, se):
    """Share of the between-caption variance of ``score`` that is not sampling noise.

    1 - mean(se^2) / var(score): the expected squared correlation between observed and
    true scores, hence the ceiling on the variance any caption feature can explain.
    """
    return 1 - np.mean(np.square(se)) / np.var(score, ddof=1)


def partial_spearman(x, y, control):
    """Rank correlation after removing one or several ranked control variables."""
    controls = np.asarray(control, dtype=float)
    if controls.ndim == 1:
        controls = controls[:, None]
    values = np.column_stack([x, y, controls]).astype(float)
    values = values[np.isfinite(values).all(axis=1)]
    if len(values) < controls.shape[1] + 3:
        return np.nan
    ranks = np.column_stack([rankdata(values[:, i]) for i in range(values.shape[1])])
    design = np.column_stack([np.ones(len(values)), ranks[:, 2:]])
    residual = ranks[:, :2] - design @ np.linalg.lstsq(design, ranks[:, :2], rcond=None)[0]
    return float(np.corrcoef(residual.T)[0, 1])


def zscore_within(values, groups):
    """Standardise ``values`` within each group (e.g. each cartoon)."""
    s = pd.Series(np.asarray(values, dtype=float))
    g = s.groupby(np.asarray(groups))
    return ((s - g.transform("mean")) / g.transform("std")).to_numpy()


def icc_oneway(y, groups):
    """Variance of ``y`` explained by ``groups`` (e.g. joke clusters), one-way ANOVA.

    Returns eta2 = SSB / SST (inflated when there are many small groups), omega2 (its
    bias-corrected version) and icc, the intra-class correlation of the random-effects
    model: sigma2_between / (sigma2_between + sigma2_within), with the method-of-moments
    estimate for unbalanced groups.
    """
    df = pd.DataFrame(dict(y=np.asarray(y, dtype=float), g=np.asarray(groups)))
    n_total, grand = len(df), df["y"].mean()
    grouped = df.groupby("g")["y"]
    k, sizes, means = grouped.ngroups, grouped.size(), grouped.mean()
    ssb = float((sizes * (means - grand) ** 2).sum())
    sst = float(((df["y"] - grand) ** 2).sum())
    msb, msw = ssb / (k - 1), (sst - ssb) / (n_total - k)
    n0 = (n_total - (sizes**2).sum() / n_total) / (k - 1)
    var_between = max((msb - msw) / n0, 0.0)
    return dict(eta2=ssb / sst, omega2=(ssb - (k - 1) * msw) / (sst + msw),
                icc=var_between / (var_between + msw), n_groups=k)


def binned_means(x, y, groups, bins=10):
    """Mean of ``y`` per within-group quantile bin of ``x``: one row per group, one column per bin."""
    df = pd.DataFrame(dict(x=np.asarray(x, dtype=float), y=np.asarray(y, dtype=float),
                           g=np.asarray(groups)))
    rank = df.groupby("g")["x"].rank(method="average", pct=True)
    df["bin"] = np.minimum(np.floor(rank * bins).astype(int), bins-1)
    return df.groupby(["g", "bin"])["y"].mean().unstack().reindex(columns=range(bins))


def binned_curve(x, y, groups, bins=10):
    """``binned_means`` averaged over groups.

    Each group (cartoon) contributes one mean per bin, so ``se`` is the standard error
    across groups: the honest uncertainty when captions are nested in cartoons.
    """
    per_group = binned_means(x, y, groups, bins)
    return pd.DataFrame(dict(mean=per_group.mean(), se=per_group.sem(), n_groups=per_group.count()))
