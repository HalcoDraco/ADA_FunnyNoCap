# Reproducing the analysis

Open `results.ipynb` for the data audit and Chapters 1–3. Section 0 prepares **2,275,470
usable course captions in 381 retained pools**, plus the separate 4,475-caption random
check from contest 540. Chapters 1–2 analyse all 382 pools, separating rating results by
source group. Chapter 3 first studies the 22-drawing news window of 2018–19 (137,879 captions),
then reads the saved results of its 2016–2024 extension (378 contests; see
[Chapter 3 checks and extension](#chapter-3-checks-and-extension)).
Two appendices support the notebook: the visual family audit in
[notebooks/family_review.ipynb](../notebooks/family_review.ipynb) and the construction of the
2018–19 topic list in [notebooks/topic_lexicon.ipynb](../notebooks/topic_lexicon.ipynb).
Main figures are exported under `reports/figures/project/`.

Use the project root as the editor or Jupyter working directory. If you already have
the prepared inputs and the analysis environment, select that kernel and leave both
feature flags off. For a fresh checkout, follow the setup below.

## Run the analysis

1. Open a clone or an extracted copy of this project and enter its root directory.
2. Use a Python 3.12 analysis environment. If needed, create a dedicated environment:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

   The spaCy model is used to count named entities when the surface-feature cache is empty.
3. Prepare the course ZIP and the pinned auxiliary inputs:

   ```bash
   python src/scripts/prepare_course_data.py /path/to/newyorker_caption_contest.zip
   python src/scripts/download_v3_sources.py
   ```

   The feature archive needs the original caption rows and drawings, including the
   separately sourced `540_Random.csv`. Section 0 can run on the course data alone.
   Allow at least 12 GiB of free space for the archive, restored features and analysis
   caches, in addition to your raw data. Git ignores the data and caches.
4. Open `results.ipynb`. If the features are missing, set only
   `DOWNLOAD_FEATURES = True` and run all cells. For later runs with local features,
   leave both options off. The analysis uses the CPU and the saved embeddings.

   | Option | Default | When enabled |
   |---|---|---|
   | `DOWNLOAD_FEATURES` | `False` | Restore missing features from the pinned public release, checking archive, caption and drawing hashes |
   | `BUILD_MISSING_FEATURES` | `False` | Rebuild missing stages in a separately configured CUDA environment |

   Enable at most one. Complete local features are reused. The first Chapter 3 run
   downloads missing Wikipedia series into `data/raw/wikipedia/`. The run recomputes
   statistical summaries and reuses compatible neighbour, hierarchy and prediction caches.
   CPU results live in `data/interim/project_p3/`: all pools are processed separately,
   neighbours for 5/10/20 are calculated together, and each tree is reused for all cuts.
   Missing CPU analyses resume automatically; a clean first run is substantially slower
   than loading the prepared caches. No full-data similarity matrix is built.

## Restore individual inputs

Starting from the original course ZIP, run:

```bash
python src/scripts/prepare_course_data.py /path/to/newyorker_caption_contest.zip
```

Alternatively extract it manually so files are at `data/raw/course/data/`,
`data/raw/course/images/` and `data/raw/course/contests.json`.
Section 0 reads these files without changing them. Its first run takes about 20 seconds on
the development laptop; later runs load the prepared Parquet files after checking hashes.
It retains repeated submissions, replaces only the three verified cumulative snapshots,
recomputes ratings from category counts, and leaves SE missing for single-vote rows.

The pinned `data/raw/nextml/summaries/540_Random.csv` is needed for the full 382-pool analysis
and is fetched by `src/scripts/download_v3_sources.py` along with the scene annotations.
Missing human descriptions do not
prevent text/rating EDA; available descriptions and unresolved image links are recorded
in the source register. The extra random source stays separate from course cohorts. The labels “Approximately uniform exposure” and “Predominantly uneven exposure”
are disjoint and cover all 381 course pools; “Random sampling · Contest 540” is separate.
The first two describe observed exposure, not a recovered allocation policy. The documented
Random label describes how captions were selected for rating, not random rating values.
The immutable v1.0 archive retains its original metadata; loading translates source-group
labels without changing vectors, IDs, fingerprints, rating values or analysis assignments.

Preparation writes three ignored files under `data/interim/eda/`:

- `captions.parquet`: usable observations with source-row IDs, cohort, text and recomputed statistics.
- `sources.parquet`: every export, snapshot decisions, official IDs where verified, image checks
  and human-description availability. Image links outside the reference remain provisional.
- `corpus_inputs.json`: content hashes of source files, images, metadata and preparation code.

Changing an input or the preparation code rebuilds this cache. Missing/invalid images are
flagged rather than used to remove otherwise usable text. The model pipeline respects
these flags and records missing image and description scores explicitly.

Restore `corpus_bundle/` inside `data/interim/`. If a prepared
`data/interim/project_p3/` CPU cache is available, it avoids recomputing statistical and
surface features. It is optional and not part of the public feature archive. For a clean
first analysis, install the small English spaCy model in the dedicated environment:

```bash
python -m spacy download en_core_web_sm
```

The old `gpu_bundle/` is only needed to repeat the historical FP32 storage check; the
main P3 notebook reads its saved validation report instead.

Chapter 3 additionally needs the official dates. This command works without an existing manifest:

```bash
python src/scripts/download_v3_sources.py --dates-only
```

The official dates are pinned to a NextML revision.

### Wikipedia data

Pageviews, redirects and the daily *Current events* pages are cached in `data/raw/wikipedia/`
(git-ignored); missing entries are downloaded on first use. Pageviews are historical Wikimedia
API counts. The 212 *Current events* pages (1 October 2018 to 30 April 2019) were downloaded at
their latest revision on 5 November 2026. Their revision IDs, timestamps and SHA-1 checksums are
recorded in `data/lexicon/current_events_revisions.csv`, whose `matches_cache` column states
whether the cached text equals that revision. To rebuild and check this file:

```bash
python -m src.scripts.wikipedia_revisions --as-of 2026-11-05T15:28:56Z
```

Pass `--as-of` explicitly: without it the download time is read from the cache files'
modification times, which change if `data/raw/` is copied or unzipped. With `--as-of`, `revid`, `sha1`
and `matches_cache` are reproduced; `fetched_at` then holds that single time instead of the original
per-batch times (15:28:50–56 UTC).

An exact page version is available at
`https://en.wikipedia.org/w/index.php?oldid=<revid>&action=raw`. Only 15 of the 212 pinned
revisions date from 2018–2019; most are later clean-ups, so the pages are a retrospective record of
each day rather than the text readers saw that week.

### Chapter 3 checks and extension

The split-vote and simulated-null checks run outside the notebook. From the repository root:

```bash
python -m src.scripts.ch3_polarization_checks
```

The defaults (seed 0; 200 split-vote replicates and 200 null simulations for the main analysis, 100 each
for the robustness variants and for the by-kind run) rewrite `reports/ch3_checks/` (`summary.md`,
`summary.csv`, `formal_tests.csv`, the figure and the git-ignored `replicates.csv`) in about 7–15 minutes
on a CPU. It needs the course data and the human descriptions, but not the model features or Wikipedia.

Two further Chapter 3 checks run the same way:

```bash
python -m src.scripts.ch3_attention_test   # RQ6: caption shares vs Wikipedia views, rotation null (~3–6 min)
python -m src.scripts.ch3_placebo_check    # placebo proper nouns vs topical captions (~15 min)
```

They write `reports/ch3_checks/attention/` and `reports/ch3_checks/placebo/`. The attention test needs the
cached Wikipedia pageviews in `data/raw/wikipedia/`; the placebo check uses the frozen rules in
`data/lexicon/placebo_names_v1.json` (`--freeze` refuses to overwrite them).

**Only for rebuilding the nine-year extension.** The normal notebook reads the
committed tables. To regenerate them, run the following from the project root after setup.

```bash
python src/scripts/download_v3_sources.py --full-archive
```

This adds the 397 NextML summary CSVs and `data/raw/nextml/info-510-thru-659.yaml`
from [the fixed archive revision](https://github.com/nextml/caption-contest-data/tree/6f5066fbe382ca4fd36f468784170d54fc473fd6).
Use a fresh raw-data directory if you previously used another revision, as existing files are reused.
PyYAML reads the historical dates. The reviewed labels are in
`data/lexicon/validation_ext_sample.csv`, so the original spreadsheet is unnecessary.

The 2016–2024 extension is computed by scripts (`src/scripts/ch3x_*.py`), which write
`reports/ch3_extension/`; the notebook only reads these saved results. Its design, fixed before
any outcome was read, is in [ch3_extension_design.md](ch3_extension_design.md). The commands, in
order and with run times, are in the "Reproduce" section of the
[extension report](../reports/ch3_extension_report.md#reproduce). The extension reads NextML's
own summary files (`data/raw/nextml/summaries/`), because the course copies of contests 510–519
hold their adaptive rather than their round-robin runs.

## Rebuild model features only when required

For a full rebuild, first obtain the pinned annotations and additional sources:

```bash
python src/scripts/download_v3_sources.py
```

Then use a separately configured NVIDIA CUDA environment with PyTorch, Transformers,
Sentence Transformers, Hugging Face Hub and ftfy, and set `BUILD_MISSING_FEATURES = True`.
The [feature builder](../src/models/corpus_features.py) prepares all retained pools and
computes only incomplete MiniLM, CLIP, SmolLM2 and TF-IDF stages. Missing descriptions
leave scene-dependent measurements unavailable; they do not block text-only features.
Each stage runs in a separate process, releasing model memory on exit. Weights use a
private `.local/model-cache/`; existing weights elsewhere are untouched. The builder
never installs packages or changes drivers. `requirements.txt` covers analysis only,
not GPU configuration. Leave the flag false on the normal analysis machine.

Frozen models are MiniLM-L6-v2 (22,713,216 parameters; 384 dimensions), CLIP ViT-B/32
(151,277,313; 512-dimensional text and image vectors) and SmolLM2-135M Base
(134,515,008; three scalar scores). Revisions and input fingerprints are stored in each stage's
`complete.json`. On the all-pool A100 run, the stages took about 5, 17 and 52 minutes.
They are not repeated for normal analysis. Missing surface features require wordfreq, VADER
and a locally installed spaCy `en_core_web_sm` model; the notebook does not download it.

## Files and validation

### Features for all course data and contest 540

The completed and validated local bundle occupies about 4.90 GiB.
The generation report is `reports/corpus_feature_generation.json`.

The extended run writes to `data/interim/corpus_bundle/`. It contains 2,279,945 captions
in 382 pools, including the separate 540 replication case. The existing P2 feature bundle
remains available as the FP32 reference. Prepare the pinned auxiliary sources before
exporting the inputs:

```bash
python -m src.models.corpus_features prepare
```

In a separately configured CUDA environment, run the stages individually. Completed pools
with matching input and model signatures are reused:

```bash
python -m src.models.corpus_features minilm --cache /path/to/private/model-cache
python -m src.models.corpus_features clip --cache /path/to/private/model-cache
python -m src.models.corpus_features lm --cache /path/to/private/model-cache --batch-size 128
python -m src.models.corpus_features tfidf
python -m src.models.corpus_features validate
```

The manifest specifies the exact caption order for every pool. Neural vectors use FP16
`.npy` arrays, allowing individual pools to be memory-mapped. Scalar features retain their computed
floating-point precision in Parquet. TF-IDF uses sparse float32 CSR matrices in `.npz`, plus an IDF array
and JSON vocabulary. Its per-pool fit is intended for descriptive comparisons. Held-out
prediction still fits TF-IDF on the training cartoons in each fold.

Image-link flags and description sources travel with each pool. Missing scenes leave the
corresponding image or scene-fit feature unavailable while text features are still computed.
`checksums.json` records file hashes after validation. `environment.json` and
`execution_code_sha256.json` identify the runtime and the executed code.

`reports/fp16_storage_validation.json` compares FP16 storage with the saved P2 FP32 vectors
using 100 anchor captions per cartoon. The checked top-10 neighbour overlap is 99.99% for
MiniLM and 99.86% for CLIP. This comparison measures storage quantisation, with cosine
arithmetic performed in FP32 after loading each array. The hierarchy computes the same
cosine distances in FP64 using bounded matrix products; tests compare them with SciPy's
cosine metric. Neither choice creates a second stored vector bundle. The main notebook
contains a two-row storage/precision summary, rather than repeating model inference.
With the preserved P2 FP32 bundle available, reproduce that comparison using
`python -m src.scripts.check_fp16_storage` (CPU only; no model downloads).

### Reusing the expanded CPU analysis

`src/models/expanded_analysis.py` orchestrates per-pool neighbours, families and wording.
The notebook resumes missing CPU stages through `ensure_results()`. For separate runs:

```bash
python -m src.models.expanded_analysis neighbours
python -m src.models.expanded_analysis families
python -m src.models.expanded_analysis wording
```

Run these in order. The cache records the feature-manifest hash and method version;
changed inputs require moving only `data/interim/project_p3/` aside before recalculation.
Keep the feature bundle. Individual completed pools are reused when resuming an
interrupted stage. Surface-feature preparation needs the installed spaCy English model;
it is not downloaded automatically.

Original and additional pools have separate fits. The original 22 drawings retain
leave-one-drawing-out prediction; the extension uses five grouped folds, and 540 is
tested with training restricted to the original sample. Missing feature values are not
filled to manufacture complete cases. The main extension fit uses 209,546 captions in
77,743 families from 357 pools; prediction has eligible non-tied pairs in 356 of them.
Pools 605 and 890 have no description, and 591 has no eligible non-tied family pair.
All remain in the text-only neighbour analysis. Caption IDs keep every join explicit.

The original figures are retained for continuity, with source-group replication in
compact tables and a side-by-side wording plot. The 2018–19 topic list is not applied
to other years; the 2016–2024 extension uses its own list, with dates for each topic.

The notebook's repeated-text check uses the saved wording inputs. To repeat it from
the project root after a full run, keep the first row of each exact text within a drawing
and reuse the main fit and five grouped folds:

```python
from src.models import expanded_analysis as expanded

manifest = expanded.configure()
rows = expanded.read_result("wording_inputs.parquet")
uneven = rows[rows.cohort.eq(expanded.EXTENSION)]
unique = uneven.drop_duplicates(["cartoon", "caption"]).reset_index(drop=True)
fit = expanded.analysis.wording_effects(unique)
scores = expanded.analysis.prediction(unique, manifest, folds=5)
print(fit.attrs["r2_within"], fit.loc[["surprisal", "exclamation"], "beta"])
print(expanded.prediction_table(scores.assign(cohort=expanded.EXTENSION)).dropna())
```

The sharing utility creates a feature archive with caption hashes and row identifiers:

```bash
python -m src.scripts.share_corpus_features pack
```

After obtaining and extracting that archive, restore caption text and drawing files from
the original raw data. Hash checks ensure each caption matches the feature row:

```bash
python -m src.scripts.share_corpus_features restore
```

The simplest automatic setup is to set `DOWNLOAD_FEATURES = True` once in the notebook;
it restores only missing features and leaves model inference disabled. Alternatively run:

```bash
python -m src.scripts.share_corpus_features download
```

The public release is [thatsfunnynocap/newyorker-caption-features](https://huggingface.co/datasets/thatsfunnynocap/newyorker-caption-features), tagged `v1.0`.
Pin commit **`e32047dfeece097a5b53bcb8905dfab9ce60eada`** for exact reproduction.
The dataset card explains formats, source licences and limitations. The archive omits
submitted captions and cartoon files; hash-checked restoration uses your original inputs.

From the P3 project root, with a fresh `data/interim/corpus_bundle/` target:

```bash
hf download thatsfunnynocap/newyorker-caption-features ada_features_fp16_v1.zip --repo-type dataset --revision e32047dfeece097a5b53bcb8905dfab9ce60eada --local-dir .local/hf-download
python -m zipfile -e .local/hf-download/ada_features_fp16_v1.zip data/interim/corpus_bundle
python -m src.scripts.share_corpus_features restore
```

For the archive SHA256 and the standalone restoration utility, see the dataset's
`release.json` and `restore_inputs.py`. Public download needs no organisation membership
or GPU. Keep `BUILD_MISSING_FEATURES = False` after restoration.

- `src/data/`: source loading, curation, audit and Wikipedia access.
- `src/models/project_analysis.py`: neighbours, grouping, regressions, prediction and topical comparisons.
- `src/models/corpus_features.py`: the single optional frozen-model feature builder.
- `src/models/gpu_preparation.py`: shared pinned model specifications and token scoring.
- `src/utils/project_plots.py`: the main figures.
- `src/models/world.py`, `src/models/polarization_checks.py`, `src/models/polarization_null.py`,
  `src/models/attention_test.py`, `src/models/placebo.py`: the 2018–19 topic list, its validation and the
  Chapter 3 checks; `src/models/ch3_results.py` builds the notebook tables from their saved results.
- `src/models/ch3x_*.py` and `src/scripts/ch3x_*.py`: the 2016–2024 extension;
  `src/models/ch3x_results.py` reads its saved results for the notebook.
- `data/lexicon/`: topic rules, blind human validation labels (with the LLM drafts they replaced) and the
  pinned Wikipedia *Current events* revisions, with their provenance.
- `notebooks/topic_lexicon.ipynb`: how the 2018–19 topic list and its validation sample were built. Its
  section numbers are the ones cited in `data/lexicon/` and `src/models/world.py`.
- `reports/review/`: the outcome-blind family sample and review protocol.
- `notebooks/family_review.ipynb`: self-contained English audit sheets with all sampled
  captions and drawings. No cells need execution; the confirmed labels and stable source IDs are in the CSV.
- `reports/execution_summary.json`: last full execution of the notebook and its checksum.

Run `python -m pytest tests -q -rs` for the tests. Integration checks skip missing optional data, including the full NextML archive. The token-scoring check uses a tiny
mocked model and is skipped if Torch is absent; no test downloads model weights.
Neighbour calculations use blocks; average-linkage trees still have quadratic memory costs.
The 22 cartoons contain 137,879 usable captions and 26,690,143 ratings.

The topic lexicon was checked against blind human labels on a stratified sample of 877 captions
(precision 0.94, recall 0.86 over all 20 topics). Both are optimistic, because the rules were fixed
on the same sample; the [Chapter 3 report](../reports/ch3_world_report.md) documents the annotation
procedure, agreement and limitations.
The fixed family pilot contains 24 size-weighted families and 78 caption rows. Its
assessments have been confirmed by a project author; the protocol records assisted review.
Repeated text is displayed once with its multiplicity, without deleting any source rows. Its script renders the saved assessments without
classifying captions or reading ratings:

```bash
python -m src.scripts.build_family_review
```

The main notebook remains the single results report.
