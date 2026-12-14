# I3 · Gate G3: technical and UX review of the final build

**Reviewer:** I3. **Date:** 14 Dec 2026.

**Build:** `website_astro/website`, all 13 scenes. I built it myself under the lock at 15:15. I rebuilt it at about 15:25 after B2's `s01/zoom.ts` fix (15:16); the rebuilt copy is `v2/sandbox/I3/g3/dist2`.

**Roster:** `v2/TEAM.md`. **Checklist:** `v2/plan/I3_checklist.md`. **Real frame:** D15b (verified by the user).

**Verdict: 0 BLOCKING, 2 IMPORTANT, 11 MINOR. Ready to publish after I-1, which is cheap; I-2 is minutes.**

The page is technically sound:
- 0 console errors in 10 browser runs, with every button clicked;
- 0 errors in the cross-site frame test, and the opaque-origin case falls back to `no-js` as designed;
- all budgets pass;
- the keyboard paths through the three games and the fact popover work;
- no text is hidden when the reader stops mid-scene or arrives by a nav link.

The two IMPORTANT items are layout jumps in the sticky scenes on desktop, and a few controls under 44px.

---

## What I ran (results in `v2/sandbox/I3/g3/`)

| Check (checklist #) | Command / probe | Result |
|---|---|---|
| Type check, lints (#5, #12) | `npm run check` | **PASS**: `astro check` 0 errors / 0 warnings / 0 hints; lint-paths 167 files, none ignored; lint-story: 144 strings verbatim |
| Build, relativize, digit lint (#2, #5) | `npm run build` (under the lock) | **PASS**: relativize rewrote 2 files (a second pass rewrites 0); lint-digits clean, including the D25 leaf-only `data-datum` rule |
| Artifact rules (#1–#4, #8, #14) | `package-artifact.mjs`, `dist_check.py` | **PASS**: 70 files, 2.43 MB. 0 `_` paths, 0 AVIF, **0 JPEG/PNG** (D25 guard active), 0 root-absolute or external URLs. `claude:search` directly after `<title>`. No `data-theme` on `<html>`. No favicon. |
| JS budget (#6) | `js_budget.mjs` | **PASS**: initial **103.8 KB gz** (21 files: motion, Svelte, badge, duel, section scripts; limit 150); all JS **155.8 KB gz** (limit 250) |
| Fonts (#7) | `find`, network log | **PASS**: 3 woff2 files (Inter latin 72 KB, preloaded; Inter greek 30 KB; Newsreader italic 144 KB) |
| Images (#8, #9) | DOM | WebP only, **748 KB in total**; 636 at 720 is 142 KB. 41 `<img>`, all with alt and width/height; 22 `alt=""` (s00 summary thumbs and s09 tiles, allowed). **25 WebP, not 26**: 635 at 720 is never used (M-1). One eager image (M-2). |
| HTML (#11) | size | 713 KB raw / **101 KB gz**; about 8,050 elements (limit 10,000). Raw size is 13 KB over R5's 700 KB (M-3). |
| Island props (#10) | attributes | Largest are `LengthStrip` 25.9 KB and `ExposureChart` 20.2 KB raw (limit 40). `client:load` only on `ReaderBadge` and `HookGame`; 13 `client:near` (#13). |
| Browser matrix (#15, #19–#22, #33, #34) | `check.sh`, served under `/story/v2/`, `CLICKS=1`, `MAX_TILES=80`, `POST_EVAL` = `g3probe_full.js` (probes.js + sticky, targets, names, live regions, tab stops, eager images, `.js-only`/`.nojs-only`, no-JS hint text). Runs: `390x844:light`, `390x844:dark`, `834x1194:dark`, `834x1194:none-light`, `1440x900:light`, `1440x900:dark`, `1440x900:none-dark:rm`, `390x844:none-dark:rm:nostore`, `390x844:none-light:nojs`, `1440x900:none-light:nojs` | **PASS**: 0 errors and 0 overflow in all 10 runs; static checks 0 FAIL / 0 WARN; 193–195 buttons clicked per run. `svgTextBelow13 = 0`, `labelsTouching = 0`. Nothing sticky at 390 or 834. 0 unnamed controls. 1 `h1`, 13 `h2`. 162–170 tab stops (limit 220). No-JS: 0 visible `.js-only`, 35.5k characters of text, 305 fact spans, 44 SVGs, 41 images. The 1440 runs on the 15:15 build flagged s01 h2/Lead/credit at opacity 0; the 15:25 rebuild with B2's fix has **0 hidden text**. |
| Fast scroll and anchors (s01 decision) | `stress.js` at 1440 and 390: 60 random jumps, then stops at 15%, 35% and 50% of s01, s04, s06, s09 and s10 (0.9 s each), then nav anchors `#s01 #s05 #s07 #s09 #s11 #s12` | **PASS**: 0 errors. **No text hidden or covered at any stop.** Anchors land at 69–73 px (1440, `scroll-padding-top` 72) and 16 px (390). |
| s01 zoom frames (D22) | B2's `shots/zoom3` and my 1440 runs | h2, Lead and credit sit on black at full opacity from frame 0; the sheet folds into the card. **Decision: acceptable as built.** Text is never hidden, so a reader who stops mid-scroll or arrives by anchor can always read it. |
| Games, keyboard (#27) | `gameprobe.js` (focus, `click()`, Next) at 1440 and 390 | **PASS**: s00 4 rounds, s07 "!" 7 pairs, s08 7 rounds. After a pick, focus stays on the option (`aria-disabled="true"`) and one live message is written. Next moves focus to the first option. s00 ends on the score `<p tabindex=-1>`. s07 and s08 end on the last picked option (allowed). |
| Popover (#25) | `button.fact` in the s12 index (`detail 0`); Esc; Enter on a `tabindex=-1` span; Sources `<summary>` | **PASS**: opening moves focus to `.pop-close`, Esc returns focus to the opener, the popover stays inside the viewport at 390, and Sources opens with Enter. |
| Composite charts (#24) | ArrowRight / End on `[role=slider]` / `[role=group]` | **PASS**: s05 strip (slider `aria-valuetext` changes) and s10 timeline (readout changes). The s06 map is focusable only in states 0–1, by design. |
| Reduced motion (#21, #22) | rm runs plus a click-through probe | **PASS**: no Lenis; 0 WAAPI animations over 150 ms after 140 clicks. The s07 lab card stays sticky under reduce (M-6). |
| Contrast (#31) | `contrast.js` (text against its composited background; 880–910 nodes per run) at 1440 light and dark, 834 no-theme, 390 dark | **PASS**. The one hit is an `opacity:0` "Reaper" label (`span.dl`), which is invisible by design, not a failure. |
| Sticky share (#38) | `sum([data-sticky-scene].offsetHeight) / scrollHeight` | **PASS**: 0.245 at 1440 (limit 0.40); 0.12 at 390/834, where the scenes are tall blocks but nothing is sticky |
| Cross-site frame (D14) | `v2/test/frame/run.sh dist2` | **PASS**: `top-1440`, `frame-1440-lenis`, `-native`, `-390` and `-rm` load with 0 errors, `boot=ok` and fonts loaded. `frame-1440-opaque` ends `no-js` with `boot=failed` (watchdog OK). |
| Performance (#36, #37) | `perf.mjs`: 4× CPU, 1.6 Mbps / 150 ms, DPR 2 | **LCP 2.19 s** (the `h1`) at both 390 and 1440. **CLS at load 0.000 / 0.003.** At load, 1.44 MB is transferred uncompressed (serve.py does not gzip; about 0.5 MB gzipped). Long tasks at load ≤95 ms. **After a full scroll: CLS 0.112 at 390 and 0.526 at 1440** (I-1). Max long task 248 ms during scroll (M-9). |

Page length: 44.8k px at 390 (53 screens) and 45.3k px at 1440 (50 screens). That is within X3's estimate.

---

## BLOCKING

None.

## IMPORTANT

### I-1. Desktop sticky scenes jump when the scroll changes state (CLS 0.53 at 1440). Owners: B3 (s04, s06), B5 (s09, s10)
- **What I measured:**
  - Layout-shift entries during a plain scroll at 1440, with sources: s04 `figure.fig--main` 0.171, s09 `figure.s09-stage` 0.313, s06 and s10 about 0.01 each.
  - Figure heights change between states while the stage is sticky and vertically centred:
    - s04: 720 → 752 px at "All pools";
    - s06: 846 / 836 / 794 / 828;
    - s09: 741 ↔ 751;
    - s10: 832 ↔ 809.
  - So the chart, its caption and its controls jump 5–21 px as the reader scrolls.
  - At 390 the changes come from pills (user input, which CLS excludes), but the heights still differ (s04 985 / 872 / 846, s06 1037 / 881).
- **Fix (per figure, CSS only):**
  - Give the main figure a fixed height equal to its tallest state. For example `.fig--main { min-height: 752px }` in s04, or better, a fixed `--plot-h` plus a caption box with `min-height` set for the longest caption: `.fig__caption { min-height: 3lh }`.
  - Also top-align the stage content (`justify-content: flex-start` on `.stage--sticky`; B1 can do this once in `global.css`), so any remaining height change only moves content below.
- **Status:** B1 has top-aligned `.stage--sticky`. The figure heights are still open for B3 and B5.
- **Re-test:** `perf.mjs … 1440 900` should report CLS after scroll <0.05. The probes are now in `v2/test/g3/`.

### I-2. Controls under 44 px (D12). Owners: B5, B4
- **B5:**
  - s09 step buttons "Show the vote mix", "Magnify", "Show the Reaper's week" and "Show both strips";
  - s10 "Show the timeline…" buttons.
  - They measure 117–122 × **32** px. `.linkish` in `global.css` has `min-height: var(--target)`, so a scoped style overrides it. Remove the override, or add `min-height: var(--target)`.
- **B4:**
  - s08 `ScoreRace` `.race__dot` (`tabindex=0`, 14×14 px). Keep the 14 px visual and give it a 44 px hit area through a `::before` (`inset: -15px`), or move the tab stop to the lane row.
  - s07 `CoefPlot` `li.row` are 34 px tall (roving rows). Set `min-height: 44px`, or move the focus target to a ≥44 px element.

## MINOR

| # | Finding | Owner | Fix |
|---|---|---|---|
| M-1 | 25 WebP instead of 26 (D1a): 635 at 720 is never emitted. The s06 image-fit card uses the 480 file | B3 | Use `CartoonCard size="lg"` for 635 in the s06 aside, or update D1a to 25 |
| M-2 | One eager image: the s00 first-round 635 thumbnail (`HookGame` `eager={cur===0}`) at y≈1612, below the 92svh header. It costs 25 KB on the critical path | B2 | `eager={false}` (lazy); checklist #8 allows eager only in the first viewport |
| M-3 | `index.html` is 713 KB raw (R5 budget 700). It is 101 KB gz, so the effect is small. SSR SVG is 249 KB, tables 91 KB, props 110 KB | B1 | Optional: round SVG coordinates to 1 dp (T2 G7) in the s05, s06 and s10 marks |
| M-4 | `ext_timeline.json` (74 KB raw) is fetched at page load: `sections/s10/timeline.ts:92` calls `loadData` when the page script runs, not when s10 is near | B5 | Call `loadData` on the first focus or pointer on the timeline, or from an IO with `root: document` |
| M-5 | No-JS shows "Tap a contest." in s09 (`ns-tiles__title`, v1 text), but without JS the tiles are static. "Tap a stamp" is fine, because stamps are native `<details>`; s12's "Tap any number" is story.md copy, so keep it | B5 | Wrap "Tap a contest." in `<span class="js-only">`. It is v1 text, so there is no copy change |
| M-6 | `s07-lab-card` is `position: sticky` under reduced motion (1440 rm run) and without JS. D9: stages are sticky only at ≥1024 with motion allowed | B4 | Put the rule inside `@media (min-width:1024px) and (prefers-reduced-motion: no-preference)` and under `html.js` |
| M-7 | **Fixed by B1 after this review:** the sticky contract is now gated on `html.js`, and stages compute `static` without JS. Before the fix: without JS at 1440, the shared `.stage--sticky` stages stay sticky while the steps describe states the static chart never shows (s04, s06, s09, s10) | B1 | Gate the sticky contract in `global.css` with `html.js` (s01 already does) |
| M-8 | **Fixed (B1/I2, 15:30 build):** `backdrop-filter` is now set through `--nav-backdrop`, computes to `saturate(1.8) blur(20px)`, and the background alpha is 0.88. Before the fix: **`.local-nav` backdrop blur was lost** (confirms I2). The built CSS keeps only `-webkit-backdrop-filter` for `.local-nav`, because the minifier merged the pair. Chrome 158 computes `backdrop-filter: none`. B1 already raised the alpha to 0.94 | B1 | Declare the unprefixed `backdrop-filter` in a separate rule (or `@supports (backdrop-filter: blur(1px))`), then check `getComputedStyle(nav).backdropFilter !== 'none'` |
| M-9 | A long task of 248 ms during a fast scroll at 1440, under 4× CPU throttling (likely the s06 600-dot pour or a ScrollTrigger refresh). Not on a click | B3 | Optional: check the s06 state-1 transition in the Performance panel |
| M-10 | Two live regions hold text at load: the s01 draw slip (v1 parity) and s02 "Your answers stay on this page…". Harmless, because live regions only announce changes, but against R5 G3 | B2 | Optional: move the static text out of the `aria-live` element |
| M-11 | Hydration race (I2): a click on an island control in the instant before hydration is lost (seen on s07 "Show all pairs"). With `client:near` at 0.5 viewport this needs a fast scroll on a slow connection | B4 | Optional: render island buttons with `aria-disabled="true"` in SSR and enable them `onMount` |

## v1 regressions: none found

- Sticky nav only ≥900 (W3_G2 I15): nav sticky at 1440, `relative` at 390/834.
- SVG text ≥13px (I16): 0 below.
- Teal text (G3 I-5): no failures in the contrast audit.
- Focus path (M-2): popover close focused.
- No-JS hints (M-3): only M-5 remains.
- Tile alt (M-5): allowed.
- Reduced motion (I12): 0 long animations.
- No hard-coded `data-theme`; `localStorage` unused.

## Notes

- **Probes and scripts** (for reruns), in `v2/sandbox/I3/g3/`:
  - `g3probe_full.js`, `stress.js`, `gameprobe.js`, `contrast.js`;
  - `perf.mjs` (CDP throttling, LCP/CLS with sources).
- **Not covered:**
  - Screen-reader AX-tree checks beyond names and headings (#18, #28, #29 partly). The no-JS `<details>` answers are `display:none` in JS mode (0 visible `.nojs-only`).
  - A real touch device.

## Recheck after fixes (15:47 dist, I3)

- **M-1: fixed.** 26 WebP files.
- **M-7 and M-8: fixed** (B1, I2).
- **B4 reports I-2 (s07/s08), M-6 and M-11 fixed.** Not re-measured by me yet.
- **I-1: still open.** `perf.mjs` at 1440 gives CLS after scroll **0.487**:
  - s09 `figure.s09-stage` 0.349 (B5);
  - s04 0.135 (B3): the plot box moves on entering "All pools"; the figure height is now stable.
  - The s06 and s10 shifts are gone.
- **B5's items (I-1 s09/s10, I-2 s09/s10 buttons, M-4, M-5):** waiting.

## Recheck 2 (15:49 dist, I3)

- **I-1: closed.** `perf.mjs` at 1440×900 gives CLS after a full scroll of **0.005**, with no shift entries (it was 0.526).
- **M-4: closed.** No JSON is fetched at load.
- **B5 reports I-2 (s09/s10), M-4 and M-5 fixed; B4 reports I-2 (s07/s08), M-6 and M-11 fixed.**
- **Status: 0 BLOCKING, 0 IMPORTANT open.** The remaining MINOR items are optional: M-2 (eager 635), M-3 (HTML 713 KB raw), M-9 (long task during fast scroll) and M-10 (live-region text at load).
- **Before publishing,** run the final `check.sh` matrix with `CLICKS=1` and the T3 frame test on the build that will be published.
