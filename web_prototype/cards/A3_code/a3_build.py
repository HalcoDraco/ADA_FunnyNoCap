import json, subprocess, re, numpy as np, pandas as pd
S = "/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad"
W = "/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact"
REPO = "/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap"
BR = "origin/roger/p3-preparation"
show = lambda p: subprocess.run(["git", "-C", REPO, "show", f"{BR}:{p}"], capture_output=True, text=True, check=True).stdout
rep = json.loads(show("reports/ch12_replication.json"))
fp = json.loads(show("reports/fp16_storage_validation.json"))
nb = json.load(open(f"{S}/results_p3.ipynb"))
def html(i):
    out = []
    for o in nb["cells"][i].get("outputs", []):
        h = "".join(o.get("data", {}).get("text/html", ""))
        h = re.sub(r"<style.*?</style>", "", h, flags=re.S); h = re.sub(r"<[^>]+>", " ", h)
        out.append(re.sub(r"\s+", " ", h.replace("&nbsp;", " ")))
    return out
def md(i):
    return "".join(nb["cells"][i]["outputs"][0]["data"]["text/markdown"])

course = pd.read_csv(f"{S}/a3_tfidf_rho_course.csv")
r540 = pd.read_csv(f"{S}/a3_tfidf_rho.csv").query("cartoon == 540").iloc[0]
dec = pd.read_csv(f"{S}/a3_tfidf_deciles_uniform.csv", index_col=0)
m636 = json.load(open(f"{W}/assets/data/similarity_636.json"))["meta"]

CO = {"Approximately uniform exposure": "uniform22", "Predominantly uneven exposure": "uneven359", "Random sampling · Contest 540": "random540"}
nbr = rep["neighbours"]
official = {}
for r in nbr:
    official.setdefault(CO[r["cohort"]], {"cohort": r["cohort"], "pools": r["pools"]})[r["representation"]] = {
        k: r[k] for k in ["rho", "length_adjusted", "fluency_adjusted", "positive"]}

# k-size table from cell 26 html
t26 = html(26)[0]
ks = {}
for cname, key in [("Approximately uniform exposure", "uniform22"), ("Predominantly uneven exposure", "uneven359"), ("Random sampling · Contest 540", "random540")]:
    seg = t26.split(cname)[1]
    nums = re.findall(r"(\d+) (-?\d\.\d+) (-?\d\.\d+)", seg)[:3]
    ks[key] = {n: {"MiniLM": float(a), "TF-IDF": float(b)} for n, a, b in nums}

pools = []
for r in course.itertuples():
    pools.append(dict(pool=int(r.contest), cohort=CO[r.cohort], captions=int(r.captions),
                      tfidf_rho=round(r.rho_tfidf_k10, 4), tfidf_rho_k5=round(r.rho_tfidf_k5, 4), tfidf_rho_k20=round(r.rho_tfidf_k20, 4),
                      tfidf_rho_length_adj=round(r.rho_tfidf_k10_length_adj, 4), minilm_rho=None))
pools.append(dict(pool=540, cohort="random540", captions=int(r540.captions), tfidf_rho=round(r540.rho_tfidf_k10, 4),
                  tfidf_rho_k5=round(r540.rho_tfidf_k5, 4), tfidf_rho_k20=round(r540.rho_tfidf_k20, 4),
                  tfidf_rho_length_adj=round(r540.rho_tfidf_k10_length_adj, 4), minilm_rho=None))
recon = course.groupby("cohort").agg(pools=("contest", "size"), captions=("captions", "sum"), median=("rho_tfidf_k10", "median"),
        positive=("rho_tfidf_k10", lambda x: int((x > 0).sum())), median_length_adj=("rho_tfidf_k10_length_adj", "median"))
check = {CO[c]: dict(pools=int(v.pools), captions=int(v.captions), tfidf_median=float(v["median"]), tfidf_positive=int(v.positive),
         tfidf_length_adj_median=float(v.median_length_adj),
         official_tfidf_median=official[CO[c]]["TF-IDF"]["rho"], official_tfidf_positive=official[CO[c]]["TF-IDF"]["positive"],
         official_tfidf_length_adj=official[CO[c]]["TF-IDF"]["length_adjusted"]) for c, v in recon.iterrows()}
check["random540"] = dict(pools=1, captions=int(r540.captions), tfidf_median=float(r540.rho_tfidf_k10),
                          official_tfidf_median=official["random540"]["TF-IDF"]["rho"])
curve = dec.mean().round(4).tolist()
gap = (dec["9"] - dec["0"])
gap_mean = float(gap.mean())
from scipy.stats import t as tdist
err = float(tdist.ppf(.975, len(gap)-1) * gap.sem())
out = dict(
    meta=dict(
        description="Per-pool Spearman rho between neighbour score (mean cosine to 10 nearest captions in the same pool) and within-pool rating, by source group.",
        official_source=f"{BR}:reports/ch12_replication.json (key 'neighbours'); k=5/10/20 from {BR}:results.ipynb cell 26 (0-based) HTML output",
        per_pool_source="POST-HOC A3 reconstruction of the TF-IDF branch only (TfidfVectorizer ngram (1,2), sublinear_tf, per pool; top-10 mean cosine; Spearman with z). Course CSVs: Project/raw_data/newyorker_caption_contest/data (snapshots 643/646/655 dropped as in src/data/eda.prepare_corpus); 540 from data/raw/nextml/summaries/540_Random.csv.",
        minilm_per_pool="UNAVAILABLE: saved MiniLM vectors (data/interim/corpus_bundle) and cached neighbour_checks.parquet are not present locally; no model inference allowed. minilm_rho=null per pool; use official medians.",
        reconstruction_check=check,
        post_hoc=True, branch=BR, note="Groups are separate descriptive replications; never pool them. 540 is a sanity check only."),
    official_medians=official,
    official_k_sizes_fluency_adjusted_median=ks,
    official_decile_gap_minilm_uniform22=dict(text=md(27)),
    tfidf_decile_curve_uniform22=dict(mean_z_by_decile=curve, top_minus_bottom_sd=round(gap_mean, 4),
        approx_95ci=[round(gap_mean-err, 4), round(gap_mean+err, 4)], post_hoc=True,
        method="stats.binned_means(tfidf_density, z, cartoon): within-pool deciles, mean z per decile, averaged over 22 pools"),
    pools=pools)
json.dump(out, open(f"{W}/assets/data/rho_by_pool.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(check, indent=1)); print(ks); print(curve, gap_mean, err)
