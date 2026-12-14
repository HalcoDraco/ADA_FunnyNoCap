"""Human check of the extension lexicon (docs/ch3_extension_design.md, change log "Human check").

Steps:
  python -m src.scripts.ch3x_human import <workbook.xlsx>
      reads the reviewed workbook (sheet `muestra`: the 437 `inwin:<topic>` rows, pre-filled with
      the LLM label and corrected by two reviewers) and writes the normalised human labels into
      the empty columns of data/lexicon/validation_ext_sample.csv:
        label_check_1, label_check_2  reviewer labels (sorted topic set, "none" if empty)
        label_check                   agreed label; for the reviewer disagreements, the team's
                                      adjudicated label from sheet NO_COINCIDEN (if present),
                                      otherwise empty
      Rows outside the inwin strata stay empty. The workbook itself stays outside the repo.
  python -m src.scripts.ch3x_human score
      scores the imported labels with the pre-registered rules (row correct iff its stratum
      topic is in the human label; headline = adjudicated label `label_check`, strict / lenient
      reviewer bounds (change log "Human check, adjudication"); tagged-count weighted and
      unweighted pooled in-window precision with a stratified bootstrap interval; the LLM labels
      of the same rows; Cohen's kappa) plus the share of topical captions whose topics were
      human-checked -> reports/ch3_extension/validation/human/
         per_topic.csv, pooled.csv, agreement.csv, rejected.csv, coverage.csv, summary.md
"""

import argparse
import os

import numpy as np
import pandas as pd

from src.models import ch3x_groups
from src.models import ch3x_human as hm
from src.models.ch3x_effects import CAPTIONS, MIN_VOTES
from src.models.polarization_checks import COUNTS
from src.models.project_analysis import TOPICAL_KINDS
from src.scripts.ch3x_validation import OUT, SAMPLE, _norm

HUMAN_OUT = os.path.join(OUT, "human")
IN_WINDOW = os.path.join(ch3x_groups.CACHE, "in_window_default.pkl")
LABELS = {"human adjudicated": "adjudicated", "human strict": "strict", "human lenient": "lenient",
          "LLM (same rows)": "llm"}  # first = headline
ADJ_SHEET = "NO_COINCIDEN"  # team adjudication of the reviewer disagreements
SENSITIVE = "covid"  # largest in-window stratum: weight sensitivity shown without it (post hoc)


def _clean(v):
    return "" if pd.isna(v) or str(v).strip() == "" else _norm(v)


def import_workbook(path):
    m = pd.read_excel(path, sheet_name="muestra")
    s = pd.read_csv(SAMPLE, keep_default_na=False)
    inwin = s["stratum"].str.startswith("inwin:")
    assert set(m["sample_id"]) == set(s.loc[inwin, "sample_id"]), "workbook rows != inwin strata"
    m = m.set_index("sample_id")
    # the workbook must carry the same LLM label as the repo sample
    llm = s.loc[inwin].set_index("sample_id")["label"]
    assert (m.loc[llm.index, "label"].map(_clean) == llm.map(_norm)).all(), "LLM labels differ"
    for c in ["label_check_1", "label_check_2"]:
        assert m[c].notna().all(), f"{c} has empty cells"
    c1, c2 = m["label_check_1"].map(_clean), m["label_check_2"].map(_clean)
    llm = llm.map(_norm).reindex(c1.index)
    final = m["label_final"].map(_clean)
    agreed = c1 == c2
    assert (final[agreed] == c1[agreed]).all(), "label_final differs from an agreed label"
    # adjudicated labels for the reviewer disagreements, written by the team in sheet NO_COINCIDEN
    xl = pd.ExcelFile(path)
    if ADJ_SHEET in xl.sheet_names:
        adj = pd.read_excel(path, sheet_name=ADJ_SHEET).set_index("sample_id")
        col = [c for c in adj.columns if str(c).startswith("label_final")][0]
        assert set(adj.index) == set(c1.index[~agreed]), "NO_COINCIDEN rows != reviewer disagreements"
        adj = adj[col].map(_clean)
        assert (adj != "").all(), "NO_COINCIDEN has empty final labels"
        final.loc[adj.index] = adj
    for c in ["label_check_1", "label_check_2", "label_check"]:
        s[c] = s[c].astype(str).replace("nan", "")
    ids = s.loc[inwin, "sample_id"]
    s.loc[inwin, "label_check_1"] = ids.map(c1).to_numpy()
    s.loc[inwin, "label_check_2"] = ids.map(c2).to_numpy()
    s.loc[inwin, "label_check"] = ids.map(final).to_numpy()
    s.to_csv(SAMPLE, index=False)
    unresolved = int((s.loc[inwin, "label_check"] == "").sum())
    print(f"{inwin.sum()} rows imported; reviewer 1 changed {int((c1 != llm).sum())}, "
          f"reviewer 2 changed {int((c2 != llm).sum())}; reviewers disagree on "
          f"{int((~agreed).sum())}; unresolved {unresolved}")


def _rows():
    """The 437 human-checked rows with per-row correctness (adjudicated, strict, lenient, LLM)."""
    s = pd.read_csv(SAMPLE, keep_default_na=False)
    r = s[s["stratum"].str.startswith("inwin:")].copy()
    assert (r[["label_check_1", "label_check_2"]] != "").all().all(), "human labels missing: run the import step"
    assert (r["label_check"] != "").all(), "unresolved rows: import the workbook with the adjudication sheet"
    lex = ch3x_groups.load_lexicon_ext()
    r["topic"] = r["stratum"].str.slice(len("inwin:"))
    r["kind"] = r["topic"].map(lambda t: lex[t]["kind"])
    r["set"] = r["topic"].map(lambda t: lex[t]["set"])
    # every checked row is an in-window match of its stratum topic
    assert all(t in hm.label_set(p) for t, p in zip(r["topic"], r["predicted_in_window"]))
    for c in ["label", "label_check_1", "label_check_2", "label_check"]:
        r[c] = r[c].map(_norm)
    r["kept_1"] = hm.topic_kept(r["label_check_1"], r["topic"])
    r["kept_2"] = hm.topic_kept(r["label_check_2"], r["topic"])
    r["strict"], r["lenient"] = hm.bounds(r["kept_1"], r["kept_2"])
    r["llm"] = hm.topic_kept(r["label"], r["topic"])
    r["adjudicated"] = hm.topic_kept(r["label_check"], r["topic"])
    # where the reviewers agree, label_check is their label; elsewhere it lies between the two bounds
    agreed = r["label_check_1"] == r["label_check_2"]
    assert (r.loc[agreed, "label_check"] == r.loc[agreed, "label_check_1"]).all()
    assert (r["strict"] <= r["adjudicated"]).all() and (r["adjudicated"] <= r["lenient"]).all()
    return r.reset_index(drop=True), lex


def _pooled(r, scopes, weights):
    prec = {k: hm.topic_precision(r[c], r["topic"])["precision"] for k, c in LABELS.items()}
    draws = hm.bootstrap_topic_means({k: r[c] for k, c in LABELS.items()}, r["topic"])
    rows = []
    for scope, topics in scopes.items():
        w_scope = weights[topics]
        variants = {"weighted": w_scope, "unweighted": None,
                    f"weighted without {SENSITIVE} (post hoc)": w_scope.drop(SENSITIVE, errors="ignore")}
        for k in LABELS:
            for name, w in variants.items():
                cols = topics if w is None else list(w.index)
                low, high = hm.interval(hm.pooled(draws[k][cols], w))
                rows.append(dict(scope=scope, labels=k, weighting=name, precision=hm.pooled(prec[k][cols], w),
                                 low=low, high=high, n_topics=len(cols), n_rows=int(r["topic"].isin(cols).sum()),
                                 covid_weight_share=float(w_scope.get(SENSITIVE, 0) / w_scope.sum())))
    return pd.DataFrame(rows)


def _agreement(r, scopes):
    pairs = [("adjudicated human vs LLM", "adj", "llm"), ("reviewer 1 vs reviewer 2", "1", "2"),
             ("reviewer 1 vs LLM", "1", "llm"), ("reviewer 2 vs LLM", "2", "llm")]
    full = {"adj": "label_check", "1": "label_check_1", "2": "label_check_2", "llm": "label"}
    kept = {"adj": "adjudicated", "1": "kept_1", "2": "kept_2", "llm": "llm"}
    rows = []
    for scope, topics in scopes.items():
        d = r[r["topic"].isin(topics)]
        for name, a, b in pairs:
            for measure, cols in [("full label", full), ("topic kept", kept)]:
                rows.append(dict(scope=scope, comparison=name, measure=measure, **hm.agreement(d[cols[a]], d[cols[b]])))
    return pd.DataFrame(rows)


def _coverage(lex, checked_topics):
    """Share of in-window topical captions (and matches) whose topic was human-checked."""
    d = pd.read_pickle(CAPTIONS)[["caption_id", "topical", "topical_all"] + COUNTS]
    inside = pd.read_pickle(IN_WINDOW)
    assert (inside.index == d["caption_id"].to_numpy()).all(), "in-window table and caption table differ"
    votes = d[COUNTS].to_numpy().sum(axis=1)
    topical = [t for t in lex if lex[t]["kind"] in TOPICAL_KINDS]
    conf = [t for t in topical if lex[t]["set"] == "confirmatory"]
    rows = []
    for scope, topics, flag in [("confirmatory topical (groups of Q2-Q4)", conf, "topical"),
                                ("all topical (variant topical_all)", topical, "topical_all")]:
        chk = [t for t in topics if t in checked_topics]
        unchk = [t for t in topics if t not in checked_topics]
        c, u = inside[chk].any(axis=1).to_numpy(), inside[unchk].any(axis=1).to_numpy()
        assert ((c | u) == d[flag].to_numpy()).all(), f"coverage does not reproduce the {flag} flag"
        for sample, keep in [("all captions", np.ones(len(d), bool)), (f"votes >= {MIN_VOTES}", votes >= MIN_VOTES)]:
            cov = hm.coverage(c[keep], u[keep]).rename(columns={"captions": "n"})
            rows.append(cov.assign(scope=scope, sample=sample, level="captions"))
            m = inside.loc[keep, topics].sum()  # caption-topic in-window matches, by kind and status
            by = pd.DataFrame({"n": m, "kind": [lex[t]["kind"] for t in topics],
                               "status": ["human-checked" if t in checked_topics else "LLM-only" for t in topics]})
            g = by.groupby(["status", "kind"])["n"].sum().reset_index()
            g["category"] = g["status"] + ": " + g["kind"]
            g["share"] = g["n"] / g["n"].sum()
            rows.append(g[["category", "n", "share"]].assign(scope=scope, sample=sample, level="matches"))
    out = pd.concat(rows, ignore_index=True)
    return out[["scope", "sample", "level", "category", "n", "share"]]


def _summary(r, per, pooled, agree, rejected, cov, scopes):
    n_unres = int((r["label_check"] == "").sum())
    n_dis_label = int((r["label_check_1"] != r["label_check_2"]).sum())
    n_dis_topic = int((r["kept_1"] != r["kept_2"]).sum())
    n_adj_kept = int((r["adjudicated"] & ~r["strict"]).sum())
    n_adj_rej = int((~r["adjudicated"] & r["lenient"]).sum())
    llm = pd.read_csv(os.path.join(OUT, "pooled.csv"))
    llm_conf = float(llm.loc[(llm["index"] == "in-window point") & (llm["scope"] == "confirmatory topical"), "precision"].iloc[0])
    lines = ["# Extension lexicon: human check of in-window matches\n",
             f"- Rows: {len(r)} in-window matches (`inwin:<topic>` strata, {r.topic.nunique()} news_event topics, "
             f"up to 8 per topic), checked by two human reviewers. Rules: docs/ch3_extension_design.md, change log "
             "\"Human check (13 Dec 2026)\" and \"Human check, adjudication (13 Dec 2026)\".",
             "- A row is correct if its stratum topic is in the human label. **Headline: the adjudicated label** "
             f"(`label_check`): the reviewers' label where they agree; for the {n_dis_label} rows where their labels "
             f"differ, the team's adjudication ({n_unres} rows unresolved). {n_dis_topic} of those disagreements are "
             f"about the stratum topic itself; the adjudication kept it in {n_adj_kept} and rejected it in {n_adj_rej}.",
             "- Strict (both reviewers keep the topic) and lenient (either keeps it) are kept as the bounds of the "
             "reviewer disagreement; the adjudicated value lies between them.",
             "- Pooled precision = sum_t w_t p_t / sum_t w_t; weighted: w_t = in-window tagged count of topic t (as in "
             "the LLM score, `stratum_sizes.csv`); unweighted: w_t = 1. 95% interval: stratified bootstrap over rows "
             "within topic (2,000 draws, seed 2026), the same draws for the four label sets.",
             ""]
    for scope in scopes:
        lines.append(f"## {scope}\n")
        t = pooled[pooled.scope == scope].copy()
        t["estimate [95% CI]"] = [f"{p:.3f} [{lo:.3f}, {hi:.3f}]" for p, lo, hi in zip(t.precision, t.low, t.high)]
        t = t.pivot(index="labels", columns="weighting", values="estimate [95% CI]").reindex(list(LABELS))
        t = t[["weighted", "unweighted", f"weighted without {SENSITIVE} (post hoc)"]].reset_index()
        lines.append(hm.md_table(t))
        share = pooled.loc[pooled.scope == scope, "covid_weight_share"].iloc[0]
        lines.append(f"`{SENSITIVE}` carries {share:.1%} of the weight in this scope; its 8 checked rows include "
                     f"{int((~r.loc[r.topic == SENSITIVE, 'adjudicated']).sum())} human-rejected match(es) "
                     "(adjudicated).\n")
    a = agree[agree.scope == list(scopes)[0]][["comparison", "measure", "n", "percent_agreement", "kappa"]]
    lines += ["## Agreement (all news_event topics)\n", hm.md_table(a),
              "Kappa on \"topic kept\" is sensitive to the very high base rate (almost every row keeps its "
              "topic, so chance agreement is close to 1): read it together with the raw agreement.\n"]
    weak = per[per.strict < 1].sort_values(["adjudicated", "strict", "weight_N"], ascending=[True, True, False])
    lines += ["## Topics with at least one rejected row (by either reviewer)\n",
              hm.md_table(weak[["topic", "set", "n", "adjudicated", "strict", "lenient", "llm_same_rows", "weight_N"]]),
              f"Rows rejected by at least one reviewer: {len(rejected)} ({int((rejected.rejected_by == 'both').sum())} by "
              f"both reviewers); {int(rejected.rejected_adjudicated.sum())} rejected after adjudication, in "
              f"{int((per.n_rejected_adjudicated > 0).sum())} topics: `rejected.csv` (column `rejected_adjudicated`).\n"]
    c = cov[cov.level == "captions"]
    lines += ["## Coverage of the analysis groups\n",
              "In-window topical captions (caption groups of `captions.pkl`) by the validation of their topics: "
              "human-checked = news_event topics; LLM-only = persistent_politics / persistent_issue topics. "
              "\"any human-checked topic\" = human-checked only + both.\n",
              hm.md_table(c[["scope", "sample", "category", "n", "share"]]),
              "Match-level shares (caption-topic pairs) by kind: `coverage.csv`.\n",
              "## Caveats\n",
              "- The workbook was pre-filled with the LLM label: reviewers may have been anchored towards the LLM, "
              "so human-LLM agreement may overstate independent agreement.",
              "- Reviewer names are not recorded (only the columns label_check_1 / label_check_2).",
              f"- The {n_dis_label} reviewer disagreements were adjudicated by the team (workbook sheet NO_COINCIDEN), "
              "not by an independent third reviewer; strict and lenient show how far the result could move.",
              "- Precision only: the human check sampled in-window matches, so there is no human recall estimate "
              "(the lexicon's misses stay estimated by the LLM labels only).",
              "- Only news_event topics were checked. persistent_politics / persistent_issue topics (in the "
              "confirmatory topical groups) and control topics remain LLM-validated only.",
              f"- At most 8 rows per topic ({int(per.n.min())} for {', '.join(per.topic[per.n < 8])}): per-topic "
              "values are coarse (one row = 0.125), and the weighted pooled value "
              f"is driven by the largest strata (`{SENSITIVE}`, `remote_work`, `us_elections`); the unweighted value "
              "and the value without covid (post hoc) are shown for this reason. The wide weighted interval comes "
              f"from resampling the 8 `{SENSITIVE}` rows.",
              f"- The LLM in-window precision of `../summary.md` ({llm_conf:.3f}, confirmatory topical) also counts "
              "`topic:<t>` rows and persistent topics; the LLM column here uses only the 437 human-checked rows."]
    return "\n".join(lines) + "\n"


def score():
    r, lex = _rows()
    sizes = pd.read_csv(os.path.join(OUT, "stratum_sizes.csv")).set_index("stratum")["N"]
    topics = sorted(r["topic"].unique())
    weights = pd.Series({t: float(sizes[f"inwin:{t}"]) for t in topics})
    scopes = {"all news_event topics": topics,
              "confirmatory news_event topics": [t for t in topics if lex[t]["set"] == "confirmatory"]}
    per = pd.DataFrame({k: hm.topic_precision(r[c], r["topic"])["precision"] for k, c in
                        [("adjudicated", "adjudicated"), ("strict", "strict"), ("lenient", "lenient"),
                         ("llm_same_rows", "llm")]})
    per.insert(0, "n", hm.topic_precision(r["adjudicated"], r["topic"])["n"])
    per.insert(0, "set", [lex[t]["set"] for t in per.index])
    per.insert(0, "kind", [lex[t]["kind"] for t in per.index])
    per["weight_N"] = weights.reindex(per.index).astype(int)
    per["weight_share_all"] = per["weight_N"] / per["weight_N"].sum()
    per["n_rejected_adjudicated"] = (~r["adjudicated"]).groupby(r["topic"]).sum().astype(int)
    per["n_rejected_both"] = (~r["kept_1"] & ~r["kept_2"]).groupby(r["topic"]).sum().astype(int)
    per["n_reviewers_disagree_topic"] = (r["kept_1"] != r["kept_2"]).groupby(r["topic"]).sum().astype(int)
    per["n_reviewers_disagree_label"] = (r["label_check_1"] != r["label_check_2"]).groupby(r["topic"]).sum().astype(int)
    per = per.rename_axis("topic").reset_index()
    pooled = _pooled(r, scopes, weights)
    agree = _agreement(r, scopes)
    rej = r[~r["strict"]].copy()  # every row that at least one reviewer rejected
    rej["rejected_by"] = np.where(~rej.kept_1 & ~rej.kept_2, "both",
                                  np.where(~rej.kept_1, "reviewer 1 only", "reviewer 2 only"))
    rej["rejected_adjudicated"] = ~rej["adjudicated"]
    rej = rej.rename(columns={"label": "label_llm", "llm": "llm_keeps", "label_check": "label_adjudicated"})
    rej = rej[["sample_id", "topic", "set", "month", "caption", "label_llm", "label_check_1", "label_check_2",
               "label_adjudicated", "rejected_by", "rejected_adjudicated", "llm_keeps"]].sort_values(["topic", "sample_id"])
    cov = _coverage(lex, set(topics))
    os.makedirs(HUMAN_OUT, exist_ok=True)
    per.to_csv(os.path.join(HUMAN_OUT, "per_topic.csv"), index=False)
    pooled.to_csv(os.path.join(HUMAN_OUT, "pooled.csv"), index=False)
    agree.to_csv(os.path.join(HUMAN_OUT, "agreement.csv"), index=False)
    rej.to_csv(os.path.join(HUMAN_OUT, "rejected.csv"), index=False)
    cov.to_csv(os.path.join(HUMAN_OUT, "coverage.csv"), index=False)
    text = _summary(r, per, pooled, agree, rej, cov, scopes)
    with open(os.path.join(HUMAN_OUT, "summary.md"), "w") as f:
        f.write(text)
    print(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    imp = sub.add_parser("import")
    imp.add_argument("workbook")
    sub.add_parser("score")
    a = ap.parse_args()
    if a.step == "import":
        import_workbook(a.workbook)
    else:
        score()


if __name__ == "__main__":
    main()
