# PLAN: what makes a caption win?

Shared state of the project, organised by parallel workstreams (no implied order). Update the row you
touch: status, owner, output. Rules for keeping it short are at the end of `CLAUDE.md`.
Status: `todo` · `doing` · `done` · `blocked`. Owner `?` = unassigned.

## Scope (agreed after TA feedback on the P1 proposal)
- Main analysis on the 22 curated uniform-sampling cartoons (`UNIFORM`), within-cartoon comparisons.
  Adaptive eras are an extension only. Reliability weighting reduces noise but not the selection bias.
- Pick the **two strongest questions per chapter**. Ch.1 and Ch.2 share the joke clusters. Ch.3 is the
  first thing to cut if time runs short.
- MiniLM/CLIP are allowed as feature extractors, with a BoW/TF-IDF baseline. Try CLIP on a few cartoons
  before relying on it (TA).
- P2 = cleaned data + preliminary results + documented pipeline in one notebook (logic in `src/`) +
  essential math + evidence of feasibility. The full analysis is for P3.

## Data & infrastructure
| item | owner | status | output / notes |
|---|---|---|---|
| Download script, pinned raw data | Pablo | done | `src/scripts/download_data.py`, `data/raw/MANIFEST.json` |
| Sampling eras + integrity of 635–659 | Pablo | done | `UNIFORM` in `src/data/nextml.py`; notebook §2–3 |
| Descriptions with source column | Pablo | done | `load_descriptions()`; all 22 uniform cartoons have human ones |
| Validate GPT-4o vs human descriptions (only needed outside the uniform set) | ? | todo | 231 contests have both, a ready validation set |
| EDA for Ch.2 / Ch.3 (non-overlapping with Ch.1 EDA) | ? | todo | |
| Delete template placeholders (`some_*.py`, empty `*_utils.py`) | ? | todo | |

## Chapter 1: the idea (rare vs common joke). Owner: Pablo
| question | status | evidence so far (`reports/ch1_eda_report.md`) |
|---|---|---|
| Q1 Do common or unique ideas win? | pilot done | k-NN density vs z positive in 22/22 cartoons (ρ 0.20; TF-IDF 0.25), mostly because isolated captions lose. "Common" = many distinct phrasings (the pool is de-duplicated) |
| Q2 How much of the score does the idea explain? | pilot done | joke-cluster ICC 0.46–0.60 (null 0.005, ceiling ≈ 0.8). Never report raw η² |
| Q3 Sweet spot in closeness to the image? | pilot done (weak) | off-image captions lose (21/22), literal ones gain nothing (p 0.05–0.13) |
| Next steps | todo | choose 2 questions (suggested: Q1 + Q2), hand-validate clusters, threshold sensitivity + HDBSCAN, replicate on cartoon 540, mixed model with cartoon random effects |

## Chapter 2: the wording (same joke, which version wins?)
| item | owner | status | notes |
|---|---|---|---|
| Length, rare words, proper names (spaCy), GPT-2 perplexity | ? | doing | early: best at 7–9 words (uniform era: 7–11 words), more predictable captions win |
| Paired comparisons within joke clusters | ? | todo | reuse `cluster_captions` from Ch.1 |

## Chapter 3: the outside world (topical humor)
| item | owner | status | notes |
|---|---|---|---|
| EDA: world timeline (Wikipedia), caption terms, topic lexicon v1 (frozen), first look at scores | Zhiqian | done (draft) | `notebooks/zhiqian_ch3_world_eda.ipynb`, `reports/ch3_world_report.md`, `src/data/wikipedia.py`, `src/models/world.py`, `data/lexicon/`. 20 topics, 2.6% of captions; 54% image-triggered. First look: score Δz mixed (11/22), polarization higher in 22/22 (not tested) |
| Check the 877 draft validation labels (`data/lexicon/validation_sample.csv`, `label_check`) | ? (not Zhiqian) | todo | labels are an LLM draft; needed before P1/P2 |
| P1: does a topical reference change z within cartoon? | Zhiqian | todo | sign test / Wilcoxon over 22 cartoons, within-cartoon permutation, Holm, length + placebo controls |
| P2: do topical references polarize votes at equal score? | Zhiqian | todo | quadratic residual in score; also score-bin matching and multinomial resampling (possible artefact) |
| Contest dates | Zhiqian | done | `official` from `load_official()`; submission window assumed [submission_end − 6, submission_end] |

## P2 deliverables (deadline: ?)
| item | owner | status |
|---|---|---|
| `README.md` proposal (≤ 1000 words: abstract, RQs, datasets, methods, timeline, team) | ? | todo |
| `results.ipynb` (single notebook, pipeline + math + preliminary results) | ? | todo |
| `pip_requirements.txt` | Pablo | done |

## Open questions
- Why was voting uniform in 635–659? It is undocumented: NextML docs say "adaptive" and the files say
  `lil-KLUCB`. State this in the notebook (TA asked to show the evidence and mention the label).

## Log (only entries whose *why* matters later)
- 2026-11-03: Uniform set curated to 22 cartoons. Three snapshot duplicates, 657.csv belongs to image
  656, numbering shifted vs official. Evidence: finalists search + CLIP matching + NextML issue #38.
