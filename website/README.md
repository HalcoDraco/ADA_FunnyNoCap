# What makes a caption win? (website, v2)

The P3 data story of team ThatsFunnyNoCap (EPFL ADA 2026), built with Astro 7, Svelte 5, GSAP, Lenis
and Tailwind 4 (`AGENTS.md` §3). It is a rebuild of the team's v1 prototype: same 13 scenes (s00–s12),
same text and numbers, new stack and design. Departures from `AGENTS.md` are listed in `OVERRIDES.md`.
The build contract for the people writing sections is in `NOTES.md`.

## Fresh machine

1. **Node.** Use the version in `.nvmrc` (Astro 7 needs Node ≥ 22.23.4), for example with a user-level
   manager: `nvm install && nvm use` or `fnm use --install-if-missing`.
2. **Packages.** In `website/`: `npm ci` (installs exactly `package-lock.json`).
3. **Run.** `npm run dev` (local server), `npm run check` (types + path lint), `npm run build`.

No Python and no data download are needed to build: the data exports in `src/data/`, `public/data/` and
`src/assets/cartoons/` are committed.

## Commands (run in `website/`)

| Command | What it does |
|---|---|
| `npm run dev` | Dev server at `localhost:4321`. |
| `npm run check` | `astro check` (TypeScript, including the fact-id union), `scripts/lint-story.mjs` (story strings are verbatim v1 copy) and `scripts/lint-paths.mjs`, which fails if any file under `src/`, `scripts/` or `public/` matches a root `.gitignore` rule (`lib/`, `build/`, …). |
| `npm run build` | `lint-story`, `astro build`, then `scripts/relativize.mjs` (every reference to our own files becomes relative, so `dist/` works from any path) and `scripts/lint-digits.mjs` (no hand-typed digits in visible text; numbers come from `<Fact>`). Any failure exits non-zero. |
| `npm run artifact` | `build`, then `scripts/package-artifact.mjs` writes `artifact-files.json` (the `files` list for publishing the claude.ai artifact) and enforces the artifact limits: ≤256 files, ≤16 MiB each, no AVIF, no path segment starting with `_` or `.`, `claude:search` meta right after `<title>`. Only the coordinator publishes. |
| `npm run build:pages` | Plain `astro build` for a GitHub Pages sub-path: set `BASE_PATH=/repo/` and `SITE_URL`. Not used yet (OV-15). |
| `npm run format` | Prettier on `src/` and `scripts/` (`.prettierrc.json`). Format only your own files. |
| `npm run preview` | Serve the last build. |

## Data export (only to regenerate the committed exports)

`scripts/export_data.py` converts the **v1 prototype's validated data** into this site's layout. It
recomputes nothing (OV-23): facts keep v1's `display` strings verbatim, chart data goes through v1's own
trims, and the 24 drawings are copied from v1. It needs only the Python 3 standard library.

The v1 prototype folder (`ch3_website_artifact`) is **not** in this repository, so the exports can only be
regenerated on a machine that has it (OV-24, D13a). `--v1` is required; the script exits with a clear
message if it is missing.

```bash
# from the folder that contains both checkouts
python3 -I website_astro/website/scripts/export_data.py --v1 ch3_website_artifact --analysis ADA_FunnyNoCap
# staleness / determinism check (writes nothing; exit 1 if a committed export differs)
python3 -I website_astro/website/scripts/export_data.py --v1 ch3_website_artifact --analysis ADA_FunnyNoCap --check
```

- `--analysis` (optional, read only) cross-checks the headline counts against
  `reports/execution_summary.json`, verifies the official contest numbers of drawings 774 and 783 in
  `reports/ch3_extension/contests.csv`, and records the notebook hash in `src/data/manifest.json`.
- It writes `src/data/*.json` (build-time data, including `facts.json`, `fact_index.json`,
  `drawings.json`, `manifest.json`), `src/data/fact_ids.ts` (the 102 renderable fact ids),
  `public/data/{similarity_636,ext_timeline,length_by_pool}.json` (fetched lazily) and
  `src/assets/cartoons/<id>.jpg` (24 drawings; `astro:assets` turns them into WebP).
- Exit codes: 0 OK, 1 a cross-check failed (nothing is written), 2 usage error.

## Tests

The test runner is headless Chrome over the DevTools protocol, not Playwright (OV-31). The tools are in
`tools/browser-test/` and need Google Chrome, Node and Python 3; nothing is installed. `NOTES.md` § 5 has the
exact commands. In short:

1. `npm run check && npm run build` (one build at a time on a small laptop: see `NOTES.md`);
2. `python3 -I tools/browser-test/dist_check.py dist` and `node tools/browser-test/js_budget.mjs dist`;
3. copy `dist/` to a temporary folder under a sub-path and run `tools/browser-test/check.sh` on it (light,
   reduced motion, JS off; the page is light only, so a dark system setting must look the same), then **look at the
   screenshots**;
4. before a publish: `tools/browser-test/frame/run.sh` (cross-site iframe test).

## Design and review documents (`docs/`)

| File | What |
|---|---|
| `docs/DECISIONS.md` | Every binding design and engineering decision (D1–D25), with the review that triggered it |
| `docs/design/X1_system.md` | The shared visual system and components |
| `docs/design/X2_scenes_s00_s06.md`, `X3_scenes_s07_s12.md` | Build cards per scene: copy, interaction, data, motion, no-JS state |
| `docs/validation/I1_G3_science.md` | Final scientific-fidelity review (text, numbers, caveats vs the v1 story) |
| `docs/validation/I2_G3_alignment.md` | Final review against the request and `AGENTS.md` |
| `docs/validation/I3_G3_technical.md` | Final technical/UX review (tests, accessibility, performance) |
| `docs/validation/G3_checklist.md` | The pass/fail checklist used for the final review |

These documents were written during the build and sometimes refer to the v1 prototype folder
(`ch3_website_artifact`, "V1") and to working folders that are not in this repository.

## Folder map

```
website/
├── AGENTS.md  CLAUDE.md      design and stack rules (Pablo)
├── OVERRIDES.md              departures from AGENTS.md, with authority
├── COPY_ADDITIONS.md         every new UI string (D2), for I1 review
├── NOTES.md                  builder contract: ownership, shared-file requests, tests
├── docs/                     design decisions, scene specs, final reviews
├── tools/browser-test/       headless-Chrome test runner, probes, frame test
├── scripts/                  export_data.py (+ story_corpus.json), relativize, lint-digits, lint-story, lint-paths, package-artifact
├── public/data/              lazy JSON (utils/data.ts loadData at runtime, utils/exports.ts readExport at build time)
└── src/
    ├── pages/index.astro     the story (one page)
    ├── layouts/Base.astro    head, no-js/js bootstrap + watchdog, fonts, motion bootstrap
    ├── sections/             one .astro per scene, s00–s12
    ├── components/           Astro components (Fact, Section, Figure, CartoonCard, …)
    ├── charts/               Svelte 5 islands and chart primitives
    ├── motion/               GSAP/Lenis setup, scene helpers, the client:near directive
    ├── state/                cross-island Svelte stores (reader, story)
    ├── data/                 generated build-time JSON (+ fact_ids.ts)
    ├── assets/cartoons/      the 24 drawings
    ├── styles/global.css     Tailwind import, tokens, base styles
    ├── scripts/              client scripts: provenance popover, nav, count-up
    └── utils/                facts, format, url, data, exports, cartoons, chapters, color, announce
```

## Credits and disclosure

Data: NextML caption-contest dataset (Zhang et al., 2024), Hessel et al. (2023) scene descriptions,
Wikipedia/Wikimedia data (Chapter 3). LLMs assisted with debugging, presentation, and code refinement. The
authors take responsibility for the final work.
