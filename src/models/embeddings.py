"""Pretrained encoders used only as feature extractors, with an on-disk cache.

Caches are keyed by a hash of the inputs, so a changed caption list never reuses stale
vectors. Default cache directory: ``data/interim/embeddings`` (gitignored).
"""

import hashlib
import os
from functools import lru_cache

import numpy as np

MINILM = "sentence-transformers/all-MiniLM-L6-v2"
CLIP = ("ViT-L-14-quickgelu", "openai")  # OpenAI weights need QuickGELU (plain ViT-L-14 mismatches)
CACHE = os.path.join("data", "interim", "embeddings")


def _device():
    import torch
    return "cuda" if torch.cuda.is_available() else "cpu"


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


def encode_texts(texts, model_name=MINILM, cache_dir=CACHE, batch_size=512):
    """L2-normalised sentence embeddings, shape (n, d)."""
    texts = list(texts)

    def compute():
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(model_name, device=_device())
        return model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                            convert_to_numpy=True, show_progress_bar=False).astype(np.float32)

    tag = model_name.split("/")[-1]
    return _cached(_cache_file(cache_dir, tag, texts), compute)


@lru_cache(maxsize=2)
def _clip(arch, pretrained):
    import open_clip
    device = _device()
    model, _, preprocess = open_clip.create_model_and_transforms(
        arch, pretrained=pretrained, device=device, precision="fp16" if device == "cuda" else "fp32")
    model.eval()
    return model, preprocess, open_clip.get_tokenizer(arch), device


def clip_encode_images(paths, clip=CLIP):
    """L2-normalised CLIP image embeddings, shape (len(paths), d)."""
    import torch
    from PIL import Image
    model, preprocess, _, device = _clip(*clip)
    dtype = torch.float16 if device == "cuda" else torch.float32  # matches the model precision
    batch = torch.stack([preprocess(Image.open(p).convert("RGB")) for p in paths]).to(device, dtype)
    with torch.no_grad():
        emb = model.encode_image(batch)
    return (emb / emb.norm(dim=-1, keepdim=True)).float().cpu().numpy()


def clip_encode_texts(texts, clip=CLIP, cache_dir=CACHE, batch_size=512):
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
