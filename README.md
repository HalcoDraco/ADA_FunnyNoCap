# What makes a caption win?

*The New Yorker Cartoon Caption Contest · ADA 2026 · Group 33, ThatsFunnyNoCap*

![One drawing and three captions](reports/figures/project/01_one_cartoon.png)

*One cartoon and three of its captions, ordered by crowd rating.*

Every week, thousands of readers write punchlines for the same *New Yorker* cartoon, and the crowd rates each caption as *not funny* (1), *somewhat funny* (2), or *funny* (3). Because every writer responds to the exact same drawing, we can ask what separates higher-rated captions from the rest.

We investigate this question across three chapters — the **idea**, the **wording**, and **references to the outside world** — first on a clean 22-cartoon benchmark with roughly equal vote exposure, and then across the full 2016–2024 archive of more than **2.2 million captions**. Here, "win" means a higher mean crowd rating (with Chapter 3 also checking who reaches the magazine's official finalist list). All findings are observational associations, not causal rules for writing jokes.

Start with the executed **[results notebook](results.ipynb)**. Supporting resources include the [reproduction guide](docs/reproduction.md), the [visual family audit](notebooks/family_review.ipynb), and the [2018–19 topic lexicon notebook](notebooks/topic_lexicon.ipynb).

> **Data story:** Under development on the `website` branch; the published URL will be linked here upon deployment.

---

## Research questions and key findings

| Chapter | Question | What we find |
|---|---|---|
| **1 · The idea** | Do captions with closer neighbours receive higher ratings? | **Yes.** Captions in denser semantic neighbourhoods rate higher across all data groups (MiniLM median $\rho = 0.203$ in the 22 uniform pools, $0.133$ in the 359 uneven pools, $0.430$ in Contest 540), even after controlling for length and predictability. Classical `TF-IDF` matches or beats `MiniLM`. However, within-family rating agreement drops sharply outside the 22 uniform pools. |
| **2 · The wording** | Within related jokes, can wording predict the better-rated version? | **Barely.** Once captions are grouped into provisional joke families, wording features explain almost none of the remaining rating variance ($R^2 = 0.017$ in the 22 pools; $0.004$ in the wider data). Held-out pair prediction on unseen cartoons reaches only $53.8\%$ (22 pools) and $52.4\%$ (extension), with language-model surprise adding no consistent gain. |
| **3 · The outside world** | Do topical references follow the news, score higher, or divide voters? | **They divide voters without winning.** Captions track weekly Wikipedia attention ($\bar{\rho} = 0.31$, $45/48$ topics positive), yet show no rating advantage and appear far less often among official finalists ($5$ vs $19.7$ expected). At comparable ratings, topical captions draw more extreme votes (**+1.39 pp** in $22/22$ core cartoons; **+0.79 pp** across $332/366$ archive contests; **+1.36 pp** in the 23 uniform-anchor contests), driven mainly by politics. |

**Takeaway:** Sharing a common idea gives a modest lift, tweaking the wording of the same joke rarely changes its fate, and joking about the news is a high-variance bet that splits the room without winning more often.

---

## Data and exposure regimes

![Data map](reports/figures/project/00_data_map.png)

*One drawing, thousands of captions, crowd ratings, scene descriptions, and Wikipedia context.*

Our primary corpus comes from [NextML's crowd-rating archive (Zhang et al., 2024)](https://arxiv.org/abs/2406.10522). After auditing all 384 course exports, replacing three cumulative snapshots, dropping unusable text rows, and adding the pinned random-sampling check (`Contest 540`), Chapters 1–2 cover **382 caption pools (2,279,945 captions)** across 2016–2024:

| Source group | Pools | Captions | How votes were collected | Role in the study |
|---|---:|---:|---|---|
| **Core benchmark (`635–659`)** | 22 | 137,879 | Approximately uniform exposure | Cleanest 2018–19 reference |
| **Random sampling (`Contest 540`)** | 1 | 4,475 | Pure random sampling | Independent uniform check |
| **Wider archive** | 359 | 2,137,591 | Adaptive sampling (uneven exposure) | Large-scale replication |

In adaptive contests, promising captions are shown to many more voters. Because weighting reduces noise without removing this selection bias, we **standardise ratings within each pool** (`z-score`) and **report exposure groups separately**. Together, the 22 core pools and Contest 540 form a **23-contest uniform anchor**.

Chapter 3 first examines the 22 core cartoons (`137,879` captions) in depth, and then extends to **378 usable contests (`2,255,721` captions)** from 2016–2024 (excluding four contests with corrupted vote counts: `591`, `592`, `599`, `600`). Additional inputs are pinned NextML contest dates, [Hessel et al.'s (2023)](https://aclanthology.org/2023.acl-long.41/) scene descriptions, and Wikipedia *Current events* / pageview series.

---

## Methods in brief

- **Neighbours & families (Chapter 1):** Within each pool, we compute mean cosine similarity to the 5, 10, and 20 nearest neighbours using frozen `MiniLM-L6-v2` and a `TF-IDF` baseline, plus `CLIP ViT-B/32` image–caption alignment. Average-linkage clustering with three frozen cuts groups roughly 10% of captions into semantic families. An author-confirmed [visual audit of 24 families](notebooks/family_review.ipynb) (`78` rows; [protocol](reports/review/README.md)) finds 19 shared punchlines, 3 meaning-flipping contrasts, and 2 uncertain cases.
- **Wording & transfer (Chapter 2):** Inside semantic families, we fit fixed-effects regressions across 17 surface, lexical, sentiment, and `SmolLM2-135M` predictability features with drawing-clustered standard errors, plus a repeated-text deduplication check. Held-out pair prediction learns scaling and vocabulary only on training cartoons.
- **Topical references (Chapter 3):**
  - *Core (2018–19):* A frozen 20-topic lexicon (`2.6%` topical; `54%` triggered by the drawing) validated blind by two team annotators on 877 captions ($\kappa = 0.99$, precision $0.94$, pooled recall $0.86$), paired with 212 pinned Wikipedia *Current events* revisions, split-vote halves, 200 simulated nulls, an evergreen-names placebo ($+0.24\text{ pp}$), and a shift test for Wikipedia attention ([core report](reports/ch3_world_report.md), [checks](reports/ch3_checks/summary.md)).
  - *Extension (2016–2024):* A separate 100-topic lexicon with explicit active date windows (`77` confirmatory), human precision checks on 437 in-window matches ($0.97$ unweighted, $0.93$ weighted), adaptive-voting replay checks, finalist counts, and post-hoc COVID sensitivity ([extension report](reports/ch3_extension_report.md), [design](docs/ch3_extension_design.md), [story guide](docs/ch3_story.md)).

---

## Reproducibility and navigation

- **Precomputed features:** Frozen `MiniLM`, `CLIP`, `SmolLM2`, and `TF-IDF` features are stored in FP16 (`4.72 GiB`, preserving `99.99%`/`99.86%` of checked top-10 MiniLM/CLIP neighbours; [validation](reports/fp16_storage_validation.json)) and published on [Hugging Face (`v1.0`)](https://huggingface.co/datasets/thatsfunnynocap/newyorker-caption-features) ([dataset card](docs/huggingface_dataset_card.md)).
- **Running locally:** Follow the [reproduction guide](docs/reproduction.md). Both `DOWNLOAD_FEATURES` and `BUILD_MISSING_FEATURES` in `results.ipynb` default to `False` so CPU analyses run from cached inputs without GPU weights.
- **Code & figures:** Modular pipeline logic lives in `src/`, unit tests live in `tests/` (`python -m pytest tests -q`), and exported PNG/SVG figures (`00_data_map` through `17_covid`) live in [`reports/figures/project/`](reports/figures/project/).

---

## Contributions and AI use

| Member | Contribution |
|---|---|
| **Pablo** | Initial data curation, sampling-era analysis, Chapter 1 EDA and pilots; second blind annotator for Chapter 3 validation; data story: designed the website, integrated the P3 results into the story, audited every claim and number against the notebook |
| **Nathan** | Dataset introduction; initial Chapter 2 wording features, pair-prediction models and experiments; data story: designed the website, integrated the P3 results into the story, audited every claim and number against the notebook |
| **Roger Baiges** | Led data auditing and expansion of Chapters 1–2 to all 382 pools; built the feature pipeline, validated FP16 storage and published the Hugging Face release; added the 24-family semantic audit, repeated-text checks, and notebook/figure refinements |
| **Zhiqian** | Chapter 3 Wikipedia sources, core and 2016–2024 time-windowed topic lexicons, polarization/placebo/attention checks, extension to 378 contests, and initial web prototype |
| **Zhihao** | First blind annotator for Chapter 3 lexicon validation; P3 branch integration, cross-chapter consistency review, notebook explanations, and documentation alignment |

LLMs assisted with coding, debugging, presentation, initial semantic review of joke families, and draft topic-lexicon labelling. A project author confirmed all family assessments, and Chapter 3 reports blind human annotations separately from model drafts. The authors remain primary authors and take full responsibility for the work.
