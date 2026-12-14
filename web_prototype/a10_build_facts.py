"""A10 (story integrator): build W/facts.json and W/facts_conflicts.md.

Read-only on the repo. Run with the ada env from any directory:
    /Users/zhiqian/miniconda3/envs/ada/bin/python a10_build_facts.py

1. Merge W/facts/A*.json into one object keyed by fact id (ids checked for uniqueness).
2. Mark duplicate quantities: canonical fact gets `duplicates`, each duplicate gets `canonical_id`.
3. Add A10-derived facts (ids `a10_*`), each read or computed from a file (never typed).
4. Add `display` strings for every fact used in W/story.md (the script fails if one is missing).
"""
import glob
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

W = os.path.dirname(os.path.abspath(__file__))
REPO = "/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap"
H = "zhiqian/ch3-extension"
DATA = os.path.join(W, "assets", "data")
MINUS = "−"
DASH = "–"


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- 1. merge
facts, order, within_agent_dupes, cross_agent_dupes = {}, [], [], []
for path in sorted(glob.glob(os.path.join(W, "facts", "A*.json"))):
    agent = os.path.basename(path)[:-5]
    for e in jload(path):
        e = dict(e)
        e["agent"] = agent
        fid = e["id"]
        if fid in facts:
            if facts[fid]["agent"] == agent and facts[fid]["value"] == e["value"]:
                facts[fid].setdefault("also_sourced_from", []).append(f"{e['source_file']} @ {e['locator']}")
            same = {k: v for k, v in facts[fid].items() if k != "agent"} == {k: v for k, v in e.items() if k != "agent"}
            (within_agent_dupes if facts[fid]["agent"] == agent else cross_agent_dupes).append((fid, agent, same, e))
            continue
        facts[fid] = e
        order.append(fid)
if cross_agent_dupes:
    sys.exit(f"Cross-agent id collision: {cross_agent_dupes}")

# ---------------------------------------------------------------- 2. canonical ids
# (canonical, [duplicates], note). Canonical = the agent that owns the chapter:
# A2 Ch0 data, A3 Ch1 neighbours/ICC, A4 families/image fit, A5 wording, A6 prediction, A7 Ch3 core, A8 Ch3 extension.
DUP_GROUPS = [
    ("a2_course_csvs", ["a1_course_csv_exports"], "course CSV exports"),
    ("a2_raw_rows", ["a1_course_rows_raw"], "raw caption rows"),
    ("a2_course_jpgs", ["a1_course_images"], "course image files"),
    ("a2_course_pools", ["a2_pools_after_snapshots", "a1_pools_after_snapshots"], "course pools"),
    ("a2_no_text_excluded", ["a1_rows_dropped_no_text"], "rows without letter/digit (course)"),
    ("a2_course_captions", ["a1_course_captions_usable"], "usable course captions"),
    ("a2_all_captions", ["a1_ch12_captions", "a3_captions_ch1"], "Ch1-2 captions incl. 540"),
    ("a2_uniform_pools", ["a1_uniform_pools", "a7_contests", "a6_pools_orig"], "22 approx-uniform pools / core contests"),
    ("a2_uniform_captions", ["a1_uniform_captions", "a7_captions"], "captions in the 22 uniform pools"),
    ("a2_uniform_ratings", ["a1_uniform_ratings"], "ratings in the 22 uniform pools"),
    ("a2_uneven_pools", ["a1_uneven_pools"], "uneven pools"),
    ("a2_uneven_captions", ["a1_uneven_captions"], "uneven captions"),
    ("a2_uneven_ratings", ["a1_uneven_ratings"], "uneven ratings"),
    ("a2_random540_captions", ["a1_c540_captions"], "contest 540 captions"),
    ("a2_random540_ratings", ["a1_c540_ratings"], "contest 540 ratings"),
    ("a2_uniform_median_ratings", ["a1_median_ratings_uniform", "a7_votes_per_caption_median"], "median ratings per caption, uniform"),
    ("a2_course_median_ratings", ["a1_median_ratings_all"], "median ratings per caption, all course"),
    ("a2_uniform_median_words", ["a1_median_words_uniform"], "median words, uniform"),
    ("a2_window_gini", ["a1_uniform_gini"], "median exposure Gini, files 635-659"),
    ("a2_rho_uniform", ["a1_rho_exposure_uniform"], "median exposure-rating rho, uniform"),
    ("a2_rho_uneven", ["a1_rho_exposure_uneven"], "median exposure-rating rho, uneven"),
    ("a2_longest_below_avg", ["a1_longest_below_avg"], "pools where longest group < 0 (371/381)"),
    ("a2_longest_z_uniform", ["a1_longest_z_uniform"], "longest-group mean z, uniform"),
    ("a2_c636_captions", ["a3_ph_636_pool_captions"], "drawing 636 captions"),
    ("a2_c636_best_mean", ["a6_game_636_top"], "best 636 caption mean"),
    ("a3_rho_minilm_uniform22", ["a1_head_ch1_rho_uniform"], "MiniLM neighbour rho, uniform"),
    ("a3_icc_main_uniform22", ["a4_icc_uniform_main"], "family ICC, uniform, Main"),
    ("a3_icc_main_uniform22_shuffled", ["a4_icc_null_uniform_main"], "shuffled ICC, uniform, Main"),
    ("a3_icc_main_uneven359", ["a4_icc_uneven_main"], "family ICC, uneven, Main"),
    ("a3_icc_main_uneven359_shuffled", ["a4_icc_null_uneven_main"], "shuffled ICC, uneven, Main"),
    ("a3_icc_main_random540", ["a4_icc_c540_main"], "family ICC, 540, Main"),
    ("a3_icc_main_random540_shuffled", ["a4_icc_null_c540_main"], "shuffled ICC, 540, Main"),
    ("a4_anchor_main", ["a3_main_anchor_similarity", "a5_main_anchor"], "Main family cut"),
    ("a4_anchor_broader", ["a5_broader_anchor"], "Broader family cut"),
    ("a4_anchor_stricter", ["a5_stricter_anchor"], "Stricter family cut"),
    ("a4_fam_uniform_main_families", ["a3_families_main_uniform22", "a5_orig_families"], "families, uniform, Main"),
    ("a4_fam_uniform_main_members", ["a3_family_members_main_uniform22", "a5_orig_captions"], "captions in families, uniform, Main"),
    ("a4_fam_uniform_main_coverage", ["a3_family_coverage_main_uniform22", "a5_coverage_orig"], "family coverage, uniform, Main"),
    ("a4_fam_uneven_main_families", ["a3_families_main_uneven359"], "families, uneven, Main"),
    ("a4_fam_uneven_main_members", ["a3_family_members_main_uneven359"], "captions in families, uneven, Main"),
    ("a4_fam_uneven_main_coverage", ["a3_family_coverage_main_uneven359", "a5_coverage_ext"], "family coverage, uneven, Main"),
    ("a4_fam_c540_main_families", ["a3_families_main_random540"], "families, 540, Main"),
    ("a4_fam_c540_main_members", ["a3_family_members_main_random540"], "captions in families, 540, Main"),
    ("a4_fam_c540_main_coverage", ["a3_family_coverage_main_random540"], "family coverage, 540, Main"),
    ("a4_review_families", ["a1_family_audit", "a5_audit_families"], "audited families"),
    ("a4_review_same_punchline", ["a3_family_review_same_punchline", "a5_audit_same_punchline"], "audit: same punchline"),
    ("a4_review_shared_topic_only", ["a3_family_review_shared_topic_only"], "audit: shared topic only"),
    ("a4_review_uncertain", ["a3_family_review_uncertain"], "audit: uncertain"),
    ("a5_orig_r2", ["a4_wording_r2_uniform", "a1_head_ch2_r2_uniform", "a6_within_family_r2_orig"], "within-family R2, uniform"),
    ("a5_ext_r2", ["a4_wording_r2_uneven"], "within-family R2, uneven"),
    ("a5_beta_scene_fit_orig", ["a4_deschelp_beta_uniform"], "description-help coefficient, uniform"),
    ("a5_beta_scene_fit_exte", ["a4_deschelp_beta_uneven"], "description-help coefficient, uneven"),
    ("a5_n_surface", ["a6_n_style_features"], "surface features"),
    ("a5_n_lm_scores", ["a6_n_lm_features"], "LM scores"),
    ("a6_acc_stylelm_orig", ["a5_pred_style_lm_orig", "a4_pred_style_lm", "a1_head_ch2_pair_acc"], "Style+LM pair accuracy, uniform"),
    ("a6_acc_style_orig", ["a4_pred_style"], "Style pair accuracy, uniform"),
    ("a6_acc_tfidf_orig", ["a4_pred_tfidf"], "TF-IDF pair accuracy, uniform"),
    ("a6_acc_stylelm_ext", ["a5_pred_style_lm_ext"], "Style+LM pair accuracy, extension pools"),
    ("a7_topical_share", ["a1_head_ch3_topical_share"], "topical share, core"),
    ("a7_extreme_gap_pp", ["a1_head_ch3_gap_pp"], "core extreme-vote gap"),
    ("a7_extreme_gap_above", ["a1_head_ch3_divided"], "core contests with positive gap"),
    ("a7_rating_above", ["a1_head_ch3_rating_split"], "core contests with topical rated above plain"),
    ("a7_validation_sample", ["a1_label_sample"], "core validation sample"),
    ("a8_n_contests", ["a1_ch3x_contests"], "extension contests"),
    ("a8_n_captions", ["a1_ch3x_captions"], "extension captions"),
    ("a8_q3_all", ["a7_ext_gap_pp"], "extension Q3 gap, all cartoons"),
    ("a8_q3_anchor", ["a7_ext_anchor_gap_pp"], "extension Q3 gap, uniform anchor"),
    ("a8_core_reproduced", ["a7_ext_core_reproduced_pp"], "extension code on core data"),
]


def decimals(x):
    s = repr(float(x))
    if "e" in s:
        return 10
    return len(s.split(".")[1].rstrip("0")) if "." in s else 0


def agree(a, b, ua, ub):
    """Compare two numeric values allowing rounding and a fraction-vs-% unit switch."""
    note = ""
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        pa, pb = "%" in (ua or ""), "%" in (ub or "")
        da, db = decimals(a), decimals(b)
        if pa and not pb and abs(b) <= 1.5 < abs(a):
            b, db, note = b * 100, max(db - 2, 0), "unit: fraction vs %"
        elif pb and not pa and abs(a) <= 1.5 < abs(b):
            a, da, note = a * 100, max(da - 2, 0), "unit: fraction vs %"
        tol = 0.5 * 10 ** (-min(da, db)) + 1e-9
        if note:
            return abs(a - b) <= tol, note + (" + rounding" if abs(a - b) > 1e-9 else "")
        return abs(a - b) <= tol, note or ("rounding" if a != b else "identical")
    return a == b, "identical" if a == b else "non-numeric differs"


dup_rows = []
for canon, dups, what in DUP_GROUPS:
    c = facts[canon]
    c["duplicates"] = dups
    for d in dups:
        f = facts[d]
        f["canonical_id"] = canon
        ok, note = agree(c["value"], f["value"], c.get("unit"), f.get("unit"))
        dup_rows.append((what, canon, c["value"], c.get("unit", ""), d, f["value"], f.get("unit", ""), ok, note,
                         f"{f['source_file']} @ {f['locator']}"[:140]))

# ---------------------------------------------------------------- 3. A10-derived facts
def add(fid, value, unit, label, source_file, locator, branch, post_hoc=False, caveat=None):
    if fid in facts:
        sys.exit(f"a10 id collides: {fid}")
    e = dict(id=fid, value=value, unit=unit, label=label, source_file=source_file, locator=locator,
             branch=branch, post_hoc=post_hoc, agent="A10")
    if caveat:
        e["caveat"] = caveat
    facts[fid] = e
    order.append(fid)


c636 = jload(os.path.join(DATA, "cartoon_636.json"))
add("a10_hero_drawing", c636["cartoon"], "drawing id", "Hero drawing (Grim Reaper on the construction beam)",
    "W/assets/data/cartoon_636.json (A2; from data/raw/nextml/summaries/636_lil-KLUCB.csv)", "cartoon", "local raw")
scale = sorted({int(d) for d in re.findall(r"(\d)=", c636["meta"]["method"])})
add("a10_scale", [scale[0], scale[-1]], "vote values", "Vote scale: 1 = not funny, 2 = somewhat funny, 3 = funny",
    "W/assets/data/cartoon_636.json", "meta.method", "local raw")

gp = jload(os.path.join(DATA, "game_pairs.json"))
gaps = [p["mean_gap"] for p in gp["hook_pairs"]]
add("a10_hook_gap_range", [min(gaps), max(gaps)], "rating points (1-3)", "Mean-rating gaps of the hook-game pairs (hand-picked to be clear)",
    "W/assets/data/game_pairs.json (A6)", "hook_pairs[].mean_gap (min, max)", "local raw", post_hoc=True,
    caveat="Hand-picked for readability; not a random sample.")

lbp = jload(os.path.join(DATA, "length_by_pool.json"))["summary"]["by_cohort"]
add("a10_longest_below_uniform", lbp["approx_uniform"]["longest_below_zero"], "pools of 22",
    "Uniform pools where the longest length group has mean z < 0 (A2 recomputation of cell 18 claim)",
    "W/assets/data/length_by_pool.json (A2)", "summary.by_cohort.approx_uniform.longest_below_zero", "origin/roger/p3-preparation code on local raw")
add("a10_longest_below_uneven", lbp["uneven"]["longest_below_zero"], "pools of 359",
    "Uneven pools where the longest length group has mean z < 0 (A2 recomputation of cell 18 claim)",
    "W/assets/data/length_by_pool.json (A2)", "summary.by_cohort.uneven.longest_below_zero", "origin/roger/p3-preparation code on local raw")

pools_u = [q for q in jload(os.path.join(DATA, "length_by_pool.json"))["pools"] if q["cohort"] == "approx_uniform"]
add("a10_shortest_below_uniform", sum(1 for q in pools_u if q["shortest_z"] is not None and q["shortest_z"] < 0), "pools of 22",
    "Uniform pools where the SHORTEST length group has mean z < 0 (short captions are not above average)",
    "W/assets/data/length_by_pool.json (A2)", "count(pools[cohort=approx_uniform].shortest_z < 0)", "origin/roger/p3-preparation code on local raw",
    caveat="Mean shortest-group z in the uniform pools is about -0.08 (summary.by_cohort.approx_uniform.mean_curve_z[0]).")
fin_note = jload(os.path.join(DATA, "ext_finalists.json"))["note"]
fr = [int(x) for x in re.search(r"contests (\d+)\D(\d+)", fin_note).groups()]
add("a10_fin_range", fr, "contest numbers", "Contest range with editors' official finalist data (extension Q2)",
    "W/assets/data/ext_finalists.json (A8; from reports/ch3_extension/q2_rating/finalists_test.csv)", "note", H)
sim = jload(os.path.join(DATA, "similarity_636.json"))["meta"]
top_dec = sim["density_decile_of_10_top_rated_captions"]
n_dec = len(sim["mean_rating_by_density_decile_full_pool"])
add("a10_636_top10_n", len(top_dec), "captions", "Number of top-rated 636 captions whose density decile is reported",
    "W/assets/data/similarity_636.json (A3)", "len(meta.density_decile_of_10_top_rated_captions)", "local raw", post_hoc=True)
add("a10_636_top10_in_top_decile", sum(1 for d in top_dec if d == n_dec), "captions",
    "Top-10-rated 636 captions that sit in the most crowded TF-IDF density decile",
    "W/assets/data/similarity_636.json (A3)", "count(meta.density_decile_of_10_top_rated_captions == 10)", "local raw", post_hoc=True,
    caveat="One drawing, TF-IDF density only; a single-drawing illustration, not a tested result.")

add("a10_636_top10_in_bottom_decile", sum(1 for d in top_dec if d == 1), "captions",
    "Top-10-rated 636 captions that sit in the most isolated TF-IDF density decile",
    "W/assets/data/similarity_636.json (A3)", "count(meta.density_decile_of_10_top_rated_captions == 1)", "local raw", post_hoc=True,
    caveat="One drawing, TF-IDF density only; illustration.")
add("a10_game_pairs_unchecked", sum(1 for p in gp["vs_model_pairs"] if "semantic_families_review" in p["family_source"]), "pairs of 7",
    "Vs-model game pairs whose family comes from the P2 review file (labels empty; P3 membership not re-checked)",
    "W/assets/data/game_pairs.json (A6)", "vs_model_pairs[].family_source", "local raw")
fam = jload(os.path.join(DATA, "families_examples.json"))["extras"]["identical_text_noise"]["family"]
bad = [m for m in fam["members"] if m["caption"] == "Oh? You think I'm the bad cop?"]
add("a10_badcop_high", max(m["mean_rating"] for m in bad), "mean rating (1-3)",
    "Identical caption 'Oh? You think I'm the bad cop?' (drawing 613, uneven exposure): higher of two copies",
    "W/assets/data/families_examples.json (A4)", "extras.identical_text_noise.family.members[caption_id 613:413]", "local raw",
    caveat="Uneven-exposure drawing: the two copies got different vote counts (209 vs 43).")
add("a10_badcop_low", min(m["mean_rating"] for m in bad), "mean rating (1-3)",
    "Identical caption 'Oh? You think I'm the bad cop?' (drawing 613, uneven exposure): lower of two copies",
    "W/assets/data/families_examples.json (A4)", "extras.identical_text_noise.family.members[caption_id 613:6362]", "local raw")

span = facts["a7_window_span"]["value"]
y0, y1 = re.findall(r"(\d{4})-\d\d-\d\d", span)
add("a10_core_years", [int(y0), int(y1)], "years", "Years of the Ch3 core window (22 uniform contests)",
    "W/facts/A7.json", "a7_window_span", H)
tl = jload(os.path.join(DATA, "ext_timeline.json"))
add("a10_ext_years", [int(tl["epochs"][0]["start"][:4]), int(tl["epochs"][-1]["end"][:4])], "years",
    "Years of the Ch3 extension (first and last submission deadline)", "W/assets/data/ext_timeline.json (A8)",
    "epochs[0].start, epochs[-1].end", H)
add("a10_ext_regimes", len(tl["regimes"]), "regimes", "Voting regimes in the extension (U, A1, A2, A3)",
    "W/assets/data/ext_timeline.json (A8)", "len(regimes)", H)
add("a10_ext_epochs", len(tl["epochs"]), "epochs", "News epochs in the extension (P0-P6)",
    "W/assets/data/ext_timeline.json (A8)", "len(epochs)", H)

split = jload(os.path.join(DATA, "ch3_split.json"))
p636 = next(p for p in split["per_contest"] if p["contest"] == c636["cartoon"])
add("a10_636_extreme_gap_pp", p636["extreme_gap_pp"], "pp", "Drawing 636: topical minus plain extreme-vote share at equal rating",
    "W/assets/data/ch3_split.json (A7 derivation with the repo estimator)", "per_contest[contest=636].extreme_gap_pp", H,
    caveat="Only a few topical captions in this contest; per-contest values are noisy.")
add("a10_636_topical_captions", p636["topical_captions"], "captions", "Drawing 636: topical captions",
    "W/assets/data/ch3_split.json (A7)", "per_contest[contest=636].topical_captions", H)

wr = open(os.path.join(REPO, "reports", "ch3_world_report.md"), encoding="utf-8").read()
floor = float(re.search(r"i\.e\. recall ≈(0\.\d+)", wr).group(1))
rest_w = int(re.search(r"stands for ~([\d,]+) captions", wr).group(1).replace(",", ""))
rest_n = int(re.search(r"(\d+) other untagged", wr).group(1))
miss = int(re.search(r"miss rate above ~(\d+)%", wr).group(1))
loc = "Caveats 1 (In-sample validation); Pipeline table row 'Validation (§6)'"
add("a10_core_recall_floor", floor, "recall", "Ch3 core lexicon: recall compatible with 0 misses in the 100 sampled 'rest' captions (one-sided 95%)",
    "reports/ch3_world_report.md", loc, H, caveat="Worst case allowed by the thin 'rest' sample; not an estimate.")
add("a10_core_rest_sample", rest_n, "captions", "Ch3 core validation: 'other untagged' (rest) captions sampled", "reports/ch3_world_report.md", loc, H)
add("a10_core_rest_weight", rest_w, "captions per sampled caption", "Ch3 core validation: captions each sampled 'rest' caption stands for", "reports/ch3_world_report.md", loc, H)
add("a10_core_rest_missrate_bound", miss, "%", "Ch3 core validation: 0 of 100 rules out a 'rest' miss rate above this (one-sided 95%)", "reports/ch3_world_report.md", loc, H)

contests = pd.read_csv(os.path.join(REPO, "reports", "ch3_extension", "contests.csv"))
usable = contests[contests["excluded"].isna()]
add("a10_ch3x_rows_contests_csv", int(usable["n_captions"].sum()), "caption rows",
    "Extension: sum of n_captions over the 378 usable contests in contests.csv (raw rows, before the has_text filter)",
    "reports/ch3_extension/contests.csv", "sum(n_captions) where excluded is empty", H)
if "--no-raw" not in sys.argv:
    sys.path.insert(0, REPO)
    from src.utils.text import has_text  # read-only import
    n_bad = 0
    for f in usable["file"]:
        df = pd.read_csv(os.path.join(REPO, "data", "raw", "nextml", "summaries", f + ".csv"), usecols=["caption"])
        n_bad += int((~df["caption"].map(has_text)).sum())
    add("a10_ch3x_no_text_rows", n_bad, "caption rows",
        "Extension: raw rows without any letter or digit in the 378 usable files (dropped by ch3x_contests.load_all)",
        "data/raw/nextml/summaries/<file>.csv for files in reports/ch3_extension/contests.csv; filter src/utils/text.has_text",
        "src/models/ch3x_contests.py:253 (load_all) vs spread_stats (n_captions on raw rows)", H)

# ---------------------------------------------------------------- 4. display strings
def r(x, d):
    q = Decimal(1).scaleb(-d) if d else Decimal(1)
    return Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)


def num(x, d=0):
    s = f"{r(x, d):,.{d}f}" if d else f"{int(r(x, 0)):,}"
    return s.replace("-", MINUS)


def signed(x, d):
    v = r(x, d)
    return ("+" if v > 0 else "") + num(x, d)


def pct_frac(x, d=0):
    return num(float(x) * 100, d) + "%"


def pct(x, d=1):
    return num(x, d) + "%"


V = lambda i: facts[i]["value"]
MONTHS = dict(Jan="January", Feb="February", Mar="March", Apr="April", May="May", Jun="June", Jul="July",
              Aug="August", Sep="September", Oct="October", Nov="November", Dec="December")

DISPLAY = {
    # scene 0-3
    "a6_game_hook_pairs": lambda v: num(v),
    "a6_game_vs_pairs": lambda v: num(v),
    "a10_hook_gap_range": lambda v: f"{num(v[0], 2)} to {num(v[1], 2)} points",
    "a10_hero_drawing": lambda v: str(v),
    "a10_scale": lambda v: f"{v[0]}{DASH}{v[1]}",
    "a2_c636_captions": lambda v: num(v),
    "a2_c636_total_ratings": lambda v: num(v),
    "a2_c636_share_not_funny": lambda v: pct_frac(v, 0),
    "a2_c636_share_funny": lambda v: pct_frac(v, 0),
    "a2_c636_median_mean": lambda v: num(v, 2),
    "a2_c636_best_mean": lambda v: num(v, 2),
    "a2_c636_median_votes": lambda v: num(v),
    # scene 4-5
    "a2_uniform_pools": lambda v: num(v),
    "a2_uneven_pools": lambda v: num(v),
    "a2_course_pools": lambda v: num(v),
    "a1_window": lambda v: " to ".join(f"{MONTHS[p.split()[0]]} {p.split()[1]}" for p in v.split(" - ")),
    "a2_rho_uniform": lambda v: num(v, 2),
    "a2_rho_uneven": lambda v: num(v, 2),
    "a2_uniform_captions": lambda v: num(v),
    "a2_uniform_ratings": lambda v: f"{num(v / 1e6, 1)} million",
    "a2_longest_below_avg": lambda v: num(v),
    "a2_c636_longest_z": lambda v: num(v, 2) + " SD",
    "a2_longest_z_uniform": lambda v: num(v, 2) + " SD",
    "a10_longest_below_uniform": lambda v: f"{num(v)} of {num(V('a2_uniform_pools'))}",
    "a10_longest_below_uneven": lambda v: f"{num(v)} of {num(V('a2_uneven_pools'))}",
    # scene 6
    "a3_ph_636_rating_isolated_decile": lambda v: num(v, 2),
    "a3_ph_636_rating_crowded_decile": lambda v: num(v, 2),
    "a10_636_top10_n": lambda v: num(v),
    "a10_636_top10_in_top_decile": lambda v: "none" if v == 0 else num(v),
    "a3_positive_minilm_uniform22": lambda v: f"{num(v)} of {num(V('a2_uniform_pools'))}",
    "a3_rho_minilm_uniform22": lambda v: num(v, 2),
    "a3_rho_minilm_uneven359": lambda v: num(v, 2),
    "a4_clip_median_rho": lambda v: num(v, 3),
    "a3_decile_gap_minilm_uniform22": lambda v: num(v, 2) + " SD",
    "a3_decile_gap_minilm_uniform22_ci_low": lambda v: num(v, 2) + " SD",
    "a3_decile_gap_minilm_uniform22_ci_high": lambda v: num(v, 2) + " SD",
    "a3_ph_tfidf_decile_bottom_z_uniform22": lambda v: num(v, 2) + " SD",
    "a3_ph_tfidf_decile_top_z_uniform22": lambda v: signed(v, 2) + " SD",
    "a3_rho_minilm_uniform22_fluency_adj": lambda v: num(v, 2),
    "a10_636_top10_in_bottom_decile": lambda v: "none" if v == 0 else num(v),
    "a3_icc_main_uniform22": lambda v: num(v, 2),
    "a3_icc_main_uniform22_shuffled": lambda v: num(v, 2),
    "a3_icc_main_uneven359": lambda v: num(v, 2),
    "a6_acc_tfidf_orig": lambda v: pct(v, 1),
    "a6_acc_style_orig": lambda v: pct(v, 1),
    "a10_game_pairs_unchecked": lambda v: num(v),
    "a8_q4_canon": lambda v: num(v, 2) + " pp",
    "a10_shortest_below_uniform": lambda v: f"{num(v)} of {num(V('a2_uniform_pools'))}",
    "a10_fin_range": lambda v: f"{v[0]} to {v[1]}",
    "a8_q2_top10_diff": lambda v: num(v, 2) + " pp",
    "a8_q2_top10_ci": lambda v: f"{num(v[0], 2)} to {num(v[1], 2)} pp",
    "a8_q2_top10_share_topical": lambda v: pct(v, 1),
    "a8_q2_top10_share_plain": lambda v: pct(v, 1),
    "a8_q2_cartoons": lambda v: num(v),
    "a8_q2_top10_nocovid": lambda v: num(v, 2) + " pp",
    "a8_q2_top10_nocovid_ci": lambda v: f"{signed(v[0], 2)} to {signed(v[1], 2)} pp",
    "a8_q2_top10_nocovid_p": lambda v: num(v, 2),
    "a8_q2_anchor_z": lambda v: signed(v, 2) + " SD",
    "a8_q2_anchor_z_ci": lambda v: f"{signed(v[0], 2)} to {signed(v[1], 2)} SD",
    "a8_q4_canon_ci": lambda v: f"{num(v[0], 2)} to {num(v[1], 2)} pp",
    "a8_q4_canon_anchor": lambda v: num(v, 2) + " pp",
    "a8_q4_topical_vs_plainprime": lambda v: num(v, 2) + " pp",
    "a8_q4_ratio_topical_canon": lambda v: num(v, 1) + "\u00d7",
    "a8_q4_topical_minus_canon": lambda v: num(v, 2) + " pp",
    "a8_q4_controls": lambda v: num(v, 2) + " pp",
    "a8_q4_null_all": lambda v: f"{signed(v[0], 2)} to {signed(v[1], 2)} pp",
    "a8_q4_null_p": lambda v: num(v, 3),
    "a8_q4_planted_recovery": lambda v: f"{pct_frac(v[0], 0)} to {pct_frac(v[1], 0)}",
    "a8_q4_replay_klucb_bias": lambda v: signed(v, 2) + " pp",
    "a8_q4_replay_klucb_fp": lambda v: pct(v, 1),
    "a8_q4_replay_a3_bias": lambda v: signed(v, 2) + " pp",
    "a8_q4_replay_a3_fp": lambda v: pct(v, 1),
    "a8_q4_split": lambda v: signed(v, 2) + " pp",
    "a8_q4_split_positive": lambda v: pct_frac(v, 0),
    "a8_q4_checks_passed": lambda v: num(v),
    "a1_ch3x_anchor": lambda v: num(v),
    "a8_fin_contests": lambda v: num(v),
    "a4_clip_positive_drawings": lambda v: f"{num(v)} of {num(V('a2_uniform_pools'))}",
    # scene 7
    "a4_fam_uniform_main_coverage": lambda v: pct_frac(v, 1),
    "a5_n_features": lambda v: num(v),
    "a5_orig_r2": lambda v: pct_frac(v, 1),
    "a5_ext_r2": lambda v: pct_frac(v, 2),
    "a10_badcop_high": lambda v: num(v, 2),
    "a10_badcop_low": lambda v: num(v, 2),
    "a5_excl_pairs_n": lambda v: num(v),
    "a5_excl_pairs_without_higher": lambda v: num(v),
    "a5_beta_surprisal_orig": lambda v: num(v, 3) + " SD",
    "a5_beta_exclamation_orig": lambda v: num(v, 3) + " SD",
    "a5_rating_sd_median": lambda v: num(v, 3) + " points",
    "a5_caption_se_median": lambda v: num(v, 3) + " points",
    "a4_review_families": lambda v: num(v),
    "a4_review_same_punchline": lambda v: num(v),
    # scene 8
    "a6_acc_stylelm_orig": lambda v: pct(v, 1),
    "a6_chance": lambda v: pct(v, 0),
    "a6_pairs_orig": lambda v: num(v),
    "a6_acc_stylelm_orig_ci": lambda v: f"{pct(v[0], 1)} to {pct(v[1], 1)}",
    "a6_clear_stylelm": lambda v: pct(v, 1),
    "a6_acc_stylelm_ext": lambda v: pct(v, 1),
    "a6_game_vs_gap_range": lambda v: f"{num(v[0], 2)} to {num(v[1], 2)} points",
    # scene 9
    "a7_topical_share": lambda v: pct(v, 1),
    "a10_core_years": lambda v: f"{v[0]}{DASH}{str(v[1])[2:]}",
    "a7_rating_gap_sd": lambda v: signed(v, 2) + " SD",
    "a7_rating_gap_ci": lambda v: f"{signed(v[0], 2)} to {signed(v[1], 2)} SD",
    "a7_rating_above": lambda v: f"{num(v)} of {num(V('a2_uniform_pools'))}",
    "a7_extreme_gap_pp": lambda v: num(v, 1) + " pp",
    "a7_extreme_gap_above": lambda v: f"{num(v)} of {num(V('a2_uniform_pools'))}",
    "a7_matched_plain_somewhat_funny": lambda v: pct(v, 1),
    "a7_matched_topical_somewhat_funny": lambda v: pct(v, 1),
    "a7_kind_persistent_politics_pp": lambda v: num(v, 1) + " pp",
    "a7_no_trump_pp": lambda v: num(v, 1) + " pp",
    "a7_placebo_canon_pp": lambda v: num(v, 1) + " pp",
    "a7_lexicon_topics": lambda v: num(v),
    "a7_precision": lambda v: pct_frac(v, 0),
    "a7_recall": lambda v: pct_frac(v, 0),
    "a10_core_recall_floor": lambda v: "about " + pct_frac(v, 0),
    "a10_636_extreme_gap_pp": lambda v: signed(v, 2) + " pp",
    "a10_636_topical_captions": lambda v: num(v),
    # scene 10
    "a10_ext_years": lambda v: f"{v[0]}{DASH}{v[1]}",
    "a8_n_contests": lambda v: num(v),
    "a8_n_captions": lambda v: num(v),
    "a8_lex_topics": lambda v: num(v),
    "a8_q1_mean_rho": lambda v: num(v, 2),
    "a8_q1_null_q95": lambda v: num(v, 2),
    "a8_q1_positive": lambda v: f"{num(v)} of {num(V('a8_q1_topics'))}",
    "a8_q3_all_above": lambda v: f"{num(v)} of {num(V('a8_q3_all_cartoons'))}",
    "a8_q3_all": lambda v: num(v, 2) + " pp",
    "a8_q3_anchor": lambda v: num(v, 2) + " pp",
    "a8_q3_epoch_P3": lambda v: num(v, 2) + " pp",
    "a8_q5_P3_nocovid": lambda v: num(v, 2) + " pp",
    "a8_fin_observed": lambda v: num(v),
    "a8_fin_expected": lambda v: num(v, 1),
    "a8_fin_nocovid_observed": lambda v: num(v),
    "a8_fin_nocovid_expected": lambda v: num(v, 1),
    "a8_llm_recall": lambda v: pct_frac(v, 0),
}

story = open(os.path.join(W, "story.md"), encoding="utf-8").read()
used = sorted(set(re.findall(r"\{\{([A-Za-z0-9_]+)\}\}", story)))
missing_fact = [u for u in used if u not in facts]
missing_display = [u for u in used if u not in DISPLAY]
if missing_fact or missing_display:
    sys.exit(f"missing facts: {missing_fact}; missing display: {missing_display}")
for fid, fn in DISPLAY.items():
    facts[fid]["display"] = fn(facts[fid]["value"])
    facts[fid]["used_in_story"] = fid in used

out = {fid: {k: v for k, v in facts[fid].items()} for fid in order}
with open(os.path.join(W, "facts.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- 5. machine part of facts_conflicts.md
def fmt(v):
    return json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v


lines = ["| Quantity | Canonical id | Value (unit) | Duplicate id | Value (unit) | Agree? | Note | Duplicate source |",
         "|---|---|---|---|---|---|---|---|"]
for what, canon, cv, cu, d, dv, du, ok, note, src in dup_rows:
    lines.append(f"| {what} | `{canon}` | {fmt(cv)} ({cu}) | `{d}` | {fmt(dv)} ({du}) | {'yes' if ok else '**NO**'} | {note} | {src.replace('|', '/')} |")
with open(os.path.join(W, "a10_dup_table.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"facts merged: {len([o for o in order if not o.startswith('a10_')])} from agents + "
      f"{len([o for o in order if o.startswith('a10_')])} A10-derived = {len(out)} unique ids")
print(f"within-agent repeated ids: {[(a, b, 'identical' if s else 'DIFFERENT') for a, b, s, _ in within_agent_dupes]}")
print(f"duplicate groups: {len(DUP_GROUPS)}; duplicate ids: {len(dup_rows)}; disagreements: "
      f"{[(r_[1], r_[4]) for r_ in dup_rows if not r_[7]]}")
print(f"ids used in story: {len(used)}; displays written: {len(DISPLAY)}")
for k in ["a10_ch3x_rows_contests_csv", "a10_ch3x_no_text_rows", "a8_n_captions", "a10_core_recall_floor",
          "a10_core_rest_weight", "a10_core_rest_sample", "a10_core_rest_missrate_bound", "a10_636_top10_in_top_decile"]:
    if k in facts:
        print(k, facts[k]["value"])
