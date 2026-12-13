---
pretty_name: New Yorker Caption Contest — Reproducible Features
language:
  - en
license: cc-by-nc-4.0
size_categories:
  - 1M<n<10M
annotations_creators:
  - machine-generated
  - crowdsourced
source_datasets:
  - jmhessel/newyorker_caption_contest
  - yguooo/newyorker_caption_ranking
tags:
  - humor
  - embeddings
  - multimodal
  - new-yorker
  - fp16
  - reproducibility
  - ada-2026
configs:
  - config_name: contests
    data_files:
      - split: corpus
        path: metadata/contests.parquet
---

# New Yorker Caption Contest — Reproducible Features

Frozen model features for **2,279,945 captions in 382 caption pools**, prepared by
**ThatsFunnyNoCap**, an EPFL CS-401 Applied Data Analysis 2026 student team.

This release lets readers reproduce our analyses without downloading model weights or
running GPU inference. It is a derived feature release, not a new edition of the original
cartoon/caption corpus. Project code and the main notebook are in the
[project repository](https://github.com/epfl-ada/ada2026-ada-2026-project-group-33).
The feature archive preserves the folder structure expected by `results.ipynb`.

**Where are the embeddings?** The table above is a **382-row contest inventory**, not a
caption table. Open **Files and versions → `ada_features_fp16_v1.zip`** for the actual
arrays and feature tables. For example, `results/minilm/636/text.npy` has one 384-dimensional
vector per caption in `inputs/636.parquet`, in exactly that row order. CLIP vectors and
language scores are in their own `results/clip/` and `results/lm/` folders.

**What about text?** Submitted captions and cartoon files are recovered from your original
inputs with the included hash-checked restorer; scene descriptions and rating metadata
are included. In the current project notebook, `DOWNLOAD_FEATURES = True` restores missing
features automatically. Both download and model-building options are **False by default**.
Complete local features are reused; no model is needed for loading them.

## Download and use

Release **v1.0** contains:

- `ada_features_fp16_v1.zip`: neural vectors, scalar features, sparse TF-IDF and caption indices.
- `restore_inputs.py`: standalone restoration utility, using pandas and PyArrow; no models.
- `metadata/contests.parquet`: the 382-row inventory shown in the Hub viewer.
- `release.json`: archive hash, source/model revisions and release provenance.
- `reports/`: the storage-precision check and feature-generation report.

The viewer's `corpus` split is an inventory, **not a training/test split**.

In a clean project checkout, with `huggingface_hub`, pandas and PyArrow available:

```python
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
from huggingface_hub import hf_hub_download

repo = "thatsfunnynocap/newyorker-caption-features"
release_file = hf_hub_download(repo, "release.json", repo_type="dataset", revision="v1.0")
release = json.loads(Path(release_file).read_text())
archive = hf_hub_download(repo, release["archive"], repo_type="dataset", revision="v1.0")
with open(archive, "rb") as handle:
    assert hashlib.file_digest(handle, "sha256").hexdigest() == release["archive_sha256"]
target = Path("data/interim/corpus_bundle")
target.mkdir(parents=True, exist_ok=True)
with ZipFile(archive) as handle:
    handle.extractall(target)
helper = hf_hub_download(repo, "restore_inputs.py", repo_type="dataset", revision="v1.0")
print("Restoration utility:", helper)
```

Extract into a fresh target directory. The original submitted caption strings and cartoon
files are **omitted** from this distribution. To run the project's complete notebook,
first restore the original course files under `data/raw/course/data/` and
`data/raw/course/images/`. The separate `540_Random.csv` belongs under
`data/raw/nextml/summaries/`; its pinned source is recorded below.

Run the downloaded utility from the project root, replacing the helper path with the one printed above:

```bash
python /path/to/restore_inputs.py restore --bundle data/interim/corpus_bundle --raw data/raw
```

The utility selects original source rows, collapses Unicode whitespace and checks every
caption's SHA256 before restoring text. It copies available drawings from the local raw
inputs and recovers the original manifest, preserving the analysis cache keys. Then run
the main notebook with **`BUILD_MISSING_FEATURES = False`**. Statistical analyses run on
the CPU and cache their results; an uncached first analysis takes longer than reopening
prepared results. Missing surface features require the locally installed spaCy English
model documented in the project reproduction guide.

## Coverage and preparation

| Source group | Caption pools | Usable captions |
|---|---:|---:|
| Approximately uniform exposure | 22 | 137,879 |
| Predominantly uneven exposure | 359 | 2,137,591 |
| Random sampling · Contest 540 | 1 | 4,475 |
| Total | 382 | 2,279,945 |

The course archive has 384 CSV exports. Three verified later cumulative snapshots replace
earlier exports (643→644, 646→647, 655→656); after replacement, 146 non-text rows are
removed. This leaves 381 course pools. Repeated submissions within an export remain
separate observations. Ratings and exposure are recomputed from the three vote counts;
single-vote standard errors remain missing. Text, votes and scene descriptions are not imputed.

The first two groups describe **observed exposure**, not verified allocation algorithms.
Source labels such as `lil-KLUCB` remain provenance rather than proof of a particular
policy throughout every run. The 540 source is labelled `Random`: captions were selected
for rating randomly, which can yield approximately even exposure without identical vote
counts. P2 analysed the 22 approximately uniform-exposure pools; P3 extends Chapters 1–2
to all groups and keeps rating comparisons separate. Chapter 3 retains its dated window.
The pinned v1.0 payload is unchanged; the current viewer and project loaders use these
clearer group names while preserving the historical source metadata and all feature values.

Each vector row follows its pool's `inputs/<cartoon>.parquet` exactly. `caption_id` combines
the source filename and original zero-based row. **Do not sort the index separately from
the arrays.** `cartoon`, source export number and the magazine's official contest number
can differ; use the manifest and source register rather than infer their mapping.

## Features and formats

| Component | Frozen model / method | Parameters | Output |
|---|---|---:|---|
| Semantic text vectors | sentence-transformers/all-MiniLM-L6-v2 | 22,713,216 | `(n, 384)` FP16 NumPy |
| Text and image vectors | openai/clip-vit-base-patch32 | 151,277,313 | `(n, 512)` text and `(1, 512)` image FP16 NumPy |
| Language scores | HuggingFaceTB/SmolLM2-135M Base | 134,515,008 | Three scalar scores in Parquet/CSV |
| Lexical baseline | Per-pool TF-IDF, unigrams/bigrams, sublinear TF, L2 normalisation | — | Float32 sparse CSR `.npz`, vocabulary JSON, IDF `.npy` |

All neural models are pretrained and frozen. No neural model is fine-tuned on the ratings;
no model weights are redistributed. Exact revisions are in `release.json` and the stage markers.

The language scores are `surprisal` (mean caption-token negative log likelihood),
`end_surprisal` (final-token loss relative to earlier tokens, after trailing punctuation is
removed) and `scene_fit` (reduction in mean caption loss when conditioned on a scene
description). Token counts and truncation flags accompany them. CLIP's context is limited
to 77 tokens; the LM pipeline uses 256-token target/context limits.

```text
corpus_bundle/
├── manifest.json, sources.parquet, contests.csv
├── inputs/<cartoon>.parquet            IDs, caption hash, counts, ratings and provenance
└── results/
    ├── minilm/<cartoon>/text.npy
    ├── clip/<cartoon>/text.npy, image.npy, features.parquet
    ├── lm/<cartoon>/features.parquet
    └── tfidf/<cartoon>/matrix.npz, vocabulary.json, idf.npy
```

Stage directories also contain completion markers, scalar CSV equivalents where applicable
and storage-precision diagnostics. Arrays are normalised before storage; load/cast to
float32 and renormalise for cosine calculations. The hierarchy uses float64 cosine
distances. These arithmetic choices do not require a second stored vector bundle.

## Precision and provenance

FP16 halves text-vector storage. A storage-only comparison casts the **same P2 FP32
vectors** to FP16, using 100 anchors per original drawing (2,200 per model):

| Model | Largest checked cosine change | Mean top-10 neighbour overlap |
|---|---:|---:|
| MiniLM | 0.000082 | 99.99% |
| CLIP | 0.000247 | 99.86% |

This checks storage rounding, not equivalence of different inference precisions or every
possible clustering assignment. The generation run used one A100 40GB: about 5 minutes
for MiniLM, 17 for CLIP and 52 for LM scores. MiniLM inference used FP32; CLIP/LM used
BF16. Scalars retain their computed precision. Input/model signatures, SHA256 checksums
and the runtime summary are included. The dataset card summarises the distribution;
the archive's validation report describes the original complete local bundle.

## Sources, intended use and limitations

The original ratings/captions come from the course's copy of
[NextML](https://nextml.github.io/caption-contest-data/).
The extra [540_Random.csv](https://github.com/nextml/caption-contest-data/blob/6f5066fbe382ca4fd36f468784170d54fc473fd6/summaries/540_Random.csv)
is pinned to NextML revision `6f5066fbe382ca4fd36f468784170d54fc473fd6`.
Scene descriptions are retained with attribution and provenance: 249 pools use human
annotations from [Hessel et al.](https://huggingface.co/datasets/jmhessel/newyorker_caption_contest)
at `d81cbab7d0392708d5371d3a4960e69261824db4`, and 131 use source-provided GPT-4o
descriptions from [Zhang et al.](https://huggingface.co/datasets/yguooo/newyorker_caption_ranking)
at `1cd70477b6a99a473690a25a2fed359f75184c64`. Two pools lack descriptions.

- Use these features for non-commercial research on the observed, filtered submissions.
  Crowd ratings are not objective humour labels or the magazine's official winners.
- The original sample's exposure is approximately even, not a proven uniform allocation
  mechanism. Other pools show a strong exposure/rating association. Standardisation and
  precision weighting do not remove selection; analyse source groups separately where relevant.
- Fit TF-IDF anew on training drawings for held-out prediction. The included per-pool
  matrices are for descriptive analysis, not a training-only prediction vocabulary.
- Image 890 is unavailable, and pools 605/607 share identical image bytes. Their captions
  remain in text-only features. Image links outside the curated reference are provisional;
  having an image vector does not establish a semantically verified image/caption pairing.
- Scene-dependent scores are missing where scenes are unavailable. Missing values should
  not be silently filled. Human and generated descriptions have different provenance.
- Semantic families are not ground-truth shared punchlines. Their human review remains
  separate from releasing embeddings. The source data can contain stereotypes or offensive
  material, and pretrained models may have encountered public contest captions during training.

## Attribution and licence

The team's original feature/index contributions and accompanying documentation are
released under **CC BY-NC 4.0**, consistent with the non-commercial use stated by NextML.
Third-party rights remain with their respective owners. This release does not grant rights
over the original submitted captions, cartoons or model weights. Hessel's contributed
annotations are labelled CC BY 4.0; the Zhang dataset is labelled CC BY-NC 4.0. Retain
those attributions and applicable source terms when using the included scene annotations.

Please cite the upstream dataset and annotations as well as this feature release:

- Zhang et al. (2024), [*Humor in AI: Massive Scale Crowd-Sourced Preferences and Benchmarks for Cartoon Captioning*](https://arxiv.org/abs/2406.10522).
- Jain, Jamieson, Mankoff, Nowak and Sievert (2020), [*The New Yorker Cartoon Caption Contest Dataset*](https://nextml.github.io/caption-contest-data/).
- Hessel et al. (2023), [*Do Androids Laugh at Electric Sheep?*](https://aclanthology.org/2023.acl-long.41/).
- Model cards: [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2),
  [CLIP](https://huggingface.co/openai/clip-vit-base-patch32),
  [SmolLM2](https://huggingface.co/HuggingFaceTB/SmolLM2-135M).

```bibtex
@misc{thatsfunnynocap2026features,
  author = {{ThatsFunnyNoCap}},
  title = {New Yorker Caption Contest: Reproducible Features},
  year = {2026},
  url = {https://huggingface.co/datasets/thatsfunnynocap/newyorker-caption-features},
  note = {Version 1.0; EPFL CS-401 Applied Data Analysis student project}
}
```
