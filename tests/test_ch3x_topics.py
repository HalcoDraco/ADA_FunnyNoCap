"""Caption term bursts and dated topic tagging of the Chapter 3 extension (synthetic data)."""

import numpy as np
import pandas as pd

from src.models import ch3x_topics as tx


def _archive(seed=0):
    """Two periods of 6 contests; 'zoom call' is spread over period B, 'giraffe' sits in one contest of B."""
    rng = np.random.default_rng(seed)
    filler = ["the dog ate my homework", "we need a bigger boat", "is this the right office",
              "my lawyer will call you", "nobody told me about the dress code", "the soup is cold again"]
    rows = []
    for contest in range(12):
        period = "A" if contest < 6 else "B"
        for i in range(60):
            text = filler[rng.integers(len(filler))]
            if period == "B" and i < 10:
                text = "sorry, I was on a zoom call"
            if contest == 8 and i >= 10 and i < 50:
                text = "the giraffe is my therapist"
            rows.append(dict(official=600 + contest, period=period, caption=text))
    return pd.DataFrame(rows)


def test_caption_terms_drop_stop_words_and_keep_content_bigrams():
    terms = set(tx.caption_terms("Sorry, I was on a Zoom call with Trump's lawyer"))
    assert {"zoom", "call", "zoom call", "trump", "lawyer"} <= terms
    assert "sorry" in terms and "on" not in terms and "on a" not in terms
    assert "call trump" not in terms and "trump lawyer" in terms  # possessive dropped by world.tokenize


def test_bursts_keep_spread_terms_and_drop_single_contest_artefacts():
    df = _archive()
    X, terms = tx.term_matrix(df.caption, min_df=1)
    b = tx.bursts(X, terms, df.period, df.official, min_captions=30)
    got = b[b.period == "B"].set_index("term")
    assert "zoom call" in got.index and got.loc["zoom call", "n_contests"] == 6
    assert got.loc["zoom call", "top_share"] <= 0.4 and got.loc["zoom call", "z"] > 0
    assert "giraffe" not in got.index  # 40 hits, all in contest 608
    loose = tx.bursts(X, terms, df.period, df.official, min_captions=30, max_top_share=1.0, min_contests=1)
    assert "giraffe" in set(loose[loose.period == "B"].term)
    assert not len(b[(b.period == "A") & (b.term == "zoom call")])


def test_coverage_shares_per_group():
    df = pd.DataFrame({"epoch": ["P0", "P0", "P1", "P1"],
                       "caption": ["Trump again", "a dog", "the dog", "Brexit means Brexit"]})
    lex = {"trump": {"include": ["trump"]}, "brexit": {"include": ["brexit"]}}
    cov = tx.coverage(df, lex)
    assert cov.loc["P0", "trump"] == 50 and cov.loc["P1", "brexit"] == 50 and cov.loc["P1", "any"] == 50
    assert cov.loc["P0", "n_captions"] == 2


def test_dated_include_and_active_window():
    df = pd.DataFrame({"official": [1, 2, 3, 4],
                       "submission_end": pd.to_datetime(["2019-05-05", "2021-06-06", "2021-06-06", "2019-05-05"]),
                       "caption": ["Ask the president", "Ask the president", "Trump golfs", "Donald Duck says hi"]})
    lex = {"trump": {"include": ["trump"], "exclude": ["donald duck"], "ambiguous": ["donald"],
                     "context": ["golf"], "dated_include": [["the president", None, "2021-01-19"]],
                     "active": [["2015-06-16", "2021-01-19"]], "kind": "persistent_politics"}}
    tags = tx.tag_dated(df, lex)
    assert tags["trump"].tolist() == [True, False, True, False]
    inside, outside = tx.in_window(df, lex, tags)
    assert inside["trump"].tolist() == [True, False, False, False]
    assert outside["trump"].tolist() == [False, False, True, False]
    counts = tx.candidate_counts(df, lex, tags).iloc[0]
    assert (counts.n_captions, counts.n_out_of_window, counts.n_all) == (1, 1, 2)
    ex = tx.examples(df, tags["trump"], lex["trump"], n=5)
    assert set(ex.matched) == {"the president", "trump"}


def test_quarter_labels():
    assert list(tx.quarter_of(pd.to_datetime(["2020-03-29", "2020-04-05"]))) == ["2020Q1", "2020Q2"]
