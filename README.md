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

<!-- [Roger P3 (HEAD)] -->
| Chapter | Question | What we find |
|---|---|---|
| 1 · The idea | Do captions with closer neighbours receive higher ratings? | The association remains positive across source groups after length and predictability controls. TF-IDF remains competitive with MiniLM. |
| 2 · The wording | Within related jokes, can formulation predict the better-rated version? | Wording explains little within-family variation. Prediction is only slightly above chance, and language scores do not consistently improve transfer. |
| 3 · The outside world | Do topical references score better or divide voters? | In the original news window, topical captions show no consistent rating advantage but about 1.4 percentage points more extreme votes at comparable ratings. |

<!-- [Zhiqian Ch3-Extension] -->
## Research questions

**Chapter 1: the idea**

1. Do captions with closer neighbours receive higher ratings, beyond differences in length?
2. How does score variation align with semantic families, and how sensitive is this to grouping?

**Chapter 2: the wording**

3. Within provisional joke families, which wording features accompany higher ratings?
4. How well do these features predict the better-rated version on unseen cartoons?

**Chapter 3: the outside world**

5. Do captions referring to current events receive different ratings or more divided votes than comparable captions?
6. Do references follow public attention beyond topics prompted by the drawing?

Chapter 3's topic lexicon has been checked against two blind human annotators on a stratified sample of 877 captions (see Methods).

## Proposed additional datasets

- **Hessel et al. (2023) annotations.** Human scene and "uncanny" descriptions for 250 course contests, including all 22 of ours (text columns of pinned Hugging Face Parquet files, a few MB).
- **Official contest dates.** NextML's JSON of contests 615–831 dates each submission week via the magazine's numbers, which differ from file numbers in 644–659.
- **Wikipedia (Chapter 3).** The daily *Current events* portal (MediaWiki API), daily top-1,000 articles and per-article pageviews (Wikimedia REST API), all JSON. Seven months (212 days) yield 3,128 news items and about 199k top-article rows; rate-limited requests are cached (first crawl about 25 minutes). The 212 daily *Current events* pages are pinned to their revision IDs in [`data/lexicon/current_events_revisions.csv`](data/lexicon/current_events_revisions.csv), so the exact versions we parsed can be re-fetched.

## Methods

![Data map](reports/figures/project/00_data_map.png)

*One drawing, many captions, each with ratings and model features.*

**Data and sample.** The course archive of [NextML (Zhang et al., 2024)](https://arxiv.org/abs/2406.10522) contains 384 CSV tables (2.29M caption rows), 385 images and metadata. Adaptive allocation gives promising captions more exposure; reliability weighting reduces noise without removing this selection. In files 635–659 (Oct 2018–Apr 2019), exposure is nearly equal (Gini ≈ 0.04) and largely unrelated to score (ρ ≈ 0.03). Upstream files retain the adaptive label KLUCB; the mechanism in this window is undocumented. Three duplicate snapshots leave 22 cartoons. Conclusions concern this window. The notebook documents cleaning, corrected identifiers and joins; all 22 drawings have human descriptions, requiring no imputation.

**Target.** A caption's mean crowd rating (1–3), standardised within its cartoon. This differs from the magazine's official winner. We recompute ratings from category counts.

**Semantic families (Chapters 1 and 2).** Captions are grouped per cartoon by average-linkage clustering of MiniLM vectors. Three exploratory cuts use the 75th, 90th and 97th percentiles of an equal-cartoon nearest-neighbour sample. The main similarity anchor is 0.878; it uses no ratings and is not a validated joke boundary. TF-IDF is the separate lexical baseline.

**Chapter 1.** The neighbour score is the mean similarity to the ten closest captions of the same cartoon. We compare MiniLM and TF-IDF per-cartoon correlations, checking 5/10/20 neighbours and word-count adjustment. Group summaries include resolution sensitivity, coverage and shuffled-rating diagnostics. ICC is model-dependent, not a causal share attributable to ideas.

**Chapter 2.** We compare formulations inside provisional families with a fixed-effects regression:

$$z_{ij}=\alpha_j+x_{ij}^\top\beta+\varepsilon_{ij}$$

Here $\alpha_j$ is a family-specific baseline. Standard errors are clustered by cartoon, with a t reference and Holm correction across 17 features: length, punctuation, word frequency, sentiment and frozen SmolLM2-135M scores. Weighting and grouping resolution are sensitivity checks. Pair prediction holds out entire cartoons; clipping, scaling and TF-IDF fitting use training cartoons only. Adding the language scores to style features tests their joint contribution. These are associations: wording is not assigned and families may mix ideas.

**Chapter 3.** Before looking at any rating, we fixed 20 topics, each a short list of whole-word patterns: 17 current-events topics (e.g. the government shutdown, Brexit, Trump) and 3 non-news controls (Game of Thrones, dating apps, Amazon). They mark 2.6% of captions as topical; about half of these sit in a drawing whose picture calls up the topic (by our image-trigger criterion). Two team members labelled a stratified sample of 877 captions blind (agreement κ = 0.99). Against their labels, 94% of the tags are correct and the tags find 86% of the references (92% and 82% for the 17 current-events topics alone). Both figures are optimistic, since the rules were tuned on this sample, and recall could be as low as about 50% if the 128,510 captions without any cue word hide a few missed references (0 misses in the 100 we sampled cannot rule out a rate of up to ~3%). Within each drawing we compare topical and plain captions on rating and on the share of extreme votes (*funny* or *not funny*) at similar ratings, and relate topic shares to weekly Wikipedia views. Topical captions are not rated higher (above plain in 11/22 drawings), but at equal rating they get about 1.4 percentage points more extreme votes, in all 22 drawings. This is not an artefact of rating and vote split sharing the same votes: the gap is unchanged when each comes from a separate half of every caption's votes, and none of 200 simulated datasets without a topical effect reaches it (p = 1/201). It also holds without the three drawings that hold most topical captions and with a stricter lexicon, and it is largest for political topics (+1.8 points, 22/22 drawings) ([checks](reports/ch3_checks/summary.md)). It is not about naming just anything: captions that mention well-known names that are not news (myths, fairy tales, classic films) get only +0.2 points ([placebo](reports/ch3_checks/placebo/summary.md)). Do references follow the news? Some topics not prompted by the image, such as the shutdown and Marie Kondo, rise and fall with their Wikipedia views (ρ = 0.74 and 0.66 over 22 weeks), and the news events together pass a test that allows for slowly changing attention (p = 0.014), but no single topic does and a non-news control (Amazon) passes too, so this is suggestive only ([attention test](reports/ch3_checks/attention/summary.md)).

**Alternatives dropped.** Vote count is not the target. CLIP is a scene-alignment control. Human descriptions already cover our sample.

**Communication.** A GitHub Pages story will follow one cartoon from captions to jokes and references. Roger coordinates integration; chapter owners develop their sections.

## Proposed timeline

| Dates | Goal |
|---|---|
| 9–20 Nov | Blind human review of families and topic labels; freeze decisions |
| 23 Nov – 4 Dec | Fluency/contest 540 checks; final wording fits; Chapter 3 vote-split and timing checks |
| 7–11 Dec | Freeze results; draft data story |
| 14–18 Dec | Polish and submit P3 (18 Dec) |

## Organization within the team

| Member | Contribution so far | Up to P3 |
|---|---|---|
| Pablo | Data download and curation, sampling-era analysis, Chapter 1 EDA and pilots; Chapter 3 blind label review (second annotator) | Complete Chapter 1 |
| Nathan | Dataset introduction, Chapter 2 features, models and preliminary results | Complete Chapter 2 |
| Roger | Led Chapters 1–2 refinement: EDA, model selection, embedding pipeline, robustness and interpretation | Validation and data-story integration |
| Zhiqian | Chapter 3: Wikipedia data, topic lexicon, validation design and analysis, polarization checks | Complete Chapter 3 and its data-story section |
| Zhihao | Chapter 3 review and integration, blind label review (first annotator); notebook explanations | Review and integrate results |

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
