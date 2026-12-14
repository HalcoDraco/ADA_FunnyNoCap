"""Feature-storage and loss-batching regressions without downloading model weights."""

from types import SimpleNamespace

import numpy as np
import pytest

from src.models.corpus_features import _precision
from src.models.gpu_preparation import _save_array, _signature, token_losses


def test_storage_precision_preserves_cosines_and_legacy_defaults(tmp_path):
    vectors = np.random.default_rng(42).normal(size=(100, 384)).astype("float32")
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    path = tmp_path / "vectors.npy"
    _save_array(path, vectors, "float16")
    assert np.load(path).dtype == np.float16
    assert _precision(vectors)["max_cosine_error"] < .0001
    _save_array(path, vectors)
    assert np.load(path).dtype == np.float32
    old = {"fingerprint": "test"}
    assert _signature(old, "minilm")["storage"] == "float32"
    assert "pipeline" not in _signature(old, "minilm")
    new = {**old, "storage": "float16", "pipeline": "ada-p3-features-v1"}
    assert _signature(new, "minilm")["storage"] == "float16"


def test_larger_logit_chunks_keep_caption_token_losses_and_order():
    torch = pytest.importorskip("torch")
    torch.manual_seed(42)
    embedding = torch.nn.Embedding(20, 8)
    projection = torch.nn.Linear(8, 20)

    class Tokenizer:
        bos_token_id = 0

        def __call__(self, text, **kwargs):
            return {"input_ids": [1 + ord(ch) % 19 for ch in text]}

    class Model:
        def base_model(self, input_ids, **kwargs):
            return SimpleNamespace(last_hidden_state=embedding(input_ids))

        def get_output_embeddings(self):
            return projection

    texts = ["A longer caption", "Short", "Something else", "The end!"]
    contexts = ["A drawing", "", "Another scene", ""]
    small, flags = token_losses(Model(), Tokenizer(), texts, contexts, "cpu", 2, 3)
    large, large_flags = token_losses(Model(), Tokenizer(), texts, contexts, "cpu", 3, 2048)
    assert flags == large_flags == [False] * 4
    for text, a, b in zip(texts, small, large):
        assert len(a) == len(" " + text)
        np.testing.assert_allclose(a, b, atol=1e-6, rtol=1e-6)
