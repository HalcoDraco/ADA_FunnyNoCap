import json, subprocess, re
S = "/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad"
W = "/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact"
REPO = "/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap"
BR = "origin/roger/p3-preparation"
show = lambda p: subprocess.run(["git", "-C", REPO, "show", f"{BR}:{p}"], capture_output=True, text=True, check=True).stdout
rep = json.loads(show("reports/ch12_replication.json"))
fp = json.loads(show("reports/fp16_storage_validation.json"))
rho = json.load(open(f"{W}/assets/data/rho_by_pool.json"))
m636 = json.load(open(f"{W}/assets/data/similarity_636.json"))["meta"]
nb = json.load(open(f"{S}/results_p3.ipynb"))
F = []
def add(id, value, unit, label, src, loc, post_hoc=False, branch=BR, caveat=None):
    d = dict(id="a3_" + id, value=value, unit=unit, label=label, source_file=src, locator=loc, branch=branch, post_hoc=post_hoc)
    if caveat: d["caveat"] = caveat
    F.append(d)
R = "reports/ch12_replication.json"
CO = {"Approximately uniform exposure": "uniform22", "Predominantly uneven exposure": "uneven359", "Random sampling · Contest 540": "random540"}
REP = {"MiniLM": "minilm", "TF-IDF": "tfidf"}
for i, r in enumerate(rep["neighbours"]):
    c, m = CO[r["cohort"]], REP[r["representation"]]
    cav = "Contest 540 is a single-drawing sanity check only." if c == "random540" else (
          "Adaptive exposure; separate descriptive replication, not pooled." if c == "uneven359" else "Association, not causal.")
    add(f"rho_{m}_{c}", r["rho"], "Spearman rho (median across pools)", f"Median per-pool Spearman rho, {r['representation']} neighbour score (k=10) vs rating, {r['cohort']}",
        R, f"neighbours[{i}].rho", caveat=cav)
    add(f"rho_{m}_{c}_length_adj", r["length_adjusted"], "partial Spearman rho (median)", f"Same, controlling for word count, {r['representation']}, {r['cohort']}", R, f"neighbours[{i}].length_adjusted", caveat=cav)
    add(f"rho_{m}_{c}_fluency_adj", r["fluency_adjusted"], "partial Spearman rho (median)", f"Same, controlling for word count and mean LM surprise (predictability proxy), {r['representation']}, {r['cohort']}", R, f"neighbours[{i}].fluency_adjusted", caveat=cav)
    add(f"positive_{m}_{c}", r["positive"], "pools", f"Pools with rho>0 out of {r['pools']}, {r['representation']}, {r['cohort']}", R, f"neighbours[{i}].positive", caveat=cav)
for c, d in rho["official_k_sizes_fluency_adjusted_median"].items():
    for k, v in d.items():
        for m, val in v.items():
            add(f"k{k}_{REP[m]}_{c}_fluency_adj", val, "partial Spearman rho (median)", f"Median length+fluency-adjusted rho with k={k} neighbours, {m}, {c}",
                "results.ipynb", "cell 26 (0-based) HTML output table, rounded to 3 dp")
txt = "".join(nb["cells"][27]["outputs"][0]["data"]["text/markdown"])
g = re.findall(r"-?\d\.\d+", txt)
add("decile_gap_minilm_uniform22", float(g[0]), "rating SD", "Top minus bottom MiniLM neighbour-score decile, mean z gap, 22 uniform pools", "results.ipynb", "cell 27 (0-based) markdown output", caveat="Association; t-interval across 22 pools")
add("decile_gap_minilm_uniform22_ci_low", float(g[1]), "rating SD", "Lower bound approx. 95% interval of decile gap", "results.ipynb", "cell 27 (0-based) markdown output")
add("decile_gap_minilm_uniform22_ci_high", float(g[2]), "rating SD", "Upper bound approx. 95% interval of decile gap", "results.ipynb", "cell 27 (0-based) markdown output")
for i, r in enumerate(rep["mean_family_icc"]):
    if r["resolution"] == "Primary":
        c = CO[r["cohort"]]
        add(f"icc_main_{c}", r["icc"], "ICC (mean across pools)", f"Mean within-family rating ICC, Main cut, {r['cohort']}", R, f"mean_family_icc[{i}].icc",
            caveat="ICC is not the causal fraction of humour explained by ideas; covers ~10% of captions in families; exposure/precision differ by group (cell 36).")
        add(f"icc_main_{c}_shuffled", r["null_icc"], "ICC", f"Shuffled-rating ICC baseline, Main cut, {r['cohort']}", R, f"mean_family_icc[{i}].null_icc", caveat="Diagnostic, not a significance test.")
for i, r in enumerate(rep["families"]):
    if r["resolution"] == "Main":
        c = CO[r["cohort"]]
        add(f"families_main_{c}", r["families"], "families", f"Families at Main cut, {r['cohort']}", R, f"families[{i}].families")
        add(f"family_members_main_{c}", r["members"], "captions", f"Captions inside families (Main), {r['cohort']}", R, f"families[{i}].members")
        add(f"family_coverage_main_{c}", r["coverage"], "share of captions", f"Share of captions in a family (Main), {r['cohort']}", R, f"families[{i}].coverage")
t35 = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", "".join(nb["cells"][35]["outputs"][1]["data"]["text/html"]).split("</style>")[-1]))
anchor = float(re.search(r"Main (\d\.\d+)", t35).group(1))
add("main_anchor_similarity", anchor, "cosine similarity", "Main family anchor (90th pct of nearest-neighbour MiniLM similarity, frozen from 22 uniform pools)", "results.ipynb", "cell 35 (0-based) second HTML table, row Main")
fr = rep["family_review"]
for k, v in fr["proposed_counts"].items():
    add(f"family_review_{k}", v, "families", f"Semantic audit: {k} among {fr['families']} sampled families ({fr['captions']} captions, all human-confirmed)", R, f"family_review.proposed_counts.{k}")
add("captions_ch1", rep["captions"], "captions", "Captions in Chapter 1 analysis (381 course pools + 540)", R, "captions")
mm = fp["summary"]["minilm"]
add("fp16_max_cosine_error_minilm", mm["max_cosine_error"], "cosine", "Max cosine change FP32 vs FP16 storage, MiniLM, 2,200 anchors", "reports/fp16_storage_validation.json", "summary.minilm.max_cosine_error")
add("fp16_top10_overlap_minilm", mm["mean_top10_overlap"], "share", "Mean top-10 neighbour overlap FP32 vs FP16, MiniLM", "reports/fp16_storage_validation.json", "summary.minilm.mean_top10_overlap")
t22 = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", "".join(nb["cells"][22]["outputs"][0]["data"]["text/html"]).split("</style>")[-1]))
a, b = re.search(r"MiniLM (\d+\.\d+) (\d+\.\d+)", t22).groups()
add("fp16_minilm_gib_fp32", float(a), "GiB", "MiniLM text vectors, FP32 storage, all 2.28M captions", "results.ipynb", "cell 22 (0-based) HTML table")
add("fp16_minilm_gib_fp16", float(b), "GiB", "MiniLM text vectors, FP16 storage", "results.ipynb", "cell 22 (0-based) HTML table")
# post-hoc A3
ck = rho["meta"]["reconstruction_check"]
PH = "W/assets/data/rho_by_pool.json"
for c in ["uniform22", "uneven359", "random540"]:
    add(f"ph_tfidf_median_recon_{c}", ck[c]["tfidf_median"], "Spearman rho (median)", f"A3 reconstruction of TF-IDF median rho, {c} (validation vs official)", PH, f"meta.reconstruction_check.{c}.tfidf_median", post_hoc=True, branch=f"{BR} (code) + local raw CSVs")
add("ph_tfidf_decile_gap_uniform22", rho["tfidf_decile_curve_uniform22"]["top_minus_bottom_sd"], "rating SD", "TF-IDF top minus bottom neighbour decile gap, 22 uniform pools", PH, "tfidf_decile_curve_uniform22.top_minus_bottom_sd", post_hoc=True, branch=f"{BR} (code) + local raw CSVs")
cur = rho["tfidf_decile_curve_uniform22"]["mean_z_by_decile"]
add("ph_tfidf_decile_bottom_z_uniform22", cur[0], "rating z", "Mean z, most isolated TF-IDF decile, 22 uniform pools", PH, "tfidf_decile_curve_uniform22.mean_z_by_decile[0]", post_hoc=True, branch=f"{BR} (code) + local raw CSVs")
add("ph_tfidf_decile_top_z_uniform22", cur[9], "rating z", "Mean z, most crowded TF-IDF decile, 22 uniform pools", PH, "tfidf_decile_curve_uniform22.mean_z_by_decile[9]", post_hoc=True, branch=f"{BR} (code) + local raw CSVs")
S6 = "W/assets/data/similarity_636.json"
add("ph_636_pool_captions", m636["pool_captions"], "captions", "Eligible captions, drawing 636", S6, "meta.pool_captions", post_hoc=True, branch="local raw data/raw/nextml/summaries/636_lil-KLUCB.csv")
add("ph_636_tfidf_rho", m636["spearman_density_rating_full_pool"], "Spearman rho", "Drawing 636: TF-IDF neighbour score vs mean rating, full pool", S6, "meta.spearman_density_rating_full_pool", post_hoc=True, branch="local raw + P3 code")
cv = m636["mean_rating_by_density_decile_full_pool"]
add("ph_636_rating_isolated_decile", cv[0], "mean rating (1-3)", "Drawing 636: mean rating, most isolated TF-IDF decile", S6, "meta.mean_rating_by_density_decile_full_pool[0]", post_hoc=True, branch="local raw + P3 code")
add("ph_636_rating_crowded_decile", cv[9], "mean rating (1-3)", "Drawing 636: mean rating, most crowded TF-IDF decile", S6, "meta.mean_rating_by_density_decile_full_pool[9]", post_hoc=True, branch="local raw + P3 code")
add("ph_636_top10_density_deciles", m636["density_decile_of_10_top_rated_captions"], "density decile (1=most isolated)", "Drawing 636: TF-IDF density deciles of the 10 top-rated captions (winners sit mid-pack)", S6, "meta.density_decile_of_10_top_rated_captions", post_hoc=True, branch="local raw + P3 code", caveat="Single drawing, TF-IDF only, descriptive")
add("ph_636_map_pca_variance", m636["pca_explained_variance_ratio"], "variance share", "Drawing 636 2D map: variance kept by the 2 PCA axes (of 50 SVD comps)", S6, "meta.pca_explained_variance_ratio", post_hoc=True, branch="local raw + P3 code", caveat="2D positions are a rough picture; density colour carries the measured quantity")
json.dump(F, open(f"{W}/facts/A3.json", "w"), ensure_ascii=False, indent=1)
print(len(F))
