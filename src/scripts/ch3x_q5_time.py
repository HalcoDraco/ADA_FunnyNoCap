"""Chapter 3 extension, Q5: the core reproduction on 635-659 and the effects over time.

1. Core reproduction (code check): the core data and groups (``load_even_exposure``, lexicon v1,
   ``polarization_checks.world_groups``) through the EXTENSION estimator ``ch3x_effects.matched_diffs``
   must give the core +1.39 pp; then the same window with the extension lexicon and groups (all
   captions and >= 20 votes), with a step-by-step path from the core groups to the extension groups.
2. Time: Q3 (matched difference, >= 20-vote sample) and Q2 (top-decile difference, EB score) by
   epoch, regime and epoch x regime (cells with >= 5 cartoons); v1 vs new topics; COVID
   (covid, covid_vaccine) vs other topical captions in P3-P4; a random-effects meta-regression of
   the per-cartoon Q3 effect on time with regime indicators.
3. Composition: share of topical captions per contest by kind, top topics per epoch.
All epoch / regime differences are descriptive. Deterministic (no random draws).

Usage (from the repo root):
    python -m src.scripts.ch3x_q5_time [--out reports/ch3_extension/q5_time] [--quick]
``--quick`` skips the full-archive part (core reproduction only).
"""

import argparse
import os
from time import monotonic

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data.nextml import load_descriptions, load_even_exposure
from src.models import ch3x_effects as fx
from src.models import ch3x_groups as gr
from src.models import ch3x_q5_time as q5
from src.models import polarization_checks as pc
from src.models.project_analysis import _matched_polarization

OUT = os.path.join("reports", "ch3_extension", "q5_time")
CACHE = os.path.join("data", "interim", "ch3_extension")
CORE_VALUE = 0.0139  # reports/ch3_checks/summary.md: main / polar_matched / topical, 22 drawings
WINDOW = (635, 659)
COLS = ["official", "cartoon", "votes", "score", "se", "polar", "plain", "topical", "out_of_window",
        "exploratory_only", "v1_topics", "new_topics", *q5.KINDS]
SUMMARY_COLS = ["cartoons", "mean", "low", "high", "p", "above", "re_mean", "re_se", "tau2", "re_p"]


def log(t0, msg):
    print(f"[{monotonic() - t0:6.0f}s] {msg}", flush=True)


def markdown(table, digits=4):
    """A pipe table without extra dependencies (pp columns are already scaled)."""
    def cell(v):
        if isinstance(v, (float, np.floating)):
            if np.isnan(v):
                return ""
            if float(v).is_integer() and abs(v) >= 1:
                return f"{int(v)}"
            return f"{v:.{digits}f}" if abs(v) >= 1e-3 or v == 0 else f"{v:.1e}"
        return str(v)
    lines = ["| " + " | ".join(map(str, table.columns)) + " |", "|" + "---|" * len(table.columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in table.itertuples(index=False)]
    return "\n".join(lines)


def pp(table, cols=("mean", "low", "high", "re_mean", "re_se")):
    """Copy with effect columns in percentage points."""
    out = table.copy()
    for c in cols:
        if c in out:
            out[c] = 100 * out[c].astype(float)
    return out


def row(label, per_cartoon, **extra):
    return {"label": label, **extra, **fx.summarize(per_cartoon).reindex(SUMMARY_COLS).to_dict()}


# ---------------------------------------------------------------- 1. core reproduction
def core_reproduction(d, tags, inside, lexicon, t0):
    """Core value, extension estimator on core data, path to the extension groups on 635-659."""
    core = load_even_exposure()
    core["description"] = core.cartoon.map(load_descriptions().description)
    data, _ = pc.world_groups(core)
    _, s, p = pc.score_polar(data[pc.COUNTS].to_numpy())
    data = data.assign(score=s, polar=p)
    ext_est = fx.matched_diffs(data, "topical")
    core_est = _matched_polarization(data, "topical", 5)
    per = ext_est.join(core_est.rename("core_estimator"), how="outer")
    per["abs_gap"] = (per["diff"] - per["core_estimator"]).abs()
    log(t0, f"core data: {len(data)} captions; ext estimator {ext_est['diff'].mean():.5f}, "
            f"core estimator {core_est.mean():.5f}, max per-cartoon gap {per['abs_gap'].max():.1e}")

    # same caption rows in the extension table? (caption_id = file:source_row)
    win = d[d.cartoon.between(*WINDOW)]
    core_id = data["file"].astype(str) + ":" + data["source_row"].astype(str)
    key = pd.Series(win.index, index=d.loc[win.index, "caption_id"].to_numpy())
    matched = core_id.isin(key.index)
    log(t0, f"window rows: core {len(data)}, extension {len(win)}, core ids found {matched.mean():.4f}")
    core_on_ext = pd.DataFrame({"core_topical": data["topical"].to_numpy(), "core_plain": data["plain"].to_numpy()},
                               index=key.reindex(core_id[matched].to_numpy()).to_numpy())
    score_gap = float(np.nanmax(np.abs(d.loc[core_on_ext.index, "score"].to_numpy() - data.loc[matched, "score"].to_numpy())))

    # path from the core groups to the extension groups, on the extension rows of 635-659
    kinds = gr.kinds_of(lexicon)
    src = pd.Series({t: lexicon[t].get("source") for t in lexicon})
    conf = pd.Series({t: lexicon[t].get("set", "confirmatory") == "confirmatory" for t in lexicon})
    topical_kind = kinds.isin(q5.KINDS)
    v1_top, v1_all = kinds.index[(src == "v1") & topical_kind], kinds.index[src == "v1"]
    conf_top, conf_all = kinds.index[conf & topical_kind], kinds.index[conf]
    t_win, i_win = tags.loc[win.index], inside.loc[win.index]
    steps = {
        "S0 core groups (lexicon v1, core flags) on the same rows": (
            core_on_ext["core_topical"].reindex(win.index).fillna(False).to_numpy(bool),
            core_on_ext["core_plain"].reindex(win.index).fillna(False).to_numpy(bool)),
        "S1 extended v1 patterns, no date gate (plain: no v1 match)": q5.window_groups(t_win, i_win, v1_top, v1_all, gate=False),
        "S2 + date gates on v1 topics (out of window = neither)": q5.window_groups(t_win, i_win, v1_top, v1_all, gate=True),
        "S3 + new confirmatory topics (plain: no confirmatory match)": q5.window_groups(t_win, i_win, conf_top, conf_all, gate=True),
        "S4 + exploratory matches out of plain = extension groups": q5.window_groups(t_win, i_win, conf_top, kinds.index, gate=True),
    }
    s4 = steps["S4 + exploratory matches out of plain = extension groups"]
    same_as_ext = bool((s4[0] == win["topical"].to_numpy()).all() and (s4[1] == win["plain"].to_numpy()).all())
    rows, per_steps = [], {}
    base = win[["official", "score", "polar", "votes"]]
    for name, (top, plain) in steps.items():
        frame = base.assign(topical=top, plain=plain)
        for sample, f in [("all", frame), ("votes>=20", fx.vote_sample(frame))]:
            m = fx.matched_diffs(f, "topical")
            per_steps[(name[:2], sample)] = m["diff"]
            rows.append(row(name, m, sample=sample, n_topical=int(f.topical.sum()), n_plain=int(f.plain.sum()),
                            n_neither=int((~f.topical & ~f.plain).sum())))
    steps_table = pd.DataFrame(rows)

    top_rows = [
        {"label": "core value (reports/ch3_checks/summary.md)", "sample": "all", "cartoons": 22, "mean": CORE_VALUE},
        row("core data + core estimator (_matched_polarization)", core_est.to_frame("diff"), sample="all"),
        row("core data + EXTENSION estimator (matched_diffs)", ext_est, sample="all"),
        row("core data + EXTENSION estimator, votes >= 20", fx.matched_diffs(fx.vote_sample(data), "topical"), sample="votes>=20"),
        row("extension lexicon and groups (captions.pkl)", fx.matched_diffs(win, "topical"), sample="all"),
        row("extension lexicon and groups (captions.pkl), votes >= 20",
            fx.matched_diffs(fx.vote_sample(win), "topical"), sample="votes>=20"),
    ]
    repro = pd.DataFrame(top_rows)
    crosstab = pd.crosstab(pd.Series(np.select([steps["S0 core groups (lexicon v1, core flags) on the same rows"][0],
                                                steps["S0 core groups (lexicon v1, core flags) on the same rows"][1]],
                                               ["topical", "plain"], "neither"), name="core"),
                           pd.Series(np.select([win["topical"].to_numpy(), win["plain"].to_numpy(),
                                                win["out_of_window"].to_numpy(), win["exploratory_only"].to_numpy()],
                                               ["topical", "plain", "out_of_window", "exploratory_only"], "other_neither"),
                                     name="extension"))
    in_win_topics = (i_win[conf_top].sum().rename("in_window").to_frame()
                     .assign(any_date=t_win[conf_top].sum(), source=src[conf_top], kind=kinds[conf_top]))
    in_win_topics = in_win_topics[in_win_topics.any_date > 0].sort_values("in_window", ascending=False)
    per_cartoon = per.join(pd.DataFrame({f"{k}_{s}": v for (k, s), v in per_steps.items()}), how="outer")
    checks = dict(core_rows=len(data), ext_rows=len(win), ids_found=float(matched.mean()), max_score_gap=score_gap,
                  max_cartoon_gap=float(per["abs_gap"].max()), s4_equals_captions_pkl=same_as_ext)
    return repro, steps_table, crosstab, in_win_topics, per_cartoon, checks


# ---------------------------------------------------------------- 2. time
POST_HOC = {"topical_no_covid"}  # added after seeing the COVID table: topical without COVID matches


def by_time(q3, rf, contests, groups=("topical", "v1_topics", "new_topics", "topical_no_covid")):
    """Q3 / Q2 per cartoon for each group; summaries by epoch, regime and epoch x regime cells."""
    per, tables = {}, []
    for group in groups:
        per[("Q3", group)] = fx.matched_diffs(q3, group)
        per[("Q2", group)] = fx.top_share_diffs(rf, group)
        for (question, g), m in [(("Q3", group), per[("Q3", group)]), (("Q2", group), per[("Q2", group)])]:
            for by in ["epoch", "regime"]:
                t = fx.summarize_by(m, contests, by).reset_index().rename(columns={by: "level"})
                tables.append(t.assign(question=question, group=g, by=by))
            cells = q5.cell_summaries(m, contests, ["epoch", "regime"])
            cells["level"] = cells["epoch"] + " x " + cells["regime"]
            tables.append(cells.drop(columns=["epoch", "regime"]).assign(question=question, group=g, by="epoch x regime"))
    out = pd.concat(tables, ignore_index=True)
    out["post_hoc"] = out["group"].isin(POST_HOC)
    out = out[["question", "group", "post_hoc", "by", "level"] + [c for c in SUMMARY_COLS if c in out]]
    return out, per


def covid_tables(q3, rf, inside, contests):
    """COVID (covid, covid_vaccine in window) vs other topical captions, epochs P3 and P4."""
    def add(frame):
        cov = inside.loc[frame.index, list(q5.COVID_TOPICS)].any(axis=1).to_numpy() & frame["topical"].to_numpy()
        return frame.assign(covid=cov, other_topical=frame["topical"].to_numpy() & ~cov)
    ep = contests["epoch"]
    rows = []
    for label, epochs in [("P3", ["P3"]), ("P4", ["P4"]), ("P3-P4", list(q5.COVID_EPOCHS))]:
        keep_q3 = q3["official"].map(ep).isin(epochs).to_numpy()
        keep_q2 = rf["official"].map(ep).isin(epochs).to_numpy()
        a, b = add(q3[keep_q3]), add(rf[keep_q2])
        for name, group, ref in [("all topical vs plain", "topical", "plain"),
                                 ("COVID vs plain", "covid", "plain"),
                                 ("other topical (no COVID) vs plain", "other_topical", "plain"),
                                 ("COVID vs other topical", "covid", "other_topical")]:
            m3 = fx.matched_diffs(q5.as_reference(a, group, ref), "g")
            m2 = fx.top_share_diffs(q5.as_reference(b, group, ref, keep=("official", "shrunk")), "g")
            for question, m, f in [("Q3", m3, a), ("Q2", m2, b)]:
                rows.append(row(name, m, question=question, epochs=label, n_group=int(f[group].sum()),
                                n_reference=int((f[ref] & ~f[group]).sum())))
    return pd.DataFrame(rows)


def time_trend(per_q3, contests, label=""):
    """Meta-regression of per-cartoon Q3 effects on years since 2016 (+ regime indicators, ref U)."""
    m = per_q3.join(contests[["submission_end", "regime", "epoch"]])
    years = ((m["submission_end"] - pd.Timestamp("2016-01-01")).dt.days / 365.25).to_numpy()
    out = []
    X1 = np.column_stack([np.ones(len(m)), years])
    t1, info1 = q5.meta_regression(m["diff"], m["se"], X1, ["intercept", "years since 2016"])
    out.append(t1.assign(model="M1 time" + label, tau2=info1["tau2"], k=info1["k"]))
    dummies = [r for r in q5.REGIME_ORDER if r != "U"]
    X2 = np.column_stack([X1] + [(m["regime"] == r).to_numpy(float) for r in dummies])
    t2, info2 = q5.meta_regression(m["diff"], m["se"], X2, ["intercept", "years since 2016"] + [f"regime {r} (vs U)" for r in dummies])
    out.append(t2.assign(model="M2 time + regime" + label, tau2=info2["tau2"], k=info2["k"]))
    return pd.concat(out, ignore_index=True)[["model", "term", "coef", "se", "low", "high", "p", "tau2", "k"]], m, years


# ---------------------------------------------------------------- 3. composition
def composition(d, inside, lexicon, contests):
    kinds = gr.kinds_of(lexicon)
    conf_top = [t for t in kinds.index if kinds[t] in q5.KINDS and lexicon[t].get("set") == "confirmatory"]
    cov = inside[list(q5.COVID_TOPICS)].any(axis=1).to_numpy() & d["topical"].to_numpy()
    frame = d[["official", "topical", *q5.KINDS, "out_of_window", "plain"]].assign(covid=cov)
    shares = q5.topical_shares(frame, ["topical", *q5.KINDS, "covid", "out_of_window", "plain"])
    shares = shares.join(contests[["cartoon", "epoch", "regime", "submission_end"]]).join(
        d.groupby("official").size().rename("captions"))
    by_epoch = shares.groupby("epoch")[["topical", *q5.KINDS, "covid", "out_of_window", "plain"]].mean()
    by_epoch.insert(0, "contests", shares.groupby("epoch").size())
    top = q5.top_topics(inside[conf_top], d["epoch"].to_numpy(), conf_top, n=5)
    top = top.merge(d.groupby("epoch").size().rename("epoch_captions"), left_on="epoch", right_index=True)
    top["share"] = top["captions"] / top["epoch_captions"]
    top["kind"] = top["topic"].map(kinds)
    top["source"] = top["topic"].map(lambda t: lexicon[t].get("source"))
    return shares, by_epoch.reset_index(), top


# ---------------------------------------------------------------- figures
def _save(fig, path):
    fig.savefig(path + ".png", dpi=160, bbox_inches="tight")
    fig.savefig(path + ".svg", bbox_inches="tight")
    plt.close(fig)


def fig_epoch(table, trend_frame, years, trend, path):
    import seaborn as sns
    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8), layout="constrained", gridspec_kw={"width_ratios": [1.1, 1]})
    ax = axes[0]
    cells = table.query("question == 'Q3' and group == 'topical' and by == 'epoch x regime'").copy()
    cells[["epoch", "regime"]] = cells["level"].str.split(" x ", expand=True)
    xs = {e: i for i, e in enumerate(q5.EPOCH_ORDER)}
    for _, r in cells.iterrows():
        n_here = (cells["epoch"] == r.epoch).sum()
        rank = sorted(cells.loc[cells.epoch == r.epoch, "regime"], key=q5.REGIME_ORDER.index).index(r.regime)
        x = xs[r.epoch] + (rank - (n_here - 1) / 2) * 0.22
        ax.errorbar(x, 100 * r["mean"], yerr=[[100 * (r["mean"] - r["low"])], [100 * (r["high"] - r["mean"])]],
                    fmt=q5.REGIME_MARKERS[r.regime], color=q5.REGIME_COLORS[r.regime], ms=8, lw=2, capsize=0)
        ax.annotate(f"{int(r.cartoons)}", (x, 100 * r["high"]), textcoords="offset points", xytext=(0, 4),
                    ha="center", fontsize=8, color="#596B78")
        nc = table.query("question == 'Q3' and group == 'topical_no_covid' and by == 'epoch x regime' "
                         "and level == @r.level")
        if len(nc) and abs(nc["mean"].iloc[0] - r["mean"]) > 1e-4:
            ax.plot(x, 100 * nc["mean"].iloc[0], marker=q5.REGIME_MARKERS[r.regime], ms=9, mfc="none",
                    mec="#333", mew=1.3, ls="none")
    ax.plot([], [], marker="o", mfc="none", mec="#333", ls="none", ms=8, label="without COVID captions (post hoc)")
    ax.axhline(100 * CORE_VALUE, color="#E07A5F", ls="--", lw=1.5)
    ax.text(len(q5.EPOCH_ORDER) - 0.5, 100 * CORE_VALUE, "core 635–659: +1.39 pp", color="#9A3F27", fontsize=9,
            ha="right", va="bottom")
    ax.axhline(0, color="#333", lw=0.8)
    for r in q5.REGIME_ORDER:
        ax.errorbar([], [], fmt=q5.REGIME_MARKERS[r], color=q5.REGIME_COLORS[r], ms=8, label=r)
    ax.legend(title="Regime (numbers = cartoons)", frameon=False, ncol=2, loc="lower left", fontsize=8, title_fontsize=8)
    ax.set(xticks=range(len(q5.EPOCH_ORDER)), xticklabels=q5.EPOCH_ORDER, xlim=(-0.6, len(q5.EPOCH_ORDER) - 0.4),
           xlabel="Epoch", ylabel="Topical − plain extreme-vote share (pp)",
           title="Q3 by epoch × regime (mean over cartoons, 95% t-interval)")
    ax = axes[1]
    for r in q5.REGIME_ORDER:
        sel = (trend_frame["regime"] == r).to_numpy()
        ax.scatter(np.asarray(years)[sel] + 2016, 100 * trend_frame["diff"].to_numpy()[sel], s=14, alpha=0.6,
                   color=q5.REGIME_COLORS[r], marker=q5.REGIME_MARKERS[r], label=r, linewidths=0)
    coef = trend.query("model == 'M1 time'").set_index("term")["coef"]
    grid = np.linspace(np.nanmin(years), np.nanmax(years), 50)
    ax.plot(grid + 2016, 100 * (coef["intercept"] + coef["years since 2016"] * grid), color="#333", lw=2,
            label="random-effects trend (M1)")
    ax.axhline(100 * CORE_VALUE, color="#E07A5F", ls="--", lw=1.5)
    ax.axhline(0, color="#333", lw=0.8)
    lo, hi = np.nanpercentile(100 * trend_frame["diff"], [1, 99])
    ax.set(ylim=(lo - 0.5, hi + 0.5), xlabel="Contest deadline (year)", ylabel="Per-cartoon difference (pp)",
           title="Per cartoon over time (1st–99th percentile shown)")
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper right")
    fig.suptitle("Do topical captions stay more divisive over time? (≥ 20-vote captions; descriptive)",
                 x=0.01, ha="left", fontweight="bold")
    _save(fig, path)


def fig_share(shares, top, path):
    import seaborn as sns
    sns.set_theme(style="whitegrid", context="notebook")
    s = shares.sort_values("submission_end")
    fig, ax = plt.subplots(figsize=(13.5, 4.8), layout="constrained")
    labels = {"news_event": "news events", "persistent_politics": "persistent politics",
              "persistent_issue": "persistent issues"}
    for k in q5.KINDS:
        ax.plot(s["submission_end"], 100 * s[k].rolling(7, center=True, min_periods=3).mean(),
                color=q5.KIND_COLORS[k], lw=2, label=labels[k])
    ax.plot(s["submission_end"], 100 * s["topical"].rolling(7, center=True, min_periods=3).mean(), color="#333",
            lw=1.5, ls="--", label="any topical (kinds overlap)")
    starts = s.groupby("epoch")["submission_end"].min()
    ymax = 100 * s[list(q5.KINDS) + ["topical"]].rolling(7, center=True, min_periods=3).mean().max().max()
    for e, t in starts.items():
        ax.axvline(t, color="#888", lw=0.9, ls=":")
        names = ", ".join(top.query("epoch == @e and rank <= 2")["topic"])
        ax.text(mdates.date2num(pd.Timestamp(t).to_pydatetime()) + 12, ymax * 1.18, f"{e}\n{names}", fontsize=8, va="top", color="#444")
    ax.grid(axis="x", visible=False)
    ax.set(ylim=(0, ymax * 1.25), ylabel="Share of a contest's captions (%)", xlabel="Contest deadline",
           title="What 'topical' means over time: in-window topical captions by kind (lines: 7-contest rolling mean)")
    ax.legend(frameon=False, loc="center right", fontsize=9)
    _save(fig, path)


def fig_covid(cov, path):
    import seaborn as sns
    sns.set_theme(style="whitegrid", context="notebook")
    order = ["all topical vs plain", "COVID vs plain", "other topical (no COVID) vs plain", "COVID vs other topical"]
    colors = {"all topical vs plain": "#E07A5F", "COVID vs plain": "#3D405B",
              "other topical (no COVID) vs plain": "#F2CC8F", "COVID vs other topical": "#8D99AE"}
    eps = ["P3", "P4", "P3-P4"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), layout="constrained")
    for ax, (q, title) in zip(axes, [("Q3", "Q3: extreme-vote share at equal rating"),
                                     ("Q2", "Q2: share in the top 10% (EB score)")]):
        for j, name in enumerate(order):
            for i, e in enumerate(eps):
                r = cov.query("question == @q and label == @name and epochs == @e")
                if r.empty or not np.isfinite(r["mean"].iloc[0]):
                    continue
                r = r.iloc[0]
                x = i + (j - 1.5) * 0.18
                ax.errorbar(x, 100 * r["mean"], yerr=[[100 * (r["mean"] - r["low"])], [100 * (r["high"] - r["mean"])]],
                            fmt="o", color=colors[name], ms=8, lw=2, label=name if i == 0 else None)
                ax.annotate(f"{int(r.cartoons)}", (x, 100 * r["high"]), textcoords="offset points", xytext=(0, 4),
                            ha="center", fontsize=8, color="#596B78")
        ax.axhline(0, color="#333", lw=0.8)
        if q == "Q3":
            ax.axhline(100 * CORE_VALUE, color="#E07A5F", ls="--", lw=1.2)
        ax.set(xticks=range(len(eps)), xticklabels=eps, xlabel="Epochs", ylabel="Difference (pp)", title=title)
    axes[0].legend(frameon=False, fontsize=8, loc="best")
    fig.suptitle("COVID captions (covid, covid_vaccine) vs other topical captions, epochs P3–P4",
                 x=0.01, ha="left", fontweight="bold")
    fig.text(0.01, -0.02, "Mean over cartoons with 95% t-interval; numbers = cartoons. Dashed line (Q3): core "
             "635–659 value.", fontsize=9, color="#596B78")
    _save(fig, path)


# ---------------------------------------------------------------- main
def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", default=OUT)
    parser.add_argument("--quick", action="store_true", help="core reproduction only")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    t0 = monotonic()
    out = lambda name: os.path.join(args.out, name)

    lexicon = gr.load_lexicon_ext()
    d = fx.load_captions()
    tags = pd.read_pickle(os.path.join(CACHE, "tags_default.pkl"))
    inside = pd.read_pickle(os.path.join(CACHE, "in_window_default.pkl"))
    assert (tags.index == d["caption_id"].to_numpy()).all() and (inside.index == tags.index).all()
    tags.index = inside.index = d.index
    contests = pd.read_csv("reports/ch3_extension/contests.csv", parse_dates=["submission_end"])
    contests = contests[contests["excluded"].isna() | (contests["excluded"].astype(str).str.lower().isin(["", "false"]))]
    contests = contests.set_index("official")
    d = d[d["official"].isin(contests.index)]
    log(t0, f"captions {len(d)}, contests {d.official.nunique()}")

    repro, steps, crosstab, win_topics, per_core, checks = core_reproduction(d, tags, inside, lexicon, t0)
    repro.to_csv(out("core_reproduction.csv"), index=False)
    steps.to_csv(out("core_path_steps.csv"), index=False)
    crosstab.to_csv(out("core_vs_ext_groups.csv"))
    win_topics.rename_axis("topic").to_csv(out("core_window_topics.csv"))
    per_core.to_csv(out("core_per_cartoon.csv"))
    log(t0, f"core reproduction done: {checks}")
    if args.quick:
        print(pp(repro).to_string())
        return

    d = d[COLS + ["epoch"]]
    covid = inside.loc[d.index, list(q5.COVID_TOPICS)].any(axis=1).to_numpy()
    d = d.assign(topical_no_covid=d["topical"].to_numpy() & ~covid)
    q3 = fx.vote_sample(d)
    rf = fx.rank_frame(d[["official", "score", "se", "plain", "topical", "v1_topics", "new_topics", "topical_no_covid"]])
    dropped = rf.attrs["dropped_contests"]
    log(t0, f"Q3 sample {len(q3)} captions; Q2 ranked {len(rf)} (dropped contests {dropped})")

    table, per = by_time(q3, rf, contests)
    table.to_csv(out("effects_by_time.csv"), index=False)
    pd.concat({f"{q}_{g}": m for (q, g), m in per.items()}, names=["series", "official"]).to_csv(out("per_cartoon.csv"))
    log(t0, "epoch / regime tables done")

    cov = covid_tables(q3, rf, inside, contests)
    cov.to_csv(out("covid.csv"), index=False)
    trend, trend_frame, years = time_trend(per[("Q3", "topical")], contests)
    trend_nc, _, _ = time_trend(per[("Q3", "topical_no_covid")], contests, label=" [topical without COVID, post hoc]")
    pd.concat([trend, trend_nc], ignore_index=True).to_csv(out("time_trend.csv"), index=False)
    shares, by_epoch, top = composition(d, inside, lexicon, contests)
    shares.to_csv(out("composition_by_contest.csv"))
    by_epoch.to_csv(out("composition_by_epoch.csv"), index=False)
    top.to_csv(out("top_topics_by_epoch.csv"), index=False)
    log(t0, "covid / trend / composition done")

    fig_epoch(table, trend_frame, years, trend, out("q5_effect_by_epoch"))
    fig_share(shares, top, out("q5_topical_share"))
    fig_covid(cov, out("q5_covid"))
    pd.Series({**checks, "q2_dropped_contests": " ".join(map(str, dropped)), "q3_sample_captions": len(q3),
               "runtime_s": round(monotonic() - t0)}).to_csv(out("run_info.csv"), header=["value"])
    log(t0, "figures done")


if __name__ == "__main__":
    main()
