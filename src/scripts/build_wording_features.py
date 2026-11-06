"""Build the Chapter 2 caption table: joke clusters, surface features, GPT-2 features.

Every stage is saved as it finishes (GPT-2 scores per cartoon), so an interrupted run
restarts from the last finished step. Needs the spaCy model:
    python -m spacy download en_core_web_sm

Usage (from the repo root):
    python src/scripts/build_wording_features.py
"""

import os
import sys
import time

import pandas as pd
import torch

sys.path.insert(0, os.getcwd())

from src.data.nextml import load_descriptions, load_uniform
from src.models.embeddings import encode_texts
from src.models.ideas import cluster_captions, knn_density
from src.models.wording import CACHE, lm_features, proper_name_count, surface_features

BASE = os.path.join(CACHE, "ch2_base.parquet")
OUT = os.path.join(CACHE, "ch2_features.parquet")
GPU_MEMORY_SHARE = 0.6  # fail with an error rather than saturate a shared laptop GPU


def build_base():
    """Caption table with everything except the GPT-2 features."""
    df = load_uniform(extra=True)  # contest 540 is kept for replication, not the main analysis
    emb = encode_texts(df["caption"].tolist())
    df["cluster"] = cluster_captions(emb, df["cartoon"], 0.25)
    df["density"] = knn_density(emb, df["cartoon"])
    surface = surface_features(df["caption"].tolist()).drop(columns="n_words")
    df = pd.concat([df, surface], axis=1)
    df["names"] = proper_name_count(df["caption"].tolist())
    return df


def main():
    start = time.time()
    if torch.cuda.is_available():
        torch.cuda.set_per_process_memory_fraction(GPU_MEMORY_SHARE)
    elif torch.backends.mps.is_available():
        # Leave room for the user's applications on the 8 GB Mac.
        torch.mps.set_per_process_memory_fraction(1_200_000_000 / torch.mps.recommended_max_memory())
    os.makedirs(CACHE, exist_ok=True)
    if os.path.exists(BASE):
        df = pd.read_parquet(BASE)
    else:
        df = build_base()
        df.to_parquet(BASE)
    print(f"base table {df.shape} at {time.time() - start:.0f}s", flush=True)

    descriptions = load_descriptions()["description"]  # keyed by NextML number, like `cartoon`
    parts = []
    for done, (cartoon, group) in enumerate(df.groupby("cartoon"), 1):
        scene = [descriptions.loc[cartoon]] * len(group)
        parts.append(lm_features(group["caption"].tolist(), scene).set_index(group.index))
        print(f"GPT-2 {done}/{df['cartoon'].nunique()} (cartoon {cartoon}) at "
              f"{time.time() - start:.0f}s", flush=True)
    df = pd.concat([df, pd.concat(parts)], axis=1)
    assert df.notna().all().all(), "missing values in the feature table"
    df.to_parquet(OUT)
    print(f"saved {OUT} {df.shape} at {time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
