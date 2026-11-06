import numpy as np
import pandas as pd
import pytest

from src.models.wording import (clip_tails, demean_within, feature_design, loco_pair_accuracy, pair_accuracy,
                                per_cartoon_betas, same_joke_pairs, surface_features, variance_split,
                                within_cluster_ols, within_signal_share)


def _jokes(n_clusters=400, size=4, seed=0):
    """Good jokes are long (a cluster-level confound); within a joke, wording adds 0.3 per SD."""
    rng = np.random.default_rng(seed)
    cluster = np.repeat(np.arange(n_clusters), size)
    quality = rng.normal(size=n_clusters)[cluster]
    x = 2 * quality + rng.normal(size=cluster.size)
    return pd.DataFrame(dict(y=quality + 0.3 * (x - 2 * quality) + 0.1 * rng.normal(size=cluster.size),
                             x=x, cluster=cluster, cartoon=cluster % 20, se=0.1))


def test_demean_within_zeroes_group_means():
    df = pd.DataFrame(dict(a=[1.0, 3.0, 10.0, 20.0]))
    assert demean_within(df, [0, 0, 1, 1]).a.tolist() == [-1, 1, -5, 5]


def test_within_cluster_ols_removes_the_joke_level_confound():
    df = _jokes()
    fit = within_cluster_ols(df, "y", ["x"], "cluster", "cartoon")
    naive = np.polyfit(df.x, df.y, 1)[0] * df.x.std()
    assert naive > 0.8
    assert fit.loc["x", "beta"] == pytest.approx(0.3 * 0.866, abs=0.03)  # within SD = sqrt(3/4)


def test_within_cluster_ols_drops_singletons():
    df = pd.concat([_jokes(), pd.DataFrame(dict(y=[9.0], x=[9.0], cluster=[-1], cartoon=[0], se=[0.1]))],
                   ignore_index=True)
    assert within_cluster_ols(df, "y", ["x"], "cluster", "cartoon").attrs["n"] == len(df) - 1


def test_inference_uses_the_number_of_cartoons():
    from scipy.stats import t
    df = _jokes()
    result = within_cluster_ols(df, "y", ["x"], "cluster", "cartoon")
    assert result.attrs["inference_df"] == 19
    expected = 2 * t.sf(abs(result.loc["x", "beta"] / result.loc["x", "se"]), 19)
    assert result.loc["x", "p"] == pytest.approx(expected)


def test_same_joke_pairs_orders_and_filters():
    df = pd.DataFrame(dict(y=[1.0, 2.0, 2.05, 5.0], se=0.1, cluster=[0, 0, 0, 1]))
    assert len(same_joke_pairs(df, "cluster", "y", "se")) == 3
    strict = same_joke_pairs(df, "cluster", "y", "se", min_gap_se=2)
    assert set(zip(strict.win, strict.lose)) == {(1, 0), (2, 0)}


def test_pair_accuracy_counts_ties_as_half():
    df = pd.DataFrame(dict(f=[2.0, 1.0, 1.0, 1.0], cartoon=[0, 0, 0, 0]))
    pairs = pd.DataFrame(dict(win=[0, 2], lose=[1, 3]))
    assert pair_accuracy(df, pairs, "f", "cartoon").loc[0] == 0.75
    assert pair_accuracy(df, pairs, "f", "cartoon", higher_wins=False).loc[0] == 0.25


def test_surface_features():
    pytest.importorskip("wordfreq")
    pytest.importorskip("vaderSentiment")
    f = surface_features(["Are we there yeti?", "I love \"you\"!"])
    assert f.n_words.tolist() == [4, 3]
    assert f.question.tolist() == [1, 0]
    assert f.exclamation.tolist() == [0, 1]
    assert f.quote.tolist() == [0, 1]
    assert f.personal[0] == 0.25 and f.sentiment[1] > 0
    assert f.no_end_punct.tolist() == [0, 0]
    flags = surface_features(["no capital and no stop", "SHOUTING HERE."])
    assert flags.lower_start.tolist() == [1, 0] and flags.no_end_punct.tolist() == [1, 0]
    assert flags.all_caps.tolist() == [0, 1]


def test_same_joke_pairs_caps_large_clusters():
    df = pd.DataFrame(dict(y=np.arange(10.0), se=0.1, cluster=0))
    assert len(same_joke_pairs(df, "cluster", "y", "se", max_per_cluster=5)) == 5


def test_clip_tails_only_touches_extremes():
    df = pd.DataFrame(dict(x=np.r_[np.arange(999.0), 1e9]))
    assert clip_tails(df, ["x"]).x.max() < 1000 and clip_tails(df, ["x"]).x.median() == df.x.median()


def test_loco_pair_accuracy_finds_a_transferable_signal_only():
    df = _jokes()
    pairs = same_joke_pairs(df, "cluster", "y", "se", max_per_cluster=3)
    x = df[["x"]].to_numpy()
    noise = np.random.default_rng(1).normal(size=x.shape)
    assert loco_pair_accuracy(df, pairs, "cartoon", lambda rows: x).mean() > 0.85  # ceiling is 0.90
    assert abs(loco_pair_accuracy(df, pairs, "cartoon", lambda rows: noise).mean() - 0.5) < 0.05


def test_within_signal_share():
    df = pd.DataFrame(dict(y=[0.0, 2.0, 4.0, 6.0], se=1.0, cluster=[0, 0, 1, 1]))
    out = within_signal_share(df, "y", "se", "cluster")
    assert out["within_var"] == 2 and out["noise_var"] == 1 and out["signal_share"] == 0.5


def test_per_cartoon_betas_has_one_row_per_cartoon():
    out = per_cartoon_betas(_jokes(), "y", ["x"], "cluster", "cartoon")
    assert len(out) == 20 and (out.x > 0).all()


def test_variance_split_adds_up_and_ignores_singletons():
    df = pd.DataFrame(dict(y=[0.0, 2.0, 4.0, 6.0, 99.0], se=1.0, cluster=[0, 0, 1, 1, 2]))
    out = variance_split(df, "y", "se", "cluster")
    assert out["versions"] == 1 and out["noise"] == 1
    assert out["joke"] + out["versions"] + out["noise"] == pytest.approx(out["total"])


def test_weighted_within_matches_explicit_fixed_effects():
    import statsmodels.api as sm
    df = _jokes(n_clusters=12)
    df["weight"] = np.exp(df.x / 2)
    fit = within_cluster_ols(df, "y", ["x"], "cluster", "cartoon", weights="weight")
    design = pd.concat([df[["x"]], pd.get_dummies(df.cluster, dtype=float)], axis=1)
    expected = sm.WLS(df.y, design, weights=df.weight).fit().params["x"]
    sd = demean_within(df[["x"]], df.cluster, df.weight).x.std()
    assert fit.loc["x", "beta"] == pytest.approx(expected * sd)


def test_prediction_preprocessing_learns_only_from_training_rows():
    df = pd.DataFrame(dict(log_words=[1., 2., 3., 1000.]))
    train = np.array([True, True, True, False])
    first = feature_design(df, ["log_words"])(train)
    df.loc[3, "log_words"] = -1000
    second = feature_design(df, ["log_words"])(train)
    np.testing.assert_allclose(first[:3], second[:3])


def test_heterogeneous_noise_accounts_for_group_sizes():
    df = pd.DataFrame(dict(y=[0., 1., 2., 3., 5.], se=[1., 1., 2., 2., 2.], cluster=[0, 0, 1, 1, 1]))
    expected = ((1 - 1/2) * 2 + (1 - 1/3) * 12) / 3
    assert within_signal_share(df, "y", "se", "cluster")["noise_var"] == pytest.approx(expected)


def test_token_loss_chunks_preserve_caption_boundaries(monkeypatch):
    from types import SimpleNamespace
    torch = pytest.importorskip("torch")
    import src.models.wording as wording

    class Tokenizer:
        bos_token_id = 0

        def __call__(self, text):
            return {"input_ids": [ord(c) % 6 + 1 for c in text]}

    tokenizer = Tokenizer()
    model = SimpleNamespace(config=SimpleNamespace(n_positions=32),
        transformer=lambda ids, attention_mask: SimpleNamespace(
            last_hidden_state=torch.nn.functional.one_hot(ids, num_classes=7).float()),
        lm_head=lambda hidden: 2 * hidden)
    monkeypatch.setattr(wording, "_lm", lambda name: (model, tokenizer, "cpu"))
    texts = ["abcdef" * n for n in [1, 3, 2, 4, 1, 2, 3, 4]]
    contexts = ["", "xy"] * 4
    actual = wording._token_nll(texts, contexts, "toy", batch_size=16)
    for loss, text, context in zip(actual, texts, contexts):
        tail = tokenizer(" " + text)["input_ids"][:16]
        previous = [tokenizer(context)["input_ids"][-1] if context else 0, *tail[:-1]]
        expected = np.log(np.exp(2) + 6) - 2 * (np.array(previous) == tail)
        np.testing.assert_allclose(loss, expected, atol=1e-6)
