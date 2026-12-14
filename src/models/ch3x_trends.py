"""Chapter 3 extension: Wikipedia attention (trends) for 2016-01-01 .. 2024-06-30.

Two Wikimedia sources, both fetched with the polite cached functions of ``src.data.wikipedia``
(cache ``data/raw/wikipedia``; nothing in the core Chapter 3 code is changed):

  top-1000    the 1000 most viewed English Wikipedia pages of every day (``top_articles``);
  pageviews   daily user views of a fixed list of articles, the views of every title that
              redirects to the article added (``pageviews(..., redirects_too=True)``), for the
              v1 lexicon articles and the candidate articles of new topics.

Outputs (``reports/ch3_extension/trends``):
  weekly_top.csv        per contest submission window, the 100 content articles with most views;
  spikes.csv            article-weeks whose views exceed ``SPIKE_RATIO`` x the article's own
                        median week (trend bursts);
  epoch_top_trends.csv  per news epoch, the ``N_EPOCH`` articles with most views that are not
                        evergreen (in the weekly top 100 in >= half of all weeks 2016-2024),
                        not perennial lists (``NON_NEWS``) and not bot suspects (desktop share
                        of user views >= 0.85 or <= 0.05);
  daily_views.csv       date x resolved article, redirects summed.

Censoring. The top-1000 list only shows an article on the days it is in the top 1000. A day it
is missing it had at most the day's cutoff (views of rank 1000). Window and epoch sums count
only the days an article is listed, so they are lower bounds. For spikes the article's median
week is computed with every missing day set to the cutoff (an upper bound), and the spike week
counts only the listed days (a lower bound): the reported ratio is a lower bound of the true one.
"""

import hashlib
import json
import os
import time
from urllib.parse import quote

import numpy as np
import pandas as pd

from src.data import wikipedia as wiki

START, END = "2016-01-01", "2024-06-30"
OUT = os.path.join("reports", "ch3_extension", "trends")
CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
LEXICON_V1 = os.path.join("data", "lexicon", "world_topics_v1.json")
ARTICLES = os.path.join("data", "lexicon", "ext_articles.csv")
TITLES = os.path.join("data", "lexicon", "wikipedia_ext_titles.json")   # titles summed per article
MANIFEST = os.path.join("data", "lexicon", "wikipedia_ext_manifest.csv")
TITLE_CACHE = os.path.join(wiki.CACHE, "ext_titles")
# Same renamed article as ``project_analysis.SHUTDOWN_TITLE`` (core special case for "shutdown").
SHUTDOWN_TITLE = "United_States_federal_government_shutdown_of_2018–2019"

N_WINDOW = 100      # articles kept per submission window
N_EPOCH = 60        # trending articles kept per epoch
SPIKE_RATIO = 5.0   # weekly views / own median week
EVERGREEN_SHARE = 0.5

# Candidate articles of new topics: (candidate_topic, requested title).
CANDIDATES = [
    ("election_2016", "2016 United States presidential election"),
    ("hillary_clinton", "Hillary Clinton"),
    ("bernie_sanders", "Bernie Sanders"),
    ("pokemon_go", "Pokémon Go"),
    ("brexit_referendum", "2016 United Kingdom European Union membership referendum"),
    ("ahca", "American Health Care Act of 2017"),
    ("alternative_facts", "Alternative facts"),
    ("covfefe", "Covfefe"),
    ("bannon", "Steve Bannon"),
    ("pruitt", "Scott Pruitt"),
    ("impeachment_1", "First impeachment of Donald Trump"),
    ("impeachment_2", "Second impeachment of Donald Trump"),
    ("russia_2016", "Russian interference in the 2016 United States elections"),
    ("north_korea", "Kim Jong Un"),
    ("cambridge_analytica", "Facebook–Cambridge Analytica data scandal"),
    ("greta_thunberg", "Greta Thunberg"),
    ("covid", "COVID-19 pandemic"),
    ("covid_us", "COVID-19 pandemic in the United States"),
    ("social_distancing", "Social distancing"),
    ("lockdown", "COVID-19 lockdowns"),
    ("masks", "Face masks during the COVID-19 pandemic"),
    ("covid_vaccine", "COVID-19 vaccine"),
    ("omicron", "SARS-CoV-2 Omicron variant"),
    ("fauci", "Anthony Fauci"),
    ("zoom", "Zoom Video Communications"),
    ("remote_work", "Remote work"),
    ("karen", "Karen (slang)"),
    ("george_floyd", "George Floyd protests"),
    ("blm", "Black Lives Matter"),
    ("election_2020", "2020 United States presidential election"),
    ("biden", "Joe Biden"),
    ("kamala_harris", "Kamala Harris"),
    ("jan6", "January 6 United States Capitol attack"),
    ("qanon", "QAnon"),
    ("bitcoin", "Bitcoin"),
    ("crypto", "Cryptocurrency"),
    ("nft", "Non-fungible token"),
    ("twitter_acquisition", "Acquisition of Twitter by Elon Musk"),
    ("elon_musk", "Elon Musk"),
    ("twitter", "Twitter"),
    ("inflation", "2021–2023 inflation surge"),
    ("supply_chain", "2021–2023 global supply chain crisis"),
    ("ukraine", "Russian invasion of Ukraine"),
    ("zelenskyy", "Volodymyr Zelenskyy"),
    ("dobbs", "Dobbs v. Jackson Women's Health Organization"),
    ("roe", "Roe v. Wade"),
    ("slap", "Will Smith–Chris Rock slapping incident"),
    ("wordle", "Wordle"),
    ("metaverse", "Metaverse"),
    ("chatgpt", "ChatGPT"),
    ("ai", "Artificial intelligence"),
    ("barbenheimer", "Barbenheimer"),
    ("barbie", "Barbie (film)"),
    ("oppenheimer", "Oppenheimer (film)"),
    ("ozempic", "Semaglutide"),
    ("taylor_swift", "Taylor Swift"),
    ("eras_tour", "The Eras Tour"),
    ("trump_indictments", "Indictments against Donald Trump"),
    ("desantis", "Ron DeSantis"),
    ("george_santos", "George Santos"),
    ("eclipse_2024", "Solar eclipse of April 8, 2024"),
    ("tiktok", "TikTok"),
    ("great_resignation", "Great Resignation"),
    ("quiet_quitting", "Quiet quitting"),
    ("murder_hornet", "Murder hornet"),
    ("toilet_paper", "Toilet paper shortage"),
    ("gamestop", "GameStop short squeeze"),
    ("trump_taxes", "Tax returns of Donald Trump"),
]

# Former titles of an article that are no longer redirects to it (checked by hand): their views
# up to END belong to the article. Added to the summed titles.
EXTRA_TITLES = {
    "Russo-Ukrainian_war_(2022–present)": (
        ["2022_Russian_invasion_of_Ukraine"],
        "former title (2022-2023); a different article was created under it in March 2025"),
}

# Requested titles that do not exist, mapped by hand to a search hit (with the reason).
SEARCH_OVERRIDES = {
    "Toilet_paper_shortage": ("Shortages_related_to_the_COVID-19_pandemic",
                              "search hit #2 chosen by hand; hit #1 'Toilet paper' is the generic product page"),
}


# --- Title resolution ----------------------------------------------------------------------

def safe_name(title):
    """File name stem of a title that stays unique on a case-insensitive file system.

    ``src.data.wikipedia`` names cache files ``quote(title)``; on macOS (case-insensitive APFS)
    'Twitter' and 'TWITTER' then share one file and the first title fetched wins. The extension
    adds 8 hex digits of the title's SHA-1 to every cache name it owns.
    """
    return f"{quote(title, safe='')}~{hashlib.sha1(title.encode('utf-8')).hexdigest()[:8]}"


def _title_path(kind, title):
    return os.path.join(TITLE_CACHE, f"{kind}_{safe_name(title.replace(' ', '_'))}.json")


def title_exists(title):
    """Whether an article (or a redirect to one) exists in the main namespace; cached."""
    def fetch():
        params = dict(action="query", titles=title.replace("_", " "), redirects=1, format="json",
                      formatversion=2)
        page = wiki._get(wiki.API, params)["query"]["pages"][0]
        return dict(title=page["title"], missing=bool(page.get("missing") or page.get("invalid")))
    return not wiki._cached(_title_path("exists", title), fetch)["missing"]


def search_title(query):
    """Title of the best full-text search hit for ``query`` (main namespace), or None; cached."""
    def fetch():
        params = dict(action="query", list="search", srsearch=query.replace("_", " "), srlimit=5,
                      srnamespace=0, format="json", formatversion=2)
        return [h["title"] for h in wiki._get(wiki.API, params)["query"]["search"]]
    hits = wiki._cached(_title_path("search", query), fetch)
    return hits[0].replace(" ", "_") if hits else None


def incoming_redirects(title):
    """Titles redirecting to ``title`` itself, without following ``title`` if it is a redirect.

    Catches double redirects left by successive renames (e.g. '2022 Russian invasion of Ukraine'
    -> 'Russian invasion of Ukraine' -> 'Russo-Ukrainian war (2022-present)'); cached.
    """
    def fetch():
        params = dict(action="query", prop="redirects", rdlimit="max", rdnamespace=0, format="json",
                      formatversion=2, titles=title.replace("_", " "))
        page = wiki._get(wiki.API, params)["query"]["pages"][0]
        return [r["title"].replace(" ", "_") for r in page.get("redirects", [])]
    return wiki._cached(_title_path("incoming", title), fetch)


def summed_titles(use, resolved):
    """Titles whose views are summed for one article: the title used, the current title, every
    redirect to it and, if the title used is itself a redirect, the redirects to that title."""
    titles = [use, resolved, *wiki.redirects(resolved)]
    if use != resolved:
        titles += incoming_redirects(use)
    return list(dict.fromkeys(titles))


def lexicon_articles(path=LEXICON_V1):
    """(topic, requested title, note) for every v1 lexicon topic with a ``wiki`` article."""
    with open(path) as f:
        topics = json.load(f)["topics"]
    rows = []
    for topic, spec in topics.items():
        if topic == "shutdown":
            rows.append((topic, spec["wiki"], SHUTDOWN_TITLE,
                         "v1; core special case: SHUTDOWN_TITLE with redirects"))
        elif spec.get("wiki"):
            rows.append((topic, spec["wiki"], spec["wiki"], "v1"))
    return rows


def article_list():
    """The article table and the titles summed per resolved article.

    Table (v1 lexicon articles then candidates): candidate_topic, requested_title, resolved_title,
    n_redirects (titles summed besides the resolved one), note. A requested title that does not
    exist is replaced by the best search hit (noted). Second value: {resolved: titles}.
    """
    rows, titles = [], {}
    entries = [(t, req, use, note) for t, req, use, note in lexicon_articles()]
    entries += [(t, req.replace(" ", "_"), req.replace(" ", "_"), "candidate") for t, req in CANDIDATES]
    for topic, requested, use, note in entries:
        if not title_exists(use):
            hit = search_title(use)
            note += f"; '{use}' does not exist, search hit used"
            if use in SEARCH_OVERRIDES:
                hit, why = SEARCH_OVERRIDES[use]
                note += f" ({why})"
            use = hit
        if use is None:
            rows.append(dict(candidate_topic=topic, requested_title=requested, resolved_title=None,
                             n_redirects=np.nan, note=note + "; no article found"))
            continue
        resolved = wiki.resolve(use)
        if resolved != use:
            note += f"; '{use}' redirects to '{resolved}'"
        titles[resolved] = summed_titles(use, resolved)
        if resolved in EXTRA_TITLES:
            extra, why = EXTRA_TITLES[resolved]
            titles[resolved] = list(dict.fromkeys(titles[resolved] + extra))
            note += f"; added {', '.join(extra)}: {why}"
        rows.append(dict(candidate_topic=topic, requested_title=requested, resolved_title=resolved,
                         n_redirects=len(titles[resolved]) - 1, note=note))
    return pd.DataFrame(rows), titles


# --- Downloads -----------------------------------------------------------------------------

def _top_path(day):
    return os.path.join(wiki.CACHE, "top", f"{pd.Timestamp(day).date()}.json")


def download_top(start=START, end=END, log=print, every=100):
    """Fetch (or read from cache) the top-1000 list of every day; returns failed and empty days."""
    failed, empty = [], []
    days = pd.date_range(start, end)
    for i, d in enumerate(days, 1):
        try:
            if wiki.top_articles(d).empty:
                empty.append(d)
        except Exception as e:  # keep going; a rerun retries the day (nothing is cached)
            failed.append((d, repr(e)))
        if i % every == 0:
            log(f"top {i}/{len(days)} {d.date()} failed={len(failed)} empty={len(empty)}")
    return failed, empty


ACCESS = ("desktop", "mobile-web", "mobile-app")


def top_by_access(day, access):
    """Top-1000 list of one day for one access method (cache ``top_access/<access>/<day>.json``)."""
    d = pd.Timestamp(day).normalize()
    path = os.path.join(wiki.CACHE, "top_access", access, f"{d.date()}.json")
    url = f"{wiki.REST}/top/en.wikipedia/{access}/{d.year}/{d.month:02d}/{d.day:02d}"

    def fetch():
        data = wiki._get(url)
        return data["items"][0]["articles"] if data else []
    return pd.DataFrame(wiki._cached(path, fetch), columns=["article", "views", "rank"])


def combine_access(lists, n=1000):
    """Approximate all-access top list from per-access lists: views summed, top ``n`` kept.

    An article missing from one access list counts 0 there, so its views are a lower bound.
    """
    df = pd.concat(lists, ignore_index=True)
    if df.empty:
        return pd.DataFrame(columns=["article", "views", "rank"])
    df = df.groupby("article", as_index=False)["views"].sum().sort_values("views", ascending=False).head(n)
    df["rank"] = np.arange(1, len(df) + 1)
    return df.astype({"views": "int64"}).reset_index(drop=True)


def top_retry(day, tries=4, wait=3.0):
    """All-access top list of a day whose module cache is an empty list, fetched again.

    The REST API sometimes answers 404 for a day it does have (seen 12-13 Dec 2026: most empty
    days answered 200 a few minutes later). ``wiki.top_articles`` caches a 404 as an empty list;
    cache files that predate this extension are not touched, the new answer is stored in
    ``top_retry/<day>.json`` (an empty list again if every try failed).
    """
    d = pd.Timestamp(day).normalize()
    path = os.path.join(wiki.CACHE, "top_retry", f"{d.date()}.json")
    url = f"{wiki.REST}/top/en.wikipedia/all-access/{d.year}/{d.month:02d}/{d.day:02d}"

    def fetch():
        for _ in range(tries):
            data = wiki._get(url)
            if data:
                return data["items"][0]["articles"]
            time.sleep(wait)
        return []
    return pd.DataFrame(wiki._cached(path, fetch), columns=["article", "views", "rank"])


def top_table(start=START, end=END):
    """Top-1000 rows of every day (all pages) with their ``source``.

    ``all-access`` the module cache; ``retry`` the same endpoint fetched again (``top_retry``)
    when the cache holds an empty list; ``access_sum`` if that is still empty, the desktop,
    mobile-web and mobile-app lists combined (``combine_access``).
    """
    frames = []
    for d in pd.date_range(start, end):
        df, source = wiki.top_articles(d), "all-access"
        if df.empty:
            df, source = top_retry(d), "retry"
        if df.empty:
            df, source = combine_access([top_by_access(d, a) for a in ACCESS]), "access_sum"
        frames.append(df.astype({"views": "int64", "rank": "int64"}).assign(day=d, source=source))
    return pd.concat(frames, ignore_index=True)[["day", "article", "views", "rank", "source"]]


def is_empty_cache(path):
    """True if a cache file holds an empty JSON list (how the module stores a 404)."""
    with open(path) as f:
        return json.load(f) == []


def pageview_file_args(name):
    """(title, start, end) of a ``pageviews/`` cache file name '<quoted title>_<start>_<end>.json'."""
    from urllib.parse import unquote
    stem = name[:-len(".json")]
    title, s, e = stem[:-22], stem[-21:-11], stem[-10:]
    return unquote(title), s, e


def refetch_empty(paths, fetch, rounds=3, wait=2.0, log=print):
    """Delete each empty-list cache file in ``paths`` and fetch it again, up to ``rounds`` times.

    Only for files created by this extension. ``fetch(path)`` re-creates the file through the
    module function that wrote it. Returns path, recovered and tries per file.
    """
    rows = []
    for path in paths:
        if not is_empty_cache(path):
            continue
        tries = 0
        while tries < rounds and is_empty_cache(path):
            os.remove(path)
            time.sleep(wait)
            fetch(path)
            tries += 1
        rows.append(dict(path=path, recovered=not is_empty_cache(path), tries=tries))
        log(f"refetch {os.path.basename(path)}: {'recovered' if rows[-1]['recovered'] else 'still empty'}")
    return pd.DataFrame(rows, columns=["path", "recovered", "tries"])


def case_groups(titles):
    """Titles that share a module cache file name with another title on a case-insensitive disk."""
    keys = pd.Series([quote(t, safe="").lower() for t in titles], index=list(titles))
    return set(keys[keys.duplicated(keep=False)].index)


def _items_ok(items, title):
    """A cached answer belongs to ``title`` if its first item names it (empty answers carry no name)."""
    return bool(items) and items[0].get("article") == title


def views_exact(title, start=START, end=END, shared=False):
    """Daily user views (all access) of exactly one title, zero-filled over [start, end].

    Reuses the module cache (``pageviews/``) when the cached answer is the title's own: it names
    the title, or it is empty and ``shared`` is False (no other title of the set maps to the same
    file). Otherwise the case-safe cache ``pageviews_ext/<safe_name>_<start>_<end>.json``.
    """
    s, e = pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize()
    module = os.path.join(wiki.CACHE, "pageviews", f"{quote(title, safe='')}_{s.date()}_{e.date()}.json")
    items = None
    if os.path.exists(module):
        with open(module) as f:
            cached = json.load(f)
        if _items_ok(cached, title) or (not cached and not shared):
            items = cached
    if items is None:
        url = (f"{wiki.REST}/per-article/en.wikipedia/all-access/user/{quote(title, safe='')}/daily/"
               f"{s:%Y%m%d}00/{e:%Y%m%d}00")

        def fetch():
            data = wiki._get(url)
            return data["items"] if data else []
        path = os.path.join(wiki.CACHE, "pageviews_ext", f"{safe_name(title)}_{s.date()}_{e.date()}.json")
        items = wiki._cached(path, fetch)
    views = pd.Series({pd.Timestamp(i["timestamp"][:8]): i["views"] for i in items}, dtype=float)
    return views.reindex(pd.date_range(s, e), fill_value=0)


def article_views(titles_map, start=START, end=END, log=print):
    """Daily views per resolved article, summed over its titles: (DataFrame days x articles, failures)."""
    shared = case_groups({t for ts in titles_map.values() for t in ts})
    views, failed = {}, []
    for i, (art, titles) in enumerate(titles_map.items(), 1):
        try:
            views[art] = sum(views_exact(t, start, end, t in shared) for t in titles)
        except Exception as e:
            failed.append((art, repr(e)))
        log(f"pageviews {i}/{len(titles_map)} {art} ({len(titles)} titles)")
    frame = pd.DataFrame(views).reindex(pd.date_range(start, end)).astype(float)
    frame.index.name = "date"
    return frame, failed


# --- Analysis on the top-1000 table (pure functions) --------------------------------------

def daily_cutoff(top_all):
    """Views of the last listed page of each day (all pages, before the content filter)."""
    return top_all.groupby("day")["views"].min()


def window_top(top, windows, n=N_WINDOW):
    """Per window, the ``n`` articles with most summed views over the window's listed days.

    ``top``: day, article, views (content pages only). ``windows``: cartoon, sub_start,
    submission_end and any other columns to carry (e.g. official, epoch, date_quality).
    """
    days = top["day"].values
    out = []
    for w in windows.itertuples(index=False):
        w = w._asdict()
        inside = top[(days >= np.datetime64(w["sub_start"])) & (days <= np.datetime64(w["submission_end"]))]
        if inside.empty:
            continue
        agg = (inside.groupby("article")
               .agg(views=("views", "sum"), days_listed=("day", "nunique"), best_rank=("rank", "min"))
               .sort_values(["views", "best_rank"], ascending=[False, True]).head(n).reset_index())
        agg.insert(0, "rank", np.arange(1, len(agg) + 1))
        for k, v in reversed(list(w.items())):
            agg.insert(0, k, v)
        out.append(agg)
    return pd.concat(out, ignore_index=True)


def week_of(days):
    """Monday-to-Sunday week (pandas period) of each day."""
    return pd.DatetimeIndex(days).to_period("W-SUN")


def weekly_top(top, cutoff):
    """Per (week, article): listed views, listed days, and views with missing days at the cutoff.

    ``views_upper`` adds the day's cutoff for every day of the week the article is not listed.
    Only weeks with all seven days in ``cutoff`` are complete; incomplete ones are flagged.
    """
    t = top.assign(week=week_of(top["day"]))
    t = t.merge(cutoff.rename("cutoff"), left_on="day", right_index=True)
    wk = t.groupby(["week", "article"]).agg(views=("views", "sum"), days_listed=("day", "nunique"),
                                            cutoff_listed=("cutoff", "sum")).reset_index()
    cut_w = cutoff.groupby(week_of(cutoff.index)).agg(["sum", "size"])
    wk = wk.merge(cut_w.rename(columns={"sum": "week_cutoff", "size": "week_days"}),
                  left_on="week", right_index=True)
    wk["views_upper"] = wk["views"] + wk["week_cutoff"] - wk["cutoff_listed"]
    return wk.drop(columns="cutoff_listed")


def spikes(weekly, cutoff, ratio=SPIKE_RATIO):
    """Article-weeks whose listed views are >= ``ratio`` x the article's median week.

    The median is taken over all complete weeks of ``cutoff``; a week the article is never
    listed counts as the week's cutoff sum (upper bound), so the ratio is a lower bound.
    """
    cut_w = cutoff.groupby(week_of(cutoff.index)).agg(["sum", "size"])
    cut_w = cut_w[cut_w["size"] == 7]["sum"]
    weekly = weekly[weekly["week"].isin(cut_w.index)]
    # A week's value is never below its cutoff sum, so the median is >= median(cut_w): articles
    # whose best week is below ratio x that bound can never spike.
    bound = ratio * cut_w.median()
    best = weekly.groupby("article")["views"].max()
    cands = best.index[best >= bound]
    rows = []
    sub = weekly[weekly["article"].isin(cands)]
    for art, g in sub.groupby("article"):
        series = cut_w.copy()
        series.loc[pd.PeriodIndex(g["week"])] = g["views_upper"].to_numpy()
        med = float(np.median(series.values))
        hit = g[g["views"] >= ratio * med]
        for r in hit.itertuples(index=False):
            rows.append(dict(article=art, week=r.week, week_start=r.week.start_time.normalize(),
                             views=r.views, days_listed=r.days_listed, median_week=med,
                             ratio=r.views / med, weeks_listed=len(g)))
    cols = ["article", "week", "week_start", "views", "days_listed", "median_week", "ratio", "weeks_listed"]
    return pd.DataFrame(rows, columns=cols).sort_values(["week_start", "ratio"], ascending=[True, False],
                                                        ignore_index=True)


def epoch_of_weeks(weeks, contests):
    """Epoch of each week: the epoch of the contest whose submission end is nearest the week's end."""
    c = (contests.dropna(subset=["submission_end", "epoch"])
         .sort_values("submission_end")[["submission_end", "epoch"]])
    w = pd.DataFrame({"week": weeks, "end": [p.end_time.normalize() for p in weeks]}).sort_values("end")
    m = pd.merge_asof(w, c, left_on="end", right_on="submission_end", direction="nearest")
    return m.set_index("week")["epoch"]


def weekly_ranks(weekly, n=N_WINDOW):
    """Rank of each article within its week by listed views (only the top ``n`` kept)."""
    w = weekly.sort_values(["week", "views"], ascending=[True, False])
    w = w.assign(week_rank=w.groupby("week").cumcount() + 1)
    return w[w["week_rank"] <= n]


# Perennial non-news pages (yearly obituary lists, film-year lists, generic lists).
NON_NEWS = r"^(?:Deaths_in_|List_of_|\d{4}_in_)"


def epoch_stats(weekly, week_epoch, spike_table=None, share=EVERGREEN_SHARE, top_n=N_WINDOW):
    """Per (epoch, article): listed views, weeks listed / in the weekly top ``top_n`` (in the epoch,
    ``top_share``, and over the whole range, ``top_share_all``), peak week, spike weeks, and

      ``evergreen``  in the weekly top ``top_n`` in >= ``share`` of all weeks of the range
                     (perennial pages; a long news story that fills one epoch is not evergreen);
      ``non_news``   title matches ``NON_NEWS`` (Deaths in <year>, List of ..., <year> in film).
    """
    w = weekly.assign(epoch=weekly["week"].map(week_epoch))
    n_weeks = w.groupby("epoch")["week"].nunique()
    ranks = weekly_ranks(w, top_n)
    share_all = ranks.groupby("article")["week"].nunique() / w["week"].nunique()
    in_top = ranks.groupby(["epoch", "article"])["week"].nunique().rename("weeks_in_top")
    agg = w.groupby(["epoch", "article"]).agg(views=("views", "sum"), weeks_listed=("week", "nunique"))
    peak = w.loc[w.groupby(["epoch", "article"])["views"].idxmax(), ["epoch", "article", "week", "views"]]
    peak = peak.rename(columns={"week": "peak_week", "views": "peak_week_views"}).set_index(["epoch", "article"])
    agg = agg.join(in_top).join(peak).fillna({"weeks_in_top": 0}).reset_index()
    agg["epoch_weeks"] = agg["epoch"].map(n_weeks)
    agg["top_share"] = agg["weeks_in_top"] / agg["epoch_weeks"]
    agg["top_share_all"] = agg["article"].map(share_all).fillna(0)
    agg["evergreen"] = agg["top_share_all"] >= share
    agg["non_news"] = agg["article"].str.contains(NON_NEWS, regex=True)
    agg["spike_weeks"], agg["max_ratio"] = 0, np.nan
    if spike_table is not None and len(spike_table):
        sp = spike_table.assign(epoch=spike_table["week"].map(week_epoch))
        sp = sp.groupby(["epoch", "article"]).agg(spike_weeks=("week", "nunique"), max_ratio=("ratio", "max"))
        agg = agg.drop(columns=["spike_weeks", "max_ratio"]).merge(sp.reset_index(), on=["epoch", "article"],
                                                                     how="left").fillna({"spike_weeks": 0})
    return agg


def epoch_candidates(stats, n):
    """The ``n`` most viewed articles of each epoch that are neither evergreen nor non-news, plus
    the evergreen / non-news ones above them."""
    out = []
    for _, g in stats.groupby("epoch"):
        g = g.sort_values("views", ascending=False)
        skip = g["evergreen"] | g["non_news"]
        keep = g[~skip].head(n)
        floor = keep["views"].min() if len(keep) else np.inf
        out.append(g[g.index.isin(keep.index) | (skip & (g["views"] >= floor))])
    return pd.concat(out)


def epoch_trends(stats, flags=None, n=N_EPOCH):
    """Per epoch, the ``n`` most viewed articles that are not evergreen, non-news or bot suspects
    (``trend_rank`` 1..n), plus the excluded ones that would have entered (no ``trend_rank``).

    ``flags``: optional table epoch, article, desktop_share, bot_suspect (see ``bot_flags``).
    """
    stats = stats.copy()
    if flags is not None and len(flags):
        stats = stats.merge(flags[["epoch", "article", "desktop_share", "bot_suspect"]],
                            on=["epoch", "article"], how="left")
    else:
        stats["desktop_share"], stats["bot_suspect"] = np.nan, False
    stats["bot_suspect"] = stats["bot_suspect"].fillna(False).astype(bool)
    out = []
    for _, g in stats.groupby("epoch"):
        g = g.sort_values("views", ascending=False)
        ok = ~g["evergreen"] & ~g["non_news"] & ~g["bot_suspect"]
        keep = g[ok].head(n).copy()
        keep["trend_rank"] = np.arange(1, len(keep) + 1)
        floor = keep["views"].min() if len(keep) else np.inf
        dropped = g[~ok & (g["views"] >= floor)]
        out.append(pd.concat([keep, dropped]).sort_values("views", ascending=False))
    res = pd.concat(out, ignore_index=True)
    res["trend_rank"] = res["trend_rank"].astype("Int64")
    return res


# --- Automated-traffic check (desktop share) ---------------------------------------------

BOT_DESKTOP_HIGH, BOT_DESKTOP_LOW = 0.85, 0.05


def monthly_views(article, access, start=START, end=END):
    """Monthly user views of one exact title for one access method ('all-access', 'desktop')."""
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    path = os.path.join(wiki.CACHE, "pageviews_monthly",
                        f"{safe_name(article)}_{access}_{s.date()}_{e.date()}.json")
    url = (f"{wiki.REST}/per-article/en.wikipedia/{access}/user/{quote(article, safe='')}/monthly/"
           f"{s:%Y%m%d}00/{e:%Y%m%d}00")

    def fetch():
        data = wiki._get(url)
        return data["items"] if data else []
    items = wiki._cached(path, fetch)
    return pd.Series({pd.Period(i["timestamp"][:6], "M"): i["views"] for i in items}, dtype=float)


def month_epoch(months, week_epoch):
    """Epoch of each month: the most frequent epoch of its weeks (by week start)."""
    w = pd.DataFrame({"epoch": week_epoch.values,
                      "month": [p.start_time.to_period("M") for p in week_epoch.index]})
    return w.groupby("month")["epoch"].agg(lambda x: x.value_counts().index[0]).reindex(months)


def desktop_shares(all_access, desktop, months_epoch):
    """Desktop share of an article's user views per epoch from two monthly series."""
    df = pd.DataFrame({"all": all_access, "desktop": desktop}).fillna(0)
    df["epoch"] = months_epoch.reindex(df.index).values
    g = df.dropna(subset=["epoch"]).groupby("epoch")[["all", "desktop"]].sum()
    return (g["desktop"] / g["all"]).where(g["all"] > 0)


def bot_flags(pairs, week_epoch, start=START, end=END, log=print):
    """Desktop share per (epoch, article) for the given pairs and a ``bot_suspect`` flag.

    Human readers of English Wikipedia are mostly on mobile (desktop about 30-50%); pages whose
    top-list views come almost only from desktop (>= ``BOT_DESKTOP_HIGH``) or almost only from
    mobile (<= ``BOT_DESKTOP_LOW``) are typical of automated traffic that the API labels 'user'.
    Two API calls per article (cached).
    """
    months = pd.period_range(start, end, freq="M")
    me = month_epoch(months, week_epoch)
    rows = []
    arts = list(dict.fromkeys(pairs["article"]))
    for i, art in enumerate(arts, 1):
        try:
            share = desktop_shares(monthly_views(art, "all-access", start, end),
                                   monthly_views(art, "desktop", start, end), me)
        except Exception as e:
            log(f"bot check failed for {art}: {e!r}")
            continue
        for ep in pairs.loc[pairs["article"] == art, "epoch"]:
            rows.append(dict(epoch=ep, article=art, desktop_share=share.get(ep, np.nan)))
        if i % 50 == 0:
            log(f"bot check {i}/{len(arts)}")
    out = pd.DataFrame(rows, columns=["epoch", "article", "desktop_share"])
    out["bot_suspect"] = (out["desktop_share"] >= BOT_DESKTOP_HIGH) | (out["desktop_share"] <= BOT_DESKTOP_LOW)
    return out


# --- Freeze --------------------------------------------------------------------------------

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(paths, downloaded_at):
    """path, bytes, sha256, modified (UTC) and download timestamp of each file."""
    rows = [dict(path=p, bytes=os.path.getsize(p), sha256=sha256(p),
                 modified=pd.Timestamp(os.path.getmtime(p), unit="s", tz="UTC").floor("s").isoformat(),
                 downloaded_at=downloaded_at) for p in sorted(paths)]
    return pd.DataFrame(rows, columns=["path", "bytes", "sha256", "modified", "downloaded_at"])
