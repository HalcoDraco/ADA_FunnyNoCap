"""Revision pinning of the Wikipedia Current events pages (offline: the API is faked)."""

import hashlib
import json
import os
import sys
from pathlib import Path

import pandas as pd
import pytest
import requests

from src.data import wikipedia as wiki
from src.scripts import wikipedia_revisions as cli

ROOT = Path(__file__).resolve().parents[1]
REAL_CSV = ROOT / wiki.REVISIONS
REAL_CACHE = ROOT / wiki.CACHE / "current_events"


@pytest.fixture(autouse=True)
def offline(tmp_path, monkeypatch):
    """No network, no waiting, and a cache folder of our own."""
    def no_network(*args, **kwargs):
        raise AssertionError(f"network request attempted: {args} {kwargs}")

    monkeypatch.setattr(requests, "get", no_network)
    monkeypatch.setattr(requests.Session, "request", no_network)
    monkeypatch.setattr(wiki.time, "sleep", lambda s: None)
    monkeypatch.setattr(wiki, "PAUSE", 0)
    monkeypatch.setattr(wiki, "CACHE", str(tmp_path / "wikipedia"))


def sha(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def write_cache(day, text):
    path = Path(wiki._portal_path(day))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(text))


class FakeAPI:
    """MediaWiki API (formatversion=2) for a few pages with a revision history each.

    ``history`` maps a title to a list of (revid, ISO timestamp, text), oldest first.
    """

    def __init__(self, history):
        self.history = history
        self.calls = []

    def _page(self, title, revs, content):
        if title not in self.history:
            return {"title": title, "missing": True}
        page = {"title": title, "pageid": 1000 + sorted(self.history).index(title), "ns": 100}
        if revs:
            revid, ts, text = revs[-1]
            prev = [r for r in self.history[title] if r[0] < revid]
            rev = {"revid": revid, "parentid": prev[-1][0] if prev else 0, "timestamp": ts,
                   "sha1": sha(text), "size": len(text.encode("utf-8"))}
            if content:
                rev["slots"] = {"main": {"contentmodel": "wikitext", "content": text}}
            page["revisions"] = [rev]
        return page

    def __call__(self, url, params=None, tries=6):
        assert url == wiki.API
        self.calls.append(dict(params))
        titles = params["titles"].split("|")
        pages = []
        for t in titles:
            revs = self.history.get(t, [])
            if "rvstart" in params:
                start = pd.Timestamp(params["rvstart"])
                revs = [r for r in revs if pd.Timestamp(r[1]) <= start]
            pages.append(self._page(t, revs, "content" in params["rvprop"]))
        return {"batchcomplete": True, "query": {"pages": pages}}


DAYS = pd.date_range("2019-01-01", "2019-01-03")
TITLES = [wiki.portal_title(d) for d in DAYS]
OLD = "* [[Foo]] happens.\n"
NEW = "* [[Foo]] happens.\n* [[Bar]] too — café.\n"
HISTORY = {
    TITLES[0]: [(10, "2019-01-02T00:00:00Z", OLD), (20, "2020-06-01T12:00:00Z", NEW)],
    TITLES[1]: [(11, "2019-01-03T00:00:00Z", "* Day two.\n")],
    TITLES[2]: [(12, "2019-01-04T00:00:00Z", "* Day three.\n")],
}


# --- content_sha1 ----------------------------------------------------------------------------

def test_content_sha1_matches_hashlib():
    for text in ["", "abc", "line\n", OLD]:
        assert wiki.content_sha1(text) == hashlib.sha1(text.encode("utf-8")).hexdigest()


def test_content_sha1_non_ascii_hashes_utf8_bytes():
    text = "Zürich — 東京 ✓"
    assert wiki.content_sha1(text) == hashlib.sha1(text.encode("utf-8")).hexdigest()
    assert wiki.content_sha1(text) != hashlib.sha1(text.encode("latin-1", "replace")).hexdigest()


def test_content_sha1_none():
    assert wiki.content_sha1(None) is None


# --- revision_at -----------------------------------------------------------------------------

def test_revision_at_params_and_parse(monkeypatch):
    api = FakeAPI(HISTORY)
    monkeypatch.setattr(wiki, "_get", api)

    meta = wiki.revision_at(TITLES[0], pd.Timestamp("2020-01-01 10:30", tz="Europe/Zurich"))

    (params,) = api.calls
    assert params["rvstart"] == "2020-01-01T09:30:00Z"
    assert params["rvdir"] == "older" and params["rvlimit"] == 1
    assert {"ids", "timestamp", "sha1"} <= set(params["rvprop"].split("|"))
    assert "content" not in params["rvprop"]
    assert params["formatversion"] == 2 and params["titles"] == TITLES[0]
    assert meta == dict(title=TITLES[0], pageid=1000, revid=10, parentid=0,
                        timestamp="2019-01-02T00:00:00Z", sha1=sha(OLD), size=len(OLD.encode()))


def test_revision_at_latest_before_when(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI(HISTORY))
    meta = wiki.revision_at(TITLES[0], "2026-11-05T15:28:50Z")
    assert meta["revid"] == 20 and meta["parentid"] == 10 and meta["sha1"] == sha(NEW)
    assert meta["size"] == len(NEW.encode("utf-8")) > len(NEW)


def test_revision_at_naive_is_utc(monkeypatch):
    api = FakeAPI(HISTORY)
    monkeypatch.setattr(wiki, "_get", api)
    wiki.revision_at(TITLES[0], "2020-06-01 12:00:00")
    wiki.revision_at(TITLES[0], pd.Timestamp("2020-06-01 11:59:59").to_pydatetime())
    assert [c["rvstart"] for c in api.calls] == ["2020-06-01T12:00:00Z", "2020-06-01T11:59:59Z"]


def test_revision_at_missing_page(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI(HISTORY))
    assert wiki.revision_at("Portal:Current events/1900 January 1", "2020-01-01") is None


def test_revision_at_no_revision_before_when(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI(HISTORY))
    assert wiki.revision_at(TITLES[0], "2018-12-31") is None


def test_revision_at_none_answer(monkeypatch):
    """``_get`` returns None on a 404; that is "no revision", not a crash."""
    monkeypatch.setattr(wiki, "_get", lambda url, params=None: None)
    assert wiki.revision_at(TITLES[0], "2020-01-01") is None


# --- _get (retry logic, fake responses) -----------------------------------------------------

class FakeResponse:
    def __init__(self, status, payload=None):
        self.status_code, self.payload = status, payload

    def json(self):
        return self.payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))


def test_get_retries_429_then_succeeds(monkeypatch):
    answers = iter([FakeResponse(429), FakeResponse(503), FakeResponse(200, {"ok": 1})])
    monkeypatch.setattr(requests, "get", lambda *a, **k: next(answers))
    assert wiki._get(wiki.API, {}) == {"ok": 1}


def test_get_404_is_none_and_persistent_429_raises(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **k: FakeResponse(404))
    assert wiki._get(wiki.API, {}) is None
    monkeypatch.setattr(requests, "get", lambda *a, **k: FakeResponse(429))
    with pytest.raises(requests.HTTPError):
        wiki._get(wiki.API, {}, tries=2)


# --- current_events_revisions ----------------------------------------------------------------

def test_current_events_revisions_matches_and_mismatches(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI(HISTORY))
    write_cache(DAYS[0], NEW)                 # equals the latest revision at as_of
    write_cache(DAYS[1], "* Edited later.\n")  # differs from the revision
    # DAYS[2] is not cached

    df = wiki.current_events_revisions(DAYS[0], DAYS[-1], as_of="2026-11-05T15:28:50Z")

    assert list(df.columns) == wiki.REVISION_COLUMNS
    assert list(df["day"]) == list(DAYS)
    assert list(df["title"]) == TITLES
    assert list(df["revid"]) == [20, 11, 12]
    assert list(df["matches_cache"]) == [True, False, False]
    assert df.loc[0, "cache_sha1"] == df.loc[0, "sha1"] == sha(NEW)
    assert df.loc[1, "cache_sha1"] == sha("* Edited later.\n") != df.loc[1, "sha1"]
    assert pd.isna(df.loc[2, "cache_sha1"]) and df.loc[2, "sha1"] == sha("* Day three.\n")
    assert (df["fetched_at"] == pd.Timestamp("2026-11-05T15:28:50Z")).all()
    assert str(df["fetched_at"].dt.tz) == "UTC" and str(df["timestamp"].dt.tz) == "UTC"
    assert (df["timestamp"] <= df["fetched_at"]).all()
    assert df["revid"].dtype == "Int64" and df["matches_cache"].dtype == bool


def test_current_events_revisions_as_of_selects_older_revision(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI(HISTORY))
    write_cache(DAYS[0], OLD)
    df = wiki.current_events_revisions(DAYS[0], DAYS[0], as_of="2019-06-01")
    assert df.loc[0, "revid"] == 10 and bool(df.loc[0, "matches_cache"])
    assert df.loc[0, "fetched_at"] == pd.Timestamp("2019-06-01", tz="UTC")


def test_current_events_revisions_fetched_at_from_sidecar_then_mtime(monkeypatch):
    api = FakeAPI(HISTORY)
    monkeypatch.setattr(wiki, "_get", api)
    write_cache(DAYS[0], OLD)
    write_cache(DAYS[1], "* Day two.\n")
    sidecar = Path(wiki._revision_path(DAYS[0]))
    sidecar.parent.mkdir(parents=True)
    sidecar.write_text(json.dumps({"fetched_at": "2019-06-01T00:00:00+00:00"}))
    mtime = pd.Timestamp("2021-03-04T05:06:07Z")
    os.utime(wiki._portal_path(DAYS[1]), (mtime.timestamp(), mtime.timestamp()))

    df = wiki.current_events_revisions(DAYS[0], DAYS[1])

    assert list(df["fetched_at"]) == [pd.Timestamp("2019-06-01", tz="UTC"), mtime]
    assert [c["rvstart"] for c in api.calls] == ["2019-06-01T00:00:00Z", "2021-03-04T05:06:07Z"]
    assert list(df["matches_cache"]) == [True, True]


def test_current_events_revisions_missing_page(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI({}))
    df = wiki.current_events_revisions(DAYS[0], DAYS[0], as_of="2020-01-01")
    assert list(df.columns) == wiki.REVISION_COLUMNS and len(df) == 1
    assert df.loc[0, "title"] == TITLES[0]
    assert df[["pageid", "revid", "parentid", "timestamp", "sha1"]].isna().all(axis=None)
    assert not df.loc[0, "matches_cache"]


# --- CSV round trip --------------------------------------------------------------------------

def check_loaded(df):
    assert list(df.columns) == wiki.REVISION_COLUMNS
    for c in ["pageid", "revid", "parentid"]:
        assert df[c].dtype == "Int64"
    assert df["matches_cache"].dtype == "boolean"
    for c in ["timestamp", "fetched_at"]:
        assert str(df[c].dt.tz) == "UTC"
    assert pd.api.types.is_datetime64_any_dtype(df["day"])


def test_cli_output_round_trips(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(wiki, "_get", FakeAPI(HISTORY))
    write_cache(DAYS[0], NEW)
    write_cache(DAYS[1], "* Edited later.\n")
    out = tmp_path / "lexicon" / "revisions.csv"
    monkeypatch.setattr(sys, "argv", ["wikipedia_revisions", "--start", str(DAYS[0].date()),
                                      "--end", str(DAYS[-1].date()),
                                      "--as-of", "2026-11-05T15:28:50Z", "--out", str(out)])
    cli.main()

    printed = capsys.readouterr().out
    assert "3 days" in printed and "matching the cache: 1" in printed and "2 mismatches" in printed
    raw = pd.read_csv(out, dtype=str)
    assert raw.loc[0, "day"] == "2019-01-01"
    assert raw.loc[0, "timestamp"] == "2020-06-01T12:00:00Z"
    assert raw.loc[0, "fetched_at"] == "2026-11-05T15:28:50Z"

    loaded = wiki.load_revisions(str(out))
    check_loaded(loaded)
    expected = wiki.current_events_revisions(DAYS[0], DAYS[-1], as_of="2026-11-05T15:28:50Z")
    pd.testing.assert_frame_equal(loaded, expected, check_dtype=False)
    assert list(loaded["matches_cache"]) == [True, False, False]
    assert loaded["cache_sha1"].isna().tolist() == [False, False, True]


def test_to_csv_round_trips_with_missing_revision(tmp_path, monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI({TITLES[0]: HISTORY[TITLES[0]]}))
    write_cache(DAYS[0], OLD)
    df = wiki.current_events_revisions(DAYS[0], DAYS[1], as_of="2019-06-01")
    path = tmp_path / "rev.csv"
    df.to_csv(path, index=False)

    loaded = wiki.load_revisions(str(path))
    check_loaded(loaded)
    assert loaded["revid"].tolist()[0] == 10 and pd.isna(loaded["revid"].tolist()[1])
    assert loaded["matches_cache"].tolist() == [True, False]
    assert loaded.loc[0, "timestamp"] == pd.Timestamp("2019-01-02", tz="UTC")


# --- future downloads: sidecar metadata ------------------------------------------------------

def test_fetch_current_events_writes_cache_and_sidecar(monkeypatch):
    api = FakeAPI(HISTORY)
    monkeypatch.setattr(wiki, "_get", api)
    monkeypatch.setattr(wiki, "_now", lambda: pd.Timestamp("2026-12-01T08:00:00Z"))

    wiki.fetch_current_events(DAYS[0], DAYS[-1])

    assert len(api.calls) == 1 and api.calls[0]["titles"] == "|".join(TITLES)
    assert "content" in api.calls[0]["rvprop"] and "sha1" in api.calls[0]["rvprop"]
    for d, title in zip(DAYS, TITLES):
        text = HISTORY[title][-1][2]
        assert json.loads(Path(wiki._portal_path(d)).read_text()) == text  # plain JSON string
        meta = json.loads(Path(wiki._revision_path(d)).read_text())
        assert meta["title"] == title and meta["revid"] == HISTORY[title][-1][0]
        assert meta["sha1"] == wiki.content_sha1(text)
        assert pd.Timestamp(meta["fetched_at"]) == pd.Timestamp("2026-12-01T08:00:00Z")
    # sidecars live in their own folder, the page-cache folder only holds pages
    assert sorted(os.listdir(Path(wiki.CACHE) / "current_events")) == [f"{d.date()}.json" for d in DAYS]

    items = wiki.current_events(DAYS[0])
    assert [i["text"] for i in items] == ["Foo happens.", "Bar too — café."]
    assert items[1]["links"] == ["Bar"]
    assert len(api.calls) == 1  # served from the cache

    # a later revision table pins the downloaded text via the sidecar's fetched_at
    df = wiki.current_events_revisions(DAYS[0], DAYS[-1])
    assert df["matches_cache"].all()
    assert (df["fetched_at"] == pd.Timestamp("2026-12-01T08:00:00Z")).all()


def test_fetch_current_events_missing_page_has_no_sidecar(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI({TITLES[0]: HISTORY[TITLES[0]]}))
    wiki.fetch_current_events(DAYS[0], DAYS[1])
    assert Path(wiki._revision_path(DAYS[0])).is_file()
    assert json.loads(Path(wiki._portal_path(DAYS[1])).read_text()) is None
    assert not Path(wiki._revision_path(DAYS[1])).exists()
    assert wiki.current_events(DAYS[1]) == []


def test_current_events_single_day_writes_sidecar(monkeypatch):
    monkeypatch.setattr(wiki, "_get", FakeAPI(HISTORY))
    items = wiki.current_events(DAYS[1])
    assert [i["text"] for i in items] == ["Day two."]
    assert json.loads(Path(wiki._revision_path(DAYS[1])).read_text())["revid"] == 11


def test_fetch_current_events_skips_cached_days(monkeypatch):
    api = FakeAPI(HISTORY)
    monkeypatch.setattr(wiki, "_get", api)
    for d in DAYS:
        write_cache(d, "cached")
    wiki.fetch_current_events(DAYS[0], DAYS[-1])
    assert api.calls == []
    assert not (Path(wiki.CACHE) / "current_events_rev").exists()


# --- the committed table ---------------------------------------------------------------------

@pytest.fixture
def real_revisions():
    if not REAL_CSV.is_file():
        pytest.skip(f"{REAL_CSV} not present")
    return wiki.load_revisions(str(REAL_CSV))


def test_real_revision_table(real_revisions):
    df = real_revisions
    check_loaded(df)
    assert len(df) == 212
    assert df["day"].is_unique
    assert list(df["day"]) == list(pd.date_range("2018-10-01", "2019-04-30"))
    assert list(df["title"]) == [wiki.portal_title(d) for d in df["day"]]
    assert df["revid"].notna().all() and df["pageid"].notna().all()
    assert (df["revid"] > 0).all()
    assert df["matches_cache"].all()
    assert (df["timestamp"] <= df["fetched_at"]).all()
    assert (df["sha1"] == df["cache_sha1"]).all()
    assert df["sha1"].str.fullmatch(r"[0-9a-f]{40}").all()


def test_real_cache_matches_table(real_revisions):
    if not REAL_CACHE.is_dir():
        pytest.skip(f"{REAL_CACHE} not present")
    for r in real_revisions.itertuples():
        path = REAL_CACHE / f"{r.day.date()}.json"
        assert path.is_file(), path
        assert wiki.content_sha1(json.loads(path.read_text())) == r.sha1, r.day.date()
