"""Chapter 3 extension, Q4: do the Q3 results survive the checks? (docs/ch3_extension_design.md)

Q3 estimate: ``ch3x_effects.matched_diffs(d, "topical")`` on captions with >= 20 votes (topical minus
plain extreme-vote share in 20 within-cartoon score bins), mean over cartoons. Steps (each writes its
CSVs to the output folder; ``report`` rebuilds summary.md and the figures from them):

  observed  pooled / per-regime / anchor estimate (confirmation items 1-2)
  null      ``polarization_null.null_check`` per regime (group-specific priors) + planted effect
  replay    adaptive allocation replayed on the uniform anchor (lil-KLUCB-like, A3-like, uniform
            subsample reference): bias, attenuation, false positives with randomised labels; and
            (additional, not in the design) the same replays on null-model counts with real labels
  perm      label permutation within score bins (1,000 permutations), overall and per regime
  split     split-vote halves (rating from half A, extreme share from half B), 50 replicates
  variants  lexicon / sample / group variants of the estimate, overall and anchor

Usage (repo root):
    python -m src.scripts.ch3x_q4_checks [--steps all] [--quick] [--out reports/ch3_extension/q4_checks]
"""

import argparse
import gc
import json
import os
import sys
from time import monotonic

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.getcwd())

from src.models import ch3x_effects as fx
from src.models import ch3x_groups as grp
from src.models import ch3x_q4_checks as q
from src.models import placebo as pl
from src.models import polarization_checks as pc
from src.models import polarization_null as pn
from src.models.project_analysis import NEAR
from src.utils.stats import zscore_within

OUT = os.path.join("reports", "ch3_extension", "q4_checks")
CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
REGIMES = ["U", "A1", "A2", "A3"]
EPOCHS = ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]
SEED = 2026
COLORS = dict(topical="#E07A5F", plain="#8D99AE", image="#3D405B", free="#F2CC8F", control="#81B29A")
# Replay allocators, budgets as a share of each anchor contest's real votes (chosen in a calibration
# on three anchor contests to approach the A2 / A3 vote spread; a caption can never get more votes
# than it really had, so A2's long tail cannot be reproduced exactly).
ALLOCATORS = {
    "klucb": dict(label="lil-KLUCB-like (A2)", share=0.30, start=3),
    "a3": dict(label="floor + boosted top (A3)", share=0.40, floor=0.25),
    "uniform": dict(label="uniform subsample (reference)", share=0.30),
}
KEEP = ["caption_id", "cartoon", "official", *pc.COUNTS, "votes", "score", "se", "polar", "n_words", "regime",
        "epoch", "submission_end", "date_quality", "low_votes", "description_source", "topical", "image",
        "free", "control", "control_image", "control_free", "plain", "topical_all", "out_of_window",
        "exploratory_only"]


def log(msg, t0=[monotonic()]):
    print(f"[{monotonic() - t0[0]:6.0f}s] {msg}", flush=True)


def load(with_text=False):
    """>= 20-vote sample (slim columns), its row positions in the caption table, and the contest table."""
    d = fx.load_captions()
    anchor_low = int((fx.anchor_mask(d) & (d["votes"] < fx.MIN_VOTES).to_numpy()).sum())
    assert anchor_low == 0, "anchor captions below 20 votes: the replay would need the full anchor table"
    keep = (d["votes"] >= fx.MIN_VOTES).to_numpy()
    cols = KEEP + (["caption"] if with_text else [])
    v = d.loc[keep, cols].reset_index(drop=True)
    del d
    gc.collect()
    contests = pd.read_csv(CONTESTS)
    contests = contests[contests["excluded"].isna()].set_index("official")
    return v, np.flatnonzero(keep), contests


def summary_row(per_cartoon, **extra):
    s = fx.summarize(per_cartoon)
    return {**extra, **{k: s.get(k, np.nan) for k in ["cartoons", "mean", "low", "high", "p", "above",
                                                      "re_mean", "re_p"]}}


# --------------------------------------------------------------------------------------------
# Steps
# --------------------------------------------------------------------------------------------


def step_observed(v, contests, out):
    per = fx.matched_diffs(v, "topical")
    per.join(contests[["cartoon", "regime", "epoch"]]).to_csv(os.path.join(out, "observed_per_cartoon.csv"))
    rows = [summary_row(per, sample="all")]
    rows += [summary_row(g, sample=r) for r, g in per.join(contests["regime"]).groupby("regime")]
    rows.append(summary_row(fx.matched_diffs(v[fx.anchor_mask(v)], "topical"), sample="anchor"))
    pd.DataFrame(rows).to_csv(os.path.join(out, "observed.csv"), index=False)
    log(f"observed: {rows[0]['mean']:+.4f} over {rows[0]['cartoons']} cartoons")
    return per


def null_data(v, regime):
    """Rows the null model needs: one regime, contests in the Q3 estimate (>= 5 topical captions; the
    model cannot be fitted on contests with < 2 plain captions), and only captions that are plain,
    topical or control (out-of-window / exploratory-only captions are in neither side of Q3)."""
    n_top = v.groupby("official")["topical"].sum()
    ok = n_top.index[n_top >= fx.MIN_N]
    rows = (v["regime"] == regime) & v["official"].isin(ok) & (v["plain"] | v["topical"] | v["control"])
    data = v.loc[rows, ["official", "plain", *pc.GROUPS, *pc.COUNTS, "se", "score"]].reset_index(drop=True)
    data["z"] = zscore_within(data["score"], data["official"])  # observed_diffs also reports rating z
    return data.drop(columns="score")


def step_null(v, out, n_sim, effect):
    per_sim, summaries, per_cartoon = [], [], []
    for i, regime in enumerate(REGIMES):
        data = null_data(v, regime)
        model = pn.fit_null_model(data, seed=SEED + i)
        observed = pc.observed_diffs(data, groups=("topical",))
        for kind, eff, seed in [("no_effect", 0.0, SEED + 10 + i), ("planted", effect, SEED + 20 + i)]:
            sims = pn.null_check(data, groups=("topical",), n_sim=n_sim, seed=seed, effect=eff, model=model)
            seconds = sims.attrs["seconds"]
            s = pn.summarize_null(sims, observed).reset_index().assign(regime=regime, run=kind, effect=eff,
                                                                         clipped=sims.attrs["clipped"].mean())
            summaries.append(s)
            sims = sims[sims["outcome"] == "polar_matched"].copy()
            sims.attrs = {}  # the model arrays in attrs break pd.concat
            per_cartoon.append(sims.assign(regime=regime, run=kind))
            m = sims.groupby("sim")["diff"].agg(["mean", "size"]).reset_index()
            per_sim.append(m.assign(regime=regime, run=kind))
            log(f"null {regime} {kind}: {n_sim} sims in {seconds:.0f}s")
        del model
        gc.collect()
    # pooled null: simulation i of every regime together (regimes are simulated independently)
    allc = pd.concat(per_cartoon)
    pooled = allc.groupby(["run", "sim"])["diff"].agg(["mean", "size"]).reset_index().assign(regime="all")
    per_sim = pd.concat(per_sim + [pooled], ignore_index=True)
    per_sim.to_csv(os.path.join(out, "null_sims.csv"), index=False)
    summary = pd.concat(summaries, ignore_index=True)
    obs_all = fx.matched_diffs(v, "topical")["diff"].mean()
    for run in ["no_effect", "planted"]:
        s = per_sim[(per_sim.regime == "all") & (per_sim.run == run)]["mean"]
        summary = pd.concat([summary, pd.DataFrame([dict(
            outcome="polar_matched", group="topical", regime="all", run=run, effect=effect if run == "planted" else 0,
            drawings=int(per_sim[(per_sim.regime == "all")]["size"].median()), obs_mean=obs_all,
            null_mean=s.mean(), null_low=s.quantile(.025), null_high=s.quantile(.975), excess=obs_all - s.mean(),
            p_mean=(1 + (s >= obs_all).sum()) / (1 + len(s)))])], ignore_index=True)
    # planted recovery and power: planted mean minus null mean; share of planted sims above the null 95th pct
    rec = []
    for regime, g in per_sim.groupby("regime"):
        nul, pla = g[g.run == "no_effect"]["mean"], g[g.run == "planted"]["mean"]
        rec.append(dict(regime=regime, effect=effect, recovered=pla.mean() - nul.mean(),
                        recovered_share=(pla.mean() - nul.mean()) / effect, power=(pla > nul.quantile(.95)).mean()))
    summary.to_csv(os.path.join(out, "null_summary.csv"), index=False)
    pd.DataFrame(rec).to_csv(os.path.join(out, "null_planted_recovery.csv"), index=False)


def _replay_frame(anchor, counts):
    """Anchor table with replayed counts: votes / score / polar recomputed; >= 20-vote captions only."""
    votes, score, polar = pc.score_polar(counts)
    f = anchor[["official", "topical", "plain"]].assign(votes=votes, score=score, polar=polar)
    return f[f["votes"] >= fx.MIN_VOTES]


def _randomised_fp(f, n_perm, rng):
    """p-values of the pooled t-test with topical labels shuffled within contests (fixed rows)."""
    sub = f[f["topical"] | f["plain"]]
    fb = q.FixedBins(sub["official"], q.score_bins(sub["score"], sub["official"]), sub["polar"])
    stable = np.argsort(fb.codes, kind="stable")
    label = sub["topical"].to_numpy()
    return [q.t_test(fb.diffs(q.permute_within(label, fb.codes, rng, stable)))[1] for _ in range(n_perm)]


def _run_allocator(anchor, contests_idx, counts_per_rep, name, spec, n_rep, rng):
    """Replay one allocator on every anchor contest; returns drawn counts (n_rep, N, 3)."""
    drawn = np.zeros((n_rep, len(anchor), 3), np.int64)
    for c, idx in contests_idx.items():
        cnt = counts_per_rep[..., idx, :]
        real_total = anchor[pc.COUNTS].to_numpy()[idx].sum()
        budget = int(spec["share"] * real_total)
        start = int(round(spec.get("floor", 0) * real_total / len(idx))) if name == "a3" else spec.get("start", 3)
        drawn[:, idx, :] = q.replay(cnt, name, budget, n_rep, rng, start=start)
    return drawn


def step_replay(v, out, n_rep, n_perm, n_null):
    anchor = v[fx.anchor_mask(v)].reset_index(drop=True)
    contests_idx = {c: np.flatnonzero(anchor["official"].to_numpy() == c) for c in sorted(anchor["official"].unique())}
    real = anchor[pc.COUNTS].to_numpy(np.int64)
    full = fx.matched_diffs(anchor, "topical")
    full_mean, full_p, _ = q.t_test(full["diff"])
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[1])
    runs, cart, fp, spreads = [], [], [], []
    # reference: full data, randomised labels
    fp += [dict(allocator="none", data="real", rep=0, perm=j, p=p)
           for j, p in enumerate(_randomised_fp(anchor, n_perm * n_rep, rng))]
    for name, spec in ALLOCATORS.items():
        t0 = monotonic()
        drawn = _run_allocator(anchor, contests_idx, real, name, spec, n_rep, rng)
        for r in range(n_rep):
            f = _replay_frame(anchor, drawn[r])
            per = fx.matched_diffs(f, "topical")
            m, p, k = q.t_test(per["diff"])
            runs.append(dict(allocator=name, data="real", rep=r, mean=m, p=p, cartoons=k,
                             kept_share=len(f) / len(anchor)))
            cart.append(per[["diff"]].assign(allocator=name, rep=r).reset_index())
            fp += [dict(allocator=name, data="real", rep=r, perm=j, p=pp)
                   for j, pp in enumerate(_randomised_fp(f, n_perm, rng))]
            votes = drawn[r].sum(-1)
            for c, idx in contests_idx.items():
                spreads.append(dict(allocator=name, rep=r, official=c, **q.spread(votes[idx])))
        log(f"replay {name}: {n_rep} replays in {monotonic() - t0:.0f}s")
        del drawn
    # additional (not in the design): null-model counts (no extra divisiveness, group-specific true
    # quality kept), real labels; false-positive rate of the full-data and replayed estimates
    data = anchor[["official", "plain", *pc.GROUPS, *pc.COUNTS, "se"]]
    model = pn.fit_null_model(data, seed=SEED)
    rngs = np.random.SeedSequence(SEED + 99).spawn(n_null)
    fake = np.stack([pn._draw(model, np.random.default_rng(s))[0] for s in rngs])
    for j in range(n_null):
        per = fx.matched_diffs(_replay_frame(anchor, fake[j]), "topical")
        m, p, k = q.t_test(per["diff"])
        runs.append(dict(allocator="none", data="null_counts", rep=j, mean=m, p=p, cartoons=k, kept_share=np.nan))
    for name, spec in ALLOCATORS.items():
        drawn = _run_allocator(anchor, contests_idx, fake, name, spec, n_null, rng)
        for j in range(n_null):
            f = _replay_frame(anchor, drawn[j])
            m, p, k = q.t_test(fx.matched_diffs(f, "topical")["diff"])
            runs.append(dict(allocator=name, data="null_counts", rep=j, mean=m, p=p, cartoons=k,
                             kept_share=len(f) / len(anchor)))
        log(f"replay {name} on null counts done")
    runs = pd.DataFrame(runs)
    runs.to_csv(os.path.join(out, "replay_runs.csv"), index=False)
    pd.concat(cart).merge(full[["diff"]].rename(columns={"diff": "full_diff"}).reset_index(), on="official") \
        .to_csv(os.path.join(out, "replay_cartoons.csv"), index=False)
    fp = pd.DataFrame(fp)
    fp.to_csv(os.path.join(out, "replay_fp.csv"), index=False)
    spreads = pd.DataFrame(spreads)
    spreads.to_csv(os.path.join(out, "replay_spread.csv"), index=False)
    # summary per allocator
    from scipy.stats import binomtest
    rows = []
    for name in ["none", *ALLOCATORS]:
        r = runs[(runs.allocator == name) & (runs.data == "real")]
        f = fp[fp.allocator == name]
        k, n = int((f.p < 0.05).sum()), len(f)
        ci = binomtest(k, n).proportion_ci() if n else None
        nul = runs[(runs.allocator == name) & (runs.data == "null_counts")]
        sp = spreads[spreads.allocator == name]
        row = dict(allocator=name, label=ALLOCATORS.get(name, {}).get("label", "full data (no replay)"),
                   share=ALLOCATORS.get(name, {}).get("share", 1.0), full_mean=full_mean, full_p=full_p,
                   replays=len(r) if len(r) else 0,
                   replay_mean=r["mean"].mean() if len(r) else full_mean,
                   replay_low=r["mean"].quantile(.025) if len(r) else np.nan,
                   replay_high=r["mean"].quantile(.975) if len(r) else np.nan,
                   power=(r["p"] < 0.05).mean() if len(r) else np.nan,
                   kept_share=r["kept_share"].mean() if len(r) else 1.0,
                   gini=sp["gini"].mean() if len(sp) else np.nan, med_mean=sp["med_mean"].mean() if len(sp) else np.nan,
                   lt20=sp["lt20"].mean() if len(sp) else np.nan, median_votes=sp["median"].mean() if len(sp) else np.nan,
                   fp_tests=n, fp_rate=k / n if n else np.nan, fp_low=ci.low if ci else np.nan,
                   fp_high=ci.high if ci else np.nan,
                   fp_p_excess=binomtest(k, n, 0.05, alternative="greater").pvalue if n else np.nan,
                   null_runs=len(nul), null_fp_rate=(nul["p"] < 0.05).mean() if len(nul) else np.nan,
                   null_mean=nul["mean"].mean() if len(nul) else np.nan)
        row["bias"] = row["replay_mean"] - full_mean
        row["attenuation"] = row["replay_mean"] / full_mean
        rows.append(row)
    pd.DataFrame(rows).to_csv(os.path.join(out, "replay_summary.csv"), index=False)


def step_perm(v, contests, out, n_perm):
    sub = v[v["topical"] | v["plain"]]
    fb = q.FixedBins(sub["official"], q.score_bins(sub["score"], sub["official"]), sub["polar"])
    label = sub["topical"].to_numpy()
    regime = contests["regime"].reindex(fb.contests).to_numpy()
    groups = {"all": np.ones(len(regime), bool), **{r: regime == r for r in REGIMES}}

    def stats_(diffs):
        x = diffs.to_numpy()
        return {g: np.nanmean(x[m]) for g, m in groups.items()}
    obs = stats_(fb.diffs(label))
    stable = np.argsort(fb.cell, kind="stable")
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[2])
    perms = pd.DataFrame([stats_(fb.diffs(q.permute_within(label, fb.cell, rng, stable))) for _ in range(n_perm)])
    perms.to_csv(os.path.join(out, "perm_null.csv"), index=False)
    rows = [dict(sample=g, cartoons=int(np.isfinite(fb.diffs(label).to_numpy()[m]).sum()), observed=obs[g],
                 null_mean=perms[g].mean(), null_low=perms[g].quantile(.025), null_high=perms[g].quantile(.975),
                 p_two_sided=(1 + (perms[g].abs() >= abs(obs[g])).sum()) / (1 + n_perm), n_perm=n_perm)
            for g, m in groups.items()]
    pd.DataFrame(rows).to_csv(os.path.join(out, "perm_summary.csv"), index=False)
    log("permutation done")


def step_split(v, contests, out, n_rep):
    sub = v.loc[v["topical"] | v["plain"], ["official", "topical", "plain", *pc.COUNTS]].reset_index(drop=True)
    regime = contests["regime"]
    rows = []
    for rep, child in enumerate(np.random.SeedSequence(SEED + 7).spawn(n_rep)):
        a, b = pc.split_counts(sub, np.random.default_rng(child))
        for mode, score in [("split", a["score"]), ("same_half", b["score"])]:
            per = fx.matched_diffs(sub, "topical", score=score, polar=b["polar"]).join(regime)
            rows.append(dict(rep=rep, mode=mode, sample="all", mean=per["diff"].mean(), cartoons=len(per),
                             above=int((per["diff"] > 0).sum())))
            for r, g in per.groupby("regime"):
                rows.append(dict(rep=rep, mode=mode, sample=r, mean=g["diff"].mean(), cartoons=len(g),
                                 above=int((g["diff"] > 0).sum())))
    reps = pd.DataFrame(rows)
    reps.to_csv(os.path.join(out, "split_reps.csv"), index=False)
    s = reps.groupby(["mode", "sample"]).agg(reps=("mean", "size"), mean=("mean", "mean"),
                                              low=("mean", lambda x: x.quantile(.025)),
                                              high=("mean", lambda x: x.quantile(.975)),
                                              positive_share=("mean", lambda x: (x > 0).mean()),
                                              cartoons=("cartoons", "median"), above=("above", "median"))
    s.reset_index().to_csv(os.path.join(out, "split_summary.csv"), index=False)
    log("split done")


def _rebuild(v, positions, tags_path, drop_topics=()):
    """Caption groups rebuilt with ``ch3x_groups.caption_flags`` on the >= 20-vote rows."""
    lexicon = grp.load_lexicon_ext()
    tags = pd.read_pickle(tags_path).iloc[positions]
    tags = tags[[t for t in tags.columns if t not in drop_topics]]
    lexicon = {t: s for t, s in lexicon.items() if t not in drop_topics}
    tags.index = v.index
    flags, _ = grp.caption_flags(v[["cartoon", "submission_end"]], lexicon, tags, grp.image_pairs())
    del tags
    gc.collect()
    return flags


def placebo_flags(v):
    """Canon placebo (evergreen names, ``placebo_names_v1``) as in the core ``placebo_groups`` but
    without the image/free split: canon = plain captions naming a canon entry, not 'contemporary'
    and without near-political vocabulary; plain' = plain minus contemporary, canon- and auto-named."""
    import re
    spec = pl.load_placebo()
    plain = v["plain"].to_numpy(bool)
    texts = v.loc[plain, "caption"]
    canon = np.zeros(len(v), bool)
    auto = np.zeros(len(v), bool)
    contemporary = np.zeros(len(v), bool)
    near = np.zeros(len(v), bool)
    names, _ = pl.canon_names(texts.to_frame("caption"), spec["canon"])
    canon[plain] = names.map(bool).to_numpy()
    auto[plain] = pl.auto_names(texts.to_frame("caption"), spec["auto"]["tokens"],
                                spec["auto"]["first_names"]).map(bool).to_numpy()
    cleaned = pl.world._texts(texts.to_frame("caption"))
    contemporary[plain] = cleaned.str.contains(pl._rx(spec["contemporary"])).to_numpy()
    near[plain] = cleaned.str.contains(re.compile(r"(?<![\w])(?:%s)(?![\w])" % NEAR, re.I)).to_numpy()
    group = plain & ~contemporary & canon & ~near
    base = plain & ~contemporary & ~(canon | auto)
    return group, base


def step_variants(v, positions, contests, out, quick=False):
    rows = []
    anchor = fx.anchor_mask(v)

    def add(name, d, group="topical", note="", est=None):
        est = est or (lambda x: fx.matched_diffs(x, group))
        per = est(d)
        r = summary_row(per, variant=name, sample="all", group=group, note=note)
        a = est(d[fx.anchor_mask(d)])
        rows.append(r)
        rows.append(summary_row(a, variant=name, sample="anchor", group=group, note=note))
        log(f"variant {name}: {r['mean']:+.4f} (p={r['p']:.2g})")

    add("primary", v)
    add("primary (free)", v, "free")
    add("primary (image)", v, "image")
    # strict lexicon
    flags = _rebuild(v, positions, os.path.join(grp.CACHE, "tags_strict.pkl"))
    add("strict lexicon", v.assign(topical=flags["topical"].to_numpy(), plain=flags["plain"].to_numpy()),
        note=f"topical {int(flags['topical'].sum())}, plain {int(flags['plain'].sum())}")
    del flags
    # without source 'wiki' topics (removed from the lexicon: their captions become plain if no other match)
    lexicon = grp.load_lexicon_ext()
    wiki = [t for t, s in lexicon.items() if s.get("source") == "wiki"]
    flags = _rebuild(v, positions, os.path.join(grp.CACHE, "tags_default.pkl"), wiki)
    moved = int((flags["plain"].to_numpy() & ~v["plain"].to_numpy()).sum())
    add("without wiki topics", v.assign(topical=flags["topical"].to_numpy(), plain=flags["plain"].to_numpy()),
        note=f"{len(wiki)} topics removed; {moved} captions moved to plain")
    del flags
    # Trump / COVID captions dropped (any date)
    tags = pd.read_pickle(os.path.join(grp.CACHE, "tags_default.pkl"))[["trump", "covid", "covid_vaccine"]]
    tags = tags.iloc[positions].to_numpy()
    add("without Trump", v[~tags[:, 0]], note=f"{int(tags[:, 0].sum())} captions dropped")
    covid = tags[:, 1] | tags[:, 2]
    add("without COVID", v[~covid], note=f"{int(covid.sum())} captions dropped")
    # dominant cartoons (pre-specified: 3 with the most topical captions in the >= 20-vote sample)
    top3 = v.groupby("official")["topical"].sum().nlargest(3).index.tolist()
    add("without dominant cartoons", v[~v["official"].isin(top3)], note="dropped " + ", ".join(map(str, top3)))
    for e in EPOCHS:
        add(f"without epoch {e}", v[v["epoch"] != e])
    add("without low_votes contests", v[~v["low_votes"]], note=f"{int(v.loc[v.low_votes, 'official'].nunique())} contests dropped")
    good = v["date_quality"].isin(["exact", "corrected", "derived", "external"])
    add("without approximate dates", v[good], note=f"{int(v.loc[~good, 'official'].nunique())} contests have approx/interpolated dates")
    hessel = v["description_source"] == "hessel"
    for g in ["topical", "free", "image"]:
        add("Hessel descriptions only", v[hessel], g, note=f"{int(v.loc[hessel, 'official'].nunique())} contests")
    add("topical_all (confirmatory + exploratory)", v, "topical_all")
    add("control topics", v, "control")
    add("length adjusted (tercile x score bin)", v, est=lambda x: q.length_matched(x))
    if "caption" in v:
        canon, base = placebo_flags(v)
        add("placebo: evergreen names (canon)", v.assign(canon=canon, plain=base), "canon",
            note=f"canon {int(canon.sum())}, plain' {int(base.sum())}")
        add("topical vs plain' (placebo baseline)", v.assign(plain=base), "topical")

        def paired(x):  # per cartoon: (topical - plain') - (canon - plain'), cartoons with both
            t = fx.matched_diffs(x, "topical")["diff"]
            c = fx.matched_diffs(x, "canon")["diff"]
            return (t - c).dropna().to_frame("diff")
        add("topical minus placebo (paired per cartoon; post hoc)", v.assign(canon=canon, plain=base), "topical-canon",
            note="post hoc (added after the smoke run showed a canon gap). Core placebo grid: 'current events' if this is > 0 and the canon gap covers 0 "
                 "or is <= 1/3 of the topical gap; 'partial' if both are > 0", est=paired)
    pd.DataFrame(rows).to_csv(os.path.join(out, "variants.csv"), index=False)


# --------------------------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------------------------


def _save(fig, out, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out, f"{name}.{ext}"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def figures(out):
    import seaborn as sns
    sns.set_theme(style="whitegrid", font_scale=0.9)
    pp = lambda x: 100 * x  # noqa: E731
    # 1. null distributions per regime
    sims = pd.read_csv(os.path.join(out, "null_sims.csv"))
    summ = pd.read_csv(os.path.join(out, "null_summary.csv"))
    obs = summ[(summ.outcome == "polar_matched") & (summ.run == "no_effect")].set_index("regime")["obs_mean"]
    panels = ["all", *REGIMES]
    fig, axes = plt.subplots(1, len(panels), figsize=(14, 3.0), sharey=False)
    for ax, r in zip(axes, panels):
        both = pp(sims[sims.regime == r]["mean"])
        lo, hi = min(both.min(), pp(obs[r]), 0), max(both.max(), pp(obs[r]))
        for run, col, lab in [("no_effect", COLORS["plain"], "null (no extra divisiveness)"),
                              ("planted", COLORS["control"], "null + planted effect")]:
            x = pp(sims[(sims.regime == r) & (sims.run == run)]["mean"])
            ax.hist(x, bins=25, color=col, alpha=0.85, label=lab, histtype="stepfilled")
        ax.axvline(pp(obs[r]), color=COLORS["topical"], lw=2.2, label="observed")
        ax.set_xlim(lo - 0.05 * (hi - lo), hi + 0.08 * (hi - lo))
        ax.set_title("all regimes" if r == "all" else f"regime {r}")
        ax.set_xlabel("topical − plain (pp)")
    axes[0].set_ylabel("simulations")
    axes[-1].legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.suptitle("Group-prior null: mean matched extreme-share difference, observed vs simulated", y=1.03)
    _save(fig, out, "fig_q4_null")
    # 2. replay bias / attenuation and false positives
    runs = pd.read_csv(os.path.join(out, "replay_runs.csv"))
    rs = pd.read_csv(os.path.join(out, "replay_summary.csv")).set_index("allocator")
    order = list(ALLOCATORS)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 3.6), gridspec_kw=dict(width_ratios=[1.3, 1], wspace=0.8))
    real = runs[(runs.data == "real") & runs.allocator.isin(order)].assign(pp=lambda t: pp(t["mean"]))
    sns.stripplot(data=real, y="allocator", x="pp", order=order, color=COLORS["topical"], alpha=0.6, ax=a1, size=4)
    nul = runs[(runs.data == "null_counts") & runs.allocator.isin(order)].assign(pp=lambda t: pp(t["mean"]))
    sns.stripplot(data=nul, y="allocator", x="pp", order=order, color=COLORS["plain"], alpha=0.6, ax=a1, size=4,
                  marker="D")
    a1.axvline(pp(rs["full_mean"].iloc[0]), color=COLORS["topical"], ls="--", lw=1.5)
    a1.axvline(0, color="black", lw=0.8)
    a1.set_yticks(range(len(order)), [ALLOCATORS[k]["label"] for k in order])
    a1.set(xlabel="anchor mean matched difference (pp)", ylabel="",
           title="Replays: real labels (coral) and null counts (grey);\ndashed = full-data anchor estimate")
    labels = ["full data", *[ALLOCATORS[k]["label"].split(" (")[0] for k in order]]
    keys = ["none", *order]
    y = np.arange(len(keys))
    a2.errorbar(pp(rs.loc[keys, "fp_rate"]), y, xerr=[pp(rs.loc[keys, "fp_rate"] - rs.loc[keys, "fp_low"]),
                                                      pp(rs.loc[keys, "fp_high"] - rs.loc[keys, "fp_rate"])],
                fmt="o", color=COLORS["image"], label="randomised labels")
    a2.plot(pp(rs.loc[keys, "null_fp_rate"]), y + 0.15, "D", color=COLORS["plain"], label="null counts, real labels")
    a2.axvline(5, color="black", ls=":", lw=1)
    a2.set_yticks(y, labels)
    a2.invert_yaxis()
    a2.set(xlabel="tests with p < 0.05 (%)", title="False-positive rate (α = 5%)")
    a2.legend(fontsize=7, loc="lower right")
    _save(fig, out, "fig_q4_replay")
    # 3. variants forest plot
    var = pd.read_csv(os.path.join(out, "variants.csv"))
    var = var[(var.group.isin(["topical", "canon", "control", "topical_all", "topical-canon"]))
              | var.variant.str.startswith("primary")]
    var["name"] = var.variant + np.where(var.group.isin(["free", "image"]) & ~var.variant.str.startswith("primary"),
                                         " (" + var.group + ")", "")
    names = list(dict.fromkeys(var["name"]))
    fig, ax = plt.subplots(figsize=(8, 0.32 * len(names) + 1.2))
    for sample, col, off, mk in [("all", COLORS["topical"], -0.15, "o"), ("anchor", COLORS["image"], 0.15, "s")]:
        s = var[var["sample"] == sample].set_index("name").reindex(names)
        yy = np.arange(len(names)) + off
        ax.errorbar(pp(s["mean"]), yy, xerr=[pp(s["mean"] - s["low"]), pp(s["high"] - s["mean"])], fmt=mk,
                    color=col, ms=4, lw=1, label="all cartoons" if sample == "all" else "uniform anchor")
    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set(xlabel="group − plain extreme-vote share at equal rating (pp, 95% t-interval over cartoons)",
           title="Q3 estimate under variants")
    ax.legend(fontsize=8, loc="lower right")
    _save(fig, out, "fig_q4_variants")


def _md(df, cols, fmt):
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join("" if isinstance(r[c], float) and np.isnan(r[c]) else fmt.get(c, str)(r[c])
                                       for c in cols) + " |")
    return "\n".join(lines)


def report(out, meta):
    P = lambda x: f"{100 * x:+.2f}" if np.isfinite(x) else ""  # noqa: E731
    G = lambda x: f"{x:.3g}"  # noqa: E731
    I = lambda x: f"{int(x)}"  # noqa: E731
    obs = pd.read_csv(os.path.join(out, "observed.csv")).set_index("sample")
    nul = pd.read_csv(os.path.join(out, "null_summary.csv"))
    rec = pd.read_csv(os.path.join(out, "null_planted_recovery.csv")).set_index("regime")
    rep = pd.read_csv(os.path.join(out, "replay_summary.csv")).set_index("allocator")
    perm = pd.read_csv(os.path.join(out, "perm_summary.csv")).set_index("sample")
    split = pd.read_csv(os.path.join(out, "split_summary.csv"))
    var = pd.read_csv(os.path.join(out, "variants.csv"))
    nm = nul[(nul.outcome == "polar_matched") & (nul.run == "no_effect")].set_index("regime")
    sp = split[split["mode"] == "split"].set_index("sample")

    # confirmation items
    c1 = obs.loc["all", "mean"] > 0 and obs.loc["all", "p"] < 0.05
    c2 = obs.loc["anchor", "mean"] > 0
    c3 = bool((nm.loc[["all", *REGIMES], "p_mean"] < 0.05).all())
    adapt = rep.loc[["klucb", "a3"]]
    c4 = bool((adapt["fp_p_excess"] >= 0.05).all())
    c5 = sp.loc["all", "mean"] > 0
    conf = pd.DataFrame([
        dict(item="1. pooled mean > 0, p < 0.05", value=f"{P(obs.loc['all', 'mean'])} pp, p = {obs.loc['all', 'p']:.2g}",
             met=c1),
        dict(item="2. uniform anchor positive", value=f"{P(obs.loc['anchor', 'mean'])} pp ({int(obs.loc['anchor', 'cartoons'])} cartoons)",
             met=c2),
        dict(item="3. group-prior null rejects (pooled and every regime)",
             value="; ".join(f"{r}: p = {nm.loc[r, 'p_mean']:.3g}" for r in ["all", *REGIMES]), met=c3),
        dict(item="4. replay: no false-positive excess for adaptive allocators (randomised labels)",
             value="; ".join(f"{k}: {100 * adapt.loc[k, 'fp_rate']:.1f}% (excess p = {adapt.loc[k, 'fp_p_excess']:.2g})"
                             for k in adapt.index), met=c4),
        dict(item="5. split-vote estimate keeps the sign", value=f"{P(sp.loc['all', 'mean'])} pp "
             f"({100 * sp.loc['all', 'positive_share']:.0f}% of replicates > 0)", met=c5)])
    conf.to_csv(os.path.join(out, "confirmation.csv"), index=False)

    # one row per check
    v_all = var[var["sample"] == "all"]
    checks = [dict(check="Observed Q3 (pooled, >= 20 votes)", estimate=P(obs.loc["all", "mean"]),
                   interval=f"[{P(obs.loc['all', 'low'])}, {P(obs.loc['all', 'high'])}], p = {obs.loc['all', 'p']:.2g}",
                   verdict="positive" if c1 else "not confirmed"),
              dict(check="Observed Q3, uniform anchor", estimate=P(obs.loc["anchor", "mean"]),
                   interval=f"[{P(obs.loc['anchor', 'low'])}, {P(obs.loc['anchor', 'high'])}], p = {obs.loc['anchor', 'p']:.2g}",
                   verdict="positive" if c2 else "not positive")]
    for r in ["all", *REGIMES]:
        checks.append(dict(check=f"Group-prior null, {r}", estimate=f"excess {P(nm.loc[r, 'excess'])}",
                           interval=f"null 95% [{P(nm.loc[r, 'null_low'])}, {P(nm.loc[r, 'null_high'])}], p = {nm.loc[r, 'p_mean']:.3g}",
                           verdict="rejects" if nm.loc[r, "p_mean"] < 0.05 else "does not reject"))
    for k in ["klucb", "a3", "uniform"]:
        checks.append(dict(check=f"Replay {ALLOCATORS[k]['label']}", estimate=f"bias {P(rep.loc[k, 'bias'])}, ratio {rep.loc[k, 'attenuation']:.2f}",
                           interval=f"FP {100 * rep.loc[k, 'fp_rate']:.1f}% [{100 * rep.loc[k, 'fp_low']:.1f}, {100 * rep.loc[k, 'fp_high']:.1f}]",
                           verdict="no FP excess" if rep.loc[k, "fp_p_excess"] >= 0.05 else "FP excess"))
    for r in ["all", *REGIMES]:
        checks.append(dict(check=f"Label permutation in score bins, {r}", estimate=P(perm.loc[r, "observed"]),
                           interval=f"p = {perm.loc[r, 'p_two_sided']:.3g} ({int(perm.loc[r, 'n_perm'])} perms)",
                           verdict="rejects" if perm.loc[r, "p_two_sided"] < 0.05 else "does not reject"))
    for r in ["all", *REGIMES]:
        checks.append(dict(check=f"Split-vote halves, {r}", estimate=P(sp.loc[r, "mean"]),
                           interval=f"reps 95% [{P(sp.loc[r, 'low'])}, {P(sp.loc[r, 'high'])}]",
                           verdict="sign kept" if sp.loc[r, "positive_share"] == 1 else
                           ("sign mostly kept" if sp.loc[r, "positive_share"] > 0.5 else "sign lost")))
    for _, r in v_all.iterrows():
        if r.variant.startswith("primary") and r.group != "topical":
            continue
        name = r.variant + (f" ({r.group})" if r.group in ("free", "image") else "")
        expect_null = r.group == "canon"
        ok = r["mean"] > 0 and r["p"] < 0.05
        verdict = ("placebo shows a gap" if ok else "placebo: no significant gap") if expect_null else \
            ("positive, p < 0.05" if ok else ("positive, n.s." if r["mean"] > 0 else "not positive"))
        checks.append(dict(check=f"Variant: {name}", estimate=P(r["mean"]),
                           interval=f"[{P(r['low'])}, {P(r['high'])}], p = {r['p']:.2g}", verdict=verdict))
    checks = pd.DataFrame(checks)
    checks.to_csv(os.path.join(out, "checks.csv"), index=False)

    va = var.pivot_table(index=["variant", "group"], columns="sample", values=["cartoons", "mean", "low", "high", "p"],
                         aggfunc="first", sort=False)
    vrows = []
    for (name, g), r in va.iterrows():
        vrows.append(dict(variant=name, group=g, all=f"{P(r[('mean', 'all')])} [{P(r[('low', 'all')])}, {P(r[('high', 'all')])}]",
                          p_all=G(r[("p", "all")]), n_all=I(r[("cartoons", "all")]),
                          anchor=(f"{P(r[('mean', 'anchor')])} [{P(r[('low', 'anchor')])}, {P(r[('high', 'anchor')])}]"
                                  if np.isfinite(r[("low", "anchor")]) else "n/a"),
                          n_anchor=I(r[("cartoons", "anchor")]) if np.isfinite(r[("cartoons", "anchor")]) else "0"))
    vrows = pd.DataFrame(vrows)
    notes = var[var["sample"] == "all"][["variant", "group", "note"]].dropna()

    rp = rep.reset_index()
    lines = [
        "# Q4: does the Q3 result survive the checks?",
        "",
        "Question: topical captions get a higher extreme-vote share than plain captions of the same drawing at "
        "equal rating (Q3: `ch3x_effects.matched_diffs(d, \"topical\")`, captions with >= 20 votes, mean over "
        "cartoons). Does that hold under the checks of the design (docs/ch3_extension_design.md, Q4 and "
        "'What counts as a confirmation')?",
        "",
        f"Command: `{meta['command']}`  ",
        f"Runtime: {meta['minutes']:.1f} min (steps: {meta['steps']}). Seeds fixed (base {SEED}).  ",
        f"Sizes: null_check {meta['n_sim']} null + {meta['n_sim']} planted simulations per regime "
        f"(one simulation of all four regimes took about 2 s); replay {meta['n_rep']} replays per allocator with "
        f"{meta['n_perm']} label randomisations each, plus {meta['n_null']} null-count replays per allocator; "
        f"{meta['perm']} label permutations; {meta['split']} split-vote replicates.",
        "",
        "Differences are in percentage points (pp) of extreme-vote share, topical minus plain.",
        "",
        "## Confirmation criteria (design)",
        "",
        _md(conf, ["item", "value", "met"], {}),
        "",
        "## All checks (one row per check)",
        "",
        _md(checks, ["check", "estimate", "interval", "verdict"], {}),
        "",
        "## 1. Group-prior null (`polarization_null.null_check`)",
        "",
        "Fake counts with no extra divisiveness for any group: each group keeps its own prior on true quality, "
        "each caption its vote total. Fitted per regime on the >= 20-vote captions that are plain, topical or "
        "control, in contests with >= 5 topical captions (the 366 cartoons of the Q3 estimate; the model cannot "
        "be fitted on contests with < 2 plain captions, e.g. 850 has one caption with >= 20 votes). The pooled "
        "null pairs simulation i of every regime. Planted control: "
        f"+{100 * rec['effect'].iloc[0]:.1f} pp extra extreme share on topical captions (the observed pooled "
        "mean, rounded).",
        "",
        _md(nm.reset_index().assign(regime=lambda t: pd.Categorical(t.regime, ["all", *REGIMES])).sort_values("regime"),
            ["regime", "drawings", "obs_mean", "null_mean", "null_low", "null_high", "excess", "p_mean"],
            {"drawings": I, "obs_mean": P, "null_mean": P, "null_low": P, "null_high": P, "excess": P, "p_mean": G}),
        "",
        "Planted-effect recovery (planted-run mean minus null-run mean) and power (share of planted runs above "
        "the null 95th percentile):",
        "",
        _md(rec.reset_index(), ["regime", "effect", "recovered", "recovered_share", "power"],
            {"effect": P, "recovered": P, "recovered_share": lambda x: f"{x:.2f}", "power": lambda x: f"{x:.2f}"}),
        "",
        "## 2. Replay of adaptive allocation on the uniform anchor",
        "",
        "Anchor = cartoons 635-659 and 540 (every caption there has >= 20 votes). Each replay re-allocates a "
        "budget (share of the contest's real votes) and draws each allotted vote without replacement from the "
        "caption's own votes; a caption cannot get more votes than it had. lil-KLUCB-like: 3 votes each, then "
        "rounds giving one vote to the 1% of captions with the highest lil-KL upper bound on the mean rating "
        "(threshold log(log2(2n)/0.1)). A3-like: a floor of 25% of the contest's mean votes for every caption, "
        "then rounds giving one vote to the 1% of captions with the highest current mean. Uniform: the same "
        "share of every caption's votes (reference: fewer votes, no adaptivity). The Q3 estimate is recomputed "
        "on each replay (>= 20-vote rule applied to the replayed counts). Real regimes for comparison "
        "(median over contests, contests.csv): A2 Gini 0.50, median/mean votes 0.57, 5.7% of captions < 20 "
        "votes; A3 Gini 0.33, median/mean 0.71, 0.6% < 20.",
        "",
        _md(rp, ["allocator", "share", "gini", "med_mean", "lt20", "median_votes", "replay_mean", "replay_low",
                 "replay_high", "bias", "attenuation", "power"],
            {"share": G, "gini": lambda x: f"{x:.2f}", "med_mean": lambda x: f"{x:.2f}", "lt20": lambda x: f"{100 * x:.1f}%",
             "median_votes": lambda x: f"{x:.0f}", "replay_mean": P, "replay_low": P, "replay_high": P, "bias": P,
             "attenuation": lambda x: f"{x:.2f}", "power": lambda x: f"{x:.2f}"}),
        "",
        "False positives (two-sided t over anchor cartoons, α = 0.05). Randomised labels: topical labels "
        "shuffled within contests among topical + plain captions (design). Null counts (additional check, not "
        "in the design): counts drawn from the group-prior null model fitted on the anchor (no extra "
        "divisiveness, groups keep their own true-quality distribution), real labels; this is the case where "
        "adaptive allocation could create a gap from quality differences.",
        "",
        _md(rp, ["allocator", "fp_tests", "fp_rate", "fp_low", "fp_high", "fp_p_excess", "null_runs", "null_fp_rate",
                 "null_mean"],
            {"fp_tests": I, "fp_rate": lambda x: f"{100 * x:.1f}%", "fp_low": lambda x: f"{100 * x:.1f}%",
             "fp_high": lambda x: f"{100 * x:.1f}%", "fp_p_excess": G, "null_runs": I,
             "null_fp_rate": lambda x: f"{100 * x:.1f}%" if np.isfinite(x) else "", "null_mean": P}),
        "",
        "## 3. Label permutation within score bins",
        "",
        _md(perm.reset_index(), ["sample", "cartoons", "observed", "null_low", "null_high", "p_two_sided"],
            {"cartoons": I, "observed": P, "null_low": P, "null_high": P, "p_two_sided": G}),
        "",
        "## 4. Split-vote halves",
        "",
        "`split`: rating (bins) from half A, extreme share from half B; `same_half`: both from half B (same "
        "number of votes, coupled noise).",
        "",
        _md(split, ["mode", "sample", "reps", "cartoons", "mean", "low", "high", "positive_share"],
            {"reps": I, "cartoons": I, "mean": P, "low": P, "high": P, "positive_share": lambda x: f"{x:.2f}"}),
        "",
        "## 5. Variants (all cartoons and uniform anchor; mean [95% t-interval] in pp)",
        "",
        _md(vrows, ["variant", "group", "all", "p_all", "n_all", "anchor", "n_anchor"], {}),
        "",
        "Notes per variant:",
        "",
        *[f"- {r.variant} ({r.group}): {r.note}" for r in notes.itertuples() if isinstance(r.note, str) and r.note],
        "",
        "Figures: `fig_q4_null.png`, `fig_q4_replay.png`, `fig_q4_variants.png` (and SVG).",
        "",
    ]
    with open(os.path.join(out, "summary.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n" + meta.get("reading", ""))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--steps", default="all", help="comma list of observed,null,replay,perm,split,variants,report")
    ap.add_argument("--quick", action="store_true", help="small sizes for a smoke run (output in <out>/quick)")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--n-sim", type=int, default=200)
    ap.add_argument("--n-rep", type=int, default=30)
    ap.add_argument("--n-perm-replay", type=int, default=20)
    ap.add_argument("--n-null", type=int, default=20)
    ap.add_argument("--perm", type=int, default=1000)
    ap.add_argument("--split", type=int, default=50)
    a = ap.parse_args(argv)
    if a.quick:
        a.out = os.path.join(a.out, "quick")
        a.n_sim, a.n_rep, a.n_perm_replay, a.n_null, a.perm, a.split = 5, 3, 3, 2, 20, 3
    os.makedirs(a.out, exist_ok=True)
    steps = ["observed", "null", "replay", "perm", "split", "variants", "report"] if a.steps == "all" else a.steps.split(",")
    t0 = monotonic()
    meta_path = os.path.join(a.out, "meta.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    if set(steps) - {"report"}:
        v, positions, contests = load(with_text="variants" in steps)
        log(f"loaded {len(v)} captions with >= 20 votes")
        per = step_observed(v, contests, a.out) if "observed" in steps else None
        effect = round(float((per if per is not None else fx.matched_diffs(v, "topical"))["diff"].mean()), 3)
        if "null" in steps:
            step_null(v, a.out, a.n_sim, effect)
        if "replay" in steps:
            step_replay(v, a.out, a.n_rep, a.n_perm_replay, a.n_null)
        if "perm" in steps:
            step_perm(v, contests, a.out, a.perm)
        if "split" in steps:
            step_split(v, contests, a.out, a.split)
        if "variants" in steps:
            step_variants(v, positions, contests, a.out)
        del v
        gc.collect()
        meta.setdefault("step_minutes", {})[",".join(s for s in steps if s != "report")] = (monotonic() - t0) / 60
    meta.update(n_sim=a.n_sim, n_rep=a.n_rep, n_perm=a.n_perm_replay, n_null=a.n_null, perm=a.perm, split=a.split,
                command="python -m src.scripts.ch3x_q4_checks" + (" --quick" if a.quick else ""),
                steps="observed, null, replay, perm, split, variants, report")
    meta["minutes"] = sum(meta.get("step_minutes", {}).values())
    json.dump(meta, open(meta_path, "w"), indent=1)
    if "report" in steps:
        reading = os.path.join(a.out, "reading.md")
        meta["reading"] = open(reading).read() if os.path.exists(reading) else ""
        figures(a.out)
        report(a.out, meta)
        log(f"report written to {a.out}")


if __name__ == "__main__":
    main()
