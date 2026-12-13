"""Tests of the Chapter 3 extension trend tables on synthetic top-1000 data (no network)."""

import numpy as np
import pandas as pd
import pytest

from src.models import ch3x_trends as tr


def _top(days, rows):
    """Long top table from {article: views per day (None = not listed)} plus a filler page."""
    out = []
    for i, d in enumerate(days):
        for art, series in rows.items():
            v = series[i]
            if v is not None:
                out.append(dict(day=d, article=art, views=v))
    df = pd.DataFrame(out)
    df["rank"] = df.groupby("day")["views"].rank(ascending=False, method="first").astype(int)
    return df


@pytest.fixture
def days():
    return pd.date_range("2020-01-06", periods=28)  # four Monday-Sunday weeks


def test_daily_cutoff_and_window_top(days):
    top = _top(days, {"A": [10] * 28, "B": [5] * 14 + [None] * 14, "C": [1] * 28})
    cut = tr.daily_cutoff(top)
    assert (cut == 1).all()
    windows = pd.DataFrame({"cartoon": [1, 2], "epoch": ["P0", "P1"],
                            "sub_start": [days[0], days[14]], "submission_end": [days[6], days[20]]})
    wt = tr.window_top(top, windows, n=2)
    first = wt[wt.cartoon == 1]
    assert list(first.article) == ["A", "B"] and list(first["rank"]) == [1, 2]
    assert first.views.tolist() == [70, 35] and (first.days_listed == 7).all()
    second = wt[wt.cartoon == 2]
    assert list(second.article) == ["A", "C"] and second.epoch.iloc[0] == "P1"


def test_weekly_upper_bound_fills_missing_days(days):
    top = _top(days, {"A": [100] * 3 + [None] * 25, "F": [2] * 28})
    weekly = tr.weekly_top(top, tr.daily_cutoff(top))
    a = weekly[weekly.article == "A"].iloc[0]
    assert a.views == 300 and a.days_listed == 3
    assert a.views_upper == 300 + 4 * 2          # 4 unlisted days at the cutoff of 2
    assert (weekly.week_days == 7).all()


def test_spikes_ratio_is_lower_bound_and_ignores_flat(days):
    burst = [None] * 14 + [60] * 7 + [None] * 7  # one listed week, otherwise unlisted
    top = _top(days, {"burst": burst, "flat": [20] * 28, "F": [2] * 28})
    cut = tr.daily_cutoff(top)
    sp = tr.spikes(tr.weekly_top(top, cut), cut, ratio=5)
    assert list(sp.article) == ["burst"]
    row = sp.iloc[0]
    assert row.median_week == 14                 # unlisted weeks counted at 7 x cutoff
    assert row.ratio == pytest.approx(420 / 14)
    assert row.week_start == days[14]


def test_epoch_of_weeks_nearest_contest(days):
    contests = pd.DataFrame({"submission_end": pd.to_datetime(["2020-01-12", "2020-02-02"]),
                             "epoch": ["P0", "P1"]})
    weeks = pd.PeriodIndex(sorted(tr.week_of(days).unique()))
    ep = tr.epoch_of_weeks(weeks, contests)
    assert ep.tolist() == ["P0", "P0", "P1", "P1"]


def test_epoch_trends_flags_evergreen(days):
    top = _top(days, {"Ever": [200] * 28, "News": [None] * 7 + [400] * 7 + [None] * 14,
                      "Small": [5] * 28, "F": [1] * 28})
    cut = tr.daily_cutoff(top)
    weekly = tr.weekly_top(top, cut)
    weeks = pd.PeriodIndex(sorted(weekly.week.unique()))
    week_epoch = pd.Series(["P0"] * len(weeks), index=weeks)
    stats = tr.epoch_stats(weekly, week_epoch, top_n=1)
    et = tr.epoch_trends(stats, n=1)
    kept = et[et.trend_rank.notna()]
    assert kept.article.tolist() == ["News"] and not kept.evergreen.iloc[0]
    ever = et[et.article == "Ever"].iloc[0]
    assert ever.evergreen and pd.isna(ever.trend_rank) and ever.top_share == 0.75
    assert ever.top_share_all == 0.75 and not ever.non_news
    assert set(tr.epoch_candidates(stats, 1).article) == {"News", "Ever"}
    # a bot suspect is excluded like an evergreen page and the next article moves up
    flags = pd.DataFrame({"epoch": ["P0"], "article": ["News"], "desktop_share": [0.97], "bot_suspect": [True]})
    et2 = tr.epoch_trends(stats, flags, n=1)
    assert et2.loc[et2.trend_rank == 1, "article"].tolist() == ["Small"]
    assert et2.set_index("article").loc["News", "bot_suspect"]


def test_desktop_shares_by_epoch():
    months = pd.period_range("2020-01", "2020-04", freq="M")
    me = pd.Series(["P0", "P0", "P1", "P1"], index=months)
    share = tr.desktop_shares(pd.Series([10, 10, 100, 0], index=months),
                              pd.Series([9, 9, 30, 0], index=months), me)
    assert share["P0"] == pytest.approx(0.9) and share["P1"] == pytest.approx(0.3)


def test_month_epoch_majority():
    weeks = pd.period_range("2020-01-06", periods=6, freq="W-SUN")
    we = pd.Series(["P0", "P0", "P0", "P1", "P1", "P1"], index=weeks)
    me = tr.month_epoch(pd.period_range("2020-01", "2020-02", freq="M"), we)
    assert me.tolist() == ["P0", "P1"]


def test_manifest_hashes(tmp_path):
    p = tmp_path / "x.json"
    p.write_text("[]")
    m = tr.manifest([str(p)], "top=now")
    assert m.bytes.iloc[0] == 2
    assert m.sha256.iloc[0] == "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"


def test_combine_access_sums_and_reranks():
    desk = pd.DataFrame({"article": ["A", "B"], "views": [10, 8], "rank": [1, 2]})
    mob = pd.DataFrame({"article": ["B", "C"], "views": [9, 3], "rank": [1, 2]})
    out = tr.combine_access([desk, mob], n=2)
    assert out.article.tolist() == ["B", "A"] and out.views.tolist() == [17, 10]
    assert out["rank"].tolist() == [1, 2]
    assert tr.combine_access([pd.DataFrame(columns=["article", "views", "rank"])]).empty


def test_pageview_file_args():
    name = "Mexico%E2%80%93United_States_border_wall_2016-01-01_2024-06-30.json"
    assert tr.pageview_file_args(name) == ("Mexico–United_States_border_wall", "2016-01-01", "2024-06-30")


def test_refetch_empty(tmp_path):
    p = tmp_path / "a.json"
    p.write_text("[]")
    calls = []

    def fetch(path):  # second try succeeds
        calls.append(path)
        with open(path, "w") as f:
            f.write("[]" if len(calls) == 1 else "[1]")
    out = tr.refetch_empty([str(p)], fetch, wait=0, log=lambda m: None)
    assert out.recovered.tolist() == [True] and out.tries.tolist() == [2]


def test_non_news_pattern():
    titles = pd.Series(["Deaths_in_2020", "List_of_Marvel_films", "2016_in_film", "Deaths_of_X", "COVID-19_pandemic"])
    assert titles.str.contains(tr.NON_NEWS, regex=True).tolist() == [True, True, True, False, False]


def test_safe_name_and_case_groups():
    assert tr.safe_name("Twitter").lower() != tr.safe_name("TWITTER").lower()
    assert tr.case_groups(["Twitter", "TWITTER", "Bitcoin"]) == {"Twitter", "TWITTER"}


def test_views_exact_rejects_other_case_cache(tmp_path, monkeypatch):
    import json
    import os
    from src.data import wikipedia as wiki
    monkeypatch.setattr(wiki, "CACHE", str(tmp_path))
    os.makedirs(tmp_path / "pageviews")
    item = lambda title, v: {"article": title, "timestamp": "2020010100", "views": v}  # noqa: E731
    # module cache file written by 'TWITTER' (same name as 'Twitter' on a case-insensitive disk)
    (tmp_path / "pageviews" / "Twitter_2020-01-01_2020-01-02.json").write_text(json.dumps([item("TWITTER", 3)]))
    calls = []

    def fake_get(url, params=None):
        calls.append(url)
        return {"items": [item("Twitter", 500)]}
    monkeypatch.setattr(wiki, "_get", fake_get)
    v = tr.views_exact("Twitter", "2020-01-01", "2020-01-02", shared=True)
    assert v.tolist() == [500, 0] and len(calls) == 1
    # an answer naming the title is reused without a request
    (tmp_path / "pageviews" / "Bitcoin_2020-01-01_2020-01-02.json").write_text(json.dumps([item("Bitcoin", 7)]))
    assert tr.views_exact("Bitcoin", "2020-01-01", "2020-01-02").tolist() == [7, 0] and len(calls) == 1
