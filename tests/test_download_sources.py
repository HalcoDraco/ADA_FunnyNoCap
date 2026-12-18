"""Auxiliary downloads start from an empty folder and preserve provenance."""

import json
from pathlib import Path

from src.scripts import download_v3_sources as sources


def test_dates_download_starts_without_manifest(tmp_path, monkeypatch):
    raw = tmp_path / "data/raw"
    calls = []

    def fetch(url, dest):
        calls.append(url)
        path = Path(dest)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}")

    monkeypatch.setattr(sources, "RAW", raw)
    monkeypatch.setattr(sources, "_fetch", fetch)
    sources.main(dates_only=True)

    assert (raw / "nextml/nyc_winners2.json").is_file()
    assert json.loads((raw / "MANIFEST.json").read_text())["v3_auxiliary"] == {"nextml": sources.NEXTML}
    assert len(calls) == 1 and sources.NEXTML in calls[0]


def test_full_download_preserves_course_manifest(tmp_path, monkeypatch):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "MANIFEST.json").write_text(json.dumps({"course": {"archive_sha256": "original"}}))
    revisions = []

    def fetch(url, dest):
        path = Path(dest)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}")

    monkeypatch.setattr(sources, "RAW", raw)
    monkeypatch.setattr(sources, "_fetch", fetch)
    monkeypatch.setattr(sources, "download_hessel", lambda out, revision: revisions.append(revision))
    sources.main()

    manifest = json.loads((raw / "MANIFEST.json").read_text())
    assert manifest["course"]["archive_sha256"] == "original"
    assert manifest["v3_auxiliary"]["hessel"] == sources.HESSEL
    assert revisions == [sources.HESSEL]


def test_historical_archive_is_optional_and_pinned(tmp_path, monkeypatch):
    archives = []
    monkeypatch.setattr(sources, "RAW", tmp_path)
    monkeypatch.setattr(sources, "_fetch", lambda *args: None)
    monkeypatch.setattr(sources, "download_hessel", lambda *args, **kwargs: None)
    monkeypatch.setattr(sources, "download_nextml",
                        lambda out, images, revision: archives.append((out, images, revision)))
    sources.main()
    assert not archives
    sources.main(full_archive=True)
    assert archives == [(tmp_path, False, sources.NEXTML)]
