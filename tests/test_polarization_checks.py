"""Split-vote check of the Chapter 3 polarization gap (src/models/polarization_checks.py)."""

import numpy as np
import pandas as pd
import pytest
from scipy.stats import hypergeom

from src.models import polarization_checks as pc
from src.models import project_analysis as analysis
from src.utils.stats import zscore_within

GROUPS = ("topical",)


def synthetic(effect=0.0, drawings=6, n=400, share=0.2, seed=0, shift=0.0):
    """Captions whose extreme-vote share falls with quality; topical ones get ``effect`` more of it
    and a true mean rating shifted by ``shift``."""
    rng = np.random.default_rng(seed)
    official = np.repeat(np.arange(drawings) + 100, n)
    topical = rng.random(len(official)) < share
    m = np.clip(1.3 + shift * topical + 0.12 * rng.standard_normal(len(official)), 1.02, 2.9)
    e = 0.82 - 0.5 * (m - 1.3) + 0.03 * rng.standard_normal(len(official)) + effect * topical
    e = np.clip(e, np.abs(m - 2), 1)
    p = np.column_stack([(e - m + 2) / 2, 1 - e, (e + m - 2) / 2])
    votes = rng.integers(80, 160, len(official))
    counts = rng.multinomial(votes, p / p.sum(axis=1, keepdims=True))
    df = pd.DataFrame(counts, columns=pc.COUNTS)
    df["official"], df["votes"] = official, votes
    df["score"] = counts @ np.array([1, 2, 3]) / votes
    df["z"] = zscore_within(df.score, df.official)
    third = rng.random(len(df))
    df["topical"], df["plain"] = topical, ~topical & (third < 0.9)
    df["free"], df["image"] = topical & (third < 0.5), topical & (third >= 0.5)
    df["control"] = ~topical & ~df.plain
    return df


def mean_diff(frame, outcome="polar_matched", group="topical"):
    return frame.query("outcome == @outcome and group == @group")["diff"].mean()


def test_split_preserves_counts_and_halves_votes():
    df = synthetic(n=50)
    df.loc[0, pc.COUNTS + ["votes"]] = [0, 0, 7, 7]  # odd total, a single category
    a, b = pc.split_counts(df, np.random.default_rng(1))
    assert (a[pc.COUNTS].to_numpy() + b[pc.COUNTS].to_numpy() == df[pc.COUNTS].to_numpy()).all()
    assert (a[pc.COUNTS].to_numpy() >= 0).all() and (b[pc.COUNTS].to_numpy() >= 0).all()
    assert (a.votes == np.floor(df.votes / 2 + 0.5)).all() and (a.votes + b.votes == df.votes).all()
    assert np.allclose(a.polar, (a.funny + a.not_funny) / a.votes)
    assert a.loc[0, "funny"] == 4 and b.loc[0, "funny"] == 3


def test_split_is_hypergeometric():
    counts = pd.DataFrame(np.tile([6, 10, 4], (40000, 1)), columns=pc.COUNTS)
    a, _ = pc.split_counts(counts, np.random.default_rng(2))
    freq = a.not_funny.value_counts(normalize=True).sort_index()
    assert np.abs(freq - hypergeom(20, 6, 10).pmf(freq.index)).max() < 0.01
    assert np.allclose(a[pc.COUNTS].mean(), [3, 5, 2], atol=0.03)


def test_polar_diffs_reproduces_world_scores():
    df = synthetic(effect=0.03, n=200)
    observed = pc.observed_diffs(df, groups=tuple(analysis.WORLD_GROUPS))
    expected = analysis.world_scores(df)
    merged = expected.merge(observed, on=["outcome", "group", "official"], how="outer", indicator=True)
    assert (merged["_merge"] == "both").all()
    assert np.allclose(merged.diff_x, merged.diff_y)


def test_no_effect_gives_about_zero():
    checks = pc.split_vote_check(synthetic(), groups=GROUPS, n_rep=4, seed=0)
    table = pc.summarize_checks(checks)
    assert abs(table.loc[("split", "polar_matched", "topical"), "mean"]) < 0.01
    assert abs(table.loc[("split", "polar_adjusted", "topical"), "mean"]) < 0.01


def test_planted_effect_recovered_in_every_drawing():
    df = synthetic(effect=0.05)
    checks = pc.split_vote_check(df, groups=GROUPS, n_rep=4, seed=0)
    table = pc.summarize_checks(checks)
    for mode in ["split", "same_half"]:
        for outcome in pc.OUTCOMES:
            row = table.loc[(mode, outcome, "topical")]
            assert row["mean"] == pytest.approx(0.05, abs=0.012)
            assert row["above_min"] == 6
    assert table.loc[("split", "polar_matched", "topical"), "observed"] == pytest.approx(0.05, abs=0.012)


def test_split_vote_check_is_reproducible():
    df = synthetic(n=100)
    one = pc.split_vote_check(df, groups=GROUPS, n_rep=3, seed=7)
    two = pc.split_vote_check(df, groups=GROUPS, n_rep=3, seed=7)
    pd.testing.assert_frame_equal(one, two)
    shorter = pc.split_vote_check(df, groups=GROUPS, n_rep=2, seed=7)
    pd.testing.assert_frame_equal(shorter, one[one.rep < 2].reset_index(drop=True))
    other = pc.split_vote_check(df, groups=GROUPS, n_rep=3, seed=8)
    assert not np.allclose(one["diff"], other["diff"])


def test_min_n_drops_sparse_drawings():
    df = synthetic(n=100)
    df.loc[df.official == 100, "topical"] = False
    df.loc[df.index[df.official == 100][:3], "topical"] = True  # three topical captions only
    out = pc.observed_diffs(df, groups=GROUPS, min_n=5)
    assert 100 not in set(out.official) and out.groupby("outcome").size().eq(5).all()


def test_world_groups_splits_controls_by_image(monkeypatch):
    texts = {1: ["Amazon delivered it.", "Order it on Amazon prime delivery", "Plain words here.", "Tinder date"],
             2: ["Nothing to see.", "Amazon again.", "Plain.", "More plain."],
             3: ["Plain text.", "Brexit means Brexit.", "Still plain.", "Calm."]}
    rows = [(o, t) for o, captions in texts.items() for t in captions]
    df = pd.DataFrame(rows, columns=["official", "caption"])
    df["description"] = df.official.map({1: "A man with drones.", 2: "A dog on a date.", 3: "A table."})
    windows = pd.DataFrame(index=pd.Index([1, 2, 3], name="official"))
    monkeypatch.setattr(analysis, "contest_windows", lambda d: windows)
    out, world = pc.world_groups(df)
    assert ("amazon", 1) in world["image_pairs"] and ("amazon", 2) not in world["image_pairs"]
    assert out.control_image.tolist() == [True, True, False, False] + [False] * 8
    assert out.control_free.tolist() == [False] * 3 + [True] + [False, True] + [False] * 6
    assert (out.control_free | out.control_image).eq(out.control).all()
    assert out.topical.sum() == 1 and out.free.sum() == 1
    assert out.news_event.sum() == 1 and out[list(pc.KINDS)].any(axis=1).eq(out.topical).all()


def test_world_tags_flags_match_world_groups(monkeypatch):
    texts = {1: ["Amazon delivered it.", "Tinder date", "Brexit means Brexit.", "Plain words here."],
             2: ["Trump shredded his taxes.", "Trump again.", "Brexit chaos.", "Plain."],
             3: ["Plain text.", "Amazon prime delivery order", "Still plain.", "Calm."]}
    rows = [(o, t) for o, captions in texts.items() for t in captions]
    df = pd.DataFrame(rows, columns=["official", "caption"])
    df["description"] = df.official.map({1: "A man with drones.", 2: "A paper shredder.", 3: "A table."})
    windows = pd.DataFrame(index=pd.Index([1, 2, 3], name="official"))
    monkeypatch.setattr(analysis, "contest_windows", lambda d: windows)
    original = df.copy()
    tagged, tag_world = analysis.world_tags(df)
    grouped, group_world = pc.world_groups(df)
    flags = ["topical", "image", "free", "control", "plain"]
    assert list(tagged.columns) == [*df.columns, *flags]
    pd.testing.assert_frame_equal(tagged[flags], grouped[flags])
    pd.testing.assert_frame_equal(tagged[list(df.columns)], df)
    pd.testing.assert_frame_equal(df, original)  # the caller's frame gets no new columns
    assert tag_world["image_pairs"] == group_world["image_pairs"]
    assert tagged.image.any() and tagged.free.any() and tagged.control.any() and tagged.plain.any()
