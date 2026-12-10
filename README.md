# What makes a caption win?

*The New Yorker Cartoon Caption Contest. ADA 2026, group 33: ThatsFunnyNoCap.*

![Caption examples](reports/figures/project/01_one_cartoon.png)

*One cartoon and three of its captions, ordered by crowd rating.*

## Abstract

Every week, thousands of people caption the same cartoon and readers rate the results. This shared prompt lets us compare responses while keeping the image fixed. We ask which captions receive higher crowd ratings through three chapters: the **idea**, its **wording**, and its **references to the outside world**. We study 22 cartoons with approximately even vote exposure (138k captions, 26.7M votes); uneven exposure complicates comparisons elsewhere. Initial analyses link closeness to other captions with higher ratings, suggest modest predictive value for wording features, and associate topical references with more divided votes, with no clear rating difference. Our story follows one image from individual captions to shared ideas and the week's news, distinguishing descriptive patterns from predictive performance. We aim to identify repeatable associations and their limits, rather than claim a causal recipe for humour.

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

**Chapter 3.** A frozen, word-bounded lexicon of 20 topics, including non-news controls, marks 2.6% of captions as topical; about half meet our image-trigger criteria. Two annotators labelled a stratified sample of 877 captions blind (agreement κ = 0.99); against their labels the lexicon has pooled precision 0.94 and recall 0.86 (recall = ΣTP/Σ(TP+FN), weighted by stratum size). Both are optimistic, since the rules were fixed on this sample. Recall is also uncertain: the stratified bootstrap gives 0.83–0.89 only if the 128,510 untagged captions without cue words hold no references; 0 misses in 100 sampled cannot rule out a rate of up to ~3% (one-sided 95%), which would bring recall to about 0.50 (Jeffreys interval 0.52–0.86). Within cartoons we compare ratings and the share of extreme votes ("not funny" or "funny") at comparable ratings, and relate topic shares to weekly pageviews. Because rating and vote split come from the same votes, we re-estimate the gap with each caption's votes split into two disjoint halves (rating from one, split from the other) and against a simulated null with no topical effect. Topical captions are not rated higher (11/22 cartoons) but get about 1.4 percentage points more extreme votes at equal rating in 22/22 cartoons. The gap keeps its size when rating and split use disjoint halves of the votes (above plain in a median 21/22 cartoons), no simulated null dataset reaches it (p = 1/201), it holds with the strict lexicon and without the three dominant cartoons, and it is largest for political topics.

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

## Setup

See the [executed main notebook](results.ipynb) and [reproduction guide](docs/reproduction.md). LLMs assisted with coding, debugging and presentation. The authors take responsibility for the submission.
