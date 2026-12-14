import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import project_analysis as analysis


def _frame(seed=0, n=400, contests=3):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({"official": np.repeat(np.arange(contests), n), "score": rng.uniform(1, 3, n * contests),
                      "polar": rng.uniform(0, 1, n * contests)})
    d["topical"] = rng.random(len(d)) < 0.2
    d["plain"] = ~d["topical"]
    return d


def test_matched_equals_core():
    d = _frame()
    core = analysis._matched_polarization(d, "topical", 5)
    ours = fx.matched_diffs(d, "topical")
    np.testing.assert_allclose(ours["diff"].to_numpy(), core.reindex(ours.index).to_numpy())
    assert (ours["se"] > 0).all()


def test_matched_detects_shift():
    d = _frame(1)
    d.loc[d.topical, "polar"] += 0.05
    assert fx.summarize(fx.matched_diffs(d, "topical"))["mean"] > 0.03


def test_eb_shrink_pulls_noisy_scores():
    rng = np.random.default_rng(3)
    true = rng.normal(2, 0.3, 500)
    se = np.where(np.arange(500) < 250, 0.05, 0.6)
    score = true + rng.normal(0, se)
    out, ok = fx.eb_shrink(score, se, np.zeros(500))
    assert ok.all()
    precise, noisy = slice(0, 250), slice(250, 500)
    assert np.abs(out[precise] - score[precise]).mean() < 0.02  # precise scores barely move
    assert out[noisy].std() < score[noisy].std() * 0.7          # noisy scores pulled to the mean
    assert np.mean((out - true) ** 2) < np.mean((score - true) ** 2)


def test_top_share_and_random_effects():
    d = _frame(2)
    d["shrunk"] = d["score"] + 0.5 * d["topical"]
    top = fx.top_share_diffs(d, "topical")
    assert (top["diff"] > 0).all()
    re = fx.random_effects([0.1, 0.1, 0.1], [0.01, 0.02, 0.03])
    assert abs(re["re_mean"] - 0.1) < 1e-9 and re["tau2"] == 0


def test_eb_shrink_flags_flat_contests_and_inf_se():
    out, ok = fx.eb_shrink([1.0, 1.1, 2.0], [5.0, 5.0, np.inf], [0, 0, 0])
    assert not ok.any() and np.isnan(out[2]) and out[0] == 1.0


def test_single_caption_bins_get_pooled_variance():
    d = _frame(4, n=60, contests=1)
    res = fx.matched_diffs(d, "topical")
    assert (res["se"] > 0.01).all()


def test_summarize_by_joins_on_column():
    per = fx.matched_diffs(_frame(5), "topical")
    contests = pd.DataFrame({"official": [0, 1, 2], "regime": ["U", "A2", "A2"]})
    out = fx.summarize_by(per, contests, "regime")
    assert set(out.index) == {"all", "U", "A2"}


def test_rank_frame_drops_flat_contests():
    d = _frame(6, n=200, contests=2)
    d["se"] = 0.05
    d.loc[d.official == 1, "se"] = 50.0  # contest 1: noise swamps the spread -> not estimable
    d.loc[0, "se"] = np.inf
    r = fx.rank_frame(d)
    assert r.attrs["dropped_contests"] == [1] and 0 not in r.index and r["shrunk"].notna().all()
