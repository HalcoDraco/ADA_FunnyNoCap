import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import ch3x_q3_divisive as q3
from src.models import polarization_checks as pchk


def _frame(seed=0, n=400, contests=4, shift=0.0):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({"official": np.repeat(np.arange(contests), n)})
    d["cartoon"] = d["official"] + 635
    d["score"] = rng.uniform(1, 3, len(d))
    d["votes"] = rng.integers(5, 200, len(d))
    d["topical"] = rng.random(len(d)) < 0.2
    d["plain"] = ~d["topical"]
    d["polar"] = 0.9 - 0.1 * (d["score"] - 1) ** 2 + rng.normal(0, 0.03, len(d)) + shift * d["topical"]
    return d


def test_unit_weights_equal_primary():
    d = _frame()
    g = d[d.official == 0]
    m = g["topical"].to_numpy()
    ours = q3._matched_weighted(g["score"].to_numpy(), g["polar"].to_numpy(), m, np.ones(len(g)))
    ref = fx._matched_one(g["score"].to_numpy(), g["polar"].to_numpy(), m)
    np.testing.assert_allclose(ours, ref)


def test_adjusted_equals_core_polar_diffs():
    d = _frame(1)
    resid = q3.adjusted_residual(d)
    ours = q3.adjusted_diffs(d, "topical", resid)
    core = pchk.polar_diffs(d, d["score"], d["polar"], groups=("topical",), outcomes=("polar_adjusted",))
    np.testing.assert_allclose(ours["diff"].to_numpy(), core.set_index("official")["diff"].reindex(ours.index))
    assert (ours["se"] > 0).all()


def test_estimators_detect_planted_shift():
    d = _frame(2, shift=0.02)
    pc = q3.per_cartoon(d, pd.DataFrame({"official": range(4), "cartoon": range(635, 639),
                                         "regime": "U", "epoch": "P1"}), "test", groups=("topical",))
    means = pc.groupby("estimator")["diff"].mean()
    assert ((means > 0.015) & (means < 0.025)).all()
    assert pc["anchor"].all()


def test_drop_shares_and_deciles():
    d = _frame(3)
    dec = q3.score_decile(d)
    assert set(dec) == set(range(1, 11))
    tab = q3.drop_shares(d, dec)
    assert np.isclose(tab.loc["all", "share"], (d["votes"] < 20).mean())
    assert np.isclose(tab.loc["all", "share_topical"], (d.loc[d.topical, "votes"] < 20).mean())


def test_bin_profile_shape():
    prof = q3.bin_profile(_frame(4, shift=0.01))
    assert list(prof["bin"]) == list(range(1, 21))
    assert prof["diff"].mean() > 0.005
