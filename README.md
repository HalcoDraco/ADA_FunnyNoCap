# What makes a caption win?

*The New Yorker Cartoon Caption Contest. ADA 2026, group 33: ThatsFunnyNoCap.*

![Caption examples](reports/figures/project/01_one_cartoon.png)

*One cartoon and three of its captions, ordered by crowd rating.*

## Abstract

Every week, thousands of people caption the same cartoon and readers rate the results. This shared prompt lets us compare responses while keeping the image fixed. We ask which captions receive higher crowd ratings through three chapters: the **idea**, its **wording**, and its **references to the outside world**. We study 22 cartoons with approximately even vote exposure (138k captions, 26.7M votes); uneven exposure complicates comparisons elsewhere. Initial analyses link closeness to other captions with higher ratings, suggest modest predictive value for wording features, and find that topical references divide votes without raising ratings. Our story follows one image from individual captions to shared ideas and the week's news, distinguishing descriptive patterns from predictive performance. We aim to identify repeatable associations and their limits, rather than claim a causal recipe for humour.

## Research questions

**Chapter 1: the idea**

1. Do isolated ideas lose, and do ideas with many distinct phrasings win?
2. How does score variation align with semantic families, and how sensitive is this to grouping?

**Chapter 2: the wording**

3. Among versions of the same joke, which wording features go with a higher score?
4. How much does wording matter, and can it pick the funnier version on unseen cartoons?

**Chapter 3: the outside world**

5. Do captions referring to current events receive different ratings or more divided votes than comparable captions?
6. Do such references follow the week's public attention, and does it change their ratings?

Chapter 3 is cut first if time runs short.

## Proposed additional datasets

- **Hessel et al. (2023) annotations.** Human scene and "uncanny" descriptions for 250 course contests, including all 22 of ours (text columns of pinned Hugging Face Parquet files, a few MB).
- **Zhang et al. (2024) GPT-4o descriptions.** JSONL descriptions of 362 contests, needed only outside our uniform set; 231 contests with both allow validation.
- **Official contest dates.** NextML's JSON of contests 615–831 dates each submission week via the magazine's numbers, which differ from file numbers in 644–659.
- **Wikipedia (Chapter 3).** The daily *Current events* portal (MediaWiki API), daily top-1,000 articles and per-article pageviews (Wikimedia REST API), all JSON. Six months yield 3,128 news items and about 199k top-article rows; rate-limited requests are cached (first crawl about 25 minutes).

## Methods

![Data map](reports/figures/project/00_data_map.png)

*One drawing, many captions, each with ratings and model features.*

**Data and sample.** The course ZIP (NextML) contains 384 CSV tables (2.29M caption rows), 385 images and contest metadata. Adaptive allocation gives promising captions more exposure, so votes track ratings in most files; reliability weighting reduces noise without removing this selection. In files 635–659 (Oct 2018 to Apr 2019), exposure is nearly equal (Gini ≈ 0.04) and largely unrelated to score (ρ ≈ 0.03). Upstream files carry the adaptive label KLUCB and the mechanism is undocumented, so our selection rests on observed exposure. Three duplicate snapshots leave 22 cartoons. Conclusions concern this window; other allocation periods remain a separate extension.

**Target.** A caption's mean crowd rating (1–3), standardised within its cartoon. This differs from the magazine's official winner. We recompute ratings from category counts.

**Semantic families (Chapters 1 and 2).** Captions are grouped per cartoon by average-linkage clustering of MiniLM vectors. Three exploratory cuts use the 75th, 90th and 97th percentiles of an equal-cartoon nearest-neighbour sample. The main similarity anchor is 0.878; it uses no ratings and is not a validated joke boundary. TF-IDF is the separate lexical baseline.

**Chapter 1.** The neighbour score is the mean similarity to the ten closest captions of the same cartoon. We compare MiniLM and TF-IDF per-cartoon correlations, checking 5/10/20 neighbours and word-count adjustment. Group summaries include resolution sensitivity, coverage and shuffled-rating diagnostics. ICC is model-dependent, not a causal share attributable to ideas.

**Chapter 2.** We compare formulations inside provisional families with a fixed-effects regression:

$$z_{ij}=\alpha_j+x_{ij}^\top\beta+\varepsilon_{ij}$$

Here $\alpha_j$ is a family-specific baseline. Standard errors are clustered by cartoon, with a t reference and Holm correction across 17 features: length, punctuation, word frequency, sentiment and frozen SmolLM2-135M scores. Weighting and grouping resolution are sensitivity checks. Pair prediction holds out entire cartoons; clipping, scaling and TF-IDF fitting use training cartoons only. Adding the language scores to style features tests their joint contribution. These are associations: wording is not assigned and families may mix ideas.

**Chapter 3.** A frozen, word-bounded lexicon of 20 topics, including non-news controls, marks 2.6% of captions as topical, about half of them triggered by the drawing. Within cartoons we compare topical and plain captions on ratings and, at equal rating, on extreme-vote shares, and relate topic shares to weekly pageviews. Validation labels are LLM drafts awaiting human review.

**Alternatives dropped.** Vote count is not the target. CLIP is a scene-alignment control. Human descriptions already cover our sample.

**Communication.** The data story will walk through one cartoon, from captions to jokes and references.

## Proposed timeline

| Dates | Goal |
|---|---|
| 9–20 Nov | Hand-validate clusters and Chapter 3 labels; decide Chapter 3's scope |
| 23 Nov – 4 Dec | Complete Chapters 1 and 2; formal Chapter 3 tests |
| 7–11 Dec | Freeze results; draft data story |
| 14–18 Dec | Polish and submit P3 (18 Dec) |

## Organization within the team

| Member | Contribution so far | Up to P3 |
|---|---|---|
| Pablo | Data download and curation, sampling-era analysis, Chapter 1 EDA and pilots | Complete Chapter 1 |
| Nathan | Dataset introduction, Chapter 2 features, models and preliminary results | Complete Chapter 2 |
| Roger | Led Chapters 1–2 refinement: EDA, model selection, embedding pipeline, robustness and interpretation | Validate and assemble results |
| Zhiqian | Chapter 3 EDA: Wikipedia data, topic lexicon, validation sample | Complete Chapter 3 |
| Zhihao | Chapter 3 review and integration; notebook explanations | Review and integrate results |

## Questions for TAs

1. Contest 540 is our only spare uniform cartoon. Is a one-cartoon sanity check enough?
2. Is hand-reading about 30 random clusters, plus threshold sensitivity, enough to validate them?

## Setup

See the [executed main notebook](results.ipynb) and [development guide](docs/development.md). LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work.
