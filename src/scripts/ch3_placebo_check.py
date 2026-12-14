"""Chapter 3 placebo check: is the extreme-vote gap about current events or about any specific reference?

Topical captions (frozen lexicon) get more extreme votes than plain captions at equal rating. Here a
placebo group of captions naming something specific but NOT current (frozen rules in
``data/lexicon/placebo_names_v1.json``, see ``src/models/placebo.py``) goes through exactly the same
comparison. Primary placebo: ``canon`` (curated evergreen references); broad variant: ``auto``
(automatic capitalized-name rule). Both are split into image-triggered and free.

Baseline: plain' = plain captions minus every placebo caption and the set-aside captions
(contemporary names outside the lexicon; names with near-topical vocabulary). Topical and control
groups are re-estimated against plain' too. Steps, each as in ``ch3_polarization_checks.py``:
  a) full data: z, score-bin matched and quadratic extreme-share gaps; sign + Wilcoxon over drawings,
     Holm within each family (topical family: 5 groups; placebo family: 6 groups);
  b) paired per-drawing differences topical - placebo (Wilcoxon, t interval);
  c) split-vote check (rating from one half of the votes, extreme share from the other);
  d) parametric null fitted on plain' (placebo groups as their own quality cells), plus planted
     topical-size effects in canon and in auto (is the observed placebo gap compatible with them?);
  e) length check: the quadratic gap after also removing a within-drawing quadratic in word count;
  f) the interpretation grid fixed in ``placebo.classify`` before the first run.
Also the split-vote estimator on null data (its bias for groups rated differently from plain').
Writes summary.csv, summary.md, counts.csv, paired.csv, split_null_bias.csv, replicates.csv and
ch3_placebo_check.png.

Usage (from the repo root):
    python src/scripts/ch3_placebo_check.py [--n-rep 200] [--n-sim 200] [--split-null-draws 30]
        [--split-null-reps 10] [--seed 0] [--min-n 5] [--out reports/ch3_checks/placebo]
    python src/scripts/ch3_placebo_check.py --freeze          # once: freeze the placebo rules
    python src/scripts/ch3_placebo_check.py --precision-sample 60   # text-only sample to label
"""

import argparse
import importlib.util
import json
import os
import sys
from datetime import date
from pathlib import Path
from time import monotonic

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binomtest, wilcoxon

sys.path.insert(0, os.getcwd())

from src.data.nextml import load_descriptions, load_even_exposure
from src.models import placebo as pl
from src.models import polarization_checks as pc
from src.models import polarization_null as pn
from src.models.project_analysis import mean_interval

DRAFT = Path("data/lexicon/placebo_names_v1_draft.json")
FIRST_NAMES = Path("/usr/share/dict/propernames")
TOPIC_GROUPS = ("topical", "free", "image", "control_free", "control_image")
PLACEBO_GROUPS = pl.PLACEBO_GROUPS
ALL_GROUPS = TOPIC_GROUPS + PLACEBO_GROUPS
OUTCOMES = ["z", "polar_matched", "polar_adjusted"]
PAIRS = [("topical", "canon"), ("topical", "auto"), ("free", "canon_free"), ("free", "auto_free"),
         ("image", "canon_image"), ("image", "auto_image"), ("canon", "control_free")]
LABELS = {"topical": "Topical (all)", "free": "Topical · free", "image": "Topical · image-triggered",
          "control_free": "Controls · free", "control_image": "Controls · image-triggered",
          "canon": "Placebo canon (all)", "canon_free": "Placebo canon · free",
          "canon_image": "Placebo canon · image-triggered", "auto": "Placebo auto (all)",
          "auto_free": "Placebo auto · free", "auto_image": "Placebo auto · image-triggered"}
FREEZE_EXTRA = {
    "outcome_blind": "Rules written from caption text, drawing descriptions and the topic lexicon only. "
                     "No rating, vote count, score or extreme-vote share of any caption was read or computed "
                     "for the placebo before this file was frozen.",
    "primary": "canon (all, free + image-triggered) against plain', outcome polar_matched",
    "groups": "Placebo captions are plain captions (no topic-lexicon tag) naming a canon entry or an auto token; "
              "set aside: 'contemporary' (news/politics names 2016-2019 absent from the lexicon, case-sensitive) "
              "and named captions matching project_analysis.NEAR. plain' = plain minus named and contemporary "
              "captions. Image-triggered: name in the drawing description, or >= min_count captions in the "
              "drawing and share >= min_ratio x its mean share elsewhere.",
    "interpretation_grid": "On polar_matched, with t intervals over drawings: T = topical gap vs plain', "
                           "P = placebo gap vs plain', D = per-drawing T - P. 'current events' if D > 0 and "
                           "(P covers 0 or P <= T/3); 'partial' if D > 0 and P > 0; 'specific reference' if "
                           "P > 0, D covers 0 and P >= 2T/3 ('placebo larger' if D < 0); otherwise "
                           "'inconclusive'. Canon governs; auto, free-only, polar_adjusted, split votes, null "
                           "and length checks are reported as robustness.",
}


def load_script_helpers():
    """``formal_tests``/``markdown``/``EFFECT`` from the main checks script (not a package module)."""
    path = Path("src/scripts/ch3_polarization_checks.py")
    spec = importlib.util.spec_from_file_location("ch3_polarization_checks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_tables():
    df = load_even_exposure()
    df["description"] = df.cartoon.map(load_descriptions().description)
    data, world = pc.world_groups(df)
    descriptions = data.groupby("official").description.first()
    return df, data, world, descriptions


def freeze(args):
    df, _, world, _ = load_tables()
    draft = json.loads(DRAFT.read_text())
    first = FIRST_NAMES.read_text().split()
    spec = pl.build_spec(draft, df.caption, world["lexicon"], first, str(date.today()), FREEZE_EXTRA)
    spec["note"] = ("Chapter 3 placebo names (frozen). Canon patterns are case-sensitive and word-bounded; "
                    "context patterns are case-insensitive. Built from data/lexicon/placebo_names_v1_draft.json.")
    saved = pl.freeze_placebo(spec)
    print(f"frozen {pl.PLACEBO} on {saved['frozen_on']}: {len(saved['canon'])} canon entries, "
          f"{len(saved['auto']['tokens'])} auto tokens ({len(saved['auto']['first_names'])} first names)")


def precision_sample(args, out):
    """Text-only random sample of placebo captions for a precision check (never overwrites labels)."""
    path = out / "precision_sample.csv"
    if path.exists():
        print(f"{path} exists: not overwritten")
        return
    _, data, _, descriptions = load_tables()
    data, info = pl.placebo_groups(data, pl.load_placebo(), descriptions)
    rng = np.random.default_rng(args.seed)
    rows = []
    for variant in pl.VARIANTS:
        idx = np.flatnonzero(data[variant].to_numpy())
        for i in rng.choice(idx, args.precision_sample, replace=False):
            names = info["canon_names" if variant == "canon" else "auto_names"].iloc[i]
            rows.append({"variant": variant, "official": data.official.iloc[i],
                         "image": bool(data[f"{variant}_image"].iloc[i]), "names": "; ".join(sorted(names)),
                         "caption": data.caption.iloc[i], "label": "", "type": ""})
    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"wrote {path}")


def paired_tests(observed, outcomes=OUTCOMES):
    rows = []
    for outcome in outcomes:
        for a, b in PAIRS:
            d = pl.paired_difference(observed, a, b, outcome)
            if len(d) < 2:
                continue
            mean, low, high = mean_interval(d)
            above = int((d > 0).sum())
            rows.append({"outcome": outcome, "pair": f"{a} - {b}", "drawings": len(d), "mean": mean, "low": low,
                         "high": high, "above": above,
                         "p_sign": binomtest(above, int((d != 0).sum()), 0.5).pvalue,
                         "p_wilcoxon": wilcoxon(d).pvalue})
    return pd.DataFrame(rows)


def split_paired(checks, outcome="polar_matched", mode="split"):
    """Per replicate paired mean difference topical - placebo; mean and 2.5-97.5 percentiles."""
    rows = []
    sub = checks.query("mode == @mode and outcome == @outcome")
    for a, b in PAIRS[:4]:
        per_rep = []
        for _, g in sub.groupby("rep"):
            o = g.pivot(index="official", columns="group", values="diff")
            if a in o and b in o:
                per_rep.append((o[a] - o[b]).dropna().mean())
        v = np.array(per_rep)
        rows.append({"mode": mode, "outcome": outcome, "pair": f"{a} - {b}", "mean": v.mean(),
                     "low": np.percentile(v, 2.5), "high": np.percentile(v, 97.5), "share_above": (v > 0).mean()})
    return pd.DataFrame(rows)


def planted_summary(planted, null, observed, group, outcome="polar_matched"):
    """Observed placebo mean against the planted-effect and no-effect simulations of the same group."""
    obs = observed.query("outcome == @outcome and group == @group")["diff"].mean()
    p_means = planted.query("outcome == @outcome and group == @group").groupby("sim")["diff"].mean()
    n_means = null.query("outcome == @outcome and group == @group").groupby("sim")["diff"].mean()
    cut = n_means.quantile(0.975)
    return {"group": group, "outcome": outcome, "observed": obs, "planted_mean": p_means.mean(),
            "planted_low": p_means.quantile(0.025), "planted_high": p_means.quantile(0.975),
            "p_below_planted": (1 + (p_means <= obs).sum()) / (1 + len(p_means)),
            "power": float((p_means > cut).mean())}


def split_on_null(d, model, groups, draws, n_rep, seed, outcome="polar_matched"):
    """Split-vote estimator on null datasets (no extra divisiveness by construction): its bias.

    With rating and extreme share from disjoint halves, the rating used for matching is noisier, so a
    group whose true rating differs from plain' is under-adjusted and, since the extreme share falls
    with rating, gets a spurious gap. Null draw k uses child k of ``SeedSequence([seed, 1])``.
    """
    rows = []
    for k, child in enumerate(np.random.SeedSequence([seed, 1]).spawn(draws)):
        counts, _ = pn._draw(model, np.random.default_rng(child))
        fake = pn._fake_frame(d, counts, groups)
        chk = pc.split_vote_check(fake, groups, n_rep=n_rep, seed=seed + 1 + k)
        sm = pc.summarize_checks(chk).reset_index().query("outcome == @outcome")
        rows.append(sm[["mode", "group", "mean", "observed"]].assign(draw=k))
    out = pd.concat(rows).groupby(["mode", "group"])[["mean", "observed"]].mean()
    return out.rename(columns={"mean": "null_split_mean", "observed": "null_full_mean"}).reset_index()


def figure(full, split, paired, path, outcome="polar_matched"):
    """Gap vs plain' per group (pp): full-data mean with 95% t interval, split-vote replicate interval."""
    from src.utils.project_plots import AMBER, GRAY, INK, LILAC, TEAL, style
    style()
    groups = ["topical", "free", "image", "control_free", "canon", "canon_free", "canon_image", "auto",
              "auto_free", "auto_image"]
    color = {"topical": TEAL, "free": TEAL, "image": TEAL, "control_free": GRAY,
             "canon": AMBER, "canon_free": AMBER, "canon_image": AMBER, "auto": LILAC, "auto_free": LILAC,
             "auto_image": LILAC}
    marker = {g: "o" if g in ("topical", "canon", "auto") else ("s" if "free" in g else "^") for g in groups}
    f = full.query("outcome == @outcome").set_index("group")
    s = split.query("mode == 'split' and outcome == @outcome").set_index("group")
    fig, ax = plt.subplots(figsize=(9.5, 6.2), layout="constrained")
    for i, g in enumerate(groups):
        if g not in f.index:
            continue
        r = f.loc[g]
        ax.plot([100 * r.low, 100 * r.high], [i, i], color=color[g], lw=2, solid_capstyle="round")
        ax.scatter(100 * r["mean"], i, s=70, marker=marker[g], color=color[g], edgecolor="white", lw=1.5, zorder=3)
        if g in s.index:
            ax.plot([100 * s.at[g, "low"], 100 * s.at[g, "high"]], [i + 0.28, i + 0.28], color=color[g], lw=1.2,
                    alpha=0.6, linestyle=(0, (2, 1.5)))
        ax.text(100 * max(r.high, s.at[g, "high"] if g in s.index else r.high) + 0.08, i,
                f"{100 * r['mean']:+.2f} ({int(r.above)}/{int(r.drawings)})", va="center", fontsize=8.5, color=INK)
    for y in (3.5, 6.5):
        ax.axhline(y, color="#DCE1E5", lw=0.8)
    ax.axvline(0, color=INK, lw=1, linestyle="--")
    ax.set(yticks=range(len(groups)), yticklabels=[LABELS[g] for g in groups], ylim=(len(groups) - 0.4, -0.6),
           xlabel="Extreme-vote share minus plain' captions at equal rating (percentage points)")
    ax.grid(axis="y", visible=False)
    xmax = 100 * max(f.loc[[g for g in groups if g in f.index], "high"].max(), s["high"].max()) + 0.7
    ax.set_xlim(right=xmax)
    d = paired.query("outcome == @outcome and pair == 'topical - canon'")
    sub = ""
    if len(d):
        d = d.iloc[0]
        sub = (f"Topical minus canon, paired over {int(d.drawings)} drawings: {100 * d['mean']:+.2f} pp "
               f"(95% CI {100 * d.low:+.2f} to {100 * d.high:+.2f}).")
    fig.suptitle("Placebo check: do non-topical specific references split the crowd too?", x=0.02, ha="left",
                 fontsize=14, fontweight="bold")
    fig.text(0.02, -0.02, "Same-rating-bin estimate; equal drawing weights. Solid: full data with 95% t interval over "
             "drawings (labels: mean and drawings above plain'). Dotted: 2.5–97.5 percentiles over split-vote "
             "replicates; for groups rated below plain' (free placebo) the split estimate is biased upward, see "
             "summary.md. " + sub, ha="left", va="top", fontsize=8.5, color="#596B78", wrap=True)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--n-rep", type=int, default=200, help="split-vote replicates")
    parser.add_argument("--n-sim", type=int, default=200, help="null and planted simulations")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--split-null-draws", type=int, default=30,
                        help="null datasets on which the split-vote estimator's bias is measured")
    parser.add_argument("--split-null-reps", type=int, default=10, help="split replicates per null dataset")
    parser.add_argument("--min-n", type=int, default=5, help="minimum group captions for a drawing to count")
    parser.add_argument("--out", default="reports/ch3_checks/placebo")
    parser.add_argument("--freeze", action="store_true", help="freeze the placebo rules from the draft and exit")
    parser.add_argument("--precision-sample", type=int, default=0,
                        help="write a text-only sample of N captions per variant to label, and exit")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.freeze:
        return freeze(args)
    if args.precision_sample:
        return precision_sample(args, out)

    t0 = monotonic()
    helpers = load_script_helpers()
    df, data, world, descriptions = load_tables()
    spec = pl.load_placebo()
    if not spec.get("frozen"):
        raise SystemExit(f"{pl.PLACEBO} is not frozen: run with --freeze first")
    pl.check_auto_tokens(spec, df.caption, world["lexicon"])
    data, info = pl.placebo_groups(data, spec, descriptions)
    d = pl.with_baseline(data)  # the estimators compare every group with the column 'plain' := plain'
    counts = pl.group_counts(data, ALL_GROUPS, "plain_prime", args.min_n)
    sizes = data[["plain", "plain_prime", "contemporary", "near_named", *ALL_GROUPS]].sum()
    print(f"data: {monotonic() - t0:.0f}s\n{sizes.to_string()}", flush=True)

    # a) full data, Holm within each family; topical groups also against the original plain
    observed = pc.observed_diffs(d, ALL_GROUPS, min_n=args.min_n)
    observed_plain = pc.observed_diffs(data, TOPIC_GROUPS, min_n=args.min_n)
    length = pl.length_adjusted(d, ALL_GROUPS, min_n=args.min_n)
    tests = pd.concat([
        helpers.formal_tests(observed_plain).assign(family="topic", baseline="plain"),
        helpers.formal_tests(observed[observed.group.isin(TOPIC_GROUPS)]).assign(family="topic", baseline="plain'"),
        helpers.formal_tests(observed[observed.group.isin(PLACEBO_GROUPS)]).assign(family="placebo",
                                                                                  baseline="plain'"),
        helpers.formal_tests(length[length.group.isin(TOPIC_GROUPS)]).assign(family="topic", baseline="plain'"),
        helpers.formal_tests(length[length.group.isin(PLACEBO_GROUPS)]).assign(family="placebo",
                                                                              baseline="plain'"),
    ], ignore_index=True)
    paired = pd.concat([paired_tests(observed), paired_tests(length, ["polar_length"])], ignore_index=True)
    print(f"full data: {monotonic() - t0:.0f}s", flush=True)

    # c) split votes
    checks = pc.split_vote_check(d, ALL_GROUPS, n_rep=args.n_rep, seed=args.seed, min_n=args.min_n)
    split = pc.summarize_checks(checks, observed).reset_index()
    split_pairs = pd.concat([split_paired(checks, o, m) for o in ["polar_matched", "polar_adjusted"]
                             for m in ["split", "same_half"]], ignore_index=True)
    print(f"split votes: {monotonic() - t0:.0f}s", flush=True)

    # d) null fitted on plain' with the placebo groups as their own cells; planted effects
    model = pl.fit_null_model(d, seed=args.seed)
    null = pn.null_check(d, ALL_GROUPS, n_sim=args.n_sim, seed=args.seed, min_n=args.min_n, model=model)
    planted = {g: pn.null_check(d, (g,), n_sim=args.n_sim, seed=args.seed, min_n=args.min_n, model=model,
                                effect=helpers.EFFECT, effect_group=g) for g in ["canon", "auto"]}
    null_table = pn.summarize_null(null, observed).reset_index()
    planted_table = pd.DataFrame([planted_summary(planted[g], null, observed, g, o)
                                  for g in planted for o in ["polar_matched", "polar_adjusted"]])
    clipped = np.concatenate([null.attrs["clipped"]] + [p.attrs["clipped"] for p in planted.values()]).mean()
    print(f"null: {monotonic() - t0:.0f}s (clipped share {clipped:.4f}, calibration gap {model['trace'][-1]:.4f})",
          flush=True)

    bias = split_on_null(d, model, ALL_GROUPS, args.split_null_draws, args.split_null_reps, args.seed)
    obs_split = split.query("outcome == 'polar_matched'")[["mode", "group", "mean", "observed"]]
    bias = obs_split.merge(bias, on=["mode", "group"]).rename(columns={"mean": "split_mean"})
    bias["split_minus_null"] = bias.split_mean - bias.null_split_mean
    print(f"split on null: {monotonic() - t0:.0f}s", flush=True)

    # f) pre-registered reading
    full = tests.query("baseline == \"plain'\"")
    def interval(group, outcome):
        r = full.query("group == @group and outcome == @outcome").iloc[0]
        return r["mean"], r.low, r.high
    def pair_interval(pair, outcome):
        r = paired.query("pair == @pair and outcome == @outcome").iloc[0]
        return r["mean"], r.low, r.high
    readings = []
    for outcome in ["polar_matched", "polar_adjusted", "polar_length"]:
        for a, b in PAIRS[:4]:
            readings.append({"outcome": outcome, "topical": a, "placebo": b,
                             "reading": pl.classify(interval(a, outcome), interval(b, outcome),
                                                    pair_interval(f"{a} - {b}", outcome))})
    readings = pd.DataFrame(readings)

    # outputs
    summary = pd.concat([
        full.assign(check="full", p=full.p_wilcoxon_holm)[
            ["baseline", "family", "check", "outcome", "group", "drawings", "mean", "low", "high", "above", "p"]],
        tests.query("baseline == 'plain'").assign(check="full", p=lambda t: t.p_wilcoxon_holm)[
            ["baseline", "family", "check", "outcome", "group", "drawings", "mean", "low", "high", "above", "p"]],
        split.rename(columns={"mode": "check", "above_median": "above"}).assign(baseline="plain'")[
            ["baseline", "check", "outcome", "group", "drawings", "mean", "low", "high", "above"]],
        null_table.rename(columns={"null_mean": "mean", "null_low": "low", "null_high": "high",
                                   "null_pos_median": "above", "p_mean": "p"}).assign(check="null_model",
                                                                                      baseline="plain'")[
            ["baseline", "check", "outcome", "group", "drawings", "mean", "low", "high", "above", "p", "p_count"]],
    ], ignore_index=True)
    summary["family"] = summary.group.map(lambda g: "placebo" if g in PLACEBO_GROUPS else "topic")
    summary.to_csv(out / "summary.csv", index=False)
    counts.to_csv(out / "counts.csv")
    bias.to_csv(out / "split_null_bias.csv", index=False)
    pd.concat([paired.assign(check="full"), split_pairs.rename(columns={"mode": "check"})],
              ignore_index=True).to_csv(out / "paired.csv", index=False)
    pd.concat([helpers.replicate_means(checks, "rep").rename(columns={"mode": "check"}),
               helpers.replicate_means(null, "sim").assign(check="null_model")]
              + [helpers.replicate_means(p, "sim").assign(check=f"planted_{g}") for g, p in planted.items()]
              ).to_csv(out / "replicates.csv", index=False)
    figure(full, split, paired, out / "ch3_placebo_check.png")

    minutes = (monotonic() - t0) / 60
    md = helpers.markdown
    words = pd.DataFrame({g: [data.loc[data[g], "n_words"].median(), data.loc[data[g], "n_words"].mean()]
                          for g in ["plain", "plain_prime", *ALL_GROUPS]}, index=["median", "mean"]).T
    precision = out / "precision_sample.csv"
    prec_text = "No labelled precision sample found."
    if precision.exists():
        lab = pd.read_csv(precision)
        lab = lab[lab.label.isin(["yes", "no"])]
        if len(lab):
            rows = []
            for v, g in lab.groupby("variant"):
                k, n = int((g.label == "yes").sum()), len(g)
                ci = binomtest(k, n).proportion_ci(method="wilson")
                rows.append({"variant": v, "labelled": n, "yes": k, "precision": k / n, "low": ci.low,
                             "high": ci.high})
            prec_text = (md(pd.DataFrame(rows)) + "\n\nType of name in the sample:\n\n"
                         + md(lab.groupby(["variant", "type"]).size().rename("n").reset_index(), 0))
    sections = [
        "# Chapter 3 placebo check: current events or any specific reference?",
        f"Seed {args.seed}; split-vote replicates {args.n_rep}; null simulations {args.n_sim} (plus {args.n_sim} "
        f"each with a planted {helpers.EFFECT:+.3f} effect in canon and in auto); min_n {args.min_n}; "
        f"runtime {minutes:.1f} min. Rules: `{pl.PLACEBO}` (version {spec['version']}, frozen on "
        f"{spec['frozen_on']}; {len(spec['canon'])} canon entries, {len(spec['auto']['tokens'])} auto tokens).",
        f"**Rule.** {spec['groups']}",
        f"**Interpretation grid (fixed before the first run).** {spec['interpretation_grid']}",
        "Differences are group minus plain' captions of the same drawing, equal drawing weights. `p` = "
        "Holm-adjusted two-sided Wilcoxon within a family (topic: 5 groups; placebo: 6 groups). Split: "
        "replicate mean and 2.5–97.5 percentiles. Null: null distribution of the mean, `p` one-sided.",
        "## Pre-registered reading", md(readings),
        "## Caption counts", md(sizes.rename_axis("group").rename("captions").reset_index(), 0),
        "## Captions per drawing (plain' and groups)", md(counts.reset_index(), 0),
        "## Formal tests (full data)",
        md(tests[["baseline", "family", "outcome", "group", "drawings", "mean", "low", "high", "median", "above",
                  "p_sign", "p_wilcoxon", "p_wilcoxon_holm"]]),
        "## Topical minus placebo, paired by drawing (full data)", md(paired),
        "## Topical minus placebo, split votes", md(split_pairs),
        "## Split-vote check", md(split.query("outcome != 'z'")),
        "## Bias of the split-vote estimator under the null",
        f"Split-vote estimator run on {args.split_null_draws} simulated null datasets ({args.split_null_reps} "
        "replicates each; same-rating-bin outcome). With half the votes the rating used for matching is noisier, "
        "so a group rated differently from plain' (here the free placebo groups, z ≈ −0.3) is under-adjusted "
        "and gets a spurious positive gap; the full-data estimator stays near 0 (`null_full_mean`). "
        "`split_minus_null` = observed split mean − its null value.", md(bias),
        "## Simulated null (fitted on plain')", md(null_table),
        f"Clipped share {clipped:.4f}; calibration gap {model['trace'][-1]:.4f}.",
        "## Planted topical-size effect in the placebo",
        "`p_below_planted`: share of planted simulations with a mean at or below the observed placebo gap "
        "(small = the observed gap is smaller than a topical-size effect would give). `power`: share of planted "
        "means above the 97.5th percentile of the no-effect null.", md(planted_table),
        "## Length", "Words per caption:", md(words.reset_index(names="group"), 1),
        "## Precision of the placebo rules (text-only sample)", prec_text,
    ]
    (out / "summary.md").write_text("\n\n".join(sections) + "\n")
    print(readings.to_string())
    print(f"total: {minutes:.1f} min -> {out}")


if __name__ == "__main__":
    main()
