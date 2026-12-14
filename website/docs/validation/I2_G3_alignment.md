# I2 · Gate G3: final build review (process and alignment)

Validator I2, 14 Dec 2026. Build reviewed: `website_astro/website/dist` (built 15:14).

## Method

1. **Copy and checks.** I copied `dist` to `sandbox/I2/g3/serve/story/v2/` (a sub-path, with no `node_modules`) and ran:
   - `v2/test/dist_check.py`;
   - `check.sh` with `CLICKS=1`. Runs: 1440×900 light and dark, 390×844 no-attribute light, 1440 no-JS, 390 light with reduced motion, plus 1440 and 390 dark with 60 tiles.
2. **Scripted play-through.** My own CDP script (`sandbox/I2/g3/frames.mjs`, `probe2.mjs`, `probe3.mjs`, `bang.mjs`) plays every v1 interaction and captures start, middle and end frames of the five D17 moments. Frames are in `sandbox/I2/g3/frames/`, `probe2/` and `probe3/`; contact sheets are `sandbox/I2/g3/sheet_*.png` and `f_*.png`.
3. **Repo-side checks.** `lint-paths`, `lint-digits`, `lint-story` and a `package-artifact` dry run; git state; a comparison of every SSR caption against V1's shipped data.
4. **Coordinator inputs.** I included the coordinator's four observations on B2's `zoom3` shots.

## Verdict

**0 BLOCKING, 5 IMPORTANT, 9 MINOR.**

The build delivers the user's request:
- **Structure:** the 13 v1 scenes in order, with copy verbatim (`lint-story`: 144 strings, all verbatim).
- **Stack and design:** Pablo's stack and design.
- **Scope:** 381 pools, and the 378-contest extension (2016–2024) with the ribbon on every state.
- **Drawings and captions:**
  - 24 drawings in 25 WebP files;
  - every SSR caption (54 unique, 98 in total) is found in v1's shipped data;
  - 0 JPEG, PNG or AVIF files.
- **Artifact-ready:** `dist_check` PASS, 70 files, 2.4 MB, 0 console errors from the page.
- **Interaction:** every v1 interaction has a working twin.
- **Look:** five working signature moments; colour now carries the charts in s06, s09 and s10.

The IMPORTANT items are polish that affects the "visually appealing" bar:
- empty fields and page length;
- the translucent nav;
- grey charts in s07 and the s09 strips;
- the s05 drop happening below the fold;
- `OVERRIDES.md` out of date.

---

## 1. Rule and process checks

| Check | Result |
|---|---|
| `git -C website_astro log -1` | `80069f1 Init website`: no commits |
| Writes outside `website/` | None. `git status --short --ignored` shows only `website/` entries. `ADA_FunnyNoCap` is clean. Tests live in `v2/test`. |
| `lint-paths` | 167 files, none ignored by git. No banned folder names. |
| `lint-digits` / `lint-story` | Both clean; story strings are verbatim. |
| `package-artifact` dry run | OK. `dist`: 70 files, 25 `.webp`, 0 `.jpg`/`.png`/`.avif` (D25 I-1). |
| Packages | Only D19's approved list. |
| Privacy | No email address in `src/`, `README` or `NOTES`. Team names appear only in the s12 credits and the footer, both verbatim from v1 (`base.html:75`). AI disclosure: exactly 1, verbatim. "New Yorker": 2 occurrences, as in v1. |
| `README.md` | Accurate: fresh machine, commands, the V1 export note (OV-24), tests via `ch3_website_artifact/v2/test`. |
| `NOTES.md` | Accurate log. But line 124 hard-codes a machine-specific path (M-6). |
| `OVERRIDES.md` | OV-01 to OV-45 present, but stale for D9b and WideScrolly, and some G2 items are missing (I-5). |

## 2. The user's request

| Request | Status |
|---|---|
| Same structure and flow as v1 | OK: 13 scenes in v1 order. D23 restored the s10 caveat to v1's position. |
| Pablo's tools and design | OK: Astro, Svelte, GSAP, Lenis, Tailwind; tokens; Inter plus Newsreader; paper cards. |
| 381 + extension 2016–2024 | OK: s04 and s05 use 381 pools. s10 has 378 contests with the ribbon on every state; the COVID toggle and shortlist work. |
| No new drawings or captions | OK: 24 drawings (all 22 uniform, plus 774 and 783). Captions are all from v1 (§0). |
| Creative, visual, interactive | **Mostly.** Strong points: the s01 zoom, the s05 drop, the s07 Flip, s09 Magnify (violet "Both extremes" with its CI), the s10 timeline, the s06 amber cloud, both games. Weak points: I-1 to I-4. |
| Artifact only | OK: `dist_check` PASS, relative paths, the D15b real frame verified. |

## 3. v1 parity (played in headless Chrome, 1440 light, under the sub-path)

| Scene | Result |
|---|---|
| s00 | 4 rounds; vote bars; result line; summary; "Play the pairs again" (`CLICKS`). The badge reads "Duel x/4". |
| s01 | "Draw another" pins "this one 1.42"; "Show the full scale" ↔ "Zoom in"; slip live. |
| s02 | Radios and status line, wired to `reader.predictions`. |
| s03 | 9 vote pills; ticker "1.289 → 1.294" (D24 tick); ladder; Skip; glossary. |
| s04 | Guess + skip; 3 state pills; steps; the 855 contraction. |
| s05 | Slider; "Lock in my guess" → counter 0 → 186 → 371 of 381; "you: 191" kept; "Shortest tenth" → 199. |
| s06 | 4 state pills; lonely/crowded; ← →; measure and k pills; pour into tenths; 635 aside. |
| s07 | Guess + check (✓/✗ on the reader's picks); Group by idea (Flip); chip pick → ranked with ±2 SE; "Scatter again"; tab 2 with drawing 774; cohort pills; "!" duel with "Pair 1 of 7" (D24); "Show all pairs" works once hydrated (see M-3). |
| s08 | 7 rounds; pips; "Clearer gap"/"Photo finish"; scoreboard with CP interval; coin players; "Play again". The badge becomes "Game 4/7", and s11 shows "4 of 7 (57%)". |
| s09 | Guess; 23 tiles (native scroller, D9b) with ← →; Vote mix → Magnify → Reaper tile → Points vs split; stamps open/close all; attention `<details>`. |
| s10 | Views; COVID toggle ("Put COVID captions back"); step buttons in the stage caption work (D24); finalists "Without COVID (post hoc)". |
| s11 | "See the verdict" wipe; "Flip all four" ↔ "Back to your guesses"; calls line; final race. |
| s12 | Accordion; index with 102 rows (plus a header) whose buttons open the popover; "Play the first game again". |
| No-JS run | 35,628 characters of text, 305 fact spans, 44 SVGs, 41 images. No hidden text. |
| Reduced-motion run | No hidden text. |

## 4. Decisions D1–D25

**D21 tones (all OK):**
- header and s00 are cinema;
- the s01 stage is black, with the white page folding into the card;
- s02–s04 are light (s03 light);
- s05, s07 and s09 have cinema openers;
- s06 is light;
- s08 is cinema;
- s10 is alt;
- s11 is cinema with a light limits tail;
- s12 is light;
- the nav is dark over cinema at load.

**D17 frames (all five seen):**

| Moment | Frames |
|---|---|
| s01 zoom | `probe2/00`–`05`: a full white page, then the sheet shrinking on black, then card + headline |
| s05 drop | `frames/05`–`08` |
| s07 Flip | `frames/09`–`12` |
| s09 Magnify | `frames/19`–`22`: ends on v1's pp view with the CI |
| s11 wipe | `frames/30`–`32` |

The only count-up on the page is s05.

**D22 (visual weight):**
- Main-figure heights are all at least 55svh (s04 752 px, s05 1108, s06 836, s07 1046, s09 and s10 844 at 1440×900).
- The s00, s05, s07, s09 and s10 figures span the wide measure. **s04 and s06 are 687 px wide** (7/12 StickyScene, M-1).
- The headline rule is respected.
- Empty fields and grey charts: see I-1 and I-3.

**D23:**
- the s11 key line is inline and the same size throughout;
- the s10 caveat is in v1's position;
- the s05 rest is `full`;
- s03 uses the Title scale.

**D24:** the s10 step buttons and focus auto-select, the s07 counter and the s03 tick are all present.

**D9b:** the s09 native scroller is in place.

**D25:** no JPEG or PNG in the artifact; the `data-datum` lint is narrowed; the Axis hides alternate ticks below 440 px (the 390 shots show no overlap).

**Sticky share:** 24.3 % (≤ 40 %).

**B5's WideScrolly (s09, s10): accepted.**
- It is what makes D22's wide stage possible: the stage spans 68rem and the steps become triggers under it.
- The active step's text and its "Show …" button are cloned into the stage caption. The cloned s10 button works ("Show the COVID era" → COVID era pressed).
- There are no duplicate ids. Below 1024 px, under reduced motion and without JS, the steps are readable as normal.
- **Conditions:**
  - (a) record it in `OVERRIDES.md`: AGENTS §8 says "text steps scroll over a sticky graphic", while here the steps are hidden triggers (I-5);
  - (b) B5 confirms that fact popovers work inside the cloned s09/s10 captions (my probe could not find `[data-stepcap]` in s09; see M-9).

---

## 5. Findings

### BLOCKING

None.

### IMPORTANT

**I-1. Empty fields and page length (coordinator observation 1). Owner: B1 (shared CSS); B2–B5 apply it in their scenes.**

At 1440, prose-only blocks sit in a 42rem column on the left with the right half empty. My probe lists:
- s03: the intro and the glossary tile (672/1168 px);
- s05: the end of the body, then the bridge, then a tall gap before the s06 head;
- s10: the prose (672/1168);
- s12: the accordion (672/1168);
- the scene-closing bridge and Sources blocks.

The page is 45,579 px, which is **50 screens** at 900 (v1 was about 34). About 40 % of screen y8100 and y16200 in B2's `zoom3` is empty.

**Fix:**
- **(a)** In `global.css`, centre prose-only blocks that have no figure beside them. `.scene__body .wrap > :is(.prose, .lead, .caveat, .bridge, .sources, .tile--prose)` gets `margin-inline: auto` and a max width of 42rem. Where a figure exists, use `.split`.
- **(b)** Trim vertical rhythm:
  - `.scene__body` bottom padding from `--space-section` to `clamp(4rem, 7vw, 7rem)`;
  - the bridge `margin-top` from `--space-block` to about 2.5rem;
  - target ≤ 42 screens at 1440×900.
- **(c)** Make s03's glossary tile and s12's accordion two-column at ≥1024 px (glossary beside the ladder figure; accordion beside the credits), or centre them.

**I-2. The translucent nav lets page text show through (coordinator observation 3). Owner: B1.**

The computed `.local-nav` background is `oklab(… / 0.72)`, and the computed `backdrop-filter` is **`none`** in Chrome 158. The built CSS has `backdrop-filter:saturate(180%)blur(20px)`, so something later resets it or it does not apply.

Text behind the bar is legible through it in B2's `zoom3` tiles (y8100, y16200) and in my frames (s05 caveat, s07, s12 headline). That is why the s05 "Caveat." looked grey: the caveat itself is `ink` (rgb 29 29 31) at rest.

**Fix:**
- background alpha 0.88 in both tones;
- make sure `backdrop-filter` and `-webkit-backdrop-filter` survive the build: check the computed style after `npm run build`, and look for a Tailwind `backdrop-filter` utility reset on `.local-nav`.

**I-3. Some charts still read grey or monochrome (coordinator observation 2; D22).**
- **s07 coefficient plot (owner B4).** In the even cohort, 2 rows are teal and 15 are hollow white dots with thin grey whiskers.
  - Fix: Holm-passing rows get a teal dot **and** a teal 2 px whisker.
  - Non-Holm dots: hollow with a 1.5 px `ink-2` stroke and an `ink-2` whisker, not white on white.
  - Keep the guessed-row band. (I1: this is a styling change only; Holm status is unchanged.)
  - **I1 approved this restyle (follow-up message) on four conditions, already sent to B4:**
    1. non-Holm whiskers stay full-strength `ink-2`, with no opacity and no grey;
    2. the legend keeps v1's solid/hollow/line wording, with a teal swatch;
    3. the fixed [−0.06, 0.06] domain and the zero line stay;
    4. the guessed-row band is unchanged.
- **s09 "Points vs split" strips (owner B5).** The 22 dots are `ink-2`/black. The split strip measures news minus plain, so use `--c-topical` violet for the dots, keep the Reaper ring in `ink` and the zero line in `axis`. The rating-gap strip may stay neutral (it shows "no difference"), but violet on both is consistent with the D10 role.
- **s05 strip (owner B3).** The 359 uneven pools as hollow grey rings are D10's role and acceptable. Optional: fill them at `--context` 0.5 so the field reads as data, not dust.

**I-4. The s05 hero drop happens mostly below the fold at 1440×900 (D17). Owner: B3.**

After "Lock in my guess", the counter and tally are on screen, but the strip's zero line sits at the bottom edge, so the 381 dots fall out of view (`frames/05`–`07`).

**Fix:** on Lock or Skip:
- first bring the strip into view (`scrollToTarget(strip, {block: 'center'})` or the Lenis equivalent, about 0.4 s);
- start the drop when the strip is at least 60 % visible.

Alternatively, move the guess panel and counter into a left column beside the strip (`.split`) so panel, counter, tally and strip fit in 900 px. Check at 1440×900 and at 1280×720.

**I-5. `OVERRIDES.md` is out of date. Owner: B1.**
- §F still says "R4 A9 … rejected by D9", but D9b now adopts the native s09 scroller. Replace the bullet with an entry.
- Add the G2 items not yet recorded. My draft has them as OV-39 to OV-48, but B1 used OV-39 to OV-45 for X1 §10, so append them as **OV-46 onwards**:
  - AGENTS figure treatments 02, 06, 11 and 12 replaced by v1's (extends OV-07);
  - the page header is type only, and 636 is large only at s01 (D17; AGENTS figure 01 and the LCP image);
  - thumbnails carry "Contest N" in their label instead of a separate credit line;
  - tone per block (head/body/tail) instead of per section;
  - **WideScrolly** (s09/s10): steps are hidden triggers under a wide sticky stage, and the active step's text and button are cloned into the stage caption (AGENTS §8 scrollytelling; D22);
  - D9b, the native s09 tile row at every width (AGENTS §8 horizontal track).

### MINOR

1. **M-1. s04 and s06 main figures are 687 px wide** (StickyScene 7/12), where D22 says the main figure fills the wide measure. They are tall (752 and 836 px) and the steps fill the left, so there is no empty field. **Recommend accepting**, with a note in D22, rather than rebuilding on WideScrolly this late. Owner: coordinator / B3.
2. **M-2. 25 WebP files, not D1a's 26.** 635 ships only at 480 px: the s06 image-fit card is not `size="lg"`. Either make it `lg` or amend D1a. Owner: B3.
3. **M-3. Hydration race.** A click made right after an island scrolls into view is lost while the island is still `ssr`: the first "Show all pairs" press in s07 did nothing; after 2.5 s it worked. **Fix:** raise `client:near` margins for s07/s08 islands to 1 viewport, or render SSR buttons `aria-disabled` until hydration. Owner: B1/B4, with I3.
4. **M-4. (Fixed in source after my probe build, per B2: `zoom.ts` no longer animates opacity; the text only rises 24 px. 8-run matrix PASS in `B2/shots/final2/`. I re-check this on the next build.) s01 text is hidden until 75 % of the zoom and hides again on scroll-up.** `.s01-text` and the card caption are at opacity 0 until zoom progress 0.75, and the effect reverses when the reader scrolls back up. `check.sh` warns "text hidden at rest". This is allowed (JS-set, below the fold), but I suggest making the reveal one-way (`once: true`) so returning readers never see a blank stage. Owner: B2.
5. **M-5. Test server resets.** `ERR_CONNECTION_RESET` on module chunks in 2 of 7 runs (local `serve.py` backlog with about 60 parallel requests). Set `request_queue_size = 64` in `v2/test/serve.py`. These are not page errors. Owner: B1.
6. **M-6. Machine path in `NOTES.md`.** `NOTES.md:124` has a machine-specific path. Use a path relative to the repository (`$(git rev-parse --show-toplevel)/..`) (AGENTS §11: no machine-specific paths). Owner: B1.
7. **M-7. s11 "See the verdict" shape.** On the front faces the ghost button stretches into a tall oval, about 155×190 px (`frames/30`–`33`, `s11crop.png`). Set `align-self: end; block-size: 44px` on `.verdict__flip`. Owner: B5.
8. **M-8. "Show all pairs" stays visible on the empty strip.** The s07 "!" strip is empty until pairs are played, which is fine. B4 should check that the SSR/no-JS state shows all 7 dots (X3 §1.2F).
9. **M-9. s09 stage caption.** My probe found no `[data-stepcap]` in s09 (s10 has it). The caption is visible in the frames, so it is probably a different hook. B5 should confirm that fact spans inside the cloned captions open the popover (WideScrolly condition b).

## 6. Messages sent

- **B1:** I-1 (shared CSS part), I-2, I-5, M-5, M-6.
- **B3:** I-3 (s05), I-4, M-1, M-2.
- **B4:** I-3 (s07), M-3, M-8.
- **B5:** I-3 (s09), M-7, M-9, WideScrolly condition (a).
- **B2:** M-4.
- **I3:** I-2 (computed `backdrop-filter: none`), M-3, M-5.
- **I1:** I-3 (s07 styling only).

## 7. Re-check of B5's fixes (dist rebuilt 15:29; I copied it under the sub-path and probed it at 1440 light)

| Item | Result |
|---|---|
| **I-3, s09** | **Closed.** On "Points vs split", 39 of 40 visible marks are `rgb(106, 77, 159)` (`--c-topical` violet); the remaining one is the transparent Reaper ring. |
| **M-7** | **Closed.** All four `.verdict__flip` buttons measure 156×44. |
| **M-9 / WideScrolly condition (b)** | **Closed.** s09 now has `[data-stepcap]` (1 found). B5 reports the fact popover opens from the cloned captions in s09 and s10. The provenance listener is delegated on `document`, so it handles the cloned spans; I accept this. |

**Still open:**
- **WideScrolly condition (a):** the `OVERRIDES.md` entry, owner B1 (part of I-5).
- **I-1, I-2, I-3 (s07, s05), I-4, I-5.**
- **M-1 to M-6 and M-8.** For M-4, B2 reports a fix in source; I confirm it on the next probe.

**B4's report (not yet verified by me; B4's build and `check.sh` are still running):**
- **I-3, s07:** Holm rows have a teal dot and a teal 2px whisker. Other rows have a hollow dot, a 1.5px `ink-2` stroke and a full-strength 2px `ink-2` whisker. The legend is v1's, verbatim. The [−0.06, 0.06] domain, the zero line and the guessed-row band are unchanged. This meets I1's four conditions.
- **M-3:** the s07 and s08 islands now use `client:near={{ margin: 1 }}`.
- **M-8:** without JS, the "!" strip shows all 7 dots.

I verify these on the next dist.

**B4's follow-up report: I-3 (s07) closed on B4's screenshot.** I looked at `scratchpad/cw-B4/shots/w1440_light_coef_v2.png`.
- Three even-exposure rows are teal with teal whiskers: caption surprise, exclamation mark and all capitals.
- I checked the data: those are exactly the even-exposure rows with `holm_significant` in both v2's and v1's `wording_coefs.json`, so the pass/fail status is unchanged.
- The other rows are hollow with full-strength `ink-2` whiskers. The legend is v1's, with a teal swatch.

B4 also reports:
- **M-3:** islands load about one screen ahead (`margin: 1`).
- **M-8:** without JS, the "!" strip shows all 7 dots.
- **Layout:** s07's guess tile and opening paragraph now share one row (this helps I-1); the s08 round tile no longer stretches.

I confirm these on the next dist. One item is for I1 (B3 raised it): the caveat that all capitals rests on about 20 captions (AGENTS §6) has no v1 note next to the chart, and its number is not among the 102 renderable facts.

**B3's fixes (build 15:30). Status after checking:**
- **I-4 closed.** In B3's frames `B3/shots/frames/i4_1440x900/` (before, drop start, middle, end), the counter, tally and the whole 381-dot strip fit on one screen at 1440×900, and the dots fall in view (counter 0 → 265 → 371, the "you: 191" mark kept, the Reaper ring at the end). At 1280×720, Lock or Skip first scrolls the strip into view (frames in `i4_1280x720/`).
- **I-3 (s05) accepted as done.** The uneven pools stay hollow, because v1's key reads "filled: 22 even contests". Their rings are now full-strength `ink-2`.
- **M-2 closed.** The current `dist/assets` holds 26 WebP files (D1a).
- **M-1:** no change, pending the coordinator's decision (I recommend accepting it).

**Remaining open: B1 owns everything left.**
- I-1: empty fields and page length (B4's s07 row helps);
- I-2: nav translucency;
- I-5: `OVERRIDES.md`, including the WideScrolly entry;
- M-5: test-server backlog;
- M-6: the path in `NOTES.md`.

M-4 (B2) is to be confirmed on the next probe.

## 8. Final re-probe (dist built 15:30, my own probe at 1440×900 light under the sub-path)

| Item | Result |
|---|---|
| **I-2 nav** | **Closed.** Computed background `oklab(0 0 0 / 0.88)`, `backdrop-filter: saturate(1.8) blur(20px)`. The root cause was a minifier writing `saturate(180%)blur(20px)`, which Chrome rejects; B1 fixed it. |
| **I-1 empty fields** | **Closed for layout.** My left-aligned narrow-block probe now finds 0 blocks (it found 4 before). **Page length 49.3 screens** (it was 50.6); the ≤42 target needs scene-level cuts in s09, s10, s07 and s06. That is a coordinator decision; I do not consider it blocking. One leftover (B2): s02's status line is a bare `<p>`, so it stays left under a centred caveat. Give it the prose class. |
| **I-5 OVERRIDES** | **Closed.** 51 entries. OV-46 to OV-51 were added (figure treatments, type-only header, thumbnail credits, tone per block, WideScrolly, D9b). The stale §F bullet now points to OV-51. |
| **M-4 s01** | **Closed.** `.s01-text` and the card caption are at opacity 1 at zoom progress 0, 0.3, 0.6 and 1. B1's note that the s01 headline is "invisible until 60 %" is out of date for this build. |
| **M-5, M-6** | **Closed.** `serve.py` has `request_queue_size = 64`; `NOTES.md` has no absolute path. |
| **M-2** | **Closed:** 26 WebP files. |
| **Process** | `git log -1` = `80069f1`. Nothing outside `website/`. |

**Final status: 0 BLOCKING, 0 IMPORTANT open.**

Open decisions for the coordinator:
- **M-1:** accept that the s04 and s06 figures are 687 px wide (I recommend accepting).
- **Page length:** 49 screens. Accept, or ask B3, B4 and B5 to shorten s06, s07, s09 and s10.

Open for B2: the s02 status-line class (cosmetic).

Not verified on a rebuild yet: B4's M-3 (loading margins) and M-8 (no-JS "!" strip). B4 reported both.

**Cross-reference to I3 (`I3_G3.md`).** I3 has two open IMPORTANT items. They are I3's to track, but both touch binding decisions:
- **Sticky-stage layout shift** on scroll-driven state changes (CLS 0.53 at 1440; s04, s06, s09, s10). This touches AGENTS §8 "no layout shift" and the T3 contract.
- **Controls under 44 px** (B5 `.linkish` step buttons; B4 race dots and coefficient rows). **D12 makes 44 px binding**, so this is also a D-compliance item for G3 sign-off.

I3's backdrop-filter observation matches my I-2; that item is fixed in the 15:30 build (verified above).
