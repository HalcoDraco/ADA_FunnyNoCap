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

## Setup

See the [executed main notebook](results.ipynb) and [reproduction guide](docs/reproduction.md). LLMs assisted with coding, debugging and presentation. The authors take responsibility for the submission.
