"""Scoring of the human lexicon check (src/models/ch3x_human.py), on synthetic data."""

import numpy as np
import pandas as pd
import pytest

from src.models import ch3x_human as hm


def sample():
    topics = ["a", "a", "a", "a", "b", "b"]
    r1 = ["a", "a;x", "none", "a", "b", "none"]
    r2 = ["a", "a", "none", "none", "b", "b"]
    return topics, r1, r2


def test_row_correct_needs_the_stratum_topic():
    assert hm.topic_kept(["a;b", "b", "none", ""], ["a", "a", "a", "b"]).tolist() == [True, False, False, False]
    assert hm.topic_kept(["covid_vaccine"], ["covid"]).tolist() == [False]  # no substring match


def test_strict_and_lenient_bounds():
    topics, r1, r2 = sample()
    strict, lenient = hm.bounds(hm.topic_kept(r1, topics), hm.topic_kept(r2, topics))
    assert strict.tolist() == [True, True, False, False, True, False]
    assert lenient.tolist() == [True, True, False, True, True, True]
    assert (strict <= lenient).all()


def test_adjudicated_label_lies_between_the_bounds():
    topics, r1, r2 = sample()
    adjudicated = ["a", "a;x", "none", "a", "b", "none"]  # disagreements resolved: row 3 kept, row 5 rejected
    strict, lenient = hm.bounds(hm.topic_kept(r1, topics), hm.topic_kept(r2, topics))
    adj = hm.topic_kept(adjudicated, topics)
    assert adj.tolist() == [True, True, False, True, True, False]
    assert (strict <= adj).all() and (adj <= lenient).all()
    assert hm.topic_precision(adj, topics)["precision"].tolist() == [0.75, 0.5]


def test_weighted_and_unweighted_pooling():
    topics, r1, r2 = sample()
    strict, _ = hm.bounds(hm.topic_kept(r1, topics), hm.topic_kept(r2, topics))
    prec = hm.topic_precision(strict, topics)
    assert prec.loc["a", "precision"] == 0.5 and prec.loc["b", "precision"] == 0.5
    assert prec["n"].tolist() == [4, 2]
    p = pd.Series({"a": 1.0, "b": 0.5})
    assert hm.pooled(p) == pytest.approx(0.75)
    assert hm.pooled(p, pd.Series({"a": 3, "b": 1})) == pytest.approx((3 * 1.0 + 0.5) / 4)
    # a topic without weight is ignored; matrices of draws pool row by row
    assert hm.pooled(p, pd.Series({"a": 2})) == pytest.approx(1.0)
    draws = pd.DataFrame({"a": [1.0, 0.0], "b": [0.0, 1.0]})
    assert np.allclose(hm.pooled(draws, pd.Series({"a": 1, "b": 3})), [0.25, 0.75])


def test_bootstrap_is_deterministic_stratified_and_paired():
    topics = ["a"] * 4 + ["b"] * 4
    x = np.array([1, 1, 1, 1, 0, 1, 0, 1])
    d1 = hm.bootstrap_topic_means({"x": x, "y": 1 - x}, topics, n_draws=200, seed=7)
    d2 = hm.bootstrap_topic_means({"x": x, "y": 1 - x}, topics, n_draws=200, seed=7)
    assert d1["x"].equals(d2["x"]) and list(d1["x"].columns) == ["a", "b"]
    assert (d1["x"]["a"] == 1).all()                    # resampling stays inside the topic
    assert np.allclose(d1["x"] + d1["y"], 1)            # same rows for every label set
    lo, hi = hm.interval(d1["x"]["b"])
    assert 0 <= lo <= 0.5 <= hi <= 1
    assert not d1["x"].equals(hm.bootstrap_topic_means({"x": x}, topics, n_draws=200, seed=8)["x"])


def test_kappa_sanity():
    a = ["x", "y", "x", "y"]
    assert hm.cohen_kappa(a, a) == pytest.approx(1.0)
    assert hm.cohen_kappa(a, ["y", "x", "y", "x"]) == pytest.approx(-1.0)
    assert np.isnan(hm.cohen_kappa(["x"] * 3, ["x"] * 3))  # chance agreement 1
    b, c = ["x", "x", "y", "y", "x", "y"], ["x", "y", "y", "y", "x", "x"]
    po, pe = 4 / 6, 0.5 * 0.5 + 0.5 * 0.5
    assert hm.cohen_kappa(b, c) == pytest.approx((po - pe) / (1 - pe))
    sk = pytest.importorskip("sklearn.metrics")
    assert hm.cohen_kappa(b, c) == pytest.approx(sk.cohen_kappa_score(b, c))
    ag = hm.agreement([True, True, False], [True, False, False])
    assert ag["n"] == 3 and ag["percent_agreement"] == pytest.approx(2 / 3)


def test_coverage_counts():
    cov = hm.coverage([True, True, False, False], [False, True, True, False]).set_index("category")
    assert cov.loc["human-checked topics only", "captions"] == 1
    assert cov.loc["both", "captions"] == 1
    assert cov.loc["LLM-only topics only", "captions"] == 1
    assert cov.loc["total", "captions"] == 3
    assert cov.loc["any human-checked topic", "share"] == pytest.approx(2 / 3)


def test_md_table():
    t = hm.md_table(pd.DataFrame({"a": ["x"], "b": [0.12345]}))
    assert t.splitlines() == ["| a | b |", "|---|---|", "| x | 0.123 |"]
