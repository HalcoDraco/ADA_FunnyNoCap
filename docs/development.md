# Development and reproduction

The main, executed submission notebook is [results.ipynb](../results.ipynb). It covers the data audit
and Chapters 1–3. The working notebooks of Pablo, Nathan and Zhiqian remain under `notebooks/`; Pablo's
and Nathan's old cache paths and GPT-2 results are not the current pipeline.

## Run with prepared features

Use a configured Python 3.12 environment (3.11 also reproduces the saved outputs). The lighter `requirements-analysis.txt` lists the CPU analysis
packages, without Torch or CUDA. Install dependencies only in a dedicated environment; do not modify
an environment used by other experiments. No notebook cell installs packages.

1. Extract the course archive so CSVs, images and metadata are at `data/raw/course/data/`,
   `data/raw/course/images/` and `data/raw/course/contests.json`.
2. Restore the prepared `gpu_bundle.zip` inside `data/interim/`, yielding `data/interim/gpu_bundle/`.
3. To reuse surface features without configuring spaCy, also copy
   `data/interim/project/surface_features.parquet` from the working analysis. The notebook can instead
   recompute these features with wordfreq, VADER and a locally installed spaCy `en_core_web_sm` model.
   Configure that small English model outside the notebook if necessary; no automatic download occurs.
4. Open `results.ipynb` with the correct Python kernel and Run All. Leave
   `BUILD_MISSING_FEATURES = False`.

The saved notebook is readable with its outputs even without local data. Re-execution requires the
course data and prepared features, or the explicit rebuild path below. There is no public download URL
for our private bundle; team members must transfer the files rather than assume Git contains them.
The course dataset is not redistributed in the repository.

## What each folder contains

| Path | Contents |
|---|---|
| `data/raw/` | Untouched course files, pinned annotations and provenance manifest; ignored by Git |
| `data/interim/gpu_bundle/inputs/` | Per-cartoon captions, stable IDs, counts and human descriptions |
| `data/interim/gpu_bundle/results/minilm/` | Original 384-dimensional caption vectors |
| `data/interim/gpu_bundle/results/clip/` | Original 512-dimensional text/image vectors and alignment scores |
| `data/interim/gpu_bundle/results/lm/` | SmolLM2-135M scores and truncation flags |
| `data/interim/project/` | Input-keyed CPU neighbour/hierarchy/prediction caches and surface features |
| `data/lexicon/` | Frozen Chapter 3 topic lexicon, draft rules and validation sample (tracked) |
| `data/raw/wikipedia/` | Cached Wikipedia responses for Chapter 3; ignored by Git |
| `reports/figures/project/` | Thirteen PNG/SVG figures, including the dataset diagram |
| `reports/review/semantic_families_review.csv` | Outcome-blind family examples; human annotations pending |
| `src/models/project_analysis.py` | CPU analysis, family sensitivity, within-family regression, held-out prediction and Chapter 3 comparisons |
| `src/models/world.py`, `src/data/wikipedia.py` | Chapter 3 lexicon tagging and cached Wikipedia fetchers |
| `src/utils/project_plots.py` | Consistent Seaborn/Matplotlib figures |
| `src/models/gpu_preparation.py` | Optional, resumable model-feature builder |
| `.local/` | Private execution archives and old personal draft; explicitly ignored by Git |

Arrays follow the exact row order of the corresponding input Parquet. Scalar tables join by
`caption_id` (`file:source_row`), never text. Each model stage records the pinned model revision,
input fingerprint and scoring limits in `complete.json`. Vectors remain float32 without dimension
truncation. The bundle contains 137,879 usable captions and all 22 selected images.

## Rebuild missing model features (explicit opt-in)

The notebook can call `src/models/gpu_preparation.py` when `BUILD_MISSING_FEATURES = True`.
This path needs course data, pinned human annotations and a separately configured NVIDIA CUDA
PyTorch environment, Sentence Transformers, Transformers, Hugging Face Hub and ftfy. Test the existing
Torch/CUDA combination first. Do not reinstall Torch, upgrade a driver, or run the full legacy
`pip_requirements.txt` inside a working/shared environment. No package changes are performed by the builder. Missing human scene descriptions are detected before any model worker starts.

If the additional annotations are absent, `src/scripts/download_v3_sources.py` downloads the pinned
sources described in the provenance manifest. The course extraction helper is
`src/scripts/prepare_course_data.py`; its ZIP deletion option is optional.

Missing contests/stages are computed and saved independently. Existing model caches are preserved;
new weights are temporary and released after each model worker. CLIP uses a pinned safetensors
revision. On the reported A100 run, MiniLM took about 2 minutes, CLIP 14 minutes and SmolLM2 about an
hour; these are observed approximate timings, not runtime guarantees.

## Chapter 3 data

Chapter 3 needs no model. It reads the frozen lexicon `data/lexicon/world_topics_v1.json`, the draft
lexicon and the validation sample in the same folder, and the official dates in
`data/raw/nextml/nyc_winners2.json` (`src/scripts/download_v3_sources.py`). Pageviews for the topic
articles come from the Wikimedia REST API through `src/data/wikipedia.py`. They are cached in
`data/raw/wikipedia/`, so only the first run needs internet (about one minute). The full exploration that
built the lexicon is `notebooks/zhiqian_ch3_world_eda.ipynb`; its first run crawls about 25 minutes of
Wikipedia data. The validation labels are an LLM draft until `label_check` is filled by a person.

## CPU analysis and semantic review

Neighbours are computed in blocks. One cosine average-linkage hierarchy per cartoon is saved and
reused at three outcome-blind cuts: the 75th/90th/97th percentiles of an equal-cartoon nearest-neighbour
sample. The primary similarity anchor is 0.878 (distance 0.122) in this run. These are provisional
resolutions, not calibrated probabilities of sharing a joke. Human review is still required.

On the local pilot, full hierarchies took about 2–21 seconds per cartoon, with one CPU thread. The
method still has quadratic memory growth and should not be extrapolated to arbitrary larger contests.
The recorded versions, execution time and completion checks are in `reports/execution_summary.json`.
Do not delete raw data to force a rerun; remove only the relevant CPU cache when its method changes.

The neighbour analysis also checks 5, 10 and 20 neighbours and partial rank correlations adjusted for word count.
These checks use saved vectors and never rerun the encoders. The primary grouping retains 13,234 captions in non-singleton families. Chapter 2 applies to that
selected subset. Regression uncertainty is cartoon-clustered; predictive comparisons hold out whole
cartoons and learn clipping/scaling/vocabulary on training cartoons only. Pair outcomes are crowd
ratings, not editorial winners. Historical report numbers are not substituted into this run.

Tests for the new CPU analysis are in `tests/test_project_analysis.py`; existing wording and loader
tests remain relevant. No GPU or model downloads are needed for these analysis checks.
