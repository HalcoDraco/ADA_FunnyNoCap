"""Synthetic tests for the post hoc human-check sensitivity helpers (src/models/ch3x_human_sensitivity.py)."""

import numpy as np
import pandas as pd
import pytest

from src.models import ch3x_human_sensitivity as hs


def _sample():
    # topic a: 4 rows, one rejected by reviewer 2 only (adjudicated: kept); topic b: 2 rows, one
    # rejected by both; a "topic:" row that must be ignored
    return pd.DataFrame({
        "stratum": ["inwin:a"] * 4 + ["inwin:b"] * 2 + ["topic:a"],
        "label_check_1": ["a", "a;c", "a", "a", "b", "none", "none"],
        "label_check_2": ["a", "c;a", "c", "a", "b", "none", "none"],
        "label_check": ["a", "a;c", "a", "a", "b", "none", ""],
        "label": ["a", "a", "a", "a", "b", "b", "a"],
    })


def test_human_rows_strict_lenient():
    rows = hs.human_rows(_sample())
    assert len(rows) == 6
    assert rows["strict"].tolist() == [True, True, False, True, True, False]
    assert rows["lenient"].tolist() == [True, True, True, True, True, False]
    assert rows["adjudicated"].tolist() == [True, True, True, True, True, False]
    assert (rows["strict"] <= rows["adjudicated"]).all() and (rows["adjudicated"] <= rows["lenient"]).all()
    # a topic must match a whole label element, not a substring
    rows = hs.human_rows(pd.DataFrame({"stratum": ["inwin:covid"], "label_check_1": ["covid_vaccine"],
                                       "label_check_2": ["covid_vaccine"], "label_check": ["covid_vaccine"],
                                       "label": ["covid"]}))
    assert not rows["strict"].iloc[0] and not rows["adjudicated"].iloc[0] and rows["kept_llm"].iloc[0]


def test_topic_and_pooled_precision():
    per = hs.topic_precision(hs.human_rows(_sample()))
    assert per.loc["a", "strict"] == 0.75 and per.loc["a", "lenient"] == 1.0
    assert per.loc["b", "strict"] == 0.5 and per.loc["b", "llm"] == 1.0
    assert per["rejected_strict"].to_dict() == {"a": 1, "b": 1}
    assert per.loc["a", "adjudicated"] == 1.0 and per.loc["b", "adjudicated"] == 0.5
    assert per["rejected_adjudicated"].to_dict() == {"a": 0, "b": 1}
    sizes = {"inwin:a": 30, "inwin:b": 10}
    w, u = hs.pooled_precision(per, sizes, "strict")
    assert w == pytest.approx((30 * 0.75 + 10 * 0.5) / 40)
    assert u == pytest.approx(0.625)
    w, u = hs.pooled_precision(per, sizes)  # default: adjudicated (headline)
    assert w == pytest.approx((30 * 1.0 + 10 * 0.5) / 40)
    assert u == pytest.approx(0.75)
    w, u = hs.pooled_precision(per, sizes, "strict", topics=["a"])
    assert w == u == 0.75


def test_drop_sets():
    per = pd.DataFrame({"adjudicated": [1.0, 1.0, 0.875, 0.75], "rejected_adjudicated": [0, 0, 1, 2],
                        "strict": [1.0, 0.875, 0.625, 0.75], "rejected_strict": [0, 1, 3, 2]},
                       index=["w", "x", "y", "z"])
    low, rejected = hs.drop_sets(per, "strict")
    assert low == ["y"]  # 0.75 itself is kept (rule: < 0.75)
    assert rejected == ["x", "y", "z"]
    low, rejected = hs.drop_sets(per)  # default: adjudicated label, its own rejection count
    assert low == []
    assert rejected == ["y", "z"]


def test_disattenuate_and_mixed():
    assert hs.disattenuate(0.008, 0.8) == pytest.approx(0.01)
    assert hs.disattenuate(-0.004, 1.0) == -0.004
    with pytest.raises(ValueError):
        hs.disattenuate(0.01, 0.0)
    # half the topical captions rely on a news match only, news precision 0.9 -> 0.95
    assert hs.mixed_precision(0.9, 0.5) == pytest.approx(0.95)
    assert hs.mixed_precision(0.9, 0.0) == 1.0


def test_observed_is_precision_times_true():
    """Planted check of the bound: mixing a share 1 - p of plain-like captions into the topical group
    scales the mean difference by p, and dividing by p recovers it."""
    rng = np.random.default_rng(0)
    n, p, true = 200_000, 0.8, 0.02
    plain = rng.normal(0.3, 0.05, n)
    wrong = rng.random(n) > p
    topical = np.where(wrong, rng.normal(0.3, 0.05, n), rng.normal(0.3 + true, 0.05, n))
    observed = topical.mean() - plain.mean()
    assert hs.disattenuate(observed, 1 - wrong.mean()) == pytest.approx(true, abs=1e-3)


def test_exclude_captions_and_composition():
    top, plain = hs.exclude_captions([True, True, False, False], [False, False, True, True], [True, False, True, False])
    assert top.tolist() == [False, True, False, False]
    assert plain.tolist() == [False, False, False, True]
    frame = pd.DataFrame({"topical": [True, True, True, True, False],
                          "news_event": [True, True, False, False, True],
                          "persistent_politics": [False, True, True, False, False],
                          "persistent_issue": [False, False, False, True, False]})
    c = hs.topical_composition(frame)
    assert c["topical"] == 4
    assert (c["news_only"], c["persistent_only"], c["both"], c["any_news"]) == (0.25, 0.5, 0.25, 0.5)
