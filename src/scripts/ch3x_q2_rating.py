"""Chapter 3 extension, Q2 "are topical captions better rated?" (all outputs of reports/ch3_extension/q2_rating/).

Usage: python -m src.scripts.ch3x_q2_rating [--out DIR] [--quick]
About 30 s (10,000 finalist permutations, seed 2026); ``--quick`` uses 1,000 permutations and no figures.
Design: docs/ch3_extension_design.md (Q2 and change log). Numbers for summary.md are in tables.md.
"""

import argparse
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.data.nextml import load_official  # noqa: E402
from src.models import ch3x_effects as fx  # noqa: E402
from src.models import ch3x_groups  # noqa: E402
from src.models import ch3x_q2_rating as q2  # noqa: E402

OUT = os.path.join("reports", "ch3_extension", "q2_rating")
CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
TAGS = os.path.join("data", "interim", "ch3_extension", "tags_default.pkl")
SEED, N_PERM = 2026, 10000
COLOURS = dict(topical="#E07A5F", plain="#8D99AE", image="#3D405B", free="#F2CC8F", control="#81B29A")
ANCHOR_GROUPS = ("topical", "image", "free", "control")
STAT_COLS = ["cartoons", "mean", "low", "high", "p", "above", "re_mean", "re_se", "tau2", "re_p"]
PH_COLS = ["share_group", "share_plain", "ph_re_mean", "ph_re_se", "ph_re_p"]  # post hoc columns


def md_table(df, digits=4):
    """Markdown table by hand (no tabulate)."""
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else (f"{v:.{digits}f}" if abs(v) >= 1e-3 or v == 0 else f"{v:.2e}")
        return str(v)
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def per_cartoon_frame(diffs, contests, **extra):
    """Long per-cartoon table (one row per group x cartoon) with contest attributes."""
    attrs = contests.set_index("official")[["cartoon", "regime", "epoch", "low_votes"]]
    rows = [p.assign(group=g, **extra).join(attrs) for g, p in diffs.items()]
    return pd.concat(rows).reset_index()


def sensitivity_rows(rf, d, contests, tags, lexicon):
    """Topical top-decile difference under the design's sensitivity runs (overall summary)."""
    low = set(contests.loc[contests["low_votes"].astype(bool), "official"])
    rows, per_rows = [], []

    def add(name, per, note):
        rows.append(dict(variant=name, note=note, **fx.summarize(per).to_dict()))
        per_rows.append(per.assign(variant=name))

    base = fx.top_share_diffs(rf, "topical")
    add("primary (top 10%)", base, "pre-registered")
    add("without low_votes contests", base[~base.index.isin(low)], "pre-registered")
    wiki = [t for t, s in lexicon.items() if s.get("source") == "wiki"]
    flags = q2.flags_without(d, tags, wiki, lexicon=lexicon)
    sub = rf[["official", "shrunk"]].assign(topical=flags["topical"].to_numpy()[rf.index],
                                           plain=flags["plain"].to_numpy()[rf.index])
    add("without source-wiki topics", fx.top_share_diffs(sub, "topical"),
        f"pre-registered; {len(wiki)} topics dropped, their captions become plain")
    add("topical_all (confirmatory + exploratory)", fx.top_share_diffs(rf, "topical_all"), "pre-registered")
    add("top 5% cut-off", fx.top_share_diffs(rf, "topical", top=0.05), "descriptive, not pre-registered")
    add("top 25% cut-off", fx.top_share_diffs(rf, "topical", top=0.25), "descriptive, not pre-registered")
    return pd.DataFrame(rows), pd.concat(per_rows).reset_index()


def forest(ax, table, colour, title):
    """Horizontal t-intervals, top to bottom in table order (``colour``: one colour or one per row)."""
    y = np.arange(len(table))[::-1]
    colours = [colour] * len(table) if isinstance(colour, str) else colour
    for yi, (m, lo, hi), c in zip(y, table[["mean", "low", "high"]].to_numpy() * 100, colours):
        ax.errorbar(m, yi, xerr=[[m - lo], [hi - m]], fmt="o", color=c, ecolor=c, capsize=3)
    ax.axvline(0, color="black", lw=0.8, ls="--")
    ax.set_yticks(y, [f"{lab} (n={int(n)})" for lab, n in zip(table["label"], table["cartoons"])])
    ax.set_xlabel("Top-decile share difference vs plain (pp)")
    ax.set_title(title, loc="left", fontsize=11)


def figures(out, summ, groups_all, sens, fin_tab, fin_test, null):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    # 1. topical by regime / epoch / anchor
    t = summ[summ["group"] == "topical"].copy()
    t["label"] = np.where(t["split"] == "all", "All cartoons",
                          np.where(t["split"] == "anchor", "Uniform anchor", t["split"].str.capitalize() + " " + t["level"].astype(str)))
    fig, ax = plt.subplots(figsize=(7, 5.5))
    forest(ax, t.reset_index(drop=True), COLOURS["topical"],
           "Topical minus plain: share in the top 10% (EB-shrunk score)")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out, f"fig_top_decile_regime_epoch.{ext}"), dpi=150)
    plt.close(fig)
    # 2. groups and sensitivities
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    g = groups_all.rename(columns={"group": "label"}).reset_index(drop=True)
    colours = [COLOURS.get(x, COLOURS["control"] if x.startswith("control") else COLOURS["topical"]) for x in g["label"]]
    forest(axes[0], g, colours, "By caption group (all cartoons)")
    s = sens.rename(columns={"variant": "label"}).reset_index(drop=True)
    forest(axes[1], s, COLOURS["topical"], "Topical: sensitivity runs")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out, f"fig_groups_sensitivity.{ext}"), dpi=150)
    plt.close(fig)
    # 3. finalists
    used = fin_tab[fin_tab["matched"] > 0]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    shares = [used["share_all"].mean() * 100, used["share_finalists"].mean() * 100]
    axes[0].bar(["All captions", "Matched finalists"], shares, color=[COLOURS["plain"], COLOURS["topical"]])
    for i, v in enumerate(shares):
        axes[0].text(i, v, f"{v:.2f}%", ha="center", va="bottom")
    axes[0].set_ylabel("Topical share, mean over contests (%)")
    axes[0].set_title(f"Official finalists, {fin_test['contests']} contests (615-831)", loc="left", fontsize=11)
    axes[1].hist(null * 100, bins=40, color=COLOURS["plain"])
    axes[1].axvline(fin_test["observed"] * 100, color=COLOURS["topical"], lw=2, label="observed")
    axes[1].set_xlabel("Finalist minus all-caption topical share (pp)")
    axes[1].set_ylabel("Permutations")
    axes[1].set_title(f"Within-contest permutation null (p = {fin_test['p']:.4f})", loc="left", fontsize=11)
    axes[1].legend(frameon=False)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out, f"fig_finalists.{ext}"), dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default=OUT)
    parser.add_argument("--quick", action="store_true", help="1,000 permutations, no figures")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    start = time.time()
    contests = pd.read_csv(CONTESTS)
    contests = contests[contests["excluded"].isna()]
    d = fx.load_captions()
    lexicon = ch3x_groups.load_lexicon_ext()
    tables = {}

    # ---- primary: top-decile share difference (EB shrunk score) ----
    rf = q2.ranked(d)
    dropped = rf.attrs["dropped_contests"]
    n_all = d.groupby("official").size()
    n_kept = rf.groupby("official").size().reindex(n_all.index, fill_value=0)
    drop_tab = pd.DataFrame({"captions": n_all, "ranked": n_kept, "under_2_votes": d[d["votes"] < 2].groupby("official").size()
                             .reindex(n_all.index, fill_value=0)})
    drop_tab["not_estimable"] = drop_tab.index.isin(dropped)
    drop_tab = drop_tab.join(contests.set_index("official")[["cartoon", "regime", "low_votes"]])
    drop_tab.to_csv(os.path.join(args.out, "ranking_coverage.csv"))
    diffs = q2.top_diffs(rf)
    for g, p in diffs.items():  # add the shares and the post hoc pooled SE (same diff, checked)
        detail = q2.top_share_detail(rf, g)
        assert np.allclose(detail.loc[p.index, "diff"], p["diff"])
        diffs[g] = p.join(detail[["share_group", "share_plain", "n_plain", "se_pooled"]])
    per = per_cartoon_frame(diffs, contests, top=0.10)
    per.to_csv(os.path.join(args.out, "per_cartoon_top10.csv"), index=False, float_format="%.6g")
    summ = pd.concat([q2.summary_table(p, contests).assign(group=g) for g, p in diffs.items()])
    summ = summ[["group", "split", "level", *STAT_COLS, *PH_COLS]]
    summ.to_csv(os.path.join(args.out, "summary_top10.csv"), index=False, float_format="%.6g")
    groups_all = summ[summ["split"] == "all"]
    tables["post_hoc_re"] = groups_all[["group", "mean", "re_mean", "re_p", "ph_re_mean", "ph_re_se", "ph_re_p"]]
    tables["dropped"] = drop_tab[drop_tab["not_estimable"]].reset_index()[["official", "cartoon", "regime", "low_votes", "captions"]]
    tables["topical"] = summ[summ["group"] == "topical"]
    tables["groups"] = groups_all

    # ---- sensitivity runs ----
    tags = pd.read_pickle(TAGS).loc[d["caption_id"].to_numpy()].reset_index(drop=True)
    sens, sens_per = sensitivity_rows(rf, d, contests, tags, lexicon)
    del tags
    sens = sens[["variant", "note", *STAT_COLS]]
    sens.to_csv(os.path.join(args.out, "sensitivity.csv"), index=False, float_format="%.6g")
    sens_per.to_csv(os.path.join(args.out, "per_cartoon_sensitivity.csv"), index=False, float_format="%.6g")
    tables["sensitivity"] = sens

    # ---- secondary 1: official finalists ----
    matches = q2.match_finalists(d, load_official())
    matches.to_csv(os.path.join(args.out, "finalists_matches.csv"), index=False)
    fin = q2.finalist_table(d, matches).join(contests.set_index("official")[["cartoon", "regime", "epoch"]])
    fin.to_csv(os.path.join(args.out, "finalists_per_contest.csv"), float_format="%.6g")
    test, null = q2.finalist_permutation(fin, n_perm=1000 if args.quick else N_PERM, seed=SEED)
    in_data = matches[matches["contest_in_data"]]
    test.update(contests_with_data=int(fin["in_data"].sum()), finalists_in_data=len(in_data),
                matched_total=int(in_data["matched"].sum()), match_rate=float(in_data["matched"].mean()),
                contests_full_match=int((fin.loc[fin["in_data"], "match_rate"] == 1).sum()),
                share_all_mean=float(fin.loc[fin["matched"] > 0, "share_all"].mean()),
                share_finalists_mean=float(fin.loc[fin["matched"] > 0, "share_finalists"].mean()))
    pd.Series(test).to_frame("value").to_csv(os.path.join(args.out, "finalists_test.csv"))
    by = []
    for col in ("regime", "epoch"):
        for lvl, g in fin[fin["matched"] > 0].groupby(col):
            by.append(dict(split=col, level=lvl, contests=len(g), finalists=int(g["matched"].sum()),
                           topical_finalists=int(g["topical_finalists"].sum()),
                           expected=float((g["matched"] * g["share_all"]).sum()), mean_diff=float(g["diff"].mean())))
    fin_by = pd.DataFrame(by)
    fin_by.to_csv(os.path.join(args.out, "finalists_by_regime_epoch.csv"), index=False, float_format="%.6g")
    # post hoc: unmatched finalists tagged with the lexicon as captions of their contest
    tagged = q2.tag_unmatched(matches, contests, lexicon=lexicon)
    tagged.to_csv(os.path.join(args.out, "finalists_matches_tagged_post_hoc.csv"), index=False)
    t_all = tagged[tagged["contest_in_data"]].astype({"topical_any": bool})
    alt = fin[fin["in_data"]].copy()
    alt["matched"] = t_all.groupby("official").size()
    alt["topical_finalists"] = t_all.groupby("official")["topical_any"].sum()
    alt["share_finalists"] = alt["topical_finalists"] / alt["matched"]
    alt["diff"] = alt["share_finalists"] - alt["share_all"]
    test_ph, _ = q2.finalist_permutation(alt, n_perm=1000 if args.quick else N_PERM, seed=SEED)
    pd.Series(test_ph).to_frame("value").to_csv(os.path.join(args.out, "finalists_test_all_tagged_post_hoc.csv"))
    tables["finalist_test"] = pd.DataFrame({"value": pd.Series(test), "all finalists, unmatched tagged (post hoc)":
                                            pd.Series(test_ph)}).reindex(pd.Series(test).index).reset_index()
    tables["finalist_by"] = fin_by
    rates = fin[fin["in_data"]]["match_rate"].value_counts().sort_index().rename_axis("match_rate").reset_index(name="contests")
    tables["match_rates"] = rates

    # ---- secondary 2: rating z on the uniform anchor ----
    anchor = d.loc[fx.anchor_mask(d), ["official", "cartoon", "z", "plain", *ANCHOR_GROUPS]]
    zrows, zsum = [], []
    for g in ANCHOR_GROUPS:
        z = q2.z_diffs(anchor, g)
        zrows.append(z.assign(group=g))
        zsum.append(dict(group=g, **fx.summarize(z).to_dict()))
    pd.concat(zrows).to_csv(os.path.join(args.out, "anchor_z_per_cartoon.csv"), float_format="%.6g")
    zsum = pd.DataFrame(zsum)
    zsum = zsum[["group", *[c for c in STAT_COLS if c in zsum]]]
    zsum.to_csv(os.path.join(args.out, "anchor_z_summary.csv"), index=False, float_format="%.6g")
    tables["anchor_z"] = zsum

    # ---- confirmation rule ----
    top = tables["topical"].query("split == 'all'").iloc[0]
    stands = bool(top["low"] <= 0)
    verdict = pd.DataFrame([dict(rule="no higher rating stands if the top-decile interval includes 0 or is negative",
                                 mean=top["mean"], low=top["low"], high=top["high"], stands=stands)])
    verdict.to_csv(os.path.join(args.out, "confirmation.csv"), index=False, float_format="%.6g")

    if not args.quick:
        figures(args.out, summ, groups_all, sens, fin, test, null)
    runtime = time.time() - start
    with open(os.path.join(args.out, "tables.md"), "w") as f:
        f.write(f"# Q2 tables (generated by `python -m src.scripts.ch3x_q2_rating`, {runtime:.0f} s"
                f"{', quick' if args.quick else ''})\n\n")
        f.write(f"Ranked captions: {len(rf):,} of {len(d):,}; non-estimable contests (tau2 <= 1e-6), "
                f"left out of the primary:\n\n{md_table(tables['dropped'])}\n\n")
        for name in ("topical", "groups", "post_hoc_re", "sensitivity", "anchor_z", "finalist_test", "match_rates", "finalist_by"):
            f.write(f"## {name}\n\n{md_table(tables[name])}\n\n")
        f.write(f"## confirmation\n\n{md_table(verdict)}\n")
    print(f"done in {runtime:.0f} s; topical top-decile diff {top['mean']:.4f} [{top['low']:.4f}, {top['high']:.4f}], "
          f"'no higher rating' stands: {stands}")


if __name__ == "__main__":
    main()
