"""A3: post-hoc TF-IDF neighbour-score reconstruction from raw summaries (read-only on repo).

Mirrors origin/roger/p3-preparation src/models/project_analysis.geometry (TF-IDF branch):
TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True) per pool, mean of 10 highest cosine
similarities excluding self; Spearman with within-pool score (rank-equivalent to z).
Eligibility mirrors src/data/eda.prepare_corpus: has_text & votes > 0.
"""
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, sys.argv[1])  # extracted P3 src copy in scratchpad
from src.data.nextml import EVEN_EXPOSURE_CONTESTS, read_summary
from src.utils.text import has_text, n_words
from src.utils.stats import partial_spearman, binned_means

RAW = Path("/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap/data/raw/nextml/summaries")
OUT = Path(sys.argv[2])


def pool(stem):
    df = read_summary(RAW / f"{stem}.csv")
    df = df[df.caption.map(has_text) & df.votes.notna() & df.votes.gt(0)].reset_index(drop=True)
    df["z"] = (df.score - df.score.mean()) / df.score.std()
    df["n_words"] = df.caption.map(n_words)
    return df


def tfidf_density(captions, ks=(5, 10, 20)):
    m = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, dtype=np.float32).fit_transform(captions)
    out = {k: [] for k in ks}
    nearest, nearest_sim = [], []
    top = max(ks)
    for a in range(0, m.shape[0], 256):
        b = min(a + 256, m.shape[0])
        sim = (m[a:b] @ m.T).toarray().astype("float32")
        sim[np.arange(b - a), np.arange(a, b)] = -np.inf
        nearest.extend(sim.argmax(axis=1)); nearest_sim.extend(sim.max(axis=1))
        best = np.sort(np.partition(sim, -top, axis=1)[:, -top:], axis=1)[:, ::-1]
        for k in ks:
            out[k].extend(best[:, :k].mean(axis=1))
    return m, {k: np.asarray(v) for k, v in out.items()}, np.asarray(nearest), np.asarray(nearest_sim)


rows, frames = [], []
sets = [(c, stem, "Approximately uniform exposure") for c, (stem, _) in EVEN_EXPOSURE_CONTESTS.items()]
sets.append((540, "540_Random", "Random sampling · Contest 540"))
t0 = time.time()
for cartoon, stem, cohort in sets:
    df = pool(stem)
    m, dens, nearest, nsim = tfidf_density(df.caption)
    r = dict(cartoon=cartoon, file=stem, cohort=cohort, captions=len(df))
    for k, v in dens.items():
        r[f"rho_tfidf_k{k}"] = float(pd.Series(v).corr(df.z, method="spearman"))
    r["rho_tfidf_k10_length_adj"] = float(partial_spearman(dens[10], df.z, df.n_words))
    rows.append(r)
    frames.append(pd.DataFrame(dict(cartoon=cartoon, cohort=cohort, d=dens[10], z=df.z)))
    if cartoon == 636:
        df["tfidf_density"] = dens[10]
        df["nearest_row"], df["nearest_sim"] = nearest, nsim
        df.to_pickle(OUT / "a3_636_pool.pkl")
        from scipy.sparse import save_npz
        save_npz(OUT / "a3_636_tfidf.npz", m)
    print(cartoon, len(df), round(r["rho_tfidf_k10"], 3), f"{time.time()-t0:.1f}s", flush=True)

res = pd.DataFrame(rows)
res.to_csv(OUT / "a3_tfidf_rho.csv", index=False)
uni = res[res.cohort.str.startswith("Approx")]
print("uniform median k10", uni.rho_tfidf_k10.median(), "positive", (uni.rho_tfidf_k10 > 0).sum(),
      "len-adj median", uni.rho_tfidf_k10_length_adj.median())
print("540", res[res.cartoon == 540].rho_tfidf_k10.values)
all_ = pd.concat(frames)
u = all_[all_.cohort.str.startswith("Approx")]
curve = binned_means(u.d, u.z, u.cartoon)
curve.to_csv(OUT / "a3_tfidf_deciles_uniform.csv")
print("decile means", curve.mean().round(3).tolist(), "gap", (curve[9] - curve[0]).mean())
