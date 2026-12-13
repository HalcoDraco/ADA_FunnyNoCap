"""Package the feature bundle for sharing and restore raw captions from course inputs."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import zipfile

import pandas as pd

FEATURE_REPO = "thatsfunnynocap/newyorker-caption-features"
FEATURE_REVISION = "e32047dfeece097a5b53bcb8905dfab9ce60eada"


def download_features(bundle, raw="data/raw"):
    """Download the pinned public release, verify it, and restore exact local inputs."""
    from huggingface_hub import hf_hub_download

    release = json.loads(Path(hf_hub_download(FEATURE_REPO, "release.json", repo_type="dataset",
        revision=FEATURE_REVISION, token=False, cache_dir=".local/hf-download")).read_text())
    archive = Path(hf_hub_download(FEATURE_REPO, release["archive"], repo_type="dataset",
        revision=FEATURE_REVISION, token=False, cache_dir=".local/hf-download"))
    if archive.stat().st_size != release["archive_bytes"] or _sha(archive) != release["archive_sha256"]:
        raise ValueError("The downloaded feature archive does not match its release SHA256.")
    bundle = Path(bundle)
    bundle.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ada-features-", dir=bundle.parent) as temporary:
        staged = Path(temporary) / "corpus_bundle"
        with zipfile.ZipFile(archive) as handle:
            if any(Path(name).is_absolute() or ".." in Path(name).parts for name in handle.namelist()):
                raise ValueError("Unexpected path in the feature archive.")
            handle.extractall(staged)
        restore(staged, raw)
        if bundle.exists():
            shutil.copytree(staged, bundle, dirs_exist_ok=True)
        else:
            staged.replace(bundle)
    print(f"Features restored from {FEATURE_REPO} at {FEATURE_REVISION}.")


def _sha(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def pack(bundle, archive):
    """Share features and caption hashes, with the original texts and drawings omitted."""
    bundle, archive = Path(bundle), Path(archive)
    if json.loads((bundle / "validation.json").read_text())["status"] != "validated":
        raise ValueError("Validate the complete feature bundle before packaging it.")
    manifest = json.loads((bundle / "manifest.json").read_text())
    manifest["distribution"] = "features-and-caption-index"
    checksums = {}
    archive.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ada-index-", dir=archive.parent) as temporary:
        temporary = Path(temporary)
        for part in manifest["parts"]:
            frame = pd.read_parquet(bundle / part["captions"])
            part["input_columns"] = frame.columns.tolist()
            hashes = frame.caption.map(lambda text: hashlib.sha256(text.encode()).hexdigest())
            index = frame.drop(columns="caption").assign(caption_sha256=hashes)
            target = temporary / part["captions"]
            target.parent.mkdir(parents=True, exist_ok=True)
            index.to_parquet(target, index=False, compression="zstd")
        (temporary / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        paths = [p for p in bundle.rglob("*") if p.is_file() and
                 p.relative_to(bundle).parts[0] not in {"inputs", "images"} and
                 p.name not in {"manifest.json", "checksums.json", "pilot.json", "environment-requirements.txt"}]
        paths += list(temporary.rglob("*.parquet")) + [temporary / "manifest.json"]
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as handle:
            for path in sorted(paths):
                name = str(path.relative_to(temporary if path.is_relative_to(temporary) else bundle))
                checksums[name] = dict(bytes=path.stat().st_size, sha256=_sha(path))
                handle.write(path, name)
            handle.writestr("checksums.json", json.dumps(checksums, indent=2) + "\n")
    print(f"Shared archive: {archive} ({archive.stat().st_size / 2**30:.2f} GiB)")


def restore(bundle, raw):
    """Verify shared observations against raw captions and restore the analysis inputs."""
    bundle, raw = Path(bundle), Path(raw)
    manifest = json.loads((bundle / "manifest.json").read_text())
    source_register = bundle / "sources.parquet"
    image_hashes = (pd.read_parquet(source_register, columns=["image_sha256"]).image_sha256
                    if source_register.exists() else None)
    for part in manifest["parts"]:
        path = bundle / part["captions"]
        if part["image"]:
            image_source = raw / "course/images" / f"{part['cartoon']}.jpg"
            if not image_source.exists():
                image_source = raw / "nextml/cartoons" / f"{part['cartoon']}.jpg"
            if image_hashes is not None and _sha(image_source) != image_hashes.loc[part["source_id"]]:
                raise ValueError(f"Drawing hash disagrees with the shared features for {part['cartoon']}")
        index = pd.read_parquet(path)
        if "caption" not in index:
            source = raw / "course/data" / (part["file"].split("_")[0] + ".csv")
            if not source.exists():
                source = raw / "nextml/summaries" / (part["file"] + ".csv")
            text = pd.read_csv(source, usecols=["caption"]).caption.astype("string")
            captions = text.reindex(index.source_row).reset_index(drop=True)
            # Explicit Unicode whitespace handling is independent of pandas' string backend.
            captions = captions.map(lambda text: re.sub(r"\s+", " ", text).strip())
            hashes = captions.map(lambda text: hashlib.sha256(text.encode()).hexdigest())
            if not hashes.equals(index.caption_sha256.astype(hashes.dtype)):
                raise ValueError(f"Caption hashes disagree with the shared features for {part['cartoon']}")
            index["caption"] = captions
            index[part["input_columns"]].to_parquet(path, index=False, compression="zstd")
        if part["image"]:
            target = bundle / part["image"]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(image_source, target)
    # Recover the exact original manifest, so existing analysis cache keys still match.
    if manifest.pop("distribution", None) == "features-and-caption-index":
        for part in manifest["parts"]:
            part.pop("input_columns", None)
        (bundle / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Restored caption text and available drawing files for {len(manifest['parts'])} pools.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["pack", "restore", "download"])
    parser.add_argument("--bundle", default="data/interim/corpus_bundle")
    parser.add_argument("--archive", default=".local/ada_features_fp16.zip")
    parser.add_argument("--raw", default="data/raw")
    args = parser.parse_args()
    if args.action == "pack":
        pack(args.bundle, args.archive)
    elif args.action == "restore":
        restore(args.bundle, args.raw)
    else:
        download_features(args.bundle, args.raw)
