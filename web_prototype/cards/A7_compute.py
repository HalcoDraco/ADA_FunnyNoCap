"""A7: derive website data for Ch3 core (22 uniform contests) from the repo, read-only.

Run from the repo root (it only reads): python <this file> <outdir>
Uses the repo's own estimators (project_analysis.world_flags, polarization_checks.observed_diffs,
the 20-bin score matching of project_analysis._matched_polarization).
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from src.data.nextml import load_uniform, load_descriptions
from src.models import polarization_checks as pc
from src.models import project_analysis as pa

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
df = load_uniform()
df["description"] = df.cartoon.map(load_descriptions().description)
data, world = pc.world_groups(df)
tags, kinds, windows = world["tags"], world["kinds"], world["windows"]
print("captions", len(data), "topical", int(data.topical.sum()), "image", int(data.image.sum()),
      "free", int(data.free.sum()), "plain", int(data.plain.sum()))

# per-drawing observed diffs (same as reports/ch3_checks/summary.csv main/full)
obs = pc.observed_diffs(data, groups=("topical",))
piv = obs.pivot_table(index="official", columns="outcome", values="diff")
print(piv.mean())

# matched vote shares: same bins/weights as _matched_polarization, for each vote type
COUNTS = ["not_funny", "somewhat_funny", "funny"]
d = data.copy()
for c in COUNTS:
    d["sh_" + c] = d[c] / d.votes
rows = {}
for c, g in d[d.topical | d.plain].groupby("official"):
    if g.topical.sum() < 5:
        continue
    b = pd.qcut(g.score.rank(method="first"), 20, labels=False)
    res = {}
    for col in ["sh_not_funny", "sh_somewhat_funny", "sh_funny", "score"]:
        means = g.groupby([b, g.topical])[col].mean().unstack().dropna()
        cnt = g[g.topical].groupby(b[g.topical]).size().reindex(means.index).fillna(0)
        res[col + "_topical"] = np.average(means[True], weights=cnt)
        res[col + "_plain"] = np.average(means[False], weights=cnt)
    rows[c] = res
mv = pd.DataFrame(rows).T
mv.index.name = "official"
mv.to_csv(out / "A7_matched_vote_shares_by_contest.csv")
print(mv.mean())

# per-contest table
w = windows.copy()
per = pd.DataFrame({
    "n_captions": data.groupby("official").size(),
    "topical": data.groupby("official").topical.sum(),
    "free": data.groupby("official").free.sum(),
    "image": data.groupby("official").image.sum(),
    "control": data.groupby("official").control.sum(),
})
per = w.join(per)
per["topical_share"] = per.topical / per.n_captions
tc = tags.groupby(data.official).sum()
per = per.join(piv)
per.to_csv(out / "A7_per_contest.csv")
tc.to_csv(out / "A7_topic_counts_by_contest.csv")
json.dump({"image_pairs": sorted([list(p) for p in world["image_pairs"]]), "kinds": kinds.to_dict()},
          open(out / "A7_meta.json", "w"), indent=1)

# candidate example captions: topical, by contest, with mean rating and votes
cand = data[data.topical | data.control][["official", "caption", "votes", "score", "z", "image"]].copy()
cand["topics"] = tags.loc[cand.index].apply(lambda r: ";".join(r.index[r]), axis=1)
cand["polar"] = (data.loc[cand.index, "funny"] + data.loc[cand.index, "not_funny"]) / data.loc[cand.index, "votes"]
cand["rank_in_contest"] = data.groupby("official").score.rank(ascending=False, method="min").loc[cand.index]
cand.to_csv(out / "A7_candidates.csv")
print(pd.Series({"overall_topical_share": data.topical.mean(), "image_share_of_topical": data.image.sum() / data.topical.sum()}))
