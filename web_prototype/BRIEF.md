# Shared brief: interactive data story for "What makes a caption win?" (EPFL ADA 2026, team ThatsFunnyNoCap)

## Goal
- Build one interactive, visual, creative web page, a claude.ai artifact, that tells the whole project as a data story. This is the P3 "data story": a blog-style, visual article. The math stays in the notebook.
- It is a prototype and a source of ideas for the team. The official Astro site is built by Nathan and Pablo.

## Story frame (from Nathan's outline)
- The reader is a caption contestant. Each chapter tests one piece of advice and gives a verdict, a baseline and one plain caveat.
- Running device: drawing 636 (the Grim Reaper on a construction beam). Each claim is shown first on 636, then "zoom out" to all pools.
- A game opens and closes the story: "Which caption did the crowd prefer?" At the end, the reader plays against the model (~53%) and against chance (50%).

Scenes (draft):

| # | Scene |
|---|---|
| 0 | Hook game |
| 1 | Hero 636 |
| 2 | Four questions |
| 3 | How the contest works (votes 1/2/3, winning = beating the same drawing's captions) |
| 4 | Can you trust this data? (381 pools + contest 540; 22 evenly exposed vs 359 adaptive; exposure–rating correlation 0.03 vs 0.96) |
| 5 | Advice 1, keep it short (371/381) |
| 6 | Advice 2, be original (neighbour density; TF-IDF vs MiniLM; image fit barely matters) |
| 7 | Advice 3, polish the wording (families, wording features) |
| 8 | Game vs model |
| 9 | Advice 4, joke about the news (Ch3 core, 22 contests) |
| 10 | Does it hold beyond 2018–19? (Ch3 extension 2016–2024, labelled as extension) |
| 11 | Verdicts and limits |
| 12 | Methods, data, team, AI disclosure |

## Sources (READ-ONLY)
- Repo: `/Users/zhiqian/Desktop/Master/Class/ADA/Project/ADA_FunnyNoCap`. The checkout is branch `zhiqian/ch3-extension`, with Chapter 3 core + extension.
- Chapters 0–2, P3 version: read with `git show 'origin/roger/p3-preparation:<path>'`.
  - Always quote the ref. In zsh, `$B:r` breaks.
  - Key files: `results.ipynb`, `reports/execution_summary.json`, `reports/ch12_replication.json`, `reports/review/family_review.csv`, `src/models/*`, `README.md`, `TODO.md`.
- Chapter 3: on the working tree.
  - `reports/ch3_story.md` is the verified narrative.
  - Also: `reports/ch3_world_report.md`, `reports/ch3_checks/`, `reports/ch3_extension_report.md`, `reports/ch3_extension/**`, `notebooks/zhiqian_ch3_*.ipynb`, `src/models/world.py`, `src/models/ch3x_*.py`.
- Raw data (local only, never committed): `data/raw/nextml/cartoons/<id>.jpg`, `data/raw/nextml/summaries/<id>_*.csv`, `data/interim/...`.
- Python: `/Users/zhiqian/miniconda3/envs/ada/bin/python`. It has pandas, PIL, etc. Install NOTHING.
- Heavy computation (more than a few hundred MB RAM or more than 1 minute): serialise with `mkdir /private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad/heavy.lock`. Remove it with `rmdir` when done. The laptop has 8 GB.

## Hard rules
- NEVER edit, commit or push anything in the repo. Do not change the git checkout. Read via `git show`, `cat`, or pandas read-only.
- Write only inside `/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact/` (call it W), and only in your own files.
- No number is typed from memory. Every number must come from a file, and you record `{value, unit, label, source_file, locator (cell/column/row/key), branch}`. Mark post-hoc results `post_hoc: true`. Keep the caveat next to each claim. Use associations, not causal language. Contest 540 is a sanity check only.
- Do not imitate The New Yorker's branding (fonts, masthead, logo). Name the contest only as a fact.
- No private data: no emails, no personal info beyond team member names in credits. The team is Roger Baiges, Pablo, Nathan, Zhihao Chen, Zhiqian Zhou.
- AI disclosure wording: "LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work."
- English for all outputs.

## Artifact constraints (for designers/builders)
- One HTML page plus its own files (JPEG/WebP images, small JSON).
- Libraries only from cdnjs.cloudflare.com or cdn.jsdelivr.net/npm, pinned. No external fetch.
- Fonts via Google Fonts.
- Light and dark theme. The viewer sets `data-theme`.
- Works at 360 px wide. Respect `prefers-reduced-motion`.
- No alert/confirm/print/downloads.
