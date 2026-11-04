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

## Chapter 2: the wording (same joke, which version wins?). Owner: Nathan, Zhihao
| item | status | evidence so far (`reports/ch2_wording_report.md`) |
|---|---|---|
| Features + same-joke fixed-effects regression | pilot done | exclamation (−0.048, 22/22) and GPT-2 surprisal (−0.039, 21/22) lose; joke 67% vs versions 33% of real differences, and our 17 features capture 3% of the versions part |
| Pair prediction on unseen cartoons, TF-IDF baseline | pilot done | confident pairs: features 58.8%, TF-IDF 56.0%, both 60.7% |
| Next steps | todo | hand-validate clusters (P2 if time allows), non-linear length, caption-level required knowledge (P3) |

## Chapter 3: the outside world (topical humor)
| item | owner | status | notes |
|---|---|---|---|
| Topic lexicons, bursts, Wikipedia pageviews | ? | doing | early: COVID 5.9% of captions in 2020, ρ = 0.71 with Wikipedia; topical jokes score lower |
| Contest dates | ? | todo | use `load_official()` (official numbers); NextML numbers are shifted in 645–659 |

## P2 deliverables (deadline: Fri 6 Nov 2026, 23:59 CET)
Full tracker: `reports/p2_checklist.md`.

| item | owner | status |
|---|---|---|
| `README.md` proposal (≤ 1000 words: abstract, RQs, datasets, methods, timeline, team) | Nathan | doing |
| `results.ipynb` (single notebook, pipeline + math + preliminary results): reserved for the team merge. `results_chapter2.ipynb` holds Data + Ch.2, with Ch.1 and Ch.3 sections reserved for the team | team | todo |
| `pip_requirements.txt` | Pablo | done |

## Open questions
- Why was voting uniform in 635–659? It is undocumented: NextML docs say "adaptive" and the files say
  `lil-KLUCB`. State this in the notebook (TA asked to show the evidence and mention the label).

## Log (only entries whose *why* matters later)
- 2026-11-04: Contest 540 is a sanity check only, not a replication or a basis for verdicts. One cartoon of its size gets the expected sign 100% of the time for exclamation and about 50–60% for null features, so it can't confirm or overturn much.
- 2026-11-04: Automatic searches for caption–anomaly links found nothing; do not retry (`MS3/uncanny/findings.md`). Lead for Ch.1 Q3: middle-distance captions win in 18/22, but not on 540.
- 2026-11-03: Ch.2 target is the z-score, not `#votes`. `end_surprisal` must drop trailing punctuation, or it
  measures the final period (first version gave a false effect).
- 2026-11-03: Uniform set curated to 22 cartoons. Three snapshot duplicates, 657.csv belongs to image
  656, numbering shifted vs official. Evidence: finalists search + CLIP matching + NextML issue #38.
