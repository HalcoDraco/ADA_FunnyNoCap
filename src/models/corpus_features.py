"""Prepare, compute and validate the P3 feature bundle, one caption pool at a time."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
from time import monotonic

import numpy as np
import pandas as pd

from src.models.gpu_preparation import MODELS, _json, _ready, _save_array, _sha, _signature, token_losses

PIPELINE = "ada-p3-features-v1"


def prepare(output):
    """Export the audited observations and scene provenance, preserving P2 row IDs."""
    from src.data.eda import prepare_corpus
    from src.data.nextml import cartoon_path, load_descriptions

    output = Path(output)
    if (output / "manifest.json").exists():
        raise FileExistsError(f"Prepared bundle already exists: {output}")
    captions, sources = prepare_corpus()
    descriptions = load_descriptions()
    (output / "inputs").mkdir(parents=True)
    (output / "images").mkdir()
    parts = []
    for cartoon, frame in captions.groupby("cartoon", sort=True):
        frame = frame.reset_index(drop=True)
        source = sources.loc[int(frame.source_id.iloc[0])]
        scene = descriptions.loc[cartoon] if cartoon in descriptions.index else None
        frame["official"] = source.official
        frame["description"] = scene.description if scene is not None else None
        frame["description_source"] = scene.description_source if scene is not None else None
        for key in ["image_ok", "image_link_checked", "shared_image"]:
            frame[key] = bool(source[key])
        image = None
        if source.image_ok:
            image = f"images/{cartoon}.jpg"
            shutil.copy2(cartoon_path(cartoon), output / image)
        path = f"inputs/{cartoon}.parquet"
        frame.to_parquet(output / path, index=False, compression="zstd")
        digest = hashlib.sha256(pd.util.hash_pandas_object(frame, index=False).to_numpy().tobytes())
        digest.update((_sha(output / image) if image else "no-image").encode())
        parts.append(dict(cartoon=int(cartoon), source_id=int(source.name), file=str(source.file),
                          rows=len(frame), captions=path, image=image,
                          image_error=None if image else "Source image is missing or unreadable",
                          image_link_checked=bool(source.image_link_checked), shared_image=bool(source.shared_image),
                          description_source=str(frame.description_source.iloc[0]) if frame.description.notna().iloc[0] else None,
                          fingerprint=digest.hexdigest(), storage="float16", pipeline=PIPELINE))
    manifest = dict(version=2, pipeline=PIPELINE, scope="all", rows=len(captions),
                    models={k: list(v) for k, v in MODELS.items()}, parts=parts)
    _json(output / "manifest.json", manifest)
    sources.to_parquet(output / "sources.parquet", compression="zstd")
    pd.DataFrame(parts).to_csv(output / "contests.csv", index=False)
    print(f"Prepared {len(captions):,} captions in {len(parts)} pools at {output}", flush=True)


def _snapshot(stage, cache):
    from huggingface_hub import snapshot_download
    model, revision, _, _ = MODELS[stage]
    return snapshot_download(model, revision=revision, cache_dir=cache, token=False,
        allow_patterns=["*.json", "*.txt", "*.model", "model.safetensors", "1_Pooling/*", "2_Normalize/*"])


def download(cache):
    """Download only the pinned public weights and tokenizer files to our private cache."""
    for stage in MODELS:
        print(f"Downloading {stage}", flush=True)
        _snapshot(stage, cache)


def _precision(vectors):
    """Measure storage-only cosine error on a deterministic subset of pairs."""
    rng = np.random.default_rng(42)
    positions = rng.integers(len(vectors), size=(min(1000, len(vectors)), 2))
    a, b = positions.T
    original = vectors.astype("float32", copy=False)
    restored = vectors.astype("float16").astype("float32")
    original = original / np.linalg.norm(original, axis=1, keepdims=True)
    restored = restored / np.linalg.norm(restored, axis=1, keepdims=True)
    error = np.abs(np.einsum("ij,ij->i", original[a], original[b]) -
                   np.einsum("ij,ij->i", restored[a], restored[b]))
    return dict(pairs=len(error), max_cosine_error=float(error.max()), mean_cosine_error=float(error.mean()))


def run_gpu(output, stage, cache, batch_size=256):
    """Load one frozen model, save each finished pool and resume matching completed pools."""
    import torch

    output = Path(output)
    manifest = json.loads((output / "manifest.json").read_text())
    parts = [p for p in manifest["parts"] if not _ready(output / "results" / stage / str(p["cartoon"]), p, stage)]
    if not parts:
        print(f"{stage}: complete", flush=True)
        return
    if not torch.cuda.is_available():
        raise RuntimeError("The feature job requires an assigned CUDA GPU.")
    torch.set_num_threads(4)
    snapshot = _snapshot(stage, cache)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    if stage == "minilm":
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(snapshot, device="cuda")
    elif stage == "clip":
        from transformers import CLIPModel, CLIPTokenizer, CLIPImageProcessor
        model = CLIPModel.from_pretrained(snapshot, torch_dtype=dtype, use_safetensors=True).to("cuda").eval()
        tokenizer = CLIPTokenizer.from_pretrained(snapshot)
        processor = CLIPImageProcessor.from_pretrained(snapshot)
    else:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        model = AutoModelForCausalLM.from_pretrained(snapshot, torch_dtype=dtype,
                                                   use_safetensors=True).to("cuda").eval()
        tokenizer = AutoTokenizer.from_pretrained(snapshot)
    print(f"{stage}: {torch.cuda.get_device_name(0)}; {len(parts)} pools pending; batch {batch_size}", flush=True)
    started = monotonic()
    total = sum(p["rows"] for p in parts)
    completed = 0
    for number, part in enumerate(parts, 1):
        tick = monotonic()
        frame = pd.read_parquet(output / part["captions"])
        folder = output / "results" / stage / str(part["cartoon"])
        folder.mkdir(parents=True, exist_ok=True)
        features = frame[["caption_id", "cartoon", "file", "source_row"]].copy()
        if stage == "minilm":
            vectors = model.encode(frame.caption.tolist(), batch_size=batch_size,
                                   normalize_embeddings=True, show_progress_bar=False)
            _save_array(folder / "text.npy", vectors, dtype="float16")
            _json(folder / "storage_precision.json", _precision(vectors))
        elif stage == "clip":
            chunks, clipped = [], []
            with torch.inference_mode():
                for start in range(0, len(frame), batch_size):
                    texts = frame.caption.iloc[start:start + batch_size].tolist()
                    lengths = tokenizer(texts, truncation=False, verbose=False)["input_ids"]
                    clipped.extend(len(ids) > 77 for ids in lengths)
                    tokens = tokenizer(texts, padding=True, truncation=True, max_length=77,
                                       return_tensors="pt").to("cuda")
                    hidden = model.text_model(**tokens).pooler_output
                    chunks.append(torch.nn.functional.normalize(model.text_projection(hidden).float(), dim=-1).cpu().numpy())
                vectors = np.concatenate(chunks)
                _save_array(folder / "text.npy", vectors, dtype="float16")
                _json(folder / "storage_precision.json", _precision(vectors))
                features["clip_sim"], features["clip_truncated"] = np.nan, clipped
                if part["image"]:
                    from PIL import Image
                    with Image.open(output / part["image"]) as image:
                        pixels = processor(images=image.convert("RGB"), return_tensors="pt").pixel_values.to("cuda", dtype=dtype)
                    hidden = model.vision_model(pixel_values=pixels).pooler_output
                    vector = torch.nn.functional.normalize(model.visual_projection(hidden).float(), dim=-1).cpu().numpy()
                    _save_array(folder / "image.npy", vector, dtype="float16")
                    features["clip_sim"] = vectors @ vector[0]
        else:
            texts = frame.caption.tolist()
            alone, truncated = token_losses(model, tokenizer, texts, [""] * len(frame), "cuda", batch_size, 2048)
            bare = [re.sub(r"[\W_]+$", "", text) or text for text in texts]
            ending, end_truncated = token_losses(model, tokenizer, bare, [""] * len(frame), "cuda", batch_size, 2048)
            features["surprisal"] = [x.mean() for x in alone]
            features["end_surprisal"] = [np.nan if cut else (x[-1] - x[:-1].mean() if len(x) > 1 else 0.)
                                         for x, cut in zip(ending, end_truncated)]
            features["lm_truncated"], features["lm_tokens"] = truncated, [len(x) for x in alone]
            features["scene_fit"] = np.nan
            available = frame.description.notna() & frame.description.ne("")
            if available.any():
                positions = np.flatnonzero(available)
                scene, _ = token_losses(model, tokenizer, frame.caption[available].tolist(),
                    (frame.description[available] + "\nCaption:").tolist(), "cuda", batch_size, 2048)
                features.loc[available, "scene_fit"] = [alone[i].mean() - value.mean() for i, value in zip(positions, scene)]
        if stage != "minilm":
            features.to_parquet(folder / "features.parquet", index=False, compression="zstd")
            features.to_csv(folder / "features.csv", index=False)
        _json(folder / "complete.json", _signature(part, stage))
        completed += len(frame)
        elapsed = monotonic() - started
        print(f"{stage} {number}/{len(parts)} | {part['cartoon']} | {len(frame):,} captions | "
              f"{monotonic()-tick:.1f}s | {100*completed/total:.1f}% | elapsed {elapsed/60:.1f} min", flush=True)


def run_tfidf(output):
    """Persist per-pool lexical baselines as sparse CSR matrices and public parameters."""
    from scipy.sparse import save_npz
    from sklearn.feature_extraction.text import TfidfVectorizer
    output = Path(output)
    parts = json.loads((output / "manifest.json").read_text())["parts"]
    for i, part in enumerate(parts, 1):
        folder = output / "results/tfidf" / str(part["cartoon"])
        signature = dict(input=part["fingerprint"], pipeline=PIPELINE, ngram_range=[1, 2],
                         sublinear_tf=True, norm="l2", dtype="float32")
        marker = folder / "complete.json"
        if marker.exists() and json.loads(marker.read_text()) == signature:
            continue
        frame = pd.read_parquet(output / part["captions"], columns=["caption"])
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, dtype=np.float32)
        matrix = vectorizer.fit_transform(frame.caption)
        folder.mkdir(parents=True, exist_ok=True)
        save_npz(folder / "matrix.npz", matrix, compressed=True)
        _save_array(folder / "idf.npy", vectorizer.idf_)
        _json(folder / "vocabulary.json", {k: int(v) for k, v in vectorizer.vocabulary_.items()})
        _json(marker, signature)
        print(f"tfidf {i}/{len(parts)} | {part['cartoon']} | {matrix.shape} | {matrix.nnz:,} nonzeros", flush=True)


def validate(output):
    """Check all expected IDs, vector dimensions and completed-stage markers."""
    from scipy.sparse import load_npz
    output = Path(output)
    manifest = json.loads((output / "manifest.json").read_text())
    files, ids = {}, set()
    for part in manifest["parts"]:
        frame = pd.read_parquet(output / part["captions"])
        assert len(frame) == part["rows"] and frame.caption_id.is_unique
        assert not ids.intersection(frame.caption_id)
        ids.update(frame.caption_id)
        for stage, spec in MODELS.items():
            folder = output / "results" / stage / str(part["cartoon"])
            assert _ready(folder, part, stage), (stage, part["cartoon"])
            if stage in ["minilm", "clip"]:
                vectors = np.load(folder / "text.npy", mmap_mode="r")
                assert vectors.shape == (len(frame), spec[3]) and vectors.dtype == np.float16
                assert np.isfinite(vectors).all()
                norms = np.linalg.norm(vectors.astype("float32"), axis=1)
                assert np.max(np.abs(norms - 1)) < .002
            if stage != "minilm":
                features = pd.read_parquet(folder / "features.parquet")
                pd.testing.assert_frame_equal(features[["caption_id", "cartoon", "file", "source_row"]],
                                              frame[["caption_id", "cartoon", "file", "source_row"]])
                if stage == "clip" and part["image"]:
                    image = np.load(folder / "image.npy")
                    assert image.shape == (1, 512) and np.isfinite(image).all()
                    assert np.isfinite(features.clip_sim).all()
                if stage == "lm":
                    assert np.isfinite(features.surprisal).all() and features.lm_tokens.gt(0).all()
                    assert np.isfinite(features.loc[~features.lm_truncated, "end_surprisal"]).all()
                    with_scene = frame.description.notna() & frame.description.ne("")
                    assert np.isfinite(features.loc[with_scene, "scene_fit"]).all()
        lexical = output / "results/tfidf" / str(part["cartoon"])
        tfidf = load_npz(lexical / "matrix.npz")
        assert tfidf.shape[0] == len(frame)
        assert np.isfinite(tfidf.data).all()
        assert len(json.loads((lexical / "vocabulary.json").read_text())) == tfidf.shape[1]
        assert len(np.load(lexical / "idf.npy")) == tfidf.shape[1]
    assert len(ids) == manifest["rows"]
    for path in sorted(output.rglob("*")):
        if path.is_file() and path.name not in ["checksums.json", "validation.json"]:
            files[str(path.relative_to(output))] = dict(bytes=path.stat().st_size, sha256=_sha(path))
    _json(output / "checksums.json", files)
    summary = dict(pools=len(manifest["parts"]), captions=len(ids), files=len(files),
                   bytes=sum(f["bytes"] for f in files.values()), status="validated")
    _json(output / "validation.json", summary)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "download", "minilm", "clip", "lm", "tfidf", "validate"])
    parser.add_argument("--output", default="data/interim/corpus_bundle")
    parser.add_argument("--cache", default=".local/model-cache")
    parser.add_argument("--batch-size", type=int, default=256)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.output)
    elif args.action == "download":
        download(args.cache)
    elif args.action == "tfidf":
        run_tfidf(args.output)
    elif args.action == "validate":
        validate(args.output)
    else:
        run_gpu(args.output, args.action, args.cache, args.batch_size)
