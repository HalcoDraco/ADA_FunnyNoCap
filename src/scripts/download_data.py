"""Download the raw New Yorker Cartoon Caption Contest data into ``data/raw/``.

Sources (public, non-commercial use only):
  nextml/        NextML caption-contest-data (branch gh-pages): one vote-summary CSV
                 per contest (510-895), cartoon images, contest table (index.html),
                 winners/dates JSONs, per-contest counts for 510-659.
  nextml_legacy/ NextML caption-contest-data-api (branch master, the older repo):
                 one-line human cartoon descriptions + keyword metadata (510-656).
  humor_in_ai/   Zhang et al. 2024 (HF yguooo/newyorker_caption_ranking): GPT-4o
                 cartoon descriptions (canny/uncanny/location/entities), 530-895.
  hessel/        Hessel et al. 2023 (HF jmhessel/newyorker_caption_contest): human
                 cartoon annotations, one row per contest. Needs pyarrow + huggingface_hub.

Every source is pinned to the commit it was downloaded from in ``MANIFEST.json``.
Re-running skips files that already exist.

Usage (from the repo root):
    python src/scripts/download_data.py [--out data/raw] [--no-images] [--no-hessel]
"""

import argparse
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date

NEXTML = "nextml/caption-contest-data"
NEXTML_LEGACY = "nextml/caption-contest-data-api"
HUMOR_IN_AI = "yguooo/newyorker_caption_ranking"
HESSEL = "jmhessel/newyorker_caption_contest"

NEXTML_META = ["index.html", "nyc_winners.json", "io/info-510-thru-659.yaml",
               "nyccwinners/nyc_winners2.json"]
LEGACY_META = ["contests/metadata/descriptions.txt", "contests/metadata/anomalies.yaml",
               "contests/metadata/contexts.yaml", "contests/artists.csv"]
HESSEL_COLUMNS = ["contest_number", "image_location", "image_description",
                  "image_uncanny_description", "entities"]


def _get_json(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def _fetch(url, dest):
    """Download ``url`` to ``dest`` unless it already exists. Returns the path."""
    if os.path.exists(dest):
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
        f.write(r.read())
    os.replace(tmp, dest)
    return dest


def _github_sha(repo, branch):
    return _get_json(f"https://api.github.com/repos/{repo}/commits/{branch}")["sha"]


def download_nextml(out, images=True, workers=16, revision=None):
    """Vote summaries (+ cartoons) and contest metadata from the NextML repo."""
    sha = revision or _github_sha(NEXTML, "gh-pages")
    tree = _get_json(f"https://api.github.com/repos/{NEXTML}/git/trees/{sha}?recursive=1")
    wanted = ("summaries/", "cartoons/") if images else ("summaries/",)
    paths = [t["path"] for t in tree["tree"]
             if t["type"] == "blob" and t["path"].startswith(wanted)]
    raw = f"https://raw.githubusercontent.com/{NEXTML}/{sha}/"
    jobs = [(raw + p, os.path.join(out, "nextml", p)) for p in paths]
    jobs += [(raw + p, os.path.join(out, "nextml", os.path.basename(p))) for p in NEXTML_META]
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(lambda job: _fetch(*job), jobs))
    return {"repo": NEXTML, "branch": "gh-pages", "commit": sha, "files": len(jobs)}


def download_nextml_legacy(out):
    """Human one-line descriptions and keyword metadata from the older NextML repo."""
    sha = _github_sha(NEXTML_LEGACY, "master")
    raw = f"https://raw.githubusercontent.com/{NEXTML_LEGACY}/{sha}/"
    for p in LEGACY_META:
        _fetch(raw + p, os.path.join(out, "nextml_legacy", os.path.basename(p)))
    return {"repo": NEXTML_LEGACY, "branch": "master", "commit": sha, "files": len(LEGACY_META)}


def download_humor_in_ai(out):
    """GPT-4o cartoon descriptions released with Zhang et al. (2024)."""
    sha = _get_json(f"https://huggingface.co/api/datasets/{HUMOR_IN_AI}")["sha"]
    for split in ("train", "validation", "test"):
        _fetch(f"https://huggingface.co/datasets/{HUMOR_IN_AI}/resolve/{sha}/"
               f"gpt4o_description/{split}.jsonl",
               os.path.join(out, "humor_in_ai", f"gpt4o_description_{split}.jsonl"))
    return {"repo": f"hf:{HUMOR_IN_AI}", "commit": sha, "files": 3}


def download_hessel(out, revision=None):
    """Human annotations of Hessel et al. (2023), deduplicated to one row per contest.

    The HF parquet files embed the images (~1 GB); reading only the text columns
    through ``HfFileSystem`` fetches a few MB via HTTP range requests.
    """
    import pandas as pd
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem

    sha = revision or _get_json(f"https://huggingface.co/api/datasets/{HESSEL}")["sha"]
    fs = HfFileSystem()
    files = fs.glob(f"datasets/{HESSEL}@{sha}/matching/*.parquet")
    frames = []
    for f in files:
        with fs.open(f, "rb") as fh:
            frames.append(pq.read_table(fh, columns=HESSEL_COLUMNS).to_pandas())
    df = pd.concat(frames).drop_duplicates("contest_number").sort_values("contest_number")
    df["entities"] = df["entities"].map(lambda e: "|".join(e))
    dest = os.path.join(out, "hessel", "hessel_annotations.csv")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    df.to_csv(dest, index=False)
    return {"repo": f"hf:{HESSEL}", "commit": sha, "config": "matching", "rows": len(df)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", default=os.path.join("data", "raw"))
    parser.add_argument("--no-images", action="store_true", help="skip cartoon JPGs (~220 MB)")
    parser.add_argument("--no-hessel", action="store_true", help="skip Hessel et al. annotations")
    args = parser.parse_args()

    manifest = {"downloaded": date.today().isoformat()}
    manifest["nextml"] = download_nextml(args.out, images=not args.no_images)
    manifest["nextml_legacy"] = download_nextml_legacy(args.out)
    manifest["humor_in_ai"] = download_humor_in_ai(args.out)
    if not args.no_hessel:
        manifest["hessel"] = download_hessel(args.out)
    with open(os.path.join(args.out, "MANIFEST.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
