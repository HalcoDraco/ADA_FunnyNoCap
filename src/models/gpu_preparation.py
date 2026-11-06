"""Resumable feature preparation for the GPU notebook. Models run in isolated processes."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

MODELS = {
    "minilm": ("sentence-transformers/all-MiniLM-L6-v2", "1110a243fdf4706b3f48f1d95db1a4f5529b4d41", 22_713_216, 384),
    "clip": ("openai/clip-vit-base-patch32", "b527df4b30e5cc18bde1cc712833a741d2d8c362", 151_277_313, 512),
    "lm": ("HuggingFaceTB/SmolLM2-135M", "93efa2f097d58c2a74874c7e644dbc9b0cee75a2", 134_515_008, None),
}
_active = None


def _json(path, value):
    path = Path(path)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(value, indent=2) + "\n")
    temp.replace(path)


def _sha(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def prepare_data(output, scope="uniform", cartoons=None, limit=None, raw="data/raw", seed=42):
    """Export one contest at a time, using curated image IDs and the existing loaders."""
    import numpy as np
    import pandas as pd
    from PIL import Image
    from src.data.nextml import (UNIFORM, EXTRA_UNIFORM, cartoon_path, list_summaries,
                                 load_descriptions, read_summary, summary_path)
    from src.utils.stats import zscore_within
    from src.utils.text import has_text, n_words

    if scope not in {"uniform", "all", "manual"}:
        raise ValueError("scope must be uniform, all or manual")
    if limit is not None and limit < 1:
        raise ValueError("limit must be positive")
    output = Path(output).resolve()
    (output / "inputs").mkdir(parents=True, exist_ok=True)
    (output / "images").mkdir(exist_ok=True)
    curated = {int(stem.split("_")[0]): (c, stem, official) for c, (stem, official) in UNIFORM.items()}
    available = {}
    for row in list_summaries(raw).itertuples():
        if row.contest in {643, 646, 655}:  # earlier cumulative snapshots
            continue
        c, stem, official = curated.get(row.contest, (row.contest, row.file, None))
        if c in available:
            raise ValueError(f"Multiple source files for cartoon {c}; use the course ZIP to disambiguate.")
        available[c] = (stem, official, row.path)
    if scope == "uniform":
        chosen = list(UNIFORM)
    elif scope == "all":
        chosen = sorted(available)
    else:
        if not cartoons:
            raise ValueError("Provide cartoon image IDs for manual selection.")
        chosen = list(dict.fromkeys(map(int, cartoons)))
        for c in chosen:
            if c in EXTRA_UNIFORM:
                stem, official = EXTRA_UNIFORM[c]
                available[c] = (stem, official, summary_path(stem, raw))
    missing = set(chosen) - available.keys()
    if missing:
        raise ValueError(f"Unavailable cartoon IDs: {sorted(missing)}")
    hessel = Path(raw, "hessel/hessel_annotations.csv")
    if hessel.exists() and Path(raw, "nextml_legacy/descriptions.txt").exists() and list(Path(raw, "humor_in_ai").glob("*.jsonl")):
        descriptions = load_descriptions(raw)
    elif hessel.exists():
        descriptions = pd.read_csv(hessel).set_index("contest_number")
        descriptions["description"] = descriptions.image_description.fillna("") + " " + descriptions.image_uncanny_description.fillna("")
        descriptions["description_source"] = "hessel"
    else:
        descriptions = pd.DataFrame()
    parts = []
    for c in chosen:
        stem, official, source = available[c]
        frame = read_summary(source)
        original_rows = len(frame)
        frame = frame[frame.caption.map(has_text)].copy()
        frame["cartoon"], frame["official"], frame["file"] = c, official, stem
        frame["caption_id"] = stem + ":" + frame.source_row.astype(str)
        frame["n_words"] = frame.caption.map(n_words)
        frame["z"] = zscore_within(frame.score, frame.cartoon)
        frame["is_uniform"] = c in UNIFORM
        description = descriptions.loc[c, "description"] if c in descriptions.index else None
        desc_source = descriptions.loc[c, "description_source"] if c in descriptions.index else None
        frame["description"] = description if pd.notna(description) else None
        frame["description_source"] = desc_source if pd.notna(desc_source) else None
        if limit is not None and len(frame) > limit:
            frame = frame.sample(limit, random_state=seed).sort_values("source_row")
        frame = frame.reset_index(drop=True)
        if frame.empty:
            continue
        image, image_error = None, None
        source_image = Path(cartoon_path(c, raw))
        try:
            with Image.open(source_image) as im:
                im.verify()
            image = f"images/{c}.jpg"
            shutil.copy2(source_image, output / image)
        except (OSError, ValueError) as exc:
            image_error = str(exc)
        fingerprint = hashlib.sha256(pd.util.hash_pandas_object(frame, index=False).values.tobytes())
        fingerprint.update((_sha(output / image) if image else "no-image").encode())
        path = output / "inputs" / f"{c}.parquet"
        frame.to_parquet(path, index=False)
        parts.append(dict(cartoon=c, rows=len(frame), original_rows=original_rows,
                          captions=str(path.relative_to(output)), image=image, image_error=image_error,
                          fingerprint=fingerprint.hexdigest()))
    manifest = dict(version=1, scope=scope, limit=limit, seed=seed, parts=parts)
    _json(output / "manifest.json", manifest)
    pd.DataFrame(parts).to_csv(output / "contests.csv", index=False)
    return pd.DataFrame(parts)[["cartoon", "rows", "original_rows", "image_error"]]


def _parts(output):
    return json.loads(Path(output, "manifest.json").read_text())["parts"]


def _signature(part, stage):
    return dict(version=1, input=part["fingerprint"], stage=stage,
                model=list(MODELS[stage]) if stage in MODELS else "MiniLM average-linkage 0.25; k=10",
                target_limit=256, context_limit=256, storage="float32")


def _files(part, stage):
    if stage == "minilm":
        return ["text.npy"]
    if stage == "clip":
        return ["text.npy", "features.parquet", "features.csv"] + (["image.npy"] if part["image"] else [])
    return ["features.parquet", "features.csv"]


def _ready(folder, part, stage):
    marker = folder / "complete.json"
    return (marker.exists() and json.loads(marker.read_text()) == _signature(part, stage)
            and all((folder / name).exists() for name in _files(part, stage)))


def _save_array(path, array):
    import numpy as np
    temp = Path(str(path) + ".tmp")
    with temp.open("wb") as handle:
        np.save(handle, np.asarray(array, dtype=np.float32))
    temp.replace(path)


def reuse_minilm(output, project="."):
    """Reuse the existing, revision-matched MiniLM cache without loading a model."""
    import numpy as np
    import pandas as pd
    from src.models.embeddings import _cache_file
    project, output = Path(project), Path(output)
    base = project / "data/interim/wording/ch2_base.parquet"
    versions = project / "data/interim/models/model_versions.json"
    if not base.exists() or not versions.exists():
        return 0
    if json.loads(versions.read_text()).get(MODELS["minilm"][0]) != MODELS["minilm"][1]:
        return 0
    table = pd.read_parquet(base, columns=["file", "source_row", "caption"])
    cache = Path(_cache_file(str(project / "data/interim/embeddings"), "all-MiniLM-L6-v2", table.caption))
    if not cache.exists():
        return 0
    vectors = np.load(cache, mmap_mode="r")
    index = pd.MultiIndex.from_frame(table[["file", "source_row"]])
    copied = 0
    for part in _parts(output):
        folder = output / "results/minilm" / str(part["cartoon"])
        if _ready(folder, part, "minilm"):
            continue
        frame = pd.read_parquet(output / part["captions"])
        positions = index.get_indexer(pd.MultiIndex.from_frame(frame[["file", "source_row"]]))
        if (positions < 0).any() or not np.array_equal(table.caption.iloc[positions].to_numpy(), frame.caption.to_numpy()):
            continue
        folder.mkdir(parents=True, exist_ok=True)
        _save_array(folder / "text.npy", vectors[positions])
        _json(folder / "complete.json", _signature(part, "minilm"))
        copied += len(frame)
    return copied


def _cached_snapshot(stage, cache_dirs):
    from huggingface_hub.constants import HF_HUB_CACHE
    repo, revision, _, _ = MODELS[stage]
    for cache in [*cache_dirs, HF_HUB_CACHE]:
        path = Path(cache).expanduser() / ("models--" + repo.replace("/", "--")) / "snapshots" / revision
        needed = ["config.json", "tokenizer_config.json"]
        needed += ["modules.json", "1_Pooling/config.json"] if stage == "minilm" else []
        needed += ["preprocessor_config.json"] if stage == "clip" else []
        weight_files = ["model.safetensors"] if stage == "clip" else ["model.safetensors", "pytorch_model.bin"]
        weights = any((path / f).exists() for f in weight_files)
        tokens = (path / "tokenizer.json").exists() or (path / "vocab.json").exists() or (path / "vocab.txt").exists()
        if weights and tokens and all((path / f).exists() for f in needed):
            return path
    return None


def model_inventory(cache_dirs=()):
    import pandas as pd
    return pd.DataFrame([dict(stage=stage, model=spec[0], parameters=spec[2], dimensions=spec[3],
        existing_path=str(_cached_snapshot(stage, cache_dirs) or ""),
        policy="Preserve existing weights; new downloads are temporary") for stage, spec in MODELS.items()])


def cleanup():
    """Stop only this notebook's active worker; its temporary cache is removed by run_stage."""
    global _active
    if _active is not None and _active.poll() is None:
        _active.terminate()
        try:
            _active.wait(timeout=10)
        except subprocess.TimeoutExpired:
            _active.kill()
            _active.wait()
    _active = None


def run_stage(output, stage, cache_dirs=(), batch_size=32):
    """Skip finished contests, run one worker, then release its GPU and temporary weights."""
    global _active
    if stage not in {*MODELS, "structure"}:
        raise ValueError(f"Unknown stage: {stage}")
    output = Path(output).resolve()
    pending = [p for p in _parts(output)
               if not _ready(output / "results" / stage / str(p["cartoon"]), p, stage)]
    if not pending:
        print(f"{stage}: all selected contests are already saved.")
        return
    if stage != "structure":
        check = subprocess.run([sys.executable, "-c", "import torch; assert torch.cuda.is_available(), 'A CUDA GPU is required: select a GPU kernel before running model stages'; print(torch.cuda.get_device_name(0))"], capture_output=True, text=True)
        if check.returncode:
            raise RuntimeError(check.stderr.strip())
        print(check.stdout.strip(), flush=True)
    with tempfile.TemporaryDirectory(prefix="ada-model-") as temporary:
        snapshot = _cached_snapshot(stage, cache_dirs) if stage in MODELS else None
        if stage in MODELS and snapshot is None:
            from huggingface_hub import snapshot_download
            repo, revision, _, _ = MODELS[stage]
            patterns = ["*.json", "*.txt", "*.model", "model.safetensors"]
            if stage != "clip":
                patterns.append("pytorch_model.bin")
            snapshot = Path(snapshot_download(repo, revision=revision, cache_dir=temporary,
                allow_patterns=patterns))
        args = [sys.executable, "-m", "src.models.gpu_preparation", str(output), stage,
                str(snapshot or ""), str(batch_size)]
        root = str(Path(__file__).resolve().parents[2])
        env = dict(os.environ, TOKENIZERS_PARALLELISM="false", HF_HUB_OFFLINE="1",
                   PYTHONPATH=root + os.pathsep + os.environ.get("PYTHONPATH", ""))
        try:
            _active = subprocess.Popen(args, env=env)
            code = _active.wait()
            if code:
                raise subprocess.CalledProcessError(code, args)
        finally:
            cleanup()
    print(f"{stage}: worker closed; temporary weights removed; existing weights preserved.", flush=True)


def token_losses(model, tokenizer, texts, contexts, device, batch_size=16):
    """Score caption tokens only; bounded logits, no KV cache or generation."""
    import numpy as np
    import torch
    bos = tokenizer.bos_token_id if tokenizer.bos_token_id is not None else tokenizer.eos_token_id
    pairs = []
    for text, context in zip(texts, contexts):
        tail = tokenizer(" " + text.strip(), add_special_tokens=False)["input_ids"]
        head = tokenizer(context, add_special_tokens=False)["input_ids"][-256:] if context else []
        pairs.append(([bos, *head], tail[:256], len(tail) > 256))
    losses = [None] * len(pairs)
    order = sorted(range(len(pairs)), key=lambda i: len(pairs[i][0]) + len(pairs[i][1]))
    for start in range(0, len(order), batch_size):
        batch = order[start:start + batch_size]
        width = max(len(pairs[i][0]) + len(pairs[i][1]) for i in batch)
        ids = torch.full((len(batch), width), bos, dtype=torch.long, device=device)
        mask = torch.zeros_like(ids)
        scored = torch.zeros_like(ids, dtype=torch.bool)
        for row, i in enumerate(batch):
            head, tail, _ = pairs[i]
            ids[row, :len(head) + len(tail)] = torch.tensor(head + tail, device=device)
            mask[row, :len(head) + len(tail)] = 1
            scored[row, len(head) - 1:len(head) + len(tail) - 1] = True
        with torch.inference_mode():
            hidden = model.base_model(input_ids=ids, attention_mask=mask, use_cache=False,
                                      return_dict=True).last_hidden_state[scored]
            targets = torch.roll(ids, -1, dims=1)[scored]
            values = []
            for offset in range(0, len(targets), 64):
                logits = model.get_output_embeddings()(hidden[offset:offset + 64]).float()
                values.append(torch.nn.functional.cross_entropy(logits, targets[offset:offset + 64],
                              reduction="none").cpu().numpy())
            values = np.concatenate(values)
        for i, loss in zip(batch, np.split(values, np.cumsum([len(pairs[i][1]) for i in batch])[:-1])):
            losses[i] = loss
    return losses, [p[2] for p in pairs]


def _worker(output, stage, snapshot, batch_size):
    import numpy as np
    import pandas as pd
    output = Path(output)
    if stage in MODELS:
        import torch
        if not torch.cuda.is_available():
            raise RuntimeError("This feature notebook requires a CUDA GPU.")
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        if stage == "minilm":
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer(snapshot, device="cuda", local_files_only=True)
        elif stage == "clip":
            from transformers import CLIPModel, CLIPTokenizer, CLIPImageProcessor
            model = CLIPModel.from_pretrained(snapshot, dtype=dtype, local_files_only=True,
                                             use_safetensors=True).to("cuda").eval()
            tokenizer = CLIPTokenizer.from_pretrained(snapshot, local_files_only=True)
            processor = CLIPImageProcessor.from_pretrained(snapshot, local_files_only=True)
        else:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            model = AutoModelForCausalLM.from_pretrained(snapshot, dtype=dtype, local_files_only=True).to("cuda").eval()
            tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True)
    for part in _parts(output):
        folder = output / "results" / stage / str(part["cartoon"])
        if _ready(folder, part, stage):
            continue
        frame = pd.read_parquet(output / part["captions"])
        folder.mkdir(parents=True, exist_ok=True)
        features = frame[["caption_id", "cartoon", "file", "source_row"]].copy()
        if stage == "minilm":
            vectors = model.encode(frame.caption.tolist(), batch_size=batch_size,
                                   normalize_embeddings=True, show_progress_bar=True)
            _save_array(folder / "text.npy", vectors)
        elif stage == "clip":
            chunks = []
            clipped = []
            with torch.inference_mode():
                for start in range(0, len(frame), batch_size):
                    texts = frame.caption.iloc[start:start + batch_size].tolist()
                    lengths = tokenizer(texts, truncation=False, verbose=False)["input_ids"]
                    clipped.extend(len(ids) > 77 for ids in lengths)
                    tokens = tokenizer(texts,
                                       padding=True, truncation=True, max_length=77, return_tensors="pt").to("cuda")
                    pooled = model.text_model(**tokens).pooler_output
                    chunks.append(torch.nn.functional.normalize(model.text_projection(pooled).float(), dim=-1).cpu().numpy())
                vectors = np.concatenate(chunks)
                _save_array(folder / "text.npy", vectors)
                features["clip_sim"] = np.nan
                features["clip_truncated"] = clipped
                if part["image"]:
                    from PIL import Image
                    with Image.open(output / part["image"]) as image:
                        pixels = processor(images=image.convert("RGB"), return_tensors="pt").pixel_values.to("cuda", dtype=dtype)
                    pooled = model.vision_model(pixel_values=pixels).pooler_output
                    image_vector = torch.nn.functional.normalize(model.visual_projection(pooled).float(), dim=-1).cpu().numpy()
                    _save_array(folder / "image.npy", image_vector)
                    features["clip_sim"] = vectors @ image_vector[0]
        elif stage == "lm":
            import re
            texts = frame.caption.tolist()
            alone, truncated = token_losses(model, tokenizer, texts, [""] * len(frame), "cuda", batch_size)
            bare = [re.sub(r"[\W_]+$", "", text) or text for text in texts]
            ending, end_truncated = token_losses(model, tokenizer, bare, [""] * len(frame), "cuda", batch_size)
            features["surprisal"] = [x.mean() for x in alone]
            features["end_surprisal"] = [np.nan if cut else (x[-1] - x[:-1].mean() if len(x) > 1 else 0.)
                                         for x, cut in zip(ending, end_truncated)]
            features["lm_truncated"] = truncated
            features["lm_tokens"] = [len(x) for x in alone]
            features["scene_fit"] = np.nan
            available = frame.description.notna() & frame.description.ne("")
            if available.any():
                positions = np.flatnonzero(available)
                scene, _ = token_losses(model, tokenizer, frame.caption[available].tolist(),
                    (frame.description[available] + "\nCaption:").tolist(), "cuda", batch_size)
                features.loc[available, "scene_fit"] = [alone[i].mean() - value.mean() for i, value in zip(positions, scene)]
        else:
            from sklearn.cluster import AgglomerativeClustering
            from sklearn.metrics.pairwise import cosine_similarity
            mini = output / "results/minilm" / str(part["cartoon"])
            if not _ready(mini, part, "minilm"):
                raise ValueError("Run the MiniLM stage before structure.")
            vectors = np.load(mini / "text.npy", mmap_mode="r")
            n, k = len(frame), min(10, len(frame) - 1)
            labels = AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average",
                         distance_threshold=.25).fit_predict(vectors) if n > 1 else np.zeros(1, dtype=int)
            features["cluster"] = (int(part["cartoon"]) << 32) + labels.astype(np.int64)
            density = np.full(n, np.nan, dtype=np.float32)
            for start in range(0, n, 256):
                stop = min(start + 256, n)
                similarity = cosine_similarity(vectors[start:stop], vectors)
                similarity[np.arange(stop - start), np.arange(start, stop)] = -np.inf
                if k:
                    density[start:stop] = np.partition(similarity, -k, axis=1)[:, -k:].mean(axis=1)
            features["density"] = density
        if stage != "minilm":
            features.to_parquet(folder / "features.parquet", index=False)
            features.to_csv(folder / "features.csv", index=False)
        _json(folder / "complete.json", _signature(part, stage))
        print(f"{stage}: cartoon {part['cartoon']} saved ({len(frame):,} captions)", flush=True)


def status(output):
    import pandas as pd
    output = Path(output)
    return pd.DataFrame([dict(cartoon=p["cartoon"], captions=p["rows"],
        **{s: _ready(output / "results" / s / str(p["cartoon"]), p, s)
           for s in [*MODELS, "structure"]}) for p in _parts(output)])


def export_tables(output):
    """Join only complete, matching stages by caption ID; export one table per cartoon."""
    import pandas as pd
    output = Path(output)
    target = output / "tables"
    target.mkdir(exist_ok=True)
    for part in _parts(output):
        frame = pd.read_parquet(output / part["captions"])
        for stage in ["clip", "lm", "structure"]:
            folder = output / "results" / stage / str(part["cartoon"])
            if _ready(folder, part, stage):
                values = pd.read_parquet(folder / "features.parquet")
                columns = ["caption_id", *[c for c in values if c not in frame]]
                frame = frame.merge(values[columns], on="caption_id", validate="one_to_one", how="left")
        frame.to_parquet(target / f"{part['cartoon']}.parquet", index=False)
        frame.to_csv(target / f"{part['cartoon']}.csv", index=False)
    status(output).to_csv(output / "status.csv", index=False)


def pack_results(output):
    """Include inputs, images and results; model caches are always outside this folder."""
    output = Path(output).resolve()
    archive = output.parent / (output.name + ".zip")
    paths = [output / "manifest.json", output / "contests.csv", output / "status.csv"]
    for part in _parts(output):
        paths.append(output / part["captions"])
        if part["image"]:
            paths.append(output / part["image"])
        for stage in [*MODELS, "structure"]:
            folder = output / "results" / stage / str(part["cartoon"])
            if _ready(folder, part, stage):
                paths.extend(folder / name for name in [*_files(part, stage), "complete.json"])
        paths.extend(output / "tables" / f"{part['cartoon']}.{suffix}" for suffix in ["csv", "parquet"])
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as handle:
        for path in paths:
            if path.is_file():
                handle.write(path, path.relative_to(output.parent))
    return archive


if __name__ == "__main__":
    _worker(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]))
