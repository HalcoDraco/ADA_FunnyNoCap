"""Caption term bursts, v1 lexicon coverage and the topic-candidate report (Chapter 3 extension).

Usage: python -m src.scripts.ch3x_topics [--steps bursts coverage candidates] [--out reports/ch3_extension/topics]
Outcome-blind: reads caption text, contest numbers and dates only (see src/models/ch3x_topics.py).
Writes caption_bursts.csv, v1_coverage.csv, candidates.csv and candidates.md under ``--out``.
"""

import argparse
import json
import os

import pandas as pd

from src.models import ch3x_topics as tx
from src.models import world

OUT = os.path.join("reports", "ch3_extension", "topics")
V1 = os.path.join("data", "lexicon", "world_topics_v1.json")
CANDIDATES = os.path.join("data", "lexicon", "world_topics_ext_candidates.json")


def run_bursts(df, out, top_epoch=150, top_quarter=60):
    X, terms = tx.term_matrix(df["caption"], min_df=10)
    by_epoch = tx.bursts(X, terms, df["epoch"], df["official"], top=top_epoch).assign(level="epoch")
    by_quarter = tx.bursts(X, terms, df["quarter"], df["official"], top=top_quarter).assign(level="quarter")
    table = pd.concat([by_epoch, by_quarter], ignore_index=True)
    table = table[["level", *[c for c in table.columns if c != "level"]]]
    table.to_csv(os.path.join(out, "caption_bursts.csv"), index=False)
    for p, g in by_epoch.groupby("period"):
        print(p, ", ".join(g.term.head(25)))
    return table


def run_coverage(df, out):
    cov = tx.coverage(df, world.load_lexicon(V1), group_col="epoch")
    cov.rename_axis("epoch").to_csv(os.path.join(out, "v1_coverage.csv"))
    print(cov.T.to_string())
    return cov


def _ranges(spec):
    return "; ".join(f"{a or '…'} to {b or '…'}" for a, b in spec.get("active") or []) or "—"


def _wiki(spec):
    wiki = spec.get("wiki") or []
    return wiki if isinstance(wiki, str) else ", ".join(wiki)


def run_candidates(df, out, path=CANDIDATES, n_examples=5):
    with open(path) as f:
        lexicon = json.load(f)["topics"]
    tags = tx.tag_dated(df, lexicon)
    counts = tx.candidate_counts(df, lexicon, tags)
    counts["active"] = [_ranges(lexicon[t]) for t in counts.topic]
    counts["wiki"] = [_wiki(lexicon[t]) for t in counts.topic]
    counts.to_csv(os.path.join(out, "candidates.csv"), index=False)
    inside, outside = tx.in_window(df, lexicon, tags)
    lines = ["# Topic candidates for lexicon world_topics_ext (draft, not frozen)", "",
             f"Source: `{path}`. Counts use the default variant with date gates (`dated_include`).",
             "In window = contest deadline inside an `active` range. Examples are random in-window matches",
             "(seed 2026), or out-of-window matches when a topic has none. Caption text only; no outcome was read.",
             "", "| topic | kind | source | active | captions | contests | out of window | wiki |",
             "|---|---|---|---|---|---|---|---|"]
    for r in counts.itertuples():
        lines.append(f"| {r.topic} | {r.kind} | {r.source} | {r.active} | {r.n_captions} | {r.n_contests} | "
                     f"{r.n_out_of_window} | {r.wiki} |")
    for t, spec in lexicon.items():
        r = counts.set_index("topic").loc[t]
        lines += ["", f"## {t}", "",
                  f"kind {spec.get('kind')}, source {spec.get('source')}, active {_ranges(spec)}",
                  f"({spec.get('active_basis', '')}); {r.n_captions} captions in {r.n_contests} contests in window, "
                  f"{r.n_out_of_window} out of window.", ""]
        if spec.get("note"):
            lines += [f"Note: {spec['note']}", ""]
        mask = inside[t] if inside[t].any() else outside[t]
        for e in tx.examples(df, mask, spec, n=n_examples).itertuples():
            lines.append(f"- #{e.official} [{e.matched}] {e.caption}")
    with open(os.path.join(out, "candidates.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(counts.to_string())
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", nargs="+", default=["bursts", "coverage", "candidates"])
    parser.add_argument("--out", default=OUT)
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    df = tx.load_captions()
    print(f"{len(df):,} captions, {df.official.nunique()} contests")
    if "bursts" in args.steps:
        run_bursts(df, args.out)
    if "coverage" in args.steps:
        run_coverage(df, args.out)
    if "candidates" in args.steps and os.path.exists(CANDIDATES):
        run_candidates(df, args.out)


if __name__ == "__main__":
    main()
