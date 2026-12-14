"""Wikipedia attention (trends) of the Chapter 3 extension, 2016-01-01 .. 2024-06-30.

Usage (from the repo root):
  python -m src.scripts.ch3x_trends --download top        # daily top-1000 lists (~1 h first time)
  python -m src.scripts.ch3x_trends --download articles   # resolve titles -> data/lexicon/ext_articles.csv
  python -m src.scripts.ch3x_trends --download pageviews  # daily views of the article list (+ redirects)
  python -m src.scripts.ch3x_trends --download retry      # fetch again the answers cached as 404 (empty)
  python -m src.scripts.ch3x_trends                       # build reports/ch3_extension/trends/*.csv
  python -m src.scripts.ch3x_trends --manifest            # freeze: data/lexicon/wikipedia_ext_manifest.csv

Every request is cached in data/raw/wikipedia, so an interrupted download is resumed by
running the same command again; reruns are offline.
"""

import argparse
import json
import os
import time

import pandas as pd

from src.data import wikipedia as wiki
from src.models import ch3x_trends as tr

BEFORE = os.path.join(tr.OUT, "cache_before.txt")   # cache files that existed before this download
LOG = os.path.join(tr.OUT, "download_log.json")


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def _update_log(**entries):
    data = {}
    if os.path.exists(LOG):
        with open(LOG) as f:
            data = json.load(f)
    data.update(entries)
    os.makedirs(tr.OUT, exist_ok=True)
    with open(LOG, "w") as f:
        json.dump(data, f, indent=1, default=str)


def download(what, start, end):
    t0 = time.time()
    if what == "top":
        failed, empty = tr.download_top(start, end, log=log)
        _update_log(top=dict(start=start, end=end, finished=pd.Timestamp.now(tz="UTC").isoformat(),
                             seconds=round(time.time() - t0), failed=failed,
                             empty=[str(d.date()) for d in empty]))
        log(f"top done: failed={len(failed)} empty={len(empty)}")
    elif what == "retry":
        retry_empty(t0)
    elif what == "articles":
        table, titles = tr.article_list()
        table.to_csv(tr.ARTICLES, index=False)
        with open(tr.TITLES, "w") as f:
            json.dump(titles, f, indent=1, ensure_ascii=False)
        _update_log(articles=dict(finished=pd.Timestamp.now(tz="UTC").isoformat(),
                                  seconds=round(time.time() - t0), n=len(table)))
        log(f"{len(table)} articles -> {tr.ARTICLES}")
        print(table.to_string())
    elif what == "pageviews":
        with open(tr.TITLES) as f:
            titles = json.load(f)
        views, failed = tr.article_views(titles, start, end, log=log)
        _update_log(pageviews=dict(start=start, end=end, finished=pd.Timestamp.now(tz="UTC").isoformat(),
                                   seconds=round(time.time() - t0), n=len(titles), failed=failed))
        log(f"pageviews done: {views.shape[1]} articles, failed={len(failed)}")


def _new_files(sub):
    """Cache files of ``data/raw/wikipedia/<sub>`` created by this extension (not in BEFORE)."""
    with open(BEFORE) as f:
        before = set(f.read().split())
    root = os.path.join(wiki.CACHE, sub)
    names = sorted(os.listdir(root)) if os.path.isdir(root) else []
    return [os.path.join(root, n) for n in names if f"{sub}/{n}" not in before]


def retry_empty(t0):
    """Fetch again every new top / pageviews cache file that holds an empty list (a 404 answer)."""
    def top(path):
        wiki.top_articles(os.path.basename(path)[:10])

    def views(path):
        wiki._views(*tr.pageview_file_args(os.path.basename(path)))

    def views_ext(path):  # case-safe cache: '<quoted title>~<hash>_<start>_<end>.json'
        title, s, e = tr.pageview_file_args(os.path.basename(path))
        tr.views_exact(title.rsplit("~", 1)[0], s, e, shared=True)
    res = pd.concat([
        tr.refetch_empty(_new_files("top"), top, log=log).assign(kind="top"),
        tr.refetch_empty(_new_files("pageviews"), views, rounds=1, wait=0.5, log=log).assign(kind="pageviews"),
        tr.refetch_empty(_new_files("pageviews_ext"), views_ext, rounds=1, wait=0.5, log=log)
        .assign(kind="pageviews_ext")])
    _update_log(retry=dict(finished=pd.Timestamp.now(tz="UTC").isoformat(), seconds=round(time.time() - t0),
                           **{f"{k}_{'recovered' if r else 'still_empty'}": [os.path.basename(p) for p in g.path]
                              for (k, r), g in res.groupby(["kind", "recovered"])}))
    log(res.groupby(["kind", "recovered"]).size().to_string())


def build(start, end):
    contests = pd.read_csv(tr.CONTESTS, parse_dates=["sub_start", "submission_end"])
    top_all = tr.top_table(start, end)
    cutoff = tr.daily_cutoff(top_all)
    filled = sorted(top_all.loc[top_all.source == "access_sum", "day"].dt.date.astype(str).unique())
    top = top_all[top_all["article"].map(wiki.is_content)].reset_index(drop=True)
    log(f"top table: {len(top_all):,} rows, {top_all.day.nunique()} days, {top.article.nunique():,} content "
        f"articles; {len(filled)} days filled from per-access lists: {filled}")

    windows = contests.dropna(subset=["sub_start", "submission_end"])[
        ["cartoon", "official", "epoch", "date_quality", "excluded", "sub_start", "submission_end"]]
    wt = tr.window_top(top, windows)

    weekly = tr.weekly_top(top, cutoff)
    week_epoch = tr.epoch_of_weeks(pd.PeriodIndex(sorted(weekly["week"].unique())), contests)
    sp = tr.spikes(weekly, cutoff)
    sp.insert(2, "epoch", sp["week"].map(week_epoch))

    stats = tr.epoch_stats(weekly, week_epoch, sp)
    cands = tr.epoch_candidates(stats, 2 * tr.N_EPOCH)   # room for the bot suspects removed below
    flags = tr.bot_flags(cands, week_epoch, start, end, log=log)
    et = tr.epoch_trends(cands, flags)
    cols = ["epoch", "trend_rank", "article", "views", "evergreen", "non_news", "bot_suspect", "desktop_share",
            "top_share", "top_share_all", "weeks_in_top", "weeks_listed", "epoch_weeks", "peak_week",
            "peak_week_views", "spike_weeks", "max_ratio"]
    et = et[cols]
    et.to_csv(os.path.join(tr.OUT, "epoch_top_trends.csv"), index=False, float_format="%.4g")

    sp = sp.merge(flags[["epoch", "article", "bot_suspect"]], on=["epoch", "article"], how="left")
    # bot flags are known only for the epoch candidates checked above (empty elsewhere)
    wt = wt.merge(flags[["epoch", "article", "bot_suspect"]], on=["epoch", "article"], how="left")
    wt.to_csv(os.path.join(tr.OUT, "weekly_top.csv"), index=False, date_format="%Y-%m-%d")
    sp.to_csv(os.path.join(tr.OUT, "spikes.csv"), index=False, date_format="%Y-%m-%d", float_format="%.4g")

    articles = pd.read_csv(tr.ARTICLES)
    with open(tr.TITLES) as f:
        views, failed = tr.article_views(json.load(f), start, end, log=lambda m: None)
    if failed:
        log(f"pageviews failed: {failed}")
    views.to_csv(os.path.join(tr.OUT, "daily_views.csv"), date_format="%Y-%m-%d", float_format="%.0f")
    log(f"weekly_top {len(wt):,} rows, spikes {len(sp):,} rows, epoch trends {len(et):,} rows, "
        f"daily views {views.shape}")
    summary(start, end, top_all, top, filled, wt, sp, et, views, articles)


def _names(df, n):
    return ", ".join(df["article"].head(n).str.replace("_", " "))


def summary(start, end, top_all, top, filled, wt, sp, et, views, articles):
    """Write reports/ch3_extension/trends/summary.md from the tables just built."""
    lines = [f"# Wikipedia attention {start} .. {end} (Chapter 3 extension)", "",
             "Generated by `python -m src.scripts.ch3x_trends`; see README.md for the commands.", "",
             "## Coverage", "",
             f"- Daily top-1000 lists: {top_all.day.nunique():,} days, {len(top_all):,} rows, "
             f"{top.article.nunique():,} distinct content articles.",
             f"- {len(filled)} days missing from the all-access endpoint (HTTP 404) were filled from the "
             f"desktop + mobile-web + mobile-app lists (views summed; approximate): {', '.join(filled) or 'none'}.",
             f"- Article list (`data/lexicon/ext_articles.csv`): {len(articles)} rows, "
             f"{articles.resolved_title.nunique()} resolved articles, "
             f"{int(articles.n_redirects.sum()):,} redirect titles summed.",
             f"- Submission windows in `weekly_top.csv`: {wt.cartoon.nunique()} cartoons x up to 100 articles.",
             "", "Window and epoch sums count only the days an article is in the top 1000 (lower bounds). "
             "Spike ratios compare a week's listed views with the article's median week where unlisted "
             "days count at the day's top-1000 cutoff, so they are lower bounds too.", "",
             "Evergreen = in the weekly top 100 in >= 50% of all weeks 2016-2024; non-news = Deaths in "
             "<year>, List of ..., <year> in ...; bot suspect = desktop share of the epoch's user views "
             ">= 0.85 or <= 0.05 (checked for the epoch candidates only). Titles are those of the day "
             "(renamed articles appear under each name they had).", "",
             "## Top trends per epoch (first 15)", ""]
    for ep, g in et.groupby("epoch"):
        kept = g[g.trend_rank.notna()].sort_values("trend_rank")
        lines.append(f"- **{ep}**: {_names(kept, 15)}")
    lines += ["", "## Excluded from the ranking (would have entered the top 60)", ""]
    for ep, g in et.groupby("epoch"):
        ever = g[g.evergreen]
        lists = g[g.non_news & ~g.evergreen]
        bots = g[g.bot_suspect & ~g.evergreen & ~g.non_news]
        lines.append(f"- **{ep}** evergreen: {_names(ever, 20) or '-'}; non-news: {_names(lists, 10) or '-'}; "
                     f"bot suspects: {_names(bots, 20) or '-'}")
    clean = sp[sp.bot_suspect != True]  # noqa: E712 (NaN = not checked)
    lines += ["", "## Spikes (weekly views >= 5x own median week)", "",
              f"- {len(sp):,} article-weeks, {sp.article.nunique():,} articles; per epoch: "
              + ", ".join(f"{k} {v}" for k, v in sp.groupby("epoch").size().items()) + ".",
              "- Largest ratios (bot suspects removed): " + "; ".join(
                  f"{r.article.replace('_', ' ')} {r.week_start:%Y-%m-%d} ({r.ratio:.0f}x)"
                  for r in clean.sort_values("ratio", ascending=False).head(15).itertuples()), "",
              "## Daily views of the article list (redirects summed)", "",
              "| article | total views (M) | peak day | peak views | days with 0 views |", "|---|---|---|---|---|"]
    for t in views.columns:
        v = views[t]
        lines.append(f"| {t.replace('_', ' ')} | {v.sum() / 1e6:.1f} | {v.idxmax():%Y-%m-%d} | "
                     f"{int(v.max()):,} | {int((v == 0).sum())} |")
    changed = articles[articles.requested_title != articles.resolved_title]
    lines += ["", "## Titles that changed on resolution", ""]
    lines += [f"- {r.candidate_topic}: {r.requested_title} -> {r.resolved_title} ({r.note})"
              for r in changed.itertuples()]
    with open(os.path.join(tr.OUT, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


def freeze():
    with open(BEFORE) as f:
        before = set(f.read().split())
    paths = []
    for sub in ["top", "top_retry", "top_access", "pageviews", "pageviews_ext", "pageviews_monthly",
                "redirects", "ext_titles"]:
        root = os.path.join(wiki.CACHE, sub)
        for folder, _, names in os.walk(root):
            for name in names:
                path = os.path.join(folder, name)
                if os.path.relpath(path, wiki.CACHE) not in before:
                    paths.append(path)
    with open(LOG) as f:
        stamp = json.load(f)
    downloaded_at = ";".join(f"{k}={v['finished']}" for k, v in stamp.items() if "finished" in v)
    table = tr.manifest(paths, downloaded_at)
    table.to_csv(tr.MANIFEST, index=False)
    log(f"manifest: {len(table)} new files, {table.bytes.sum() / 1e6:.1f} MB -> {tr.MANIFEST}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--download", choices=["top", "articles", "pageviews", "retry"])
    parser.add_argument("--manifest", action="store_true")
    parser.add_argument("--start", default=tr.START)
    parser.add_argument("--end", default=tr.END)
    args = parser.parse_args()
    if args.download:
        download(args.download, args.start, args.end)
    elif args.manifest:
        freeze()
    else:
        build(args.start, args.end)


if __name__ == "__main__":
    main()
