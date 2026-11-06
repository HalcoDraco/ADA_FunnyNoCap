"""Download the small auxiliary sources used by the team, at their recorded revisions."""

import json
import os
from pathlib import Path
import sys

import certifi

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.scripts.download_data import _fetch, download_hessel

RAW = Path("data/raw")
NEXTML = "6f5066fbe382ca4fd36f468784170d54fc473fd6"
LEGACY = "9e38b2b73a4541dd26111e05b90bcca6bdcae008"
GPT4O = "1cd70477b6a99a473690a25a2fed359f75184c64"
HESSEL = "d81cbab7d0392708d5371d3a4960e69261824db4"


def main():
    os.environ.setdefault("SSL_CERT_FILE", certifi.where())
    manifest_path = RAW / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text())
    for source in ["summaries/540_Random.csv", "nyccwinners/nyc_winners2.json"]:
        dest = RAW / "nextml" / (source if source.startswith("summaries") else Path(source).name)
        _fetch(f"https://raw.githubusercontent.com/nextml/caption-contest-data/{NEXTML}/{source}", str(dest))
    _fetch(f"https://raw.githubusercontent.com/nextml/caption-contest-data-api/{LEGACY}/contests/metadata/descriptions.txt",
           str(RAW / "nextml_legacy/descriptions.txt"))
    for split in ["train", "validation", "test"]:
        name = f"gpt4o_description_{split}.jsonl"
        _fetch(f"https://huggingface.co/datasets/yguooo/newyorker_caption_ranking/resolve/{GPT4O}/gpt4o_description/{split}.jsonl",
               str(RAW / "humor_in_ai" / name))
    if not (RAW / "hessel/hessel_annotations.csv").exists():
        download_hessel(str(RAW), revision=HESSEL)
    manifest["v3_auxiliary"] = dict(nextml=NEXTML, nextml_legacy=LEGACY, humor_in_ai=GPT4O, hessel=HESSEL)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print("Pinned annotations, official dates and contest 540 are ready.")


if __name__ == "__main__":
    main()
