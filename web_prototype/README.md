# Web prototype: "What makes a caption win?"

An interactive data-story prototype of the whole project (Chapters 0–3 and the Chapter 3 extension). It is a standalone static page in plain HTML, CSS and JS, with no framework and no npm. It is a **prototype and a source of ideas, text and data** for the team website (Astro, branch `website`). It is not the official site.

## View it

```bash
git fetch origin && git checkout zhiqian/web-prototype
python3 -m http.server -d web_prototype/site/dist 8000
# open http://localhost:8000
```

Do not double-click `index.html`. The page loads its data with `fetch`, and browsers block that for `file://` pages.

## Change it

```bash
cd web_prototype
# edit site/src/... or story.md, then:
python3 site/build.py          # writes site/dist/ (standard library only)
python3 -m http.server -d site/dist 8000
```

`build.py` fails on purpose if a number is typed by hand in the text. Every number must be a `{{fact_id}}` placeholder that exists in `facts.json`. On the page, every number can be clicked to show where it comes from.

## What is where

| Path | What |
|---|---|
| `story.md` | The script: 13 scenes (s00–s12), the text and the `{{fact_id}}` placeholders |
| `facts.json` | Every number on the page, with its source file and column or cell |
| `design.md` | Binding visual spec: palette, fonts, components, rules |
| `site/src/base.{html,css,js}` | Page shell, theme, navigation, shared helpers (`window.CW`) |
| `site/src/scenes/sNN.{html,css,js}` | One folder of three files per scene; CSS scoped to `#sNN` |
| `site/build.py`, `site/tools/trim_data.py` | Build: placeholders → facts, data trimming, image copying, lint |
| `site/NOTES.md` | Builder contract, data contract per JSON, review log |
| `site/dist/` | The built page, ready to serve |
| `assets/data/*.json` | Small per-scene data (rebuilt from the repo outputs by the `cards/*_code` scripts) |
| `assets/img/` | Drawings, reduced to 480–720 px, plus `descriptions.json` (alt text) |
| `cards/`, `facts/` | Per-chapter analysis cards and the scripts that extracted the facts |
| `design/` | Design research, reusable snippets (`scrolly.js`, `chart.js`, …), and `design/test/check.sh` |
| `validation/` | Reviews by the three checkers (scientific fidelity, process, UX/tech) |

## Scenes

| # | Scene | Interaction |
|---|---|---|
| 0 | Duel | Pick which caption the crowd preferred (4 rounds) |
| 1 | Drawing 636 | Its 2,930 entries; random captions, drawn only from 60 reviewed ones |
| 2 | Four tips | Bet whether each tip goes with a better or worse rating |
| 3 | How it works | Vote in a mini contest; one vote barely moves the mean |
| 4 | Trust | Uniform vs adaptive exposure |
| 5 | Short | Guess, then 381 contests fall into place |
| 6 | Original | Similarity cloud for 636 → all contests |
| 7 | Wording | Group captions into families, "!" duel, coefficients |
| 8 | Rematch | 7 hard pairs vs the model and a coin |
| 9 | News (Ch3) | 22 weeks, split meter, 11 check stamps |
| 10 | Beyond 2018–19 | Extension timeline, COVID toggle (post hoc), finalists |
| 11 | Verdicts | The reader's bets vs the data, with limits |
| 12 | Sources | Methods per chapter, team, AI disclosure, provenance |

## Test (optional)

`design/test/check.sh` runs headless Chrome over the built page. It checks for console errors, layout overflow and broken images, and takes screenshots in light and dark themes, at 360, 768 and 1240 px and with reduced motion. `CLICKS=1` presses every button. It needs Node and Chrome:

```bash
bash design/test/check.sh site/dist index.html design/test/shots/run1
```

## Notes

- Some scripts in `cards/*_code/` have absolute paths from the machine where they were written. Change them before rerunning. The page itself only needs `site/` and `assets/`.
- The Chapter 2 coefficient table was read from the committed SVG figure, because the full outputs were not available locally. It matches the 8 values that `results.ipynb` prints.
- Caption text shown at random (scene 1 and the scene 6 cloud) comes only from the allowlist `assets/data/similarity_636_safe.json`. The unfiltered file is not committed.
- The drawings belong to the contest. They are shipped here reduced, and only inside this private repo.

LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work.
