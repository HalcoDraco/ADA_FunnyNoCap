"""Parametric null of the Chapter 3 polarization gap (src/models/polarization_null.py)."""

import numpy as np
import pandas as pd
import pytest

from src.models import polarization_checks as pc
from src.models import polarization_null as pn
from tests.test_polarization_checks import synthetic

GROUPS = ("topical",)


def topical_mean(sims, outcome="polar_matched"):
    """Mean over simulations of the equal-drawing mean difference."""
    return sims.query("outcome == @outcome and group == 'topical'").groupby("sim")["diff"].mean().mean()


@pytest.fixture(scope="module")
def plain_data():
    df = synthetic(shift=-0.05, seed=3)
    return df, pn.fit_null_model(df, seed=1)


def test_probabilities_keep_the_mean_rating():
    rng = np.random.default_rng(0)
    m, e = rng.uniform(0.8, 3.2, 5000), rng.uniform(-0.2, 1.2, 5000)
    p, clipped = pn._probabilities(m, e)
    assert np.allclose(p.sum(axis=1), 1) and (p >= 0).all()
    assert np.allclose(p @ [1, 2, 3], np.clip(m, 1, 3))
    inside = ~clipped
    assert inside.any() and np.allclose((p[:, 0] + p[:, 2])[inside], e[inside])


def test_calibration_reproduces_plain_curve(plain_data):
    df, model = plain_data
    assert model["trace"][-1] < 0.02  # noise floor of one simulated fit
    fits = []
    for seed in range(5):
        _, score, polar = pc.score_polar(pn._draw(model, np.random.default_rng(seed), idx=model["plain"])[0])
        codes = model["codes"][model["plain"]]
        fits.append(pn._plain_fit(score, polar, codes, model["mu"], model["sd"], len(model["drawings"])))
    coef, resid = np.mean([f[0] for f in fits], axis=0), np.mean([f[1] for f in fits], axis=0)
    assert np.abs(coef - model["target_coef"]).max() < 0.005
    assert np.allclose(resid, model["target_resid"], rtol=0.1)


def test_null_is_about_zero_and_keeps_group_quality(plain_data):
    df, model = plain_data
    sims = pn.null_check(df, groups=GROUPS, n_sim=15, seed=0, model=model)
    assert abs(topical_mean(sims)) < 0.005
    assert abs(topical_mean(sims, "polar_adjusted")) < 0.005
    table = pn.summarize_null(sims, pc.observed_diffs(df, groups=GROUPS))
    z = table.loc[("z", "topical")]
    assert z.obs_mean < -0.2 and z.null_mean == pytest.approx(z.obs_mean, abs=0.05)
    assert abs(table.loc[("polar_matched", "topical"), "excess"]) < 0.01


def test_planted_effect_recovered(plain_data):
    df, model = plain_data
    sims = pn.null_check(df, groups=GROUPS, n_sim=15, seed=0, model=model, effect=0.04)
    assert topical_mean(sims) == pytest.approx(0.04, abs=0.006)
    assert topical_mean(sims, "polar_adjusted") == pytest.approx(0.04, abs=0.006)


def test_real_effect_stands_out_of_the_null():
    df = synthetic(effect=0.04, seed=4)
    sims = pn.null_check(df, groups=GROUPS, n_sim=15, seed=0, model=pn.fit_null_model(df, seed=1))
    row = pn.summarize_null(sims, pc.observed_diffs(df, groups=GROUPS)).loc[("polar_matched", "topical")]
    assert row.excess == pytest.approx(0.04, abs=0.01)
    assert row.p_mean == pytest.approx(1 / 16) and row.p_count == pytest.approx(1 / 16)


def test_null_is_reproducible(plain_data):
    df, model = plain_data
    again = pn.fit_null_model(df, seed=1)
    assert np.array_equal(again["coef"], model["coef"]) and np.array_equal(again["sigma"], model["sigma"])
    one = pn.null_check(df, groups=GROUPS, n_sim=3, seed=5, model=model)
    two = pn.null_check(df, groups=GROUPS, n_sim=3, seed=5, model=model)
    pd.testing.assert_frame_equal(one, two)
    assert not np.allclose(one["diff"], pn.null_check(df, groups=GROUPS, n_sim=3, seed=6, model=model)["diff"])
