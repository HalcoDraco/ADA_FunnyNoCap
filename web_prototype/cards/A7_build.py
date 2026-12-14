"""A7: build W/assets/data/ch3_weekly.json, ch3_split.json, ch3_checks.json from repo CSVs + A7_derived."""
import json
from pathlib import Path
import pandas as pd

W = Path("/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact")
R = Path("/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap")
D = W / "facts/A7_derived"
CK = R / "reports/ch3_checks"
BR = "zhiqian/ch3-extension"

per = pd.read_csv(D / "A7_per_contest.csv", index_col=0)
tc = pd.read_csv(D / "A7_topic_counts_by_contest.csv", index_col=0)
meta = json.load(open(D / "A7_meta.json"))
pairs = {(t, c) for t, c in meta["image_pairs"]}
kinds = meta["kinds"]
mv = pd.read_csv(D / "A7_matched_vote_shares_by_contest.csv", index_col=0)
ex = pd.read_csv(D / "A7_example_captions.csv", index_col=0)

LABEL = {"shutdown": "Government shutdown", "border_wall": "Border wall", "us_elections": "US elections / midterms",
         "kavanaugh": "Kavanaugh", "amazon_hq2": "Amazon HQ2", "kondo": "Marie Kondo", "fyre": "Fyre Festival",
         "polar_vortex": "Polar vortex", "brexit": "Brexit", "banksy": "Banksy", "anti_vax": "Anti-vax / measles",
         "trump": "Trump", "mueller_russia": "Mueller / Russia", "trump_taxes": "Trump's taxes",
         "fake_news_media": "Fox / fake news", "climate": "Climate change", "metoo": "#MeToo",
         "game_of_thrones": "Game of Thrones (control)", "dating_apps": "Dating apps (control)", "amazon": "Amazon (control)"}
# Hooks: wording from the frozen topic table's 'reason' column (notebook zhiqian_ch3_world_eda.ipynb, cell 36)
# and the caption counts of this contest. Dates of events are those given in that table.
HOOK = {
 635: "Kavanaugh confirmed Oct 6, just before this window; the date-in-armour drawing also invites dating jokes",
 636: "No dated event: Trump is the steady background (18 of 24 topical captions)",
 637: "Roped-off yard prompts border-wall jokes; midterm run-up",
 638: "Midterm eve; drone drawing prompts Amazon jokes (a non-news control)",
 639: "Midterms Nov 6 and recounts: polling-place jokes",
 640: "Post-midterm: 'fake news' and 'alternative facts'",
 641: "Sheep watching TV prompt Fox News jokes",
 642: "Brexit: delayed Commons vote (Dec 10); only 3 captions",
 643: "Brexit again (3 captions); Trump 40",
 644: "Shutdown began Dec 22, yet only 2 shutdown captions this window",
 645: "Shutdown: closed parks and restrooms, wall funding",
 647: "Magician's paper shredder: Mueller, Trump's taxes, ballots, Banksy (image-triggered)",
 648: "Shutdown ends Jan 25; Marie Kondo (Netflix show Jan 1) arrives",
 649: "Marie Kondo: 'does it spark joy?'",
 650: "Polar vortex (cold wave Jan 29-31) one week later",
 651: "Desert-island drawing recalls the Fyre Festival documentaries (Jan 14/18)",
 652: "Mosquito drawing recalls the measles outbreaks: anti-vax jokes",
 653: "Soup tornado: climate change and polar vortex (image-triggered)",
 654: "Debating the Earth: climate change (519 captions, the most of any topic-week)",
 655: "Mueller report (Mar 22) barely shows: 1 caption; topical share lowest (0.27%)",
 657: "After the Mueller report: 10 Mueller captions",
 658: "Game of Thrones final season Apr 14: just 1 caption; dinner-date drawing brings dating-app jokes",
}
UTC_SHIFT = {637, 638, 639, 641, 643, 644, 648}
LONG = {642, 644, 651}

weeks = []
for off, r in per.iterrows():
    counts = tc.loc[off]
    top = counts[counts > 0].sort_values(ascending=False).head(4)
    examples = []
    for _, e in ex[ex.official == off].iterrows():
        ts = e.topics.split(";")
        examples.append(dict(caption=str(e.caption).strip().strip('"').strip(), topics=ts,
                             mean_rating=round(float(e.score), 3), votes=int(e.votes),
                             rank_in_contest=int(e.rank_in_contest), contest_captions=int(r.n_captions),
                             prompted_by_drawing=any((t, off) in pairs for t in ts),
                             control_topic=all(kinds[t] in ("brand", "pop_culture") for t in ts)))
    weeks.append(dict(
        contest=int(off), cartoon_file_id=int(r.cartoon), issue_date=r.issue_date,
        window_start=r.sub_start, window_end=r.submission_end, voting_end=r.voting_end,
        captions=int(r.n_captions), topical=int(r.topical), topical_share=round(float(r.topical_share), 5),
        free=int(r.free), image_triggered=int(r.image), control_only=int(r.control),
        extreme_gap_pp=round(100 * float(r.polar_matched), 3), rating_gap_sd=round(float(r.z), 3),
        top_topics=[dict(topic=t, label=LABEL[t], kind=kinds[t], captions=int(n),
                         prompted_by_drawing=(t, off) in pairs,
                         **({"note": "lexicon slip: 'trip to the Amazon' (the river) tagged as the company; left frozen (reports/ch3_world_report.md Caveats 7)"}
                            if (t, off) == ("amazon", 650) else {})) for t, n in top.items()],
        hook=HOOK[int(off)],
        date_caveat=("window end read in UTC: shifted by one day" if off in UTC_SHIFT else None),
        long_window_probable=bool(off in LONG),
        examples=examples))
weekly = dict(
    meta=dict(
        description="Chapter 3 core: the 22 uniform contests (Oct 2018-Apr 2019), one row per contest in date order.",
        branch=BR,
        sources=["data via src/models/project_analysis.world_flags + polarization_checks.observed_diffs "
                 "(script W/cards/A7_compute.py) -> W/facts/A7_derived/*.csv",
                 "topic table and event dates: notebooks/zhiqian_ch3_world_eda.ipynb cell 36 ('reason')",
                 "UTC caveat: reports/ch3_world_report.md Caveats 6"],
        definitions=dict(
            topical="caption naming one of the 17 news/politics/issue topics of the frozen lexicon (data/lexicon/world_topics_v1.json)",
            window="assumed submission window [end-6 days, end]; end date read in UTC",
            extreme_gap_pp="topical minus plain extreme-vote share at equal rating (20 score bins), this contest, pp",
            rating_gap_sd="topical minus plain mean z-score of rating, this contest (SD units)",
            mean_rating="mean of 1/2/3 votes (1 = not funny, 3 = funny)"),
        totals=dict(captions=int(per.n_captions.sum()), topical=int(per.topical.sum()),
                    image_triggered=int(per.image.sum()), free=int(per.free.sum())),
        note="Examples were chosen by A7 for readability and inoffensiveness, not at random; they are illustrations only."),
    weeks=weeks)
json.dump(weekly, open(W / "assets/data/ch3_weekly.json", "w"), indent=1, ensure_ascii=False)

# ---- split meter
m = mv.mean()
pc = []
for off, r in per.iterrows():
    pc.append(dict(contest=int(off), extreme_gap_pp=round(100 * float(r.polar_matched), 3),
                   topical_captions=int(r.topical),
                   topical=dict(not_funny=round(float(mv.at[off, "sh_not_funny_topical"]), 5),
                                somewhat=round(float(mv.at[off, "sh_somewhat_funny_topical"]), 5),
                                funny=round(float(mv.at[off, "sh_funny_topical"]), 5)),
                   plain_matched=dict(not_funny=round(float(mv.at[off, "sh_not_funny_plain"]), 5),
                                      somewhat=round(float(mv.at[off, "sh_somewhat_funny_plain"]), 5),
                                      funny=round(float(mv.at[off, "sh_funny_plain"]), 5))))
summ = pd.read_csv(CK / "summary.csv")
def row(variant, check, outcome, group):
    q = summ[(summ.variant == variant) & (summ.check == check) & (summ.outcome == outcome) & (summ.group == group)]
    assert len(q) == 1, (variant, check, outcome, group); return q.iloc[0]
main = row("main", "full", "polar_matched", "topical")
assert abs(m["sh_not_funny_topical"] + m["sh_funny_topical"] - m["sh_not_funny_plain"] - m["sh_funny_plain"] - main["mean"]) < 1e-9
split = dict(
    meta=dict(branch=BR, description="Vote mix of topical vs plain captions at equal mean rating (same drawing, same score bin of 20), "
              "averaged with equal weight per contest; 1 = not funny, 2 = somewhat funny, 3 = funny.",
              sources=["W/facts/A7_derived/A7_matched_vote_shares_by_contest.csv (A7_compute.py, repo estimator)",
                       "reports/ch3_checks/summary.csv (main, full, polar_matched, topical)",
                       "notebooks/zhiqian_ch3_world_eda.ipynb cell 76 (unmatched shares)"],
              check="matched extreme-share gap recomputed = %.6f; summary.csv = %.6f" % (
                  m["sh_not_funny_topical"] + m["sh_funny_topical"] - m["sh_not_funny_plain"] - m["sh_funny_plain"], main["mean"]),
              caveat="Association, not cause. Aggregated votes: 'divisive' means fewer lukewarm votes, not two identifiable groups of voters."),
    matched=dict(
        topical=dict(not_funny=round(m["sh_not_funny_topical"], 5), somewhat=round(m["sh_somewhat_funny_topical"], 5), funny=round(m["sh_funny_topical"], 5), mean_rating=round(m["score_topical"], 4)),
        plain=dict(not_funny=round(m["sh_not_funny_plain"], 5), somewhat=round(m["sh_somewhat_funny_plain"], 5), funny=round(m["sh_funny_plain"], 5), mean_rating=round(m["score_plain"], 4)),
        extreme_gap_pp=round(100 * float(main["mean"]), 3), ci95_pp=[round(100 * float(main.low), 3), round(100 * float(main.high), 3)],
        contests_above=int(main.above), contests=int(main.drawings), holm_p=float(main.p)),
    unmatched_raw=dict(note="pooled within contest, averaged over contests; no rating matching",
                       plain=dict(not_funny=0.785, somewhat=0.166, funny=0.049), topical=dict(not_funny=0.789, somewhat=0.153, funny=0.058)),
    by_kind=[dict(kind=k, label=l, extreme_gap_pp=round(100 * float(row("main_by_kind", "full", "polar_matched", k)["mean"]), 2),
                  contests_above=int(row("main_by_kind", "full", "polar_matched", k).above),
                  contests=int(row("main_by_kind", "full", "polar_matched", k).drawings))
             for k, l in [("persistent_politics", "Persistent politics (Trump, Mueller, fake news, taxes)"),
                          ("news_event", "News events (shutdown, Brexit, Kondo...)"),
                          ("persistent_issue", "Persistent issues (climate, #MeToo)")]],
    per_contest=pc)
json.dump(split, open(W / "assets/data/ch3_split.json", "w"), indent=1, ensure_ascii=False)

# ---- checks
pl = pd.read_csv(CK / "placebo/summary.csv"); pp = pd.read_csv(CK / "placebo/paired.csv")
att = pd.read_csv(CK / "attention/summary.csv"); pool = pd.read_csv(CK / "attention/pooled.csv")
def pct(x): return round(100 * float(x), 2)
nm = row("main", "null_model", "polar_matched", "topical"); npl = row("main", "null_planted", "polar_matched", "topical")
sp = row("main", "split", "polar_matched", "topical")
canon = pl[(pl.baseline == "plain'") & (pl.check == "full") & (pl.outcome == "polar_matched") & (pl.group == "canon")].iloc[0]
topp = pl[(pl.baseline == "plain'") & (pl.check == "full") & (pl.outcome == "polar_matched") & (pl.group == "topical")].iloc[0]
tc_ = pp[(pp.outcome == "polar_matched") & (pp.pair == "topical - canon") & (pp.check == "full")].iloc[0]
pn = pool[(pool.scope == "free") & (pool.family == "news events")].iloc[0]
a = att[att.scope == "free"].set_index("topic")
cf = row("main", "full", "polar_matched", "control_free")
z = row("main", "full", "z", "topical")
checks = [
 dict(id="rating", question="Are topical captions rated higher?", result=f"{z['mean']:+.2f} SD (95% CI {z.low:.2f} to {z.high:.2f}); ahead in {int(z.above)}/22", label="no difference",
      verdict="neutral", source="reports/ch3_checks/summary.csv: main,full,z,topical"),
 dict(id="main_gap", question="More extreme votes at equal rating?", result=f"+{pct(main['mean'])} pp (95% CI {pct(main.low)} to {pct(main.high)}); {int(main.above)}/22 contests; Holm p = {main.p:.1e}", label="yes",
      verdict="pass", source="reports/ch3_checks/summary.csv: main,full,polar_matched,topical"),
 dict(id="quadratic", question="Same with a quadratic rating adjustment instead of bins?", result=f"+{pct(row('main','full','polar_adjusted','topical')['mean'])} pp; {int(row('main','full','polar_adjusted','topical').above)}/22", label="holds",
      verdict="pass", source="reports/ch3_checks/summary.csv: main,full,polar_adjusted,topical"),
 dict(id="vote_halves", question="Same votes used twice? (rating from one half, split from the other)", result=f"+{pct(sp['mean'])} pp (replicates {pct(sp.low)} to {pct(sp.high)}); median {int(sp.above)}/22 above (range {int(sp.above_min)}-{int(sp.above_max)})", label="holds",
      verdict="pass", source="reports/ch3_checks/summary.csv: main,split,polar_matched,topical"),
 dict(id="simulated_null", question="Could the method alone produce it?", result=f"no-effect simulations: mean {pct(nm['mean'])} pp (95% {pct(nm.low)} to {pct(nm.high)}); none reaches the observed gap, p = 1/201 = {nm.p:.4f}; a planted +1.4 pp is recovered as +{pct(npl['mean'])} pp", label="not an artefact",
      verdict="pass", source="reports/ch3_checks/summary.csv: main,null_model / null_planted,polar_matched,topical"),
 dict(id="no_dominant", question="Driven by the 3 cartoons with most topical captions (647/653/654)?", result=f"without them +{pct(row('no_dominant','full','polar_matched','topical')['mean'])} pp; {int(row('no_dominant','full','polar_matched','topical').above)}/19", label="holds",
      verdict="pass", source="reports/ch3_checks/summary.csv: no_dominant,full,polar_matched,topical"),
 dict(id="no_trump", question="Driven by Trump captions (least precise topic)?", result=f"without all {964} Trump-tagged captions +{pct(row('no_trump','full','polar_matched','topical')['mean'])} pp; {int(row('no_trump','full','polar_matched','topical').above)}/22", label="holds, smaller",
      verdict="pass", source="reports/ch3_checks/summary.csv: no_trump,full,polar_matched,topical; 964 from reports/ch3_world_report.md"),
 dict(id="strict_lexicon", question="Loose tagging?", result=f"strict word list +{pct(row('strict','full','polar_matched','topical')['mean'])} pp; {int(row('strict','full','polar_matched','topical').above)}/22", label="holds",
      verdict="pass", source="reports/ch3_checks/summary.csv: strict,full,polar_matched,topical"),
 dict(id="length", question="Just longer captions?", result="after also removing a within-contest quadratic in word count: +1.4 pp (0.014), 22/22", label="holds",
      verdict="pass", source="notebooks/zhiqian_ch3_world_eda.ipynb cell 81 output"),
 dict(id="placebo_evergreen", question="Does naming any specific thing (myths, fairy tales, classic films) do it?", result=f"evergreen names +{pct(canon['mean'])} pp (95% CI {pct(canon.low)} to {pct(canon.high)}) vs topical +{pct(topp['mean'])} pp; topical minus evergreen +{pct(tc_['mean'])} pp (CI {pct(tc_.low)} to {pct(tc_.high)}), {int(tc_.above)}/22", label="mostly not: about a sixth",
      verdict="pass", source="reports/ch3_checks/placebo/summary.csv (plain',placebo/topic,full,polar_matched); placebo/paired.csv (topical - canon, full)",
      caveat="The placebo has almost no politics, so it cannot separate 'current' from 'political'."),
 dict(id="controls", question="Non-news controls (Game of Thrones, dating apps, Amazon)?", result=f"+{pct(cf['mean'])} pp; {int(cf.above)}/16", label="small gap",
      verdict="mixed", source="reports/ch3_checks/summary.csv: main,full,polar_matched,control_free"),
 dict(id="attention_family", question="Do news-event captions rise and fall with Wikipedia attention?", result=f"5 testable news events together: mean rho {pn.mean_rho:.2f} vs null 95% point {pn.null_q95:.2f}; p = {pn.p_shift:.3f} (one-sided, uncorrected; about 0.04 after Holm over 3 families; 0.08-0.10 if one topic is left out)", label="weak, fragile",
      verdict="weak", source="reports/ch3_checks/attention/pooled.csv (free, news events); Holm and leave-one-out from reports/ch3_world_report.md Key findings"),
 dict(id="attention_single", question="Does any single topic track its own attention?", result=f"none after Holm (shutdown rho {a.at['shutdown','rho']:.2f}, p {a.at['shutdown','p_shift']:.3f}, Holm {a.at['shutdown','p_shift_holm']:.2f}; Kondo rho {a.at['kondo','rho']:.2f}, p {a.at['kondo','p_shift']:.3f})", label="no",
      verdict="fail", source="reports/ch3_checks/attention/summary.csv (scope free)"),
 dict(id="attention_mismatch", question="Is the match specific to each topic's own timing?", result="other January-peaking series fit about as well: Kondo shares vs Fyre views rho 0.76; shutdown shares vs border-wall views 0.73", label="not specific",
      verdict="warning", source="reports/ch3_checks/attention/summary.md, Mismatch placebo table"),
 dict(id="attention_amazon", question="Does a non-news control pass?", result=f"Amazon rho {a.at['amazon','rho']:.2f}, p {a.at['amazon','p_shift']:.3f}, Holm {a.at['amazon','p_shift_holm']:.3f}, through delivery-themed drawings, not attention", label="yes (warning sign)",
      verdict="warning", source="reports/ch3_checks/attention/summary.csv (amazon, free)"),
]
json.dump(dict(meta=dict(branch=BR, description="Chapter 3 core robustness checks (22 uniform contests). verdict: pass / mixed / weak / fail / warning / neutral.",
                         caveat="All results are associations, not causes; n = 22 contests of one season."), checks=checks),
          open(W / "assets/data/ch3_checks.json", "w"), indent=1, ensure_ascii=False)
for c in checks: print(c["id"], "|", c["result"])
