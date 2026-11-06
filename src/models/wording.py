"""Chapter 2 features and models: how a joke is written, holding the joke itself fixed.

Surface features need only the caption. The main notebook loads frozen SmolLM2 scores;
the original GPT-2 utilities below are retained for compatibility and are not called by it. ``within_cluster_ols`` is the main estimator: captions are
compared only with other phrasings of the same joke, through cluster fixed effects.
"""

import hashlib
import os
import re
from functools import lru_cache

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from src.utils.text import normalize_caption
from src.models.embeddings import MODEL_CACHE, MODEL_REVISIONS, _device

GPT2 = "gpt2"
CACHE = os.path.join("data", "interim", "wording")
CONTENT = ["log_words", "mean_word_len", "mean_zipf", "min_zipf", "personal", "question", "quote",
           "sentiment", "names", "surprisal", "end_surprisal", "scene_fit"]
POLISH = ["exclamation", "no_end_punct", "lower_start", "all_caps", "unknown_words"]
FEATURES = CONTENT + POLISH
_CLIPPED = ["log_words", "mean_word_len", "mean_zipf", "min_zipf", "names", "surprisal",
            "end_surprisal", "scene_fit"]
_TRAILING = re.compile(r"[\W_]+$")
_PERSONAL = {"i", "me", "my", "mine", "we", "us", "our", "you", "your", "yours"}


def surface_features(captions):
    """Word- and punctuation-level features of each caption, one row per caption."""
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    from wordfreq import zipf_frequency
    vader = SentimentIntensityAnalyzer()
    rows = []
    for caption in captions:
        words = normalize_caption(caption).split()
        zipf = [zipf_frequency(w, "en") for w in words]
        letters = [ch for ch in caption if ch.isalpha()]
        rows.append(dict(
            n_words=len(words),
            mean_word_len=float(np.mean([len(w) for w in words])) if words else 0.0,
            mean_zipf=float(np.mean(zipf)) if zipf else 0.0,
            min_zipf=min(zipf) if zipf else 0.0,
            personal=float(np.mean([w in _PERSONAL for w in words])) if words else 0.0,
            question=caption.rstrip(" \"'”’").endswith("?"),
            exclamation="!" in caption,
            quote=bool(re.search(r"[\"“”]", caption)),
            sentiment=vader.polarity_scores(caption)["compound"],
            no_end_punct=caption.rstrip(" \"'”’)")[-1:] not in (".", "?", "!"),
            lower_start=caption.lstrip(" \"'“‘(")[:1].islower(),
            all_caps=len(letters) > 3 and all(ch.isupper() for ch in letters),
            unknown_words=float(np.mean([z == 0 for z in zipf])) if zipf else 0.0,
        ))
    flags = ["question", "exclamation", "quote", "no_end_punct", "lower_start", "all_caps"]
    return pd.DataFrame(rows).astype(dict.fromkeys(flags, float))


def proper_name_count(captions, batch_size=512):
    """Number of named entities per caption (spaCy small English model)."""
    import spacy
    nlp = spacy.load("en_core_web_sm", disable=["lemmatizer", "attribute_ruler"])
    docs = nlp.pipe(map(str, captions), batch_size=batch_size)
    return np.array([len(doc.ents) for doc in docs], dtype=np.int32)


@lru_cache(maxsize=1)
def _lm(model_name):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    device = _device()
    dtype = torch.float16 if device == "mps" else torch.float32
    model = AutoModelForCausalLM.from_pretrained(
        model_name, cache_dir=MODEL_CACHE, revision=MODEL_REVISIONS.get(model_name), dtype=dtype
    ).to(device).eval()
    tokenizer = AutoTokenizer.from_pretrained(model_name, cache_dir=MODEL_CACHE,
                                               revision=MODEL_REVISIONS.get(model_name))
    return model, tokenizer, device


def _token_nll(texts, contexts, model_name, batch_size):
    """Per-token negative log-likelihood of each text after its context (nats).

    Returns one array per text. Without a context, the end-of-text token is the context,
    so that the first word of the caption is also scored. The vocabulary projection runs
    only on the positions that predict the text: on all positions it dominates GPU memory.
    """
    import torch
    model, tokenizer, device = _lm(model_name)
    bos, max_len = tokenizer.bos_token_id, model.config.n_positions
    pairs = []
    for text, context in zip(texts, contexts):
        tail = tokenizer(" " + text.strip())["input_ids"][:max_len // 2]
        head = tokenizer(context.strip())["input_ids"] if context else []
        pairs.append(([bos] + head[-(max_len - len(tail) - 1):], tail))
    order = np.argsort([len(h) + len(t) for h, t in pairs])  # similar lengths, little padding
    out = [None] * len(pairs)
    for start in range(0, len(order), batch_size):
        batch = order[start:start + batch_size]
        width = max(len(pairs[i][0]) + len(pairs[i][1]) for i in batch)
        ids = torch.full((len(batch), width), bos, dtype=torch.long)
        mask = torch.zeros((len(batch), width), dtype=torch.long)
        scored = torch.zeros((len(batch), width), dtype=torch.bool)  # positions predicting the text
        for row, i in enumerate(batch):
            head, tail = pairs[i]
            ids[row, :len(head) + len(tail)] = torch.tensor(head + tail)
            mask[row, :len(head) + len(tail)] = 1
            scored[row, len(head) - 1:len(head) + len(tail) - 1] = True
        ids, mask, scored = ids.to(device), mask.to(device), scored.to(device)
        with torch.no_grad():
            hidden = model.transformer(ids, attention_mask=mask).last_hidden_state
            selected = hidden[scored]
            targets = torch.roll(ids, -1, dims=1)[scored]
            losses = []
            # The vocabulary projection is the memory bottleneck; score 64 tokens at a time.
            for token_start in range(0, len(targets), 64):
                stop = token_start + 64
                logits = model.lm_head(selected[token_start:stop]).float()
                losses.append(torch.nn.functional.cross_entropy(
                    logits, targets[token_start:stop], reduction="none").cpu().numpy())
                del logits
            nll = np.concatenate(losses)
        del ids, mask, scored, hidden, selected, targets
        if device == "mps":
            torch.mps.empty_cache()
        for i, chunk in zip(batch, np.split(nll, np.cumsum([len(pairs[i][1]) for i in batch])[:-1])):
            out[i] = chunk
    return out


def lm_features(captions, descriptions, model_name=GPT2, cache_dir=CACHE, batch_size=16):
    """GPT-2 surprisal features of each caption, with and without its cartoon description.

    surprisal       mean token NLL of the caption alone: log-perplexity, length-normalised
    end_surprisal   NLL of the last token minus the mean NLL of the others, on the caption
                    without trailing punctuation (a final "." is near-certain, so it would
                    measure punctuation): is the least predictable word saved for the end?
    scene_fit       mean token log p(c | description) - log p(c | nothing): how much the
                    scene makes the caption more likely (pointwise mutual information)
    """
    captions = [str(c) for c in captions]
    descriptions = [str(d) for d in descriptions]
    key = "\n".join(c + "\t" + d for c, d in zip(captions, descriptions))
    digest = hashlib.md5(key.encode()).hexdigest()[:12]
    path = os.path.join(cache_dir, f"{model_name}_v2_{digest}.parquet") if cache_dir else None
    if path and os.path.exists(path):
        return pd.read_parquet(path)
    alone = _token_nll(captions, [""] * len(captions), model_name, batch_size)
    bare = _token_nll([_TRAILING.sub("", c) or c for c in captions], [""] * len(captions),
                      model_name, batch_size)
    scene = _token_nll(captions, [d + "\nCaption:" for d in descriptions], model_name, batch_size)
    df = pd.DataFrame(dict(
        surprisal=[a.mean() for a in alone],
        end_surprisal=[b[-1] - b[:-1].mean() if len(b) > 1 else 0.0 for b in bare],
        scene_fit=[a.mean() - s.mean() for a, s in zip(alone, scene)],
    )).astype("float32")
    if path:
        os.makedirs(cache_dir, exist_ok=True)
        df.to_parquet(path)
    if _device() == "mps":
        import torch
        torch.mps.empty_cache()
    return df


def demean_within(df, groups, weights=None):
    """Subtract the group mean from every column (the within transformation)."""
    groups = np.asarray(groups)
    if weights is None:
        return df - df.groupby(groups).transform("mean")
    weights = pd.Series(np.asarray(weights), index=df.index)
    means = df.mul(weights, axis=0).groupby(groups).transform("sum")
    means = means.div(weights.groupby(groups).transform("sum"), axis=0)
    return df - means


def within_cluster_ols(df, y, features, cluster, cartoon, weights=None):
    """OLS of ``y`` on ``features`` with joke-cluster fixed effects.

    Fits y_ij - mean_j(y) = (x_ij - mean_j(x))'beta + e_ij for caption i of cluster j, so
    beta only uses differences between phrasings of one joke. Singleton clusters drop out.
    Features are standardised on the within-cluster scale: beta is the change in ``y``
    per within-cluster SD. Standard errors are clustered by cartoon, the level at which
    captions are not independent. Returns one row per feature, plus the fit in ``.attrs``.
    """
    data = df[[y, *features, cluster, cartoon]].copy()
    if weights is not None:
        data["_w"] = df[weights]
    data = data[data.groupby(cluster)[y].transform("size") > 1]
    within = demean_within(data[[y, *features]], data[cluster], data["_w"] if weights is not None else None)
    x = within[features] / within[features].std()
    model = sm.WLS(within[y], x, weights=data["_w"] if weights is not None else 1.0)
    fit = model.fit(cov_type="cluster", cov_kwds=dict(groups=data[cartoon].to_numpy()), use_t=True)
    out = pd.DataFrame(dict(beta=fit.params, se=fit.bse, p=fit.pvalues))
    out.attrs.update(n=len(data), clusters=data[cluster].nunique(), r2_within=fit.rsquared,
                     inference_df=data[cartoon].nunique() - 1)
    return out


def clip_tails(df, columns, q=0.005):
    """Copy of ``df`` with ``columns`` clipped to their [q, 1-q] quantiles (spam captions)."""
    out = df.copy()
    for col in columns:
        out[col] = out[col].clip(*out[col].quantile([q, 1 - q]))
    return out


def prepare(df):
    """Analysis table: log length, clipped tails, and the standard error on the z scale."""
    out = df.assign(log_words=np.log(df["n_words"].clip(lower=1)))
    out = clip_tails(out, _CLIPPED)
    return out.assign(se_z=out["se"] / out.groupby("cartoon")["score"].transform("std"))


def within_signal_share(df, y, se, cluster):
    """Variance of ``y`` within clusters, its vote-noise part, and the share that is signal.

    The within variance is the pooled ANOVA estimate; the noise accounts for the
    loss from demeaning, using each group's size and each caption's standard error.
    Their gap estimates signal under independent rating noise and the chosen grouping.
    """
    data = df[df.groupby(cluster)[y].transform("size") > 1]
    deviation = data[y] - data.groupby(cluster)[y].transform("mean")
    total = (deviation**2).sum() / (len(data) - data[cluster].nunique())
    sizes = data.groupby(cluster)[y].transform("size")
    noise = ((1 - 1 / sizes) * data[se]**2).sum() / (len(data) - data[cluster].nunique())
    return dict(within_var=total, noise_var=noise, signal_share=1 - noise / total)


def variance_split(df, y, se, cluster):
    """Split the variance of ``y`` among captions in a cluster of 2+: total = joke + versions + noise.

    ``joke`` is the part between clusters, ``versions`` the real part within clusters, and
    ``noise`` the vote noise from ``within_signal_share``.
    """
    data = df[df.groupby(cluster)[y].transform("size") > 1]
    share = within_signal_share(data, y, se, cluster)
    total = data[y].var()
    return dict(total=total, joke=total - share["within_var"],
                versions=share["within_var"] - share["noise_var"], noise=share["noise_var"])


def per_cartoon_betas(df, y, features, cluster, cartoon):
    """Within-cluster OLS fitted on each cartoon alone: one row per cartoon."""
    rows = {}
    data = df[df.groupby(cluster)[y].transform("size") > 1]
    for name, group in data.groupby(cartoon):
        within = demean_within(group[[y, *features]], group[cluster])
        sd = within[features].std()
        used = sd[sd > 0].index  # a rare flag can be constant within all clusters of a cartoon
        rows[name] = sm.OLS(within[y], within[used] / sd[used]).fit().params
    return pd.DataFrame(rows).T.reindex(columns=features)


def tfidf_design(texts):
    """``design`` for ``loco_pair_accuracy``: word uni+bigram TF-IDF fitted on the training rows."""
    texts = pd.Series(texts).reset_index(drop=True)

    def design(train_rows):
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=3)
        return vectorizer.fit(texts[train_rows]).transform(texts)
    return design


def feature_design(df, features):
    """Fit clipping and scaling on training cartoons only, then transform all captions."""
    values = df[features].astype(float).copy()

    def design(train_rows):
        out = values.copy()
        for col in set(features) & set(_CLIPPED):
            low, high = values.loc[train_rows, col].quantile([.005, .995])
            out[col] = out[col].clip(low, high)
        train = out.loc[train_rows]
        return ((out - train.mean()) / train.std().replace(0, 1)).to_numpy()
    return design


def same_joke_pairs(df, cluster, y, se, min_gap_se=0.0, max_per_cluster=None, seed=0):
    """Within-cluster caption pairs, the higher ``y`` first.

    ``min_gap_se`` keeps pairs whose gap exceeds that many standard errors of the
    difference, i.e. pairs where the crowd's preference is unlikely to be vote noise.
    ``max_per_cluster`` samples pairs, so that the pair count of a large cluster (quadratic
    in its size) does not swamp the others.
    """
    rng = np.random.default_rng(seed)
    frames = []
    for _, g in df[df.groupby(cluster)[y].transform("size") > 1].groupby(cluster):
        i, j = np.triu_indices(len(g), k=1)
        if max_per_cluster and len(i) > max_per_cluster:
            keep = rng.choice(len(i), max_per_cluster, replace=False)
            i, j = i[keep], j[keep]
        a, b = g.index.to_numpy()[i], g.index.to_numpy()[j]
        swap = df.loc[a, y].to_numpy() < df.loc[b, y].to_numpy()
        frames.append(pd.DataFrame(dict(win=np.where(swap, b, a), lose=np.where(swap, a, b))))
    pairs = pd.concat(frames, ignore_index=True)
    gap = df.loc[pairs.win, y].to_numpy() - df.loc[pairs.lose, y].to_numpy()
    noise = np.hypot(df.loc[pairs.win, se].to_numpy(), df.loc[pairs.lose, se].to_numpy())
    return pairs[gap > min_gap_se * noise].reset_index(drop=True)


def pair_accuracy(df, pairs, feature, cartoon, higher_wins=True):
    """Share of pairs where the feature picks the winner (ties count half), per cartoon."""
    sign = 1 if higher_wins else -1
    diff = sign * (df.loc[pairs.win, feature].to_numpy() - df.loc[pairs.lose, feature].to_numpy())
    hit = pd.Series((diff > 0) + 0.5 * (diff == 0))
    return hit.groupby(df.loc[pairs.win, cartoon].to_numpy()).mean()


def loco_pair_accuracy(df, pairs, cartoon, design, seed=0):
    """Leave-one-cartoon-out accuracy of a linear model that picks the funnier of two phrasings.

    A logistic regression without intercept on the difference of the two captions' features,
    P(a beats b) = sigmoid(w'(x_a - x_b)), is trained on the other cartoons, so it can only
    use patterns that transfer to an unseen cartoon. ``design(train_rows)`` returns the
    feature matrix of all rows of ``df``, fitted on the labels in ``train_rows`` only.
    Returns the accuracy per held-out cartoon.
    """
    rng = np.random.default_rng(seed)
    position = pd.Series(np.arange(len(df)), index=df.index)
    a, b = position[pairs.win].to_numpy(), position[pairs.lose].to_numpy()
    flip = rng.random(len(a)) < 0.5  # random order: the label is not always "first wins"
    a, b, label = np.where(flip, b, a), np.where(flip, a, b), (~flip).astype(int)
    held = df[cartoon].to_numpy()[a]
    scores = {}
    for c in np.unique(held):
        train, test = held != c, held == c
        x = design(df[cartoon].to_numpy() != c)
        model = LogisticRegression(fit_intercept=False, C=1.0, solver="liblinear", random_state=seed)
        model.fit(x[a[train]] - x[b[train]], label[train])
        scores[c] = model.score(x[a[test]] - x[b[test]], label[test])
        del x, model
    return pd.Series(scores)
