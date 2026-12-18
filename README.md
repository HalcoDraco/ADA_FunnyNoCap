# What makes a caption win?

*The New Yorker Cartoon Caption Contest · EPFL Applied Data Analysis 2026 · Group 33, ThatsFunnyNoCap*

**[Explore the interactive story](https://halcodraco.github.io/ADA_FunnyNoCap/)** · [Results notebook](results.ipynb) · [Reproduction guide](docs/reproduction.md) · [Hugging Face features](https://huggingface.co/datasets/thatsfunnynocap/newyorker-caption-features)

Every week, thousands of readers try to make the same drawing funny. Some arrive at almost identical punchlines. Others bring in a politician, a headline or an unexpected turn of phrase. Which captions make people laugh?

![One drawing and three captions ordered by crowd rating](reports/figures/project/01_one_cartoon.png)

We studied **2.28 million captions** submitted between 2016 and 2024. Readers rate each entry as *not funny*, *somewhat funny* or *funny*. We compare captions for the same drawing. Throughout the project, a “win” means a higher average crowd rating. We examine the magazine’s shortlist separately.

## What we found

**1 · Do original ideas score higher?** Captions that resemble their nearest neighbours tend to score higher, even after accounting for length and predictability. Counting shared words with TF-IDF works at least as well as comparing meanings with MiniLM in both main samples.

**2 · Can we pick the better wording?** We grouped related captions within each drawing, then asked a model to pick the higher-rated version on drawings it had never seen. It got **53.8%** right in the original sample and **52.4%** in the larger group. The features we measured give little guidance on how to rewrite a joke.

**3 · Do jokes about the news divide readers?** Captions follow the week's news without a consistent rating advantage. At comparable average ratings, topical captions receive a larger share of extreme votes (*funny* or *not funny*). The difference averages **0.79 percentage points** and is positive in **332 of 366** eligible contests. Among the 590 finalists we could match to submissions, only **5** were topical. A random shortlist within each contest would yield about **20** on average.

## From one season to nine years

In P2 we studied 22 drawings where captions received roughly equal numbers of votes. For P3 we audited all 384 course CSVs, replaced three earlier snapshots with their cumulative updates and added the separate [NextML](https://arxiv.org/abs/2406.10522) random-allocation contest 540.

| Chapters 1–2 | Caption pools | Captions |
|---|---:|---:|
| Approximately uniform exposure | 22 | 137,879 |
| Predominantly uneven exposure | 359 | 2,137,591 |
| Random allocation, contest 540 | 1 | 4,475 |
| **Total** | **382** | **2,279,945** |

Promising captions can attract more votes under adaptive sampling. More votes improve precision, but the choice of which entries to show can still affect comparisons. We report these groups separately and interpret the results as associations.

Chapter 3 starts with the original 22 drawings and extends to **378 contests** using NextML's historical files. Ten early contests use different voting runs. Four contests with anomalous vote counts are excluded. Repeating the main Chapter 1–2 comparisons without those four leaves the conclusions unchanged.

## Explore the evidence

- [Results notebook](results.ipynb) — the complete analysis, figures and conclusions in one executed notebook.
- [Family audit](notebooks/family_review.ipynb) — 24 sampled groups of related captions, with the [review protocol](reports/review/README.md).
- [Topic list appendix](notebooks/topic_lexicon.ipynb) — how we identified references to the news and checked them against blind human labels for 877 captions.
- [Chapter 3 report](reports/ch3_world_report.md) and [nine-year extension](reports/ch3_extension_report.md) — Wikipedia attention, voting simulations, finalist comparisons and limitations.

## Reproduce the results

Open the executed notebook to read the results without downloading data. To run it yourself, follow the [setup guide](docs/reproduction.md) with the course ZIP and Python 3.12. On a fresh checkout, set only `DOWNLOAD_FEATURES = True` for the first run. Leave `BUILD_MISSING_FEATURES = False`. The public [feature release](https://huggingface.co/datasets/thatsfunnynocap/newyorker-caption-features) works on CPU and excludes the original caption text and drawings.

The 4.72 GiB archive stores MiniLM and CLIP vectors in FP16, SmolLM2 scores as scalars and TF-IDF as sparse FP32 matrices. Our [storage check](reports/fp16_storage_validation.json) retained 99.99% of the tested MiniLM neighbours and 99.86% of the CLIP neighbours.

The notebook calls [Python modules](src/) and reads the saved [Chapter 3 checks](reports/ch3_checks/) and [extension tables](reports/ch3_extension/). The [full rebuild instructions](docs/reproduction.md#chapter-3-checks-and-extension) cover the historical inputs separately. Run `python -m pytest tests -q -rs` to check the analysis code.

## Contributions and AI use

| Member | Contribution |
|---|---|
| **Pablo** | Curated the initial data, studied voting patterns, piloted Chapter 1 and labelled Chapter 3 captions blind. Co-designed the website and checked its claims against the notebook. |
| **Nathan** | Introduced the dataset and developed the initial Chapter 2 wording features and prediction experiments. Co-designed the website and checked its claims against the notebook. |
| **Roger Baiges** | Led the data audit and expanded Chapters 1–2 to 382 pools. Built the feature pipeline, validated FP16 and published the Hugging Face release. Reviewed 24 families, tested robustness and refined the figures. |
| **Zhiqian** | Built the Wikipedia datasets and dated topic lists. Led Chapter 3, including the voting simulations, attention tests and 378-contest extension, and developed the first web prototype. |
| **Zhihao** | Labelled Chapter 3 captions blind, integrated the P3 analyses and aligned the notebook, findings and documentation across chapters. |

LLMs assisted with coding, debugging, presentation, initial semantic review of joke families, and draft topic-lexicon labelling. A project author confirmed all family assessments, and Chapter 3 reports blind human annotations separately from model drafts. The authors remain primary authors and take full responsibility for the work.
