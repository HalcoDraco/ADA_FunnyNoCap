"""Chapter 3 extension, Q3: are topical captions more divisive at equal rating?

docs/ch3_extension_design.md, "Q3 More divisive". Outcome: extreme-vote share
(funny + not_funny) / votes of a group's captions minus the plain captions of the same cartoon,
at equal mean rating, summarised over cartoons with >= 5 group captions.

- primary: ``ch3x_effects.matched_diffs`` (20 within-contest score bins, bin differences
  weighted by the group's caption count) on the >= 20-vote sample (``ch3x_effects.vote_sample``);
- secondary: within-contest quadratic adjustment (``world.residual_within``, then group - plain
  mean, as ``polarization_checks.polar_diffs`` 'polar_adjusted') and vote-weighted bins (bin
  differences weighted by the group's votes);
- the same estimates on all captions (no vote filter) are a descriptive comparison with the core.

Regime / epoch differences are descriptive; nothing here assumes random vote assignment.
"""

import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import world

GROUPS = ("topical", "image", "free", "news_event", "persistent_politics", "persistent_issue",
          "control", "control_free", "control_image")
ESTIMATORS = ("matched", "adjusted", "vote_weighted")
COLS = ["official", "cartoon", "votes", "score", "polar", "plain", *GROUPS]
ANCHOR = fx.UNIFORM_ANCHOR                      # cartoons 635-659 and 540 (design anchor)
ANCHOR_510 = ANCHOR + tuple(range(510, 520))    # sensitivity: + RoundRobin 510-519 (few votes)
CORE_WINDOW = tuple(range(635, 660))            # the core chapter's 22 drawings (descriptive)
SUBSETS = {"anchor": ANCHOR, "anchor+510-519": ANCHOR_510, "core window 635-659": CORE_WINDOW}


def slim(d, groups=GROUPS):
    """Only the columns Q3 needs (keeps memory low on the 2.26 M-row table)."""
    return d[["official", "cartoon", "votes", "score", "polar", "plain", *groups]]


def score_decile(d, contest_col="official"):
    """Within-contest decile (1 = lowest scored 10%) of each caption's mean rating, over all captions."""
    pct = d.groupby(contest_col)["score"].rank(method="first", pct=True)
    return np.ceil(pct * 10).clip(1, 10).astype(int).to_numpy()


def drop_shares(d, by, min_votes=fx.MIN_VOTES, groups=("topical", "plain")):
    """Share of captions with fewer than ``min_votes`` votes (dropped from the Q3 sample) per level
    of ``by`` (a column or an array aligned with d), for all captions and each group."""
    key = d[by].to_numpy() if isinstance(by, str) else np.asarray(by)
    frame = pd.DataFrame({"by": key, "drop": (d["votes"] < min_votes).to_numpy()})
    out = frame.groupby("by")["drop"].agg(n="size", dropped="sum", share="mean")
    for g in groups:
        m = d[g].to_numpy()
        out = out.join(frame[m].groupby("by")["drop"].agg(**{f"n_{g}": "size", f"share_{g}": "mean"}))
    total = dict(n=len(frame), dropped=int(frame["drop"].sum()), share=frame["drop"].mean())
    for g in groups:
        m = d[g].to_numpy()
        total.update({f"n_{g}": int(m.sum()), f"share_{g}": frame.loc[m, "drop"].mean()})
    out.loc["all"] = pd.Series(total)
    return out.rename_axis(by if isinstance(by, str) else "level")


def _matched_weighted(score, polar, in_group, weight, bins=fx.BINS):
    """``ch3x_effects._matched_one`` with bin differences weighted by the sum of ``weight`` over the
    group's captions in the bin (weight = votes: vote-weighted bins; weight = 1: the primary)."""
    b = pd.qcut(pd.Series(score).rank(method="first"), bins, labels=False).to_numpy()
    frame = pd.DataFrame({"b": b, "g": in_group, "p": polar, "w": np.where(in_group, weight, 0.0)})
    st = frame.groupby(["b", "g"])["p"].agg(["mean", "var", "count"]).unstack("g")
    st = st.dropna(subset=[("mean", True), ("mean", False)])
    if st.empty:
        return np.nan, np.nan, 0
    w = frame.groupby("b")["w"].sum().reindex(st.index).to_numpy(float)
    n_g, n_p = st[("count", True)].to_numpy(float), st[("count", False)].to_numpy(float)
    diff = st[("mean", True)].to_numpy() - st[("mean", False)].to_numpy()
    pooled = frame.groupby("b")["p"].var().reindex(st.index).to_numpy()
    var_g = np.where(n_g < 2, pooled, st[("var", True)].to_numpy())
    var_p = np.where(n_p < 2, pooled, st[("var", False)].to_numpy())
    var = np.nan_to_num(var_g) / n_g + np.nan_to_num(var_p) / n_p
    wn = w / w.sum()
    return float(np.sum(wn * diff)), float(np.sqrt(np.sum(wn ** 2 * var))), int(n_g.sum())


def vote_weighted_diffs(d, group, min_n=fx.MIN_N, bins=fx.BINS, contest_col="official"):
    """Per cartoon: matched difference with bins weighted by the group's votes (diff, se, n_group)."""
    sub = d.loc[d[group] | d["plain"], [contest_col, "score", "polar", "votes", group]]
    rows = {}
    for c, g in sub.groupby(contest_col):
        m = g[group].to_numpy()
        if m.sum() < min_n:
            continue
        rows[c] = _matched_weighted(g["score"].to_numpy(), g["polar"].to_numpy(), m,
                                    g["votes"].to_numpy(float), bins)
    return pd.DataFrame.from_dict(rows, orient="index", columns=["diff", "se", "n_group"]).rename_axis(contest_col)


def adjusted_residual(d, contest_col="official"):
    """Extreme share minus a quadratic in score fitted within each contest on all its captions
    (``world.residual_within``, as ``polar_diffs`` 'polar_adjusted')."""
    return world.residual_within(d[[contest_col, "polar", "score"]], "polar", "score", contest_col, 2).to_numpy()


def adjusted_diffs(d, group, resid, min_n=fx.MIN_N, contest_col="official"):
    """Per cartoon: mean residual of the group minus plain captions, with a two-sample SE."""
    m = (d[group] | d["plain"]).to_numpy()
    frame = pd.DataFrame({"c": d[contest_col].to_numpy()[m], "g": d[group].to_numpy()[m],
                          "r": np.asarray(resid)[m]})
    st = frame.groupby(["c", "g"])["r"].agg(["mean", "var", "count"]).unstack("g")
    if ("count", True) not in st or ("count", False) not in st:
        return pd.DataFrame(columns=["diff", "se", "n_group"]).rename_axis(contest_col)
    st = st[st[("count", True)].fillna(0) >= min_n].dropna(subset=[("mean", False)])
    out = pd.DataFrame({"diff": st[("mean", True)] - st[("mean", False)],
                        "se": np.sqrt(st[("var", True)] / st[("count", True)]
                                      + st[("var", False)] / st[("count", False)]),
                        "n_group": st[("count", True)].astype(int)})
    return out.rename_axis(contest_col)


def per_cartoon(d, contests, sample, groups=GROUPS, estimators=ESTIMATORS):
    """Tidy per-cartoon table (sample, estimator, group, official, cartoon, diff, se, n_group,
    n_plain, regime, epoch, anchor) for every group and estimator on the caption frame ``d``."""
    resid = adjusted_residual(d) if "adjusted" in estimators else None
    n_plain = d.loc[d["plain"]].groupby("official").size().rename("n_plain")
    meta = contests.set_index("official")[["cartoon", "regime", "epoch"]]
    frames = []
    for group in groups:
        for est in estimators:
            if est == "matched":
                pc = fx.matched_diffs(d, group)
            elif est == "adjusted":
                pc = adjusted_diffs(d, group, resid)
            else:
                pc = vote_weighted_diffs(d, group)
            pc = pc.join(n_plain).join(meta)
            frames.append(pc.reset_index().assign(sample=sample, estimator=est, group=group))
    out = pd.concat(frames, ignore_index=True)
    out["anchor"] = out["cartoon"].isin(ANCHOR)
    cols = ["sample", "estimator", "group", "official", "cartoon", "diff", "se", "n_group", "n_plain",
            "regime", "epoch", "anchor"]
    return out[cols]


def summary_table(pc, contests):
    """``summarize`` over cartoons for each (sample, estimator, group): rows 'all', each regime,
    each epoch and the subsets in ``SUBSETS`` (anchor, anchor + 510-519, core window)."""
    rows = []
    for (sample, est, group), g in pc.groupby(["sample", "estimator", "group"], sort=False):
        per = g.set_index("official")[["diff", "se"]]
        for by in ("regime", "epoch"):
            tab = fx.summarize_by(per, contests, by)
            for level, r in tab.iterrows():
                if by == "epoch" and level == "all":
                    continue
                rows.append(dict(sample=sample, estimator=est, group=group,
                                 split="all" if level == "all" else by, level=level, **r.to_dict()))
        for name, cartoons in SUBSETS.items():
            sub = g[g["cartoon"].isin(cartoons)].set_index("official")[["diff", "se"]]
            rows.append(dict(sample=sample, estimator=est, group=group, split="subset", level=name,
                             **fx.summarize(sub).to_dict()))
    return pd.DataFrame(rows)


def bin_profile(d, group="topical", min_n=fx.MIN_N, bins=fx.BINS, contest_col="official"):
    """Extreme share of group and plain captions per within-contest score bin (the primary's bins).

    Per cartoon with >= ``min_n`` group captions and per bin, the group and plain means; then for
    each bin the mean over cartoons where both sides are present, its SE over cartoons and the
    mean difference; ``score_diff`` (group - plain mean rating inside the bin, averaged over cartoons)
    is a balance diagnostic. Returns one row per bin.
    """
    sub = d.loc[d[group] | d["plain"], [contest_col, "score", "polar", group]]
    parts = []
    for c, g in sub.groupby(contest_col):
        if g[group].sum() < min_n:
            continue
        b = pd.qcut(g["score"].rank(method="first"), bins, labels=False).to_numpy()
        m = g.groupby([b, g[group].to_numpy()])[["polar", "score"]].mean().unstack().dropna()
        parts.append(pd.DataFrame({"bin": m.index + 1, "group": m[("polar", True)].to_numpy(),
                                   "plain": m[("polar", False)].to_numpy(),
                                   "score_diff": (m[("score", True)] - m[("score", False)]).to_numpy(), "c": c}))
    frame = pd.concat(parts, ignore_index=True)
    frame["diff"] = frame["group"] - frame["plain"]
    agg = frame.groupby("bin").agg(cartoons=("c", "size"), group=("group", "mean"), plain=("plain", "mean"),
                                   diff=("diff", "mean"), se_group=("group", "sem"),
                                   se_plain=("plain", "sem"), se_diff=("diff", "sem"),
                                   score_diff=("score_diff", "mean"))
    return agg.reset_index()


def confirmation(summary, sample="vote20", estimator="matched", group="topical"):
    """The design's Q3 criteria that belong to this analysis: pooled mean > 0 with p < 0.05
    (t over cartoons, two-sided) and the uniform anchor positive."""
    s = summary[(summary["sample"] == sample) & (summary["estimator"] == estimator) & (summary["group"] == group)]
    pooled = s[s["split"] == "all"].iloc[0]
    anchor = s[(s["split"] == "subset") & (s["level"] == "anchor")].iloc[0]
    return dict(pooled_mean=pooled["mean"], pooled_p=pooled["p"], pooled_cartoons=int(pooled["cartoons"]),
                pooled_ok=bool(pooled["mean"] > 0 and pooled["p"] < 0.05),
                anchor_mean=anchor["mean"], anchor_low=anchor["low"], anchor_high=anchor["high"],
                anchor_p=anchor["p"], anchor_cartoons=int(anchor["cartoons"]),
                anchor_ok=bool(anchor["mean"] > 0))
