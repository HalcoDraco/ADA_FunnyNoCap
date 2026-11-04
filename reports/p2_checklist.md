# Milestone 2 checklist

*Deadline: Fri 6 Nov 2026, 23:59 CET. Last updated: 4 Nov 2026.*

Tracks each P2 objective, deliverable and TA feedback point against where we address it. Check it after
any work on the project and update it when something changes. The source of truth is `project_statement.md`.

✅ done · 🟡 partly done · ⬜ not started

Notebooks: **Ch.2** = [`results_chapter2.ipynb`](../results_chapter2.ipynb) (shared; Ch.1 and Ch.3 sections reserved), **Pablo** =
[`pablo_ch1_eda.ipynb`](../notebooks/pablo_ch1_eda.ipynb), **Intro** =
[`dataset_intro.ipynb`](../notebooks/dataset_intro.ipynb). README sections are in [`README.md`](../README.md).

## Milestone 2 objectives

| | Objective | README | Notebook | Still to do |
|---|---|---|---|---|
| ✅ | Clear project and goals | Abstract, Research questions | Ch.2 intro | None |
| 🟡 | Feasibility shown | Methods | Pablo §6; Ch.2 §2.2–2.6 | Ch.3 pilot or scale-down |
| ✅ | Preprocessing | Data | Pablo §3; Ch.2 §2.1 | None |
| 🟡 | Descriptive statistics | None needed | Pablo §2–5; Intro §5; Ch.2 §2.1 | Ch.3 EDA |
| 🟡 | Handles the data size | Data | Intro opening | Add a note to Ch.2 |
| ✅ | Understands formats, distributions, missing values, correlations | None needed | Pablo §1–5; Intro §1–5; Ch.2 Data | None |
| 🟡 | Enrich, filter, transform | Data, Methods | Pablo §3–6; Ch.2 §2.1 | Ch.3 data |
| 🟡 | Methods with essential math | Methods | Ch.2 §2.3 and §2.5; Pablo | Check Ch.1 at merge; Ch.3 has none |
| 🟡 | Alternatives dropped | Alternatives dropped | Not a clear section | Add to Ch.2 |
| ✅ | Communication plan | Communication | Not needed | None |
| 🟡 | Critical awareness | Why 22 cartoons is crucial | Ch.2 §2.7–2.8 | Add cluster caveat |

## Required deliverables

| | Deliverable | Where | Still to do |
|---|---|---|---|
| ✅ | Title and abstract (150 words max) | README | None |
| ✅ | Research questions | README | None |
| 🟡 | Additional datasets | README | Test the Wikipedia pageviews source, or cut it |
| ✅ | Methods | README | None |
| 🟡 | Timeline | README | Team agrees the dates |
| 🟡 | Team organization | README | Add teammates and owners |
| ✅ | Questions for TAs | README | None |
| 🟡 | Single main notebook | `results_chapter2.ipynb` now has one Ch.2 notebook and reserved Ch.1 and Ch.3 sections | Add Ch.1 and Ch.3, then make it `results.ipynb` |
| ✅ | Logic in external modules | `src/` | Commit `wording.py` |
| 🟡 | Template structure | Repo | Delete placeholders |
| ⬜ | Everything on GitHub | Repo | Commit, push, confirm the submission repo |

## TA feedback

| | Feedback | Where we address it | Still to do |
|---|---|---|---|
| ✅ | Use MiniLM and CLIP as feature extractors only | README: Joke clusters | None |
| ✅ | Keep TF-IDF or bag-of-words as a baseline | Pablo §6.1; Ch.2 §2.5 | None |
| ✅ | Try CLIP on a few cartoons first | Pablo §3.3 and §6.3; README: Alternatives dropped | None |
| ✅ | Treat voting periods separately | README: Why 22 cartoons is crucial | None |
| 🟡 | Show the uniform evidence and mention the label | README: Why 22; Ch.2 Data; Pablo §2–3 | Keep it in the merge |
| ✅ | Explain 25 files becoming 22 cartoons | README: Why 22; Pablo §3 | None |
| ✅ | Conclusions apply to few cartoons | README: Why 22; Ch.2 §2.8 | None |
| ✅ | Reliability weighting doesn't remove selection | README: Why 22; Ch.2 Data | None |
| ✅ | Use contests that have descriptions | README: Additional datasets (all 22 have them) | None |
| ✅ | Validate generated descriptions if used | Not used in the main analysis | Only needed for an extension |
| ✅ | Pick two questions per chapter | README: Research questions | None |
| 🟡 | Reduce Ch.3 if time is short | README: Research questions | Team decision |

## Next steps, in order

- [ ] Add the data-size note, dropped alternatives and cluster caveat to Ch.2
- [ ] Decide what happens with Chapter 3, and who owns it
- [ ] Add teammates and agree the timeline in the README
- [x] Combine the two Ch.2 notebooks and reserve Ch.1 and Ch.3 sections
- [ ] Add Ch.1 and Ch.3, keeping the uniform evidence, then make it `results.ipynb`
- [ ] Check the Ch.1 math in the merged notebook
- [x] Run the current notebooks end to end (4 Nov)
- [ ] Run All again after Ch.1 and Ch.3 are added
- [ ] Clean up the repo
- [ ] Commit, push and confirm the submission repo
