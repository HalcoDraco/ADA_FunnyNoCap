# Milestone 2 checklist

*Deadline: Fri 6 Nov 2026, 23:59 CET. Last updated: 6 Nov 2026.*

Tracks each P2 objective, deliverable and TA feedback point against where we address it. Check it after
any work on the project and update it when something changes. The source of truth is `project_statement.md`.

✅ done · 🟡 partly done · ⬜ not started

Main submission notebook: [`results.ipynb`](../results.ipynb), executed with visual Data EDA and Chapters 1–3. Working notebooks:
[`Nathan`](../notebooks/nathan_ch2_wording.ipynb), [`Pablo`](../notebooks/pablo_ch1_eda.ipynb), [`Zhiqian`](../notebooks/zhiqian_ch3_world_eda.ipynb).
README sections are in [`README.md`](../README.md). Manual semantic family validation and the human check of the Chapter 3 labels remain open.

## Milestone 2 objectives

| | Objective | README | Notebook | Still to do |
|---|---|---|---|---|
| ✅ | Clear project and goals | Abstract, Research questions | Main notebook introduction and chapter questions | None |
| ✅ | Feasibility shown | Methods | Main notebook §1–3 | None |
| ✅ | Preprocessing | Methods: Data and sample | Main notebook §0: counts recomputed, snapshots replaced, five rows excluded | None |
| ✅ | Descriptive statistics | Methods: Data and sample | Main notebook §0: all-CSV audit, galleries, quality, allocation, distributions and length–rating plot; §3 topic shares | None |
| ✅ | Handles the data size | Methods: Data and sample | Main notebook §0; resumable feature build, local caches documented in `docs/development.md` | None |
| ✅ | Understands formats, distributions, missing values, correlations | None needed | Main notebook §0: variable table, audit of missing text, distributions; §2 score correlations | None |
| ✅ | Enrich, filter, transform | Additional datasets, Methods | Main notebook §0 and §3 | None |
| ✅ | Methods with essential math | Methods | Main notebook §0–3: ratings and z, ICC, fixed effects, pair model, within-drawing differences | None |
| ✅ | Alternatives dropped | Alternatives dropped | Main notebook §0.5 and §1.3: allocation scope and generic models with lexical baseline | None |
| ✅ | Communication plan | Communication | Not needed | None |
| ✅ | Critical awareness | Methods | Main notebook §1.1–1.3 and §2: grouping, noise, causality, cartoon dependence and leakage limits | Actual manual validation still pending |

## Required deliverables

| | Deliverable | Where | Still to do |
|---|---|---|---|
| ✅ | Title and abstract (150 words max) | README | None |
| ✅ | README length (≤ 1000 words) | README; setup and repository guide in `docs/development.md` | None |
| ✅ | Research questions | README | None |
| ✅ | Additional datasets | README | None: Wikipedia sources tested in Chapter 3 |
| ✅ | Methods | README | None |
| 🟡 | Timeline | README | Team agrees the dates |
| 🟡 | Team organization | README | All five members listed; team confirms roles |
| ✅ | Questions for TAs | README | None |
| 🟡 | Single main notebook | `results.ipynb` presents Data + Ch.1–3, executed | Human family and Chapter 3 label validation |
| ✅ | Logic in external modules | `src/` | None |
| ✅ | Template structure | `src/`, `notebooks/`, `reports/`, `tests/`; original examples in `archive/template/` | None |
| 🟡 | Everything on GitHub | Repo: `main` pushed to `origin` (6 Nov) | Confirm the official submission repo |

## TA feedback

| | Feedback | Where we address it | Still to do |
|---|---|---|---|
| ✅ | Use MiniLM and CLIP as feature extractors only | README: Semantic families; main notebook §1 | None |
| ✅ | Keep TF-IDF or bag-of-words as a baseline | Main notebook §1 (neighbour scores) and §2 (prediction) | None |
| ✅ | Try CLIP on a few cartoons first | Pablo §3.3 and §6.3; README: Alternatives dropped | None |
| ✅ | Treat voting periods separately | README: Methods | None |
| ✅ | Show the uniform evidence and mention the label | README: Methods; main notebook §0 | None |
| ✅ | Explain 25 files becoming 22 cartoons | README: Methods; main notebook §0 | None |
| ✅ | Conclusions apply to few cartoons | README: Methods; main notebook conclusion | None |
| ✅ | Reliability weighting doesn't remove selection | README: Methods | None |
| ✅ | Use contests that have descriptions | README: Additional datasets (all 22 have them) | None |
| ✅ | Validate generated descriptions if used | Not used in the main analysis | Only needed for an extension |
| ✅ | Pick two questions per chapter | README: Research questions | None |
| 🟡 | Reduce Ch.3 if time is short | README: Research questions, timeline | Ch.3 kept compact and descriptive; team decides P3 scope |

## Next steps, in order

- [x] Add the data-size note, dropped alternatives and cluster caveat in Roger V3
- [x] Decide what happens with Chapter 3, and who owns it (Zhiqian; integrated on branch `zhihao`)
- [x] Add teammates to the README
- [ ] Agree the timeline in the README
- [x] Combine the two Ch.2 notebooks and reserve Ch.1 and Ch.3 sections
- [x] Integrate visual EDA and Ch.1–2 in Roger V3, retaining the allocation evidence
- [x] Replace the personal draft with one executed main notebook at `results.ipynb` (Data + Ch.1 + Ch.2)
- [x] Review the numerical interpretation and simplify the presentation; keep semantic validation explicitly open
- [x] Include essential math and inspect grouping/coverage sensitivity; primary cut comes from similarities, not ratings
- [x] Run the current notebooks end to end (4 Nov)
- [x] Run All after the final Data / Ch.1 / Ch.2 visual revision (6 Nov)
- [x] Run All again after Chapter 3 and the figure/text revision (6 Nov): full run including the course audit, 0 errors, saved outputs reproduced
- [x] Organize notebooks, P3 scripts and reports; archive the original template examples (5 Nov)
- [x] Execute GPU preprocessing and verify all 22 contests: MiniLM, CLIP-B/32 and SmolLM2 scores; keep results in `data/interim/gpu_bundle/`, archive execution ZIPs privately in ignored `.local/`
- [x] Adapt and execute the main notebook using the verified bundle; cache CPU neighbours/trees, compare three cuts, run held-out TF-IDF/style/LM ablation
- [ ] Complete `reports/review/semantic_families_review.csv` with human judgments
- [ ] Check the 877 draft Chapter 3 labels by hand (`label_check` in `data/lexicon/validation_sample.csv`)
- [x] Add the dataset diagram, simpler plots, length/neighbour checks and opt-in reconstruction instructions
- [x] Commit, merge into `main` and push (6 Nov)
- [ ] Confirm the official submission repo
