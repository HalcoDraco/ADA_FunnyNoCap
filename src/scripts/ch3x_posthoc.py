"""Chapter 3 extension: two POST HOC checks requested by the verification round (13 Dec 2026).

Usage (repo root; about 30 s each, Q2-sized):
    python -m src.scripts.ch3x_posthoc finalists    # -> reports/ch3_extension/q2_rating/finalists_no_covid_post_hoc.csv
    python -m src.scripts.ch3x_posthoc gaps         # -> reports/ch3_extension/topics/group_gaps_post_hoc.csv

Both are POST HOC (added after seeing the results; no decision rule was pre-specified). Design change log:
docs/ch3_extension_design.md, "Post hoc checks after verification (13 Dec 2026)".

finalists  Q2 secondary 1 (official finalists, contests 615-831) without COVID, with the code path of
           src/scripts/ch3x_q2_rating.py (``q2.match_finalists``, ``q2.finalist_table``,
           ``q2.finalist_permutation``: hypergeometric within-contest null, 10,000 draws, seed 2026):
             remove   the topic leaves the lexicon and the caption groups are rebuilt
                      (``q2.flags_without``, as the human-check sensitivity): captions matched only by it
                      become plain;
             exclude  captions matched by it (any date) leave the contest pool; finalists whose text
                      matches only such captions become unmatched.
           Topic sets: ``covid`` alone (the topic dropped in the human-check decomposition) and
           ``covid`` + ``covid_vaccine`` (the COVID definition of Q4 / Q5). The baseline row must
           reproduce finalists_test.csv (asserted). Rows by regime, epoch and epoch block (P3-P4 / other).
gaps       Captions in no caption group of ``ch3x_groups.caption_flags``: a confirmatory control match
           plus a topical match of the exploratory set and no confirmatory topical match (any date) is
           neither control (control requires no non-control match of any set) nor exploratory_only
           (it has a confirmatory match) nor topical / out_of_window / plain. Counted on all captions
           and on those with >= 20 votes; also news_event topics with zero in-window matches.
"""

import argparse
import os
import time

import numpy as np
import pandas as pd

from src.data.nextml import load_official
from src.models import ch3x_effects as fx
from src.models import ch3x_groups
from src.models import ch3x_q2_rating as q2
from src.models.polarization_checks import COUNTS
from src.models.project_analysis import TOPICAL_KINDS

Q2_OUT = os.path.join("reports", "ch3_extension", "q2_rating")
TOPICS_OUT = os.path.join("reports", "ch3_extension", "topics")
CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
TAGS = os.path.join(ch3x_groups.CACHE, "tags_default.pkl")
IN_WINDOW = os.path.join(ch3x_groups.CACHE, "in_window_default.pkl")
SEED, N_PERM = 2026, 10000
STATUS = "post hoc (verification round, 13 Dec 2026; no pre-specified rule)"
COVID_SETS = {"covid": ["covid"], "covid + covid_vaccine": ["covid", "covid_vaccine"]}
COVID_EPOCHS = ("P3", "P4")
# published finalist result (finalists_test.csv) that the baseline must reproduce
PUBLISHED = dict(topical_finalists=5, expected_topical=19.743345838862624, p=0.0012998700129987)


def log(msg, t0=[time.time()]):
    print(f"[{time.time() - t0[0]:5.0f}s] {msg}", flush=True)


# ---------------------------------------------------------------------------------------------
# A1: finalists without COVID
# ---------------------------------------------------------------------------------------------

def finalist_split_rows(fin):
    """Observed vs expected topical finalists: all contests, by regime, by epoch and by epoch block
    (P3-P4 vs the other epochs). ``fin``: ``q2.finalist_table`` joined with regime and epoch."""
    used = fin[fin["matched"] > 0].copy()
    used["epoch_block"] = np.where(used["epoch"].isin(COVID_EPOCHS), "P3-P4", "outside P3-P4")
    rows = []
    for col in ("all", "regime", "epoch", "epoch_block"):
        groups = [("all", used)] if col == "all" else list(used.groupby(col))
        for lvl, g in groups:
            rows.append(dict(split=col, level=lvl, contests=len(g), finalists=int(g["matched"].sum()),
                             topical_finalists=int(g["topical_finalists"].sum()),
                             expected=float((g["matched"] * g["share_all"]).sum()), mean_diff=float(g["diff"].mean())))
    return rows


def finalist_variant(d, official, contests, n_perm=N_PERM, seed=SEED):
    """Finalist test on caption table ``d`` (columns official, caption, topical, plain), as in
    ``ch3x_q2_rating`` secondary 1. Returns (test dict, split rows)."""
    matches = q2.match_finalists(d, official)
    fin = q2.finalist_table(d, matches).join(contests.set_index("official")[["regime", "epoch"]])
    test, _ = q2.finalist_permutation(fin, n_perm=n_perm, seed=seed)
    test["matched_total"] = int(matches.loc[matches["contest_in_data"], "matched"].sum())
    return test, finalist_split_rows(fin)


def finalists(n_perm=N_PERM):
    contests = pd.read_csv(CONTESTS)
    contests = contests[contests["excluded"].isna()]
    d = fx.load_captions()
    lexicon = ch3x_groups.load_lexicon_ext()
    official = load_official()
    tags = pd.read_pickle(TAGS).loc[d["caption_id"].to_numpy()].reset_index(drop=True)
    pairs = ch3x_groups.image_pairs()
    base_cols = ["official", "caption", "topical", "plain"]
    rows = []

    def add(variant, mechanism, dropped, frame, note):
        test, split = finalist_variant(frame, official, contests, n_perm=n_perm)
        for r in split:
            extra = {}
            if r["split"] == "all":
                assert r["topical_finalists"] == test["topical_finalists"] and np.isclose(r["expected"], test["expected_topical"])
                extra = dict(observed=test["observed"], null_mean=test["null_mean"], null_sd=test["null_sd"],
                             p=test["p"], n_perm=test["n_perm"])
            rows.append(dict(variant=variant, mechanism=mechanism, dropped_topics=";".join(dropped), **r, **extra,
                             finalists_matched_total=test["matched_total"], note=note, status=STATUS))
        log(f"{variant} / {mechanism}: {test['topical_finalists']} topical finalists vs {test['expected_topical']:.2f} "
            f"expected, p = {test['p']:.4f}, {test['contests']} contests, {test['finalists']} finalists")
        return test

    base = add("baseline (published)", "-", [], d[base_cols], "must reproduce finalists_test.csv")
    if n_perm == N_PERM:
        for k, v in PUBLISHED.items():
            assert np.isclose(base[k], v), f"baseline {k} = {base[k]} does not reproduce {v}"
    for name, dropped in COVID_SETS.items():
        flags = q2.flags_without(d, tags, dropped, lexicon=lexicon, pairs=pairs)
        moved = int((flags["plain"].to_numpy() & ~d["plain"].to_numpy()).sum())
        frame = d[["official", "caption"]].assign(topical=flags["topical"].to_numpy(), plain=flags["plain"].to_numpy())
        add(f"without {name}", "remove", dropped, frame, f"{moved:,} captions moved to plain")
        hit = tags[dropped].any(axis=1).to_numpy()
        add(f"without {name}", "exclude", dropped, d.loc[~hit, base_cols],
            f"{int(hit.sum()):,} captions matched (any date) left the pool")
    out = pd.DataFrame(rows)
    path = os.path.join(Q2_OUT, "finalists_no_covid_post_hoc.csv")
    out.to_csv(path, index=False, float_format="%.6g")
    log(f"wrote {path}")
    return out


# ---------------------------------------------------------------------------------------------
# A2: captions in no group; news_event topics without in-window matches
# ---------------------------------------------------------------------------------------------

def gap_masks(tags, lexicon):
    """Boolean Series on ``tags``' index (any-date matches, caption x topic):
    ``no_group`` = confirmatory control match, exploratory topical match, no confirmatory topical match."""
    kinds = ch3x_groups.kinds_of(lexicon)
    conf = {t for t, s in lexicon.items() if s.get("set", "confirmatory") == "confirmatory"}
    topical = [t for t in tags.columns if kinds[t] in TOPICAL_KINDS]
    conf_control = [t for t in tags.columns if kinds[t] == "control" and t in conf]
    conf_topical = [t for t in topical if t in conf]
    expl_topical = [t for t in topical if t not in conf]
    has = lambda cols: tags[cols].any(axis=1) if cols else pd.Series(False, index=tags.index)
    return has(conf_control) & has(expl_topical) & ~has(conf_topical)


def gaps():
    lexicon = ch3x_groups.load_lexicon_ext()
    d = pd.read_pickle(fx.CAPTIONS)[["caption_id", "topical", "topical_all", "control", "out_of_window", "plain",
                                     "exploratory_only"] + COUNTS]
    tags = pd.read_pickle(TAGS)
    inside = pd.read_pickle(IN_WINDOW)
    assert (tags.index == d["caption_id"].to_numpy()).all() and (inside.index == tags.index).all(), \
        "tag tables and caption table differ"
    votes20 = d[COUNTS].to_numpy().sum(axis=1) >= fx.MIN_VOTES
    gap = gap_masks(tags, lexicon).to_numpy()
    in_group = d[["topical", "control", "out_of_window", "plain", "exploratory_only"]].to_numpy(bool).any(axis=1)
    assert (gap == ~in_group).all(), "gap definition does not reproduce the captions outside every group"
    kinds = ch3x_groups.kinds_of(lexicon)
    expl_topical = [t for t in tags.columns if kinds[t] in TOPICAL_KINDS and lexicon[t].get("set") == "exploratory"]
    gap_inwin = gap & inside[expl_topical].any(axis=1).to_numpy()
    assert (gap_inwin == (gap & d["topical_all"].to_numpy())).all()

    def row(section, item, mask, **extra):
        return dict(section=section, item=item, all_captions=int(mask.sum()), votes_ge_20=int((mask & votes20).sum()),
                    **extra)

    n = len(d)
    rows = [row("no group", "control + exploratory topical match, no confirmatory topical match", gap,
                note="in no group of caption_flags; left out of every group comparison"),
            row("no group", "of which the exploratory match is in window (counted in topical_all)", gap_inwin),
            row("no group", "of which no exploratory match in window", gap & ~gap_inwin),
            row("reference", "all captions", np.ones(n, bool)),
            row("reference", "control group", d["control"].to_numpy(bool)),
            row("reference", "topical group", d["topical"].to_numpy(bool))]
    for t in expl_topical:
        m = gap & tags[t].to_numpy()
        if m.any():
            rows.append(row("no group, by exploratory topic", t, m, kind=kinds[t]))
    for t in [t for t in tags.columns if kinds[t] == "control"]:
        m = gap & tags[t].to_numpy()
        if m.any():
            rows.append(row("no group, by control topic", t, m, kind=kinds[t]))
    for t in [t for t in tags.columns if kinds[t] == "news_event"]:
        if not inside[t].any():
            active = ";".join(f"{a}..{b}" for a, b in lexicon[t].get("active") or [])
            rows.append(row("news_event topic with zero in-window matches", t, inside[t].to_numpy(), kind=kinds[t],
                            set=lexicon[t].get("set", "confirmatory"), any_date_matches=int(tags[t].sum()),
                            note=f"active {active}"))
    out = pd.DataFrame(rows).assign(status=STATUS)
    cols = ["section", "item", "kind", "set", "all_captions", "votes_ge_20", "any_date_matches", "note", "status"]
    out = out.reindex(columns=cols).astype({"any_date_matches": "Int64"})
    path = os.path.join(TOPICS_OUT, "group_gaps_post_hoc.csv")
    out.to_csv(path, index=False)
    log(f"wrote {path}")
    with pd.option_context("display.width", 200, "display.max_colwidth", 70):
        print(out.drop(columns="status"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["finalists", "gaps"])
    ap.add_argument("--quick", action="store_true", help="finalists: 1,000 permutations (no reproduction check)")
    a = ap.parse_args()
    if a.step == "finalists":
        out = finalists(n_perm=1000 if a.quick else N_PERM)
        with pd.option_context("display.width", 220, "display.max_columns", 20):
            print(out[["variant", "mechanism", "split", "level", "contests", "finalists", "topical_finalists",
                       "expected", "p"]])
    else:
        gaps()


if __name__ == "__main__":
    main()
