"""Feature opt-in and cache isolation checks; no GPU or model dependencies."""

import json
import subprocess

import pytest

from src.models import expanded_analysis as expanded, gpu_preparation as prep


def bundle(tmp_path, monkeypatch):
    path = tmp_path / "bundle"
    path.mkdir()
    (path / "manifest.json").write_text(json.dumps({"parts": [{"cartoon": 1}]}))
    lexical = path / "results/tfidf/1"
    lexical.mkdir(parents=True)
    for name in ["matrix.npz", "complete.json"]:
        (lexical / name).touch()
    monkeypatch.setattr(expanded, "BUNDLE", path)
    monkeypatch.setattr(expanded, "CACHE", tmp_path / "cache")
    return path


def test_complete_bundle_keeps_models_unloaded_even_when_opted_in(tmp_path, monkeypatch):
    bundle(tmp_path, monkeypatch)
    monkeypatch.setattr(prep, "_ready", lambda *args: True)
    def forbidden(*args, **kwargs):
        pytest.fail("A complete bundle must not start a model worker")
    monkeypatch.setattr(subprocess, "run", forbidden)
    expanded.ensure_features(True)


def test_complete_local_bundle_never_downloads(tmp_path, monkeypatch):
    from src.scripts import share_corpus_features as sharing
    bundle(tmp_path, monkeypatch)
    monkeypatch.setattr(prep, "_ready", lambda *args: True)
    def forbidden(*args, **kwargs):
        pytest.fail("Complete local features must not be downloaded again")
    monkeypatch.setattr(sharing, "download_features", forbidden)
    expanded.ensure_features(download_missing=True)


def test_missing_features_are_not_downloaded_by_default(tmp_path, monkeypatch):
    from src.scripts import share_corpus_features as sharing
    monkeypatch.setattr(expanded, "BUNDLE", tmp_path / "missing")
    def forbidden(*args, **kwargs):
        pytest.fail("Downloading requires explicit opt-in")
    monkeypatch.setattr(sharing, "download_features", forbidden)
    with pytest.raises(FileNotFoundError, match="DOWNLOAD_FEATURES"):
        expanded.ensure_features()


def test_download_and_build_flags_cannot_both_be_enabled():
    with pytest.raises(ValueError, match="not both"):
        expanded.ensure_features(build_missing=True, download_missing=True)


def test_missing_stages_require_explicit_opt_in(tmp_path, monkeypatch):
    bundle(tmp_path, monkeypatch)
    monkeypatch.setattr(prep, "_ready", lambda *args: False)
    with pytest.raises(FileNotFoundError, match="Incomplete stages"):
        expanded.ensure_features(False)


def test_rebuild_runs_only_missing_stages_in_child_processes(tmp_path, monkeypatch):
    bundle(tmp_path, monkeypatch)
    monkeypatch.setattr(prep, "_ready", lambda folder, part, stage: stage != "clip")
    called = []
    monkeypatch.setattr(subprocess, "run", lambda args, **kwargs: called.append(args))
    expanded.ensure_features(True)
    assert len(called) == 1
    assert called[0][2:5] == ["-m", "src.models.corpus_features", "clip"]


def test_changed_manifest_cannot_reuse_aggregate_results(tmp_path, monkeypatch):
    path = bundle(tmp_path, monkeypatch)
    expanded.configure()
    (path / "manifest.json").write_text(json.dumps({"parts": [{"cartoon": 2}]}))
    with pytest.raises(ValueError, match="Analysis inputs changed"):
        expanded.configure()
