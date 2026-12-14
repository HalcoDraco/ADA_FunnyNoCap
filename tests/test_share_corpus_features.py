"""Shared bundles must restore the exact captions attached to their feature rows."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import numpy as np
import pandas as pd
import pytest

from src.data.nextml import read_summary
from src.scripts.share_corpus_features import download_features, pack, restore


@pytest.fixture
def shared_bundle(tmp_path):
    raw = tmp_path / "raw"
    source = raw / "course/data/510.csv"
    source.parent.mkdir(parents=True)
    pd.DataFrame({"caption": ["First joke.", "Second joke!"],
                  "not_funny": [3, 5], "somewhat_funny": [2, 3], "funny": [1, 1],
                  "mean": [1.67, 1.56], "votes": [6, 9], "precision": [.1, .1]}).to_csv(source, index=False)
    bundle = tmp_path / "bundle"
    (bundle / "inputs").mkdir(parents=True)
    frame = read_summary(source).iloc[::-1].reset_index(drop=True)
    frame["caption_id"] = "510:" + frame.source_row.astype(str)
    frame.to_parquet(bundle / "inputs/510.parquet", index=False)
    (bundle / "manifest.json").write_text(json.dumps({"parts": [
        {"cartoon": 510, "file": "510", "captions": "inputs/510.parquet", "image": None}]}))
    (bundle / "validation.json").write_text(json.dumps({"status": "validated"}))
    (bundle / "results").mkdir()
    np.save(bundle / "results/text.npy", np.ones((2, 3), dtype="float16"))
    archive = tmp_path / "features.zip"
    pack(bundle, archive)
    shared = tmp_path / "shared"
    with zipfile.ZipFile(archive) as handle:
        handle.extractall(shared)
    return raw, shared, frame


def test_public_index_restores_captions_by_original_row_and_checks_archive(shared_bundle):
    raw, shared, expected = shared_bundle
    index = pd.read_parquet(shared / "inputs/510.parquet")
    assert "caption" not in index and "caption_sha256" in index
    for name, record in json.loads((shared / "checksums.json").read_text()).items():
        assert hashlib.sha256((shared / name).read_bytes()).hexdigest() == record["sha256"]
    restore(shared, raw)
    pd.testing.assert_frame_equal(pd.read_parquet(shared / "inputs/510.parquet"), expected)
    original = json.loads((shared.parent / "bundle/manifest.json").read_text())
    assert json.loads((shared / "manifest.json").read_text()) == original
    restore(shared, raw)  # Restoring twice must preserve the same observation order.
    pd.testing.assert_frame_equal(pd.read_parquet(shared / "inputs/510.parquet"), expected)


def test_different_raw_caption_cannot_be_joined_silently(shared_bundle):
    raw, shared, _ = shared_bundle
    path = raw / "course/data/510.csv"
    source = pd.read_csv(path)
    source.loc[0, "caption"] = "A different joke"
    source.to_csv(path, index=False)
    with pytest.raises(ValueError, match="Caption hashes disagree"):
        restore(shared, raw)


def test_restore_checks_drawing_bytes_against_source_register(shared_bundle):
    raw, shared, _ = shared_bundle
    manifest_path = shared / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["parts"][0].update(source_id=644, image="images/510.jpg")
    manifest_path.write_text(json.dumps(manifest))
    image = raw / "course/images/510.jpg"
    image.parent.mkdir(parents=True)
    image.write_bytes(b"wrong drawing")
    expected = b"recorded drawing"
    pd.DataFrame({"image_sha256": [hashlib.sha256(expected).hexdigest()]},
                 index=pd.Index([644], name="source_id")).to_parquet(shared / "sources.parquet")

    with pytest.raises(ValueError, match="Drawing hash disagrees"):
        restore(shared, raw)
    assert not (shared / "images/510.jpg").exists()
    image.write_bytes(expected)
    restore(shared, raw)
    assert (shared / "images/510.jpg").read_bytes() == expected


def test_downloaded_restore_utility_runs_without_project_imports(shared_bundle):
    raw, shared, expected = shared_bundle
    helper = shared.parent / "restore_inputs.py"
    shutil.copy2(Path(__file__).parents[1] / "src/scripts/share_corpus_features.py", helper)
    subprocess.run([sys.executable, str(helper), "restore", "--bundle", str(shared), "--raw", str(raw)],
                   cwd=shared.parent, check=True, capture_output=True)
    pd.testing.assert_frame_equal(pd.read_parquet(shared / "inputs/510.parquet"), expected)


def test_download_restores_verified_archive_without_model_imports(shared_bundle, monkeypatch):
    import huggingface_hub
    raw, shared, expected = shared_bundle
    archive = shared.parent / "features.zip"
    release = shared.parent / "release.json"
    release.write_text(json.dumps(dict(archive=archive.name, archive_bytes=archive.stat().st_size,
        archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest())))
    monkeypatch.setattr(huggingface_hub, "hf_hub_download",
        lambda repo, name, **kwargs: str(release if name == "release.json" else archive))
    target = shared.parent / "downloaded"
    download_features(target, raw)
    pd.testing.assert_frame_equal(pd.read_parquet(target / "inputs/510.parquet"), expected)


def test_corrupt_download_preserves_existing_files(shared_bundle, monkeypatch):
    import huggingface_hub
    raw, shared, _ = shared_bundle
    archive = shared.parent / "features.zip"
    release = shared.parent / "release.json"
    release.write_text(json.dumps(dict(archive=archive.name, archive_bytes=archive.stat().st_size,
                                     archive_sha256="0" * 64)))
    monkeypatch.setattr(huggingface_hub, "hf_hub_download",
        lambda repo, name, **kwargs: str(release if name == "release.json" else archive))
    before = (shared / "manifest.json").read_bytes()
    with pytest.raises(ValueError, match="SHA256"):
        download_features(shared, raw)
    assert (shared / "manifest.json").read_bytes() == before
