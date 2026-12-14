"""A3: TF-IDF per-pool neighbour-rho over all course pools (post-hoc reconstruction, read-only)."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1])
from src.data.nextml import EVEN_EXPOSURE_CONTESTS, read_summary
from src.utils.text import has_text, n_words
from src.utils.stats import partial_spearman
exec(open(Path(sys.argv[1]).parent / "a3_tfidf_core.py").read())
COURSE = Path("/Users/zhiqian/Desktop/Master/Class/ADA/Project/raw_data/newyorker_caption_contest/data")
OUT = Path(sys.argv[2])
SNAPSHOTS = {643, 646, 655}
reference = {int(stem.split("_")[0]) for stem, _ in EVEN_EXPOSURE_CONTESTS.values()}
rows = []; t0 = time.time()
files = sorted(COURSE.glob("*.csv"), key=lambda p: int(p.stem))
for p in files:
    contest = int(p.stem)
    if contest in SNAPSHOTS:
        continue
    df = read_summary(p)
    df = df[df.caption.map(has_text) & df.votes.notna() & df.votes.gt(0)].reset_index(drop=True)
    df["z"] = (df.score - df.score.mean()) / df.score.std()
    df["n_words"] = df.caption.map(n_words)
    dens = tfidf_density(df.caption)
    r = dict(contest=contest, cohort="Approximately uniform exposure" if contest in reference else "Predominantly uneven exposure",
             captions=len(df))
    for k, v in dens.items():
        r[f"rho_tfidf_k{k}"] = float(pd.Series(v).corr(df.z, method="spearman"))
    r["rho_tfidf_k10_length_adj"] = float(partial_spearman(dens[10], df.z, df.n_words))
    rows.append(r)
    print(contest, len(df), round(r["rho_tfidf_k10"], 3), f"{time.time()-t0:.0f}s", flush=True)
res = pd.DataFrame(rows); res.to_csv(OUT / "a3_tfidf_rho_course.csv", index=False)
print(res.groupby("cohort").agg(n=("contest", "size"), caps=("captions", "sum"), med=("rho_tfidf_k10", "median"),
      pos=("rho_tfidf_k10", lambda x: int((x > 0).sum())), lenadj=("rho_tfidf_k10_length_adj", "median")).to_string())
