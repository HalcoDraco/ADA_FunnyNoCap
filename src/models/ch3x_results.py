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


def topic_sets(root=ROOT):
    """Frozen topics per set, kind and source (``topics/topic_selection.csv``)."""
    s = pd.read_csv(root / "topics" / "topic_selection.csv")
    return s[s["set"] != "dropped"].pivot_table(index=["set", "kind"], columns="source", values="topic",
                                                aggfunc="count", fill_value=0)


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


def q1_topics(root=ROOT, n=12):
    """Q1 per confirmatory topical topic (all contests): rho, rotation p, IAAFT p, both after Holm."""
    t = pd.read_csv(root / "q1_news" / "topic_tests.csv")
    t = t[(t["scope"] == "all") & t["testable"] & (t["family"] == "topical confirmatory")]
    cols = ["topic", "kind", "n_contests", "n_captions", "rho", "p_shift", "p_shift_holm", "p_iaaft_holm"]
    return t.sort_values("rho", ascending=False)[cols].head(n).round(3).reset_index(drop=True)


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


def q4_variants(root=ROOT):
    """Q4: topical - plain (pp) under each variant, all cartoons and anchor."""
    v = pd.read_csv(root / "q4_checks" / "variants.csv")
    v = v[v["group"].isin(["topical", "canon", "control"])]
    return _pp(v)[["variant", "sample", "group", "cartoons", "mean", "low", "high", "p"]].reset_index(drop=True)


def q5_core(root=ROOT):
    """Q5: the core +1.39 pp reproduced with the extension code and lexicon (pp)."""
    c = pd.read_csv(root / "q5_time" / "core_reproduction.csv")
    return _pp(c)[["label", "sample", "cartoons", "mean", "low", "high", "above"]]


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
