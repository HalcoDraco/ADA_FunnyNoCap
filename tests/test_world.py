"""Sanity checks of the Chapter 3 lexicon tools (src/models/world.py, Part 2)."""

import os

import numpy as np
import pandas as pd
import pytest

from src.models.world import (cartoon_diff, diff_summary, expand_lexicon, fix_after_validation,
                              freeze_lexicon, labels_to_frame, load_lexicon, log_odds, polarization,
                              residual_within, save_lexicon, self_context, tag_captions, vote_shares,
                              window_mean, window_of, within_spearman)

LEX = {
    "trump": {"include": [r"trumps?"], "ambiguous": [r"donald"], "context": [r"president", r"tax\w*"],
              "exclude": [r"donald duck", r"trump cards?"]},
    "border_wall": {"include": [r"border walls?", r"build(?:s|ing)? (?:a|the|that) wall"],
                    "ambiguous": [r"walls?"], "context": [r"mexic\w*", r"border"],
                    "exclude": [r"wall street"], "broad": [r"walls?"]},
    "metoo": {"include": [r"#\s?me ?too\w*", r"metoo\w*"], "ambiguous": [r"me ?too"],
              "context": [r"movement", r"harass\w*", r"kavanaugh"]},
}
LEXICON_FILE = os.path.join("data", "lexicon", "world_topics_v1.json")
DRAFT_FILE = os.path.join("data", "lexicon", "world_topics_v1_draft.json")


def tag(texts, variant="default"):
    return tag_captions(pd.Series(texts), LEX, variant=variant)


def test_word_boundaries():
    t = tag(["He plays the trumpet.", "Trump is here.", "Trumps everywhere"])
    assert t["trump"].tolist() == [False, True, True]


def test_wall_needs_context():
    t = tag(["Look at the wall.", "Build the wall!", "A wall on the Mexican side", "Wall Street border"])
    assert t["border_wall"].tolist() == [False, True, True, False]


def test_me_too_reply_is_not_metoo():
    t = tag(["Me too!", "I'll have the soup, me too.", "#MeToo", "The me too movement", "#Me Too era"])
    assert t["metoo"].tolist() == [False, False, True, True, True]


def test_exclusions_are_removed_before_matching():
    t = tag(["Donald Duck is here", "Donald, the president, is here", "Play your trump card",
             "Donald Duck and Donald's taxes"])
    assert t["trump"].tolist() == [False, True, False, True]


def test_variants():
    texts = ["the wall of my room", "build the wall", "a wall at the border"]
    strict, default, broad = (tag(texts, v)["border_wall"].tolist() for v in ["strict", "default", "broad"])
    assert strict == [False, True, False]
    assert default == [False, True, True]
    assert broad == [True, True, True]
    with pytest.raises(ValueError):
        tag(texts, "loose")


def test_tag_captions_shape_and_index():
    df = pd.DataFrame({"caption": ["Trump", "nothing", "build a wall"]}, index=[10, 20, 30])
    t = tag_captions(df, LEX)
    assert t.shape == (3, 3) and list(t.columns) == list(LEX) and list(t.index) == [10, 20, 30]
    assert t.dtypes.eq(bool).all()
    plain = tag_captions(df["caption"], {"trump": r"trump"})        # plain {label: regex} also works
    assert plain["trump"].tolist() == [True, False, False]


def test_self_context_finds_rule_bug():
    bad = {"ambiguous": [r"harass\w*"], "context": [r"harass\w*", r"hr"]}
    assert self_context(pd.Series(["I was harassed", "HR called"]), bad) == ["harassed"]
    assert self_context(pd.Series(["I was harassed"]), LEX["metoo"]) == []


def test_log_odds_sign():
    a = pd.Series({"wall": 50, "the": 100})
    b = pd.Series({"wall": 5, "the": 100})
    out = log_odds(a, b, prior=pd.Series({"wall": 1.0, "the": 1.0}))
    assert out.loc["wall", "z"] > 0 > out.loc["the", "z"]     # over-used in a -> positive
    assert out.index[0] == "wall"
    flipped = log_odds(b, a, prior=pd.Series({"wall": 1.0, "the": 1.0}))
    assert np.sign(flipped.loc["wall", "delta"]) == -np.sign(out.loc["wall", "delta"])


def test_save_load_roundtrip(tmp_path):
    path = save_lexicon(LEX, str(tmp_path / "lex.json"), version="test")
    assert load_lexicon(path) == LEX


def test_labels_to_frame():
    t = labels_to_frame(["trump;metoo", "none", ""], ["trump", "metoo", "border_wall"])
    assert t.values.tolist() == [[True, True, False], [False, False, False], [False, False, False]]


def test_score_helpers():
    df = pd.DataFrame({"official": [1, 1, 1, 2, 2, 2], "z": [1.0, 0.0, -1.0, 2.0, 0.0, 1.0],
                       "funny": [2, 0, 1, 1, 1, 1], "not_funny": [2, 4, 1, 1, 1, 1], "votes": [4, 4, 4, 4, 4, 4]})
    assert polarization(df).tolist() == [1.0, 1.0, 0.5, 0.5, 0.5, 0.5]
    d = cartoon_diff(df, [True, False, False, True, False, False])
    assert d.loc[1, "diff"] == pytest.approx(1.5) and d.loc[2, "diff"] == pytest.approx(1.5)
    df["x"] = [0.0, 1.0, 2.0, 0.0, 1.0, 2.0]
    df["y"] = 3 + 2 * df["x"] ** 2
    assert np.allclose(residual_within(df, "y", "x"), 0)


@pytest.mark.skipif(not os.path.exists(LEXICON_FILE), reason="lexicon not built yet")
def test_frozen_lexicon_has_no_rule_bug():
    lex = load_lexicon(LEXICON_FILE)
    assert len(lex) == 20
    t = tag_captions(pd.Series(["He plays the trumpet", "Look at the wall", "Me too!",
                                "I like Wall Street", "Build the wall", "#MeToo"]), lex)
    assert not t.loc[:3].any().any()
    assert t.at[4, "border_wall"] and t.at[5, "metoo"]


def test_freeze_lexicon_writes_once_then_guards(tmp_path):
    path = str(tmp_path / "lex.json")
    assert freeze_lexicon(LEX, path, version="v1") == LEX            # first call writes
    assert freeze_lexicon(LEX, path, version="v1") == LEX            # second call only checks
    changed = {**LEX, "trump": {"include": [r"trump"]}}
    with pytest.raises(ValueError, match="v2"):
        freeze_lexicon(changed, path, version="v1")
    unfrozen = str(tmp_path / "draft.json")
    save_lexicon(LEX, unfrozen, version="draft")
    with pytest.raises(ValueError, match="not frozen"):
        freeze_lexicon(LEX, unfrozen, version="v1")


def test_windows():
    windows = pd.DataFrame({"official": [1, 2], "sub_start": pd.to_datetime(["2019-01-01", "2019-01-15"]),
                            "submission_end": pd.to_datetime(["2019-01-07", "2019-01-21"])})
    assert window_of(pd.Timestamp("2019-01-07"), windows) == 1
    assert np.isnan(window_of(pd.Timestamp("2019-01-10"), windows))
    series = pd.Series(1.0, index=pd.date_range("2019-01-01", "2019-01-31"))
    series["2019-01-15":"2019-01-21"] = 3.0
    assert window_mean(series, windows).tolist() == [1.0, 3.0]


def test_vote_shares_and_summaries():
    df = pd.DataFrame({"official": [1, 1, 2, 2], "g": [True, False, True, False],
                       "not_funny": [2, 4, 1, 3], "somewhat_funny": [1, 0, 2, 0], "funny": [1, 0, 1, 1],
                       "votes": [4, 4, 4, 4], "x": [1, 2, 1, 2], "y": [2, 1, 2, 1]})
    assert vote_shares(df, "g").tolist() == pytest.approx([0.375, 0.375, 0.25])
    assert within_spearman(df, "x", "y").tolist() == pytest.approx([-1.0, -1.0])
    d = pd.DataFrame({"n_topical": [5, 5, 1], "diff": [0.2, -0.1, 9.0]}, index=[10, 11, 12])
    out = diff_summary({"g": d}, drop=[11])
    assert out[["cartoons", "negative"]].values.tolist() == [[2, 1], [1, 0]]
    assert out["median"].tolist() == pytest.approx([0.05, 0.2])


@pytest.mark.skipif(not (os.path.exists(LEXICON_FILE) and os.path.exists(DRAFT_FILE)), reason="lexicon not built yet")
def test_draft_plus_changes_gives_frozen_lexicon():
    draft = load_lexicon(DRAFT_FILE)
    assert fix_after_validation(expand_lexicon(draft)) == load_lexicon(LEXICON_FILE)
    assert load_lexicon(DRAFT_FILE) == draft                          # the helpers copy, never mutate
