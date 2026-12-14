"""Chapter 3, RQ6: do caption references follow Wikipedia attention, beyond what the drawing prompts?

For every topic of the frozen lexicon with a Wikipedia article this computes Spearman rho between its
caption share per contest and the mean daily views of the article in the contest's submission window,
on all contests (`all`) and without the contests where the topic is image-triggered (`free`, primary).
p-values: naive Spearman (assumes independent windows), rotation test over every circular shift of
the daily views (primary) and IAAFT surrogates (secondary); Holm within topical topics and within the
controls. Also: a pooled test per kind (one common rotation), the lag profile (views -4..+4 weeks
around the window), the mismatch placebo (shares against other topics' views) and a calibration
simulation on independent synthetic series. Uses the cached Wikipedia views only (reports downloads).
Writes summary.csv, pooled.csv, summary.md and ch3_attention_test.png to --out.

Usage (from the repo root):
    python src/scripts/ch3_attention_test.py [--n-surrogates 1999] [--calibration-reps 200]
        [--min-captions 20] [--min-contests 3] [--seed 0] [--out reports/ch3_checks/attention]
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

sys.path.insert(0, os.getcwd())

from src.data import wikipedia
from src.data.nextml import load_descriptions, load_even_exposure
from src.models import attention_test as at
from src.models import project_analysis as analysis
from src.utils.project_plots import GRAY, INK, SOFT_DIVERGING, TEAL

START, END = "2018-10-01", "2019-04-30"  # range of the cached daily pageviews
LAGS = range(-4, 5)
FAMILY = {"news_event": "topical", "persistent_politics": "topical", "persistent_issue": "topical",
          "pop_culture": "control", "brand": "control"}


def cache_files():
    """Number of files in the Wikipedia cache (to report any download)."""
    root = Path(wikipedia.CACHE)
    return sum(1 for f in root.rglob("*") if f.is_file()) if root.exists() else 0


def lag_columns(share, daily, windows, table, image_pairs):
    """Lag profile of every topic with views, per scope, as columns ``lag_-4`` ... ``lag_+4``."""
    rows = []
    for row in table[table.has_views].itertuples():
        keep = at.kept_contests(share.columns, row.topic, image_pairs, row.scope)
        profile = at.lag_profile(share.loc[row.topic, keep], daily[row.topic], windows.loc[keep], LAGS)
        rows.append({"topic": row.topic, "scope": row.scope, **{f"lag_{k:+d}": v for k, v in profile.items()}})
    return pd.DataFrame(rows)


def mismatch_columns(share, window_views, table, image_pairs):
    """Mismatch placebo per (topic, scope): median and 95th percentile of rho with other topics' views,
    and the share of mismatched rho at least as large as the matched one. Returns (columns, long table)."""
    rows, long = [], []
    for scope in at.SCOPES:
        part = table[(table.scope == scope) & table.has_views].set_index("topic")
        contests = {t: at.kept_contests(share.columns, t, image_pairs, scope) for t in part.index}
        rhos = at.mismatch_rhos(share, window_views, contests).assign(scope=scope)
        long.append(rhos)
        for topic, r in rhos.groupby("share_topic").rho:
            rows.append({"topic": topic, "scope": scope, "mismatch_median": r.median(),
                         "mismatch_q95": r.quantile(0.95), "mismatch_ge_obs": (r >= part.at[topic, "rho"]).mean()})
    return pd.DataFrame(rows), pd.concat(long)


def pooled(share, daily, windows, table, image_pairs):
    """Pooled rotation test (mean rho, one common shift) per scope for news events, all topical, controls."""
    rows = []
    for scope in at.SCOPES:
        ok = table[(table.scope == scope) & table.testable]
        sets = {"news events": ok[ok.kind == "news_event"], "all topical": ok[ok.family == "topical"],
                "controls": ok[ok.family == "control"]}
        for name, part in sets.items():
            if part.empty:
                continue
            contests = {t: at.kept_contests(share.columns, t, image_pairs, scope) for t in part.topic}
            rows.append({"scope": scope, "family": name, "members": ", ".join(part.topic),
                         **at.pooled_shift_test(share, daily, windows, list(part.topic), contests)})
    return pd.DataFrame(rows)


def figure(table, path):
    """Left: observed rho (free scope) against the rotation-null 5-95% interval; controls in gray.
    Right: lag profile heat map of the same topics."""
    t = table[(table.scope == "free") & table.testable].copy()
    t["order"] = t.family.eq("control").astype(int)
    t = t.sort_values(["order", "rho"], ascending=[False, True]).reset_index(drop=True)
    fig, (ax, axh) = plt.subplots(1, 2, figsize=(12, 0.42 * len(t) + 1.8), width_ratios=[1, 1.25])
    for i, r in t.iterrows():
        color = GRAY if r.family == "control" else TEAL
        ax.plot([r.shift_q05, r.shift_q95], [i, i], color=color, lw=6, alpha=0.35, solid_capstyle="round")
        ax.scatter(r.rho, i, s=60, zorder=3, color="white" if r.family == "control" else color,
                   edgecolor=color, linewidth=2)
        ax.text(1.02, i, f"p={r.p_shift:.2f}", va="center", fontsize=8.5, color=INK,
                transform=ax.get_yaxis_transform())
    labels = [analysis.TOPIC_LABELS.get(x, x) + (" (control)" if f == "control" else "")
              for x, f in zip(t.topic, t.family)]
    ax.set_yticks(range(len(t)), labels, fontsize=9)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlim(-1, 1)
    ax.set_xlabel("Spearman ρ: caption share vs window views")
    ax.set_title("Observed ρ (dot) vs rotation null 5–95% (bar)", loc="left", fontsize=10.5)
    lags = [c for c in t.columns if c.startswith("lag_")]
    heat = t.set_index(pd.Index(labels))[lags]
    heat.columns = [c.replace("lag_", "") for c in lags]
    axh.imshow(heat.to_numpy(dtype=float), cmap=SOFT_DIVERGING, vmin=-1, vmax=1, aspect="auto")
    for (i, j), v in np.ndenumerate(heat.to_numpy(dtype=float)):
        axh.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.5, color=INK,
                 fontweight="bold" if heat.columns[j] == "+0" else "normal")
    axh.set_xticks(range(len(heat.columns)), heat.columns, fontsize=8.5)
    axh.set_yticks(range(len(heat)), [""] * len(heat))
    axh.set_ylim(len(heat) - 0.5, -0.5)
    ax.set_ylim(len(t) - 0.5, -0.5)
    axh.set_xlabel("Views shifted by k weeks (negative = before the window, positive = after)")
    axh.set_title("Lag profile: ρ with views k weeks away", loc="left", fontsize=10.5)
    axh.grid(False)
    fig.suptitle("Do caption references follow Wikipedia attention? (image-triggered contests excluded)",
                 x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def md_table(frame, digits=3):
    """Markdown table with rounded floats."""
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else f"{v:.{digits}f}"
        return str(v)
    lines = ["| " + " | ".join(map(str, frame.columns)) + " |", "|" + "---|" * frame.shape[1]]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in frame.itertuples(index=False)]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--n-surrogates", type=int, default=1999, help="IAAFT surrogates per topic")
    parser.add_argument("--calibration-reps", type=int, default=200, help="synthetic pairs per series type")
    parser.add_argument("--min-captions", type=int, default=20)
    parser.add_argument("--min-contests", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", default="reports/ch3_checks/attention")
    args = parser.parse_args()
    began, files_before = monotonic(), cache_files()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    df = load_even_exposure()
    df["description"] = df.cartoon.map(load_descriptions().description)
    _, world = analysis.world_tags(df)
    windows, share, pairs, kinds = world["windows"], world["share"], world["image_pairs"], world["kinds"]
    counts = world["tags"].groupby(world["official"]).sum().T[windows.index]
    daily = at.daily_views(world["lexicon"], START, END, analysis.SHUTDOWN_TITLE)
    window_views = pd.DataFrame(at.window_matrix(daily.index, windows) @ daily.to_numpy(),
                                index=windows.index, columns=daily.columns)
    reference = analysis.topic_attention(world, START, END) * 1e3
    assert np.allclose(window_views, reference[window_views.columns]), "window means differ from topic_attention"

    table = at.topic_tests(share, counts, daily, windows, pairs, kinds, n_surrogates=args.n_surrogates,
                           seed=args.seed, min_captions=args.min_captions, min_contests=args.min_contests)
    table = at.add_holm(table, kinds.map(FAMILY))
    table = table.merge(lag_columns(share, daily, windows, table, pairs), on=["topic", "scope"], how="left")
    mismatch, mismatch_long = mismatch_columns(share, window_views, table, pairs)
    table = table.merge(mismatch, on=["topic", "scope"], how="left")
    pooled_table = pooled(share, daily, windows, table, pairs)
    calibration = at.false_positive_rates(daily.index, windows, reps=args.calibration_reps, seed=args.seed)
    downloads = cache_files() - files_before
    table.to_csv(out / "summary.csv", index=False)
    pooled_table.to_csv(out / "pooled.csv", index=False)
    figure(table, out / "ch3_attention_test.png")
    runtime = (monotonic() - began) / 60

    keep_cols = ["topic", "kind", "contests", "captions", "nonzero", "rho", "p_naive", "p_shift", "p_shift_holm",
                 "shift_q95", "p_iaaft", "p_iaaft_holm", "high_runs", "high_runs_iaaft", "lag_-1", "lag_+0",
                 "lag_+1", "lag_+2", "mismatch_median", "mismatch_ge_obs"]
    free = table[(table.scope == "free") & table.testable]
    scopes = table[table.has_views].pivot(index="topic", columns="scope", values=["rho", "p_shift", "testable"])
    scopes.columns = [f"{a}_{b}" for a, b in scopes.columns]
    scopes = scopes.reindex(table.topic.unique()).dropna(how="all").reset_index()
    untestable = table[(table.scope == "free") & ~table.testable]
    mm = mismatch_long[mismatch_long.scope == "free"]
    first_window, last_window = windows.sub_start.min().date(), windows.submission_end.max().date()
    text = [
        "# Chapter 3, RQ6: do caption references follow Wikipedia attention?",
        "",
        f"Seed {args.seed}; pageview cache {START} to {END} ({len(daily)} days, {daily.shape[1]} topic series); "
        f"{len(windows)} submission windows {first_window} to {last_window}; rotation null = all "
        f"{len(daily) - 1} circular shifts (p floor 1/{len(daily)}); IAAFT {args.n_surrogates} surrogates; "
        f"testable = at least {args.min_captions} captions in at least {args.min_contests} of the contests used; "
        f"calibration {args.calibration_reps} synthetic pairs per series type; downloads {downloads}; "
        f"runtime {runtime:.1f} min.",
        "",
        "rho: Spearman between caption share per contest and mean daily views in its submission window. "
        "`free` drops the contests where the topic is image-triggered (primary); `all` keeps them. All p-values "
        "are one-sided (rho > 0). `p_shift`: rotation test (primary); `p_iaaft`: IAAFT surrogates (secondary; "
        "trust it only when `high_runs_iaaft` is close to `high_runs`, the number of attention episodes); "
        "`p_naive`: textbook Spearman test, which ignores autocorrelation. Holm within topical topics and "
        "within controls, per scope. `shift_q95`: rho needed for p_shift <= 0.05. `lag_k`: rho with views k "
        "weeks after the window. `mismatch_ge_obs`: share of other topics' view series that give at least the "
        "same rho with this topic's shares.",
        "",
        "## Calibration (false-positive rate at alpha = 0.05, independent synthetic series)",
        "",
        "`rotation_far_only` drops shifts under 8 weeks (the initially proposed design): it is anti-conservative "
        "and is not used.",
        "",
        md_table(calibration),
        "",
        "## Testable topics, image-triggered contests excluded (`free`)",
        "",
        md_table(free[keep_cols]),
        "",
        "## Effect of the image-trigger exclusion (all topics with an article)",
        "",
        md_table(scopes),
        "",
        "## Pooled rotation test (mean rho, one common shift for all members)",
        "",
        md_table(pooled_table.drop(columns="n_shifts")),
        "",
        "## Mismatch placebo (shares of one topic vs views of every other topic, `free`)",
        "",
        f"All pairs: n = {len(mm)}, median rho = {mm.rho.median():.3f}, 90th percentile = "
        f"{mm.rho.quantile(0.9):.3f}, 95th percentile = {mm.rho.quantile(0.95):.3f}, max = {mm.rho.max():.3f}. "
        "Top mismatched pairs:",
        "",
        md_table(mm.nlargest(8, "rho")[["share_topic", "views_topic", "rho"]]),
        "",
        "## Not testable (`free`)",
        "",
        md_table(untestable[["topic", "kind", "contests", "captions", "nonzero", "has_views"]]),
        "",
    ]
    (out / "summary.md").write_text("\n".join(text))
    print(f"Wrote {out}/summary.csv, pooled.csv, summary.md, ch3_attention_test.png; downloads {downloads}; "
          f"runtime {runtime:.1f} min.")


if __name__ == "__main__":
    main()
