# CLAUDE.md — FunnyNoCap: What makes a caption win?

Project memory, updated 6 Nov 2026. Roger **Baiges**; communicate in Catalan, write code/notebook text in English. Status tracking: `PLAN.md` and `reports/p2_checklist.md`.

## Working rules
- `project_statement.md` is the verbatim course statement: never edit it. P2 requires one main notebook, documented preprocessing, essential math and preliminary results; P3 adds the full data story.
- `results.ipynb` is the sole main notebook. Historical Pablo/Nathan notebooks remain in `notebooks/`; the superseded personal draft is private in `.local/`.
- Keep the story curious, readable and compact: examples first, questions before methods, interpretation after outputs. Short commented cells call external modules.
- Prefer clear Seaborn figures, consistent colours and balanced layouts. Avoid long text inside axes, unnecessary maps and repetitive footers; preserve a brief caption when it explains selection or uncertainty.
- Do not install/upgrade packages, Torch, CUDA or drivers in a working/shared environment. Do not restart other experiments. No pretrained-model inference on this 8 GB laptop without explicit authorization.
- Preserve unrelated local work. Roger authorized two publication commits and a normal push to existing `origin/main` on 6 Nov; no force-push, Chapter 3 merge or new public mirror is authorized.
- Never commit raw data, vectors, weights or private archives: `data/raw/`, `data/interim/` and `.local/` are ignored. Executed notebook illustrations and figures are intentional deliverables.
- Course policy requires disclosure of substantial AI assistance. Agreed wording: “LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work.” Do not claim assistance was presentation-only.

## Current deliverable and presentation
- `results.ipynb`: Data + Chapters 1–2 executed; Chapter 3 has an explicit reserved section. 49 cells, 23 code cells / 110 code lines, 11 figures, zero saved errors; 36 tests passed.
- Last cached full run: 11.7 s. Exact versions, cut values, robustness results and notebook SHA-256: `reports/execution_summary.json`.
- `src/models/project_analysis.py`: bundle loading, blockwise neighbours, hierarchy reuse, sensitivity, within-family regression and prediction. `src/utils/project_plots.py`: figures and table palette.
- `src/data/eda.py` and `src/data/nextml.py`: original-file audit, sample flow, curation and joins. `src/models/wording.py`: shared text features and statistical estimators; its GPT-2 builder is historical.
- `docs/development.md` documents setup/sharing/reconstruction. `requirements-analysis.txt` avoids Torch/CUDA. Tests: `python -m pytest tests -q` in the configured environment.
- Figures are in `reports/figures/project/` as PNG/SVG: dataset diagram, caption examples, exposure, distributions, relationships, neighbours, image fit, family sensitivity, wording and prediction.
- Introductory image: cartoon 636; multimodal illustration: 635, selected without inspecting ratings. Display source images in RGB so plotting palettes cannot tint grayscale drawings.
- Similarity examples are a short table outside the plots. Correlations use soft blue/white/coral; regression sensitivity is a plain numeric table. Most footers were removed.
- CLIP truncation gets only one model-note sentence: 0.009% of captions affected. Do not restore a dedicated table, plot or paragraph about it.

## Reproduction and local artifacts
- `BUILD_MISSING_FEATURES = False` loads compatible saved results; missing files produce instructions rather than model downloads. Analysis caches can still be computed/reused.
- `True` calls public `src/models/gpu_preparation.py`: download required pretrained weights and compute only incomplete MiniLM/CLIP/LM stages. Requires data, human annotations, model libraries and configured NVIDIA CUDA; no automatic package installs or model training.
- Missing human scene descriptions are checked before model workers. Existing weights are preserved; newly downloaded weights are temporary and model workers release their own resources.
- Active model results: `data/interim/gpu_bundle/`; CPU-derived neighbours, trees, surface features and prediction caches: `data/interim/project/`. Arrays follow input Parquet row order; merge scalar results by `caption_id`.
- `.local/gpu_bundle.zip` is the unchanged received results archive (461.9 MB; 634.7 MB extracted). `.local/gpu_bundle_verification.json` records per-file checksums, shapes and integrity checks. Old weights/download caches were removed.
- `.local/gpu_preparation_code.zip` retains the auxiliary GPU notebook for future reuse; no separate GPU notebook is active in the public project. Old personal notebooks/helpers are archived privately.
- IMPORTANT for archive reuse: the old auxiliary notebook still defaults `INSTALL_DEPENDENCIES = True` and `RUN_STRUCTURE = True` (legacy distance 0.25). Disable both before reuse; it is not the current analysis workflow. Archive unchanged during the Git inspection.

## Dataset and joins
- Course ZIP: 384 CSVs, 385 JPGs, 2,292,678 source rows; repeated snapshots mean totals are not independent contests/people. Original files stay untouched.
- Main sample: 137,879 usable captions, 22 drawings, 26,690,143 ratings; roughly Oct 2018–Apr 2019. Every selected drawing has a human description: no imputation or generation needed.
- Caption ID = logical source file + original row. Corrected `cartoon` links images/descriptions; `official` is a separate magazine ID for dates. Never join by caption text.
- Later snapshots 644/647/656 replace 643/646/655; source 657 belongs to image 656. Apply `UNIFORM` in `nextml.py`; raw files 635–659 are not 25 independent drawings.
- “Approximately uniform” means similar rating exposure among captions within a contest, not uniform scores or equal exposure between contests. TA supported this main window; median exposure Gini ≈0.040, votes/rating rho ≈0.031.
- Upstream KLUCB labels remain; the collection mechanism is undocumented. Avoid claiming proved random assignment or that weighting removes adaptive selection.
- A row aggregates rating counts 1/2/3. Recompute votes, mean and SE from counts; preserve raw values. `precision` is an SE, not a 95% interval. Individual voters/repeated-voter dependence are unavailable.
- Exclude only five no-letter/no-digit rows after snapshot curation. Repeated caption text and repeated snapshots are different issues. Invalid image 890 and missing metadata elsewhere do not affect the main images.

## Frozen measurements and family definition
- MiniLM: `sentence-transformers/all-MiniLM-L6-v2`, 22,713,216 parameters, original 384-dimensional float32 vectors.
- CLIP: `openai/clip-vit-base-patch32`, 151,277,313 parameters, original 512-dimensional text AND image vectors; pinned safetensors revision. Image alignment is not a humour score.
- LM: `HuggingFaceTB/SmolLM2-135M` Base, 134,515,008 parameters; caption surprise, final-token contrast and description-conditioned gain. No generation or retained hidden-state embeddings. Current results are not GPT-2 results.
- No Matryoshka, dimension truncation, fine-tuning or new model benchmarking. Model revisions and input fingerprints are in each stage's `complete.json`. Public captions may overlap with pretraining.
- Compare captions within their drawing. Keep TF-IDF unigram/bigram as a separate lexical baseline; no hybrid embedding was needed. Density = mean cosine similarity to 10 other nearest captions.
- Geometry uses blocks. SciPy cosine distances + average linkage preserve the original grouping method; save one tree per cartoon and reuse it for cuts (observed ≈2–21 s/cartoon, still quadratic memory).
- Outcome-blind cuts use the 75th/90th/97th percentiles of an equal-cartoon nearest-neighbour sample. Similarity anchor is not a lower bound on every within-family pair.
- Broader: similarity 0.7896 / distance 0.2104; 9,837 non-singleton families, 31,700 captions (23.0%).
- Main: 0.8782 / 0.1218; 4,886 non-singleton families, 13,234 captions (9.6%); median size 2, largest 37. The other 124,645 captions are singletons, not verified unique ideas.
- Stricter: 0.9386 / 0.0614; 1,825 non-singleton families, 4,322 captions (3.1%). No extra percentile search just to improve p-values/accuracy.
- Semantic validation remains open: `reports/review/semantic_families_review.csv` contains 24 outcome-blind families. Do not claim human validation or call every group the same joke.
- ICC/shuffled diagnostics are grouping-dependent, not a causal idea/wording split. Never reuse the historical “67% idea / 33% wording” claim as a current finding.

## Current findings and inference
- Neighbour/rating Spearman rho is positive in 22/22 cartoons: MiniLM median 0.203, TF-IDF 0.245. Top–bottom MiniLM deciles differ by 0.77 rating SDs (approximate 95% interval 0.65–0.88); not only an isolation penalty.
- 5/10/20-neighbour checks retain positive length-adjusted correlations in all 22 cartoons for both representations. At k=10, adjusted medians: MiniLM 0.207, TF-IDF 0.244. Association does not establish a causal recipe or neural advantage.
- CLIP/rating median rho ≈0.021, positive in 14/22 drawings. Only 13 captions exceed CLIP's 77-token limit; LM caption truncations =0. Missing main descriptions/scores =0.
- Chapter 2 fits 17 features jointly with family fixed effects; SEs clustered by cartoon, t reference with 21 df, Holm across 17 tests. Weighted fits use weighted family means. In-sample within-family R² ≈0.017.
- Caption surprise and exclamation coefficients are negative at all three cuts; significant after Holm at broad/main, not strict. No clear adjusted ending-surprise or description-gain association. All-caps support is only 20 main-family captions: no general editing rule.
- Prediction: 11,136 within-family pairs, max 10/family; logistic regression, train on 21 drawings/test on one. Clipping/scaling/vocabulary fit on training rows only; test-caption geometry defines a batch-reranking task. Clearer pairs are a label-defined easier subset.
- All-pair mean accuracies: TF-IDF 50.4%, style 51.7%, style+LM 53.4% (approximate 95% cartoon-level interval 51.9–54.9%). LM gain +1.70 pp, paired interval −0.32 to +3.72: incremental improvement is uncertain.
- Literature: Radev 2016 motivates lexical centrality/thematic groups; Shahaf 2015 already held out cartoons and used high-agreement comparisons (69% not directly comparable); Hessel 2023 provides human scene annotations and separates matching from humour tasks.

## Publication context — 6 Nov 2026
- Only remote: `origin = https://github.com/HalcoDraco/ADA_FunnyNoCap.git`. Push to this existing remote is authorized; the official `epfl-ada` submission repository/access remains a separate confirmation.
- Before publication, `origin/main` and `origin/pablo` were `ff2e379`; local main already included Nathan's `c804d69`. Reorganization is commit `6e09249`; the second approved commit packages the executed notebook and required analysis files. Use Git history/status for current publication state.
- `origin/zhiqian/chapter3-world` = `407b757`, independently based on `ff2e379`. Its saved notebook has 43 executed code cells and no saved errors. Inspected with `git show`; not merged/copied into the worktree.
- Chapter 3 adds its own notebook, world/Wikipedia modules, topic lexicons, figures and report, plus an older PLAN edit. Draft validation labels are LLM-generated (877 rows); polarization claims still require matching/simulation checks. Do not import the draft PLAN over current decisions.
- The two-commit split separates preserved file moves from the analysis. Include modules, requirements, docs, tests and figures with the notebook; exclude all raw data, vectors, model weights and `.local/` archives.
- Remaining integration: semantic family review, careful Chapter 3 integration and official submission repo/access confirmation. The current authorization covers these two commits and their normal push, not Chapter 3 integration.
