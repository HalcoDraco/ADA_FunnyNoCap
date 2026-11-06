"""Cached encoding utilities retained from the initial exploration.

The main P2 workflow uses the pinned MiniLM, CLIP-B/32 and SmolLM2 stages in
``src.models.gpu_preparation``; these earlier encoder entry points are not called by it.

Caches are keyed by a hash of the inputs, so a changed caption list never reuses stale
vectors. Default cache directory: ``data/interim/embeddings`` (gitignored).
"""

import hashlib
import gc
import os
from functools import lru_cache

import numpy as np

MINILM = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISIONS = {MINILM: "1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
                   "gpt2": "607a30d783dfa663caf39e06633721c8d4cfcd7e"}
CLIP = ("ViT-L-14-quickgelu", "openai")  # OpenAI weights need QuickGELU (plain ViT-L-14 mismatches)
CLIP_REPO = "timm/vit_large_patch14_clip_224.openai"
CLIP_REVISION = "18d0535469bb561bf468d76c1d73aa35156c922b"
CACHE = os.path.join("data", "interim", "embeddings")
MODEL_CACHE = os.path.join("data", "interim", "models")


def _device():
    import torch
    if os.environ.get("ADA_DEVICE"):
        return os.environ["ADA_DEVICE"]
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


def _cache_file(cache_dir, tag, items):
    digest = hashlib.md5("\n".join(map(str, items)).encode()).hexdigest()[:12]
    return os.path.join(cache_dir, f"{tag}_{digest}.npy") if cache_dir else None


def _cached(path, compute):
    if path and os.path.exists(path):
        return np.load(path)
    out = compute()
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.save(path, out)
    return out


def encode_texts(texts, model_name=MINILM, cache_dir=CACHE, batch_size=128):
    """L2-normalised sentence embeddings, shape (n, d)."""
    texts = list(texts)

    def compute():
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(model_name, device=_device(), cache_folder=MODEL_CACHE,
                                    revision=MODEL_REVISIONS.get(model_name))
        out = model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                           convert_to_numpy=True, show_progress_bar=False).astype(np.float32)
        del model
        gc.collect()
        if _device() == "mps":
            import torch
            torch.mps.empty_cache()
        return out

    tag = model_name.split("/")[-1]
    return _cached(_cache_file(cache_dir, tag, texts), compute)


@lru_cache(maxsize=2)
def _clip(arch, pretrained):
    import open_clip
    from huggingface_hub import hf_hub_download
    device = _device()
    if (arch, pretrained) == CLIP:
        pretrained = hf_hub_download(CLIP_REPO, "open_clip_model.safetensors",
                                    revision=CLIP_REVISION, cache_dir=MODEL_CACHE)
    model, _, preprocess = open_clip.create_model_and_transforms(
        arch, pretrained=pretrained, device=device, precision="fp16" if device == "cuda" else "fp32",
        cache_dir=MODEL_CACHE)
    model.eval()
    return model, preprocess, open_clip.get_tokenizer(arch), device


def clip_encode_images(paths, clip=CLIP, batch_size=4):
    """L2-normalised CLIP image embeddings, shape (len(paths), d)."""
    import torch
    from PIL import Image
    model, preprocess, _, device = _clip(*clip)
    dtype = torch.float16 if device == "cuda" else torch.float32  # matches the model precision
    chunks = []
    with torch.no_grad():
        for start in range(0, len(paths), batch_size):
            batch = torch.stack([preprocess(Image.open(p).convert("RGB"))
                                 for p in paths[start:start + batch_size]]).to(device, dtype)
            emb = model.encode_image(batch)
            chunks.append((emb / emb.norm(dim=-1, keepdim=True)).float().cpu().numpy())
    return np.concatenate(chunks)


def clip_encode_texts(texts, clip=CLIP, cache_dir=CACHE, batch_size=64):
    """L2-normalised CLIP text embeddings, shape (n, d) (texts truncated to 77 tokens)."""
    import torch
    texts = list(texts)

    def compute():
        model, _, tokenizer, device = _clip(*clip)
        chunks = []
        with torch.no_grad():
            for start in range(0, len(texts), batch_size):
                emb = model.encode_text(tokenizer(texts[start:start + batch_size]).to(device))
                chunks.append((emb / emb.norm(dim=-1, keepdim=True)).float().cpu().numpy())
        return np.concatenate(chunks)

    return _cached(_cache_file(cache_dir, "clip-" + "-".join(clip), texts), compute)


def clip_similarity(captions, image_paths, clip=CLIP, cache_dir=CACHE):
    """Cosine similarity between each caption and its own image (``image_paths[i]``).

    Raw CLIP similarities carry image-specific offsets ("hubness"), so compare them only
    within a cartoon (e.g. after z-scoring per cartoon).
    """
    text = clip_encode_texts(captions, clip, cache_dir)
    paths = np.asarray(image_paths)
    unique = list(dict.fromkeys(paths))
    images = clip_encode_images(unique, clip)
    position = {p: i for i, p in enumerate(unique)}
    return np.einsum("nd,nd->n", text, images[[position[p] for p in paths]])
