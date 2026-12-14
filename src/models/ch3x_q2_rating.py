"""Chapter 3 extension, Q2 "are topical captions better rated?" (docs/ch3_extension_design.md).

- Primary: per cartoon, share of a group's captions in the top 10% of ALL the cartoon's captions
  (empirical-Bayes shrunk score, ``ch3x_effects.rank_frame``) minus the same share for plain
  captions (``ch3x_effects.top_share_diffs``); summarised over cartoons with >= 5 group captions.
- Secondary 1: official finalists (contests 615-831). Finalist texts are matched to captions of the
  same contest with ``normalize_caption``; statistic = mean over contests of (topical share among
  the matched finalists - topical share among all the contest's captions); null = the topical label
  shuffled among each contest's captions (a hypergeometric draw per contest).
- Secondary 2: rating z difference (group - plain, z within cartoon) on the uniform anchor.
"""

import numpy as np
import pandas as pd

from src.models import ch3x_effects as fx
from src.models import ch3x_groups, ch3x_topics, world
from src.utils.text import normalize_caption

# groups compared with plain captions (headline: topical)
GROUPS = ("topical", "image", "free", "control", "control_image", "control_free",
          "news_event", "persistent_politics", "persistent_issue", "v1_topics", "new_topics", "topical_all")
RANK_COLS = ["official", "cartoon", "score", "se", "plain", *GROUPS]
FINALIST_RANGE = (615, 831)


def ranked(d):
    """Q2 ranking table on the columns needed here (narrow, to avoid copying the whole caption table)."""
    return fx.rank_frame(d[[c for c in RANK_COLS if c in d]])


def top_diffs(rf, groups=GROUPS, top=fx.TOP, min_n=fx.MIN_N):
    """Per cartoon top-share difference for each group: dict group -> frame (diff, se, n_group)."""
    return {g: fx.top_share_diffs(rf, g, top=top, min_n=min_n) for g in groups}


def top_share_detail(rf, group, top=fx.TOP, min_n=fx.MIN_N, rank_col="shrunk", contest_col="official"):
    """``fx.top_share_diffs`` with the two shares, the plain count and a pooled-proportion SE.

    Post hoc: the shared SE sqrt(a(1-a)/n_g + b(1-b)/n_p) is ~0 when no group caption reaches the
    top (a = 0), so those cartoons dominate the random-effects mean. ``se_pooled`` uses the pooled
    share p of group + plain captions: sqrt(p(1-p)(1/n_g + 1/n_p)).
    """
    rank = rf.groupby(contest_col)[rank_col].rank(ascending=False, pct=True, method="first")
    frame = pd.DataFrame({"c": rf[contest_col].to_numpy(), "top": (rank <= top).to_numpy(),
                          "g": rf[group].to_numpy(), "p": rf["plain"].to_numpy()})
    frame["tg"], frame["tp"] = frame["top"] & frame["g"], frame["top"] & frame["p"]
    s = frame.groupby("c")[["g", "p", "tg", "tp"]].sum()
    s = s[(s["g"] >= min_n) & (s["p"] > 0)]
    out = pd.DataFrame({"share_group": s["tg"] / s["g"], "share_plain": s["tp"] / s["p"],
                        "n_group": s["g"].astype(int), "n_plain": s["p"].astype(int)})
    out["diff"] = out["share_group"] - out["share_plain"]
    pooled = (s["tg"] + s["tp"]) / (s["g"] + s["p"])
    out["se_pooled"] = np.sqrt(pooled * (1 - pooled) * (1 / s["g"] + 1 / s["p"]))
    return out.rename_axis(contest_col)


def summary_table(per, contests, by=("regime", "epoch"), anchor=fx.UNIFORM_ANCHOR):
    """``summarize`` over all cartoons, by each contest attribute in ``by`` and on the uniform anchor.

    ``per``: per-cartoon frame indexed by official contest number; ``contests``: contest table.
    Long table with columns split (all/regime/epoch/anchor), level and the summary statistics.
    If ``per`` has ``se_pooled`` (``top_share_detail``), the post hoc random-effects mean with that SE
    is added as ``ph_re_mean``, ``ph_re_se``, ``ph_re_p``; mean shares of group and plain as well.
    """
    table = contests.set_index("official")

    def extra(sub):
        if "se_pooled" not in sub:
            return {}
        re = fx.random_effects(sub["diff"], sub["se_pooled"])
        return dict(ph_re_mean=re["re_mean"], ph_re_se=re["re_se"], ph_re_p=re["re_p"],
                    share_group=sub["share_group"].mean(), share_plain=sub["share_plain"].mean())

    joined = per.join(table[list(by) + ["cartoon"]].rename(columns={"cartoon": "_cartoon"}))
    rows = [dict(split="all", level="all", **fx.summarize(per).to_dict(), **extra(per))]
    for col in by:
        s = fx.summarize_by(per, table, col).drop(index="all")
        groups = dict(list(joined.groupby(col)))
        rows += [dict(split=col, level=lvl, **r.dropna().to_dict(), **extra(groups[lvl])) for lvl, r in s.iterrows()]
    sub = joined[joined["_cartoon"].isin(anchor)]
    rows.append(dict(split="anchor", level="635-659 + 540", **fx.summarize(sub).to_dict(), **extra(sub)))
    return pd.DataFrame(rows)


def flags_without(d, tags, drop_topics, lexicon=None, pairs=None):
    """Caption groups rebuilt without ``drop_topics`` (lexicon and tag subsets; ``caption_flags``).

    ``tags``: caption x topic matches aligned with ``d``'s rows. Captions matched only by a dropped
    topic become plain, as if the topics had never been in the lexicon.
    """
    lexicon = ch3x_groups.load_lexicon_ext() if lexicon is None else lexicon
    pairs = ch3x_groups.image_pairs() if pairs is None else pairs
    keep = [t for t in tags.columns if t not in set(drop_topics)]
    flags, _ = ch3x_groups.caption_flags(d[["cartoon", "submission_end"]], {t: lexicon[t] for t in keep},
                                         tags[keep], pairs)
    return flags


# ---- Secondary 1: official finalists -------------------------------------------------------

def match_finalists(d, official, text_col="caption", contest_col="official"):
    """Match each contest's finalist texts to its own captions by ``normalize_caption``.

    ``official``: frame with ``official`` and ``finalists`` (list of texts), e.g. ``nextml.load_official()``.
    Returns one row per finalist: official, rank (1 = winner), text, matched (bool), n_rows (caption
    rows with that normalised text in the contest) and the ``topical``/``plain`` flag of the match
    (any matched row). Contests absent from ``d`` get matched = False and contest_in_data = False.
    """
    contests = set(official["official"])
    sub = d.loc[d[contest_col].isin(contests), [contest_col, text_col, "topical", "plain"]]
    keys = pd.DataFrame({"official": sub[contest_col].to_numpy(),
                         "norm": [normalize_caption(t) for t in sub[text_col].to_numpy()],
                         "topical": sub["topical"].to_numpy(), "plain": sub["plain"].to_numpy()})
    lookup = keys.groupby(["official", "norm"]).agg(n_rows=("topical", "size"), topical=("topical", "any"),
                                                   plain=("plain", "any"))
    in_data = set(keys["official"])
    rows = []
    for c, texts in zip(official["official"], official["finalists"]):
        for rank, text in enumerate(texts, 1):
            key = (c, normalize_caption(text))
            hit = key in lookup.index
            rec = lookup.loc[key] if hit else None
            rows.append(dict(official=c, rank=rank, text=text, contest_in_data=c in in_data, matched=hit,
                             n_rows=int(rec["n_rows"]) if hit else 0,
                             topical=bool(rec["topical"]) if hit else np.nan,
                             plain=bool(rec["plain"]) if hit else np.nan))
    return pd.DataFrame(rows)


def finalist_table(d, matches, contest_col="official"):
    """Per contest: finalists, matched, match rate, topical share among matched finalists and among
    all captions (and the same for plain); diff = finalist topical share - all-caption share."""
    base = d.groupby(contest_col).agg(n_captions=("topical", "size"), n_topical=("topical", "sum"),
                                      share_all=("topical", "mean"), plain_all=("plain", "mean"))
    m = matches.groupby("official").agg(finalists=("text", "size"), matched=("matched", "sum"),
                                        in_data=("contest_in_data", "first"))
    hit = matches[matches["matched"]].astype({"topical": bool, "plain": bool})
    f = hit.groupby("official").agg(topical_finalists=("topical", "sum"), share_finalists=("topical", "mean"),
                                    plain_finalists=("plain", "mean"))
    out = m.join(f).join(base.rename_axis("official"))
    out["match_rate"] = out["matched"] / out["finalists"]
    out["diff"] = out["share_finalists"] - out["share_all"]
    return out


def finalist_permutation(table, n_perm=10000, seed=2026):
    """Within-contest permutation of the topical label (contests with >= 1 matched finalist).

    Shuffling the label among a contest's N captions (K topical) and reading it off its k matched
    finalists gives a hypergeometric(K, N - K, k) topical count. Statistic: mean over contests of
    (finalist share - K/N). Returns (dict(observed, null_mean, null_sd, p two-sided, ...), null draws).
    """
    t = table[(table["matched"] > 0) & table["n_captions"].notna()]
    k, big_k, n = (t["matched"].to_numpy(int), t["n_topical"].to_numpy(int), t["n_captions"].to_numpy(int))
    rng = np.random.default_rng(seed)
    draws = rng.hypergeometric(big_k, n - big_k, k, size=(n_perm, len(t)))
    null = (draws / k - big_k / n).mean(axis=1)
    obs = float(t["diff"].mean())
    # the null has expectation 0 exactly (E[draw / k] = K / N), so two-sided p uses |null| >= |obs|
    p = (1 + np.sum(np.abs(null) >= abs(obs) - 1e-12)) / (n_perm + 1)
    return dict(observed=obs, null_mean=float(null.mean()), null_sd=float(null.std(ddof=1)), p=float(p),
                n_perm=n_perm, contests=len(t), finalists=int(k.sum()),
                topical_finalists=int(t["topical_finalists"].sum()),
                expected_topical=float((k * big_k / n).sum())), null


def tag_unmatched(matches, contests, lexicon=None, pairs=None):
    """Post hoc: group flags of unmatched finalist texts, tagged like captions of their contest.

    ``contests``: contest table (official, cartoon, submission_end). Returns ``matches`` with a
    ``topical_any`` column = data flag for matched finalists, lexicon tag for unmatched ones.
    """
    lexicon = ch3x_groups.load_lexicon_ext() if lexicon is None else lexicon
    pairs = ch3x_groups.image_pairs() if pairs is None else pairs
    table = contests.set_index("official")
    todo = matches[~matches["matched"] & matches["contest_in_data"]]
    mini = pd.DataFrame({"caption": todo["text"].to_numpy(), "cartoon": table.loc[todo["official"], "cartoon"].to_numpy(),
                         "submission_end": pd.to_datetime(table.loc[todo["official"], "submission_end"]).to_numpy()})
    tags = ch3x_topics.tag_dated(mini, lexicon)
    flags, _ = ch3x_groups.caption_flags(mini, lexicon, tags, pairs)
    out = matches.copy()
    out["topical_any"] = out["topical"]
    out.loc[todo.index, "topical_any"] = flags["topical"].to_numpy()
    return out


# ---- Secondary 2: rating z on the uniform anchor -------------------------------------------

def z_diffs(d, group, min_n=fx.MIN_N, value="z", contest_col="official"):
    """Per cartoon: mean z of the group minus plain (``world.diff_vs_plain``, as in the core) with an SE."""
    out = world.diff_vs_plain(d, group, value=value, group_col=contest_col)
    sub = d[d[group] | d["plain"]]
    var = sub.groupby([sub[contest_col], sub[group].rename("g")])[value].var().unstack()
    out["se"] = np.sqrt(var[True] / out["n_topical"] + var[False] / out["n_rest"])
    out = out[out["n_topical"] >= min_n].rename(columns={"n_topical": "n_group", "n_rest": "n_plain"})
    return out[["diff", "se", "n_group", "n_plain", "mean_topical", "mean_rest"]]
