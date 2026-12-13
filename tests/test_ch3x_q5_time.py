import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import ch3x_q5_time as q5


def test_window_groups_gate_and_plain():
    tags = pd.DataFrame({"a": [True, True, False, False], "b": [False, False, True, False]})
    inside = pd.DataFrame({"a": [True, False, False, False], "b": [False, False, True, False]})
    top, plain = q5.window_groups(tags, inside, ["a"], ["a", "b"], gate=True)
    assert top.tolist() == [True, False, False, False]      # row 1: out of window -> not topical
    assert plain.tolist() == [False, False, False, True]    # row 2: matched by b -> not plain
    top, _ = q5.window_groups(tags, inside, ["a"], ["a"], gate=False)
    assert top.tolist() == [True, True, False, False]


def test_cell_summaries_drops_small_cells():
    per = pd.DataFrame({"diff": np.arange(12) / 100, "se": 0.01}, index=pd.Index(range(12), name="official"))
    contests = pd.DataFrame({"official": range(12), "epoch": ["P0"] * 8 + ["P1"] * 4, "regime": "A1"})
    out = q5.cell_summaries(per, contests, ["epoch", "regime"], min_cartoons=5)
    assert out["epoch"].tolist() == ["P0"] and out["cartoons"].iloc[0] == 8


def test_as_reference_matches_plain_when_reference_is_plain():
    rng = np.random.default_rng(0)
    n = 600
    d = pd.DataFrame({"official": np.repeat([1, 2], n // 2), "score": rng.uniform(1, 3, n),
                      "polar": rng.uniform(0, 1, n), "topical": rng.random(n) < 0.2})
    d["plain"] = ~d["topical"]
    direct = fx.matched_diffs(d, "topical")
    via = fx.matched_diffs(q5.as_reference(d, "topical", "plain"), "g")
    np.testing.assert_allclose(direct["diff"], via["diff"])
    # the group is removed from the reference
    frame = q5.as_reference(d.assign(all=True), "topical", "all")
    assert not (frame["g"] & frame["plain"]).any() and len(frame) == n


def test_meta_regression_recovers_slope():
    rng = np.random.default_rng(1)
    t = np.linspace(0, 8, 300)
    se = np.full(300, 0.002)
    y = 0.012 - 0.001 * t + rng.normal(0, se)
    table, info = q5.meta_regression(y, se, np.column_stack([np.ones(300), t]), ["intercept", "t"])
    slope = table.set_index("term").loc["t"]
    assert slope["low"] < -0.001 < slope["high"]
    assert info["tau2"] < 1e-6


def test_top_topics_counts():
    inside = pd.DataFrame({"x": [True, True, False, True], "y": [False, True, True, False]})
    out = q5.top_topics(inside, ["P0", "P0", "P1", "P1"], ["x", "y"], n=1)
    p0 = out.set_index("epoch").loc["P0"]
    assert p0["topic"] == "x" and p0["captions"] == 2 and len(out) == 2
