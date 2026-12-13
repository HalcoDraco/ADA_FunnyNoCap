"""Chapter 3 extension (2016-2024): compact tables of the saved results, for the notebook.

Every analysis runs as a script and writes to ``reports/ch3_extension/<name>/``:
``ch3x_q1_news`` (follow the news), ``ch3x_q2_rating`` (better rated), ``ch3x_q3_divisive``
(more divisive), ``ch3x_q4_checks`` (robustness) and ``ch3x_q5_time`` (time and the core).
These helpers only read those files and select the rows a reader needs; they compute nothing.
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
    q3 = q3_summary(root)
    allc, anchor = q3[q3.level == "all"].iloc[0], q3[q3.level == "anchor"].iloc[0]
    v = pd.read_csv(root / "q4_checks" / "variants.csv")
    canon = v[(v["group"] == "canon") & (v["sample"] == "all")].iloc[0]
    ctrl = q3_summary(root, "control").query("level == 'all'").iloc[0]
    t = pd.read_csv(root / "q5_time" / "effects_by_time.csv")
    t = t[(t["question"] == "Q3") & (t["group"] == "topical") & (t["by"] == "epoch") & ~t["post_hoc"]]
    ep = t.set_index("level")["mean"] * 100
    cv = pd.read_csv(root / "q5_time" / "covid.csv")
    p3 = cv[(cv["question"] == "Q3") & (cv["epochs"] == "P3") & cv["label"].str.startswith("other topical")]
    p3_free = 100 * p3["mean"].iloc[0]
    rows = [
        ("Topical captions follow Wikipedia attention (family of 48 topics)",
         f"mean rho {q1.mean_rho:.3f} vs null 95% {q1.null_q95:.3f}, p = {q1.p_shift:.4f}; no single topic after Holm"),
        ("They are not rated higher",
         f"top-10% share {100 * q2['mean']:+.2f} pp [{100 * q2['low']:+.2f}, {100 * q2['high']:+.2f}]; "
         f"{int(fin['topical_finalists'])} topical finalists vs {fin['expected_topical']:.1f} expected (p = {fin['p']:.4f})"),
        ("They are more divisive at equal rating",
         f"{allc['mean']:+.2f} pp [{allc['low']:+.2f}, {allc['high']:+.2f}] over {int(allc.cartoons)} cartoons; "
         f"uniform anchor {anchor['mean']:+.2f} pp"),
        ("…and it survives every pre-registered check", "group-prior null, replay of adaptive voting, split votes, variants"),
        ("Part of it is a 'named reference' effect",
         f"evergreen canon names {100 * canon['mean']:+.2f} pp; control topics {ctrl['mean']:+.2f} pp"),
        ("Smaller after 2020, largely COVID composition",
         f"P0-P2 {ep[['P0', 'P1', 'P2']].min():+.2f} to {ep[['P0', 'P1', 'P2']].max():+.2f} pp; "
         f"P3-P6 {ep[['P3', 'P4', 'P5', 'P6']].min():+.2f} to {ep[['P3', 'P4', 'P5', 'P6']].max():+.2f} pp; "
         f"P3 without COVID {p3_free:+.2f} pp"),
    ]
    return pd.DataFrame(rows, columns=["claim", "evidence"])
