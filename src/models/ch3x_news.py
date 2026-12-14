"""Chapter 3 extension: weekly news from Wikipedia's Current events portal (2016-2024).

The portal has one page per day (``Portal:Current events/<YYYY> <Month> <D>``); every bullet
item links the Wikipedia articles of the story. This module turns the cached pages (downloaded
and pinned by ``src.data.wikipedia``; revisions in ``data/lexicon/current_events_revisions_ext.csv``)
into three tables:

  daily links     one row per (day, linked article): how many bullet items link it that day
  weekly news     per contest submission window (``sub_start``..``submission_end`` of
                  ``reports/ch3_extension/contests.csv``): articles with mentions and days
  epoch top news  per news epoch (P0..P6): the most-linked articles, days mentioned, first/last day

A "mention" is one bullet item linking the article (an item linking it twice counts once);
"days" is the number of distinct days with at least one mention. Links to non-article pages
(``File:``, ``Category:``, ``Portal:`` ...) are dropped. Article titles are in underscore form;
``resolved`` is the current title after following redirects (optional, one API call per 50
titles, cached), so renamed articles and link variants are counted once.

Nothing here changes the core Chapter 3 functions or the core revision table.
"""

import json
import os
import re

import pandas as pd

from src.data import wikipedia as wiki

OUT = os.path.join("reports", "ch3_extension", "news")
CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
REVISIONS_EXT = os.path.join("data", "lexicon", "current_events_revisions_ext.csv")
RESOLVED_CACHE = os.path.join(wiki.CACHE, "ch3x_news", "resolved_titles.json")
START, END = "2016-01-01", "2024-06-30"
EPOCH_ORDER = ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]
TOP_N = 60

_ANY_LINK = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]")


# --- Reading the cached portal -----------------------------------------------------------

def _read_cache(day):
    """Cached wikitext of one day: a string, None for a page that does not exist, or
    ``False`` if the day was never downloaded."""
    path = wiki._portal_path(day)
    if not os.path.exists(path):
        return False
    with open(path) as f:
        return json.load(f)


def page_stats(day, text):
    """Coverage of one day's page: whether it exists, bullet items, links kept by the parser and
    links outside bullet lines (category headers, comments; a sign of a format the parser misses)."""
    if text is False or text is None:
        return dict(day=day, cached=text is not False, exists=False, items=0, links=0,
                    links_outside_bullets=0, chars=0)
    items = wiki.parse_current_events(text)
    in_bullets = sum(len(it["links"]) for it in items)
    total = sum(1 for line in text.splitlines() if not line.strip().startswith("*")
                for _ in _ANY_LINK.finditer(line))
    return dict(day=day, cached=True, exists=True, items=len(items), links=in_bullets,
                links_outside_bullets=total, chars=len(text))


def portal_items(start=START, end=END, download=False):
    """Bullet items of every cached day in [start, end] and the per-day coverage table.

    With ``download`` the missing days are fetched first (``wiki.fetch_current_events``);
    otherwise only the cache is read, so the function works offline.
    Returns ``(items, coverage)``: items have ``day, category, topic, depth, text, links``.
    """
    if download:
        wiki.fetch_current_events(start, end)
    rows, cover = [], []
    for d in pd.date_range(start, end):
        text = _read_cache(d)
        cover.append(page_stats(d, text))
        if text:
            rows.extend(dict(day=d, **item) for item in wiki.parse_current_events(text))
    items = pd.DataFrame(rows, columns=["day", "category", "topic", "depth", "text", "links"])
    return items, pd.DataFrame(cover)


# --- Title resolution --------------------------------------------------------------------

def apply_redirects(titles, query):
    """Map each title (underscore form) to its target given one MediaWiki ``query`` answer
    (``normalized`` and ``redirects`` lists, as returned with ``redirects=1``).

    Titles that are neither normalised nor redirected map to themselves.
    """
    norm = {n["from"]: n["to"] for n in query.get("normalized", [])}
    redir = {r["from"]: r["to"] for r in query.get("redirects", [])}
    out = {}
    for t in titles:
        name = t.replace("_", " ")
        name = norm.get(name, name)
        seen = set()
        while name in redir and name not in seen:  # follow chains, stop on loops
            seen.add(name)
            name = redir[name]
        out[t] = name.replace(" ", "_")
    return out


def resolve_titles(titles, cache=RESOLVED_CACHE, batch=50):
    """Current title of every article (after redirects), 50 titles per API call, cached in one
    JSON file. Titles already in the cache are not asked again."""
    known = {}
    if os.path.exists(cache):
        with open(cache) as f:
            known = json.load(f)
    todo = sorted({t for t in titles if t not in known})
    for i in range(0, len(todo), batch):
        chunk = todo[i:i + batch]
        params = dict(action="query", format="json", formatversion=2, redirects=1,
                      titles="|".join(t.replace("_", " ") for t in chunk))
        data = wiki._get(wiki.API, params) or {}
        known.update(apply_redirects(chunk, data.get("query", {})))
        if (i // batch) % 20 == 19 or i + batch >= len(todo):  # save progress now and then
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            with open(cache, "w") as f:
                json.dump(known, f, sort_keys=True)
    return {t: known.get(t, t) for t in titles}


# --- Tables ------------------------------------------------------------------------------

def daily_links(items, resolved=None):
    """One row per (day, linked article): ``count`` = bullet items of that day linking it.

    ``resolved`` maps raw titles to current titles (missing titles keep their raw form).
    Columns: ``day, article, resolved, count``.
    """
    links = items[["day", "links"]].reset_index(names="item").explode("links")
    links = links.dropna(subset=["links"]).rename(columns={"links": "article"})
    links = links[links["article"].map(wiki.is_content)]
    links = links.drop_duplicates(["item", "article"])  # an item linking twice counts once
    out = links.groupby(["day", "article"]).size().rename("count").reset_index()
    resolved = resolved or {}
    out.insert(2, "resolved", out["article"].map(lambda t: resolved.get(t, t)))
    return out.sort_values(["day", "count", "article"], ascending=[True, False, True],
                           ignore_index=True)


def _by_resolved(daily):
    """Daily counts merged by resolved title (two raw titles of one article on one day add up)."""
    return daily.groupby(["day", "resolved"], as_index=False)["count"].sum()


def _rank(df, keys):
    """Articles ranked by mentions, then days, then title, within each group of ``keys``."""
    df = df.sort_values(keys + ["mentions", "days", "article"],
                        ascending=[True] * len(keys) + [False, False, True], ignore_index=True)
    df.insert(len(keys), "rank", df.groupby(keys).cumcount() + 1)
    return df


def load_contests(path=CONTESTS):
    """Usable contests with a submission window: cartoon, epoch, date_quality, sub_start, submission_end."""
    c = pd.read_csv(path, parse_dates=["sub_start", "submission_end"])
    c = c[c["excluded"].isna() & c["sub_start"].notna() & c["submission_end"].notna()]
    return c[["cartoon", "epoch", "date_quality", "sub_start", "submission_end"]].reset_index(drop=True)


def weekly_news(daily, contests):
    """Per contest, the articles linked during its submission window (both ends included).

    Columns: ``cartoon, epoch, date_quality, sub_start, submission_end, rank, article
    (resolved title), mentions, days``; ranked by mentions within each contest.
    """
    by_day = _by_resolved(daily)
    frames = []
    for c in contests.itertuples(index=False):
        win = by_day[(by_day["day"] >= c.sub_start) & (by_day["day"] <= c.submission_end)]
        agg = win.groupby("resolved").agg(mentions=("count", "sum"), days=("day", "nunique"))
        agg = agg.reset_index().rename(columns={"resolved": "article"})
        frames.append(agg.assign(cartoon=c.cartoon, epoch=c.epoch, date_quality=c.date_quality,
                                 sub_start=c.sub_start, submission_end=c.submission_end))
    cols = ["cartoon", "epoch", "date_quality", "sub_start", "submission_end", "article",
            "mentions", "days"]
    out = pd.concat(frames, ignore_index=True)[cols] if frames else pd.DataFrame(columns=cols)
    return _rank(out, ["cartoon"])[["cartoon", "epoch", "date_quality", "sub_start",
                                    "submission_end", "rank", "article", "mentions", "days"]]


def epoch_ranges(contests):
    """Date range of each epoch: first ``sub_start`` to last ``submission_end`` of its contests."""
    g = contests.groupby("epoch")
    out = pd.DataFrame({"start": g["sub_start"].min(), "end": g["submission_end"].max(),
                        "contests": g.size()})
    return out.reindex([e for e in EPOCH_ORDER if e in out.index])


def epoch_top_news(daily, contests, n=TOP_N):
    """Per epoch, the ``n`` articles linked on the most days of the epoch's date range.

    Columns: ``epoch, start, end, rank, article, days, mentions, first_day, last_day``
    (first/last day within the epoch). Ranked by days mentioned, then mentions.
    """
    by_day = _by_resolved(daily)
    frames = []
    for epoch, r in epoch_ranges(contests).iterrows():
        win = by_day[(by_day["day"] >= r.start) & (by_day["day"] <= r.end)]
        agg = win.groupby("resolved").agg(days=("day", "nunique"), mentions=("count", "sum"),
                                          first_day=("day", "min"), last_day=("day", "max"))
        agg = agg.reset_index().rename(columns={"resolved": "article"})
        agg = agg.sort_values(["days", "mentions", "article"], ascending=[False, False, True])
        top = agg.head(n).assign(epoch=epoch, start=r.start, end=r.end)
        top.insert(0, "rank", range(1, len(top) + 1))
        frames.append(top)
    cols = ["epoch", "start", "end", "rank", "article", "days", "mentions", "first_day", "last_day"]
    return pd.concat(frames, ignore_index=True)[cols] if frames else pd.DataFrame(columns=cols)


# --- Summary -----------------------------------------------------------------------------

def coverage_summary(coverage):
    """Counts of the coverage table: days, cached, pages, missing, empty, items and links."""
    exists = coverage["exists"]
    return dict(days=len(coverage), cached=int(coverage["cached"].sum()),
                pages=int(exists.sum()), not_cached=int((~coverage["cached"]).sum()),
                no_page=int((coverage["cached"] & ~exists).sum()),
                no_items=int((exists & (coverage["items"] == 0)).sum()),
                items=int(coverage["items"].sum()), links=int(coverage["links"].sum()),
                links_outside_bullets=int(coverage["links_outside_bullets"].sum()))


def _md_table(df):
    """A small DataFrame as a Markdown table (no extra dependency)."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def summary_markdown(coverage, daily, weekly, top, revisions=None, per_epoch=8):
    """Short Markdown report: coverage, failures, yearly volume and the top stories per epoch."""
    s = coverage_summary(coverage)
    cov = coverage.assign(year=pd.to_datetime(coverage["day"]).dt.year)
    yearly = cov.groupby("year").agg(days=("day", "size"), pages=("exists", "sum"),
                                     items=("items", "sum"), links=("links", "sum"),
                                     outside=("links_outside_bullets", "sum")).reset_index()
    yearly["links/day"] = (yearly["links"] / yearly["pages"].clip(lower=1)).round(1)
    bad = cov[~cov["exists"] | (cov["items"] == 0)]
    lines = ["# Wikipedia Current events, 2016-2024 (Chapter 3 extension)", "",
             f"Range {cov['day'].min():%Y-%m-%d} to {cov['day'].max():%Y-%m-%d}: {s['days']} days, "
             f"{s['pages']} pages parsed, {s['not_cached']} not downloaded, {s['no_page']} without a "
             f"page, {s['no_items']} pages without bullet items. {s['items']:,} bullet items, "
             f"{s['links']:,} article links ({daily['article'].nunique():,} distinct raw titles, "
             f"{daily['resolved'].nunique():,} after redirects). "
             f"{s['links_outside_bullets']:,} links sit outside bullet lines and are not used.", ""]
    if revisions is not None:
        r = revisions
        lines += [f"Revisions pinned in `{REVISIONS_EXT}`: {r['revid'].notna().sum()} days with a "
                  f"revision, {int(r['matches_cache'].sum())} matching the cached text "
                  f"(look-up time {r['fetched_at'].min():%Y-%m-%dT%H:%M:%SZ}"
                  f"{'' if r['fetched_at'].nunique() == 1 else ' .. ' + format(r['fetched_at'].max(), '%Y-%m-%dT%H:%M:%SZ')}).", ""]
    if len(bad):
        lines += ["Days without a page or without items: "
                  + ", ".join(f"{d:%Y-%m-%d}" for d in pd.to_datetime(bad["day"])) + ".", ""]
    lines += ["## Volume by year", "", _md_table(yearly), "",
              f"Weekly news: {weekly['cartoon'].nunique()} contests with a submission window, "
              f"{len(weekly):,} (contest, article) rows.", "",
              f"## Top stories per epoch (by days linked; top {per_epoch} of {TOP_N})", "",
              "Generic articles (countries, heads of state, long wars) dominate the raw ranking; "
              "they are kept, since the lexicon step decides what counts as a topic.", ""]
    lines += _epoch_lines(top, per_epoch)
    lines += ["", f"## Distinctive stories per epoch (in the top {TOP_N} of this epoch only)", ""]
    lines += _epoch_lines(distinctive_top(top), per_epoch)
    return "\n".join(lines) + "\n"


def distinctive_top(top, max_epochs=1):
    """Rows of ``epoch_top_news`` whose article is in the top list of at most ``max_epochs`` epochs
    (drops the evergreen countries, leaders and long wars)."""
    n_epochs = top.groupby("article")["epoch"].nunique()
    return top[top["article"].map(n_epochs) <= max_epochs]


def _epoch_lines(top, per_epoch):
    """One Markdown bullet per epoch: its first ``per_epoch`` articles with days linked."""
    lines = []
    for epoch, g in top.groupby("epoch", sort=False):
        head = g.head(per_epoch)
        lines.append(f"- **{epoch}** ({g['start'].iloc[0]:%Y-%m-%d} to {g['end'].iloc[0]:%Y-%m-%d}): "
                     + "; ".join(f"{a.replace('_', ' ')} ({d} d)" for a, d in
                                 zip(head["article"], head["days"])))
    return lines
