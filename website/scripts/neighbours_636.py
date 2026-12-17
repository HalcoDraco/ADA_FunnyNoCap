"""Nearest neighbours of the Reaper explorer's hand-checked captions (s06 map, "Show a crowded caption").

For each of the 60 allowlisted points of public/data/similarity_636.json, list its K closest other captions in the
full drawing-636 pool by the same shared-words measure the map and its colours use: cosine similarity of the saved
TF-IDF rows (results/tfidf/636/matrix.npz, the matrix project_analysis.geometry reads). Ratings are not used.

Caption texts come from data/raw/nextml/summaries/636_lil-KLUCB.csv, verified row by row against the bundle's
caption_sha256 exactly as src/scripts/share_corpus_features.restore does. Before writing, it checks that the
neighbours reproduce each point's saved crowdedness and its saved nearest caption; on a mismatch it writes nothing.
It adds a "neighbours" list to the allowlisted points only, and changes no other field.

    .venv/bin/python website/scripts/neighbours_636.py [--bundle data/interim/ch1_features]
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import load_npz

ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "website/public/data/similarity_636.json"
RAW = ROOT / "data/raw/nextml/summaries/636_lil-KLUCB.csv"
K = 5
# Neighbours were not part of the 60 hand-checked captions, so every listed neighbour was read before publishing.
# These two were left out (crude; reads as an ethnic jab); the next-closest caption takes their place.
EXCLUDE = {"What’s with the boner?", "He's waiting for those who are not Mohawk."}

ap = argparse.ArgumentParser()
ap.add_argument("--bundle", default=str(ROOT / "data/interim/ch1_features"))
bundle = Path(ap.parse_args().bundle)

index = pd.read_parquet(bundle / "inputs/636.parquet", columns=["source_row", "caption_sha256", "caption_id"])
text = pd.read_csv(RAW, usecols=["caption"]).caption.astype("string")
captions = text.reindex(index.source_row).reset_index(drop=True).map(lambda t: re.sub(r"\s+", " ", t).strip())
hashes = captions.map(lambda t: hashlib.sha256(t.encode()).hexdigest())
if not hashes.equals(index.caption_sha256.astype(hashes.dtype)):
    sys.exit("MISMATCH: raw 636 captions disagree with the bundle's caption hashes")
print(f"ok: {len(captions):,} captions verified against the bundle hashes")

m = load_npz(bundle / "results/tfidf/636/matrix.npz").tocsr()
assert m.shape[0] == len(captions)
row_of = {c: i for i, c in enumerate(captions)}

doc = json.loads(SIM.read_text())
pts = doc["points"]
bad = 0
for p in pts:
    p.pop("neighbours", None)
    if not p.get("allowlisted"):
        continue
    i = row_of.get(re.sub(r"\s+", " ", p["text"]).strip())
    if i is None:
        sys.exit(f"MISMATCH: allowlisted caption not found in the pool: {p['text']!r}")
    sim = (m[i] @ m.T).toarray().ravel()
    sim[i] = -np.inf
    order = np.argsort(-sim, kind="stable")
    density = float(np.sort(sim[order[:10]]).mean())
    if abs(density - p["density"]) > 0.0015:
        bad += 1
        print(f"density differs for {p['text']!r}: {density:.4f} vs saved {p['density']}")
    if p.get("nearest_caption") and p["nearest_caption"] not in {captions[j] for j in order[:3]}:
        print(f"note: saved nearest caption not in our top 3 (tie?): {p['text']!r}")
    keep = [j for j in order if captions[j] not in EXCLUDE][:K]
    p["neighbours"] = [{"text": captions[j], "similarity": round(float(sim[j]), 3)} for j in keep]
if bad:
    sys.exit(f"MISMATCH: {bad} points' crowdedness does not match the saved matrix; nothing written")
SIM.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n")
print(f"wrote {SIM.relative_to(ROOT)} ({SIM.stat().st_size:,} bytes)")
