"""Chapter 3 placebo check (src/models/placebo.py) on synthetic data."""

import json

import numpy as np
import pandas as pd
import pytest

from src.models import placebo as pl
from src.models import polarization_checks as pc
from src.models import polarization_null as pn
from src.utils.stats import zscore_within

CANON = {
    "rapunzel": {"kind": "folklore", "include": ["Rapunzel\\w*"]},
    "composers": {"kind": "arts", "include": ["Beethoven\\w*", "Bach"], "ambiguous": ["Chopsticks"],
                  "context": ["piano"]},
    "atlas": {"kind": "myth_religion", "include": ["Atlas"], "exclude": ["Atlas Shrugged"]},
}
LEXICON = {"trump": {"include": ["trump\\w*"], "context": ["president"], "kind": "persistent_politics"}}


def texts(*items):
    return pd.Series(items)


def test_canon_is_case_sensitive_word_bounded_with_context_and_exclusions():
    t = texts("Rapunzel, let down", "rapunzel lower", "Bachelor party", "Bach again", "Chopsticks on the piano",
              "Chopsticks for soup", "Atlas Shrugged is long", "Atlas holds it")
    tags = pl.tag_canon(t, CANON)
    assert tags.rapunzel.tolist() == [True] + [False] * 7
    assert tags.composers.tolist() == [False, False, False, True, True, False, False, False]
    assert tags.atlas.tolist() == [False] * 7 + [True]
    names, _ = pl.canon_names(t, CANON)
    assert names[0] == {"rapunzel"} and names[4] == {"chopsticks"} and names[5] == set()


def test_auto_names_drop_lone_first_names_and_sentence_starts():
    t = texts("Well Harold, it is late.", "I met Bob Dylan there.", "Uber is here. Call Uber now.",
              "Harold. It is late.", "We saw Bo Peep today.")
    found = pl.auto_names(t, tokens=["Harold", "Bob", "Dylan", "Uber", "Bo", "Peep"], first_names=["Harold", "Bob", "Bo"])
    assert found[0] == set()                       # lone first name: a vocative, not a reference
    assert found[1] == {"Bob", "Dylan"}            # paired first name counts
    assert found[2] == {"Uber"}                    # only the mid-sentence use
    assert found[3] == set()                       # sentence start
    assert found[4] == {"Bo", "Peep"}


def test_derive_auto_tokens_rules():
    t = ["I took an Uber home", "Another Uber ride", "my Uber driver", "an Island here", "an island there",
         "the island again", "a Trumpian move", "a Trumpian idea", "a Trumpian plan", "on Monday we", "on Monday I",
         "on Monday he", "a Rare name"]
    tokens, table = pl.derive_auto_tokens(t, LEXICON, first_names=[], stop=["Monday"], min_captions=3,
                                          min_cap_share=0.8)
    assert tokens == ["Uber"]
    row = table.set_index("token")
    assert row.at["Island", "cap_share"] == pytest.approx(1 / 3)   # mostly lower case: a common word
    assert row.at["Trumpian", "lexicon"] and row.at["Monday", "stop"] and row.at["Rare", "cap"] == 1


def test_image_names_description_or_concentration():
    official = np.repeat([1, 2, 3, 4], 50)
    names = pd.Series([set() for _ in official])
    for i in range(10):            # 'Beethoven' concentrated in drawing 1
        names[i] = {"beethoven"}
    for c in [1, 2, 3, 4]:         # 'elvis' spread evenly
        names[np.flatnonzero(official == c)[20]] = {"elvis"}
    names[np.flatnonzero(official == 2)[30]] = {"rapunzel"}    # named in drawing 2's description
    desc = pd.Series({1: "a man plays piano", 2: "a woman in a tower, like Rapunzel", 3: "x", 4: "y"})
    pairs = pl.image_names(names, official, desc, min_count=5, min_ratio=3)
    assert ("beethoven", 1) in pairs and ("rapunzel", 2) in pairs
    assert not any(n == "elvis" for n, _ in pairs)


def synthetic_world(n=300, drawings=6, seed=0):
    rng = np.random.default_rng(seed)
    official = np.repeat(np.arange(drawings) + 100, n)
    words = np.array(["a joke here", "Rapunzel again", "Beethoven plays", "Harold, no", "We took an Uber",
                      "Trump said", "Elon Musk did it", "Rapunzel for president", "plain text"])
    caption = words[rng.integers(0, len(words), len(official))]
    df = pd.DataFrame({"official": official, "caption": caption})
    df["plain"] = ~df.caption.str.contains("Trump")
    return df


def test_placebo_groups_are_disjoint_and_nested_in_plain():
    df = synthetic_world()
    spec = {"canon": CANON, "contemporary": ["Musk", "Elon"], "image_rule": {"min_count": 5, "min_ratio": 3.0},
            "auto": {"tokens": ["Uber", "Harold", "Beethoven", "Rapunzel"], "first_names": ["Harold"]}}
    desc = pd.Series({c: "a drawing" for c in df.official.unique()})
    out, _ = pl.placebo_groups(df, spec, desc)
    for v in pl.VARIANTS:
        assert not (out[v] & ~out.plain).any()
        assert ((out[f"{v}_free"] | out[f"{v}_image"]) == out[v]).all()
        assert not (out[f"{v}_free"] & out[f"{v}_image"]).any()
        assert not (out[v] & out.plain_prime).any()
    assert not (out.contemporary & (out.plain_prime | out.canon | out.auto)).any()
    # 'Rapunzel for president' is near-topical vocabulary: set aside, neither placebo nor plain'
    near = out.caption == "Rapunzel for president"
    assert out.loc[near, "near_named"].all() and not out.loc[near, ["canon", "plain_prime"]].any(axis=None)
    assert out.loc[out.caption == "Harold, no", "plain_prime"].all()       # lone first name stays plain
    assert out.loc[out.caption == "We took an Uber", "auto"].all()
    assert not out.loc[out.caption == "We took an Uber", "canon"].any()
    assert out.loc[out.caption.isin(["Rapunzel again", "Beethoven plays"]), "canon"].all()


def votes_frame(effect_canon=0.0, effect_topical=0.0, drawings=8, n=500, seed=1):
    """Synthetic counts with groups; extreme share falls with quality, plus planted effects."""
    rng = np.random.default_rng(seed)
    official = np.repeat(np.arange(drawings) + 100, n)
    u = rng.random(len(official))
    topical, canon = u < 0.15, (u >= 0.15) & (u < 0.3)
    m = np.clip(1.3 + 0.12 * rng.standard_normal(len(official)), 1.02, 2.9)
    e = 0.82 - 0.5 * (m - 1.3) + 0.03 * rng.standard_normal(len(official)) + effect_canon * canon \
        + effect_topical * topical
    e = np.clip(e, np.abs(m - 2), 1)
    p = np.column_stack([(e - m + 2) / 2, 1 - e, (e + m - 2) / 2])
    votes = rng.integers(80, 160, len(official))
    counts = rng.multinomial(votes, p / p.sum(axis=1, keepdims=True))
    df = pd.DataFrame(counts, columns=pc.COUNTS)
    df["official"], df["votes"] = official, votes
    df["score"] = counts @ np.array([1, 2, 3]) / votes
    df["z"] = zscore_within(df.score, df.official)
    df["n_words"] = rng.integers(3, 20, len(df)) + 3 * canon
    df["topical"], df["canon"] = topical, canon
    df["plain"] = ~topical                       # placebo captions sit inside 'plain', as in the real data
    df["plain_prime"] = ~topical & ~canon
    df["canon_free"], df["canon_image"] = canon & (u < 0.22), canon & (u >= 0.22)
    df["free"], df["image"] = topical & (u < 0.07), topical & (u >= 0.07)
    for g in ["auto", "auto_free", "auto_image", "control_free", "control_image", "contemporary", "near_named"]:
        df[g] = False
    return df


def mean_gap(observed, group, outcome="polar_matched"):
    return observed.query("group == @group and outcome == @outcome")["diff"].mean()


def test_baseline_swap_recovers_placebo_and_topical_effects():
    df = votes_frame(effect_canon=0.03, effect_topical=0.0)
    obs = pc.observed_diffs(pl.with_baseline(df), ("topical", "canon"))
    assert mean_gap(obs, "canon") == pytest.approx(0.03, abs=0.01)
    assert abs(mean_gap(obs, "topical")) < 0.01
    # against the original plain (which contains the placebo), the topical gap is pulled down
    obs_plain = pc.observed_diffs(df, ("topical",))
    assert mean_gap(obs_plain, "topical") < mean_gap(obs, "topical")
    diff = pl.paired_difference(obs, "topical", "canon")
    assert len(diff) == 8 and diff.mean() == pytest.approx(-0.03, abs=0.01)


def test_length_adjusted_keeps_a_real_gap():
    df = votes_frame(effect_canon=0.03)
    gaps = pl.length_adjusted(pl.with_baseline(df), ("canon",))
    assert set(gaps.outcome) == {"polar_length"} and len(gaps) == 8
    assert gaps["diff"].mean() == pytest.approx(0.03, abs=0.012)


def test_null_model_gets_placebo_cells_and_no_effect():
    df = pl.with_baseline(votes_frame())
    cat = pl.category(df)
    assert set(np.unique(cat)) == {"plain", "free", "image", "canon_free", "canon_image"}
    assert (cat[df.canon_free.to_numpy()] == "canon_free").all()
    model = pl.fit_null_model(df, n_iter=4, seed=3)
    assert pn._category is not None and pn._category.__module__ == pn.__name__   # patch removed
    sims = pn.null_check(df, ("canon",), n_sim=8, seed=0, model=model)
    assert abs(sims.query("outcome == 'polar_matched'").groupby("sim")["diff"].mean().mean()) < 0.006


@pytest.mark.parametrize("topical, placebo, diff, reading", [
    ((0.014, 0.01, 0.018), (0.001, -0.003, 0.005), (0.013, 0.008, 0.018), "current events"),
    ((0.014, 0.01, 0.018), (0.008, 0.005, 0.011), (0.006, 0.002, 0.010), "partial"),
    ((0.014, 0.01, 0.018), (0.013, 0.009, 0.017), (0.001, -0.004, 0.006), "specific reference"),
    ((0.014, 0.01, 0.018), (0.020, 0.016, 0.024), (-0.006, -0.010, -0.002), "specific reference (placebo larger)"),
    ((0.014, 0.01, 0.018), (0.004, -0.004, 0.012), (0.010, -0.002, 0.022), "inconclusive"),
])
def test_classify_grid(topical, placebo, diff, reading):
    assert pl.classify(topical, placebo, diff) == reading


def test_freeze_guard(tmp_path):
    path = tmp_path / "placebo.json"
    spec = {"version": "v1", "frozen_on": "2026-12-12", "canon": CANON, "note": "a"}
    pl.freeze_placebo(spec, path)
    assert json.loads(path.read_text())["frozen"] is True
    pl.freeze_placebo({**spec, "note": "b", "frozen_on": "2027-01-01"}, path)    # metadata may differ
    with pytest.raises(ValueError):
        pl.freeze_placebo({**spec, "canon": {}}, path)


def test_frozen_file_is_complete():
    spec = pl.load_placebo()
    assert spec["frozen"] and spec["version"] == "v1" and spec["frozen_on"]
    assert set(spec["auto"]["first_names"]) <= set(spec["auto"]["tokens"])
    assert {"outcome_blind", "interpretation_grid", "canon", "contemporary", "image_rule"} <= set(spec)
    texts_ = pd.Series(["x"])
    for name, entry in spec["canon"].items():        # every pattern compiles
        pl.tag_entry(texts_, entry)
