import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import ch3x_q2_rating as q2
from src.models import world


def _frame(seed=0, n=500, contests=4, shift=0.0):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({"official": np.repeat(np.arange(contests), n)})
    d["topical"] = rng.random(len(d)) < 0.2
    d["plain"] = ~d["topical"]
    d["shrunk"] = rng.normal(0, 1, len(d)) + shift * d["topical"]
    return d


def test_top_share_detail_matches_shared_diff():
    d = _frame()
    ours = q2.top_share_detail(d, "topical")
    shared = fx.top_share_diffs(d, "topical")
    np.testing.assert_allclose(ours.loc[shared.index, "diff"], shared["diff"])
    assert (ours["se_pooled"] > 0).all()
    np.testing.assert_allclose(ours["share_plain"], 0.1, atol=0.03)


def test_top_share_detects_better_group():
    d = _frame(1, shift=1.0)
    assert fx.summarize(q2.top_share_detail(d, "topical"))["mean"] > 0.1


def test_match_finalists_same_contest_only():
    d = pd.DataFrame({"official": [1, 1, 2, 2], "caption": ["Hello, world!", "Other one", "Trump's tax", "x"],
                      "topical": [False, False, True, False], "plain": [True, True, False, True]})
    official = pd.DataFrame({"official": [1, 2, 3], "finalists": [["hello world", "Trump’s tax"], ["TRUMP'S TAX."], ["a"]]})
    m = q2.match_finalists(d, official)
    assert m["matched"].tolist() == [True, False, True, False]  # contest-1 text is not matched in contest 2
    assert bool(m.loc[2, "topical"])
    assert m["contest_in_data"].tolist() == [True, True, True, False]
    tab = q2.finalist_table(d, m)
    assert tab.loc[1, "match_rate"] == 0.5 and tab.loc[2, "diff"] == 0.5


def test_finalist_permutation_null_and_signal():
    rng = np.random.default_rng(5)
    n = np.full(200, 1000)
    big_k = rng.integers(20, 80, 200)
    k = np.full(200, 3)
    t = pd.DataFrame({"matched": k, "n_captions": n, "n_topical": big_k, "topical_finalists": 0})
    t["diff"] = rng.hypergeometric(big_k, n - big_k, k) / k - big_k / n  # data drawn from the null
    res, null = q2.finalist_permutation(t, n_perm=2000, seed=1)
    assert abs(res["null_mean"]) < 3 * res["null_sd"] / np.sqrt(2000) + 1e-3 and res["p"] > 0.01
    t["diff"] = -big_k / n  # no topical finalist at all
    assert q2.finalist_permutation(t, n_perm=2000, seed=1)[0]["p"] < 0.01


def test_z_diffs_matches_core():
    rng = np.random.default_rng(2)
    d = pd.DataFrame({"official": np.repeat([1, 2, 3], 300), "z": rng.normal(0, 1, 900)})
    d["topical"] = rng.random(900) < 0.1
    d["plain"] = ~d["topical"]
    ours = q2.z_diffs(d, "topical")
    core = world.diff_vs_plain(d, "topical")
    np.testing.assert_allclose(ours["diff"], core.loc[ours.index, "diff"])
    assert (ours["se"] > 0).all()
