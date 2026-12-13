"""Weekly news tables of the Chapter 3 extension (src/models/ch3x_news.py), synthetic data only."""

import json

import pandas as pd
import pytest

from src.data import wikipedia as wiki
from src.models import ch3x_news as news

PAGE = """{{Current events|year=2019|month=01|day=5|content=
<!-- All news items below this line -->
;Armed conflicts and attacks
*[[Syrian Civil War]]
**Airstrikes hit [[Aleppo]] and [[Aleppo|the city]]. [http://example.org (BBC)]
;Politics and elections
* [[Donald Trump]] meets [[File:x.jpg]] [[Portal:Current events|portal]] [[brexit]].
[[Stray link]] outside a bullet
}}"""


def _items(days_links):
    """Synthetic item table: {day: [[links of item 1], [links of item 2], ...]}."""
    rows = [dict(day=pd.Timestamp(d), category=None, topic=None, depth=1, text="", links=links)
            for d, items in days_links.items() for links in items]
    return pd.DataFrame(rows)


def _contests():
    return pd.DataFrame(dict(
        cartoon=[600, 601, 602], epoch=["P1", "P1", "P2"], date_quality=["exact"] * 3,
        sub_start=pd.to_datetime(["2019-01-01", "2019-01-08", "2019-01-15"]),
        submission_end=pd.to_datetime(["2019-01-07", "2019-01-14", "2019-01-21"])))


def test_page_stats_and_parser_on_a_portal_page():
    s = news.page_stats(pd.Timestamp("2019-01-05"), PAGE)
    assert s["exists"] and s["items"] == 3
    assert s["links"] == 1 + 2 + 4 and s["links_outside_bullets"] == 1
    missing = news.page_stats(pd.Timestamp("2019-01-06"), None)
    assert missing["cached"] and not missing["exists"]
    assert not news.page_stats(pd.Timestamp("2019-01-07"), False)["cached"]


def test_daily_links_counts_items_drops_non_articles_and_duplicates():
    items = pd.DataFrame(
        [dict(day=pd.Timestamp("2019-01-05"), **it) for it in wiki.parse_current_events(PAGE)])
    daily = news.daily_links(items, resolved={"Brexit": "Brexit_(UK)"})
    counts = dict(zip(daily["article"], daily["count"]))
    assert counts == {"Aleppo": 1, "Syrian_Civil_War": 1, "Donald_Trump": 1, "Brexit": 1}
    assert daily.set_index("article").loc["Brexit", "resolved"] == "Brexit_(UK)"
    assert daily.set_index("article").loc["Aleppo", "resolved"] == "Aleppo"
    assert list(daily.columns) == ["day", "article", "resolved", "count"]


def test_weekly_news_uses_inclusive_windows_and_merges_resolved_titles():
    items = _items({"2019-01-01": [["A", "B"], ["A"]], "2019-01-07": [["A_old"]],
                    "2019-01-08": [["B"]], "2019-01-30": [["C"]]})
    daily = news.daily_links(items, resolved={"A_old": "A"})
    weekly = news.weekly_news(daily, _contests())
    w600 = weekly[weekly["cartoon"] == 600].set_index("article")
    assert w600.loc["A", "mentions"] == 3 and w600.loc["A", "days"] == 2
    assert w600.loc["A", "rank"] == 1 and w600.loc["B", "mentions"] == 1
    assert set(weekly.loc[weekly["cartoon"] == 601, "article"]) == {"B"}
    assert 602 not in set(weekly["cartoon"])  # no news in its window
    assert "C" not in set(weekly["article"])


def test_epoch_top_news_ranks_by_days_and_keeps_first_last_day():
    items = _items({"2019-01-01": [["A"], ["A"], ["A"]], "2019-01-03": [["B"]],
                    "2019-01-10": [["B"]], "2019-01-16": [["C"]], "2019-01-20": [["C"]]})
    top = news.epoch_top_news(news.daily_links(items), _contests(), n=1)
    assert list(top["epoch"]) == ["P1", "P2"]
    p1 = top.iloc[0]
    assert p1["article"] == "B" and p1["days"] == 2 and p1["mentions"] == 2  # days beat mentions
    assert p1["first_day"] == pd.Timestamp("2019-01-03") and p1["last_day"] == pd.Timestamp("2019-01-10")
    assert p1["start"] == pd.Timestamp("2019-01-01") and p1["end"] == pd.Timestamp("2019-01-14")
    assert top.iloc[1]["article"] == "C"


def test_apply_redirects_follows_normalisation_and_chains():
    query = {"normalized": [{"from": "brexit", "to": "Brexit"}],
             "redirects": [{"from": "Brexit", "to": "Brexit (UK)"},
                           {"from": "Brexit (UK)", "to": "Brexit withdrawal"},
                           {"from": "Loop", "to": "Loop"}]}
    out = news.apply_redirects(["brexit", "Plain_title", "Loop"], query)
    assert out == {"brexit": "Brexit_withdrawal", "Plain_title": "Plain_title", "Loop": "Loop"}


def test_resolve_titles_uses_the_cache_without_network(tmp_path, monkeypatch):
    cache = tmp_path / "resolved.json"
    cache.write_text(json.dumps({"A": "A_new"}))
    monkeypatch.setattr(wiki, "_get", lambda *a, **k: pytest.fail("network call"))
    assert news.resolve_titles(["A"], cache=str(cache)) == {"A": "A_new"}


def test_portal_items_reads_the_cache_offline(tmp_path, monkeypatch):
    monkeypatch.setattr(wiki, "CACHE", str(tmp_path))
    folder = tmp_path / "current_events"
    folder.mkdir()
    (folder / "2019-01-05.json").write_text(json.dumps(PAGE))
    (folder / "2019-01-06.json").write_text("null")
    items, coverage = news.portal_items("2019-01-05", "2019-01-07")
    assert len(items) == 3 and set(items["day"]) == {pd.Timestamp("2019-01-05")}
    s = news.coverage_summary(coverage)
    assert (s["days"], s["pages"], s["no_page"], s["not_cached"]) == (3, 1, 1, 1)


def test_summary_markdown_lists_epochs():
    items = _items({"2019-01-02": [["A"]], "2019-01-16": [["C"]]})
    daily = news.daily_links(items)
    top = news.epoch_top_news(daily, _contests())
    weekly = news.weekly_news(daily, _contests())
    coverage = pd.DataFrame([news.page_stats(pd.Timestamp("2019-01-02"), "* [[A]]")])
    md = news.summary_markdown(coverage, daily, weekly, top)
    assert "**P1**" in md and "**P2**" in md and "A (1 d)" in md


def test_distinctive_top_drops_articles_shared_by_epochs():
    items = _items({"2019-01-02": [["A"], ["Common"]], "2019-01-16": [["C"], ["Common"]]})
    top = news.epoch_top_news(news.daily_links(items), _contests())
    assert set(news.distinctive_top(top)["article"]) == {"A", "C"}
    assert len(news.distinctive_top(top, max_epochs=2)) == len(top)
