import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import ch3x_q4_checks as q


def _frame(seed=0, n=300, contests=4, shift=0.0):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({"official": np.repeat(np.arange(contests), n), "score": rng.uniform(1, 3, n * contests),
                      "polar": rng.uniform(0, 1, n * contests), "n_words": rng.integers(3, 20, n * contests)})
    d["topical"] = rng.random(len(d)) < 0.2
    d["plain"] = ~d["topical"]
    d.loc[d.topical, "polar"] += shift
    return d


def test_fixed_bins_equal_matched_diffs():
    d = _frame()
    fb = q.FixedBins(d.official, q.score_bins(d.score, d.official), d.polar)
    ours = fb.diffs(d.topical.to_numpy())
    ref = fx.matched_diffs(d, "topical")["diff"]
    np.testing.assert_allclose(ours.reindex(ref.index).to_numpy(), ref.to_numpy(), atol=1e-12)


def test_permute_within_keeps_counts():
    rng = np.random.default_rng(1)
    strata = np.repeat(np.arange(5), 40)
    label = rng.random(200) < 0.3
    out = q.permute_within(label, strata, rng)
    assert (np.bincount(strata, out) == np.bincount(strata, label)).all()
    assert (out != label).any()


def test_hyper_draw_without_replacement():
    rng = np.random.default_rng(2)
    rem = np.array([[5, 3, 2], [0, 0, 4], [10, 0, 0]])
    out = q.hyper_draw(rng, rem, np.array([10, 2, 3]))
    assert (out <= rem).all()
    np.testing.assert_array_equal(out.sum(1), [10, 2, 3])


def test_kl_ucb_bounds():
    ucb = q.kl_ucb(np.array([0.2, 0.5, 0.5]), np.array([10, 10, 1000]), np.array([2.0, 2.0, 2.0]))
    assert (ucb >= [0.2, 0.5, 0.5]).all() and (ucb <= 1).all()
    assert ucb[2] < ucb[1]  # more votes, tighter bound


def test_replay_budget_caps_and_adaptivity():
    rng = np.random.default_rng(3)
    n = 200
    quality = np.linspace(0.1, 0.9, n)
    counts = np.column_stack([np.round(100 * (1 - quality)), np.zeros(n), np.round(100 * quality)]).astype(int)
    for kind in ["klucb", "a3", "uniform"]:
        drawn = q.replay(counts, kind, 6000, 2, rng, start=5)
        assert (drawn <= counts).all()
        assert abs(drawn.sum((1, 2)) - 6000).max() <= 0.05 * 6000
        if kind != "uniform":  # adaptive: the better captions get more votes
            votes = drawn[0].sum(1)
            assert votes[-20:].mean() > 2 * votes[:20].mean()


def test_length_matched_detects_shift():
    d = _frame(4, shift=0.05)
    assert q.length_matched(d)["diff"].mean() > 0.03
