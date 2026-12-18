# NOTES: builder contract for the v2 build (Phase 3)

Owner: B1 (integrator). Read this before touching `website/`. Binding sources, in order:
`V1/v2/BRIEF_v2.md`, `V1/v2/DECISIONS.md` (D1–D20 + G1 amendments), the design specs
`V1/v2/plan/X1_system.md`, `X2_scenes_s00_s06.md`, `X3_scenes_s07_s12.md`, then `AGENTS.md` with the
departures in `OVERRIDES.md`. **V1** = `ch3_website_artifact/` (the v1 prototype, read only).

## 1. Hard rules (recap)

- Work only inside `website/`, only in files you own (§2). Never `git commit`, push, switch branches, or
  install packages (B1 owns `package.json`). Never touch V1 files; copy what you need.
- No hand-typed numbers in visible text or attributes: `<Fact id>` in prose, `data-facts="id …"` on an
  element whose attribute contains a fact display, `data-nolint` only for non-data digits (e.g. "Round 1").
  Only the 102 ids in `src/data/fact_ids.ts` are renderable (D2a); anything else fails the build.
- `story.md` copy is verbatim (D1). Every new visible or announced string gets a row in
  `COPY_ADDITIONS.md` under your heading, in the same change (D2).
- No folder named `lib`, `build`, `dist`, `parts`, `var`, `env`, … (`npm run check` runs `lint-paths`).
- Theme: never set `data-theme`; use `data-tone="cinema"` / `"alt"` on a section; drawings only inside
  `.paper` (D11). Roles not hex: `var(--c-tfidf)`, `text-ink-2`, … (D10, `src/styles/global.css`).
- Images: never import a `.jpg` in a `.svelte` file; use `cartoonSrc()` in the section and pass props (D6).
- Islands: `client:near` for everything below the fold, `client:load` only for the nav badge and the
  s00 duel (D8). Props ≤ ~20 KB: slice the data. Never import `facts.json`/`utils/facts.ts` in an island:
  pass `factPairs([...])`.
- Motion only through `src/motion/` helpers; initial hidden states only from JS; no hidden content without
  JS or under reduced motion; SplitText never on elements containing `.fact` (D9).
- SVG text is for ticks only (≥13 px rendered at 390 px: phone-first `viewBox` ≤ 400 wide or HTML
  labels). Annotations with numbers go in HTML through `<Fact>` (I3 I-5, M-13).

## 2. File ownership

| Owner | Files |
|---|---|
| **B2** | s00–s03: `src/sections/S00HookGame.astro`, `S01Hero636.astro`, `S02FourQuestions.astro`, `S03HowContestWorks.astro`; helpers in `src/sections/s00/` … `s03/`; islands in `src/charts/s00/` … `s03/` |
| **B3** | s04–s06: `src/sections/S04TrustData.astro`, `S05KeepShort.astro`, `S06BeOriginal.astro`; `src/sections/s04/` … `s06/`; `src/charts/s04/` … `s06/` |
| **B4** | s07–s08: `src/sections/S07PolishWording.astro`, `S08GameVsModel.astro`; `src/sections/s07/`, `s08/`; `src/charts/s07/`, `s08/` |
| **B5** | s09–s12: `src/sections/S09News.astro`, `S10Extension.astro`, `S11Verdicts.astro`, `S12Methods.astro`; `src/sections/s09/` … `s12/`; `src/charts/s09/` … `s12/` |
| **B1** (shared) | everything else: `src/pages/index.astro`, `src/layouts/`, `src/components/` (shared components), `src/charts/*.svelte` and `src/charts/primitives/` (shared chart pieces), `src/motion/`, `src/state/`, `src/utils/`, `src/styles/global.css`, `src/data/` and `public/data/` (generated: never hand-edit), `src/assets/`, `scripts/`, config files, `README.md`, `NOTES.md`, `OVERRIDES.md` |
| everyone | `COPY_ADDITIONS.md`: append rows under **your own** heading only |

- The section files already exist as stubs wired into `src/pages/index.astro`; replace the stub content
  and keep the file name, `<section id="sNN">` and the h2 id `sNN-title`.
- A scene-specific component that only your scene uses lives in your own `sections/sNN/` or `charts/sNN/`
  folder, even if it looks reusable. Shared pieces are B1's.
- Cross-island state lives in `src/state/reader.svelte.ts` (duel, predictions, game) and
  `src/state/story.svelte.ts` (`s04`, `s06`, `s07Guess`, `s09`, `s10`). Fields are B1's; ask to add one.

## 3. Requesting a shared change

1. **Message B1** (SendMessage to the B1 agent; if B1 has finished, to the coordinator) with: the file,
   the exact change or the API you need (props, CSS token, helper signature), and why (spec section).
2. If you are blocked meanwhile, put a temporary copy in your own folder (e.g. `charts/s05/AxisLocal.svelte`)
   with a `// TODO(B1): replace with shared …` comment. B1 folds it back.
3. Never edit a B1 file yourself, even for a one-line fix: other builders build against it at the same
   time. The same goes for other builders' files.
4. New package, new override, new fact id, new copy that is more than UI micro-copy: ask the coordinator
   (and I1 for copy and facts).

## 4. Shared API (X1_system.md is the spec: names, markup, props, motion hooks)

**Components** (`src/components/`, server-only Astro; X1 §3): `Section` {id, chapter, tone, opener, kicker,
width} with slots head/default/tail/sources · `SplitHeadline` {id, text with one " || ", size, rest} ·
`StoryText` {text} (the only way copy enters: `{{id}}`→Fact, `"caption"`→`<q class="cq">`, `**x**`→strong) ·
`Lead` · `Prose` {paras, lit} · `Caveat` · `Bridge` · `Fact` {id, as} · `Stat` {id, label, countUp} ·
`CaptionQuote` {text, size} · `CartoonCard` {id, size lg|md|thumb, priority, decorative, credit} ·
`Figure` {id, title, caption, tableLabel, tableMode} with slots badges/controls/default/caption/table ·
`TableView` · `StickyScene` + `Step` · `Sources` {ids} · `DetailsReveal` · `Badge` {kind} · `Verdict` ·
`FactsIndex` (already in the s12 stub; keep it) · `LocalNav` (in Base).

**Chart primitives** (`src/charts/`, Svelte 5; X1 §5): `Plot`, `Axis`, `Gridlines`, `IntervalDot`, `DotStrip`,
`LineSeries`, `Columns`, `BarRow`, `VoteBar`, `Annotation`, `Tooltip`, `Segmented`, `FactSpan`,
`CaptionQuote`, `CartoonCard`, `ReaderBadge`; `scales.ts` (`pct`, `tickList`), `layout.ts` (`beeswarm`, `rng`).
Geometry contract: no `viewBox` on plots, % coordinates, all text in HTML (X1 §5.1).

| Module | Use |
|---|---|
| `utils/facts.ts` (server) | `fact(id)`, `display(id)`, `factPair(id)` / `factPairs(ids)` for islands, `factIndex`, `type FactId` (the 102 renderable ids), `tokenize`, `asFactId` |
| `utils/format.ts` | `num(x, dp, {sign, unit})` = v1 `CW.num` (copy v1's `dp` per label), `int(x)`, `dateUTC(iso, opts)` |
| `utils/cartoons.ts` (server) | `cartoonProps(id, 'md'\|'lg', decorative)` → island prop; `drawing(id)`, `official`, `creditLine`, `creditLabel`, `altText`, `cartoonImage` |
| `utils/exports.ts` (server) | `readExport('similarity_636' \| 'ext_timeline' \| 'length_by_pool')`: lazy file read at build time, to SSR the default state and slice props |
| `utils/data.ts` (client) | `await loadData(name)`: the same lazy files at runtime (inline JSON first, then fetch) |
| `utils/announce.ts` (client) | `announce(region, text)` for the island's one polite live region |
| `utils/chapters.ts` | `CHAPTERS`, `SCENE_LABELS` (v1 scene names) |
| `utils/color.ts` (client) | `tokenColor(scope, '--c-tfidf')`, `onThemeChange(cb)`: only for Canvas / GSAP colour tweens |
| `utils/url.ts` | `url('data/x.json')` for any `public/` path |
| `state/reader.svelte.ts` | `reader`, `score()`, `setRound()`, `resetRounds()`, `setPrediction()`, `predictionsMade()` |
| `state/story.svelte.ts` | `story`: `s04` (default 2), `s06` (3), `s07Guess` (array), `s09` `{mode, sel}`, `s10` |
| `scripts/countup.ts` | `playCountUp(host)`: the page's only count-up (s05, after Lock/Skip; D17) |
| `motion/` | `scene`, `revealBatch`, `maskedLines`, `litParagraph`, `scrubBuild`, `zoomFrame`, `scrollySteps`, `regroup`, `horizontalTrack`, `requestRefresh`, `scrollToTarget`, `Q`, `currentVariant`, `prefersReduced` (T3 §5) |
| `src/data/*.json` | build-time data (import in frontmatter; slice for islands, ≤ ~20 KB each) |
| `global.css` (= X1_global.css + a B1 lit-paragraph block) | tokens, roles (`--c-*`, `fill-you`, `bg-vote-1`…), type, `.scene`, `.tile`, `.paper`, `.btn`, `.pill`, `.seg`, `.option`, `.cq`, `.caveat`, `.js-only`/`.nojs-only`, sticky contract |

**After G2 (D21–D25):**
- `data-datum` goes only on the leaf element that holds the number (a `<span>`), never on a `<p>`, `<div>`,
  `<li>` or any element with children; `lint-digits` fails otherwise (D25). `Axis` and `VoteBar` follow this.
- `Axis` hides every other x tick when its plot is under 440px wide (container query); first and last stay.
- `Section` has a `stage` slot (+ `stageTone`, default cinema): a full-bleed toned block between head and
  body, e.g. s01's dark zoom stage in a light section (D21). The nav starts dark (the page opens on cinema).
- `<Figure main>` = the scene's main figure (D22): wide measure, plot area ≥55svh on desktop; give the plot
  `--plot-h: var(--plot-h-main)`. `.split` / `.split--fig-left` = text and figure side by side (5/7 from 900px).
- Headlines use `SplitHeadline` sizes only (`display`, `title`); Hero is for the page `<h1>` only (D22).
- `npm run check` writes `EMPHASIS.md` (every `**…**` span per scene with its V1 match, D23). Use `**`
  only where V1/story.md emphasises the same words; unmatched spans print a warning and go to G3.

Base.astro already does: `<html lang="en" class="no-js">` → `js` before paint, the 8 s boot watchdog
(`data-boot` wait/ok/failed; reverts to `no-js` if modules fail; D15a), Inter preload, LocalNav + badge,
footer (v1 text), the popover (`#cw-pop`, `scripts/provenance.ts`), inline popover facts (`#cw-facts`),
`setupMotion()`, `revealBatch` on `[data-reveal]`, `maskedLines` on `[data-split]`, `litParagraph` on
`[data-lit]`. `pages/index.astro` holds the page header and calls `processAllDrawings()` (every drawing
through getImage, so no JPEG ships). Do not repeat any of this per section.

**Lints** (all run by `npm run check` / `npm run build`): `lint-story.mjs` (every `text=`, `kicker=`,
`label=`, `prompt=`, `verdict=`, `keyLine=`, `caveat=`, `noBack=` string and every `paras={[…]}` entry in
`src/sections` must be verbatim v1 copy after removing " || " and "**"; `npm run lint:story` lists them),
`lint-digits.mjs` (digits only via `<Fact>`, `data-datum`, `data-nolint`; only renderable fact ids; every
used fact has a row in `#s12-index`; no block element in `<p>`; no literal quote at the start of `.cq`),
`lint-paths.mjs` (no git-ignored names).

## 5. Tests (exact commands)

The tools are in `tools/browser-test/` (headless Chrome over DevTools: `check.sh` + `run_chrome.mjs`, the
artifact-CSP server, `dist_check.py`, `js_budget.mjs`, I3's probes in `g3/`, and the cross-site frame test in
`frame/`). They need Google Chrome, Node and Python 3; nothing to install.

```bash
# run from website/
T=tools/browser-test
ME=me                                              # any id, keeps your temp files apart
S=${TMPDIR:-/tmp}/cw-$ME                           # your own temp folder
OUT=$S/shots                                       # your own screenshots folder

# 1. check + build + copy dist, all under the shared build lock (8 GB laptop: one build at a time;
#    several builders share this dist/, so copy it before releasing the lock)
while ! mkdir /tmp/astro_build.lock 2>/dev/null; do sleep 5; done
npm run check && npm run build && rm -rf $S/sub && mkdir -p $S/sub/story && cp -R dist $S/sub/story/v2; rc=$?
rmdir /tmp/astro_build.lock; [ $rc = 0 ] || echo "BUILD FAILED"

# 2. static artifact checks and JS budget (on your copy)
python3 -I $T/dist_check.py $S/sub/story/v2
node $T/js_budget.mjs $S/sub/story/v2

# 3. quick loop for your scene: served under a sub-path (catches absolute URLs) with the artifact CSP
FOCUS='#s05' CLICKS=1 POST_EVAL="$(cat $T/probes.js)" \
RUNS="390x844:light 1440x900:light 390x844:none-light:nojs" \
  bash $T/check.sh $S/sub story/v2/index.html $OUT/s05

# 4. full matrix before you report a scene done
CLICKS=1 POST_EVAL="$(cat $T/probes.js)" \
RUNS="390x844:light 834x1194:none-light 1440x900:light 1440x900:none-dark:rm 390x844:none-light:nojs 1440x900:none-light:nojs" \
  bash $T/check.sh $S/sub story/v2/index.html $OUT/full
```

- `check.sh` exit 0 = 0 console errors, 0 failed requests, no overflow, no text hidden at rest in the
  `nojs`/`rm` runs. The `POST_EVAL` line (`probes.js` = I3's `svgtext_probe.js` + `label_overlap_probe.js`)
  prints `svgTextBelow13` and `labelsTouching`: both must be 0 at 390.
- **Then read the PNGs in `$OUT`** (Read tool). The runner does not judge layout.
- Never serve `website/` or any folder containing `node_modules` (the static check crashes on it).
- Frame test (B1/coordinator, before a publish): `bash $T/frame/run.sh $S/sub/story/v2 $OUT/frame.json`
  (≈3 min; `ONLY=frame-1440-lenis,frame-1440-opaque SETTLE_MS=9500` for a subset). Expect 0 errors and,
  for `frame-1440-opaque`, `htmlClass: "no-js"` (the watchdog).
- The G3 gate list is `docs/validation/G3_checklist.md`.

## 6. Definition of done for a scene

`npm run check` and `npm run build` pass (lint-digits clean); the scene matches its X2/X3 spec and
`story.md` copy; it works at 390/834/1440, with a dark system setting (the page stays light, OV-59a), reduced motion and JS off (answers in
`<details>`, SSR chart in the state its h2 claims, table view); new strings are in `COPY_ADDITIONS.md`;
you looked at the screenshots. Report to B1/the coordinator what changed and what you skipped.

## 7. Log

- 18 Dec (OV-59, Pablo's request, merged onto Zhiqian's Ch3 plain rewrite 2e7b9b5, OV-56 to OV-58): light only (theme
  button, its CSS and the dark test runs removed); the Chapter 3 finding is "divided votes" everywhere, defined once in
  s09 "Result two" (it replaces the rewrite's "divides opinion" / "strong reactions"; copy in `STORY_P3.md`, plain
  rewrite bullets reworded in place; strings in `COPY_ADDITIONS.md` D1–D16; check questions in `ch3_checks.json` and
  `p3_update.py`); the s10 period chart lost its view pills and step buttons (the COVID toggle is its one control, the
  COVID-year state outlines the row instead of fading the others, and the stage caption is filled only at `full`, so
  elsewhere the steps read as text); the finalist rings are gone (`Finalists.astro` deleted; the editors' finding stays
  as text); the regimes are "voting methods" (`sections/s10/voting.ts`), defined before the s10 charts, with "why it
  matters" and "Divided votes under each voting method" moved from Technical details into the main text, and explained
  in Methods. This supersedes the 14 Dec notes below on the s10 step buttons, the shortlist panel and the s09 "Points
  vs split" pill. Corpus, `fact_ids.ts`, `fact_index.json` and two manifest fields were regenerated with
  `p3_update.py`'s `build()`; its other outputs drift on this laptop (branch labels and hashes only) and were left as
  committed.
- 14 Dec (B4): s07–s08 built. s07: `charts/s07/FamilyLab.svelte` = chapter hero (D17): loose desk → "Group by idea"
  (folder label fades 0.2 s, then `motion/regroup` Flip 0.8 s, stagger 0.06, `absolute:false`) → pick / "Just show the
  ratings" (second Flip re-ranks, meters fade in, ±2 SE whiskers grow) → "Scatter again" (reverse Flip); SSR/no-JS =
  both families revealed (static mode of the same component in `.nojs-only`); live mode starts loose only if the lab
  is below the viewport at hydration. `WordingGuess` (writes `story.s07Guess`; ✓/✗ grade only the reader's picks),
  `CoefPlot` (17 rows, % geometry, Tween on cohort switch, roving ↑/↓ focus + tooltip, guessed-row band, R² sliver;
  34-row table in the Figure), `BangDuel` + `BangStrip` (D24 round counter "Pair k of 7, you: s/n"; no-JS: details
  list + 7-dot strip), `sections/s07/FamilyContrast.astro`, `BadCopTwins.astro`. s08: `charts/s08/GameVsModel.svelte`
  (writes `reader.game` via setRound/resetRounds; hot-reload restore), `ScoreRace.svelte` (+ `cp.ts`, v1 CP verbatim:
  0/7 → 0–41.0%, 3/7 → 9.9–81.6%, 5/7 → 29.0–96.3%, 7/7 → 59.0–100%; also used by B5 in s11 with `context='s11'`),
  `sections/s08/GameNoJs.astro`. s08 headline: both sentences Display/650/ink via scoped `:global(#s08-title …)`.
- 14 Dec (B5): s09–s12 built. s09 `charts/s09/NewsSeason.svelte` (tiles as a native scroller, D9b; Magnify =
  one triggered GSAP sequence: plain bar collapses, Flip moves the 3 news segments into pp rows, axis + caption swap,
  "Both extremes" rises, CI draws; ends on v1's pp view with its CI; SSR = that end view), 11 check tiles as plain
  `<details>`, "How we measured this" under the body. s09/s10 use `sections/s09/WideScrolly.astro` (D22: the stage
  spans the wide measure; at `full` the steps are triggers under the sticky stage and the active step text + its
  button are cloned into the stage caption). s10 timeline SSR'd from ext_timeline (`sections/s10/ExtTimeline.astro`,
  % x / px y, HTML labels), lazy `loadData` only for the readout, step buttons + focusin auto-select (D24), COVID note
  under the toggle (I1 M14), forest + shortlist static, caveat after the grid (D23). s11 own `sections/s11/VerdictCard.astro`
  (meter, D23 inline key line) + `board.ts` (clip-path wipe, grades only the reader's s02 calls) + B4's ScoreRace;
  tested headless after playing s00, s02 and s08. s12 accordion, credits/links/team/AI disclosure verbatim, glossary,
  FactsIndex kept.
- 14 Dec (B1, after G2): D21–D25 shared parts: data-datum leaf rule + lint, Axis/VoteBar fixed, Axis
  alternate ticks <440px, package-artifact fails on JPEG/PNG, Section stage slot, Figure main + .split,
  nav dark at load, s03 light (D21) / Title (D23), EMPHASIS.md, I3 runner CLICKS fix + probes.js.
- 14 Dec (B1, phase 3b): X1 shared layer ported (components, chart primitives, popover, nav, count-up,
  global.css), utils/state merged with B1's typed versions, story lint, `data-datum`, `readExport` via a
  build-time glob, every drawing processed (0 JPEG), stubs rebuilt on Section + SplitHeadline (X1 §0.2/§0.4).
- 14 Dec (B1, phase 3a): scaffold (Astro 7.5.1, packages per D19), config, scripts, export run against
  V1 (134 facts, 102 renderable; 24 drawings; 16 data files), utils, state, motion, global.css (T4 + I3
  I-1), Base.astro with the watchdog, 13 section stubs, test tools (now in `tools/browser-test/`).

## Requests

- B4 → B1 (14 Dec): `src/charts/s08/ScoreRace.svelte` + `cp.ts` are imported by B5's s11 (agreed B4↔B5). If you prefer
  shared pieces to live under `src/charts/`, move them (props: `bench`, `facts`, `total`, `showCoins`, `context`) and
  update the two imports; nothing else depends on the path. Also `charts/s07/wording.ts` `mulberry32` (v1's coin/jitter
  RNG) differs from `charts/layout.ts rng` (LCG); s08 needs v1's generator for parity, so it stays local unless you want
  it in `layout.ts`.

## Peer review B2→B3 (14 Dec, build after B5's s09 overflow fix)

Screenshots: `V1/v2/sandbox/B2/shots/peer/` (1440 light, 390 dark) and `peer2/` (1440 light, clean run, 0 errors).
Judged on the static frames only (no scroll-step frames).
- **s05, pre-reveal strip (1440 and 390).** Before Lock/Skip, all 381 dots sit flat on the "average" line, with a
  ~450 px grey "below average" field under them and empty space above. Until the drop, it reads as a broken chart. Ideas:
  - a one-line state note in the plot ("Lock in your guess to drop the pools", from v1's wording if it has one, else COPY_ADDITIONS);
  - or a shorter plot until the drop. The `--plot-h-main` height only needs to hold after the reveal.
- **s05 "filled: 22 even contests".** The label and its bracket float ~200 px above the teal cluster at 1440 (and at 390), so
  the bracket points at nothing. Anchor it to the cluster's y, or move it into the key row.
- **s05 guess tile + tally.** Good: a 5/7 split, no empty field, the slider and the "coin flip: about half" dashed line read well.
  At 390 the "you: 191" and "coin flip: about half" labels stack cleanly.
- **s04 head (1440).** The Title-scale headline sits in the left half with an empty right half above the scrolly (D22 "no empty
  fields beside a chart" is borderline here, since no chart is beside it). Consider the split used in s00 (headline left,
  lead right) or start the scrolly higher.
- **s04 chart.** It is honest and readable: the 636 cluster sits at ~375 on the log axis, with the pills "even 0.03 / uneven 0.96".
  The "every caption shown about equally often" label touches the 500 gridline label column. Nudge it right, or put it under the cluster.
- **s06 cloud (1440).** The amber ramp and the outlined allowlisted dots work. The left column of the split is short, so the
  cloud's left ~150 px and the ~80 px gap above the caption ("Hover or tap a dot…") are empty. The cloud could be centred on its
  data or take the full split width.
- **s06 at 390, "All pools" step.** The step text has a 3 px amber left rule. D10 reserves amber for TF-IDF marks. If the rule
  only decorates the step, use `--grid`/`ink`; if it means "word overlap", keep it but say so in the key.
- **s06 strip ticks at 390.** The alternate-tick container query leaves "−0.1 · 0.1 · 0.3 · 0.4" (uneven spacing at the end,
  because the last tick is always kept). Passing 4 ticks (−0.1, 0.1, 0.3 + none) or a step of 0.2 below 440 px would keep the
  spacing even.
- **Nothing blocking.** In the clean run the probes report 0 SVG text under 13 px and 0 touching labels. There are no console
  errors and no overflow from s04–s06.

## Peer review B4→B5 (14 Dec, B4 private build of the shared tree at ~16:00; 0 console errors, check.sh PASS 8 runs)

Screenshots: `V1/v2/sandbox/B4/shots/` (full matrix) and scratch element shots of `#s09`–`#s12` at 1440 dark and 390 light.
Static frames only (no Magnify mid-frames).
- **s09 (1440).** At `full` the step texts are `visibility:hidden` triggers under the sticky stage and the active text is
  cloned into the stage caption: fine, but a whole-section capture shows ~2,000 px of empty black under the stage (the
  sticky runway). Check the runway length against the sticky-share budget (X3 §B2, s09 + s10 together); a shorter
  `--scene-h` would still give each step a screen.
- **s09 (390).** The three state pills wrap to two rows ("Points vs split" alone); `padding-inline: .85em` on the pills
  keeps them on one row at 350 px (what s07 does). The vote-mix bars and key read well; the tile row scrolls natively.
- **s10 forest (390).** The x ticks "0 · +0.5 · +1.0 · +1.5" and "core season" touch (≈4 px apart) under the narrow plot;
  drop +0.5/+1.5 below ~440 px, or put "core season" above the dashed line. Labels like "Evenly voted (the 22 core
  contests plus one)" wrap to 3 lines; fine. At 1440 the regime-name column and dots read well.
- **s10 timeline (390).** Inside the sideways scroller the plot title "Captions naming the news, % of each conte…" and
  the era label "Late T…" are cut at the viewport edge before the reader scrolls; consider keeping the title outside the
  scroller (sticky-left) so it is readable at rest.
- **s10 order and labels.** Ribbon at the top and repeated on the stage; COVID note directly under the toggle; caveat after
  the forest + shortlist grid (G2-I2): all as decided. Shortlist rings (20, last clipped) match v1.
- **s11.** Board, wipe buttons ("See the verdict" ↔ "See your guess", v1 s11.js:67) and the cinema → light tail work.
  ScoreRace in `context='s11'`: the You lane is `.js-only` (no-JS shows Model vs Coin only, as v1's "rounds need JS");
  "Play the game against the Model" link + v1 note render. Optional: put the race in a `surface-2` tile to match the
  verdict cards above it (ScoreRace is transparent in s11 mode, so any tile works).
- **s12 (1440).** Three credit tiles of uneven height (Data credits wraps to 12 lines in a third of the width); a 2-column
  grid (credits wide, team + AI stacked) would even them. All strings checked against v1 `s12.html` (team line, extension
  notebook name, "Code and full analysis…"): verbatim.
- **Nothing blocking** from s09–s12 in my runs: no overflow (the earlier 3,178 px s09 tile overflow is fixed), probes 0/0.

## Requests (B3)

- None blocking; s04–s06 use only the shared API. FYI for B1: `scripts/countup.ts playCountUp` is not called. s05's counter
  follows the landed dots (v1 `moveTo` logic, X2 card s05: "counts up with the landed dots below zero") with the same a11y
  contract (counter `aria-hidden`; the real value is the h2 fact; it ends on the `a2_longest_below_avg` FactSpan). A fixed
  1.2s power3 count would run ahead of the falling dots. Keep or drop `countup.ts` as you like (sent 14 Dec).
- B1 `src/motion` (sent 14 Dec): one console error appears when the page is scrolled fast at 1440 (not in check.sh's pace):
  `TypeError: Cannot set properties of undefined (setting 'width')` from SplitText's `FontFaceSet._split` → `e.split`, i.e.
  an autoSplit re-split after fonts load on a headline that `maskedLines` already reverted.

## Peer review B3→B4 (14 Dec, 15:10 build; shots in `V1/v2/sandbox/B3/shots/peer_b4/`: 390 light, 1440 dark)

- **s07 1440, "Your guess" tile.** It takes the left half and the right half stays empty (D22 "no empty fields beside a
  chart"). Put the guess beside the family-lab intro, or widen it to the wide measure with the chips in one row.
- **s07 coefficient plot.** "−0.039 SD" and "−0.037 SD" are fact spans (dotted), "−0.015 SD" (All capitals) is plain. The same
  column mixes two looks; fine if intentional (data vs fact), but the all-caps row is teal "clear after correcting…". AGENTS §6:
  all-capitals rests on about 20 captions and supports no writing rule. Check that v1's caveat for that row sits next to the plot
  (I1 to confirm).
- **s07 lab (1440 dark), start frame.** The loose chips and "Group by idea" read well; the paper card stays white. I did not
  play the Flip, so I have no middle or end frame.
- **s08 1440.** The round tile is stretched to the scoreboard's height, which leaves a ~300 px empty block under the two
  options. Use `align-items: start` on the arena grid, or put the round dots and the next-button area at the bottom.
- **s08 390.** The "Coin players / simulated" lane name wraps to three lines in the gutter; a wider gutter or "Coin players"
  plus the "simulated" sub-label on one line would help. Scoreboard: the coin is a dashed 50% line and the model is "53.8%,
  likely range …, over 11,137 pairs" in text: D17 ✓, D1b rest "A coin gets 50%." at full weight ✓.
- **No errors** from s07/s08 in my runs; probes 0 at 390.

## Peer review B5→B2 (14 Dec, build with s00–s03 + B5's s09–s12)

Screenshots: my session scratchpad `shots/b2/` (1440 light: top, s00–s03 start + one screen down; 390 dark: same), plus
the full check matrix (`CLICKS=1`, 8 runs: 0 errors, probes 0/0). Judged on static frames.
- **s01 zoom start is white-on-white (D21).** At 1440 light, with #s01 at the top of the viewport, the 720 px paper card
  sits on a white field with only its 1 px edge visible; the black stage appears only later (frame `s01_c`). D21 asks for
  the dark stage from the first frame ("the white page folds into the 636 card. Never white-on-white"). Check the stage
  tone / start state of the zoom so the first frame is already on black.
- **s01 hidden text after scroll (1440 light/dark, warnings in check.sh).** After a full scroll, `h2#s01-title`, `p.s01-lead`
  (visibility hidden) and `figcaption.cartoon__cap` (opacity 0) are still hidden. Not an error in `rm`/`nojs`, but a reader
  who jumps past the zoom (nav link, fast scroll) could land on hidden text. Make sure the zoom timeline's end state is
  restored on `onLeave`/refresh.
- **s02, s03 heads at 1440:** headline + lead in the left 8 columns, empty right half for a full screen (D22 "no empty
  fields beside a chart" is about charts, but the first screen of s02 and s03 reads sparse). The s00 split (headline left,
  lead right) worked well; the same split could help s02/s03.
- **s03 ladder:** the top "? one of your three" marker sits on the +4 rung, touching the tick label column at 1440; at 390 the
  three "? one of your three" labels read fine. The grey-bar key "grey bars: all 2,930 captions" is good.
- **s00 duel tile (1440):** below the two options there is ~300 px of empty tile next to the drawing before the vote bars
  appear. Fine once played; maybe top-align the paper card with the question.
- **s02 cards (390 dark):** the arrow button top-right of each card is unlabeled visually; if it is "next card", its role is
  not obvious. The store contract works: I played s00, s02 and s08 headless and s11 read all four calls and graded them.
- Nothing blocking: no console errors, no overflow, probes 0 at 390.
