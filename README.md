# What makes a caption win?

*The New Yorker Cartoon Caption Contest. ADA 2026, team FunnyNoCap.*

## Abstract

Every week, thousands of people caption the same cartoon and readers rate the results. Everyone starts from one image, so score differences come from the caption. We ask what separates a winner from the rest, and we split that question into three chapters: the **idea** behind the joke, the **wording** of that idea, and its **references to the outside world**. We study 22 cartoons with uniformly allocated votes (138k captions, 26.7M votes), because voting elsewhere biases scores. Early results suggest the joke explains about twice as much as the differences between its versions, and style features capture only a small part of those differences. Our story: winning depends mostly on the joke, and simple style rules won't make one.

## Research questions

**Chapter 1: the idea**
1. Do isolated ideas lose, and do ideas with many distinct phrasings win?
2. How much of a caption's score is explained by its underlying joke?

**Chapter 2: the wording**

3. Among versions of the same joke, which wording features go with a higher score?
4. How much does wording matter, and can it pick the funnier version on unseen cartoons?

**Chapter 3: the outside world**

5. Do captions referring to current events score differently from comparable captions?
6. Does this depend on how much public attention the event had that week?

Chapter 3 is the first to be cut if time runs short.

## Data

**Main dataset: NextML caption contest.** It has 385 contests in about 450 MB of CSVs and images, with one row per caption and its vote counts. Our main sample is 22 curated cartoons from contests 635–659 (Oct 2018 to Apr 2019); contest 540 is a one-cartoon sanity check.

**Why 22 cartoons is crucial.** Most contests use a bandit algorithm that shows likely winners more often. Votes then track the score (median Gini 0.36, ρ = 0.96) and rarely shown captions get biased means. Reliability weighting reduces noise, not this selection. In 635–659, votes are nearly equal (Gini 0.04) and unrelated to score (ρ = 0.03), so every caption gets a fair test. These files are labelled KLUCB, an adaptive algorithm, and the cause is undocumented, so we rely on the evidence in our notebook. The 25 files include three duplicate snapshots, leaving 22 cartoons. Conclusions rest on few cartoons, each with thousands of captions; adaptive eras stay a separate extension.

**Additional datasets**
- **Hessel et al. (2023) annotations.** Human descriptions of 250 contests, including all 22 of ours.
- **Zhang et al. (2024) GPT-4o descriptions.** They cover 362 contests and are needed only outside the uniform set; 231 contests with both allow validation.
- **Wikipedia pageviews (planned, Chapter 3).** Daily views per article from the Wikimedia API, measuring public attention. The data is small. Not yet downloaded or tested.

## Methods

**Target.** The score is a caption's mean rating (1–3), turned into a z-score within its cartoon. All comparisons stay within a cartoon. Score reliability is about 0.8, which caps what any feature can explain.

**Joke clusters (Chapters 1 and 2).** Captions are embedded with MiniLM and grouped per cartoon by average-linkage clustering at cosine distance 0.25. Pretrained models are only feature extractors, always beside a TF-IDF baseline.

**Chapter 1.** Isolation is the mean similarity to a caption's 10 nearest neighbours, related to score by per-cartoon rank correlation. The variance explained by jokes is measured with the intraclass correlation (ICC), because raw η² is inflated by single-caption clusters. So far, density predicts score in 22/22 cartoons (median ρ = 0.20) and the ICC is 0.46–0.60. Next: threshold sensitivity, HDBSCAN and a mixed model with cartoon random effects.

**Chapter 2.** We compare versions of one joke with a fixed-effects regression:

$$z_{ij} = \alpha_j + x_{ij}^\top \beta + \varepsilon_{ij}$$

Here $\alpha_j$ absorbs the quality of joke $j$, so only differences between phrasings count. Standard errors are clustered by cartoon. Features include length, punctuation, word frequency, sentiment and GPT-2 surprisal. On 41,964 captions in 12,119 clusters, exclamation marks (β = −0.048, 22/22 cartoons) and more surprising wording (β = −0.039, 21/22) go with lower scores. On unseen cartoons, features pick the funnier version of clearly separated pairs 58.8% of the time, against 56.0% for TF-IDF. Next: non-linear length and a caption-level measure of required knowledge. These are associations, not causal effects, because nobody assigned the wording.

**Chapter 3.** We will tag captions referring to major events from the uniform window using lexicons and entity matching, compare them with others from the same cartoon, and test whether pageviews change the effect. Feasibility is still open: 22 cartoons cover only six months.

**Alternatives dropped.** We dropped `#votes` as a target, adaptive contests for the main analysis (biased means) and η². CLIP stays a control only, as it carries little humour signal.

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
| *To assign* | Chapter 3 | Pilot, then full analysis |
| *To assign* | Data story | Website and visuals |

## Questions for TAs

1. Contest 540 is our only spare cartoon. Is a one-cartoon sanity check enough?
2. Is hand-reading about 30 random clusters, plus threshold sensitivity, enough to validate them?

## Quickstart

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r pip_requirements.txt
python -m spacy download en_core_web_sm
python src/scripts/download_data.py
python src/scripts/build_wording_features.py
pytest
```

## Project structure

```
├── data/                   <- Raw and interim data (not committed, rebuilt by the scripts)
├── notebooks/              <- Per-person exploration and the dataset introduction
├── reports/                <- One-page chapter reports and figures
├── src/
│   ├── data/               <- Loaders and curation
│   ├── models/             <- Embeddings, Chapter 1 and Chapter 2 features and models
│   ├── scripts/            <- Download and feature pipelines
│   └── utils/              <- Statistics, text and plotting helpers
├── tests/                  <- Sanity checks
├── results_chapter2.ipynb  <- Shared results notebook (Chapters 1 and 3 reserved)
├── results.ipynb           <- Final results notebook
└── pip_requirements.txt
```
