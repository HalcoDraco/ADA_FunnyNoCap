"""Pooled precision/recall and their intervals on a small synthetic stratified sample."""

import numpy as np
import pandas as pd

from src.models.project_analysis import pooled_precision_recall
from src.models.world import pooled_interval, precision_recall

TOPICS = ["a", "b"]


def _sample(rest_miss=False):
    """10 rows per topic stratum, 10 'near' rows, 10 'rest' rows; a few errors in each direction."""
    strata = ["topic:a"] * 10 + ["topic:b"] * 10 + ["near"] * 10 + ["rest"] * 10
    pred = pd.DataFrame(False, index=range(40), columns=TOPICS)
    truth = pred.copy()
    pred.loc[0:9, "a"] = True
    truth.loc[0:7, "a"] = True            # 8/10 correct
    pred.loc[10:19, "b"] = True
    truth.loc[10:18, "b"] = True           # 9/10 correct
    truth.loc[20:22, "a"] = True           # 3 misses in 'near'
    truth.loc[23, "b"] = True              # 1 miss in 'near'
    if rest_miss:
        truth.loc[30, "a"] = True
    sizes = {"topic:a": 50, "topic:b": 30, "near": 200, "rest": 5000}
    n_tagged = pd.Series({"a": 50, "b": 30})
    return strata, pred, truth, sizes, n_tagged


def test_point_estimate_matches_precision_recall():
    args = _sample()
    expected = pooled_precision_recall(precision_recall(*args))
    out = pooled_interval(*args, n_draws=200)
    assert np.allclose(out.precision, expected[0]) and np.allclose(out.recall, expected[1])
    # By hand: TP = 0.8*50 + 0.9*30 = 67, FN = 200/10 * 4 = 80.
    assert np.isclose(expected[0], 67 / 80) and np.isclose(expected[1], 67 / 147)


def test_intervals_are_ordered_reproducible_and_jeffreys_allows_unseen_misses():
    args = _sample()
    a = pooled_interval(*args, n_draws=500, seed=1)
    b = pooled_interval(*args, n_draws=500, seed=1)
    pd.testing.assert_frame_equal(a, b)
    for m in ("precision", "recall"):
        assert (a[f"{m}_low"] <= a[f"{m}_high"]).all()
        assert (a[f"{m}_low"] >= 0).all() and (a[f"{m}_high"] <= 1).all()
    boot = a.loc["bootstrap"]
    assert boot.recall_low <= boot.recall <= boot.recall_high
    # 'rest' has 0 sampled misses but weight 500: only the Jeffreys draws let it contribute.
    assert a.loc["jeffreys", "recall_low"] < boot.recall_low
    assert a.attrs["stratum_misses"]["rest"] == 0


def test_one_miss_in_rest_moves_recall_a_lot():
    base = pooled_interval(*_sample(), n_draws=50)
    hit = pooled_interval(*_sample(rest_miss=True), n_draws=50)
    # FN grows by 5000 / 10 = 500 captions.
    assert np.isclose(hit.recall.iloc[0], 67 / (67 + 80 + 500))
    assert hit.recall.iloc[0] < base.recall.iloc[0]
