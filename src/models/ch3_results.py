"""Chapter 3: compact tables of the saved check results, for display in notebooks.

The checks themselves run as scripts (minutes each) and write to ``reports/ch3_checks/``:
``src/scripts/ch3_polarization_checks.py`` (main checks, variants, by kind),
``src/scripts/ch3_attention_test.py`` (RQ6, ``attention/``) and
``src/scripts/ch3_placebo_check.py`` (placebo proper nouns, ``placebo/``). These helpers only read
those files and select the rows a reader needs; they compute nothing new.
"""

from pathlib import Path

import pandas as pd

CHECKS = Path("reports/ch3_checks")
CHECK_LABELS = {"full": "Full data", "split": "Split vote halves", "same_half": "Same half (reference)",
                "null_model": "Simulated null", "null_planted": "Null + planted +0.014"}
VARIANT_LABELS = {"main": "All 22 cartoons", "no_dominant": "Without #647/#653/#654",
                  "no_trump": "Without `trump`", "strict": "Strict lexicon"}
PLACEBO_LABELS = {"topical": "Topical", "free": "Topical, free", "control_free": "Controls, free",
                  "canon": "Placebo: canon", "canon_free": "Placebo: canon, free", "auto": "Placebo: automatic",
                  "auto_free": "Placebo: automatic, free"}


def _pp(frame, columns=("mean", "low", "high")):
    """Differences in percentage points, rounded for display."""
    return frame.assign(**{c: (100 * frame[c]).round(2) for c in columns})


def polarization_overview(outcome="polar_matched", root=CHECKS):
    """Topical minus plain extreme-vote share (pp) per variant and check: mean, interval, drawings above, p."""
    s = pd.read_csv(Path(root) / "summary.csv")
    rows = s[(s.group == "topical") & (s.outcome == outcome) & s.variant.isin(list(VARIANT_LABELS))
             & s.check.isin(["full", "split", "null_model", "null_planted"])]
    rows = _pp(rows).assign(variant=rows.variant.map(VARIANT_LABELS), check=rows.check.map(CHECK_LABELS))
    return rows[["variant", "check", "drawings", "mean", "low", "high", "above", "p"]].reset_index(drop=True)


def groups_overview(root=CHECKS):
    """Main variant, full data: every group against plain, rating (z) and extreme-vote share (pp)."""
    s = pd.read_csv(Path(root) / "summary.csv").query("variant == 'main' and check == 'full'")
    z = s[s.outcome == "z"].set_index("group")
    polar = _pp(s[s.outcome == "polar_matched"]).set_index("group")
    return pd.DataFrame({"drawings": polar.drawings, "z gap": z["mean"].round(3), "z above": z.above,
                         "z p (Holm)": z.p, "extreme-vote gap (pp)": polar["mean"], "extreme above": polar.above,
                         "extreme p (Holm)": polar.p})


def by_kind_overview(root=CHECKS):
    """Extreme-vote gap (pp) per topical kind: full data, split halves and simulated null (Holm across kinds)."""
    s = pd.read_csv(Path(root) / "summary.csv").query("variant == 'main_by_kind' and outcome == 'polar_matched'")
    s = _pp(s[s.check.isin(["full", "split", "null_model"])])
    out = s.pivot_table(index="group", columns="check", values=["mean", "above", "p"], aggfunc="first")
    out.columns = [f"{CHECK_LABELS[c]}: {v}" for v, c in out.columns]
    keep = [c for c in ["Full data: mean", "Full data: above", "Full data: p", "Split vote halves: mean",
                        "Split vote halves: above", "Simulated null: mean", "Simulated null: p"] if c in out]
    return out[keep]


def attention_overview(scope="free", root=CHECKS / "attention"):
    """RQ6 per testable topic: Spearman rho of share vs views, rotation-null p (raw and Holm), IAAFT p, lags."""
    t = pd.read_csv(Path(root) / "summary.csv").query("scope == @scope and testable")
    cols = ["topic", "kind", "captions", "rho", "p_shift", "p_shift_holm", "p_iaaft", "lag_-1", "lag_+0", "lag_+1"]
    return t[cols].sort_values(["kind", "rho"], ascending=[True, False]).round(3).reset_index(drop=True)


def attention_pooled(root=CHECKS / "attention"):
    """RQ6 pooled rotation tests: mean rho of a family under one common shift of all its view series."""
    cols = ["scope", "family", "topics", "mean_rho", "null_q95", "p_shift"]
    return pd.read_csv(Path(root) / "pooled.csv")[cols].round(3)


def placebo_overview(outcome="polar_matched", root=CHECKS / "placebo"):
    """Gap against plain' (pp, full data) for topical, controls and placebo groups, plus paired differences."""
    s = pd.read_csv(Path(root) / "summary.csv")
    s = s[(s.baseline == "plain'") & (s.check == "full") & (s.outcome == outcome) & s.group.isin(list(PLACEBO_LABELS))]
    groups = _pp(s).assign(group=s.group.map(PLACEBO_LABELS))[["group", "drawings", "mean", "low", "high", "above",
                                                               "p"]]
    p = pd.read_csv(Path(root) / "paired.csv")
    p = p[(p.outcome == outcome) & p.check.isin(["full", "split"])
          & p.pair.isin(["topical - canon", "topical - auto", "free - canon_free", "canon - control_free"])]
    paired = _pp(p)[["pair", "check", "mean", "low", "high", "above", "p_wilcoxon"]]
    return groups.reset_index(drop=True), paired.reset_index(drop=True)


ROBUSTNESS_ROWS = [  # (section, label, file, selection): topical (or listed) group minus plain, extreme-vote share
    ("Same votes, other checks", "All 22 drawings", "summary", dict(variant="main", check="full", group="topical")),
    ("Same votes, other checks", "Rating and split from separate vote halves", "summary",
     dict(variant="main", check="split", group="topical")),
    ("Same votes, other checks", "Simulated votes with no topical effect", "summary",
     dict(variant="main", check="null_model", group="topical")),
    ("Other samples", "Without the three drawings richest in topical captions", "summary",
     dict(variant="no_dominant", check="full", group="topical")),
    ("Other samples", "Without Trump captions", "summary", dict(variant="no_trump", check="full", group="topical")),
    ("Other samples", "Stricter lexicon", "summary", dict(variant="strict", check="full", group="topical")),
    ("By kind of topic", "Persistent politics", "summary",
     dict(variant="main_by_kind", check="full", group="persistent_politics")),
    ("By kind of topic", "Dated news events", "summary", dict(variant="main_by_kind", check="full", group="news_event")),
    ("By kind of topic", "Persistent issues", "summary", dict(variant="main_by_kind", check="full", group="persistent_issue")),
    ("Placebo", "Topical captions", "placebo", dict(baseline="plain'", check="full", group="topical")),
    ("Placebo", "Evergreen names (myths, fairy tales, classics)", "placebo",
     dict(baseline="plain'", check="full", group="canon")),
]


def robustness_table(outcome="polar_matched", root=CHECKS):
    """One row per check of the core extreme-vote gap: group minus plain captions in percentage points.

    Reads ``summary.csv`` (main checks, variants, kinds) and ``placebo/summary.csv``; placebo rows use the
    placebo baseline (plain captions without evergreen names). For the simulated null the row shows the
    mean gap over simulations. ``Drawings above zero`` counts drawings with a positive gap.
    """
    files = {"summary": pd.read_csv(Path(root) / "summary.csv"),
             "placebo": pd.read_csv(Path(root) / "placebo" / "summary.csv")}
    rows = []
    for section, label, name, selection in ROBUSTNESS_ROWS:
        frame = files[name]
        match = frame[(frame.outcome == outcome)
                      & pd.concat([frame[k].eq(v) for k, v in selection.items()], axis=1).all(axis=1)]
        assert len(match) == 1, (label, len(match))
        row = match.iloc[0]
        rows.append({"Check": section, "Comparison": label, "Gap (pp)": 100 * row["mean"],
                     "Low": 100 * row["low"], "High": 100 * row["high"],
                     "Drawings above zero": f"{int(row.above)}/{int(row.drawings)}"})
    return pd.DataFrame(rows).set_index(["Check", "Comparison"])


def reliability_table(validation):
    """The lexicon against the blind human labels: precision and recall with their 95% intervals.

    ``validation`` is ``project_analysis.lexicon_validation``. Recall gets two intervals: the bootstrap
    one holds if the large untagged group truly has no misses, the Jeffreys one allows a small miss rate.
    """
    intervals = validation.attrs["intervals"]
    span = lambda row, name: f"{row[f'{name}_low']:.2f}–{row[f'{name}_high']:.2f}"
    rows = {}
    for scope in ["All topics", "Topical only"]:
        boot, jeff = intervals.loc[(scope, "bootstrap")], intervals.loc[(scope, "jeffreys")]
        rows[("Frozen lexicon", scope)] = {
            "Precision": boot.precision, "Precision 95%": span(boot, "precision"), "Recall": boot.recall,
            "Recall 95%, no hidden misses": span(boot, "recall"), "Recall 95%, allowing misses": span(jeff, "recall")}
    before = validation.loc[("Human labels", "Before fixes")]
    rows[("Before rule fixes", "All topics")] = {"Precision": before.Precision, "Recall": before.Recall}
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis(["Lexicon", "Topics"]).fillna("")
