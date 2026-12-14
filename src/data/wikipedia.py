"""Polite, cached fetchers for Wikipedia news and pageview data (cache: ``data/raw/wikipedia``).

Sources:
  current events  English Wikipedia ``Portal:Current_events/<YYYY>_<Month>_<D>`` daily pages
                  (MediaWiki API, wikitext of the latest revision at fetch time).
  top articles    Wikimedia REST API, 1000 most viewed articles of a day (human users).
  pageviews       Wikimedia REST API, daily views of one article (human users).

Every request is cached as a file, so a second run works offline. The Wikimedia API answers
429 (too many requests) after a few fast calls: requests are spaced by ``PAUSE`` seconds and
retried with a growing wait.

Revision pinning: Current events pages keep being edited, so the cached wikitext is pinned to a
revision. ``fetch_current_events`` stores the revision metadata of each newly downloaded day next
to the cache (``current_events_rev/<day>.json``); for older caches ``current_events_revisions``
looks up the latest revision at the cache file's time and checks it against the cached text.
That table is committed as ``REVISIONS`` (``data/lexicon/current_events_revisions.csv``); the
exact text of a day is ``https://en.wikipedia.org/w/index.php?oldid=<revid>&action=raw``.
"""

import hashlib
import json
import os
import re
import time
from urllib.parse import quote

import pandas as pd
import requests

CACHE = os.path.join("data", "raw", "wikipedia")
REVISIONS = os.path.join("data", "lexicon", "current_events_revisions.csv")
API = "https://en.wikipedia.org/w/api.php"
REST = "https://wikimedia.org/api/rest_v1/metrics/pageviews"
HEADERS = {"User-Agent": "FunnyNoCap/0.1 (EPFL ADA course project; "
                         "https://github.com/HalcoDraco/ADA_FunnyNoCap) python-requests"}
PAUSE = 1.0

# Title prefixes of pages that are not encyclopedia articles.
NON_CONTENT = ("Main_Page", "Special:", "Wikipedia:", "File:", "Portal:", "Help:", "Talk:",
               "User:", "Template:", "Category:", "Draft:", "Module:", "MediaWiki:", "Book:")


def _get(url, params=None, tries=6):
    """GET a JSON resource, waiting and retrying on 429 / 5xx answers."""
    for attempt in range(tries):
        r = requests.get(url, params=params, headers=HEADERS, timeout=30)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (attempt + 1))
            continue
        time.sleep(PAUSE)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.json()
    r.raise_for_status()


def _cached(path, fetch):
    """Return the JSON stored at ``path``, or call ``fetch()`` and store its result."""
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    data = fetch()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f)
    return data


def _day(day):
    """Normalise a date-like value to a ``pd.Timestamp`` at midnight."""
    return pd.Timestamp(day).normalize()


# --- Current events portal ---------------------------------------------------------------

def portal_title(day):
    """Title of the Current events page of a day, e.g. 'Portal:Current events/2019 January 5'."""
    d = _day(day)
    return f"Portal:Current events/{d.year} {d.strftime('%B')} {d.day}"


def _portal_path(day):
    return os.path.join(CACHE, "current_events", f"{_day(day).date()}.json")


def _revision_path(day):
    """Revision metadata of a cached day; a separate folder, so globs of the page cache are unchanged."""
    return os.path.join(CACHE, "current_events_rev", f"{_day(day).date()}.json")


def _utc(when):
    """A date-like value as a tz-aware UTC ``pd.Timestamp`` (naive values are taken as UTC)."""
    t = pd.Timestamp(when)
    return t.tz_localize("UTC") if t.tz is None else t.tz_convert("UTC")


def _now():
    return pd.Timestamp.now(tz="UTC").floor("s")


def content_sha1(text):
    """Hex SHA-1 of a page's wikitext, as in the ``sha1`` field of the MediaWiki API.

    MediaWiki hashes the UTF-8 bytes of the stored text exactly (no newline added or stripped),
    and the API's ``size`` is the length of those bytes. None for a missing page.
    """
    return None if text is None else hashlib.sha1(text.encode("utf-8")).hexdigest()


def _revision_meta(page):
    """Revision fields of one ``formatversion=2`` page entry, or None if it has no revision."""
    if not page.get("revisions"):
        return None
    rev = page["revisions"][0]
    return dict(title=page["title"], pageid=page.get("pageid"), revid=rev.get("revid"),
                parentid=rev.get("parentid"), timestamp=rev.get("timestamp"),
                sha1=rev.get("sha1"), size=rev.get("size"))


def _fetch_pages(titles):
    """Latest revision of up to 50 pages in one API call: {title: (text, metadata) or (None, None)}."""
    params = dict(action="query", prop="revisions", rvprop="ids|timestamp|sha1|size|content",
                  rvslots="main", format="json", formatversion=2, redirects=1,
                  titles="|".join(titles))
    pages = _get(API, params)["query"]["pages"]
    out = {t: (None, None) for t in titles}
    for p in pages:
        if "revisions" in p:
            out[p["title"]] = (p["revisions"][0]["slots"]["main"]["content"], _revision_meta(p))
    return out


def _fetch_wikitext(titles):
    """Wikitext of up to 50 pages in one API call: {title: text or None}."""
    return {t: text for t, (text, _) in _fetch_pages(titles).items()}


def _save_revision(day, meta, fetched_at):
    """Store the revision metadata of a freshly downloaded day (nothing for a missing page)."""
    if meta is None:
        return
    path = _revision_path(day)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(dict(meta, fetched_at=fetched_at.isoformat()), f)


def revision_at(title, when):
    """Metadata of the latest revision of ``title`` saved at or before ``when``.

    ``when`` is any date-like value (naive values are UTC). Returns a dict with ``title`` (after
    redirects), ``pageid``, ``revid``, ``parentid``, ``timestamp`` (ISO UTC string), ``sha1`` (hex,
    see ``content_sha1``) and ``size`` (bytes), or None if the page or such a revision does not
    exist. Not cached: the answer for a past ``when`` is fixed, but one call is cheap.
    """
    params = dict(action="query", prop="revisions", rvprop="ids|timestamp|sha1|size",
                  rvstart=_utc(when).strftime("%Y-%m-%dT%H:%M:%SZ"), rvdir="older", rvlimit=1,
                  format="json", formatversion=2, redirects=1, titles=title)
    data = _get(API, params)
    pages = (data or {}).get("query", {}).get("pages", [])
    return _revision_meta(pages[0]) if pages else None


_LINK = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]*))?\]\]")
_EXT_LINK = re.compile(r"\[https?://[^\]]*\]")
_TEMPLATE = re.compile(r"\{\{[^{}]*\}\}")


def _clean(text):
    """Wikitext of one bullet to plain text: links to their label, sources and markup removed."""
    text = _EXT_LINK.sub("", text)
    text = _LINK.sub(lambda m: m.group(2) or m.group(1), text)
    text = _TEMPLATE.sub("", text)
    text = re.sub(r"'{2,}|<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _link_title(target):
    """Article title of a wiki link target, in the underscore form used by the pageview API."""
    target = target.split("#")[0].strip()
    return (target[:1].upper() + target[1:]).replace(" ", "_") if target else None


def parse_current_events(wikitext):
    """Bullet items of a Current events page.

    Returns a list of dicts: ``category`` (e.g. 'Law and crime'), ``topic`` (text of the parent
    bullet for nested items, else None), ``text`` (plain text) and ``links`` (linked articles).
    """
    items, category, topic = [], None, None
    for line in (wikitext or "").splitlines():
        line = line.strip()
        if line.startswith(";"):
            category, topic = line.lstrip("; ").strip(), None
            continue
        if not line.startswith("*"):
            continue
        depth = len(line) - len(line.lstrip("*"))
        body = line.lstrip("* ")
        text = _clean(body)
        links = [t for t in (_link_title(m.group(1)) for m in _LINK.finditer(body)) if t]
        if depth == 1:
            topic = text
        items.append(dict(category=category, topic=topic if depth > 1 else None,
                          depth=depth, text=text, links=links))
    return items


def current_events(day):
    """News items of one day from Wikipedia's Current events portal (see ``parse_current_events``)."""
    def fetch():
        text, meta = _fetch_pages([portal_title(day)])[portal_title(day)]
        _save_revision(day, meta, _now())
        return text
    return parse_current_events(_cached(_portal_path(day), fetch))


def fetch_current_events(start, end):
    """Download the Current events pages of every day in [start, end], 50 pages per request.

    Each page is the latest revision at download time; its metadata (revid, timestamp, sha1, ...
    and ``fetched_at``) goes to ``current_events_rev/<day>.json`` beside the page cache.
    """
    days = [d for d in pd.date_range(start, end) if not os.path.exists(_portal_path(d))]
    for i in range(0, len(days), 50):
        chunk = days[i:i + 50]
        pages, fetched_at = _fetch_pages([portal_title(d) for d in chunk]), _now()
        for d in chunk:
            text, meta = pages[portal_title(d)]
            _cached(_portal_path(d), lambda: text)
            _save_revision(d, meta, fetched_at)


def current_events_table(start, end):
    """One row per news item of every day in [start, end] (downloads missing days first)."""
    fetch_current_events(start, end)
    rows = [dict(day=d, **item) for d in pd.date_range(start, end) for item in current_events(d)]
    return pd.DataFrame(rows)


REVISION_COLUMNS = ["day", "title", "pageid", "revid", "parentid", "timestamp", "sha1",
                    "fetched_at", "cache_sha1", "matches_cache"]


def _fetched_at(day, as_of=None):
    """When a day was downloaded: ``as_of`` if given, else the sidecar's ``fetched_at``, else the
    cache file's modification time, else now (all UTC)."""
    if as_of is not None:
        return _utc(as_of)
    if os.path.exists(_revision_path(day)):
        with open(_revision_path(day)) as f:
            return _utc(json.load(f)["fetched_at"])
    if os.path.exists(_portal_path(day)):
        return pd.Timestamp(os.path.getmtime(_portal_path(day)), unit="s", tz="UTC").floor("s")
    return _now()


def current_events_revisions(start, end, as_of=None):
    """Revision of every Current events page of [start, end] that the cache holds (one API call a day).

    For each day the revision is the latest one at ``fetched_at`` (see ``_fetched_at``; ``as_of``
    overrides it for every day). ``cache_sha1`` is ``content_sha1`` of the cached wikitext (NaN if
    the day is not cached) and ``matches_cache`` tells whether it equals the revision's ``sha1``,
    i.e. whether the cache is exactly that revision. Columns: ``REVISION_COLUMNS``; days without
    a page keep a row with missing revision fields.
    """
    rows = []
    for d in pd.date_range(start, end):
        path, when = _portal_path(d), _fetched_at(d, as_of)
        cached = None
        if os.path.exists(path):
            with open(path) as f:
                cached = json.load(f)
        meta = revision_at(portal_title(d), when) or dict(title=portal_title(d))
        rows.append(dict(day=d, title=meta["title"], pageid=meta.get("pageid"),
                         revid=meta.get("revid"), parentid=meta.get("parentid"),
                         timestamp=meta.get("timestamp"), sha1=meta.get("sha1"),
                         fetched_at=when, cache_sha1=content_sha1(cached)))
    df = pd.DataFrame(rows, columns=REVISION_COLUMNS[:-1])
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["fetched_at"] = pd.to_datetime(df["fetched_at"], utc=True)
    df = df.astype({c: "Int64" for c in ["pageid", "revid", "parentid"]})
    df["matches_cache"] = df["sha1"].notna() & (df["sha1"] == df["cache_sha1"])
    return df[REVISION_COLUMNS]


def load_revisions(path=REVISIONS):
    """The revision table written by ``src/scripts/wikipedia_revisions.py`` (``REVISION_COLUMNS``).

    ``day`` is a date, ``timestamp`` and ``fetched_at`` are UTC timestamps, ids are nullable ints.
    """
    df = pd.read_csv(path, dtype={"title": "string", "sha1": "string", "cache_sha1": "string",
                                  "pageid": "Int64", "revid": "Int64", "parentid": "Int64",
                                  "matches_cache": "boolean"})
    df["day"] = pd.to_datetime(df["day"])
    for c in ["timestamp", "fetched_at"]:
        df[c] = pd.to_datetime(df[c], utc=True)
    return df[REVISION_COLUMNS]


# --- Pageviews ---------------------------------------------------------------------------

def is_content(title):
    """False for the main page, special/meta pages and other non-article titles."""
    return not str(title).startswith(NON_CONTENT) and title != "-"


def top_articles(day):
    """The 1000 most viewed English Wikipedia pages of one day: article, views, rank."""
    d = _day(day)
    path = os.path.join(CACHE, "top", f"{d.date()}.json")
    url = f"{REST}/top/en.wikipedia/all-access/{d.year}/{d.month:02d}/{d.day:02d}"

    def fetch():
        data = _get(url)
        return data["items"][0]["articles"] if data else []
    df = pd.DataFrame(_cached(path, fetch), columns=["article", "views", "rank"])
    return df.astype({"views": "int64", "rank": "int64"})


def top_articles_table(start, end, content_only=True):
    """Top articles of every day in [start, end], one row per (day, article)."""
    frames = [top_articles(d).assign(day=d) for d in pd.date_range(start, end)]
    df = pd.concat(frames, ignore_index=True)
    if content_only:
        df = df[df["article"].map(is_content)].reset_index(drop=True)
    return df[["day", "article", "views", "rank"]]


def _redirect_info(article):
    """Current title of ``article`` (after following a redirect) and the titles redirecting to it."""
    path = os.path.join(CACHE, "redirects", f"{quote(article, safe='')}.json")

    def fetch():
        params = dict(action="query", prop="redirects", rdlimit="max", rdnamespace=0, redirects=1,
                      format="json", formatversion=2, titles=article.replace("_", " "))
        page = _get(API, params)["query"]["pages"][0]
        return dict(title=page["title"].replace(" ", "_"),
                    redirects=[r["title"].replace(" ", "_") for r in page.get("redirects", [])])
    return _cached(path, fetch)


def resolve(article):
    """Current title of an article: follows a redirect left by a rename."""
    return _redirect_info(article)["title"]


def redirects(article):
    """Titles that redirect to ``article`` today (old names, spelling variants), underscore form."""
    return _redirect_info(article)["redirects"]


def _views(article, start, end):
    """Daily views of exactly one title (no redirects), zero-filled over [start, end]."""
    s, e = _day(start), _day(end)
    path = os.path.join(CACHE, "pageviews", f"{quote(article, safe='')}_{s.date()}_{e.date()}.json")
    url = (f"{REST}/per-article/en.wikipedia/all-access/user/{quote(article, safe='')}/daily/"
           f"{s:%Y%m%d}00/{e:%Y%m%d}00")

    def fetch():
        data = _get(url)
        return data["items"] if data else []
    views = pd.Series({pd.Timestamp(i["timestamp"][:8]): i["views"] for i in _cached(path, fetch)},
                      dtype=float)
    return views.reindex(pd.date_range(s, e), fill_value=0)


def pageviews(article, start, end, redirects_too=False):
    """Daily views of an article over [start, end]; ``redirects_too`` adds all redirect titles.

    Redirects matter for renamed articles: views made under the old title are counted under
    that title, not under the current one.
    """
    titles = [article]
    if redirects_too:
        titles = list(dict.fromkeys([article, resolve(article), *redirects(article)]))
    return sum(_views(t, start, end) for t in titles).rename(article)


# --- Combining the two sources ------------------------------------------------------------

def linked_articles(ce):
    """One row per (day, article linked from a Current events item), with the week (ending Sunday)."""
    links = ce.explode("links").dropna(subset=["links"]).rename(columns={"links": "article"})
    links = links.drop_duplicates(["day", "article"])
    return links.assign(week=links["day"].dt.to_period("W-SUN"))


def article_table(top, links, aliases=None):
    """Per article: days in the top 1000, peak views and day, days linked from Current events.

    ``aliases`` maps old titles to one title, so a renamed article is counted once.
    """
    aliases = aliases or {}
    top_m = (top.assign(article=top["article"].replace(aliases))
             .groupby(["day", "article"], as_index=False)["views"].sum())
    links_m = links.assign(article=links["article"].replace(aliases)).drop_duplicates(["day", "article"])
    ce_stats = links_m.groupby("article")["day"].agg(ce_days="nunique", ce_first="min")
    top_stats = top_m.groupby("article").agg(top_days=("day", "nunique"), peak_views=("views", "max"))
    top_stats["peak_day"] = top_m.loc[top_m.groupby("article")["views"].idxmax()].set_index("article")["day"]
    return top_stats.join(ce_stats, how="left").fillna({"ce_days": 0})
