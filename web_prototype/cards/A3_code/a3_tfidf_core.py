from sklearn.feature_extraction.text import TfidfVectorizer
def tfidf_density(captions, ks=(5, 10, 20)):
    m = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, dtype=np.float32).fit_transform(captions)
    out = {k: [] for k in ks}; top = max(ks)
    for a in range(0, m.shape[0], 256):
        b = min(a + 256, m.shape[0])
        sim = (m[a:b] @ m.T).toarray().astype("float32")
        sim[np.arange(b - a), np.arange(a, b)] = -np.inf
        best = np.sort(np.partition(sim, -top, axis=1)[:, -top:], axis=1)[:, ::-1]
        for k in ks:
            out[k].extend(best[:, :k].mean(axis=1))
    return {k: np.asarray(v) for k, v in out.items()}
