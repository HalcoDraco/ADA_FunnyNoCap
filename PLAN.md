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
| EDA for Ch.2 (non-overlapping with Ch.1 EDA) | ? | todo | Ch.3 EDA done (see Chapter 3) |
| Repository layout and template archive | team | done | Working notebooks in `notebooks/`; P3 reports in `reports/p3/`, scripts in `src/scripts/p3/`; original examples in `archive/template/` |
| Integrated Data + Ch.1 + Ch.2 notebook | Roger | done (executed) | `results.ipynb`: visual data map, 11 figures and all 22 cartoons; 5/10/20-neighbour + length checks, TF-IDF baseline, SmolLM2 scores and held-out ablation. Family validation remains open. Old personal notebook archived privately. |
| Portable GPU preprocessing | Roger | done (results verified) | `data/interim/gpu_bundle/`: 137,879 captions, all 22 contests complete for MiniLM + CLIP-B/32 + SmolLM2-135M. Public opt-in builder: `src/models/gpu_preparation.py`; no automatic installs. CPU analysis caches: `data/interim/project/`. |

## Chapter 1: the idea (rare vs common joke). Owner: Pablo
The chapter tables below record historical pilots; current estimates and checks are in `results.ipynb`.
| question | status | evidence so far (`reports/ch1_eda_report.md`) |
|---|---|---|
| Q1 Do common or unique ideas win? | pilot done | k-NN density vs z positive in 22/22 cartoons (ρ 0.20; TF-IDF 0.25), mostly because isolated captions lose. "Common" = many distinct phrasings (the pool is de-duplicated) |
| Q2 How much of the score does the idea explain? | pilot done | joke-cluster ICC 0.46–0.60 (null 0.005, ceiling ≈ 0.8). Never report raw η² |
| Q3 Sweet spot in closeness to the image? | pilot done (weak) | off-image captions lose (21/22), literal ones gain nothing (p 0.05–0.13) |
| Next steps | todo | choose 2 questions (suggested: Q1 + Q2), hand-validate clusters, threshold sensitivity + HDBSCAN, replicate on cartoon 540, mixed model with cartoon random effects |

## Chapter 2: the wording (same joke, which version wins?). Owner: Nathan
| item | status | evidence so far (`reports/ch2_wording_report.md`) |
|---|---|---|
| Features + same-joke fixed-effects regression | pilot done | exclamation (−0.048, 22/22) and GPT-2 surprisal (−0.039, 21/22) lose; joke 67% vs versions 33% of real differences, and our 17 features capture 3% of the versions part |
| Pair prediction on unseen cartoons, TF-IDF baseline | pilot done | confident pairs: features 58.8%, TF-IDF 56.0%, both 60.7% |
| Next steps | todo | hand-validate clusters (P2 if time allows), non-linear length, caption-level required knowledge (P3) |

## Chapter 3: the outside world (topical humor). Owner: Zhiqian; review and integration: Zhihao
| item | owner | status | notes |
|---|---|---|---|
| EDA: Wikipedia timeline, caption terms, frozen 20-topic lexicon | Zhiqian | done | `notebooks/zhiqian_ch3_world_eda.ipynb`, `reports/ch3_world_report.md`, `src/models/world.py`, `src/data/wikipedia.py`, `data/lexicon/` |
| Integrate Chapter 3 into `results.ipynb` | Zhihao | done (merged into main; `results.ipynb` §3) | topical 2.6%, 54% image-triggered; ratings vs plain mixed (11/22); extreme-vote share higher at equal rating in 22/22 (score-bin matched) |
| Human check of the 877 draft validation labels (`label_check`) | Zhihao + Pablo (labels), Zhiqian (analysis) | done (7 Dec) | blind, two annotators, κ = 0.99, 8 disagreements adjudicated; frozen lexicon vs human labels: precision 0.94, recall 0.86 (pooled ΣTP/Σ(TP+FN); bootstrap 0.83–0.89 only if 'rest' has no misses; Jeffreys credible interval ≈0.52–0.86, since 0/100 sampled 'rest' misses cannot rule out a rate up to ~3%; `world.pooled_interval`); weakest topic `trump` (precision 0.76). Notebook cells 48 and 51 need a rerun |
| Vote-resampling check of the polarization pattern | Zhiqian | done (8 Dec) | `src/models/polarization_checks.py` (split votes into two disjoint halves), `src/models/polarization_null.py` (simulated null + planted positive control), `src/scripts/ch3_polarization_checks.py` → `reports/ch3_checks/`. Topical extreme-vote gap +0.014, 22/22; split halves +0.014 (median 21/22); null mean ≈ 0 (95% −0.001..+0.001), p = 0.005 (200 sims, floor); holds without 647/653/654 (+0.015, 19/19), with the strict lexicon (+0.014) and without `trump` (+0.010, 21/22). By kind (variant `main_by_kind`, 11 Dec): persistent politics +0.018 (22/22), news events +0.012 (18/20), persistent issues +0.005 (13/16; quadratic 11/16, Holm p = 0.06); all survive split halves and the null. Rating gap z +0.06, 11/22, n.s. Cited in `results.ipynb` (cell 58); table and figure still to integrate |
| Pin Wikipedia *Current events* revisions (TA P2 feedback) | Zhiqian | done (9 Dec) | `data/lexicon/current_events_revisions.csv` (212 pages, revid as of the 5 Nov 2026 download); `wikipedia.revision_at` / `load_revisions`; CLI `src/scripts/wikipedia_revisions.py` |
| RQ6 attention test (rotation null, lag and mismatch placebos) | Zhiqian | done (12 Dec) | `src/models/attention_test.py`, `src/scripts/ch3_attention_test.py` → `reports/ch3_checks/attention/`. News events pooled: mean ρ 0.39, p = 0.014; no topic survives Holm; Amazon control also passes (drawing-prompted). Suggestive only |
| Placebo proper nouns (frozen evergreen-name rules) | Zhiqian | done (12 Dec) | `src/models/placebo.py`, `data/lexicon/placebo_names_v1.json`, `src/scripts/ch3_placebo_check.py` → `reports/ch3_checks/placebo/`. Canon +0.0024 vs topical +0.0142 (paired +0.0118, 19/22): effect specific to topical content. Split-vote estimator biased for groups rated above/below plain (free controls −0.0015 on null data) |
| DataFrame copies in Ch3 code (TA P2 feedback) | Zhiqian | done (12 Dec) | `world_flags` + `add_columns` in `project_analysis.py`; `world_tags`/`world_groups` share one implementation; `world_scores` uses only the columns it needs; outputs identical (checks rerun byte for byte). Ch.1–2 copies (`families`, `add_surface_features`, `wording_effects`) left to their owners |
| Integrate checks + human validation into `results.ipynb`; Chapter 3 data-story section | team (Roger coordinates) | todo | after branches are merged; needs Roger's feature bundle for a full rerun |
| Contest dates | Zhiqian | done | `official` via `load_official()`; submission week assumed [deadline − 6 days, deadline] |

## P2 deliverables (deadline: Fri 6 Nov 2026, 23:59 CET)
Full tracker: `reports/p2_checklist.md`.

| item | owner | status |
|---|---|---|
| `README.md` proposal (≤ 1000 words: abstract, RQs, datasets, methods, timeline, team) | Nathan | doing |
| `results.ipynb`: executed main notebook for Data + Ch.1 + Ch.2; semantic family validation still pending. Historical notebooks remain under `notebooks/`; Ch.3 integrated on branch `zhihao` | team | done (family validation open) |
| `pip_requirements.txt` | Pablo | done |

## Open questions
- Why was voting uniform in 635–659? It is undocumented: NextML docs say "adaptive" and the files say
  `lil-KLUCB`. State this in the notebook (TA asked to show the evidence and mention the label).

## Log (only entries whose *why* matters later)
- 2026-12-12: Ch.3 Part 1 done. RQ6 rotation test: the initially proposed "shifts ≥ 8 weeks only" null is anti-conservative on a 212-day series (24–26% false positives), so all 211 rotations are used. Placebo: the extra divisiveness is specific to topical content (canon +0.002 vs topical +0.014). The split-vote check is biased for groups whose rating differs from plain, so the free-controls "not robust" reading was partly an artefact. Non-uniform extension comes next, as a separate add-on that leaves the current chapter unchanged.
- 2026-12-11: Ch.3 by-kind numbers now come from the checks script (`main_by_kind`, Holm across the three kinds; a caption tagged with two kinds counts in both). Before, they came from a one-off run. Lexicon recall stays pooled ΣTP/Σ(TP+FN) (TA); report both the bootstrap (assumes no misses among the 128,510 cue-free untagged captions) and the Jeffreys interval (0.52–0.86).
- 2026-12-08: The Ch.3 extreme-vote gap is not an artefact of rating and split sharing votes: it survives split halves and a simulated null. Controls not prompted by the image (`control_free`: 520 pop-culture/brand captions) show only a small gap (+0.005, 14/16) that exceeds the simulated null but shrinks to +0.003 with split halves (interval includes 0), so it is not robust.
- 2026-11-04: Contest 540 is a sanity check only, not a replication or a basis for verdicts. One cartoon of its size gets the expected sign 100% of the time for exclamation and about 50–60% for null features, so it can't confirm or overturn much.
- 2026-11-04: Automatic searches for caption–anomaly links found nothing; do not retry (`reports/p3/uncanny/findings.md`). Lead for Ch.1 Q3: middle-distance captions win in 18/22, but not on 540.
- 2026-11-03: Ch.2 target is the z-score, not `#votes`. `end_surprisal` must drop trailing punctuation, or it
  measures the final period (first version gave a false effect).
- 2026-11-03: Uniform set curated to 22 cartoons. Three snapshot duplicates, 657.csv belongs to image
  656, numbering shifted vs official. Evidence: finalists search + CLIP matching + NextML issue #38.
