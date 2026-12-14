"""Chapter 3 extension, Q1 (RQ6): do captions follow the news (Wikipedia attention)?

Design (docs/ch3_extension_design.md, Q1 and change log of 13 Dec):
- analysis range of a topic = its ``active`` ranges +- 8 weeks, merged and clipped to the pageview
  period 2016-01-01 .. 2024-06-30 (persistent topics: the whole archive); a contest is in range when
  its whole submission window (``sub_start`` .. ``submission_end``) lies inside one range segment;
- share per contest = captions matching the topic at ANY date (``tags_default.pkl``) / all captions
  of the contest (date gating would make rho positive by construction);
- testable = >= 20 matching captions in >= 3 contests in range (usable dates only);
- attention = mean daily Wikipedia views in the submission window, summed over the topic's
  ``wiki`` articles, each with its redirects (W2 ``daily_views.csv`` when the article is there,
  otherwise fetched with the case-safe ``ch3x_trends.views_exact``);
- Spearman rho; primary p from every circular shift of the daily series restricted to the range
  (the range days are concatenated, so a multi-segment range rotates as one series); IAAFT
  surrogates of the same series as second null; Holm per family; pooled family test with one
  common shift; lag profile; mismatch placebo; event study around attention peaks; free vs image.
All random draws use explicit seeds.
"""

import json
import os

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

from src.models import attention_test as at

START, END = "2016-01-01", "2024-06-30"
OUT = os.path.join("reports", "ch3_extension", "q1_news")
W2_VIEWS = os.path.join("reports", "ch3_extension", "trends", "daily_views.csv")
EXT_ARTICLES = os.path.join("data", "lexicon", "ext_articles.csv")
EXT_TITLES = os.path.join("data", "lexicon", "wikipedia_ext_titles.json")
MARGIN_WEEKS = 8
USABLE_DATES = ("exact", "corrected", "derived", "external")
TOPICAL = ("news_event", "persistent_politics", "persistent_issue")
HAND_MAP_PROMOTED = ("british_royals", "musk_twitter", "tiger_king")
LAGS = range(-4, 5)


# --- Topic -> articles ---------------------------------------------------------------------

def w2_alias(ext_articles, titles_json):
    """{title: W2 column} for every requested, resolved or summed title of the W2 article list."""
    alias = {}
    for resolved, titles in titles_json.items():
        for t in titles:
            alias.setdefault(t, resolved)
    for r in ext_articles.dropna(subset=["resolved_title"]).itertuples():
        alias[r.requested_title] = r.resolved_title
        alias[r.resolved_title] = r.resolved_title
    return alias


def topic_articles(lexicon, alias, columns):
    """One row per (topic, wiki title): the W2 column it maps to (or empty: to be fetched)."""
    rows = []
    for topic, spec in lexicon.items():
        for title in spec.get("wiki", []):
            col = alias.get(title)
            rows.append(dict(topic=topic, wiki_title=title,
                             w2_article=col if col in columns else None,
                             source="W2 daily_views.csv" if col in columns else "fetched"))
    return pd.DataFrame(rows)


def resolve_article(title):
    """(resolved title, titles summed) of a lexicon title, or raise if it does not exist.

    Titles: the title, its current name, every redirect to it (``ch3x_trends.summed_titles``).
    """
    from src.data import wikipedia as wiki
    from src.models import ch3x_trends as tr
    if not tr.title_exists(title):
        raise LookupError(f"'{title}' does not exist on English Wikipedia")
    resolved = wiki.resolve(title)
    return resolved, tr.summed_titles(title, resolved)


def title_views(title):
    """Daily views of exactly one title via ``ch3x_trends.views_exact(..., shared=True)``: the
    module pageview cache is trusted only if its answer names the title, otherwise the case-safe
    ``pageviews_ext`` cache is used (never a new file in the shared ``pageviews/`` cache)."""
    from src.models import ch3x_trends as tr
    return tr.views_exact(title, START, END, shared=True)


def topic_daily(articles, w2, w2_titles, fetched_titles, fetched_views):
    """Days x topics: views summed over each topic's articles, every title counted once.

    ``fetched_titles``/``fetched_views``: {wiki title: titles} / {title: daily Series} for fetched
    articles; a fetched title already summed in one of the topic's W2 articles is skipped.
    Returns (frame, {topic: number of duplicate titles skipped}).
    """
    out, skipped = {}, {}
    for topic, part in articles.groupby("topic", sort=False):
        cols = list(dict.fromkeys(part.w2_article.dropna()))
        seen = {t for c in cols for t in w2_titles.get(c, [c])}
        total, n_skip, used = None, 0, False
        if cols:
            total, used = w2[cols].sum(axis=1), True
        for title in part.loc[part.w2_article.isna(), "wiki_title"]:
            for t in fetched_titles.get(title, []):
                if t in seen:
                    n_skip += 1
                    continue
                seen.add(t)
                total = fetched_views[t] if total is None else total + fetched_views[t]
                used = True
        if used:
            out[topic] = total
        skipped[topic] = n_skip
    frame = pd.DataFrame(out).reindex(pd.date_range(START, END)).astype(float)
    return frame, skipped


# --- Ranges, contests, shares ----------------------------------------------------------------

def analysis_segments(active, margin_weeks=MARGIN_WEEKS, start=START, end=END):
    """Active ranges widened by ``margin_weeks`` on each side, merged and clipped: [(start, end)]."""
    lo, hi = pd.Timestamp(start), pd.Timestamp(end)
    pad = pd.Timedelta(weeks=margin_weeks)
    segs = sorted((max(lo, pd.Timestamp(a) - pad), min(hi, pd.Timestamp(b) + pad)) for a, b in active)
    segs = [s for s in segs if s[0] <= s[1]]
    merged = []
    for a, b in segs:
        if merged and a <= merged[-1][1] + pd.Timedelta(days=1):
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    return merged


def segment_days(segments):
    """DatetimeIndex of every day inside the segments (in order)."""
    return pd.DatetimeIndex(np.concatenate([pd.date_range(a, b).values for a, b in segments])) \
        if segments else pd.DatetimeIndex([])


def contests_in(windows, segments):
    """Index of the contests whose whole window lies inside one segment."""
    ok = np.zeros(len(windows), bool)
    for a, b in segments:
        ok |= (windows.sub_start >= a).to_numpy() & (windows.submission_end <= b).to_numpy()
    return windows.index[ok]


def contest_counts(tags, cartoon):
    """(topics x cartoons matched-caption counts, captions per cartoon) from caption-level tags."""
    counts = tags.groupby(cartoon.to_numpy()).sum().T
    return counts, cartoon.value_counts().sort_index()


# --- Per-topic tests -----------------------------------------------------------------------

def rotation_and_surrogates(x, daily, windows, surrogates=None):
    """Observed rho, rotation p (every circular shift), its 5/95% null quantiles and IAAFT p.

    ``daily``: Series on the range days; ``surrogates``: IAAFT matrix of the same series or None.
    """
    W = at.window_matrix(daily.index, windows).T
    x = np.asarray(x, dtype=float)
    v = daily.to_numpy(dtype=float)
    rho = at.spearman_rows(x, (v @ W)[None, :])[0]
    null = at.spearman_rows(x, at.circular_shifts(v, at.shift_offsets(len(v), 1)) @ W)
    out = dict(rho=rho, p_naive=at.naive_p(x, v @ W), p_shift=at.null_p(rho, null),
               shift_q05=np.quantile(null, 0.05), shift_q95=np.quantile(null, 0.95), n_shifts=len(null),
               p_iaaft=np.nan, iaaft_q95=np.nan)
    if surrogates is not None:
        snull = at.spearman_rows(x, surrogates @ W)
        out.update(p_iaaft=at.null_p(rho, snull), iaaft_q95=np.quantile(snull, 0.95))
    return out


def add_holm(table, columns=("p_shift", "p_iaaft")):
    """Holm-adjusted p within each (scope, family) over testable topics."""
    table = table.copy()
    for column in columns:
        table[f"{column}_holm"] = np.nan
        for _, part in table[table.testable].groupby(["scope", "family"]):
            ok = part[column].notna()
            if ok.any():
                table.loc[part.index[ok], f"{column}_holm"] = multipletests(part.loc[ok, column], method="holm")[1]
    return table


def family_of(spec):
    """'topical confirmatory' / 'topical exploratory' / 'control' (controls of either set)."""
    if spec["kind"] == "control":
        return "control"
    return f"topical {spec['set']}"


# --- Pooled test with one common shift ------------------------------------------------------

def pooled_common_shift(items, n_offsets=None, return_null=False):
    """Mean rho over topics, null = the same circular offset k applied to every topic's series.

    ``items``: list of (share vector, daily Series on the topic's range days, windows). Ranges have
    different lengths, so topic t is rotated by ``k mod n_t`` (k = 1 .. max n - 1); for whole-archive
    topics this is the exact common shift of ``attention_test.pooled_shift_test``.
    """
    n_max = max(len(d) for _, d, _ in items) if n_offsets is None else n_offsets + 1
    k = np.arange(1, n_max)
    observed, null = [], []
    for x, daily, windows in items:
        W = at.window_matrix(daily.index, windows).T
        v = daily.to_numpy(dtype=float)
        x = np.asarray(x, dtype=float)
        observed.append(at.spearman_rows(x, (v @ W)[None, :])[0])
        offsets = k % len(v)
        uniq, inv = np.unique(offsets, return_inverse=True)
        null.append(at.spearman_rows(x, at.circular_shifts(v, uniq) @ W)[inv])
    observed, null = float(np.mean(observed)), np.mean(null, axis=0)
    out = dict(topics=len(items), mean_rho=observed, null_q95=float(np.quantile(null, 0.95)),
               p_shift=at.null_p(observed, null), n_shifts=len(k))
    return (out, null) if return_null else out


def pooled_difference(items_a, items_b):
    """Mean rho of set a minus set b under the same common offset k (both nulls on k = 1..n-1).

    Post hoc contrast: does set a track its own attention more than set b does?
    """
    n = max(len(d) for _, d, _ in items_a + items_b) - 1
    a, null_a = pooled_common_shift(items_a, n, return_null=True)
    b, null_b = pooled_common_shift(items_b, n, return_null=True)
    diff, null = a["mean_rho"] - b["mean_rho"], null_a - null_b
    return dict(topics=a["topics"] + b["topics"], mean_rho=diff, null_q95=float(np.quantile(null, 0.95)),
                p_shift=at.null_p(diff, null), n_shifts=n)


# --- Mismatch placebo ---------------------------------------------------------------------

def derangement_null(rho_matrix, reps=999, seed=0):
    """Mean rho when each topic's share is paired with another topic's views (random derangements).

    ``rho_matrix``: square (share topic x views topic) rho; diagonal = matched. Returns
    (matched mean, null means).
    """
    rng = np.random.default_rng(seed)
    m = np.asarray(rho_matrix, dtype=float)
    n = len(m)
    means = []
    while len(means) < reps:
        p = rng.permutation(n)
        if np.any(p == np.arange(n)):
            continue
        means.append(m[np.arange(n), p].mean())
    return float(np.mean(np.diag(m))), np.array(means)


# --- Event study --------------------------------------------------------------------------

ORIGIN = pd.Timestamp("2015-12-28")   # a Monday: week numbers count Monday-Sunday weeks from here


def week_number(dates):
    """Monday-Sunday week number of each date (week 0 starts on ``ORIGIN``)."""
    return ((pd.DatetimeIndex(dates) - ORIGIN).days // 7).to_numpy()


def weekly_attention(daily):
    """Mean daily views per Monday-Sunday week (indexed by week number), full weeks only."""
    weeks = week_number(daily.index)
    g = pd.Series(daily.to_numpy(dtype=float)).groupby(weeks)
    return g.mean()[g.size() == 7]


def top_peaks(weekly, n=3, separation_weeks=8):
    """Greedy: the ``n`` highest weeks, each at least ``separation_weeks`` from the chosen ones."""
    chosen = []
    for week in weekly.sort_values(ascending=False, kind="stable").index:
        if all(abs(week - c) >= separation_weeks for c in chosen):
            chosen.append(int(week))
        if len(chosen) == n:
            break
    return chosen


def event_rows(rel, cweek, peaks, before=(-4, -1), after=(0, 3)):
    """Per peak: number and mean relative share of the contests before / after the peak week.

    ``rel``: share / topic mean share (array over contests); ``cweek``: week number of each
    contest window; event time k = contest week - peak week (k = 0: window in the peak week).
    """
    rows = []
    for i, p in enumerate(peaks):
        k = cweek - p
        b, a = rel[(k >= before[0]) & (k <= before[1])], rel[(k >= after[0]) & (k <= after[1])]
        rows.append(dict(peak=i + 1, peak_week=p, n_before=len(b), n_after=len(a),
                         before=b.mean() if len(b) else np.nan, after=a.mean() if len(a) else np.nan))
    return pd.DataFrame(rows)


def event_curve(rel, cweek, peaks, span=8):
    """Matrix (peaks x 2*span+1) of relative share at event time -span..+span (NaN: no contest)."""
    out = np.full((len(peaks), 2 * span + 1), np.nan)
    for i, p in enumerate(peaks):
        k = cweek - p
        ok = np.abs(k) <= span
        out[i, k[ok] + span] = rel[ok]
    return out


# --- Markdown -----------------------------------------------------------------------------

def md_table(frame, digits=3):
    """Markdown table (no tabulate) with rounded floats."""
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else f"{v:.{digits}f}"
        return str(v)
    lines = ["| " + " | ".join(map(str, frame.columns)) + " |", "|" + "---|" * frame.shape[1]]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in frame.itertuples(index=False)]
    return "\n".join(lines)


def load_w2():
    """W2 daily views (days x articles), its article table and summed titles."""
    w2 = pd.read_csv(W2_VIEWS, index_col=0, parse_dates=True)
    with open(EXT_TITLES) as f:
        titles = json.load(f)
    return w2, pd.read_csv(EXT_ARTICLES), titles
