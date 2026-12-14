"""Weekly news tables of the Chapter 3 extension from Wikipedia's Current events portal.

Reads the cached daily portal pages (data/raw/wikipedia/current_events/), optionally downloads
missing days (--download) and resolves redirects (--resolve, cached), then writes to --out:
daily_links.csv, weekly_news.csv, epoch_top_news.csv, coverage.csv and summary.md.

Usage (from the repo root):
    python -m src.scripts.ch3x_news [--start 2016-01-01] [--end 2024-06-30] [--download]
        [--resolve] [--contests reports/ch3_extension/contests.csv]
        [--revisions data/lexicon/current_events_revisions_ext.csv] [--out reports/ch3_extension/news]
"""

import argparse
import os
import sys

sys.path.insert(0, os.getcwd())

from src.data import wikipedia as wiki
from src.models import ch3x_news as news


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--start", default=news.START)
    parser.add_argument("--end", default=news.END)
    parser.add_argument("--download", action="store_true", help="fetch days missing from the cache")
    parser.add_argument("--resolve", action="store_true",
                        help="map linked titles to their current title (API, cached)")
    parser.add_argument("--contests", default=news.CONTESTS)
    parser.add_argument("--revisions", default=news.REVISIONS_EXT)
    parser.add_argument("--out", default=news.OUT)
    args = parser.parse_args()

    items, coverage = news.portal_items(args.start, args.end, download=args.download)
    raw = news.daily_links(items)
    resolved = news.resolve_titles(raw["article"].unique()) if args.resolve else None
    daily = news.daily_links(items, resolved) if resolved else raw
    contests = news.load_contests(args.contests)
    weekly = news.weekly_news(daily, contests)
    top = news.epoch_top_news(daily, contests)
    revisions = wiki.load_revisions(args.revisions) if os.path.exists(args.revisions) else None

    os.makedirs(args.out, exist_ok=True)
    fmt = dict(index=False, date_format="%Y-%m-%d")
    coverage.to_csv(os.path.join(args.out, "coverage.csv"), **fmt)
    daily.to_csv(os.path.join(args.out, "daily_links.csv"), **fmt)
    weekly.to_csv(os.path.join(args.out, "weekly_news.csv"), **fmt)
    top.to_csv(os.path.join(args.out, "epoch_top_news.csv"), **fmt)
    with open(os.path.join(args.out, "summary.md"), "w") as f:
        f.write(news.summary_markdown(coverage, daily, weekly, top, revisions))

    s = news.coverage_summary(coverage)
    print(f"{s['days']} days, {s['pages']} pages, {s['not_cached']} not cached, "
          f"{s['no_page']} without a page, {s['no_items']} without items")
    print(f"{len(daily):,} daily links, {len(weekly):,} weekly rows "
          f"({weekly['cartoon'].nunique()} contests), {len(top)} epoch rows -> {args.out}")


if __name__ == "__main__":
    main()
