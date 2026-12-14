"""Chapter 3: do topical captions split the crowd more at equal rating? Formal tests and checks.

For the groups topical, free, image, control_free and control_image (each against plain captions of
the same drawing) this runs
  a) full-data estimates with sign and Wilcoxon signed-rank tests across drawings, Holm across groups;
  b) the split-vote check (rating from one half of the votes, extreme share from the other);
  c) the parametric null simulation, plus a positive control with a planted topical effect;
  d) (a), (b) and the topical null again without the three drawings holding most topical captions,
     without captions tagged 'trump', and with the 'strict' lexicon variant;
  e) (a), (b) and (c) by topical kind (news events, persistent politics, persistent issues), with Holm
     across the three kinds (variant 'main_by_kind'; a caption tagged with two kinds counts in both).
Writes summary.csv/.md, formal_tests.csv, replicates.csv and ch3_polarization_checks.png to --out.

Usage (from the repo root):
    python src/scripts/ch3_polarization_checks.py [--n-rep 200] [--n-sim 200] [--n-rep-robust 100]
        [--n-sim-robust 100] [--n-rep-kind 100] [--n-sim-kind 100] [--no-by-kind] [--min-n 5] [--seed 0]
        [--out reports/ch3_checks]
"""

import argparse
import os
import sys
from pathlib import Path
from time import monotonic

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binomtest, wilcoxon
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, os.getcwd())

from src.data.nextml import load_descriptions, load_even_exposure
from src.models import polarization_checks as pc
from src.models import polarization_null as pn
from src.models.project_analysis import mean_interval
from src.utils.stats import zscore_within

GROUPS = pc.GROUPS
OUTCOMES = ["z", "polar_matched", "polar_adjusted"]
DOMINANT = [647, 653, 654]  # `official` ids: shredder, soup tornado, Earth debate (cartoons 648, 654, 655)
EFFECT = 0.014  # positive control: about the observed topical gap
LABELS = {"topical": "All topical", "free": "Free references", "image": "Image-triggered",
          "control_free": "Controls · free", "control_image": "Controls · image-triggered"}


def variants(df):
    """Caption tables for the main analysis and the robustness variants."""
    data, world = pc.world_groups(df)
    strict, _ = pc.world_groups(df, variant="strict")
    out = {"main": data,
           "no_dominant": data[~data.official.isin(DOMINANT)],
           "no_trump": data[~world["tags"]["trump"]],
           "strict": strict}
    for name, d in out.items():  # z is standardised within drawing: recompute after dropping captions
        out[name] = d.assign(z=zscore_within(d.score, d.official))
    return out


def formal_tests(observed):
    """Per outcome and group: drawings, mean, sign test, Wilcoxon signed-rank; Holm across groups."""
    rows = []
    for (outcome, group), diff in observed.groupby(["outcome", "group"], sort=False)["diff"]:
        mean, low, high = mean_interval(diff)
        above = int((diff > 0).sum())
        rows.append({"outcome": outcome, "group": group, "drawings": len(diff), "mean": mean, "low": low,
                     "high": high, "median": diff.median(), "above": above,
                     "p_sign": binomtest(above, int((diff != 0).sum()), 0.5).pvalue,
                     "p_wilcoxon": wilcoxon(diff).pvalue if len(diff) > 1 else np.nan})
    table = pd.DataFrame(rows)
    for column in ["p_sign", "p_wilcoxon"]:
        table[f"{column}_holm"] = table.groupby("outcome")[column].transform(
            lambda p: multipletests(p.fillna(1), method="holm")[1])
    return table


def replicate_means(frame, key):
    """Equal-drawing mean and drawings above plain per replicate/simulation."""
    keys = [c for c in ["mode", "outcome", "group"] if c in frame] + [key]
    out = frame.groupby(keys)["diff"].agg(mean="mean", above=lambda v: int((v > 0).sum()))
    return out.reset_index().rename(columns={key: "rep"})


def run_variant(name, data, args, groups, null_groups, n_rep, n_sim, effect=False):
    """Formal tests, split-vote check and null for one caption table; returns tidy tables.

    Split replicate r, null simulation r and planted simulation r share the r-th child of
    ``SeedSequence(args.seed)`` (common random numbers), so the checks are comparable draw by draw.
    """
    t0 = monotonic()
    observed = pc.observed_diffs(data, groups, min_n=args.min_n)
    tests = formal_tests(observed).assign(variant=name)
    checks = pc.split_vote_check(data, groups, n_rep=n_rep, seed=args.seed, min_n=args.min_n)
    split = pc.summarize_checks(checks, observed).reset_index().assign(variant=name)
    model = pn.fit_null_model(data, seed=args.seed)
    runs = {"null_model": pn.null_check(data, null_groups, n_sim=n_sim, seed=args.seed, min_n=args.min_n,
                                       model=model)}
    if effect:
        runs["null_planted"] = pn.null_check(data, ("topical",), n_sim=n_sim, seed=args.seed, min_n=args.min_n, model=model,
                                            effect=EFFECT)
    null = pd.concat([pn.summarize_null(s, observed).reset_index().assign(check=k) for k, s in runs.items()])
    reps = pd.concat([replicate_means(checks, "rep").rename(columns={"mode": "check"})]
                     + [replicate_means(s, "sim").assign(check=k) for k, s in runs.items()])
    clipped = np.concatenate([s.attrs["clipped"] for s in runs.values()]).mean()
    print(f"{name}: {monotonic() - t0:.0f}s (clipped share {clipped:.4f}, "
          f"calibration gap {model['trace'][-1]:.4f})", flush=True)
    return tests, split, null.assign(variant=name), reps.assign(variant=name)


def summary_table(tests, split, null):
    """One tidy table: variant, check, outcome, group, drawings, mean (low, high), above, p."""
    full = tests.assign(check="full", p=tests.p_wilcoxon_holm)[
        ["variant", "check", "outcome", "group", "drawings", "mean", "low", "high", "above", "p"]]
    sv = split.rename(columns={"mode": "check", "above_median": "above"})[
        ["variant", "check", "outcome", "group", "drawings", "mean", "low", "high", "above", "above_min",
         "above_max"]]
    nl = null.rename(columns={"null_mean": "mean", "null_low": "low", "null_high": "high",
                              "null_pos_median": "above", "p_mean": "p"})[
        ["variant", "check", "outcome", "group", "drawings", "mean", "low", "high", "above", "p", "p_count"]]
    return pd.concat([full, sv, nl], ignore_index=True)


def markdown(table, digits=4):
    """A pipe table without extra dependencies."""
    def cell(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else (f"{v:.{digits}f}" if abs(v) >= 1e-3 or v == 0 else f"{v:.1e}")
        return str(v)
    lines = ["| " + " | ".join(table.columns) + " |", "|" + "---|" * len(table.columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in table.itertuples(index=False)]
    return "\n".join(lines)


def figure(reps, summary, path, outcome="polar_matched"):
    """Observed topical/control gaps against the null and the split-vote replicates (main variant)."""
    from src.utils.project_plots import AMBER, GRAY, INK, LILAC, TEAL, style
    style()
    reps = reps.query("variant == 'main' and outcome == @outcome")
    full = summary.query("variant == 'main' and check == 'full' and outcome == @outcome").set_index("group")
    groups = [g for g in GROUPS if g in full.index]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), sharex=True, sharey=True, layout="constrained")
    panels = [("Null model: no extra divisiveness",
               [("null_model", GRAY, "Null simulation"), ("null_planted", LILAC, f"Null + planted {EFFECT:+.3f}")]),
              ("Split votes: rating and extreme share from disjoint halves",
               [("split", TEAL, "Split halves"), ("same_half", AMBER, "Same half (coupled noise)")])]
    for ax, (title, checks) in zip(axes, panels):
        for j, (check, color, label) in enumerate(checks):
            for i, group in enumerate(groups):
                values = 100 * reps.query("check == @check and group == @group")["mean"]
                if values.empty:
                    continue
                y = i + (j - 0.5) * 0.3
                parts = ax.violinplot(values, [y], orientation="horizontal", widths=0.28, showextrema=False)
                for body in parts["bodies"]:
                    body.set(facecolor=color, edgecolor=color, alpha=0.55)
                ax.plot(np.percentile(values, [2.5, 97.5]), [y, y], color=color, lw=1.5)
            ax.plot([], [], color=color, lw=6, alpha=0.55, label=label)
        ax.scatter(100 * full.loc[groups, "mean"], range(len(groups)), marker="D", s=46, color=INK, zorder=3,
                   label="Observed (full data)")
        ax.axvline(0, color=INK, lw=1, linestyle="--")
        ax.set(title=title, yticks=range(len(groups)),
               yticklabels=[f"{LABELS[g]}\n({int(full.at[g, 'drawings'])} drawings)" for g in groups],
               ylim=(len(groups) - 0.4, -0.6))
        ax.grid(axis="y", visible=False)
        ax.legend(loc="lower right", fontsize=8, frameon=False)
    fig.supxlabel("Extreme-vote share minus plain captions at equal rating (percentage points)", fontsize=10)
    fig.suptitle("Extreme-vote share of topical captions at equal rating: observed vs checks",
                 x=0.02, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.02, -0.03, "Same-rating-bin estimate. Violins: distribution over simulations/replicates of the "
             "equal-drawing mean; lines: 2.5–97.5 percentiles.", ha="left", va="top", fontsize=9, color="#596B78")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--n-rep", type=int, default=200, help="split-vote replicates (main analysis)")
    parser.add_argument("--n-sim", type=int, default=200, help="null simulations (main analysis)")
    parser.add_argument("--n-rep-robust", type=int, default=100, help="split-vote replicates per robustness variant")
    parser.add_argument("--n-sim-robust", type=int, default=100, help="topical null simulations per robustness variant")
    parser.add_argument("--n-rep-kind", type=int, default=100, help="split-vote replicates for the by-kind run")
    parser.add_argument("--n-sim-kind", type=int, default=100, help="null simulations for the by-kind run")
    parser.add_argument("--by-kind", action=argparse.BooleanOptionalAction, default=True,
                        help="also test each topical kind separately")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--min-n", type=int, default=5, help="minimum group captions for a drawing to count")
    parser.add_argument("--out", default="reports/ch3_checks")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    t0 = monotonic()
    df = load_even_exposure()
    df["description"] = df.cartoon.map(load_descriptions().description)
    tables = variants(df)
    sizes = pd.DataFrame({name: d[["plain", *GROUPS]].sum() for name, d in tables.items()}).T
    sizes.insert(0, "captions", [len(d) for d in tables.values()])
    sizes.insert(1, "drawings", [d.official.nunique() for d in tables.values()])
    print(f"data: {monotonic() - t0:.0f}s\n{sizes}", flush=True)

    results = [run_variant("main", tables["main"], args, GROUPS, GROUPS, args.n_rep, args.n_sim, effect=True)]
    for name in ["no_dominant", "no_trump", "strict"]:
        results.append(run_variant(name, tables[name], args, GROUPS, ("topical",),
                                   args.n_rep_robust, args.n_sim_robust))
    if args.by_kind:  # its own Holm family: the three kinds
        results.append(run_variant("main_by_kind", tables["main"], args, pc.KINDS, pc.KINDS,
                                   args.n_rep_kind, args.n_sim_kind))
    tests, split, null, reps = (pd.concat(parts, ignore_index=True) for parts in zip(*results))
    first = ["variant", "outcome", "group"]
    tests = tests[first + [c for c in tests if c not in first]]
    summary = summary_table(tests, split, null)

    tests.to_csv(out / "formal_tests.csv", index=False)
    summary.to_csv(out / "summary.csv", index=False)
    reps.to_csv(out / "replicates.csv", index=False)
    figure(reps, summary, out / "ch3_polarization_checks.png")

    minutes = (monotonic() - t0) / 60
    topical = summary.query("group == 'topical' and outcome != 'z'").sort_values(["outcome", "variant", "check"])
    sections = [
        "# Chapter 3 polarization checks",
        f"Seed {args.seed}; split-vote replicates {args.n_rep} (robustness {args.n_rep_robust}); null simulations "
        f"{args.n_sim} (robustness {args.n_sim_robust}, topical only); by kind {args.n_rep_kind}/{args.n_sim_kind} "
        f"(on: {args.by_kind}); positive control {EFFECT:+.3f}; "
        f"min_n {args.min_n}; runtime {minutes:.1f} min.",
        "Differences are group minus plain captions of the same drawing, averaged with equal drawing weights. "
        "`full`: observed; `p` = Holm-adjusted Wilcoxon (two-sided, across the five groups within an outcome). "
        "`split`/`same_half`: mean and 2.5–97.5 percentiles over replicates, `above` = median drawings > 0 "
        "(`above_min`–`above_max` over replicates). `main_by_kind`: Holm across the three topical kinds. "
        "`null_model`: null distribution of the mean (`null_planted`: with the planted topical effect); "
        "`p` = one-sided share of null means ≥ observed, `p_count` the same for drawings above plain.",
        "## Caption counts", markdown(sizes.reset_index(names="variant"), 0),
        "## Formal tests (full data)",
        markdown(tests[["variant", "outcome", "group", "drawings", "mean", "median", "above", "p_sign",
                        "p_wilcoxon", "p_sign_holm", "p_wilcoxon_holm"]]),
        "## Topical captions: all checks", markdown(topical),
        "## All groups, main variant", markdown(summary.query("variant == 'main'")),
    ]
    if args.by_kind:
        sections += ["## By topical kind (main variant)", markdown(summary.query("variant == 'main_by_kind'"))]
    (out / "summary.md").write_text("\n\n".join(sections) + "\n")
    print(f"total: {minutes:.1f} min -> {out}")


if __name__ == "__main__":
    main()
