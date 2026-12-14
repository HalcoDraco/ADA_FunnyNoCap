# Reproducing the P2 submission

Open `results.ipynb` to read the complete, executed analysis. It contains the data audit and
Chapters 1–3. All main figures are also exported under `reports/figures/project/`.

## Run the analysis

1. Clone this repository and enter its folder.
2. Add the data, which are not stored in this repository: the course data are large and not
   ours to redistribute. Place the course archive and auxiliary sources in `data/raw/` as
   described in *Restore individual inputs* below. The frozen model features
   (`data/interim/gpu_bundle/`) come from a one-off GPU run: the team can share this folder on
   request, or it can be rebuilt as described in *Rebuild model features only when required*.
   Git ignores `data/raw/` and `data/interim/`.
3. Use a compatible Python 3.12 environment. If needed, create a new dedicated environment:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

   These commands are for the new environment. The notebook never installs packages.
   The default analysis needs no Torch, CUDA or pretrained-model downloads.
4. Open `results.ipynb` with that environment and Run All, leaving
   `BUILD_MISSING_FEATURES = False`. The first run downloads missing Wikipedia series and
   caches them in `data/raw/wikipedia/`; later runs work offline. The run recomputes
   statistical summaries and reuses compatible neighbour, hierarchy and prediction caches.

## Restore individual inputs

Starting from the original course ZIP, run:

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

Missing Wikipedia series are downloaded on first use and cached in `data/raw/wikipedia/`.
The official dates are pinned to a NextML revision; pageviews are historical Wikimedia API counts.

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
their resources on exit. `requirements.txt` covers the analysis only, not GPU configuration.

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
- `data/lexicon/`: topic rules and provisional validation labels, with their provenance.
- `notebooks/ch3_world_eda.ipynb`: the executed working notebook that explored the
  Wikipedia sources and built the Chapter 3 lexicon and validation sample. Its section numbers
  are those cited in `data/lexicon/` and `src/models/world.py`. Main results are in `results.ipynb`;
  re-running it first crawls about 25 minutes of Wikipedia data.
- `reports/review/`: the outcome-blind family sample and review protocol.
- `reports/execution_summary.json`: execution environment, notebook checksum and numerical checks.

Run `python -m pytest tests -q` for the tests. The optional legacy token-scoring test uses a tiny
mocked model and is skipped if Torch is absent; no test downloads model weights.
Neighbour calculations use blocks; average-linkage trees still have quadratic memory costs.
The 22 cartoons contain 137,879 usable captions and 26,690,143 ratings.

The topic labels and family boundaries are provisional measurements. Their systematic human
validation is planned for P3, as described at the end of the notebook.
