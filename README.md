# What makes a caption win?

*The New Yorker Cartoon Caption Contest · ADA 2026 · Group 33, ThatsFunnyNoCap*

One drawing, thousands of possible punchlines. We study how a caption's **idea**, **wording**
and **references to the outside world** relate to its crowd rating (and, in Chapter 3,
to the magazine's official finalists). Here, “win” means a higher mean reader rating,
rather than the editorial winner.

Start with the executed **[results notebook](results.ipynb)**. The
[reproduction guide](docs/reproduction.md) covers setup, data and cached features. Two
supporting notebooks sit alongside the main report: the
[visual family audit](notebooks/family_review.ipynb) and the
[2018–19 topic lexicon construction](notebooks/topic_lexicon.ipynb).

> **Data story:** Under development on the website branch; link to the published site will be added here upon deployment.

![One drawing and three captions](reports/figures/project/01_one_cartoon.png)

## Questions and findings

| Chapter | Question | What we find |
|---|---|---|
| 1 · The idea | Do captions with closer neighbours receive higher ratings? | Yes. Median MiniLM neighbour–rating correlation is 0.203 (22 uniform), 0.133 (359 uneven) and 0.430 (Contest 540), surviving length and predictability controls. TF-IDF is at least as strong. Within-family agreement drops outside the 22-drawing reference window. |
| 2 · The wording | Within related jokes, can formulation predict the better-rated version? | Barely. Within-family $R^2$ is 0.017 in the 22 drawings and 0.004 in the wider pools. Held-out pair accuracy reaches 53.8% originally and 52.4% in the extension, with language scores offering no consistent gain. |
| 3 · The outside world | Do topical references score better, follow the news, or divide voters? | Over one season (22 drawings) and nine years (378 contests), topical captions track Wikipedia attention ($\bar{\rho}=0.31$, 45/48 topics positive) but score no higher and reach the official finals far less often (5 vs 19.7 expected). At equal ratings they draw more extreme votes (+1.39 pp in 22/22 core drawings; +0.79 pp in 332/366 archive contests; +1.36 pp in the 23-contest uniform anchor), driven mainly by politics. |

All findings are **observational associations in filtered submissions**, not causal editing rules.

## From P2 to P3

P2 analysed **22 approximately uniform-exposure pools**. P3 audits all **384 course exports**,
replaces three verified cumulative snapshots, and removes rows without usable text, leaving
**2,275,470 captions in 381 pools**, plus **4,475 captions from `540_Random.csv`**:

| Scope | Source group / exclusion | Pools | Captions | Role |
|---|---|---:|---:|---|
| Chapters 1–2 | Approximately uniform exposure | 22 | 137,879 | Core P2 reference |
| Chapters 1–2 | Predominantly uneven exposure | 359 | 2,137,591 | Wider replication |
| Chapters 1–2 | Random sampling · Contest 540 | 1 | 4,475 | Separate random check |
| **Chapters 1–2 total** | **All usable pools** | **382** | **2,279,945** | |
| **Chapter 3 (2018–19)** | **Core news window (`635–659`)** | **22** | **137,879** | **Detailed validation & checks** |
| **Chapter 3 (2016–2024)** | **Whole archive (excl. 591, 592, 599, 600)** | **378** | **2,255,721** | **Long-run extension (`23` uniform anchor)** |

Source groups describe observed vote exposure, not a recovered allocation algorithm. Ratings
are standardised within each pool and compared separately across exposure groups. Precision
and empirical-Bayes weighting reduce measurement noise without removing adaptive selection.
Chapter 3 never applies its 2018–19 lexicon blindly across years; the 2016–2024 extension uses
a separate 100-topic lexicon with explicit active date windows.

## Methods and limits

- **Preparation:** stable submission IDs, count-based ratings and within-pool standardisation.
  Original text and votes are not imputed; repeated submissions remain separate. Missing
  descriptions and unresolved image links are flagged rather than silently dropping text.
- **Neighbours:** MiniLM and a separate TF-IDF baseline, using 5/10/20 neighbours within each
  pool. Word count and frozen-language-model surprise provide descriptive controls.
- **Families:** average-linkage cosine clustering inside each pool, with three outcome-blind
  cuts calibrated on the original sample and frozen for the extension. Main-cut families
  cover about 10% of captions; within-family rating agreement drops in the wider data.
  The [semantic family audit](notebooks/family_review.ipynb) inspects 24 size-weighted
  families (78 rows, 71 distinct texts; [protocol](reports/review/README.md)), confirming 19
  shared punchlines, 3 contrastive meaning flips and 2 uncertain cases.
- **Wording:** family fixed effects, drawing-clustered standard errors, multiple-testing
  correction, repeated-text deduplication checks and held-out pair prediction (learning
  vocabulary and scaling on training drawings only; known identical images share a fold).
- **Topics (Chapter 3):**
  - *Core (2018–19):* frozen 20-topic lexicon validated by two blind human annotators on 877
    captions ($\kappa = 0.99$, precision 0.94, pooled recall 0.86); 212 pinned Wikipedia
    *Current events* revisions; split-vote, simulated-null, evergreen-names placebo and
    shift-test attention checks ([core report](reports/ch3_world_report.md),
    [checks](reports/ch3_checks/summary.md)).
  - *Extension (2016–2024):* frozen 100-topic time-windowed lexicon (77 confirmatory) across
    4 vote regimes and 7 news epochs; human precision check on 437 in-window matches (0.97
    unweighted, 0.93 weighted) with post-hoc COVID sensitivity; 5 pre-specified robustness
    checks including adaptive-voting replays and finalist analysis
    ([extension report](reports/ch3_extension_report.md),
    [design](docs/ch3_extension_design.md), [story guide](docs/ch3_story.md)).

## Data and reusable features

The course archive derives from [NextML's crowd-rating data](https://arxiv.org/abs/2406.10522).
Additional sources are pinned NextML contest 540 and official dates,
[Hessel et al.'s scene annotations](https://aclanthology.org/2023.acl-long.41/), source-provided
scene descriptions, and Wikipedia *Current events*/pageviews.

Frozen **MiniLM-L6-v2** (22.7M parameters), **CLIP ViT-B/32** (151.3M) and
**SmolLM2-135M Base** (134.5M) provide saved features; none is trained on our ratings.
The public [Hugging Face feature release](https://huggingface.co/datasets/thatsfunnynocap/newyorker-caption-features)
is **4.72 GiB**, version `v1.0`, with model revisions, row identifiers, checksums and a
[dataset card](docs/huggingface_dataset_card.md). FP16 halves vector storage while
preserving 99.99%/99.86% of checked top-10 neighbours for MiniLM/CLIP
([validation report](reports/fp16_storage_validation.json)).

## Run and navigate

Use the [reproduction guide](docs/reproduction.md) to set up the Python environment and raw
inputs. Two switches in `results.ipynb` are **False by default**:

- `DOWNLOAD_FEATURES`: restore missing features from the pinned public release.
- `BUILD_MISSING_FEATURES`: compute missing stages on a separately configured CUDA machine.

Normal analysis runs on CPU with cached results and requires no model weights.
`src/` holds the modular pipeline, `tests/` holds the unit tests (`python -m pytest tests -q`),
and [`reports/figures/project/`](reports/figures/project/) holds the exported PNG/SVG figures
(`00_data_map` through `17_covid`).

## Contributions

| Member | Contribution |
|---|---|
| Pablo | Initial data curation, sampling-era analysis, Chapter 1 exploration and pilots; second blind annotator for Chapter 3 validation; data story |
| Nathan | Dataset introduction, initial Chapter 2 features, models and experiments; data story |
| Roger Baiges | Led P3 data auditing and expansion of Chapters 1–2 to all 382 pools; built the feature pipeline, validated FP16 storage and published the Hugging Face release; added the 24-family semantic audit, repeated-text checks and final notebook/figure refinements |
| Zhiqian | Chapter 3 Wikipedia sources, core and 2016–2024 time-windowed topic lexicons, polarization/placebo/attention checks, extension to 378 contests and initial web prototype |
| Zhihao | First blind annotator for Chapter 3 lexicon validation; P3 branch integration, cross-chapter consistency review, notebook explanations and documentation alignment |

## AI use

LLMs assisted with coding, debugging, presentation, the initial semantic review of joke
families and draft labelling for topic-lexicon checks. A project author confirmed all family
assessments, and Chapter 3 reports human blind annotations separately from model drafts.
The authors remain primary authors and take full responsibility for the work.
