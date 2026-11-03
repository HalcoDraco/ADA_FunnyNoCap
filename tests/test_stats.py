import numpy as np

from src.utils.stats import allocation_stats, gini, icc_oneway, reliability, zscore_within
from src.utils.text import has_text, normalize_caption


def test_gini_bounds():
    assert gini([5, 5, 5, 5]) == 0
    assert gini([0, 0, 0, 10]) == 0.75


def test_uniform_allocation_looks_poisson():
    rng = np.random.default_rng(0)
    votes = rng.poisson(200, size=5000)
    stats = allocation_stats(votes, rng.normal(size=5000))
    assert abs(stats["dispersion"] - 1) < 0.1
    assert abs(stats["gini"] - 1 / np.sqrt(np.pi * 200)) < 0.005
    assert abs(stats["rho"]) < 0.05


def test_reliability_recovers_signal_share():
    rng = np.random.default_rng(1)
    true, se = rng.normal(0, 1, 20000), np.full(20000, 0.5)
    observed = true + rng.normal(0, se)
    assert abs(reliability(observed, se) - 1 / 1.25) < 0.02


def test_icc_is_zero_without_group_effect_and_high_with_it():
    rng = np.random.default_rng(2)
    groups = np.repeat(np.arange(500), 4)
    noise = rng.normal(size=2000)
    assert icc_oneway(noise, groups)["icc"] < 0.05
    effect = rng.normal(size=500)[groups]
    assert abs(icc_oneway(effect + noise, groups)["icc"] - 0.5) < 0.07


def test_zscore_within_groups():
    z = zscore_within([1, 2, 3, 10, 20, 30], ["a"] * 3 + ["b"] * 3)
    np.testing.assert_allclose(z, [-1, 0, 1, -1, 0, 1])


def test_text_helpers():
    assert normalize_caption("Wait—WAIT… don’t tell me!") == "wait wait don't tell me"
    assert not has_text("...") and has_text("?ok")
