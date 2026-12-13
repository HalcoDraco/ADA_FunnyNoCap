"""Chapter 3 extension: POST HOC sensitivity of the Q2 / Q3 results to the human lexicon check.

Usage (repo root; loads the whole archive, a few minutes):
    python -m src.scripts.ch3x_human_sensitivity [--out reports/ch3_extension/validation/human_sensitivity]

Rules: docs/ch3_extension_design.md, change log "Human check (13 Dec 2026)", bullet "Sensitivity (post
hoc, labelled as such; no threshold was pre-registered)", and "Human check, adjudication (13 Dec 2026)".
Everything here is POST HOC.

  precision   adjudicated (headline) / strict / lenient human precision per checked topic
              (``inwin:<topic>`` rows of data/lexicon/validation_ext_sample.csv), pooled with the
              in-window tagged counts (reports/ch3_extension/validation/stratum_sizes.csv) and
              unweighted. Point estimates only: the official precision and its bootstrap interval are
              in validation/human/.
  (a)         Q3 / Q2 topical - plain differences divided by the human precision (adjudicated rows =
              headline; the earlier strict-label rows are kept).
  (b), (c)    Q3 (matched, >= 20 votes: all usable cartoons and the uniform anchor) and Q2 (top 10%,
              EB-shrunk score) rerun without the topics with adjudicated precision < 0.75, and without
              every topic with >= 1 adjudicated rejection (headline, column ``label_basis``); the
              earlier runs with the strict label and the post hoc covid decomposition are kept as
              separate rows. Two ways of removing a topic, both from existing runs:
                remove   topic taken out of the lexicon, groups rebuilt (``ch3x_q2_rating.flags_without``,
                         as Q2 "without source-wiki topics" / Q4 "without wiki topics"): captions
                         matched only by it become plain;
                exclude  captions matched by it (any date) leave both groups (Q4 "without Trump" /
                         "without COVID"); for Q2 the ranking pool stays all captions.
  baseline    the same pipeline with no topic dropped must reproduce the published primaries
              (Q3 +0.79 pp, Q2 -0.82 pp); checked with an assertion.

Estimators, samples and thresholds are those of the primary runs (src/scripts/ch3x_q3_divisive.py,
src/scripts/ch3x_q2_rating.py); none of them draws random numbers.

Outputs (in --out): precision_per_topic.csv, sensitivity.csv, disattenuation.csv, composition.csv,
summary.md.
"""

import argparse
import gc
import os
import time

import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import ch3x_groups
from src.models import ch3x_human_sensitivity as hs
from src.models import ch3x_q2_rating as q2
from src.models import ch3x_q3_divisive as q3

OUT = os.path.join("reports", "ch3_extension", "validation", "human_sensitivity")
SAMPLE = os.path.join("data", "lexicon", "validation_ext_sample.csv")
SIZES = os.path.join("reports", "ch3_extension", "validation", "stratum_sizes.csv")
CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
TAGS = os.path.join("data", "interim", "ch3_extension", "tags_default.pkl")
PUBLISHED = dict(q3_all=0.0079206730163321, q3_anchor=0.0135860901153417, q2_top10=-0.00823066)
POST_HOC = "post hoc (human check, 13 Dec 2026; not pre-registered)"
# label_basis of the sensitivity rows: headline (adjudicated label), the earlier strict-label run, and
# rows shared by both (same dropped topics)
HEADLINE, STRICT, SHARED = "adjudicated", "strict (earlier run)", "adjudicated and strict"
BASELINE = "baseline (no topic dropped)"


def log(msg, t0=[time.time()]):
    print(f"[{time.time() - t0[0]:6.0f}s] {msg}", flush=True)


# ---------------------------------------------------------------------------------------------
# Precision
# ---------------------------------------------------------------------------------------------

def precision_tables(lexicon):
    """Per-topic human precision and pooled point estimates (scopes: all checked topics, and the
    confirmatory news_event topics, the only checked ones that enter the topical group)."""
    sample = pd.read_csv(SAMPLE, keep_default_na=False)
    sizes = pd.read_csv(SIZES).set_index("stratum")["N"].to_dict()
    rows = hs.human_rows(sample)
    per = hs.topic_precision(rows)
    per["n_in_window"] = [sizes[f"{hs.PREFIX}{t}"] for t in per.index]
    per["kind"] = [lexicon[t]["kind"] for t in per.index]
    per["set"] = [lexicon[t].get("set", "confirmatory") for t in per.index]
    confirm = [t for t in per.index if per.at[t, "set"] == "confirmatory"]
    pooled = []
    for scope, topics in [("all checked topics", list(per.index)), ("confirmatory (topical group)", confirm)]:
        for col in ("adjudicated", "strict", "lenient", "llm"):
            w, u = hs.pooled_precision(per, sizes, col, topics)
            pooled.append(dict(scope=scope, topics=len(topics), rows=int(per.loc[topics, "checked"].sum()),
                               label=col, weighted=w, unweighted=u))
    # confirmatory news_event topics that were not checked: they must have no in-window match
    unchecked = [t for t, s in lexicon.items() if s["kind"] == "news_event" and s.get("set") == "confirmatory"
                 and t not in per.index]
    assert all(sizes.get(f"{hs.PREFIX}{t}", 0) == 0 for t in unchecked), "unchecked topic with in-window matches"
    return per, pd.DataFrame(pooled), unchecked


# ---------------------------------------------------------------------------------------------
# Q3 and Q2 for one set of caption groups
# ---------------------------------------------------------------------------------------------

def run_q3(d, q3_rows, cartoon_of, topical, plain):
    """Q3 primary: ``fx.matched_diffs`` on the >= 20-vote captions of the usable contests
    (``q3_rows``, as ch3x_q3_divisive.load + vote_sample); mean over all cartoons and over the anchor."""
    v = d.loc[q3_rows, ["official", "score", "polar"]].assign(topical=topical[q3_rows], plain=plain[q3_rows])
    per = fx.matched_diffs(v, "topical")
    anchor = per[per.index.map(cartoon_of).isin(q3.ANCHOR)]
    n_top = int(v["topical"].sum())
    return [("Q3 all cartoons", fx.summarize(per), n_top),
            ("Q3 uniform anchor", fx.summarize(anchor), int(v.loc[v["official"].isin(anchor.index), "topical"].sum()))]


def run_q2(rf, topical, plain):
    """Q2 primary: share in the top 10% (EB-shrunk score, ranking pool = all ranked captions)."""
    sub = rf[["official", "shrunk"]].assign(topical=topical[rf.index], plain=plain[rf.index])
    per = fx.top_share_diffs(sub, "topical")
    return [("Q2 top 10%", fx.summarize(per), int(sub["topical"].sum()))]


def rows_for(variant, basis, mechanism, dropped, results, note=""):
    out = []
    for question, s, n_top in results:
        out.append(dict(variant=variant, label_basis=basis, mechanism=mechanism, dropped_topics=";".join(dropped),
                        n_dropped=len(dropped), question=question, estimate=s["mean"], low=s.get("low"),
                        high=s.get("high"), p=s.get("p"), cartoons=int(s["cartoons"]), above=s.get("above"),
                        re_mean=s.get("re_mean"), n_topical=n_top, note=note, status=POST_HOC))
    return out


# ---------------------------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------------------------

def md(df, formats=None):
    """Markdown table by hand (tabulate is not installed). ``formats``: column -> format callable."""
    formats = formats or {}
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if c in formats:
                cells.append("" if pd.isna(v) else formats[c](v))
            elif isinstance(v, (float, np.floating)):
                cells.append("" if pd.isna(v) else f"{v:.4g}")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def pp(v):
    return f"{100 * v:+.2f}"


def _reading(f, sens, base, bases, title):
    """Mechanical reading of the rows whose label_basis is in ``bases``, per question."""
    f.write(f"{title}\n\n")
    g_all = sens[sens["label_basis"].isin(bases)]
    for q, g in g_all.groupby("question", sort=False):
        sign = np.sign(base.at[q, "estimate"])
        keep = ((g["low"] > 0) if sign > 0 else (g["high"] < 0))
        lost = g.loc[~keep, "variant"] + " / " + g.loc[~keep, "mechanism"]
        f.write(f"- {q}: {int(keep.sum())}/{len(g)} keep the sign with the interval excluding 0"
                + (f"; not in: {', '.join(lost)}" if len(lost) else "") + ".\n")
        if q.startswith("Q2"):
            f.write(f"  - interval above 0 (rating higher) in {int((g['low'] > 0).sum())}/{len(g)}.\n")
    f.write("\n")


def summary_md(out, per, pooled, sets, sens, dis, comp, runtime):
    (low, rejected), (low_s, rejected_s) = sets
    pick = lambda scope, label: pooled[(pooled.scope == scope) & (pooled.label == label)].iloc[0]
    conf_a, all_a = pick("confirmatory (topical group)", "adjudicated"), pick("all checked topics", "adjudicated")
    conf_s, all_s = pick("confirmatory (topical group)", "strict"), pick("all checked topics", "strict")
    base = sens[sens["variant"] == BASELINE].set_index("question")
    s = sens.copy()
    s["95% CI (pp)"] = [f"[{pp(a)}, {pp(b)}]" for a, b in zip(s["low"], s["high"])]
    tab = s[["variant", "label_basis", "mechanism", "question", "estimate", "95% CI (pp)", "p", "cartoons", "n_topical"]]
    fmt = {"estimate": pp, "p": lambda v: f"{v:.2g}", "cartoons": lambda v: f"{int(v)}",
           "n_topical": lambda v: f"{int(v):,}"}
    with open(os.path.join(out, "summary.md"), "w") as f:
        f.write("# Q2 / Q3 sensitivity to the human lexicon check (POST HOC)\n\n")
        # runtime only in the log: the summary must be byte-identical across reruns
        log(f"runtime {runtime:.0f} s")
        f.write("Generated by `python -m src.scripts.ch3x_human_sensitivity` (a few minutes). Everything in this "
                "folder is **post hoc**: the design's change log (\"Human check\", 13 Dec 2026) lists these runs "
                "but no threshold or decision rule was pre-registered. After the team adjudicated the reviewer "
                "disagreements (change log \"Human check, adjudication\"), the headline drop sets and "
                "disattenuation use the **adjudicated** label (`label_basis` = `adjudicated`); the earlier runs "
                "with the strict label are kept as separate rows (`label_basis` = `strict (earlier run)`).\n\n")
        f.write("## Human precision (point estimates from data/lexicon/validation_ext_sample.csv)\n\n")
        f.write(f"- {int(per['checked'].sum())} in-window matches of {len(per)} news_event topics checked by two "
                "reviewers; a match is correct if its stratum topic is in the human label. Adjudicated = the "
                "reviewers' label, or the team's adjudication where they disagree (headline); strict = both "
                "reviewers keep it; lenient = either does. The official estimate with its bootstrap interval is "
                "in `validation/human/`; these are the same point estimates recomputed here.\n")
        f.write(f"- Adjudicated precision, in-window tagged-count weighted: **{all_a.weighted:.4f}** over all "
                f"{int(all_a.topics)} checked topics (unweighted {all_a.unweighted:.4f}); "
                f"**{conf_a.weighted:.4f}** over the {int(conf_a.topics)} confirmatory topics that define the "
                f"topical group (unweighted {conf_a.unweighted:.4f}). Strict (earlier headline): "
                f"{all_s.weighted:.4f} / {all_s.unweighted:.4f} and {conf_s.weighted:.4f} / {conf_s.unweighted:.4f}.\n")
        f.write(f"- (b) adjudicated precision < {hs.THRESHOLD}: {', '.join(low)}.\n")
        f.write(f"- (c) at least one adjudicated rejection ({len(rejected)} topics): {', '.join(rejected)}. "
                "Exploratory topics among them are not in the topical group; removing them only moves their "
                "captions to plain (mechanism `remove`).\n")
        f.write(f"- Earlier strict-label sets (kept as separate rows): (b) {', '.join(low_s)}; (c) {len(rejected_s)} "
                f"topics: {', '.join(rejected_s)}.\n\n")
        f.write(md(pooled, {"weighted": lambda v: f"{v:.4f}", "unweighted": lambda v: f"{v:.4f}"}) + "\n")
        f.write("Topics with at least one rejection (adjudicated or strict):\n\n")
        rej = per[(per["rejected_adjudicated"] > 0) | (per["rejected_strict"] > 0)].reset_index()[
            ["topic", "kind", "set", "checked", "rejected_adjudicated", "rejected_strict", "adjudicated", "strict",
             "lenient", "llm", "n_in_window"]]
        f.write(md(rej, {c: (lambda v: f"{v:.3f}") for c in ("adjudicated", "strict", "lenient", "llm")}) + "\n")
        f.write("## Baseline reproduction\n\n")
        for q, key in [("Q3 all cartoons", "q3_all"), ("Q3 uniform anchor", "q3_anchor"), ("Q2 top 10%", "q2_top10")]:
            f.write(f"- {q}: {base.at[q, 'estimate']:.4f} (published {PUBLISHED[key]:.4f}), "
                    f"{int(base.at[q, 'cartoons'])} cartoons.\n")
        f.write("\n## (b), (c): reruns without topics\n\n")
        f.write("`remove`: topic taken out of the lexicon, its captions become plain if nothing else matches "
                "(as Q2 / Q4 'without wiki topics'). `exclude`: captions matched by it leave both groups "
                "(as Q4 'without Trump'). Estimates in pp. The `(c) part` rows split (c) into its largest "
                "topic (by in-window matches; the same topic under both labels, hence one shared row) and the "
                "others; this decomposition was added after seeing the strict (c) result.\n\n")
        f.write("Mechanical reading (per question: variants whose 95% interval keeps the published sign and "
                "excludes 0; Q2's design rule 'no higher rating' only needs the interval not to be above 0):\n\n")
        _reading(f, sens, base, [HEADLINE, SHARED], "Headline (adjudicated label, with the shared covid-only rows):")
        _reading(f, sens, base, [STRICT, SHARED], "Earlier strict-label runs (with the shared covid-only rows):")
        f.write("Headline rows (baseline, adjudicated label, shared decomposition):\n\n")
        f.write(md(tab[tab["label_basis"] != STRICT], fmt) + "\n")
        f.write("Earlier strict-label rows (kept for transparency):\n\n")
        f.write(md(tab[tab["label_basis"] == STRICT], fmt) + "\n")
        f.write("## (a) Disattenuation bound\n\n")
        f.write("Observed difference divided by the precision. Assumes wrongly tagged captions behave like plain "
                "ones (observed = p x true); recall (topical captions counted as plain) is not corrected and the "
                "uncertainty of p is not propagated (interval ends divided by the same p). Persistent topics "
                "(e.g. trump) were not human-checked: the human precision covers the news_event matches only. "
                "`mixed` assumes persistent matches are correct, so only topical captions whose sole match is a "
                "news_event topic can be wrong: p_mixed = 1 - share_news_only x (1 - p). Headline: adjudicated "
                "rows; strict rows are the earlier run.\n\n")
        f.write(md(comp, {c: (lambda v: f"{100 * v:.1f}%") for c in ("news_only", "persistent_only", "both", "any_news")}
                   | {"topical": lambda v: f"{int(v):,}"}) + "\n")
        f.write(md(dis[["question", "label_basis", "precision_basis", "precision", "observed", "low", "high",
                        "disattenuated", "dis_low", "dis_high"]],
                   {"precision": lambda v: f"{v:.4f}", **{c: pp for c in ("observed", "low", "high", "disattenuated",
                                                                          "dis_low", "dis_high")}}) + "\n")
    log(f"wrote {os.path.join(out, 'summary.md')}")


# ---------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    t0 = time.time()

    lexicon = ch3x_groups.load_lexicon_ext()
    per, pooled, unchecked = precision_tables(lexicon)
    low, rejected = hs.drop_sets(per, "adjudicated")      # headline
    low_s, rejected_s = hs.drop_sets(per, "strict")       # earlier strict-label run, kept
    per.to_csv(os.path.join(args.out, "precision_per_topic.csv"))
    log(f"precision: {len(per)} topics; adjudicated < {hs.THRESHOLD}: {low}; adjudicated rejected: {rejected}; "
        f"strict < {hs.THRESHOLD}: {low_s}; strict rejected: {rejected_s}; "
        f"unchecked confirmatory news_event (no in-window match): {unchecked}")

    d = fx.load_captions()
    log(f"{len(d):,} captions")
    # Q3 sample exactly as ch3x_q3_divisive.load (usable contests) + fx.vote_sample (>= 20 votes)
    contests = pd.read_csv(CONTESTS)
    usable = contests[contests["excluded"].isna() | (contests["excluded"].astype(str).str.lower() == "false")]
    q3_rows = (d["official"].isin(usable["official"]) & (d["votes"] >= fx.MIN_VOTES)).to_numpy()
    cartoon_of = usable.set_index("official")["cartoon"]
    # Q2 ranking table exactly as ch3x_q2_rating (all captions, EB shrinkage; topic-independent)
    rf = q2.ranked(d)
    comp = pd.DataFrame([dict(sample="Q3 (>= 20 votes, usable contests)", **hs.topical_composition(d[q3_rows])),
                         dict(sample="Q2 (ranked captions)", **hs.topical_composition(d.loc[rf.index]))])

    tags = pd.read_pickle(TAGS).loc[d["caption_id"].to_numpy()].reset_index(drop=True)
    pairs = ch3x_groups.image_pairs()
    stored_top, stored_plain = d["topical"].to_numpy(bool), d["plain"].to_numpy(bool)
    rows = []

    # baseline: stored groups, and the same groups rebuilt with nothing dropped (pipeline check)
    base = run_q3(d, q3_rows, cartoon_of, stored_top, stored_plain) + run_q2(rf, stored_top, stored_plain)
    rows += rows_for(BASELINE, "-", "-", [], base, "must reproduce the published primaries")
    flags = q2.flags_without(d, tags, [], lexicon=lexicon, pairs=pairs)
    assert (flags["topical"].to_numpy() == stored_top).all() and (flags["plain"].to_numpy() == stored_plain).all(), \
        "rebuilt groups differ from the stored ones"
    del flags
    for (q, s, _), key in zip(base, ("q3_all", "q3_anchor", "q2_top10")):
        log(f"baseline {q}: {s['mean']:.6f} (published {PUBLISHED[key]:.6f})")
        assert abs(s["mean"] - PUBLISHED[key]) < 1e-6, f"baseline {q} does not reproduce the published value"

    # decomposition of (c) (added after seeing the strict (c) move Q2 to ~0): its largest topic alone,
    # and the rest; the largest topic is the same under both labels (one shared row)
    largest = per.loc[rejected, "n_in_window"].idxmax()
    assert largest == per.loc[rejected_s, "n_in_window"].idxmax(), "largest (c) topic differs between labels"
    variants = [
        (f"(b) adjudicated precision < {hs.THRESHOLD}", HEADLINE, low),
        ("(c) >= 1 adjudicated rejection", HEADLINE, rejected),
        (f"(c) part: {largest} only (decomposition)", SHARED, [largest]),
        (f"(c) part: all but {largest} (decomposition, adjudicated)", HEADLINE, [t for t in rejected if t != largest]),
        (f"(b) strict precision < {hs.THRESHOLD} (earlier run)", STRICT, low_s),
        ("(c) >= 1 strict rejection (earlier run)", STRICT, rejected_s),
        (f"(c) part: all but {largest} (decomposition, strict, earlier run)", STRICT,
         [t for t in rejected_s if t != largest]),
    ]
    for variant, basis, dropped in variants:
        flags = q2.flags_without(d, tags, dropped, lexicon=lexicon, pairs=pairs)
        top, plain = flags["topical"].to_numpy(bool), flags["plain"].to_numpy(bool)
        moved = int((plain & ~stored_plain).sum())
        res = run_q3(d, q3_rows, cartoon_of, top, plain) + run_q2(rf, top, plain)
        rows += rows_for(variant, basis, "remove", dropped, res, f"{moved:,} captions moved to plain")
        del flags, top, plain
        gc.collect()
        hit = tags[dropped].any(axis=1).to_numpy()
        top, plain = hs.exclude_captions(stored_top, stored_plain, hit)
        res = run_q3(d, q3_rows, cartoon_of, top, plain) + run_q2(rf, top, plain)
        rows += rows_for(variant, basis, "exclude", dropped, res,
                         f"{int(hit.sum()):,} captions matched (any date) excluded")
        log(f"{variant}: done")
    sens = pd.DataFrame(rows)
    sens.to_csv(os.path.join(args.out, "sensitivity.csv"), index=False, float_format="%.6g")

    # (a) disattenuation of the baseline estimates (adjudicated = headline; strict = earlier run)
    dis = []
    q3_share = comp.iloc[0]["news_only"]
    q2_share = comp.iloc[1]["news_only"]
    for _, r in sens[sens["variant"] == BASELINE].iterrows():
        share = q2_share if r["question"].startswith("Q2") else q3_share
        for label, basis in (("adjudicated", HEADLINE), ("strict", STRICT)):
            bases = []
            for _, p in pooled[pooled["label"] == label].iterrows():
                bases.append((f"{label} weighted, {p.scope}", p.weighted))
                bases.append((f"{label} unweighted, {p.scope}", p.unweighted))
            conf = pooled[(pooled.label == label) & (pooled.scope == "confirmatory (topical group)")].iloc[0]
            bases.append((f"mixed: {label} weighted (confirmatory) on news-only captions",
                          hs.mixed_precision(conf.weighted, share)))
            for name, p in bases:
                dis.append(dict(question=r["question"], label_basis=basis, precision_basis=name, precision=p,
                                observed=r["estimate"], low=r["low"], high=r["high"],
                                disattenuated=hs.disattenuate(r["estimate"], p),
                                dis_low=hs.disattenuate(r["low"], p), dis_high=hs.disattenuate(r["high"], p),
                                status=POST_HOC))
    dis = pd.DataFrame(dis)
    dis.to_csv(os.path.join(args.out, "disattenuation.csv"), index=False, float_format="%.6g")
    comp.assign(status=POST_HOC).to_csv(os.path.join(args.out, "composition.csv"), index=False, float_format="%.6g")
    summary_md(args.out, per, pooled, ((low, rejected), (low_s, rejected_s)), sens, dis, comp, time.time() - t0)
    with pd.option_context("display.width", 220, "display.max_columns", 20, "display.max_colwidth", 60):
        print(sens[["variant", "mechanism", "question", "estimate", "low", "high", "p", "cartoons", "n_topical"]])
        print(dis[["question", "precision_basis", "precision", "disattenuated", "dis_low", "dis_high"]])


if __name__ == "__main__":
    main()
