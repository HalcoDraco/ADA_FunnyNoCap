# What makes a caption win?

*The New Yorker Cartoon Caption Contest · ADA 2026 · Group 33, ThatsFunnyNoCap*

One drawing, thousands of possible punchlines. We study how a caption's **idea**, **wording**
and **references to the outside world** relate to its crowd rating. Here, “win” means a higher
mean reader rating, rather than the magazine's editorial winner.

Start with the executed **[results notebook](results.ipynb)**. This P3 branch is the
base for the final submission. The [reproduction guide](docs/reproduction.md) covers
data, features and execution. See the [integration checklist](TODO.md) for the Chapter 3
merge, team review and data story.

![One drawing and three captions](reports/figures/project/01_one_cartoon.png)

## Questions and findings

| Chapter | Question | What we find |
|---|---|---|
| 1 · The idea | Do captions with closer neighbours receive higher ratings? | The association remains positive across source groups after length and predictability controls. TF-IDF remains competitive with MiniLM. |
| 2 · The wording | Within related jokes, can formulation predict the better-rated version? | Wording explains little within-family variation. Prediction is only slightly above chance, and language scores do not consistently improve transfer. |
| 3 · The outside world | Do topical references score better or divide voters? | In the original news window, topical captions show no consistent rating advantage but about 1.4 percentage points more extreme votes at comparable ratings. |

Chapter 1 also checks how much rating agreement remains inside semantic families. Chapter 2
compares prediction on unseen drawings. Chapter 3 explores whether references track public
attention. These are observational associations, not causal editing rules.

## From P2 to P3

P2 analysed **22 approximately uniform-exposure pools**. P3 audits all **384 course exports**,
replaces three verified cumulative snapshots, and removes rows without usable text. This leaves
**2,275,470 captions in 381 pools**. We add **4,475 captions from `540_Random.csv`** as a separate
replication case: **2,279,945 captions in 382 pools** for Chapters 1–2.

| Source group | Pools | Captions | Role |
|---|---:|---:|---|
| Approximately uniform exposure | 22 | 137,879 | Original P2 comparison |
| Predominantly uneven exposure | 359 | 2,137,591 | Wider replication |
| Random sampling · Contest 540 | 1 | 4,475 | Separate, previously inspected check |

The first two groups describe observed vote exposure, not a recovered allocation algorithm.
Ratings are compared within pools, with source groups reported separately wherever ratings
enter an analysis. Precision weighting reduces measurement noise without removing adaptive
selection. Chapter 3 retains its original six-month window and 22 drawings; its dated lexicon
is not applied to unrelated years.

## Methods and limits

- **Preparation:** stable submission IDs, count-based ratings and within-pool standardisation.
  Original text and votes are not imputed; repeated submissions remain separate. Missing
  descriptions and unresolved image links are flagged rather than silently dropping text.
- **Neighbours:** MiniLM and a separate TF-IDF baseline, using 5/10/20 neighbours within each
  pool. Word count and frozen-language-model surprise provide descriptive controls.
- **Families:** average-linkage cosine clustering inside each pool, with three outcome-blind
  cuts calibrated on the original sample and frozen for the extension. Main-cut families
  cover about 10% of captions; within-family rating agreement drops in the wider data.
- **Wording:** family fixed effects, drawing-clustered standard errors, multiple-testing
  correction and sensitivity checks. Held-out prediction learns vocabulary and scaling
  only on training drawings; known identical images share a fold.
- **Topics:** a fixed 20-topic lexicon, matched-rating comparisons and historical Wikipedia
  attention. The current notebook includes the supplied review labels. The Chapter 3
  branch documents the annotation procedure and includes the robustness checks to integrate.

The [semantic review appendix](notebooks/family_review.ipynb) displays **24 families** that
comprise 78 caption rows. The audit hid rating outcomes and included 20 families from uneven
exposure, two from approximately uniform exposure and two from 540. A project author
confirmed the assessments of 19 shared punchlines, three changes of meaning and two
uncertain cases. The [protocol](reports/review/README.md) describes the sampling and review.

## Data and reusable features

The course archive derives from [NextML's crowd-rating data](https://arxiv.org/abs/2406.10522).
Additional sources are pinned NextML contest 540 and official dates,
[Hessel et al.'s scene annotations](https://aclanthology.org/2023.acl-long.41/), source-provided
scene descriptions, and Wikipedia Current events/pageviews. Their preparation and limitations
are documented in the notebook and guide.

Frozen **MiniLM-L6-v2** (22.7M parameters), **CLIP ViT-B/32** (151.3M) and
**SmolLM2-135M Base** (134.5M) provide saved features; none is trained on our ratings.
The public [Hugging Face feature release](https://huggingface.co/datasets/thatsfunnynocap/newyorker-caption-features)
is **4.72 GiB**, version `v1.0`, with model revisions, row identifiers, checksums and a dataset
card. It includes FP16 neural vectors, scalar scores and sparse TF-IDF. Original captions and
drawings are restored locally from the raw sources using hash checks. The Hub viewer is a
pool inventory; the matrices are inside the archive.

FP16 halves vector storage. A check against the same saved P2 FP32 vectors preserves
99.99%/99.86% of the checked top-ten neighbours for MiniLM/CLIP. The
[validation report](reports/fp16_storage_validation.json) records the comparison.

## Run and navigate

Use the [guide](docs/reproduction.md) to prepare a dedicated analysis environment and raw
inputs. Two notebook options are **False by default**:

- `DOWNLOAD_FEATURES`: restore missing features from the pinned public release.
- `BUILD_MISSING_FEATURES`: compute missing stages on a separately configured CUDA machine.

Enable at most one. Complete local features are reused. Neither option installs packages
or changes drivers. Normal analysis needs no neural-model weights or GPU; CPU statistics
are cached. A clean first run takes longer than reopening prepared results.

`src/` contains the implementation and `tests/` the checks. Reusable PNG and SVG figures
for the data story are in [`reports/figures/project/`](reports/figures/project/).
The visual family appendix supports the analysis in `results.ipynb`.

## Contributions

| Member | Contribution |
|---|---|
| Pablo | Initial data curation, sampling-era analysis, Chapter 1 exploration and pilots |
| Nathan | Dataset introduction, initial Chapter 2 features, models and experiments |
| Roger Baiges | Led P3 data auditing and the expansion of Chapters 1–2 to all 382 caption pools. Built the feature pipeline, validated FP16 storage, and published and tested the Hugging Face release. Refined the notebook and figures and added the family audit and repeated-text checks. |
| Zhiqian | Chapter 3 sources and topic lexicon; review-label comparison and pooled-recall correction |
| Zhihao | Chapter 3 review and integration; notebook explanations |

LLMs assisted with coding, debugging, presentation and the initial semantic review of joke
families. A project author confirmed the family assessments. The review protocol records the
procedure, and the authors take responsibility for the work.
