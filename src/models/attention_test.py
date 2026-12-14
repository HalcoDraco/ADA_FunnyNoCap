"""Chapter 3, RQ6: do caption references follow public attention (Wikipedia pageviews)?

Statistic: for one topic, Spearman rho over contests between the topic's caption share and the mean
daily views of its Wikipedia article in the contest's submission window. ``free`` excludes the
contests where the topic is image-triggered; ``all`` keeps them.

Twenty-odd windows of autocorrelated series make the usual Spearman p-value far too optimistic, so the
nulls keep the shape of the daily attention series and only break its timing:
  * rotation test (primary): rotate the daily series by EVERY offset of the cached range and recompute
    the window means. Exact if the attention series is circularly stationary under the null. Offsets
    near 0 must be kept: dropping them (e.g. all shifts under 8 weeks) makes the test anti-conservative,
    because a spike can then never fall back on the weeks where it really was (see
    ``false_positive_rates``). The p-value cannot go below 1 / (number of days);
  * IAAFT surrogates (secondary): random series with the same values and (almost) the same spectrum,
    so the same autocorrelation, with a finer p-value resolution; they assume stationarity.
``shift_q95`` is the rho a topic needs for a one-sided rotation p <= 0.05 (its power limit), and
``high_runs`` / ``high_runs_iaaft`` count the attention episodes (runs above the 80th percentile) of the
series and of its surrogates: IAAFT is only trusted when the two are close.
Placebos: other topics' views (mismatch) and views a few weeks before / after (lag profile).
All functions are deterministic given ``seed``.
"""

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from statsmodels.stats.multitest import multipletests

SCOPES = ("free", "all")


# --- Daily views and window means ------------------------------------------------------------

def daily_views(lexicon, start, end, shutdown_title=None):
    """Daily views (days x topics) of each topic's article, as in ``analysis.topic_attention``.

    ``shutdown`` sums the views of all titles redirecting to ``shutdown_title`` (renamed article).
    Topics without an article are skipped. Uses the cache in ``data/raw/wikipedia``.
    """
    from src.data.wikipedia import pageviews
    views = {}
    for topic, spec in lexicon.items():
        if topic == "shutdown" and shutdown_title:
            views[topic] = pageviews(shutdown_title, start, end, redirects_too=True)
        elif spec.get("wiki"):
            views[topic] = pageviews(spec["wiki"], start, end)
    return pd.DataFrame(views).reindex(pd.date_range(start, end)).astype(float)


def window_matrix(days, windows, lag_days=0, min_days=1):
    """Averaging matrix (windows x days): row w averages the days of window w moved by ``lag_days``.

    ``windows`` has columns ``sub_start`` and ``submission_end`` (inclusive). A window with fewer than
    ``min_days`` days inside ``days`` gets a row of NaN.
    """
    days = pd.DatetimeIndex(days)
    out = np.zeros((len(windows), len(days)))
    lag = pd.Timedelta(days=lag_days)
    for i, (start, end) in enumerate(zip(windows["sub_start"], windows["submission_end"])):
        inside = (days >= start + lag) & (days <= end + lag)
        out[i] = inside / inside.sum() if inside.sum() >= min_days else np.nan
    return out


# --- Spearman rho of one vector against many -------------------------------------------------

def spearman_rows(x, Y):
    """Spearman rho (average ranks for ties) between ``x`` and every row of ``Y``; 0 for constant rows."""
    rx = rankdata(x)
    rx = rx - rx.mean()
    rY = rankdata(np.atleast_2d(Y), axis=1)
    rY = rY - rY.mean(axis=1, keepdims=True)
    denominator = np.sqrt((rx ** 2).sum() * (rY ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        rho = rY @ rx / denominator
    return np.where(denominator > 0, rho, 0.0)


def naive_p(x, y):
    """One-sided (rho > 0) p-value of the usual Spearman test, which assumes independent windows."""
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return 1.0
    return spearmanr(x, y, alternative="greater").pvalue


def null_p(observed, null):
    """One-sided Monte Carlo p-value: (1 + #{null >= observed}) / (1 + len(null))."""
    null = np.asarray(null)
    return (1 + np.sum(null >= observed - 1e-12)) / (1 + len(null))


# --- Nulls that keep autocorrelation -------------------------------------------------------

def shift_offsets(n_days, min_shift):
    """Circular offsets whose distance to 0 (either direction) is at least ``min_shift`` days."""
    k = np.arange(1, n_days)
    return k[np.minimum(k, n_days - k) >= min_shift]


def circular_shifts(values, offsets):
    """Matrix (offsets x days) of ``values`` rotated forward by each offset."""
    n = len(values)
    index = (np.arange(n)[None, :] - np.asarray(offsets)[:, None]) % n
    return np.asarray(values, dtype=float)[index]


def iaaft(values, n_surrogates, seed=0, n_iter=100):
    """IAAFT surrogates (Schreiber & Schmitz 1996): same values, approximately the same spectrum.

    Returns a matrix (n_surrogates x days). The last step restores the exact values (rank remapping).
    """
    x = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    amplitude, sorted_x = np.abs(np.fft.rfft(x)), np.sort(x)
    s = rng.permuted(np.tile(x, (n_surrogates, 1)), axis=1)
    for _ in range(n_iter):
        phases = np.angle(np.fft.rfft(s, axis=1))
        s = np.fft.irfft(amplitude * np.exp(1j * phases), n=len(x), axis=1)
        s = sorted_x[np.argsort(np.argsort(s, axis=1, kind="stable"), axis=1)]
    return s


def high_runs(values, quantile=0.8):
    """Number of separate runs of days above the ``quantile`` of the series (attention episodes)."""
    high = np.asarray(values) > np.quantile(values, quantile)
    return int(high[0] + np.sum(high[1:] & ~high[:-1]))


# --- Per-topic tests -------------------------------------------------------------------------

def kept_contests(contests, topic, image_pairs, scope):
    """Contests used for ``topic``: all of them, or those where it is not image-triggered."""
    return [c for c in contests if scope == "all" or (topic, c) not in image_pairs]


def topic_test(share, daily, windows, min_shift=1, n_surrogates=1999, seed=0):
    """Observed rho, naive p, rotation and IAAFT p-values, null 95% quantiles and episode counts.

    ``share``: caption share per contest (Series); ``daily``: daily views (Series over the cached
    range); ``windows``: submission windows of the same contests (same order).
    """
    W = window_matrix(daily.index, windows).T
    x = np.asarray(share, dtype=float)
    observed_views = (daily.to_numpy() @ W)[None, :]
    rho = spearman_rows(x, observed_views)[0]
    rotated = circular_shifts(daily.to_numpy(), shift_offsets(len(daily), min_shift)) @ W
    shift_null = spearman_rows(x, rotated)
    out = dict(rho=rho, p_naive=naive_p(x, observed_views[0]), p_shift=null_p(rho, shift_null),
               shift_q05=np.quantile(shift_null, 0.05),
               shift_q95=np.quantile(shift_null, 0.95), n_shifts=len(shift_null), p_iaaft=np.nan,
               iaaft_q95=np.nan, high_runs=high_runs(daily.to_numpy()), high_runs_iaaft=np.nan)
    if n_surrogates:
        surrogates = iaaft(daily.to_numpy(), n_surrogates, seed)
        surrogate_null = spearman_rows(x, surrogates @ W)
        out.update(p_iaaft=null_p(rho, surrogate_null), iaaft_q95=np.quantile(surrogate_null, 0.95),
                   high_runs_iaaft=float(np.median([high_runs(row) for row in surrogates[:200]])))
    return out


def testable(counts, min_captions=20, min_contests=3):
    """True when the topic has at least ``min_captions`` captions in at least ``min_contests`` contests."""
    counts = np.asarray(counts)
    return bool(counts.sum() >= min_captions and (counts > 0).sum() >= min_contests)


def topic_tests(share, counts, daily, windows, image_pairs, kinds, min_shift=1, n_surrogates=1999,
                seed=0, min_captions=20, min_contests=3):
    """One row per (topic, scope): counts, testability, rho and the three p-values.

    ``share``/``counts``: topics x contests (date order); ``windows``: indexed by contest.
    """
    rows = []
    for topic in share.index:
        for scope in SCOPES:
            keep = kept_contests(share.columns, topic, image_pairs, scope)
            row = dict(topic=topic, kind=kinds[topic], scope=scope, contests=len(keep),
                       captions=int(counts.loc[topic, keep].sum()),
                       nonzero=int((counts.loc[topic, keep] > 0).sum()), has_views=topic in daily)
            row["testable"] = row["has_views"] and testable(counts.loc[topic, keep], min_captions, min_contests)
            if row["has_views"]:
                row.update(topic_test(share.loc[topic, keep], daily[topic], windows.loc[keep], min_shift,
                                      n_surrogates if row["testable"] else 0, seed))
            rows.append(row)
    return pd.DataFrame(rows)


def add_holm(table, groups, columns=("p_shift", "p_iaaft", "p_naive")):
    """Holm-adjusted p-values within each scope and topic group, over testable topics only.

    ``groups``: Series topic -> family name (e.g. 'topical' / 'control').
    """
    table = table.copy()
    table["family"] = table.topic.map(groups)
    for column in columns:
        table[f"{column}_holm"] = np.nan
        for _, part in table[table.testable].groupby(["scope", "family"]):
            table.loc[part.index, f"{column}_holm"] = multipletests(part[column], method="holm")[1]
    return table


# --- Pooled test: one joint shift for a family of topics ---------------------------------------

def pooled_shift_test(share, daily, windows, topics, contests, min_shift=1):
    """Mean rho over ``topics`` under one common circular shift of all their daily series.

    ``contests``: {topic: kept contests}. A common shift keeps the dependence between topics.
    Returns the observed mean, the null 95% quantile and the one-sided p-value.
    """
    offsets = shift_offsets(len(daily), min_shift)
    observed, null = [], []
    for topic in topics:
        keep = contests[topic]
        W = window_matrix(daily.index, windows.loc[keep]).T
        x = share.loc[topic, keep].to_numpy(dtype=float)
        observed.append(spearman_rows(x, daily[topic].to_numpy() @ W)[0])
        null.append(spearman_rows(x, circular_shifts(daily[topic].to_numpy(), offsets) @ W))
    observed, null = np.mean(observed), np.mean(null, axis=0)
    return dict(topics=len(topics), mean_rho=observed, null_q95=np.quantile(null, 0.95),
                p_shift=null_p(observed, null), n_shifts=len(offsets))


# --- Placebos -------------------------------------------------------------------------------

def lag_profile(share, daily, windows, lags_weeks=range(-4, 5), min_days=4):
    """Rho between caption share and views ``lag`` weeks after the window (negative = before).

    Windows with fewer than ``min_days`` days inside the cached range are dropped for that lag.
    Returns a Series indexed by lag (weeks); ``attrs['n']`` holds the windows used per lag.
    """
    rho, n = {}, {}
    x = np.asarray(share, dtype=float)
    for lag in lags_weeks:
        W = window_matrix(daily.index, windows, lag_days=7 * lag, min_days=min_days)
        ok = ~np.isnan(W).any(axis=1)
        rho[lag] = spearman_rows(x[ok], daily.to_numpy() @ W[ok].T)[0] if ok.sum() > 2 else np.nan
        n[lag] = int(ok.sum())
    out = pd.Series(rho, name="rho").rename_axis("lag_weeks")
    out.attrs["n"] = n
    return out


def mismatch_rhos(share, window_views, contests):
    """Rho of each topic's shares with every OTHER topic's window views (same contests).

    ``share``: topics x contests; ``window_views``: contests x view topics; ``contests``: {topic: kept}.
    Returns a long DataFrame (share_topic, views_topic, rho).
    """
    rows = []
    for topic, keep in contests.items():
        for other in window_views.columns.drop(topic, errors="ignore"):
            rows.append(dict(share_topic=topic, views_topic=other,
                             rho=spearman_rows(share.loc[topic, keep].to_numpy(dtype=float),
                                               window_views.loc[keep, other].to_numpy())[0]))
    return pd.DataFrame(rows)


# --- Calibration on synthetic data -------------------------------------------------------

def ar1(n, phi, rng):
    """Gaussian AR(1) series of length ``n`` (unit innovations), started at 0."""
    e, x = rng.normal(size=n), np.zeros(n)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + e[i]
    return x


def synthetic_pair(kind, n_days, n_contests, rng):
    """Independent daily views and contest shares (no true link).

    'smooth': log-normal AR(1) views (phi 0.97) and zero-inflated AR(1) shares;
    'spike': one 3-6 week attention plateau at a random date and shares clustered in five
    consecutive contests, as for a dated news event.
    """
    if kind == "smooth":
        views = np.exp(ar1(n_days, 0.97, rng) / 3)
        share = np.clip(ar1(n_contests, 0.8, rng) - 0.5, 0, None)
    else:
        views = 1 + 0.1 * rng.gamma(2, 1, n_days)
        start, length = rng.integers(0, n_days), rng.integers(21, 42)
        views[(np.arange(n_days) - start) % n_days < length] += 20
        share = np.zeros(n_contests)
        first = n_contests // 2 - 2
        share[first:first + 5] = rng.uniform(0.1, 1, 5)
    return views, share


def false_positive_rates(days, windows, kinds=("smooth", "spike"), reps=200, n_surrogates=199, alpha=0.05,
                         excluded_shift=56, seed=0):
    """Share of independent synthetic pairs with one-sided p <= ``alpha`` under each test.

    Tests: naive Spearman, rotation without offsets under ``excluded_shift`` days (the excluded
    design), full rotation, IAAFT. A calibrated test stays near ``alpha``.
    """
    rng = np.random.default_rng(seed)
    W = window_matrix(days, windows).T
    n = len(days)
    far, full = shift_offsets(n, excluded_shift), shift_offsets(n, 1)
    rows = []
    for kind in kinds:
        hits = dict(naive=0, rotation_far_only=0, rotation=0, iaaft=0)
        for r in range(reps):
            views, share = synthetic_pair(kind, n, len(windows), rng)
            rho = spearman_rows(share, views @ W)[0]
            hits["naive"] += naive_p(share, views @ W) <= alpha
            hits["rotation_far_only"] += null_p(rho, spearman_rows(share, circular_shifts(views, far) @ W)) <= alpha
            hits["rotation"] += null_p(rho, spearman_rows(share, circular_shifts(views, full) @ W)) <= alpha
            hits["iaaft"] += null_p(rho, spearman_rows(share, iaaft(views, n_surrogates, seed + r) @ W)) <= alpha
        rows.append(dict(series=kind, reps=reps, **{k: v / reps for k, v in hits.items()}))
    return pd.DataFrame(rows)
