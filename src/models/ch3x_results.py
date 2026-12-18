"""Chapter 3 extension (2016-2024): compact tables of the saved results, for the notebook.

Every analysis runs as a script and writes to ``reports/ch3_extension/<name>/``:
``ch3x_q1_news`` (follow the news), ``ch3x_q2_rating`` (better rated), ``ch3x_q3_divisive``
(more divisive), ``ch3x_q4_checks`` (robustness) and ``ch3x_q5_time`` (time and the core); the
human check of the lexicon writes ``validation/human/`` (``ch3x_human score``) and, post hoc,
``validation/human_sensitivity/`` (``ch3x_human_sensitivity``); two post hoc checks after verification
(``ch3x_posthoc``) write ``q2_rating/finalists_no_covid_post_hoc.csv`` and ``topics/group_gaps_post_hoc.csv``.
These helpers only read those files and select the rows a reader needs (``claims`` also forms two ratios).
See docs/ch3_extension_design.md and reports/ch3_extension_report.md.
"""

import re
from pathlib import Path

import pandas as pd

ROOT = Path("reports/ch3_extension")
REGIME_NAMES = {"U": "U · uniform", "A1": "A1 · mild adaptive", "A2": "A2 · strong adaptive",
                "A3": "A3 · floor + boosted top"}
EPOCH_NAMES = {"P0": "P0 · 2016 campaign", "P1": "P1 · early Trump", "P2": "P2 · late Trump",
               "P3": "P3 · acute COVID", "P4": "P4 · vaccines, reopening", "P5": "P5 · inflation, Ukraine",
               "P6": "P6 · AI and pop era"}


def _pp(frame, columns=("mean", "low", "high")):
    """Proportions as percentage points, rounded for display."""
    return frame.assign(**{c: (100 * frame[c]).round(2) for c in columns if c in frame})


def figure(name, folder):
    """Path of a saved figure (PNG) of one analysis folder."""
    return ROOT / folder / f"{name}.png"


def contests_overview(root=ROOT):
    """Usable contests per regime and epoch, with their date range."""
    c = pd.read_csv(root / "contests.csv")
    c = c[c["excluded"].isna()]
    out = c.groupby(["regime", "epoch"]).agg(contests=("official", "size"), first=("cartoon", "min"),
                                             last=("cartoon", "max"), captions=("n_captions", "sum"))
    return out.reset_index()


def validation(root=ROOT):
    """LLM validation: pooled precision / recall (any date) and in-window precision."""
    p = pd.read_csv(root / "validation" / "pooled.csv")
    p = p.rename(columns={p.columns[0]: "method"}) if p.columns[0] != "method" else p
    return p.round(3)


def human_validation(root=ROOT):
    """Human check: pooled in-window precision of the news_event topics (headline: adjudicated human
    label; strict / lenient = bounds of the reviewer disagreement; the LLM labels of the same rows;
    tagged-count weighted and unweighted, 95% bootstrap)."""
    p = pd.read_csv(root / "validation" / "human" / "pooled.csv")
    return p[["scope", "labels", "weighting", "precision", "low", "high", "n_topics", "n_rows"]].round(3)


def human_sensitivity(root=ROOT, headline_only=True):
    """POST HOC: Q3 / Q2 topical - plain (pp) without the topics the human check found weak.

    ``headline_only``: keep the baseline and the rows on the adjudicated label (``label_basis``
    adjudicated, or shared with the earlier strict run); False adds the earlier strict-label rows."""
    s = pd.read_csv(root / "validation" / "human_sensitivity" / "sensitivity.csv")
    s = s.rename(columns={"estimate": "mean"})
    if headline_only:
        s = s[s["label_basis"] != "strict (earlier run)"]
    cols = ["variant", "label_basis", "mechanism", "question", "mean", "low", "high", "p", "cartoons"]
    return _pp(s)[cols].round(4).reset_index(drop=True)


def q1_pooled(root=ROOT):
    """Q1 family tests: mean Spearman rho of share vs attention against the rotation null."""
    p = pd.read_csv(root / "q1_news" / "pooled.csv")
    return p[["set", "topics", "n_positive", "mean_rho", "null_q95", "p_shift"]].round(4)


def q2_summary(root=ROOT):
    """Q2 topical: share in the top 10% (topical - plain, pp) overall, by regime, epoch, anchor."""
    s = pd.read_csv(root / "q2_rating" / "summary_top10.csv").query("group == 'topical'")
    return _pp(s)[["split", "level", "cartoons", "mean", "low", "high", "p", "above"]].round(4).reset_index(drop=True)


def q2_finalists(root=ROOT):
    """Q2 secondary: topical finalists vs their share of submissions (615-831)."""
    f = pd.read_csv(root / "q2_rating" / "finalists_test.csv", index_col=0)["value"]
    return f.rename_axis("statistic").to_frame()


def q2_finalists_no_covid(root=ROOT):
    """POST HOC: topical finalists observed vs expected without COVID (all contests and P3-P4 vs the rest)."""
    f = pd.read_csv(root / "q2_rating" / "finalists_no_covid_post_hoc.csv")
    f = f[f["split"].isin(["all", "epoch_block"])]
    cols = ["variant", "mechanism", "level", "contests", "finalists", "topical_finalists", "expected", "p"]
    return f[cols].round({"expected": 2, "p": 4}).reset_index(drop=True)


def q3_summary(root=ROOT, group="topical"):
    """Q3: extreme-vote share difference at equal rating (pp), >= 20 votes, matched bins."""
    s = pd.read_csv(root / "q3_divisive" / "summary.csv")
    s = s[(s["sample"] == "vote20") & (s["estimator"] == "matched") & (s["group"] == group)]
    return _pp(s, ("mean", "low", "high", "re_mean"))[
        ["split", "level", "cartoons", "mean", "low", "high", "p", "above", "re_mean"]].reset_index(drop=True)


def q4_confirmation(root=ROOT):
    """Q4: the five confirmation items of the design."""
    return pd.read_csv(root / "q4_checks" / "confirmation.csv")


def q4_checks(root=ROOT):
    """Q4: one row per check (estimate, interval or p, verdict)."""
    return pd.read_csv(root / "q4_checks" / "checks.csv")


def q5_covid(root=ROOT):
    """Q5: COVID captions vs other topical captions in P3-P4 (Q3 and Q2, pp)."""
    c = pd.read_csv(root / "q5_time" / "covid.csv")
    return _pp(c)[["epochs", "question", "label", "n_group", "cartoons", "mean", "low", "high"]].reset_index(drop=True)


def claims(root=ROOT):
    """What the extension can claim, with the numbers behind each line (read from the CSVs)."""
    q1 = pd.read_csv(root / "q1_news" / "pooled.csv").iloc[0]
    q2 = pd.read_csv(root / "q2_rating" / "confirmation.csv").iloc[0]
    fin = pd.read_csv(root / "q2_rating" / "finalists_test.csv", index_col=0)["value"]
    fnc = pd.read_csv(root / "q2_rating" / "finalists_no_covid_post_hoc.csv")
    fnc = fnc[(fnc["variant"] == "without covid") & (fnc["mechanism"] == "remove") & (fnc["split"] == "all")].iloc[0]
    q3 = q3_summary(root)
    allc, anchor = q3[q3.level == "all"].iloc[0], q3[q3.level == "anchor"].iloc[0]
    v = pd.read_csv(root / "q4_checks" / "variants.csv")

    def var(name, sample):  # one row; (variant, sample) is not unique across groups (e.g. Hessel-only)
        return v[(v["variant"] == name) & (v["sample"] == sample)].iloc[0]

    canon = var("placebo: evergreen names (canon)", "all")
    canon_a = var("placebo: evergreen names (canon)", "anchor")
    base, base_a = var("topical vs plain' (placebo baseline)", "all"), var("topical vs plain' (placebo baseline)", "anchor")
    no_trump = var("without Trump", "all")
    ctrl = q3_summary(root, "control").query("level == 'all'").iloc[0]
    kinds = pd.read_csv(root / "q3_divisive" / "summary.csv")
    kinds = kinds[(kinds["sample"] == "vote20") & (kinds["estimator"] == "matched")]
    pol = kinds[(kinds["group"] == "persistent_politics") & (kinds["split"] == "epoch")]["mean"] * 100
    pol_all = 100 * kinds[(kinds["group"] == "persistent_politics") & (kinds["split"] == "all")]["mean"].iloc[0]
    news = kinds[(kinds["group"] == "news_event") & (kinds["split"] == "epoch")].set_index("level")["mean"] * 100
    news_all = 100 * kinds[(kinds["group"] == "news_event") & (kinds["split"] == "all")]["mean"].iloc[0]
    rep = pd.read_csv(root / "q4_checks" / "replay_summary.csv").set_index("allocator")
    bias = rep.loc[["klucb", "a3"], "bias"] * 100
    t = pd.read_csv(root / "q5_time" / "effects_by_time.csv")
    t = t[(t["question"] == "Q3") & (t["by"] == "epoch")]
    ep = t[(t["group"] == "topical") & ~t["post_hoc"]].set_index("level")["mean"] * 100
    nc = t[(t["group"] == "topical_no_covid") & t["post_hoc"]].set_index("level")["mean"] * 100
    cv = pd.read_csv(root / "q5_time" / "covid.csv")
    other = cv[(cv["question"] == "Q3") & cv["label"].str.startswith("other topical")].set_index("epochs")["mean"] * 100
    cov_q2 = cv[(cv["question"] == "Q2") & (cv["epochs"] == "P3-P4") & (cv["label"] == "COVID vs other topical")]
    hp = pd.read_csv(root / "validation" / "human" / "pooled.csv")
    hp = hp[hp["scope"] == "all news_event topics"].set_index(["labels", "weighting"])
    h_u, h_w = hp.loc[("human adjudicated", "unweighted")], hp.loc[("human adjudicated", "weighted")]
    s_u, s_w = hp.loc[("human strict", "unweighted")], hp.loc[("human strict", "weighted")]
    l_u, l_w = hp.loc[("human lenient", "unweighted")], hp.loc[("human lenient", "weighted")]
    llm_u, llm_w = hp.loc[("LLM (same rows)", "unweighted")], hp.loc[("LLM (same rows)", "weighted")]
    n_checked = int(h_u["n_topics"])
    ag = pd.read_csv(root / "validation" / "human" / "agreement.csv")
    kappa = ag[(ag["scope"] == "all news_event topics") & (ag["comparison"] == "reviewer 1 vs reviewer 2")
               & (ag["measure"] == "full label")]["kappa"].iloc[0]
    gaps = pd.read_csv(root / "topics" / "group_gaps_post_hoc.csv")
    no_inwin = gaps.loc[gaps["section"] == "news_event topic with zero in-window matches", "item"]
    hs = pd.read_csv(root / "validation" / "human_sensitivity" / "sensitivity.csv")
    q2_cov = hs[hs["variant"].str.startswith("(c) part: covid only") & (hs["mechanism"] == "remove")
                & (hs["question"] == "Q2 top 10%")].iloc[0]
    q3_var = hs[hs["label_basis"].isin(["adjudicated", "adjudicated and strict"])
                & (hs["question"] == "Q3 all cartoons")]  # headline (adjudicated) variants
    rows = [
        ("Topical captions follow Wikipedia attention (family of 48 topics)",
         f"mean rho {q1.mean_rho:.3f} vs null 95% {q1.null_q95:.3f} (p = {q1.p_shift:.4f}, near its resolution floor); "
         "no single topic after Holm"),
        ("They are not rated higher",
         f"top-10% share {100 * q2['mean']:+.2f} pp [{100 * q2['low']:+.2f}, {100 * q2['high']:+.2f}]; "
         f"the significantly lower share depends on COVID composition (post hoc, without covid: {100 * q2_cov['estimate']:+.2f} pp "
         f"[{100 * q2_cov['low']:+.2f}, {100 * q2_cov['high']:+.2f}]; COVID vs other topical in P3-P4 "
         f"{100 * cov_q2['mean'].iloc[0]:+.2f} pp); {int(fin['topical_finalists'])} topical finalists vs "
         f"{fin['expected_topical']:.1f} expected (p = {fin['p']:.4f}), without covid (post hoc) "
         f"{int(fnc['topical_finalists'])} vs {fnc['expected']:.1f} (p = {fnc['p']:.4f})"),
        ("They are more divisive at equal rating, mostly through political references",
         f"{allc['mean']:+.2f} pp [{allc['low']:+.2f}, {allc['high']:+.2f}], {int(allc.above)}/{int(allc.cartoons)} cartoons "
         f"above 0; uniform anchor {anchor['mean']:+.2f} pp; persistent politics {pol_all:+.2f} pp "
         f"({pol.min():+.2f} to {pol.max():+.2f} in every epoch), news events {news_all:+.2f} pp "
         f"({news[['P3', 'P4', 'P5', 'P6']].min():+.2f} to {news[['P3', 'P4', 'P5', 'P6']].max():+.2f} in P3-P6); "
         f"without Trump captions {100 * no_trump['mean']:+.2f} pp"),
        ("...and it passes all five pre-specified checks, with limits",
         f"group-prior null rejects in every regime; real-label replay bias {bias.min():+.2f} / {bias.max():+.2f} pp; "
         "the label-permutation replay (criterion 4) checks t-test calibration only; split votes read for the sign only; "
         f"human-check variants (post hoc) {100 * q3_var['estimate'].min():+.2f} to {100 * q3_var['estimate'].max():+.2f} pp"),
        ("Human check: in-window matches of news_event topics are mostly right",
         f"adjudicated precision {h_u['precision']:.3f} [{h_u['low']:.3f}, {h_u['high']:.3f}] unweighted, "
         f"{h_w['precision']:.3f} [{h_w['low']:.3f}, {h_w['high']:.3f}] weighted (reviewer bounds "
         f"{s_u['precision']:.3f}-{l_u['precision']:.3f} / {s_w['precision']:.3f}-{l_w['precision']:.3f}; LLM on the "
         f"same rows {llm_u['precision']:.3f} / {llm_w['precision']:.3f}); reviewer kappa {kappa:.3f}; "
         f"{n_checked} of {n_checked + len(no_inwin)} news_event topics checked (no in-window match: {', '.join(no_inwin)}); "
         "persistent politics, the other persistent and control topics, and recall: LLM labels only"),
        ("Placebo: partial (any specific name is a little more divisive)",
         f"evergreen canon names {100 * canon['mean']:+.2f} pp ({100 * canon_a['mean']:+.2f} on the anchor); control topics "
         f"{ctrl['mean']:+.2f} pp; current events about {base_a['mean'] / canon_a['mean']:.0f}x the canon gap on the anchor and "
         f"{base['mean'] / canon['mean']:.1f}x overall (post hoc paired contrast); core grid applied post hoc"),
        ("Smaller after 2020: in 2020 (P3) explained by COVID composition; from 2021 (A3) a smaller decline remains without "
         "COVID (post hoc series; regime and era confounded, descriptive)",
         f"P0-P2 {ep[['P0', 'P1', 'P2']].min():+.2f} to {ep[['P0', 'P1', 'P2']].max():+.2f} pp; "
         f"P3-P6 {ep[['P3', 'P4', 'P5', 'P6']].min():+.2f} to {ep[['P3', 'P4', 'P5', 'P6']].max():+.2f} pp; "
         f"without COVID P3 {other['P3']:+.2f}, P4 {other['P4']:+.2f} pp (planned COVID rows), "
         f"P5 {nc['P5']:+.2f}, P6 {nc['P6']:+.2f} pp (post hoc series)"),
    ]
    return pd.DataFrame(rows, columns=["claim", "evidence"])


DIVISIVE_ROWS = [  # (section, label, file, selection); topical (or listed) group minus plain, all contests unless noted
    ("Scope", "All contests", "summary", dict(split="all", level="all", group="topical")),
    ("Scope", "Uniform anchor (635–659 + 540)", "summary", dict(split="subset", level="anchor", group="topical")),
    ("Voting regime", "U · uniform", "summary", dict(split="regime", level="U", group="topical")),
    ("Voting regime", "A1 · mild adaptive", "summary", dict(split="regime", level="A1", group="topical")),
    ("Voting regime", "A2 · strong adaptive", "summary", dict(split="regime", level="A2", group="topical")),
    ("Voting regime", "A3 · floor + boosted top", "summary", dict(split="regime", level="A3", group="topical")),
    ("Kind of topic", "Persistent politics", "summary", dict(split="all", level="all", group="persistent_politics")),
    ("Kind of topic", "Dated news events", "summary", dict(split="all", level="all", group="news_event")),
    ("Kind of topic", "Persistent issues", "summary", dict(split="all", level="all", group="persistent_issue")),
    ("Not news", "Control topics (films, brands, stars)", "summary", dict(split="all", level="all", group="control")),
    ("Not news", "Evergreen names (placebo)", "variants", dict(variant="placebo: evergreen names (canon)", sample="all")),
    ("Leaving out", "Without Trump captions", "variants", dict(variant="without Trump", sample="all")),
    ("Leaving out", "Without COVID captions", "variants", dict(variant="without COVID", sample="all")),
]

CHECK_LABELS = {  # the design's five confirmation items, in plain words
    "1": "The gap is positive over all contests",
    "2": "The gap is positive on the uniform anchor",
    "3": "Simulated votes with no extra divisiveness give no gap, overall and in every regime",
    "4": "Replaying votes through adaptive allocators creates no excess of false positives",
    "5": "Rating and split from separate vote halves keep the sign",
}


def divisive_table(root=ROOT):
    """Q3: extreme-vote share at equal rating, group minus plain (pp), by sample, regime, kind and variant.

    Rows: ``DIVISIVE_ROWS``. ``summary`` rows use captions with >= 20 votes and matched rating bins (the
    primary estimator); ``variants`` rows come from the Q4 variants file. Drawings above zero are counted
    where the file records them.
    """
    summary = pd.read_csv(root / "q3_divisive" / "summary.csv")
    summary = summary[(summary["sample"] == "vote20") & (summary["estimator"] == "matched")]
    files = {"summary": summary, "variants": pd.read_csv(root / "q4_checks" / "variants.csv")}
    rows = []
    for section, label, name, selection in DIVISIVE_ROWS:
        frame = files[name]
        match = frame[pd.concat([frame[k].eq(v) for k, v in selection.items()], axis=1).all(axis=1)]
        assert len(match) == 1, (label, len(match))
        row = match.iloc[0]
        above = f"{int(row['above'])}/{int(row['cartoons'])}" if "above" in row and pd.notna(row.get("above")) else ""
        rows.append({"Section": section, "Comparison": label, "Gap (pp)": 100 * row["mean"], "Low": 100 * row["low"],
                     "High": 100 * row["high"], "Contests": int(row["cartoons"]), "Contests above zero": above})
    return pd.DataFrame(rows).set_index(["Section", "Comparison"])


def _check_result(item, value):
    """One planned check's saved result string, rewritten with readable labels and the same numbers."""
    numbers = re.findall(r"[-+]?\d*\.?\d+(?:e-?\d+)?", value)
    if item == "1":
        gap, p = numbers[:2]
        return f"{gap} pp; p = {float(p):.1e} (contests treated as independent)"
    if item == "2":
        gap, n = numbers[:2]
        return f"{gap} pp ({n} contests)"
    if item == "3":
        ps = re.findall(r"p = ([\d.]+)", value)
        return f"p = {max(map(float, ps)):.3f} overall and in each regime, the smallest possible with 200 simulations"
    if item == "4":
        rates = re.findall(r": ([\d.]+)%", value)
        excess = re.findall(r"excess p = ([\d.]+)", value)
        return (f"False positives {rates[0]}% (A2-like) and {rates[1]}% (A3-like) against 5% expected; "
                f"no excess (p = {excess[0]}, {excess[1]})")
    if item == "5":
        gap, share = numbers[:2]
        return f"{gap} pp; positive in {share}% of random splits"
    return value


def checks_table(root=ROOT):
    """The design's five confirmation items in plain words, with the result and whether each is met."""
    c = q4_confirmation(root)
    number = c["item"].str.extract(r"^(\d)")[0]
    return pd.DataFrame({"Planned check (fixed before the results)": number.map(CHECK_LABELS),
                         "Result": [_check_result(n, v) for n, v in zip(number, c["value"])],
                         "Met": c["met"].map({True: "Yes", False: "No"})}).set_index("Planned check (fixed before the results)")


def epoch_table(root=ROOT):
    """Q5 by news period: vote regimes, topical and COVID shares, and the extreme-vote gap with and without COVID (pp)."""
    t = pd.read_csv(root / "q5_time" / "effects_by_time.csv")
    t = t[t.question.eq("Q3") & t.by.eq("epoch") & t.level.ne("all")].set_index(["group", "level"])
    mix = pd.read_csv(root / "q5_time" / "composition_by_epoch.csv").set_index("epoch")
    regimes = (contests_overview(root).groupby("epoch")["regime"]
               .agg(lambda r: " + ".join(sorted(set(r)))))
    out = pd.DataFrame({
        "Regimes": regimes,
        "Contests": t.loc["topical", "cartoons"].astype(int),
        "Topical share (%)": 100 * mix["topical"],
        "COVID share of topical (%)": 100 * mix["covid"] / mix["topical"],
        "Gap, all topical (pp)": 100 * t.loc["topical", "mean"],
        "Gap, without COVID (pp)": 100 * t.loc["topical_no_covid", "mean"],
    }).loc[list(EPOCH_NAMES)]
    out.index = out.index.map(EPOCH_NAMES).rename("News period")
    return out


def contest_table(root=ROOT):
    """One row per contest of the archive: number, voting regime, news period, exposure Gini, exclusion."""
    c = pd.read_csv(root / "contests.csv")
    return c[["cartoon", "regime", "epoch", "gini", "excluded", "submission_end"]].sort_values("cartoon")


def exposure_comparison(audit, contests):
    """Match retained course exports to the archive by drawing, including flagged contests."""
    course = audit.loc[audit.kept, ["cartoon", "gini"]].set_index("cartoon")
    archive = contests.set_index("cartoon").gini.rename("gini_archive")
    shared = course.join(archive, validate="one_to_one")
    if shared.isna().any().any():
        raise ValueError("Missing exposure data for a retained course drawing.")
    return shared


def human_check_table(root=ROOT):
    """Precision of the dated news-event topics, human reviewers against the LLM labels of the same captions."""
    p = human_validation(root).query("scope == 'all news_event topics'")
    p = p[p["labels"].isin(["human adjudicated", "LLM (same rows)"]) & p["weighting"].isin(["unweighted", "weighted"])]
    cell = p.apply(lambda r: f"{r.precision:.2f} ({r.low:.2f}–{r.high:.2f})", axis=1)
    table = (p.assign(cell=cell).pivot(index="labels", columns="weighting", values="cell")
             .loc[["human adjudicated", "LLM (same rows)"], ["unweighted", "weighted"]])
    table.index = ["Human reviewers (adjudicated)", "LLM labels of the same captions"]
    table.columns = ["Each checked caption counts once", "Weighted by topic size"]
    return table.rename_axis(f"Precision (95% interval), {int(p.n_rows.max())} captions, {int(p.n_topics.max())} topics")


# Tidy inputs for the notebook figures (src/utils/project_plots.py); differences in percentage points.

def lag_profile(root=ROOT):
    """Mean Spearman rho over topics, with its standard error, when attention is shifted by k weeks."""
    lag = pd.read_csv(root / "q1_news" / "lag_profile.csv")
    out = lag.groupby(["family", "lag_weeks"]).rho.agg(["mean", "std", "count"]).reset_index()
    return out.assign(se=out["std"] / out["count"] ** .5)


def finalist_counts(root=ROOT):
    """Topical finalists observed and expected under random draws, for all topics and without COVID."""
    allf = q2_finalists(root)["value"]
    no_covid = q2_finalists_no_covid(root).query(
        "variant == 'without covid' and mechanism == 'remove' and level == 'all'").iloc[0]
    return pd.DataFrame({"observed": [allf.topical_finalists, no_covid.topical_finalists],
                         "expected": [allf.expected_topical, no_covid.expected], "p": [allf.p, no_covid.p]},
                        index=["All topics", "Without COVID"])


def divisive_rows(root=ROOT):
    """Extreme-vote gap (pp), topical minus plain: one row per group of contests, and one dot per contest.

    Groups: all contests, the uniform anchor, each voting regime and each news period.
    """
    t = pd.read_csv(root / "q5_time" / "effects_by_time.csv").query("question == 'Q3' and group == 'topical'")
    dots = pd.read_csv(root / "q3_divisive" / "per_cartoon.csv").query(
        "sample == 'vote20' and estimator == 'matched' and group == 'topical'")
    anchor = divisive_table(root).loc[("Scope", "Uniform anchor (635–659 + 540)")]
    rows = [("Scope", "All contests", t.query("by == 'epoch' and level == 'all'").iloc[0], dots),
            ("Scope", "Uniform anchor", None, dots[dots.anchor])]
    for level, name in REGIME_NAMES.items():
        rows.append(("Voting regime", name, t.query("by == 'regime' and level == @level").iloc[0], dots[dots.regime == level]))
    for level, name in EPOCH_NAMES.items():
        rows.append(("News period", name, t.query("by == 'epoch' and level == @level").iloc[0], dots[dots.epoch == level]))
    summary, points = [], []
    for section, label, row, d in rows:
        if row is None:
            mean, low, high, n = anchor["Gap (pp)"], anchor["Low"], anchor["High"], anchor["Contests"]
        else:
            mean, low, high, n = 100 * row["mean"], 100 * row["low"], 100 * row["high"], row["cartoons"]
        summary.append(dict(section=section, label=label, mean=mean, low=low, high=high, contests=int(n)))
        points.append(pd.DataFrame({"label": label, "diff": 100 * d["diff"].to_numpy()}))
    return pd.DataFrame(summary), pd.concat(points, ignore_index=True)


def period_gaps(root=ROOT):
    """Extreme-vote gap (pp) per news period, all topical captions and without COVID (planned in P3–P4, post hoc elsewhere)."""
    t = pd.read_csv(root / "q5_time" / "effects_by_time.csv").query(
        "question == 'Q3' and by == 'epoch' and level != 'all' and group in ['topical', 'topical_no_covid']")
    t = t.assign(**{c: 100 * t[c] for c in ["mean", "low", "high"]})
    return t[["group", "level", "mean", "low", "high", "cartoons"]].reset_index(drop=True)
