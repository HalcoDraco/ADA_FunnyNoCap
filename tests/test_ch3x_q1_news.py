"""Unit tests for src/models/ch3x_q1_news.py (synthetic data, no network)."""

import numpy as np
import pandas as pd

from src.models import attention_test as at
from src.models import ch3x_q1_news as q1


def _windows(ends):
    ends = pd.to_datetime(ends)
    return pd.DataFrame({"sub_start": ends - pd.Timedelta(days=6), "submission_end": ends},
                        index=range(len(ends)))


def test_segments_widen_merge_and_clip():
    segs = q1.analysis_segments([["2016-01-10", "2016-02-01"], ["2016-03-01", "2016-03-10"],
                                 ["2017-06-01", "2017-06-02"]], margin_weeks=4)
    assert segs[0][0] == pd.Timestamp("2016-01-01")            # clipped at the pageview start
    assert len(segs) == 2                                      # first two merged after widening
    assert segs[1] == (pd.Timestamp("2017-05-04"), pd.Timestamp("2017-06-30"))
    days = q1.segment_days(segs)
    assert len(days) == (segs[0][1] - segs[0][0]).days + 1 + 58


def test_contests_in_needs_whole_window():
    w = _windows(["2016-01-10", "2016-01-17", "2016-01-24"])
    segs = [(pd.Timestamp("2016-01-05"), pd.Timestamp("2016-01-20"))]
    assert list(q1.contests_in(w, segs)) == [1]               # window of contest 0 starts on Jan 4


def test_topic_daily_counts_each_title_once():
    days = pd.date_range(q1.START, q1.END)
    w2 = pd.DataFrame({"A": 1.0, "B": 2.0}, index=days)
    arts = pd.DataFrame({"topic": ["t", "t", "u"], "wiki_title": ["A", "X", "Y"],
                         "w2_article": ["A", None, None], "source": ["W2", "fetched", "fetched"]})
    one = pd.Series(1.0, index=days)
    frame, skipped = q1.topic_daily(arts, w2, {"A": ["A", "A_old"]}, {"X": ["X", "A_old"], "Y": ["Y"]},
                                    {"X": 10 * one, "A_old": one, "Y": 3 * one})
    assert frame["t"].iloc[0] == 11.0 and skipped["t"] == 1   # A (1) + X (10); A_old already in A
    assert frame["u"].iloc[0] == 3.0


def test_rotation_matches_attention_test():
    rng = np.random.default_rng(0)
    days = pd.date_range("2016-01-04", periods=140)
    daily = pd.Series(rng.gamma(2, 1, len(days)), index=days)
    w = _windows(days[6::7][:20])
    x = rng.random(20)
    mine = q1.rotation_and_surrogates(x, daily, w)
    ref = at.topic_test(pd.Series(x), daily, w, n_surrogates=0)
    assert np.isclose(mine["rho"], ref["rho"]) and np.isclose(mine["p_shift"], ref["p_shift"])


def test_pooled_common_shift_equals_core_for_equal_ranges():
    rng = np.random.default_rng(1)
    days = pd.date_range("2016-01-04", periods=84)
    w = _windows(days[6::7])
    daily = pd.DataFrame(rng.gamma(2, 1, (len(days), 2)), index=days, columns=["a", "b"])
    share = pd.DataFrame(rng.random((2, len(w))), index=["a", "b"], columns=w.index)
    ref = at.pooled_shift_test(share, daily, w, ["a", "b"], {"a": w.index, "b": w.index})
    mine = q1.pooled_common_shift([(share.loc[t], daily[t], w) for t in ["a", "b"]])
    assert np.isclose(ref["mean_rho"], mine["mean_rho"]) and np.isclose(ref["p_shift"], mine["p_shift"])


def test_pooled_detects_planted_link():
    rng = np.random.default_rng(2)
    days = pd.date_range("2016-01-04", periods=7 * 60)
    w = _windows(days[6::7])
    items = []
    for _ in range(4):
        v = pd.Series(np.exp(np.convolve(rng.normal(size=len(days)), np.ones(14) / 4, "same")), index=days)
        share = at.window_matrix(days, w) @ v.to_numpy() + rng.normal(0, 0.05, len(w))
        items.append((share, v, w))
    assert q1.pooled_common_shift(items)["p_shift"] < 0.05


def test_weekly_attention_and_peaks():
    days = pd.date_range("2016-01-01", "2016-06-30")                # starts on a Friday
    v = pd.Series(1.0, index=days)
    v["2016-03-07":"2016-03-13"] = 50
    v["2016-03-14":"2016-03-20"] = 40                               # adjacent: excluded by separation
    v["2016-05-02":"2016-05-08"] = 30
    weekly = q1.weekly_attention(v)
    assert weekly.index.min() == q1.week_number([pd.Timestamp("2016-01-04")])[0]   # partial week dropped
    peaks = q1.top_peaks(weekly, n=3, separation_weeks=8)
    assert peaks[0] == q1.week_number([pd.Timestamp("2016-03-07")])[0]
    assert all(abs(a - b) >= 8 for i, a in enumerate(peaks) for b in peaks[:i])
    assert q1.week_number([pd.Timestamp("2016-03-14")])[0] not in peaks   # 1 week from the top peak
    assert q1.week_number([pd.Timestamp("2016-05-02")])[0] in peaks       # exactly 8 weeks later: allowed


def test_event_rows_before_after():
    rel = np.array([0.0, 0, 0, 0, 2, 2, 2, 2])
    cweek = np.arange(10, 18)
    rows = q1.event_rows(rel, cweek, [14])
    assert rows.loc[0, "before"] == 0 and rows.loc[0, "after"] == 2
    curve = q1.event_curve(rel, cweek, [14], span=2)
    assert np.allclose(curve[0], [0, 0, 2, 2, 2])


def test_derangement_null_excludes_matched_pairs():
    m = np.full((5, 5), -1.0)
    np.fill_diagonal(m, 1.0)
    matched, null = q1.derangement_null(m, reps=50, seed=0)
    assert matched == 1.0 and np.all(null == -1.0)


def test_pooled_difference_is_zero_for_identical_sets():
    rng = np.random.default_rng(3)
    days = pd.date_range("2016-01-04", periods=84)
    w = _windows(days[6::7])
    items = [(rng.random(len(w)), pd.Series(rng.gamma(2, 1, len(days)), index=days), w) for _ in range(2)]
    out = q1.pooled_difference(items, items)
    assert np.isclose(out["mean_rho"], 0) and out["p_shift"] == 1.0
