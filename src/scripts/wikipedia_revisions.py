"""Pin the cached Wikipedia Current events pages to their MediaWiki revisions.

For every day in [--start, --end] this looks up the latest revision of
``Portal:Current events/<YYYY> <Month> <D>`` at the time the page was downloaded (the cache file's
modification time, or --as-of), checks its SHA-1 against the cached wikitext and writes one row per
day to --out (see ``src.data.wikipedia.current_events_revisions``). The text of a pinned day is
``https://en.wikipedia.org/w/index.php?oldid=<revid>&action=raw``.

Usage (from the repo root; one API call per day, about 1 s each):
    python -m src.scripts.wikipedia_revisions [--start 2018-10-01] [--end 2019-04-30]
        [--as-of 2026-11-05T16:00:00Z] [--out data/lexicon/current_events_revisions.csv]
"""

import argparse
import os
import sys

sys.path.insert(0, os.getcwd())

from src.data import wikipedia as wiki


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--start", default="2018-10-01")
    parser.add_argument("--end", default="2019-04-30")
    parser.add_argument("--as-of", default=None,
                        help="look up revisions at this UTC time instead of each cache file's mtime")
    parser.add_argument("--out", default=wiki.REVISIONS)
    args = parser.parse_args()

    df = wiki.current_events_revisions(args.start, args.end, as_of=args.as_of)
    out = df.assign(day=df["day"].dt.strftime("%Y-%m-%d"))
    for c in ["timestamp", "fetched_at"]:
        out[c] = df[c].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    out.to_csv(args.out, index=False)

    cached = df["cache_sha1"].notna()
    print(f"{len(df)} days -> {args.out}")
    print(f"cached: {cached.sum()}, with a revision: {df['revid'].notna().sum()}, "
          f"matching the cache: {df['matches_cache'].sum()}")
    if df["revid"].notna().any():
        print(f"revid: {df['revid'].min()} .. {df['revid'].max()}")
        print(f"revision timestamp: {df['timestamp'].min()} .. {df['timestamp'].max()}")
        print(f"fetched_at: {df['fetched_at'].min()} .. {df['fetched_at'].max()}")
    bad = df[~df["matches_cache"]]
    if len(bad):
        print(f"{len(bad)} mismatches (day, title, cached sha1, revision sha1, revid):")
        for r in bad.itertuples():
            print(f"  {r.day.date()}  {r.title}  {r.cache_sha1}  {r.sha1}  {r.revid}")


if __name__ == "__main__":
    main()
