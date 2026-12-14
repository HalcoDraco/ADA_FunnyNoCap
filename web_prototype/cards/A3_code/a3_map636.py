import json, numpy as np, pandas as pd
from scipy.sparse import load_npz
from sklearn.decomposition import TruncatedSVD, PCA
from sklearn.preprocessing import normalize
S = "/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad"
OUT = "/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact/assets/data/similarity_636.json"
df = pd.read_pickle(f"{S}/a3_636_pool.pkl"); m = load_npz(f"{S}/a3_636_tfidf.npz")
assert m.shape[0] == len(df)
svd = TruncatedSVD(n_components=50, random_state=0).fit(m)
low = normalize(svd.transform(m))
pca = PCA(n_components=2, random_state=0).fit(low)
xy = pca.transform(low)
rng = np.random.default_rng(636)
idx = np.sort(rng.choice(len(df), size=min(600, len(df)), replace=False))   # outcome-blind
dec = np.minimum(np.floor(df.tfidf_density.rank(pct=True) * 10).astype(int), 9)
rho_pool = float(df.tfidf_density.corr(df.score, method="spearman"))
sub = df.iloc[idx]
rho_sample = float(sub.tfidf_density.corr(sub.score, method="spearman"))
# scale to [-1, 1]
lim = np.abs(xy[idx]).max(axis=0)
pts = []
for i in idx:
    r = df.iloc[i]; j = int(r.nearest_row)
    pts.append(dict(id=int(r.source_row), caption=str(r.caption), x=round(float(xy[i,0]/lim[0]),4), y=round(float(xy[i,1]/lim[1]),4),
        density=round(float(r.tfidf_density),4), density_decile=int(dec.iloc[i]) + 1, mean_rating=round(float(r.score),4),
        z=round(float(r.z),3), votes=int(r.votes), n_words=int(r.n_words),
        nearest_caption=str(df.caption.iloc[j]), nearest_similarity=round(float(r.nearest_sim),4)))
curve = df.groupby(dec).score.mean()
top10 = (dec + 1).loc[df.score.sort_values(ascending=False).index[:10]].tolist()
out = dict(
    meta=dict(drawing=636, source_file="data/raw/nextml/summaries/636_lil-KLUCB.csv (local raw, read-only)",
        cohort="Approximately uniform exposure",
        representation="TF-IDF (word 1-2 grams, sublinear tf, L2) -- saved MiniLM vectors were NOT available locally (data/interim/corpus_bundle absent); no model inference was run",
        projection="TruncatedSVD(50 comps, random_state=0) on full-pool TF-IDF -> L2 row-normalise -> PCA(2); fitted on ALL pool captions, axes scaled to [-1,1] over the sample; axes have no meaning, only nearness",
        density="mean TF-IDF cosine similarity to the 10 nearest other captions in the FULL 636 pool (self excluded); mirrors project_analysis.geometry TF-IDF branch on origin/roger/p3-preparation",
        mean_rating="NextML mean rating, 1=unfunny, 2=somewhat, 3=funny, recomputed from counts (src/data/nextml.read_summary)",
        sample=f"{len(idx)} of {len(df)} eligible captions, uniform random without replacement, numpy default_rng(636); outcome-blind (ratings not used)",
        pool_captions=len(df), sample_size=len(idx),
        pca_explained_variance_ratio=[round(float(v),4) for v in pca.explained_variance_ratio_],
        spearman_density_rating_full_pool=round(rho_pool,4), spearman_density_rating_sample=round(rho_sample,4),
        mean_rating_by_density_decile_full_pool=[round(float(v),4) for v in curve.values],
        density_decile_of_10_top_rated_captions=[int(v) for v in top10],
        post_hoc=True, generated_by="A3 scratch script a3_map636.py (scratchpad), 2026-12-14"),
    points=pts)
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=0)
print(len(pts), rho_pool, rho_sample, pca.explained_variance_ratio_, curve.round(3).tolist())
import os; print(os.path.getsize(OUT))
