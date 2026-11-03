"""Chapter 1 features: how common a caption's idea is among the captions of its cartoon.

All functions work within groups (cartoons): a caption is only compared with captions
written for the same cartoon. Embeddings are expected to be L2-normalised.
"""

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer


def _group_indices(groups):
    groups = np.asarray(groups)
    return [np.flatnonzero(groups == g) for g in dict.fromkeys(groups)]


def _similarities(emb):
    sim = emb @ emb.T
    np.fill_diagonal(sim, -np.inf)
    return sim


def knn_density(emb, groups, k=10):
    """Mean cosine similarity to the ``k`` most similar other captions of the same cartoon."""
    out = np.empty(len(emb), dtype=np.float32)
    for idx in _group_indices(groups):
        sim = _similarities(emb[idx])
        out[idx] = np.partition(sim, -k, axis=1)[:, -k:].mean(axis=1)
    return out


def neighbour_count(emb, groups, threshold=0.7):
    """Number of other captions of the same cartoon with cosine similarity > ``threshold``."""
    out = np.empty(len(emb), dtype=np.int32)
    for idx in _group_indices(groups):
        out[idx] = (_similarities(emb[idx]) > threshold).sum(axis=1)
    return out


def tfidf_knn_density(texts, groups, k=10):
    """``knn_density`` on word uni+bigram TF-IDF vectors (classical baseline).

    The vocabulary is fitted per cartoon, so idf reflects word rarity among that
    cartoon's captions.
    """
    texts = np.asarray(texts, dtype=object)
    out = np.empty(len(texts), dtype=np.float32)
    for idx in _group_indices(groups):
        tfidf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit_transform(texts[idx])
        sim = (tfidf @ tfidf.T).toarray().astype(np.float32)
        np.fill_diagonal(sim, -np.inf)
        out[idx] = np.partition(sim, -k, axis=1)[:, -k:].mean(axis=1)
    return out


def cluster_captions(emb, groups, distance_threshold=0.25):
    """Average-linkage agglomerative clusters (cosine distance) within each cartoon.

    Returns integer labels unique across cartoons. Captions closer than
    ``distance_threshold`` (= 1 - cosine similarity) on average end up together; at
    0.25 with MiniLM most clusters read as "the same joke" (validate by hand).
    """
    labels = np.empty(len(emb), dtype=np.int64)
    offset = 0
    for idx in _group_indices(groups):
        model = AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average",
                                        distance_threshold=distance_threshold)
        labels[idx] = model.fit_predict(emb[idx]) + offset
        offset = labels[idx].max() + 1
    return labels
