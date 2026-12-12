"""Attention tests for Chapter 3, RQ6 (src/models/attention_test.py), on synthetic data."""

import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

from src.models import attention_test as at
from src.models.world import window_mean

DAYS = pd.date_range("2018-10-01", "2019-04-30")


def weekly_windows(n=22, first="2018-10-08", step=8):
    """Seven-day submission windows, one every ``step`` days, indexed by a contest id."""
    start = pd.Timestamp(first) + pd.to_timedelta(np.arange(n) * step, unit="D")
    return pd.DataFrame({"sub_start": start, "submission_end": start + pd.Timedelta(days=6)},
                        index=pd.Index(range(100, 100 + n), name="official"))


WINDOWS = weekly_windows()
W = at.window_matrix(DAYS, WINDOWS).T


def test_spearman_rows_matches_scipy_with_ties_and_constant_rows():
    rng = np.random.default_rng(0)
    x = np.r_[np.zeros(12), rng.uniform(size=10)]  # many tied zeros, as for rare topics
    Y = np.vstack([rng.normal(size=22), np.round(rng.normal(size=22)), np.ones(22)])
    rho = at.spearman_rows(x, Y)
    assert np.allclose(rho[:2], [spearmanr(x, y).statistic for y in Y[:2]])
    assert rho[2] == 0


def test_window_matrix_reproduces_window_mean_and_lags():
    series = pd.Series(np.random.default_rng(1).gamma(2, 1, len(DAYS)), index=DAYS)
    windows = WINDOWS.reset_index()
    assert np.allclose(at.window_matrix(DAYS, windows) @ series.to_numpy(), window_mean(series, windows))
    lagged = at.window_matrix(DAYS, windows, lag_days=7) @ series.to_numpy()
    assert np.isclose(lagged[0], series.loc["2018-10-15":"2018-10-21"].mean())
    early = at.window_matrix(DAYS, windows, lag_days=-14, min_days=4)
    assert np.isnan(early[0]).all() and not np.isnan(early[1]).any()


def test_rotations_cover_both_directions():
    offsets = at.shift_offsets(212, 56)
    assert offsets.min() == 56 and offsets.max() == 156 and len(offsets) == 101
    assert len(at.shift_offsets(212, 1)) == 211
    x = np.arange(5.0)
    assert np.array_equal(at.circular_shifts(x, [1, 4]), [[4, 0, 1, 2, 3], [1, 2, 3, 4, 0]])
    assert at.null_p(0.5, [0.1, 0.5, 0.7]) == 0.75


def test_iaaft_keeps_values_and_autocorrelation():
    x = np.exp(at.ar1(len(DAYS), 0.95, np.random.default_rng(2)) / 3)
    s = at.iaaft(x, 50, seed=3)
    assert np.allclose(np.sort(s, axis=1), np.sort(x))
    lag1 = lambda v: np.corrcoef(v[:-1], v[1:])[0, 1]
    assert abs(np.median([lag1(r) for r in s]) - lag1(x)) < 0.05
    assert np.array_equal(s, at.iaaft(x, 50, seed=3))  # deterministic given the seed


def test_independent_trends_fool_the_naive_test_but_not_the_rotation():
    """Independent random walks share spurious trends: the naive Spearman test rejects far too often."""
    rng = np.random.default_rng(4)
    offsets, naive, rotation = at.shift_offsets(len(DAYS), 1), [], []
    for _ in range(200):
        views = np.exp(np.cumsum(rng.normal(size=len(DAYS))) / 10)
        share = np.clip(np.cumsum(rng.normal(size=len(WINDOWS))), 0, None)
        x = views @ W
        rho = at.spearman_rows(share, x)[0]
        naive.append(at.naive_p(share, x) <= 0.05)
        rotation.append(at.null_p(rho, at.spearman_rows(share, at.circular_shifts(views, offsets) @ W)) <= 0.05)
    assert np.mean(naive) > 0.2
    assert np.mean(rotation) < 0.09


def test_dropping_near_shifts_is_anti_conservative_for_spikes():
    rates = at.false_positive_rates(DAYS, WINDOWS, kinds=("spike",), reps=150, n_surrogates=99, seed=5).iloc[0]
    assert rates.rotation < 0.09
    assert rates.rotation_far_only > rates.rotation + 0.08


def test_real_dependence_and_its_lag_are_detected():
    rng = np.random.default_rng(6)
    views = pd.Series(np.exp(at.ar1(len(DAYS), 0.8, rng) / 2), index=DAYS)
    before = at.window_matrix(DAYS, WINDOWS, lag_days=-7, min_days=4)
    share = pd.Series(before @ views.to_numpy() + rng.normal(0, 0.05, len(WINDOWS)), index=WINDOWS.index)
    share = share.fillna(share.mean())  # the first window has no views one week earlier
    profile = at.lag_profile(share, views, WINDOWS)
    assert profile.idxmax() == -1 and profile[-1] > 0.8
    shifted = views.shift(7).bfill()  # views of the week before, aligned on the window
    result = at.topic_test(share, shifted, WINDOWS, n_surrogates=199, seed=0)
    assert result["p_shift"] <= 0.05 and result["p_iaaft"] <= 0.05


def test_topic_tests_testability_and_holm():
    rng = np.random.default_rng(7)
    contests = WINDOWS.index
    daily = pd.DataFrame({t: np.exp(at.ar1(len(DAYS), 0.9, rng) / 3) for t in ["a", "b", "c"]}, index=DAYS)
    counts = pd.DataFrame(0, index=["a", "b", "c", "d"], columns=contests)
    counts.loc["a"] = rng.poisson(5, len(contests))
    counts.loc["b"] = rng.poisson(5, len(contests))
    counts.loc["c", contests[:2]] = 30  # only two contests: not testable
    counts.loc["d"] = 3  # no article
    share = counts / 1000
    kinds = pd.Series({"a": "news_event", "b": "brand", "c": "news_event", "d": "news_event"})
    pairs = {("a", contests[0])}
    table = at.topic_tests(share, counts, daily, WINDOWS, pairs, kinds, n_surrogates=49)
    table = at.add_holm(table, kinds.map({"news_event": "topical", "brand": "control"}))
    free = table[table.scope == "free"].set_index("topic")
    assert free.at["a", "contests"] == len(contests) - 1 and free.at["b", "contests"] == len(contests)
    assert free.testable.to_dict() == {"a": True, "b": True, "c": False, "d": False}
    assert np.isnan(free.at["d", "rho"]) and np.isnan(free.at["c", "p_iaaft"])
    assert free.at["a", "p_shift_holm"] == pytest.approx(free.at["a", "p_shift"])  # alone in its family
    assert free.p_shift_holm[~free.testable].isna().all()


def test_pooled_test_and_mismatch_placebo():
    rng = np.random.default_rng(8)
    views = np.exp(at.ar1(len(DAYS), 0.8, rng) / 2)
    daily = pd.DataFrame({"a": views, "b": np.exp(at.ar1(len(DAYS), 0.8, rng) / 2)}, index=DAYS)
    window_views = pd.DataFrame(at.window_matrix(DAYS, WINDOWS) @ daily.to_numpy(), index=WINDOWS.index,
                                columns=daily.columns)
    share = window_views.T + rng.normal(0, 0.01, (2, len(WINDOWS)))  # both topics follow their own views
    contests = {t: list(WINDOWS.index) for t in share.index}
    result = at.pooled_shift_test(share, daily, WINDOWS, ["a", "b"], contests)
    assert result["mean_rho"] > 0.9 and result["p_shift"] <= 0.05
    mismatch = at.mismatch_rhos(share, window_views, contests)
    assert set(zip(mismatch.share_topic, mismatch.views_topic)) == {("a", "b"), ("b", "a")}
