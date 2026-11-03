# CLAUDE.md: FunnyNoCap ("What makes a caption win?")

ADA team project on the New Yorker Cartoon Caption Contest data (NextML). There are three chapters: the
**idea** (rare vs common joke), the **wording** of the same joke, and **references to the outside world**.
This file holds stable conventions and verified facts. Status and assignments live in `PLAN.md`.

## Rules
- `project_statement.md` is the verbatim course statement, the source of truth for deliverables.
  **Never edit it** (people or LLMs). `project_statement.txt` is its raw copy.
- Keep `PLAN.md` current: update your item when you start, finish or change it.
- Logic goes in `src/` modules, and notebooks only call them. Each person explores in
  `notebooks/<name>_<topic>.ipynb`. Only definitive results go into `results.ipynb`, the single graded
  notebook, which needs a documented pipeline and the essential math of each method.
- Never commit data. `data/raw/` and `data/interim/` are gitignored and rebuilt by the scripts.
- Compare captions only within their cartoon (z-scores per cartoon). The main analysis uses the curated
  uniform set (`UNIFORM` in `src/data/nextml.py`), never the raw files 635–659.
- Pretrained models (MiniLM, CLIP, GPT-2) are feature extractors only. Always keep a BoW/TF-IDF
  baseline next to them.

## Setup
```bash
python3.12 -m venv .venv && source .venv/bin/activate   # or: uv venv --python 3.12
pip install -r pip_requirements.txt
python src/scripts/download_data.py      # ~450 MB into data/raw/, commits pinned in MANIFEST.json
pytest                                   # sanity checks of stats + curated data
```
Run notebooks from the repo root or from `notebooks/` (the first cell sets the root). Embeddings are
cached in `data/interim/embeddings/`, keyed by a hash of the inputs.

## Repo map
| path | purpose |
|---|---|
| `src/scripts/download_data.py` | downloads all raw sources (NextML, legacy NextML, Hessel et al., GPT-4o descriptions) |
| `src/data/nextml.py` | loaders + curation: `read_summary`, `load_uniform`, `allocation_table`, `load_descriptions`, `load_official`, `UNIFORM` |
| `src/utils/stats.py` | Gini/allocation stats, reliability, ICC (variance explained by groups), binned curves |
| `src/utils/text.py`, `src/utils/plotting.py` | caption normalisation; shared figure style (`save` → `reports/figures/`) |
| `src/models/embeddings.py` | MiniLM sentence embeddings, CLIP text/image encoders, cached |
| `src/models/ideas.py` | Ch.1 features: k-NN density, neighbour counts, TF-IDF density, joke clusters |
| `notebooks/pablo_ch1_eda.ipynb` | EDA for Ch.1: sampling eras, integrity checks, reliability, pilots |
| `reports/ch1_eda_report.md` | one-page EDA findings + Ch.1 feasibility |
| `results.ipynb`, `README.md` | P2 deliverables (main notebook; proposal ≤ 1000 words). Still template stubs |
| `src/data/some_dataloader.py`, `src/models/some_model.py`, `src/utils/*_utils.py` | template placeholders, to be deleted |

## Data facts (verified 2026-11-03; evidence in `notebooks/pablo_ch1_eda.ipynb`)
- Summary CSV = one row per caption: counts `not_funny/somewhat_funny/funny` → score = mean rating
  (1–3). `precision` is the **standard error**, not a 95% CI. From contest 665 on, some rows have `votes`
  off by one or a stale `mean`, so always load through `read_summary` (it recomputes both).
- Votes are allocated by bandit algorithms (LilUCB → KL-LUCB). Funnier captions get far more votes and
  biased means. **Uniform allocation** is seen only in 635–659 (Gini ≈ 0.04, ρ(votes, score) ≈ 0.03),
  contest 540 (random) and the 510–519 round-robin arms (2–28 votes/caption, too noisy). Files 635–659
  are labelled `lil-KLUCB` anyway (a blanket rename); the cause is undocumented.
- In 635–659: `644/647/656.csv` are later cumulative snapshots of 643/646/655, and `657.csv` holds the
  captions of image `656.jpg`. NextML numbers are the official number + 1 for files 645–659 (+2 for 657),
  and official #646, #656 and #659 have no captions. This leaves **22 cartoons** (`UNIFORM`). Use
  `official` (from `load_official`) for dates.
- Reliability of the within-cartoon score is ≈ 0.8, which caps the variance any feature can explain.
- The voting pool is editor-filtered. From 620 on (and before 541) it has **no exact duplicates**, so
  "common idea" means many distinct phrasings, not many identical submissions.
- Descriptions: Hessel et al. human (250 of 385 contests, ≤ #763), GPT-4o by Zhang et al. (362, 530–895),
  NextML one-liners (137). `load_descriptions` picks one per cartoon and records `description_source`.
  All 22 uniform cartoons have a human description.
- Known bad files: `cartoons/890.jpg` (placeholder), `644.jpg` = `645.jpg`, `607.jpg` = `605.jpg`,
  665/666 near-duplicates, and 591/592 with tiny `precision`.

## Keeping CLAUDE.md and PLAN.md small
- CLAUDE.md: only stable facts and conventions, ≤ ~80 lines. Replace outdated lines; never append history.
- PLAN.md: ≤ ~120 lines. When an item is done, collapse it to one line (result + link). Delete
  superseded details. Keep a log entry only if its *why* will matter later (a decision, a data
  problem, a dead end not to retry).
