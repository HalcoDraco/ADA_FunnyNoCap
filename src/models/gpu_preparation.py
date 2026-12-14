"""Pinned model specifications, feature signatures and bounded token scoring."""

import hashlib
import json
from pathlib import Path

MODELS = {
    "minilm": ("sentence-transformers/all-MiniLM-L6-v2", "1110a243fdf4706b3f48f1d95db1a4f5529b4d41", 22_713_216, 384),
    "clip": ("openai/clip-vit-base-patch32", "b527df4b30e5cc18bde1cc712833a741d2d8c362", 151_277_313, 512),
    "lm": ("HuggingFaceTB/SmolLM2-135M", "93efa2f097d58c2a74874c7e644dbc9b0cee75a2", 134_515_008, None),
}


def _json(path, value):
    path = Path(path)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(value, indent=2) + "\n")
    temp.replace(path)


def _sha(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _signature(part, stage):
    signature = dict(version=1, input=part["fingerprint"], stage=stage,
                model=list(MODELS[stage]),
                target_limit=256, context_limit=256, storage=part.get("storage", "float32"))
    if "pipeline" in part:
        signature["pipeline"] = part["pipeline"]
    return signature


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


def _save_array(path, array, dtype="float32"):
    import numpy as np
    temp = Path(str(path) + ".tmp")
    with temp.open("wb") as handle:
        np.save(handle, np.asarray(array, dtype=dtype))
    temp.replace(path)


def token_losses(model, tokenizer, texts, contexts, device, batch_size=16, logit_chunk_size=64):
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
            for offset in range(0, len(targets), logit_chunk_size):
                logits = model.get_output_embeddings()(hidden[offset:offset + logit_chunk_size]).float()
                values.append(torch.nn.functional.cross_entropy(logits, targets[offset:offset + logit_chunk_size],
                              reduction="none").cpu().numpy())
            values = np.concatenate(values)
        for i, loss in zip(batch, np.split(values, np.cumsum([len(pairs[i][1]) for i in batch])[:-1])):
            losses[i] = loss
    return losses, [p[2] for p in pairs]
