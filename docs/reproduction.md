# Reproducing the P2 submission

Open `results.ipynb` to read the complete, executed analysis. It contains the data audit and
Chapters 1–3. All main figures are also exported under `reports/figures/project/`.

## Run with the prepared data

1. Extract `ADA-ThatsFunnyNoCap-P2.zip` and enter its folder.
2. Extract the private companion `ADA-ThatsFunnyNoCap-P2-data.zip` **inside that folder**.
   It supplies `data/raw/` and `data/interim/`: original course data, auxiliary sources,
   frozen model features and analysis caches. Keep this archive separate from GitHub.
3. Use a compatible Python 3.12 environment. If needed, create a new dedicated environment:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r pip_requirements.txt
   ```

   These commands are for the new environment. The notebook never installs packages.
   The default analysis needs no Torch, CUDA or pretrained-model downloads.
4. Open `results.ipynb` with that environment and Run All, leaving
   `BUILD_MISSING_FEATURES = False`. Complete companion data include the Wikipedia cache,
   so this path works offline. The run recomputes statistical summaries and reuses compatible
   neighbour, hierarchy and prediction caches.

## Restore individual inputs

If using the original course ZIP instead of the companion, run:

```bash
python src/scripts/prepare_course_data.py /path/to/newyorker_caption_contest.zip
```

Alternatively extract it manually so files are at `data/raw/course/data/`,
`data/raw/course/images/` and `data/raw/course/contests.json`.
Restore the team's `gpu_bundle.zip` inside `data/interim/`, producing
`data/interim/gpu_bundle/`. Also restore `data/interim/project/surface_features.parquet`
to avoid configuring spaCy's English model just to reproduce the saved features.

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

### Chapter 3 polarization checks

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

## Rebuild model features only when required

For a full rebuild, first obtain the pinned annotations and additional sources:

```bash
python src/scripts/download_v3_sources.py
```

Then use a separately configured NVIDIA CUDA environment with PyTorch, Transformers,
Sentence Transformers, Hugging Face Hub and ftfy, and set `BUILD_MISSING_FEATURES = True`.
The feature builder checks for missing descriptions before starting workers and computes only
incomplete MiniLM, CLIP and SmolLM2 stages. It never installs packages or changes drivers.
Existing model caches are preserved; new weights use temporary storage and workers release
their resources on exit. The lighter requirements file is for analysis, not GPU configuration.

Frozen models are MiniLM-L6-v2 (22,713,216 parameters; 384 dimensions), CLIP ViT-B/32
(151,277,313; 512-dimensional text and image vectors) and SmolLM2-135M Base
(134,515,008; three scalar scores). Revisions and input fingerprints are stored in each stage's
`complete.json`. On the team's A100 run, the stages took approximately 2, 14 and 60 minutes.
They are not repeated for normal analysis. Missing surface features require wordfreq, VADER
and a locally installed spaCy `en_core_web_sm` model; the notebook does not download it.

## Files and validation

- `src/data/`: source loading, curation, audit and Wikipedia access.
- `src/models/project_analysis.py`: neighbours, grouping, regressions, prediction and topical comparisons.
- `src/models/gpu_preparation.py`: optional frozen-model feature builder.
- `src/utils/project_plots.py`: the main figures.
- `src/models/world.py`, `src/models/polarization_checks.py`, `src/models/polarization_null.py`: Chapter 3
  lexicon, validation and polarization checks; `src/scripts/ch3_polarization_checks.py` and
  `src/scripts/wikipedia_revisions.py`: their command-line runs; `src/models/attention_test.py`, `src/models/placebo.py`
  and their scripts: the RQ6 attention test and the placebo check; `src/models/ch3_results.py`: tables of the saved
  check results for notebooks.
- `data/lexicon/`: topic rules, blind human validation labels (with the LLM drafts they replaced) and the pinned
  Wikipedia *Current events* revisions.
- `reports/review/`: the outcome-blind family sample and review protocol.
- `reports/execution_summary.json`: execution environment, notebook checksum and numerical checks.

Run `python -m pytest tests -q` for the tests. The optional legacy token-scoring test uses a tiny
mocked model and is skipped if Torch is absent; no test downloads model weights.
Neighbour calculations use blocks; average-linkage trees still have quadratic memory costs.
The 22 cartoons contain 137,879 usable captions and 26,690,143 ratings.

The topic lexicon was checked against blind human labels on a stratified sample (precision 0.94,
recall 0.86 over all 20 topics; measured on the sample used to fix the rules, so optimistic, and recall
could be much lower; see the README). Family boundaries are still provisional; their human validation is planned for P3, as
described at the end of the notebook.

## Publishing the repository

Copy the contents of the code folder to the team's official `epfl-ada` Classroom repository.
Keep `results.ipynb`, its figures, code, tests and documentation together. The `.gitignore`
excludes raw data, features, caches and virtual environments. The private companion is for
data transfer and local reproduction; do not add it to the repository.
