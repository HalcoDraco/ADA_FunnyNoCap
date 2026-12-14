"""Chapter 3 extension, Q1 (RQ6): is a topic's caption share higher when Wikipedia attention is?

Usage (from the repo root):
  python -m src.scripts.ch3x_q1_news --download   # views of lexicon articles missing from W2 (cached)
  python -m src.scripts.ch3x_q1_news              # full analysis -> reports/ch3_extension/q1_news/
  python -m src.scripts.ch3x_q1_news --quick      # smoke run (few surrogates / reps) -> q1_news/quick/
  python -m src.scripts.ch3x_q1_news --report     # only figures + summary.md from the saved CSVs

The download resolves each missing ``wiki`` title, adds its redirects and caches the daily views
under data/raw/wikipedia/pageviews_ext (case-safe names); reruns are offline.
"""

import argparse
import json
import os
import time

import numpy as np
import pandas as pd

from src.models import ch3x_q1_news as q1

FETCHED = os.path.join(q1.OUT, "fetched_articles.csv")
FETCHED_TITLES = os.path.join(q1.OUT, "fetched_titles.json")


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def article_table():
    """Topic -> article table of the lexicon against the W2 article list."""
    from src.models.ch3x_groups import load_lexicon_ext
    lexicon = load_lexicon_ext()
    w2, ext, titles = q1.load_w2()
    return lexicon, q1.topic_articles(lexicon, q1.w2_alias(ext, titles), set(w2.columns)), w2, titles


def valid_json(path):
    """False for a cache file left truncated by an interrupted write."""
    try:
        with open(path) as f:
            json.load(f)
        return True
    except (ValueError, OSError):
        return False


def download(workers=4):
    """Resolve every lexicon article that is not a W2 column (sequential), then fetch the daily
    views of its titles (``workers`` threads, each pausing 1 s between requests); record failures."""
    from concurrent.futures import ThreadPoolExecutor
    from src.data import wikipedia as wiki
    for sub in ("pageviews_ext", "redirects", "ext_titles"):
        folder = os.path.join(wiki.CACHE, sub)
        for name in os.listdir(folder) if os.path.isdir(folder) else []:
            if name.endswith(".json") and not valid_json(os.path.join(folder, name)):
                os.remove(os.path.join(folder, name))
                log(f"removed truncated cache file {sub}/{name}")
    _, articles, _, _ = article_table()
    need = list(dict.fromkeys(articles.loc[articles.w2_article.isna(), "wiki_title"]))
    os.makedirs(q1.OUT, exist_ok=True)
    began = time.monotonic()
    resolved, titles, errors = {}, {}, {}
    for i, title in enumerate(need, 1):
        try:
            resolved[title], titles[title] = q1.resolve_article(title)
        except Exception as e:  # recorded, not fatal
            errors[title] = repr(e)
        log(f"resolve {i}/{len(need)} {title}: {len(titles.get(title, []))} titles")
    unique = sorted({t for ts in titles.values() for t in ts})
    log(f"{len(unique)} unique titles to fetch")

    def one(t):
        try:
            q1.title_views(t)
            return t, None
        except Exception as e:
            return t, repr(e)
    failed_titles = {}
    with ThreadPoolExecutor(workers) as pool:
        for j, (t, err) in enumerate(pool.map(one, unique), 1):
            if err:
                failed_titles[t] = err
            if j % 200 == 0:
                log(f"views {j}/{len(unique)}")
    rows = []
    for title in need:
        bad = [t for t in titles.get(title, []) if t in failed_titles]
        status = "failed" if title in errors else ("partial" if bad else "ok")
        rows.append(dict(wiki_title=title, resolved_title=resolved.get(title), n_titles=len(titles.get(title, [])),
                         status=status, error=errors.get(title, "; ".join(f"{t}: {failed_titles[t]}" for t in bad))))
        if bad:
            titles[title] = [t for t in titles[title] if t not in failed_titles]
    pd.DataFrame(rows).to_csv(FETCHED, index=False)
    with open(FETCHED_TITLES, "w") as f:
        json.dump(titles, f, indent=1, ensure_ascii=False)
    log(f"download done in {(time.monotonic() - began) / 60:.1f} min")


# --- Analysis -------------------------------------------------------------------------------

CONTESTS = os.path.join("reports", "ch3_extension", "contests.csv")
TAGS = os.path.join("data", "interim", "ch3_extension", "tags_default.pkl")
N_SURROGATES, N_REPS, SEED = 1999, 999, 2026


def load_inputs():
    """Lexicon, topic->article table, topic daily views, contest windows, counts and shares."""
    from src.models import ch3x_trends as tr
    lexicon, articles, w2, w2_titles = article_table()
    if os.path.exists(FETCHED):
        fetched = pd.read_csv(FETCHED)
        with open(FETCHED_TITLES) as f:
            fetched_titles = json.load(f)
    else:  # before --download: W2 articles only (smoke runs)
        log("WARNING: no fetched articles yet; run --download first")
        fetched = pd.DataFrame(columns=["wiki_title", "resolved_title", "n_titles", "status", "error"])
        fetched_titles = {}
    every = {t for ts in fetched_titles.values() for t in ts}
    fetched_views = {t: tr.views_exact(t, q1.START, q1.END, shared=True) for t in sorted(every)}
    daily, skipped = q1.topic_daily(articles, w2, w2_titles, fetched_titles, fetched_views)
    articles = articles.merge(fetched.rename(columns={"resolved_title": "fetched_resolved"})[
        ["wiki_title", "fetched_resolved", "n_titles", "status", "error"]], on="wiki_title", how="left")
    articles.loc[articles.w2_article.notna(), "status"] = "ok"
    articles["n_titles"] = [len(w2_titles.get(a, [a])) if isinstance(a, str) else n
                            for a, n in zip(articles.w2_article, articles.n_titles)]
    articles["duplicate_titles_skipped_in_topic"] = articles.topic.map(skipped)

    contests = pd.read_csv(CONTESTS, parse_dates=["sub_start", "submission_end"])
    contests = contests[contests.excluded.isna()]
    dates = contests.date_quality.value_counts()
    contests = contests[contests.date_quality.isin(q1.USABLE_DATES)].sort_values("submission_end")
    windows = contests.set_index("cartoon")[["sub_start", "submission_end"]]
    tags = pd.read_pickle(TAGS)
    files = pd.Series(tags.index.str.rsplit(":", n=1).str[0])       # caption_id = '<file>:<row>'
    cartoon = files.map(contests.set_index("file").cartoon)
    keep = cartoon.notna().to_numpy()
    counts, n_capt = q1.contest_counts(tags[keep], cartoon[keep].astype(int))
    del tags
    counts, n_capt = counts[windows.index], n_capt[windows.index]
    share = counts / n_capt
    return dict(lexicon=lexicon, articles=articles, daily=daily, windows=windows, counts=counts,
                share=share, n_capt=n_capt, dates=dates, n_rows=int(keep.sum()))


def topic_tests(d, n_surrogates, seed):
    """Per (topic, scope) table and the per-topic data reused later (keep, range series)."""
    from src.models import attention_test as at
    from src.models.ch3x_groups import image_pairs
    pairs = image_pairs()
    rows, keeps, ranged = [], {}, {}
    for i, (topic, spec) in enumerate(d["lexicon"].items()):
        segs = q1.analysis_segments(spec["active"])
        days = q1.segment_days(segs)
        in_range = q1.contests_in(d["windows"], segs)
        image_c = [c for c in in_range if (topic, int(c)) in pairs]
        has_views = topic in d["daily"]
        ranged[topic] = d["daily"][topic].reindex(days) if has_views else None
        surrogates = None
        for scope in ("all", "free"):
            keep = in_range if scope == "all" else in_range.difference(image_c, sort=False)
            keeps[(topic, scope)] = keep
            cnt = d["counts"].loc[topic, keep]
            row = dict(topic=topic, set=spec["set"], kind=spec["kind"], source=spec["source"],
                       family=q1.family_of(spec), scope=scope, range_start=segs[0][0].date(),
                       range_end=segs[-1][1].date(), n_segments=len(segs), range_days=len(days),
                       n_contests=len(keep), n_captions=int(cnt.sum()), n_contests_matched=int((cnt > 0).sum()),
                       n_image_contests=len(image_c), has_views=has_views)
            row["testable"] = bool(has_views and at.testable(cnt, 20, 3))
            if has_views and len(keep) >= 3:
                if row["testable"] and surrogates is None and n_surrogates:
                    surrogates = at.iaaft(ranged[topic].to_numpy(dtype=float), n_surrogates, seed)
                row.update(q1.rotation_and_surrogates(d["share"].loc[topic, keep], ranged[topic],
                                                      d["windows"].loc[keep],
                                                      surrogates if row["testable"] else None))
            rows.append(row)
        log(f"topic {i + 1}/{len(d['lexicon'])} {topic}")
    table = q1.add_holm(pd.DataFrame(rows))
    return table, keeps, ranged


def pooled_tests(d, table, keeps, ranged):
    """Pooled common-shift test for the headline set, the other families and the sensitivities."""
    t = table[table.testable]
    conf = t[(t.family == "topical confirmatory")]
    sets = [
        ("HEADLINE: confirmatory topical", "all", conf[conf.scope == "all"]),
        ("confirmatory topical, image-pair contests dropped (free)", "free", conf[conf.scope == "free"]),
        ("sensitivity: confirmatory topical without source wiki", "all",
         conf[(conf.scope == "all") & (conf.source != "wiki")]),
        ("sensitivity: confirmatory topical without hand-map promotions", "all",
         conf[(conf.scope == "all") & ~conf.topic.isin(q1.HAND_MAP_PROMOTED)]),
        ("confirmatory topical, news_event only (descriptive)", "all",
         conf[(conf.scope == "all") & (conf.kind == "news_event")]),
        ("confirmatory topical, persistent only (descriptive)", "all",
         conf[(conf.scope == "all") & (conf.kind != "news_event")]),
        ("exploratory topical (apart)", "all", t[(t.family == "topical exploratory") & (t.scope == "all")]),
        ("controls (reference)", "all", t[(t.family == "control") & (t.scope == "all")]),
    ]
    rows = []
    for name, scope, part in sets:
        if part.empty:
            continue
        items = [(d["share"].loc[x, keeps[(x, scope)]], ranged[x], d["windows"].loc[keeps[(x, scope)]])
                 for x in part.topic]
        rows.append(dict(set=name, scope=scope, members=" ".join(part.topic),
                         n_positive=int((part.rho > 0).sum()), **q1.pooled_common_shift(items)))
        log(f"pooled: {name}")
    # post hoc (added after the first run showed that the controls also track their own views)
    items = lambda part: [(d["share"].loc[x, keeps[(x, "all")]], ranged[x], d["windows"].loc[keeps[(x, "all")]])  # noqa: E731
                          for x in part.topic]
    head, ctrl = sets[0][2], t[(t.family == "control") & (t.scope == "all")]
    rows.append(dict(set="POST HOC: confirmatory topical minus controls (difference of mean rho)", scope="all",
                     members="", n_positive=np.nan, **q1.pooled_difference(items(head), items(ctrl))))
    return pd.DataFrame(rows)


def lag_table(d, table, keeps):
    """Rho with views k weeks after the window (full 2016-2024 series), testable topics, scope all."""
    from src.models import attention_test as at
    rows = []
    for r in table[table.testable & (table.scope == "all")].itertuples():
        keep = keeps[(r.topic, "all")]
        prof = at.lag_profile(d["share"].loc[r.topic, keep], d["daily"][r.topic], d["windows"].loc[keep],
                              q1.LAGS, min_days=4)
        rows += [dict(topic=r.topic, family=r.family, lag_weeks=k, rho=v, n=prof.attrs["n"][k])
                 for k, v in prof.items()]
    return pd.DataFrame(rows)


def mismatch(d, table, keeps, reps, seed):
    """Long table of mismatched rho, per-topic summary and the derangement null of the headline set."""
    from src.models import attention_test as at
    W = at.window_matrix(d["daily"].index, d["windows"])
    views = pd.DataFrame(W @ d["daily"].to_numpy(), index=d["windows"].index, columns=d["daily"].columns)
    t = table[table.testable & (table.scope == "all")].set_index("topic")
    long = []
    for topic in t.index:
        keep = keeps[(topic, "all")]
        x = d["share"].loc[topic, keep].to_numpy(dtype=float)
        rho = at.spearman_rows(x, views.loc[keep].to_numpy().T)
        long += [dict(share_topic=topic, views_topic=v, rho=r) for v, r in zip(views.columns, rho)]
    long = pd.DataFrame(long)
    long["share_family"] = long.share_topic.map(t.family)
    long["views_family"] = long.views_topic.map(t.family)
    off = long[long.share_topic != long.views_topic]
    per = off.groupby("share_topic").rho.agg(mismatch_median="median", mismatch_q95=lambda r: r.quantile(0.95))
    per["rho"] = t.rho.reindex(per.index)
    per["mismatch_ge_obs"] = [(off[off.share_topic == x].rho >= t.at[x, "rho"]).mean() for x in per.index]
    conf = list(t.index[t.family == "topical confirmatory"])
    m = long[long.share_topic.isin(conf) & long.views_topic.isin(conf)].pivot(
        index="share_topic", columns="views_topic", values="rho").loc[conf, conf]
    matched, null = q1.derangement_null(m.to_numpy(), reps, seed)
    der = dict(set="confirmatory topical", topics=len(conf), matched_mean_rho=matched,
               mismatched_mean_rho=float(np.nanmean(m.to_numpy()[~np.eye(len(conf), dtype=bool)])),
               derangement_q95=float(np.quantile(null, 0.95)), p_derangement=float((1 + np.sum(null >= matched)) / (1 + reps)),
               reps=reps)
    return long, per.reset_index().rename(columns={"share_topic": "topic"}), pd.DataFrame([der])


def event_study(d, table, keeps, ranged, reps, seed, span=8):
    """Peaks = top 3 attention weeks of the topic's range, >= 8 weeks apart. Per-peak rows, pooled
    after-minus-before test for the confirmatory topical set (null: random peak weeks, same rule)
    and the event-time curve with its null band."""
    rng = np.random.default_rng(seed)
    t = table[table.testable & (table.scope == "all")]
    per_peak, curves, prepared = [], {}, {}
    for r in t.itertuples():
        keep = keeps[(r.topic, "all")]
        s = d["share"].loc[r.topic, keep].to_numpy(dtype=float)
        rel = s / s.mean()
        cweek = q1.week_number(d["windows"].loc[keep, "sub_start"])
        weekly = q1.weekly_attention(ranged[r.topic])
        peaks = q1.top_peaks(weekly)
        rows = q1.event_rows(rel, cweek, peaks)
        rows.insert(0, "topic", r.topic)
        rows.insert(1, "family", r.family)
        rows["peak_monday"] = (q1.ORIGIN + pd.to_timedelta(rows.peak_week.astype(int) * 7, unit="D")).dt.date
        rows["peak_views"] = [weekly.loc[w] for w in peaks]
        per_peak.append(rows)
        curves[r.topic] = q1.event_curve(rel, cweek, peaks, span)
        prepared[r.topic] = (rel, cweek, weekly.index.to_numpy(), r.family)
    per_peak = pd.concat(per_peak, ignore_index=True)
    per_peak["diff"] = per_peak.after - per_peak.before
    out, curve_rows = [], []
    for fam in ("topical confirmatory", "topical exploratory", "control"):
        topics = [x for x, v in prepared.items() if v[3] == fam]
        if not topics:
            continue
        obs = per_peak[per_peak.family == fam]["diff"].dropna()
        obs_curve = np.nanmean(np.vstack([curves[x] for x in topics]), axis=0)
        null, null_curves = [], []
        for _ in range(reps):
            diffs, cv = [], []
            for x in topics:
                rel, cweek, weeks, _ = prepared[x]
                fake = q1.top_peaks(pd.Series(rng.random(len(weeks)), index=weeks))
                rr = q1.event_rows(rel, cweek, fake)
                diffs += list((rr.after - rr.before).dropna())
                cv.append(q1.event_curve(rel, cweek, fake, span))
            null.append(np.mean(diffs))
            null_curves.append(np.nanmean(np.vstack(cv), axis=0))
        null, null_curves = np.array(null), np.array(null_curves)
        out.append(dict(family=fam, topics=len(topics), peaks_used=len(obs), mean_diff=obs.mean(),
                        n_positive=int((obs > 0).sum()), null_mean=null.mean(), null_q95=np.quantile(null, 0.95),
                        p_random_peaks=(1 + np.sum(null >= obs.mean())) / (1 + reps), reps=reps))
        for j, k in enumerate(range(-span, span + 1)):
            curve_rows.append(dict(family=fam, k=k, rel_share=obs_curve[j], null_q05=np.quantile(null_curves[:, j], 0.05),
                                   null_median=np.median(null_curves[:, j]),
                                   null_q95=np.quantile(null_curves[:, j], 0.95)))
        log(f"event study: {fam}")
    return per_peak, pd.DataFrame(out), pd.DataFrame(curve_rows)


def image_check(d, table, keeps):
    """Attention percentile of the window of each image-pair contest among the topic's contests."""
    from scipy.stats import rankdata
    from src.models import attention_test as at
    from src.models.ch3x_groups import image_pairs
    pairs = image_pairs()
    rows = []
    for r in table[(table.scope == "all") & table.has_views].itertuples():
        keep = keeps[(r.topic, "all")]
        img = [c for c in keep if (r.topic, int(c)) in pairs]
        if not img or len(keep) < 3:
            continue
        W = at.window_matrix(d["daily"].index, d["windows"].loc[keep])
        v = pd.Series(W @ d["daily"][r.topic].to_numpy(), index=keep)
        pct = pd.Series((rankdata(v) - 0.5) / len(v), index=keep)
        rows += [dict(topic=r.topic, family=r.family, testable=r.testable, cartoon=int(c),
                      share=d["share"].at[r.topic, c], attention_percentile=pct[c]) for c in img]
    rows = pd.DataFrame(rows)
    summ = rows.groupby("family").attention_percentile.agg(
        pairs="size", mean_percentile="mean", share_above_median=lambda p: (p > 0.5).mean()).reset_index()
    return rows, summ


# --- Figures and report (from the CSVs) -----------------------------------------------------

CORAL, GREY, IMAGE, FREE, CONTROL = "#E07A5F", "#8D99AE", "#3D405B", "#F2CC8F", "#81B29A"
FAMILY_STYLE = {"topical confirmatory": (CORAL, "o", True), "topical exploratory": (CORAL, "o", False),
                "control": (CONTROL, "s", True)}


def _save(fig, path):
    fig.savefig(path + ".png", dpi=160, bbox_inches="tight")
    fig.savefig(path + ".svg", bbox_inches="tight")


def figures(out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns
    sns.set_theme(style="whitegrid", context="paper")
    t = pd.read_csv(os.path.join(out_dir, "topic_tests.csv"))
    t = t[t.testable & (t.scope == "all")].copy()
    order = {"topical confirmatory": 0, "topical exploratory": 1, "control": 2}
    t["o"] = t.family.map(order)
    t = t.sort_values(["o", "rho"], ascending=[True, False]).reset_index(drop=True)

    # 1. rho per topic against its rotation null
    fig, ax = plt.subplots(figsize=(7.5, 0.2 * len(t) + 1.6))
    for i, r in t.iterrows():
        color, marker, filled = FAMILY_STYLE[r.family]
        ax.plot([r.shift_q05, r.shift_q95], [i, i], color=GREY, lw=3.5, alpha=0.35, solid_capstyle="round")
        ax.scatter(r.rho, i, marker=marker, s=30, zorder=3, color=color if filled else "white",
                   edgecolor=color, linewidth=1.4)
        mark = "**" if r.p_shift_holm < 0.05 else ("*" if r.p_shift < 0.05 else "")
        ax.text(1.02, i, f"{r.p_shift:.3f}{mark}", va="center", fontsize=6.5, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(len(t)), t.topic, fontsize=6.5)
    ax.set_ylim(len(t) - 0.5, -0.5)
    for b in t.index[t.o.diff().fillna(0) > 0]:
        ax.axhline(b - 0.5, color="black", lw=0.6)
    ax.axvline(0, color="black", lw=0.7)
    ax.set_xlim(-1, 1)
    ax.set_xlabel("Spearman ρ: caption share vs mean daily views in the submission window")
    ax.set_title("Q1 per topic: observed ρ (marker) vs rotation-null 5–95% (grey bar)\n"
                 "filled coral = confirmatory topical, hollow = exploratory, green square = control; "
                 "right: p_shift (* < 0.05, ** Holm < 0.05)", loc="left", fontsize=8)
    _save(fig, os.path.join(out_dir, "fig_rho_per_topic"))
    plt.close(fig)

    # 2. pooled lag profile
    lags = pd.read_csv(os.path.join(out_dir, "lag_profile.csv"))
    pooled = pd.read_csv(os.path.join(out_dir, "pooled.csv"))
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    for fam, (color, marker, filled) in FAMILY_STYLE.items():
        part = lags[lags.family == fam].groupby("lag_weeks").rho
        m, se = part.mean(), part.std() / np.sqrt(part.count())
        ax.fill_between(m.index, m - 1.96 * se, m + 1.96 * se, color=color, alpha=0.12 if filled else 0.06)
        ax.plot(m.index, m, marker=marker, color=color, mfc=color if filled else "white",
                label=f"{fam} ({part.count().iloc[0]} topics)", ls="-" if filled else "--")
    head = pooled[pooled.set.str.startswith("HEADLINE")].iloc[0]
    ax.scatter([0], [head.null_q95], marker="_", s=300, color="black", zorder=4,
               label="headline null 95% quantile (lag 0)")
    ax.axhline(0, color="black", lw=0.7)
    ax.set_xlabel("views shifted by k weeks (negative = before the submission window)")
    ax.set_ylabel("mean Spearman ρ over topics (± 1.96 SE)")
    ax.set_title("Lag profile: caption share vs attention k weeks away", loc="left", fontsize=9)
    ax.legend(fontsize=7, loc="best")
    _save(fig, os.path.join(out_dir, "fig_lag_profile"))
    plt.close(fig)

    # 3. event study
    curve = pd.read_csv(os.path.join(out_dir, "event_curve.csv"))
    ev = pd.read_csv(os.path.join(out_dir, "event_study.csv")).set_index("family")
    fams = [f for f in FAMILY_STYLE if f in set(curve.family)]
    fig, axes = plt.subplots(1, len(fams), figsize=(4 * len(fams), 3.4), sharey=True)
    for ax, fam in zip(np.atleast_1d(axes), fams):
        c = curve[curve.family == fam]
        color = FAMILY_STYLE[fam][0]
        ax.fill_between(c.k, c.null_q05, c.null_q95, color=GREY, alpha=0.3, label="random peaks 5–95%")
        ax.plot(c.k, c.null_median, color=GREY, lw=1)
        ax.plot(c.k, c.rel_share, marker="o", ms=3.5, color=color, label="top-3 attention peaks")
        ax.axvline(0, color="black", lw=0.7, ls=":")
        ax.axhline(1, color="black", lw=0.5)
        e = ev.loc[fam]
        ax.set_title(f"{fam} ({int(e.topics)} topics)\nafter − before = {e.mean_diff:+.2f}, "
                     f"p = {e.p_random_peaks:.3f}", fontsize=8, loc="left")
        ax.set_xlabel("contest week relative to the attention peak week")
    np.atleast_1d(axes)[0].set_ylabel("caption share / topic's mean share")
    np.atleast_1d(axes)[0].legend(fontsize=7)
    fig.suptitle("Event study around each topic's 3 largest attention weeks (≥ 8 weeks apart)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    _save(fig, os.path.join(out_dir, "fig_event_study"))
    plt.close(fig)


def report(out_dir):
    """summary.md with every number taken from the CSVs of ``out_dir``."""
    r = lambda name: pd.read_csv(os.path.join(out_dir, f"{name}.csv"))  # noqa: E731
    with open(os.path.join(out_dir, "run_meta.json")) as f:
        meta = json.load(f)
    t, pooled, arts = r("topic_tests"), r("pooled"), r("topic_articles")
    lags, der, ev, peaks = r("lag_profile"), r("mismatch_derangement"), r("event_study"), r("event_peaks")
    img, img_s, mm = r("image_pairs_summary"), r("image_pairs_attention"), r("mismatch_pairs")
    cols = ["topic", "set", "kind", "source", "n_contests", "n_captions", "n_contests_matched", "rho",
            "shift_q95", "p_shift", "p_shift_holm", "p_iaaft", "p_iaaft_holm", "mismatch_median", "mismatch_ge_obs"]
    alls = t[t.scope == "all"]
    test = alls[alls.testable]
    head = pooled.iloc[0]
    fam = {f: test[test.family == f] for f in ("topical confirmatory", "topical exploratory", "control")}
    scopes = t[t.testable].pivot(index="topic", columns="scope", values=["rho", "p_shift"])
    scopes.columns = [f"{a}_{b}" for a, b in scopes.columns]
    scopes = scopes.reset_index().merge(alls[["topic", "family", "n_image_contests"]], on="topic")
    scopes = scopes[scopes.n_image_contests > 0]
    lag_mean = lags.groupby(["family", "lag_weeks"]).rho.mean().unstack("lag_weeks").reset_index()
    lag_mean.columns = [str(c) for c in lag_mean.columns]
    failed = arts[arts.status != "ok"]
    no_views = alls[~alls.has_views]
    untestable = alls[alls.has_views & ~alls.testable]
    sig = lambda f: int((f.p_shift < 0.05).sum()), lambda f: int((f.p_shift_holm < 0.05).sum())  # noqa: E731
    lines = [
        "# Q1 (RQ6): do captions follow the news? (Chapter 3 extension)",
        "",
        "**Question.** Is a topic's caption share higher in contests whose submission window had more "
        "Wikipedia attention to the topic?",
        "",
        "**Command** (repo root): `/Users/zhiqian/miniconda3/envs/ada/bin/python -m src.scripts.ch3x_q1_news "
        "--download` (once, needs internet; cached) then `... -m src.scripts.ch3x_q1_news` "
        f"(`--quick` for a smoke run). Runtime of the analysis: {meta['runtime_min']:.1f} min "
        f"(offline once cached). Seed {meta['seed']}.",
        "",
        "## Design as implemented",
        "",
        f"- Contests: {meta['n_contests']} usable contests ({meta['n_rows']:,} caption rows). Date quality: "
        + ", ".join(f"{k} {v}" for k, v in meta["dates"].items())
        + ". All of them are usable dates for RQ6 (no interpolated/approximate dates remain), so the "
        "primary-dates restriction removes nothing.",
        "- Analysis range per topic: `active` ranges ± 8 weeks, merged, clipped to the pageview period "
        "2016-01-01..2024-06-30 (topics active 2016–2024, i.e. persistent topics and controls, use the whole "
        "archive). A contest is in range when its whole submission window (Monday `sub_start` .. Sunday "
        "`submission_end`) is inside one range segment.",
        "- Share = captions of the contest matching the topic at any date (`tags_default.pkl`) / all "
        "captions of the contest. Testable: ≥ 20 matching captions and ≥ 3 contests with a match, in range.",
        "- Attention = mean daily user views in the window, summed over the topic's `wiki` articles, each "
        "with its redirects (W2 `daily_views.csv` when the article is there, otherwise fetched with "
        "`ch3x_trends.views_exact`, case-safe cache). Table: `topic_articles.csv`; daily series per topic: "
        "`topic_daily_views.csv`.",
        f"- Primary p: one-sided rotation test over every circular shift of the topic's daily series "
        f"restricted to its range (range days concatenated; p floor 1/range days). Second null: "
        f"{meta['n_surrogates']} IAAFT surrogates of the same series (p floor 1/{meta['n_surrogates'] + 1}). "
        "Holm within each family (topical confirmatory, topical exploratory, controls) and scope.",
        "- Pooled family test: mean ρ over the family under one common circular offset k applied to all "
        "topics (k = 1..3103; a topic with a shorter range is rotated by k mod its length).",
        f"- Mismatch placebo: each topic's share vs every other topic's attention; for the headline set, the "
        f"matched mean ρ against {meta['reps']} random derangements (each topic gets another member's views).",
        f"- Event study: peaks = the 3 highest Monday–Sunday weeks of mean daily views inside the topic's "
        f"range, chosen greedily at least 8 weeks apart. Relative share = share / topic's mean share in range. "
        f"Per peak: mean relative share of the contests whose window is 0..3 weeks after the peak week minus "
        f"the one 1..4 weeks before. Null: {meta['reps']} draws of random peak weeks (same greedy rule on "
        "random scores).",
        "- Scopes: `all` (primary; every contest in range) and `free` (contests where the topic is an "
        "image pair, `image_topics_ext_v1.csv` suggested = yes, dropped). Image pairs: attention percentile "
        "of their window among the topic's contests.",
        "",
        "## Headline: pooled family test (confirmatory topical set)",
        "",
        md(pooled.drop(columns="members")),
        "",
        f"Headline members ({int(head.topics)}): {head.members}.",
        "",
        "## Per-topic results (scope `all`, testable topics)",
        "",
        f"Testable: {len(fam['topical confirmatory'])} confirmatory topical, {len(fam['topical exploratory'])} "
        f"exploratory topical, {len(fam['control'])} controls. p_shift < 0.05 / Holm < 0.05: confirmatory "
        f"{sig[0](fam['topical confirmatory'])}/{sig[1](fam['topical confirmatory'])}, exploratory "
        f"{sig[0](fam['topical exploratory'])}/{sig[1](fam['topical exploratory'])}, controls "
        f"{sig[0](fam['control'])}/{sig[1](fam['control'])}. Positive ρ: confirmatory "
        f"{int((fam['topical confirmatory'].rho > 0).sum())}/{len(fam['topical confirmatory'])}, exploratory "
        f"{int((fam['topical exploratory'].rho > 0).sum())}/{len(fam['topical exploratory'])}, controls "
        f"{int((fam['control'].rho > 0).sum())}/{len(fam['control'])}.",
        "",
        "### Confirmatory topical",
        "",
        md(fam["topical confirmatory"].sort_values("rho", ascending=False)[cols]),
        "",
        "### Exploratory topical (never in the headline)",
        "",
        md(fam["topical exploratory"].sort_values("rho", ascending=False)[cols]),
        "",
        "### Controls (reference; should not track news)",
        "",
        md(fam["control"].sort_values("rho", ascending=False)[cols]),
        "",
        "### Not testable",
        "",
        md(untestable[["topic", "set", "kind", "source", "n_contests", "n_captions", "n_contests_matched", "rho"]]),
        "",
        "## Lag profile (mean ρ over testable topics; views k weeks after the window)",
        "",
        md(lag_mean),
        "",
        "## Mismatch placebo",
        "",
        md(der),
        "",
        f"All mismatched pairs (testable share topics × other topics' views): n = {int((mm.share_topic != mm.views_topic).sum())}, "
        f"median ρ = {mm[mm.share_topic != mm.views_topic].rho.median():.3f}, 95th percentile = "
        f"{mm[mm.share_topic != mm.views_topic].rho.quantile(0.95):.3f}.",
        "",
        "## Event study around attention peaks",
        "",
        md(ev),
        "",
        "Per-peak rows: `event_peaks.csv`; event-time curve: `event_curve.csv`.",
        "",
        "## Free vs image",
        "",
        "ρ with and without the image-pair contests (topics with ≥ 1 image pair in range, testable):",
        "",
        md(scopes),
        "",
        "Attention percentile of the image-pair contests among the topic's contests (0.5 = typical week):",
        "",
        md(img),
        "",
        f"({len(img_s)} image pairs in range; rows in `image_pairs_attention.csv`.)",
        "",
        "## Articles",
        "",
        f"{arts.wiki_title.nunique()} lexicon titles: {int((arts.source == 'W2 daily_views.csv').sum())} rows from W2, "
        f"{int((arts.source == 'fetched').sum())} fetched. Not obtained (or partially): "
        + (", ".join(f"{a.topic}/{a.wiki_title} ({a.status})" for a in failed.itertuples()) or "none") + ". "
        f"Topics without any views: {', '.join(no_views.topic) or 'none'}.",
        "",
    ]
    path = os.path.join(out_dir, "summary.md")
    kept = ""
    if os.path.exists(path):   # the hand-written reading after the marker survives a rerun
        old = open(path).read()
        kept = old[old.index(MARKER):] if MARKER in old else ""
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n" + (kept or MARKER + "\n"))


md = q1.md_table
MARKER = "<!-- reading: written by hand after the run; kept when the tables above are regenerated -->"


def run(quick=False):
    began = time.monotonic()
    n_surr, reps = (19, 49) if quick else (N_SURROGATES, N_REPS)
    out_dir = os.path.join(q1.OUT, "quick") if quick else q1.OUT
    os.makedirs(out_dir, exist_ok=True)
    d = load_inputs()
    log(f"inputs loaded: {len(d['windows'])} contests, {d['n_rows']} captions, {d['daily'].shape[1]} topic series")
    table, keeps, ranged = topic_tests(d, n_surr, SEED)
    pooled = pooled_tests(d, table, keeps, ranged)
    lags = lag_table(d, table, keeps)
    mm_long, mm_topic, mm_der = mismatch(d, table, keeps, reps, SEED)
    peaks, events, curve = event_study(d, table, keeps, ranged, reps, SEED)
    img_rows, img_summ = image_check(d, table, keeps)
    table = table.merge(mm_topic.drop(columns="rho"), on="topic", how="left")
    table.loc[table.scope != "all", ["mismatch_median", "mismatch_q95", "mismatch_ge_obs"]] = np.nan
    runtime = (time.monotonic() - began) / 60
    files = dict(topic_articles=d["articles"], topic_tests=table, pooled=pooled, lag_profile=lags,
                 mismatch_pairs=mm_long, mismatch_derangement=mm_der, event_peaks=peaks,
                 event_study=events, event_curve=curve, image_pairs_attention=img_rows,
                 image_pairs_summary=img_summ)
    for name, frame in files.items():
        frame.to_csv(os.path.join(out_dir, f"{name}.csv"), index=False)
    d["daily"].to_csv(os.path.join(out_dir, "topic_daily_views.csv"), index_label="date")
    meta = dict(runtime_min=runtime, n_surrogates=n_surr, reps=reps, seed=SEED, quick=quick,
                n_contests=len(d["windows"]), n_rows=d["n_rows"], dates=d["dates"].to_dict())
    with open(os.path.join(out_dir, "run_meta.json"), "w") as f:
        json.dump(meta, f, indent=1, default=str)
    log(f"done in {runtime:.1f} min -> {out_dir}")
    figures(out_dir)
    report(out_dir)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--report", action="store_true", help="only redo figures and summary.md from the CSVs")
    args = parser.parse_args()
    if args.report:
        out_dir = os.path.join(q1.OUT, "quick") if args.quick else q1.OUT
        figures(out_dir)
        report(out_dir)
        return
    if args.download:
        download()
        return
    run(args.quick)


if __name__ == "__main__":
    main()
