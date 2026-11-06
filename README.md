# What makes a caption win?

*The New Yorker Cartoon Caption Contest. ADA 2026, team FunnyNoCap.*

## Abstract

Every week, thousands of people caption the same cartoon and readers rate the results. This shared prompt lets us compare responses while keeping the image fixed. We ask which captions receive higher crowd ratings through three chapters: the **idea**, its **wording**, and its **references to the outside world**. We study 22 cartoons with approximately even vote exposure (138k captions, 26.7M votes); uneven exposure complicates comparisons elsewhere. Initial analyses connect textual neighbour density with ratings and suggest modest predictive value for wording features. We compare semantic families, retain a lexical baseline and test transfer to unseen cartoons. Our story follows one image from individual captions to shared ideas, while distinguishing descriptive patterns from predictive performance. We aim to identify repeatable associations and their limits, rather than claim a causal recipe for humour.

## Research questions

**Chapter 1: the idea**
1. Do isolated ideas lose, and do ideas with many distinct phrasings win?
2. How does score variation align with semantic families, and how sensitive is this to grouping?

**Chapter 2: the wording**

3. Among versions of the same joke, which wording features go with a higher score?
4. How much does wording matter, and can it pick the funnier version on unseen cartoons?

**Chapter 3: the outside world**

5. Do captions referring to current events score differently from comparable captions?
6. Does this depend on how much public attention the event had that week?

Chapter 3 is the first to be cut if time runs short.

## Data

**Main dataset: NextML caption contest.** The supplied ZIP contains 384 CSV tables (2.29M caption rows), 385 images and contest metadata. Our main sample is 22 curated cartoons from files 635–659 (Oct 2018 to Apr 2019); separately downloaded contest 540 is a one-cartoon sanity check.

**Why 22 cartoons is crucial.** Adaptive allocation gives promising captions more exposure; observed votes track ratings elsewhere. Reliability weighting reduces noise without removing selection. In 635–659, exposure is nearly equal (Gini ≈ 0.04) and largely unrelated to score (ρ ≈ 0.03). Upstream files carry the adaptive algorithm label KLUCB; the mechanism is undocumented, so our selection rests on observed exposure. Three duplicate snapshots leave 22 cartoons. Conclusions concern this narrow window; other allocation periods remain a separate extension.

**Additional datasets**
- **Hessel et al. (2023) annotations.** Human descriptions of 250 contests, including all 22 of ours.
- **Zhang et al. (2024) GPT-4o descriptions.** They cover 362 contests and are needed only outside the uniform set; 231 contests with both allow validation.
- **Wikipedia pageviews (planned, Chapter 3).** Daily views per article from the Wikimedia API, measuring public attention. The data is small. Not yet downloaded or tested.

## Methods

**Target.** A caption's mean crowd rating (1–3), standardised within its cartoon. This differs from the magazine's official winner. We recompute ratings from category counts and retain source row identifiers.

**Semantic families (Chapters 1 and 2).** MiniLM captions are grouped per cartoon by average-linkage cosine clustering. Three exploratory cuts use the 75th, 90th and 97th percentiles of an equal-cartoon nearest-neighbour sample. The primary distance cut is 0.122; it uses no ratings and is not a validated joke boundary. Human review is pending. TF-IDF is the separate lexical baseline.

**Chapter 1.** Density is mean similarity to ten neighbours of the same cartoon. We compare MiniLM and TF-IDF per-cartoon correlations, checking 5/10/20 neighbours and word-count adjustment. Group summaries include resolution sensitivity, coverage and shuffled-rating diagnostics. ICC is model-dependent, not a causal share attributable to ideas. Next: blind manual family validation.

**Chapter 2.** We compare formulations inside provisional families with a fixed-effects regression:

$$z_{ij} = \alpha_j + x_{ij}^\top \beta + \varepsilon_{ij}$$

Here $\alpha_j$ is a family-specific baseline. Standard errors are clustered by cartoon, with a t reference and Holm correction across 17 features: length, punctuation, word frequency, sentiment and frozen SmolLM2-135M scores. Weighting and grouping resolution are sensitivity checks. Pair prediction holds out entire cartoons; clipping, scaling and TF-IDF fitting use training cartoons only. A style-only versus style-plus-language comparison isolates the joint predictive contribution of the three language scores. These are associations: wording is not assigned and families may mix ideas.

**Chapter 3.** Planned extension: match event lexicons/entities to captions and test associations with pageviews. Feasibility remains open: 22 cartoons cover six months.

**Alternatives dropped.** Vote count is not the target; allocation periods are not pooled. CLIP is a scene-alignment control. Human descriptions already cover our sample.

**Communication.** The data story will walk through one cartoon, from captions to jokes and references.

## Proposed timeline

| Dates | Goal |
|---|---|
| 9–20 Nov | Hand-validate clusters; decide whether Chapter 3 continues |
| 23 Nov – 4 Dec | Complete Chapters 1 and 2; run Chapter 3 |
| 7–11 Dec | Freeze results; draft data story |
| 14–18 Dec | Polish and submit P3 (18 Dec) |

## Organization within the team

| Member | Contribution so far | Up to P3 |
|---|---|---|
| Pablo | Data download and curation, sampling-era analysis, Chapter 1 EDA and pilots | Complete Chapter 1 |
| Nathan | Dataset introduction, Chapter 2 features, models and preliminary results | Complete Chapter 2 |
| Roger | Integrated visual EDA, pipeline checks, Chapters 1–2 review | Validate and assemble results |
| *To assign* | Chapter 3 | Pilot, then full analysis |
| *To assign* | Data story | Website and visuals |

## Questions for TAs

1. Contest 540 is our only spare cartoon. Is a one-cartoon sanity check enough?
2. Is hand-reading about 30 random clusters, plus threshold sensitivity, enough to validate them?

## Setup

See the [executed main notebook](results.ipynb) and [development guide](docs/development.md). Prepared model features are loaded by default; rebuilding them requires explicit opt-in. LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work.
