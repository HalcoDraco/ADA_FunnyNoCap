"""Reproduce the storage-only check using the preserved P2 FP32 vectors; no models load."""

import json
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits


def compare(bundle=Path("data/interim/gpu_bundle"), anchors=100):
    """Compare identical vectors before/after FP16 rounding, using FP32 cosine arithmetic."""
    manifest = json.loads((bundle / "manifest.json").read_text())
    rows = []
    with threadpool_limits(limits=2):
        for stage in ["minilm", "clip"]:
            for part in manifest["parts"]:
                original = np.load(bundle / f"results/{stage}/{part['cartoon']}/text.npy").astype("float32")
                restored = original.astype("float16").astype("float32")
                original /= np.linalg.norm(original, axis=1, keepdims=True)
                restored /= np.linalg.norm(restored, axis=1, keepdims=True)
                positions = np.random.default_rng(42).choice(len(original), min(anchors, len(original)), replace=False)
                before = original[positions] @ original.T
                after = restored[positions] @ restored.T
                error = np.abs(before - after)
                before[np.arange(len(positions)), positions] = -np.inf
                after[np.arange(len(positions)), positions] = -np.inf
                old = np.argpartition(before, -10, axis=1)[:, -10:]
                new = np.argpartition(after, -10, axis=1)[:, -10:]
                overlap = np.mean([len(set(a) & set(b)) / 10 for a, b in zip(old, new)])
                score_before = np.take_along_axis(before, old, axis=1).mean(axis=1)
                score_after = np.take_along_axis(after, new, axis=1).mean(axis=1)
                rows.append(dict(model=stage, cartoon=part["cartoon"], anchors=len(positions),
                    max_cosine_error=float(error.max()), mean_cosine_error=float(error.mean()),
                    mean_top10_overlap=float(overlap),
                    max_neighbour_score_error=float(np.abs(score_before - score_after).max())))
    summary = {}
    for stage in ["minilm", "clip"]:
        selected = [r for r in rows if r["model"] == stage]
        summary[stage] = dict(cartoons=len(selected), anchors=sum(r["anchors"] for r in selected),
            max_cosine_error=max(r["max_cosine_error"] for r in selected),
            mean_top10_overlap=float(np.mean([r["mean_top10_overlap"] for r in selected])),
            max_neighbour_score_error=max(r["max_neighbour_score_error"] for r in selected))
    return dict(comparison="FP32 vectors vs FP16 storage and FP32 cosine arithmetic",
                scope="Existing P2 vectors", summary=summary, per_cartoon=rows)


if __name__ == "__main__":
    report = compare()
    Path("reports/fp16_storage_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["summary"], indent=2))
