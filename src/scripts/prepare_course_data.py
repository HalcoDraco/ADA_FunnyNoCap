"""Extract the course ZIP, verify its files, and record their provenance."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def extract(archive_path, remove_archive=False):
    archive_path = Path(archive_path)
    root = Path("data/raw/course")
    manifest_path = Path("data/raw/MANIFEST.json")
    with archive_path.open("rb") as source:
        archive_hash = hashlib.file_digest(source, "sha256").hexdigest()
    hashes = {}
    with ZipFile(archive_path) as archive:
        if archive.testzip() is not None:
            raise ValueError("The archive failed its CRC check; keep the ZIP and obtain a fresh copy.")
        for entry in archive.infolist():
            parts = PurePosixPath(entry.filename).parts
            if entry.is_dir() or parts[0] != "newyorker_caption_contest" or any(p.startswith(".") for p in parts):
                continue
            if ".." in parts:
                raise ValueError(f"Unsafe archive path: {entry.filename}")
            relative = Path(*parts[1:])
            target = root / relative
            content = archive.read(entry)
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.read_bytes() != content:
                raise ValueError(f"Existing raw file differs: {target}")
            target.write_bytes(content)
            digest = hashlib.sha256(content).hexdigest()
            if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Extracted file failed verification: {target}")
            hashes[relative.as_posix()] = digest
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    manifest["course"] = dict(archive=archive_path.name, archive_sha256=archive_hash,
                              root=str(root), file_count=len(hashes), sha256=hashes)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    if remove_archive:
        archive_path.unlink()
    print(f"Verified {len(hashes)} files in {root}; ZIP removed: {remove_archive}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--remove-archive", action="store_true")
    args = parser.parse_args()
    extract(args.archive, args.remove_archive)
