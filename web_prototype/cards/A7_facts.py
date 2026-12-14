"""A7: write W/facts/A7.json; numeric values read from the files they cite where they are CSVs."""
import json
from pathlib import Path
import pandas as pd
W = Path("/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact")
R = Path("/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap")
CK = R / "reports/ch3_checks"; BR = "zhiqian/ch3-extension"
S = pd.read_csv(CK / "summary.csv"); F = pd.read_csv(CK / "formal_tests.csv")
PL = pd.read_csv(CK / "placebo/summary.csv"); PP = pd.read_csv(CK / "placebo/paired.csv")
AT = pd.read_csv(CK / "attention/summary.csv"); PO = pd.read_csv(CK / "attention/pooled.csv")
per = pd.read_csv(W / "facts/A7_derived/A7_per_contest.csv", index_col=0)
mv = pd.read_csv(W / "facts/A7_derived/A7_matched_vote_shares_by_contest.csv", index_col=0).mean()
tc = pd.read_csv(W / "facts/A7_derived/A7_topic_counts_by_contest.csv", index_col=0)
lex = json.load(open(R / "data/lexicon/world_topics_v1.json"))
facts = []
def f(id, value, unit, label, src, loc, post_hoc=False):
    g = lambda v: float(f"{float(v):.6g}") if isinstance(v, float) else v
    value = [g(v) for v in value] if isinstance(value, list) else g(value)
    facts.append(dict(id="a7_" + id, value=value, unit=unit, label=label, source_file=src, locator=loc, branch=BR, post_hoc=post_hoc))
def s(variant, check, outcome, group, col="mean"):
    q = S[(S.variant == variant) & (S.check == check) & (S.outcome == outcome) & (S.group == group)]; assert len(q) == 1; return float(q.iloc[0][col])
SUM = "reports/ch3_checks/summary.csv"; NB = "notebooks/zhiqian_ch3_world_eda.ipynb"; WR = "reports/ch3_world_report.md"
DER = "W/facts/A7_derived/A7_per_contest.csv (A7_compute.py: repo estimators on data/raw summaries)"
# sample
f("contests", int(len(per)), "contests", "Uniform contests in the Ch3 core (Oct 2018-Apr 2019)", DER, "rows")
f("captions", int(per.n_captions.sum()), "captions", "Captions in the 22 core contests", "reports/ch3_checks/summary.md", "Caption counts table, main, captions")
f("window_span", "2018-10-08 to 2019-04-14", "dates", "Span of the 22 assumed submission windows (UTC dates)", "reports/ch3_checks/attention/summary.md", "header line")
f("votes_per_caption_median", 171, "votes", "Median votes per caption (mean about 194)", NB, "cell 89 markdown; recomputed by A7 (median 171, mean 193.6)")
# lexicon
f("lexicon_topics", 20, "topics", "Topics in the frozen lexicon", NB, "cell 36 output (TOPICS table; kind counts)")
f("lexicon_news_events", 11, "topics", "Dated news-event topics", NB, "cell 36 output: news_event 11")
f("lexicon_politics", 4, "topics", "Persistent-politics topics", NB, "cell 36 output: persistent_politics 4")
f("lexicon_issues", 2, "topics", "Persistent-issue topics (climate, #MeToo)", NB, "cell 36 output: persistent_issue 2")
f("lexicon_controls", 3, "topics", "Non-news control topics (Game of Thrones, dating apps, Amazon)", NB, "cell 36 output: brand 2 + pop_culture 1")
f("lexicon_frozen_on", lex["frozen_on"], "date", "Lexicon v1 frozen on (before ratings were read for tests)", "data/lexicon/world_topics_v1.json", "key frozen_on")
f("lexicon_candidates", 43, "topics", "Candidate topics from Wikipedia before crossing with captions", WR, "What was done, World (§2)")
# prevalence
f("topical_captions", int(per.topical.sum()), "captions", "Topical captions (news, politics, issues)", "reports/ch3_checks/summary.md", "Caption counts, main, topical")
f("topical_share", round(100 * per.topical.sum() / per.n_captions.sum(), 2), "%", "Share of captions that are topical", NB, "cell 68 output: 3597 (2.6%)")
f("image_triggered_share", round(100 * per.image.sum() / per.topical.sum(), 1), "%", "Share of topical captions prompted by the drawing (image-triggered)", NB, "cell 68 output: image-triggered 1948 (54%)")
f("image_triggered_captions", int(per.image.sum()), "captions", "Image-triggered topical captions", "reports/ch3_checks/summary.md", "Caption counts, main, image")
f("free_captions", int(per.free.sum()), "captions", "Free topical captions (not prompted by the drawing)", "reports/ch3_checks/summary.md", "Caption counts, main, free")
f("share_in_3_cartoons", 54, "%", "Share of topical captions in contests 647/653/654 (shredder, soup tornado, Earth debate)", NB, "cell 68 output")
f("image_pairs", 17, "pairs", "Topic-contest pairs flagged image-triggered (14 topical + 3 control) in 9 contests", NB, "cell 62 output")
f("max_topical_share_contest", 647, "contest", "Contest with the highest topical share (paper shredder, 22.3%)", DER, "topical_share max")
f("max_topical_share", round(100 * per.topical_share.max(), 1), "%", "Highest topical share in a contest (647)", DER, "official 647, topical_share")
f("min_topical_share", round(100 * per.topical_share.min(), 2), "%", "Lowest topical share in a contest (655)", DER, "official 655, topical_share")
f("trump_contests", int((tc.trump > 0).sum()), "contests", "Contests with at least one Trump caption", "W/facts/A7_derived/A7_topic_counts_by_contest.csv", "column trump > 0")
f("trump_captions", 964, "captions", "Trump-tagged captions (removed in the without-Trump check)", WR, "Robustness, without trump")
f("shutdown_peak_captions", int(tc.shutdown.max()), "captions", "Most shutdown captions in one contest (645, window Dec 31-Jan 6)", "W/facts/A7_derived/A7_topic_counts_by_contest.csv", "official 645, shutdown")
# validation
f("validation_sample", 877, "captions", "Stratified validation sample labelled blind by two annotators", NB, "cell 51 output")
f("precision", 0.938, "", "Lexicon precision vs blind human labels (pooled, all 20 topics)", NB, "cell 87 output: Human labels / Frozen / Precision")
f("recall", 0.857, "", "Lexicon recall vs human labels (in-sample, optimistic)", NB, "cell 87 output: Human labels / Frozen / Recall")
f("precision_ci_bootstrap", [0.900, 0.970], "", "Precision 95% bootstrap interval", NB, "cell 87 output: All topics bootstrap")
f("recall_ci_jeffreys", [0.520, 0.861], "", "Recall 95% Jeffreys interval (allows misses in the untagged stratum)", NB, "cell 87 output: All topics jeffreys")
f("precision_topical_only", 0.921, "", "Precision, 17 topical topics only", NB, "cell 87 output: Topical only")
f("recall_topical_only", 0.823, "", "Recall, 17 topical topics only", NB, "cell 87 output: Topical only")
f("kappa_annotators", 0.989, "Cohen's kappa", "Agreement between the two human annotators", NB, "cell 87 printed: Annotator 1 vs 2")
f("kappa_llm_human", 0.976, "Cohen's kappa", "Agreement of LLM draft labels with final human labels", NB, "cell 87 printed: LLM vs final human")
f("annotator_disagreements", 8, "captions", "Annotator disagreements adjudicated together", NB, "cell 87 printed")
f("precision_before_fixes", 0.926, "", "Precision before post-validation fixes (human labels)", NB, "cell 87 output: Human labels / Before fixes")
f("recall_before_fixes", 0.689, "", "Recall before post-validation fixes (human labels)", NB, "cell 87 output: Human labels / Before fixes")
f("trump_precision", 0.76, "", "Precision of the least precise topic, trump", WR, "Human validation row")
# ratings
f("rating_gap_sd", s("main", "full", "z", "topical"), "SD", "Topical minus plain mean rating z, per contest averaged", SUM, "main,full,z,topical,mean")
f("rating_gap_ci", [round(s("main", "full", "z", "topical", "low"), 3), round(s("main", "full", "z", "topical", "high"), 3)], "SD", "95% CI of the rating gap", SUM, "main,full,z,topical,low/high")
f("rating_above", int(s("main", "full", "z", "topical", "above")), "of 22 contests", "Contests where topical captions are rated above plain", SUM, "main,full,z,topical,above")
f("rating_holm_p", s("main", "full", "z", "topical", "p"), "p", "Holm-adjusted Wilcoxon p for the rating gap", SUM, "main,full,z,topical,p")
# split
f("score_extreme_spearman", -0.85, "Spearman rho", "Rank correlation of mean rating and extreme-vote share (all captions)", NB, "cell 78 output")
f("extreme_gap_pp", round(100 * s("main", "full", "polar_matched", "topical"), 3), "pp", "Extra extreme-vote share of topical captions at equal rating (20 score bins)", SUM, "main,full,polar_matched,topical,mean x100")
f("extreme_gap_ci_pp", [round(100 * s("main", "full", "polar_matched", "topical", "low"), 3), round(100 * s("main", "full", "polar_matched", "topical", "high"), 3)], "pp", "95% CI of the extreme-vote gap", SUM, "main,full,polar_matched,topical,low/high")
f("extreme_gap_above", int(s("main", "full", "polar_matched", "topical", "above")), "of 22 contests", "Contests where topical captions get more extreme votes at equal rating", SUM, "main,full,polar_matched,topical,above")
f("extreme_gap_holm_p", s("main", "full", "polar_matched", "topical", "p"), "p", "Holm-adjusted Wilcoxon p (sign test equal)", "reports/ch3_checks/formal_tests.csv", "main,polar_matched,topical,p_wilcoxon_holm")
f("extreme_gap_quadratic_pp", round(100 * s("main", "full", "polar_adjusted", "topical"), 3), "pp", "Same gap with a within-contest quadratic rating adjustment", SUM, "main,full,polar_adjusted,topical,mean x100")
for grp, lab in [("topical", "topical"), ("plain", "plain")]:
    for v, vl in [("not_funny", "'not funny' (1)"), ("somewhat_funny", "'somewhat funny' (2)"), ("funny", "'funny' (3)")]:
        f(f"matched_{grp}_{v}", round(100 * mv[f"sh_{v}_{grp}"], 2), "%", f"Share of {vl} votes, {lab} captions, at matched rating (A7 derivation)", "W/facts/A7_derived/A7_matched_vote_shares_by_contest.csv", f"column mean of sh_{v}_{grp}")
f("matched_mean_rating", [round(mv.score_topical, 4), round(mv.score_plain, 4)], "rating 1-3", "Mean rating of topical vs matched plain captions (A7 derivation; equal by design)", "W/facts/A7_derived/A7_matched_vote_shares_by_contest.csv", "score_topical / score_plain")
f("raw_somewhat_plain", 16.6, "%", "Unmatched 'somewhat funny' share, plain captions", NB, "cell 76 output")
f("raw_somewhat_topical", 15.3, "%", "Unmatched 'somewhat funny' share, topical captions", NB, "cell 76 output")
f("contest_gap_max", [636, round(100 * per.polar_matched.max(), 2)], "contest, pp", "Largest per-contest gap: 636 (the hero drawing; only 24 topical captions)", DER, "polar_matched max")
f("contest_gap_min", [653, round(100 * per.polar_matched.min(), 2)], "contest, pp", "Smallest per-contest gap (still positive): 653", DER, "polar_matched min")
# checks
f("split_halves_pp", round(100 * s("main", "split", "polar_matched", "topical"), 3), "pp", "Gap with rating and extreme share from disjoint vote halves (200 replicates)", SUM, "main,split,polar_matched,topical,mean")
f("split_halves_range_pp", [round(100 * s("main", "split", "polar_matched", "topical", "low"), 3), round(100 * s("main", "split", "polar_matched", "topical", "high"), 3)], "pp", "2.5-97.5% over split replicates", SUM, "main,split,...,low/high")
f("split_halves_above", [int(s("main", "split", "polar_matched", "topical", "above")), int(s("main", "split", "polar_matched", "topical", "above_min")), int(s("main", "split", "polar_matched", "topical", "above_max"))], "contests (median, min, max)", "Contests above plain with split halves", SUM, "main,split,polar_matched,topical,above/above_min/above_max")
f("null_mean_pp", round(100 * s("main", "null_model", "polar_matched", "topical"), 4), "pp", "Mean gap in 200 simulations with no topical effect", SUM, "main,null_model,polar_matched,topical,mean")
f("null_p", s("main", "null_model", "polar_matched", "topical", "p"), "p", "Share of null simulations >= observed (1/201, the floor)", SUM, "main,null_model,polar_matched,topical,p")
f("null_planted_pp", round(100 * s("main", "null_planted", "polar_matched", "topical"), 3), "pp", "Recovered gap when +1.4 pp is planted", SUM, "main,null_planted,polar_matched,topical,mean")
f("no_dominant_pp", round(100 * s("no_dominant", "full", "polar_matched", "topical"), 3), "pp", "Gap without contests 647/653/654 (19/19 above)", SUM, "no_dominant,full,polar_matched,topical")
f("no_trump_pp", round(100 * s("no_trump", "full", "polar_matched", "topical"), 3), "pp", "Gap without Trump captions (21/22 above)", SUM, "no_trump,full,polar_matched,topical")
f("strict_pp", round(100 * s("strict", "full", "polar_matched", "topical"), 3), "pp", "Gap with the strict lexicon (22/22)", SUM, "strict,full,polar_matched,topical")
f("length_adjusted", 0.014, "fraction (1.4 pp)", "Gap after also removing a quadratic in word count (22/22)", NB, "cell 81 output: topical all mean 0.014")
for k in ["persistent_politics", "news_event", "persistent_issue"]:
    f(f"kind_{k}_pp", round(100 * s("main_by_kind", "full", "polar_matched", k), 2), "pp", f"Gap for {k} ({int(s('main_by_kind','full','polar_matched',k,'above'))}/{int(s('main_by_kind','full','polar_matched',k,'drawings'))} contests)", SUM, f"main_by_kind,full,polar_matched,{k}")
f("controls_free_pp", round(100 * s("main", "full", "polar_matched", "control_free"), 2), "pp", "Gap for free non-news controls (14/16)", SUM, "main,full,polar_matched,control_free")
def pl(group, col="mean"):
    q = PL[(PL.baseline == "plain'") & (PL.check == "full") & (PL.outcome == "polar_matched") & (PL.group == group)]; assert len(q) == 1; return float(q.iloc[0][col])
f("placebo_canon_pp", round(100 * pl("canon"), 3), "pp", "Gap for evergreen names (myths, fairy tales, classics) vs plain'", "reports/ch3_checks/placebo/summary.csv", "plain',placebo,full,polar_matched,canon")
f("placebo_canon_ci_pp", [round(100 * pl("canon", "low"), 3), round(100 * pl("canon", "high"), 3)], "pp", "95% CI, evergreen-name gap", "reports/ch3_checks/placebo/summary.csv", "canon low/high")
f("placebo_auto_pp", round(100 * pl("auto"), 3), "pp", "Gap for any capitalized name (automatic rule)", "reports/ch3_checks/placebo/summary.csv", "plain',placebo,full,polar_matched,auto")
f("placebo_topical_pp", round(100 * pl("topical"), 3), "pp", "Topical gap vs plain' (plain minus all named captions)", "reports/ch3_checks/placebo/summary.csv", "plain',topic,full,polar_matched,topical")
q = PP[(PP.outcome == "polar_matched") & (PP.pair == "topical - canon") & (PP.check == "full")].iloc[0]
f("topical_minus_canon_pp", round(100 * q["mean"], 3), "pp", "Per-contest topical minus evergreen gap (19/22)", "reports/ch3_checks/placebo/paired.csv", "polar_matched,topical - canon,full")
f("topical_minus_canon_ci_pp", [round(100 * q.low, 3), round(100 * q.high, 3)], "pp", "95% CI of topical minus evergreen", "reports/ch3_checks/placebo/paired.csv", "low/high")
p = PO[(PO.scope == "free") & (PO.family == "news events")].iloc[0]
f("attention_rho", round(float(p.mean_rho), 3), "Spearman rho", "Mean rho of weekly caption share vs Wikipedia views, 5 testable news events", "reports/ch3_checks/attention/pooled.csv", "free,news events,mean_rho")
f("attention_null_q95", round(float(p.null_q95), 3), "Spearman rho", "95% point of the rotation null", "reports/ch3_checks/attention/pooled.csv", "free,news events,null_q95")
f("attention_p", round(float(p.p_shift), 4), "p (one-sided, uncorrected)", "Pooled rotation-test p", "reports/ch3_checks/attention/pooled.csv", "free,news events,p_shift")
f("attention_p_holm", 0.04, "p", "Holm over the three primary families (approx.)", WR, "Key findings, free topics")
f("attention_loo_p", [0.08, 0.10], "p", "Pooled p when border wall, Kondo or Brexit is left out", WR, "Key findings, free topics")
a = AT[AT.scope == "free"].set_index("topic")
for t in ["shutdown", "kondo", "border_wall", "brexit", "amazon"]:
    f(f"attention_{t}", [round(float(a.at[t, "rho"]), 3), round(float(a.at[t, "p_shift"]), 4), round(float(a.at[t, "p_shift_holm"]), 4)], "rho, p, Holm p", f"Single-topic rotation test, {t}", "reports/ch3_checks/attention/summary.csv", f"{t},free: rho/p_shift/p_shift_holm")
f("attention_mismatch_kondo_fyre", 0.759, "Spearman rho", "Kondo caption shares vs Fyre Festival views (mismatch placebo)", "reports/ch3_checks/attention/summary.md", "Mismatch placebo table")
f("attention_mismatch_shutdown_wall", 0.734, "Spearman rho", "Shutdown caption shares vs border-wall views", "reports/ch3_checks/attention/summary.md", "Mismatch placebo table")
f("attention_naive_fpr", [0.165, 0.145], "false-positive rate", "Naive Spearman test false-positive rate at 5% (smooth, spike series)", "reports/ch3_checks/attention/summary.md", "Calibration table, naive")
f("attention_rotation_fpr", [0.060, 0.040], "false-positive rate", "Rotation test false-positive rate at 5%", "reports/ch3_checks/attention/summary.md", "Calibration table, rotation")
# dates
f("utc_shifted_windows", 7, "of 22 windows", "Windows shifted by one day because the end date is read in UTC (637, 638, 639, 641, 643, 644, 648)", WR, "Caveats 6")
f("long_windows", [642, 644, 651], "contests", "Contests that probably ran about two weeks", WR, "Caveats 6")
# bridge (extension; verified only as quoted)
f("ext_gap_pp", 0.79, "pp", "Extension: topical extreme-vote gap, 366 cartoons 2016-2024 (CI +0.72 to +0.86; 332/366)", "reports/ch3_extension/q3_divisive/summary.md", "line 18 / line 44")
f("ext_anchor_gap_pp", 1.36, "pp", "Extension: gap on the 23-contest uniform anchor (23/23)", "reports/ch3_extension/q3_divisive/summary.md", "line 44")
f("ext_core_reproduced_pp", 1.394, "pp", "Extension code on the core data reproduces the core gap", "reports/ch3_extension_report.md", "line 87, Code check")
json.dump(facts, open(W / "facts/A7.json", "w"), indent=1, ensure_ascii=False)
print(len(facts))
for x in facts: print(x["id"], x["value"])
