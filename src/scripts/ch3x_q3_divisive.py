"""Chapter 3 extension, Q3: are topical captions more divisive at equal rating? (whole archive)

Usage (from the repo root):
    python -m src.scripts.ch3x_q3_divisive            # full run, writes reports/ch3_extension/q3_divisive/
    python -m src.scripts.ch3x_q3_divisive --quick    # smoke run on ~70 contests, to q3_divisive/quick/

Outputs (no randomness: every estimate is deterministic):
  per_cartoon.csv    sample (vote20 = primary >= 20 votes, all = no vote filter, descriptive) x estimator
                     (matched = primary, adjusted, vote_weighted) x group, one row per cartoon
  summary.csv        mean over cartoons, t-interval, p, sign count, DerSimonian-Laird random effects;
                     rows all / regime / epoch / anchor / anchor+510-519 / core window 635-659
  drop_by_regime.csv, drop_by_decile.csv   share of captions dropped by the >= 20-vote rule
  bin_profile.csv    topical vs plain extreme share per within-contest score bin (primary sample)
  confirmation.csv   the design's Q3 criteria belonging to this analysis
  posthoc_checks.csv POST HOC: 40-bin estimate and a top-bin score-balance check (not in the design)
  tables.md          markdown versions of the main tables
  fig_q3_forest, fig_q3_over_time, fig_q3_bins (.png and .svg)
"""

import argparse
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from statsmodels.nonparametric.smoothers_lowess import lowess

from src.models import ch3x_effects as fx
from src.models import ch3x_q3_divisive as q3

OUT = os.path.join("reports", "ch3_extension", "q3_divisive")
CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
TOPICAL, PLAIN, DARK = "#E07A5F", "#8D99AE", "#3D405B"
REGIME_SHADE = {"U": "#E9EEF5", "A1": "#FBF3E4", "A2": "#FFFFFF", "A3": "#EEF6F1"}
EPOCHS = {"P0": "2016 campaign", "P1": "Trump early", "P2": "Trump late", "P3": "COVID acute",
          "P4": "vaccines, reopening", "P5": "2022", "P6": "2023-24"}
REGIMES = {"U": "uniform", "A1": "LilUCB", "A2": "KL-LUCB", "A3": "floor + boosted top"}


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def load(quick):
    contests = pd.read_csv(CONTESTS)
    contests = contests[contests["excluded"].isna() | (contests["excluded"].astype(str).str.lower() == "false")]
    d = q3.slim(fx.load_captions())
    if quick:
        keep = set(contests["cartoon"].iloc[::8]) | set(q3.ANCHOR)
        contests = contests[contests["cartoon"].isin(keep)]
        d = d[d["cartoon"].isin(keep)]
    d = d[d["official"].isin(contests["official"])]
    return d, contests.reset_index(drop=True)


def drop_tables(d, contests):
    """Share dropped by the >= 20-vote rule by regime and by regime x within-contest score decile.
    ``subset`` = 'all contests' (design) or 'without low_votes (post hoc)': the second separates the
    incomplete low-vote snapshots from what adaptive allocation does (added after seeing the first)."""
    reg = contests.set_index("official")["regime"]
    low = contests.set_index("official")["low_votes"].astype(bool)
    decile = q3.score_decile(d)
    regimes, decs = [], []
    for name, keep in [("all contests", np.ones(len(d), bool)),
                       ("without low_votes (post hoc)", ~d["official"].map(low).to_numpy())]:
        sub, dec = d[keep], decile[keep]
        regime = sub["official"].map(reg).to_numpy()
        regimes.append(q3.drop_shares(sub, regime).rename_axis("regime").reset_index().assign(subset=name))
        decs.append(q3.drop_shares(sub, dec).rename_axis("decile").reset_index().assign(regime="all", subset=name))
        for r in sorted(set(regime)):
            m = regime == r
            decs.append(q3.drop_shares(sub[m], dec[m]).rename_axis("decile").reset_index().assign(regime=r, subset=name))
    by_regime, by_decile = pd.concat(regimes, ignore_index=True), pd.concat(decs, ignore_index=True)
    front = ["subset", "regime"]
    return (by_regime[front + [c for c in by_regime.columns if c not in front]],
            by_decile[front + [c for c in by_decile.columns if c not in front]])


def fmt(v, digits=2, pp=False):
    if pd.isna(v):
        return ""
    return f"{100 * v:+.{digits}f}" if pp else f"{v:.{digits}f}"


def md_summary(s, title):
    lines = [f"**{title}** (pp; t-interval over cartoons; RE = DerSimonian-Laird)", "",
             "| row | cartoons | mean | 95% CI | p | above 0 | RE mean | RE p |", "|---|---|---|---|---|---|---|---|"]
    for _, r in s.iterrows():
        label = r["level"] if r["split"] in ("all", "subset") else f"{r['split']} {r['level']}"
        ci = f"[{fmt(r.get('low'), pp=True)}, {fmt(r.get('high'), pp=True)}]"
        above = "" if pd.isna(r.get("above")) else f"{int(r['above'])}/{int(r['cartoons'])}"
        p = "" if pd.isna(r.get("p")) else f"{r['p']:.2g}"
        rep = "" if pd.isna(r.get("re_p")) else f"{r['re_p']:.2g}"
        lines.append(f"| {label} | {int(r['cartoons'])} | {fmt(r['mean'], pp=True)} | {ci} | {p} | {above} | "
                     f"{fmt(r.get('re_mean'), pp=True)} | {rep} |")
    return "\n".join(lines) + "\n"


def md_frame(df, pct_cols=(), digits=3):
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if c in pct_cols and pd.notna(v):
                cells.append(f"{100 * v:.1f}%")
            elif isinstance(v, (float, np.floating)):
                cells.append("" if pd.isna(v) else (f"{v:.0f}" if float(v).is_integer() else f"{v:.{digits}f}"))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def pick(summary, sample="vote20", estimator="matched", group="topical"):
    return summary[(summary["sample"] == sample) & (summary["estimator"] == estimator)
                   & (summary["group"] == group)]


def fig_forest(summary, path):
    s, a = pick(summary), pick(summary, sample="all")
    order = [("all", "all"), *[("regime", r) for r in REGIMES], *[("epoch", e) for e in EPOCHS],
             ("subset", "anchor"), ("subset", "anchor+510-519")]
    labels = (["All usable cartoons"] + [f"{r} ({REGIMES[r]})" for r in REGIMES]
              + [f"{e} ({EPOCHS[e]})" for e in EPOCHS]
              + ["Uniform anchor (635-659, 540)", "Anchor + 510-519 (sensitivity)"])
    fig, ax = plt.subplots(figsize=(7.5, 6.6))
    for i, (split, level) in enumerate(order):
        y = -i
        for frame, off, hollow in [(s, 0.12, False), (a, -0.18, True)]:
            r = frame[(frame["split"] == split) & (frame["level"] == level)]
            if r.empty or pd.isna(r["mean"].iloc[0]):
                continue
            r = r.iloc[0]
            col = DARK if level.startswith("anchor") else TOPICAL
            col = PLAIN if hollow else col
            ax.plot([100 * r["low"], 100 * r["high"]], [y + off] * 2, color=col, lw=2 if not hollow else 1.2)
            ax.plot(100 * r["mean"], y + off, "o", ms=7 if not hollow else 5, mfc="white" if hollow else col, mec=col)
            if not hollow:
                ax.plot(100 * r["re_mean"], y + off, "D", ms=4, mfc="white", mec=DARK, mew=0.8)
                ax.text(1.02, y + off, f"n={int(r['cartoons'])}",
                        transform=ax.get_yaxis_transform(), va="center", fontsize=8, color="0.35")
    for y in (-0.5, -4.5, -11.5):
        ax.axhline(y, color="0.85", lw=0.8)
    ax.axhspan(-12.5, -11.5, color="#F4F1DE", zorder=-1)
    ax.axvline(0, color="0.3", lw=0.8)
    ax.set_yticks([-i for i in range(len(order))], labels)
    for t in ax.get_yticklabels():
        if t.get_text().startswith("Uniform anchor"):
            t.set_fontweight("bold")
    ax.set_xlabel("Topical minus plain extreme-vote share at equal rating (pp)")
    ax.set_title("Q3: topical captions get more extreme votes at equal rating", fontsize=11)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="o", color=TOPICAL, label="Mean over cartoons, 95% t-interval (>= 20 votes)"),
               Line2D([], [], marker="D", ls="", mfc="white", mec=DARK, label="Random-effects mean"),
               Line2D([], [], marker="o", color=PLAIN, mfc="white", label="All captions, no vote filter (descriptive)")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.45, -0.25), ncol=1, fontsize=8, frameon=False)
    sns.despine(ax=ax)
    save(fig, path)


def regime_runs(contests):
    c = contests.sort_values("cartoon")
    runs, start, prev, reg = [], None, None, None
    for cart, r in zip(c["cartoon"], c["regime"]):
        if r != reg:
            if reg is not None:
                runs.append((start, prev, reg))
            start, reg = cart, r
        prev = cart
    runs.append((start, prev, reg))
    return runs


def fig_over_time(pc, contests, summary, path):
    g = pc[(pc["sample"] == "vote20") & (pc["estimator"] == "matched") & (pc["group"] == "topical")].sort_values("cartoon")
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for lo, hi, reg in regime_runs(contests):
        ax.axvspan(lo - 0.5, hi + 0.5, color=REGIME_SHADE[reg], zorder=0, lw=0)
    y = 100 * g["diff"]
    lo_, hi_ = np.nanpercentile(y, [1, 99])
    pad = 0.15 * (hi_ - lo_)
    ylim = (lo_ - pad, hi_ + pad)
    size = 8 + 40 * np.sqrt(g["n_group"] / g["n_group"].max())
    anc = g["anchor"].to_numpy()
    ax.scatter(g["cartoon"][~anc], y.clip(*ylim)[~anc], s=size[~anc], color=TOPICAL, alpha=0.6, lw=0, zorder=2,
               label="Cartoon (size ~ topical captions)")
    ax.scatter(g["cartoon"][anc], y.clip(*ylim)[anc], s=size[anc], color=TOPICAL, alpha=0.9, ec=DARK, lw=1.1,
               zorder=3, label="Uniform anchor (635-659, 540)")
    sm = lowess(y, g["cartoon"], frac=0.25, return_sorted=True)
    ax.plot(sm[:, 0], sm[:, 1], color=DARK, lw=2, zorder=4, label="LOWESS smoother (frac 0.25)")
    pooled = pick(summary)
    pooled = 100 * pooled[pooled["split"] == "all"]["mean"].iloc[0]
    ax.axhline(0, color="0.3", lw=0.8)
    ax.axhline(pooled, color=TOPICAL, lw=1, ls="--", label=f"Pooled mean {pooled:+.2f} pp")
    ax.set_ylim(*ylim)
    for lo, hi, reg in regime_runs(contests):
        if hi - lo >= 8:
            ax.text((lo + hi) / 2, ylim[1] - 0.04 * (ylim[1] - ylim[0]), reg, ha="center", va="top", fontsize=9,
                    color="0.35")
    ax.set_xlabel("Cartoon number (shading: vote-allocation regime U / A1 / A2 / A3)")
    ax.set_ylabel("Topical - plain extreme share (pp)")
    ax.set_title("Per-cartoon matched difference over time (captions with >= 20 votes; "
                 "y clipped to the 1st-99th percentile)", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=4, frameon=False)
    sns.despine(ax=ax)
    save(fig, path)


def fig_bins(profile, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={"width_ratios": [1.3, 1]})
    x = profile["bin"]
    ax = axes[0]
    for col, se, colour, label in [("group", "se_group", TOPICAL, "Topical"), ("plain", "se_plain", PLAIN, "Plain")]:
        ax.fill_between(x, 100 * (profile[col] - 1.96 * profile[se]), 100 * (profile[col] + 1.96 * profile[se]),
                        color=colour, alpha=0.2, lw=0)
        ax.plot(x, 100 * profile[col], "o-", color=colour, ms=4, label=label)
    ax.set_xlabel("Within-cartoon score bin (1 = lowest rated 5%)")
    ax.set_ylabel("Extreme-vote share (%)")
    ax.set_title("Mean over cartoons, per score bin", fontsize=10)
    ax.legend(frameon=False)
    ax = axes[1]
    ax.axhline(0, color="0.3", lw=0.8)
    ax.errorbar(x, 100 * profile["diff"], yerr=196 * profile["se_diff"], fmt="o", color=TOPICAL, ms=4, capsize=2)
    ax.set_xlabel("Within-cartoon score bin")
    ax.set_ylabel("Topical - plain (pp), 95% CI")
    ax.set_title("Difference per bin", fontsize=10)
    for a in axes:
        a.set_xticks([1, 5, 10, 15, 20])
        sns.despine(ax=a)
    fig.suptitle("Topical vs plain extreme-vote share at equal rating, all usable cartoons (>= 20 votes)",
                 fontsize=11)
    fig.tight_layout()
    save(fig, path)


def posthoc_checks(v):
    """POST HOC (added after seeing the bin profile, not in the design): is the large top-bin
    difference a within-bin score imbalance? (a) primary estimator with 40 bins instead of 20;
    (b) in the top score bin (5%) of each cartoon, extreme share on score + topical with contest
    fixed effects (demeaned least squares), compared with the raw top-bin difference."""
    rows = []
    r = fx.summarize(fx.matched_diffs(v, "topical", bins=40))
    rows.append(dict(check="matched, 40 bins (topical, >= 20 votes)", cartoons=r["cartoons"], value=r["mean"],
                     low=r["low"], high=r["high"]))
    d = v.loc[v["topical"] | v["plain"], ["official", "score", "polar", "topical"]]
    n = d.groupby("official")["topical"].transform("sum")
    d = d[n >= fx.MIN_N]
    pct = d.groupby("official")["score"].rank(method="first", pct=True)
    top = d[pct > 0.95].astype({"topical": float})
    dm = top[["score", "polar", "topical"]] - top.groupby("official")[["score", "polar", "topical"]].transform("mean")
    coef = np.linalg.lstsq(dm[["score", "topical"]].to_numpy(), dm["polar"].to_numpy(), rcond=None)[0]
    raw = top.groupby(["official", "topical"])["polar"].mean().unstack().dropna()
    rows.append(dict(check="top 5% bin: raw topical - plain, mean over cartoons", cartoons=len(raw),
                     value=(raw[1.0] - raw[0.0]).mean()))
    rows.append(dict(check="top 5% bin: topical coefficient with linear score adjustment (contest FE)",
                     cartoons=top["official"].nunique(), value=coef[1]))
    return pd.DataFrame(rows)


def save(fig, path):
    for ext in ("png", "svg"):
        fig.savefig(f"{path}.{ext}", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="smoke run on a subset of contests")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or (os.path.join(OUT, "quick") if args.quick else OUT)
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    sns.set_theme(style="white", context="notebook")

    d, contests = load(args.quick)
    log(f"{len(d):,} captions, {d['official'].nunique()} contests")

    by_regime, by_decile = drop_tables(d, contests)
    by_regime.to_csv(os.path.join(out, "drop_by_regime.csv"), index=False)
    by_decile.to_csv(os.path.join(out, "drop_by_decile.csv"), index=False)

    frames = []
    for sample, frame in [("vote20", fx.vote_sample(d)), ("all", d)]:
        log(f"sample {sample}: {len(frame):,} captions")
        frames.append(q3.per_cartoon(frame, contests, sample))
    pc = pd.concat(frames, ignore_index=True)
    pc.to_csv(os.path.join(out, "per_cartoon.csv"), index=False)

    log("summaries")
    summary = q3.summary_table(pc, contests)
    summary.to_csv(os.path.join(out, "summary.csv"), index=False)
    conf = q3.confirmation(summary)
    pd.Series(conf).to_frame("value").to_csv(os.path.join(out, "confirmation.csv"))

    profile = q3.bin_profile(fx.vote_sample(d))
    profile.to_csv(os.path.join(out, "bin_profile.csv"), index=False)

    posthoc_checks(fx.vote_sample(d)).to_csv(os.path.join(out, "posthoc_checks.csv"), index=False)

    log("figures")
    fig_forest(summary, os.path.join(out, "fig_q3_forest"))
    fig_over_time(pc, contests, summary, os.path.join(out, "fig_q3_over_time"))
    fig_bins(profile, os.path.join(out, "fig_q3_bins"))

    with open(os.path.join(out, "tables.md"), "w") as f:
        f.write("# Q3 tables (generated by src/scripts/ch3x_q3_divisive.py)\n\n")
        for sample, est, title in [("vote20", "matched", "Primary: matched bins, >= 20 votes, topical"),
                                   ("vote20", "adjusted", "Secondary: within-contest quadratic, >= 20 votes, topical"),
                                   ("vote20", "vote_weighted", "Secondary: vote-weighted bins, >= 20 votes, topical"),
                                   ("all", "matched", "Descriptive: matched bins, ALL captions, topical")]:
            f.write(md_summary(pick(summary, sample, est), title) + "\n")
        for sample in ("vote20", "all"):
            rows = summary[(summary["sample"] == sample) & (summary["split"] == "all")]
            rows = rows.assign(split="group", level=rows["group"] + " / " + rows["estimator"])
            f.write(md_summary(rows, f"All groups, all usable cartoons ({sample})") + "\n")
            rows = summary[(summary["sample"] == sample) & (summary["level"] == "anchor")]
            rows = rows.assign(split="group", level=rows["group"] + " / " + rows["estimator"])
            f.write(md_summary(rows, f"All groups, uniform anchor ({sample})") + "\n")
        f.write("**Share of captions dropped by the >= 20-vote rule, by regime**\n\n")
        f.write(md_frame(by_regime, pct_cols=("share", "share_topical", "share_plain")) + "\n")
        for name, sub in by_decile.groupby("subset", sort=False):
            f.write(f"**Share dropped by within-contest score decile (1 = lowest rated), {name}**\n\n")
            wide = sub.pivot(index="decile", columns="regime", values="share")
            f.write(md_frame(wide.reset_index(), pct_cols=tuple(wide.columns)) + "\n")
            f.write(f"**Share dropped by within-contest score decile, all regimes, topical vs plain, {name}**\n\n")
            pooled = sub[sub["regime"] == "all"][["decile", "n", "share", "n_topical", "share_topical",
                                                  "n_plain", "share_plain"]]
            f.write(md_frame(pooled, pct_cols=("share", "share_topical", "share_plain")) + "\n")
        f.write("**Bin profile (primary sample, topical): extreme share and within-bin score balance**\n\n")
        f.write(md_frame(profile[["bin", "cartoons", "group", "plain", "diff", "se_diff", "score_diff"]], digits=4) + "\n")
        f.write("**Confirmation (this agent's part)**\n\n")
        f.write(md_frame(pd.Series(conf).to_frame("value").reset_index()) + "\n")
    log(f"done in {time.time() - t0:.0f} s -> {out}")


if __name__ == "__main__":
    main()
