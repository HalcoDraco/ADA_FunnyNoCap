# v2 coordinator decisions (binding unless a validator finds a blocker)

These settle the open questions raised by the Phase 1 agents (plan/T1–T5, R1–R5). Later phases must follow them.

## Structure and copy

**D1. Story and order.**
- Keep v1's 13 scenes s00–s12, in v1 order.
- `V1/story.md` copy stays verbatim: headlines, leads, body and caveats.
- R1's headline treatment is adopted. Each headline keeps every v1 word inside one `<h2>`: a large first part in `ink`, the rest smaller in `ink-2`. Long headlines use the Title scale.

**D2. New words.**
- New words are allowed only as UI micro-copy: button labels, toggle and table labels, "Show the crowd's pick" for no-JS, credit lines, nav labels, skip links and aria text.
- New claims and new numbers are not allowed.
- Builders list every new visible string in `website/COPY_ADDITIONS.md`, and I1 reviews it.

**D3. Nav.** R1's six items:
1. The contest (s00–s04)
2. The idea (s05–s06)
3. The wording (s07–s08)
4. The world (s09–s10)
5. Verdicts (s11)
6. Methods (s12)

- The reader score badge sits in the nav.
- There is no separate highlights block.

**D4. Credits.**
- Each drawing is credited as "Contest {official}", using the official number from `descriptions.json`. Files 644–659 are offset; 774 and 783 keep their own numbers.
- No artist names, since none exist in the metadata.
- Source line: "drawing from the NextML caption-contest dataset".

## Engineering

**D5. Paths and folders.**
- Use `build.assets: 'assets'`.
- Use T1's `renderBuiltUrl` and T1's relativize, lint-digits and package scripts.
- **No folder named `lib`** or any other name the root `.gitignore` bans. Shared reader state goes in `src/state/reader.svelte.ts`.

**D6. Images.**
- WebP only, through `<Image format="webp">` or `getImage`. Never `<Picture>`, never AVIF.
- Sizes: 480 px for all 25 drawings, plus 720 px for 636 and 635.
- Never import images inside Svelte islands; pass the URLs as props.

**D7. Fonts.** T1's three files, declared by hand with `@font-face`:
- Inter latin;
- Inter greek, for ρ, so v1 text stays exact;
- Newsreader latin italic.

**D8. Hydration.**
- Chart islands use T1/T2's `client:near` directive, with `root: document`.
- Islands receive sliced props of about 20 KB or less.
- `facts.json` is never imported inside an island. Pass `{id, display}` pairs instead.

**D9. Motion.**
- Use T3's `src/motion/` API.
- Lenis runs only with a fine pointer and motion allowed. It can be switched off with `setupMotion({smooth:'off'})`.
- Sticky scenes and scroll-linked animation run only at ≥1024 px with motion allowed.
- Horizontal tracks: sticky `translateX` on desktop, native scroll-snap below 1024 px.
- No rotation of text, no bounce.
- The lit paragraph animates colour, not opacity.
- SplitText never touches elements that contain `.fact` spans.

## Visual system

**D10. Colour roles.** T4's table:

| Colour | Role |
|---|---|
| Teal | MiniLM, uniform contests and regime U, "You" |
| Teal ramp | Vote levels |
| Amber | TF-IDF only |
| Violet | Topical; COVID as a pale violet layer |
| Grey | Context |
| Ink plus a text label | Model and winner |
| Dashed `ink-2` | Coin |
| Dotted stroke plus a badge | Post hoc |

**D11. Theme.**
- The viewer owns `<html data-theme>`.
- Sections use `data-tone="cinema"`, which forces dark, or `data-tone="alt"`.
- `.paper` cards stay white.
- Base on `V1/v2/plan/T4_global.css`.

## Quality and process

**D12. Accessibility and no-JS.** R5's plan is binding:
- `no-js`/`js` class swap;
- `<details>` fallbacks for the games;
- every chart server-rendered in the state its h2 claims, with a table view;
- one live region per island;
- touch targets of 44 px, v1's rule, overriding Pablo's 24 px.

**D13. Data.**
- `website/scripts/export_data.py` = `V1/v2/plan/T5_export_data.py`, run against V1.
- Outputs go to `src/data/` (build time) and `public/data/` (lazy: `similarity_636`, `ext_timeline`, `length_by_pool`).
- The 134 facts are copied with their `display` strings verbatim.

**D14. Testing.**
- Use `V1/design/test/check.sh`, extended with T5's patch: `WxH` runs, a JS-off run, and the hidden-text check.
- Run `dist_check.py`.
- Run T3's frame test, `V1/v2/sandbox/T3/test/run.sh`, before each publish.
- Serve a copy of `dist/` under a sub-path; never serve a folder that contains `node_modules`.
- No Playwright and no Lighthouse install.

**D15. Real claude.ai frame.**
- The coordinator published the smoke page "Astro spike" (https://claude.ai/artifact/LZ8wDxh3w1x1nsGmxZkcZQ) with a diagnostics panel. The user has not reported back yet.
- If module scripts turn out to be blocked in the frame, B1 owns the fallback: inline scripts and fonts in a single file.
- Do not block on this; the no-JS path keeps the page readable either way.

**D16. Overrides.** Every departure from `AGENTS.md` goes in `website/OVERRIDES.md`. Start from:
- R1's list, O-1 to O-19;
- T1's, T3's and T5's lists;
- 44 px touch targets;
- the test runner instead of Playwright.

---
# G1 amendments (after I1, I2, I3 reviews: v2/validation/I{1,2,3}_G1.md)

These override earlier entries where they conflict.

## Counts and fact scope

**D1a. Drawing counts.**
- There are 24 distinct drawings: the 22 uniform drawings (which include 636 and 635), plus 774 and 783.
- There are 26 WebP files: 24 at 480 px, plus 636 and 635 at 720 px.
- The export writes the official numbers for 774 and 783. I1 M1 found they were `null`; `contests.csv` gives 774 and 783.

**D2a. Facts shown.**
- `<Fact>` and the s12 index accept only the 102 ids v1 actually uses (`fact_index` "used in").
- The other 29 exported display facts are not rendered unless I1 signs off.
- JS-computed labels keep v1's per-call decimals: port `CW.num(x, decimals)`, not per-type rounding.

## Copy and caveats

**D1b. Qualifiers and caveats.**
- Never demote a qualifier or a caveat. Caveat text is set in `ink`, not `ink-2`.
- In a split headline, a qualifying clause (e.g. s08's "A coin gets 50%.") stays at full weight.
- s09 "How we measured this", with the recall caveat, stays inside the scene, not in the chapter notes.

## Hero moments (one per chapter)

**D17. The moments.** Settles I2 I-5.

| Where | Moment |
|---|---|
| Page hero / s01 | 636 zoom-and-frame: the drawing goes from full-bleed to a paper card (T3 `zoomFrame`). 636 is shown large once, at s01; the page header uses type only. |
| The idea | s05 "381 pools fall into place". The reader's slider guess stays drawn on the chart, the axis never rescales, and 636 gets a ring. This is the only count-up on the page. |
| The wording | s07 families regroup with Flip ("Group by idea"). |
| The world | s09 Magnify, which must end on v1's pp-difference view with its CI. |
| Closing | s11 verdict reveal, a wipe or fade with no 3D flip. It grades only the reader's guesses, never the advice. |

s08 is a scoreboard on v1's percent axis, with the coin as a dashed line at 50%, Clopper–Pearson intervals, and the model's overall rate labelled as such.

## Rejected research proposals

**D18. Do not build these.** Settles I1 B1, I9–I14 and I2 I-6.
- A 2.9k-point s06 cloud: it would need the unsafe raw file. Keep v1's 600 points with 60 allowlisted texts.
- A 635 histogram, a 636 length-decile curve, a funnel.
- New toggles in s05 or s07, a cut switch.
- An s04 reorder or dropped s04 states.
- A post-hoc "rating points" toggle.
- The s06 "22/22" count-up over TF-IDF dots.
- Magnify drawn as stretched stacked bars without the CI.
- A chance-distribution chart, "1 in X" copy, Wilson intervals, the model rescaled to 7 rounds.
- Guess pins or gap shading for categorical guesses (s04, s07, s09). Only s05's numeric guess is drawn.
- A post-hoc badge on the confirmatory coefficient plot.
- Hero number tiles with new labels. Use verbatim story fragments or the lit sentence.
- An s11 tick/cross grid grading the advice.
- Hand-written news-event labels and a new "2016–2024 line" in s10. Annotations and marks only from v1 data.
- Notebook and repo links, if v1 had none. Keep v1's s12 references exactly as v1.
- Formulas in the story.

## CSS, nav and scripts

**D9a. Nav and tokens.**
- The nav is sticky only at ≥900 px, as in v1 (W3_G2 I15).
- Add a separate `--nav-offset` for scroll padding, alongside the nav-bar height `--nav-h`.
- Chart and label text is at least 13 px (v1). Meaningful SVG labels go in HTML, because they shrink with `viewBox`.
- Use the five CSS edits in `I3_G1.md` I-1 when copying `T4_global.css`.

**D8a. One `client:near` directive:** T1's (`src/motion/client-near.ts`), with I3's margin-parsing fix. Do not use T2's version.

**D15a. Boot watchdog (I3 I-2).**
- The inline bootstrap sets `js` and `data-boot`.
- A script-error listener, plus an 8-second watchdog, reverts to `no-js` when modules fail, so the no-JS answers show.
- One `loadData()` helper checks inline JSON first, then `fetch()`.
- The smoke diagnostics print `self.origin`.

**D14a. Tests.**
- `lint-digits.mjs` (T1) is the binding digit lint.
- Use `dist_check.py` without `--strict-digits`, and check links only on resource tags.
- Add I3's `svgtext_probe.js`.
- The G3 checklist is `v2/plan/I3_checklist.md`.

## Packages, files and overrides

**D19. Packages (I2 I-3).**
- B1 may install, inside `website/` only, the AGENTS-approved packages still missing: `@types/d3-*`, `d3-shape`, `d3-array`, `d3-format`, `d3-delaunay` if a hit test needs it, Prettier with its two plugins.
- Nothing else; Playwright and Lighthouse stay excluded.

**D20. Paths.**
- Shared state lives in `src/state/{reader,story}.svelte.ts`.
- Add a lint that runs `git check-ignore` on every file under `website/src`, so ignored names fail.

**D13a. Export portability (I2 I-8).**
- `export_data.py` needs `--v1 <dir>`, with a clear error when it is missing.
- `website/README.md` says the data are exported from the v1 prototype folder (OV-24).
- The exports are committed, so builds need no Python.

**D16a. Overrides list.** `OVERRIDES.md` starts from I2's `v2/plan/OVERRIDES_draft.md` (OV-01..35).

---
# G2 amendments (after I1_G2, I2_G2; I3_G2 is still pending and will be appended)

## D21. Tone table (binding; settles I2 G2 I-1)

| Scene | Tone |
|---|---|
| Header hero | cinema |
| s00 Duel | cinema |
| s01 The Reaper | Section is light, but the zoom stage is dark: X2's black stage, where the white page folds into the 636 card. Never white-on-white. |
| s02, s03, s04 | light |
| s05 | cinema opener band (kicker + headline), then a light body |
| s06 | light. Never `alt`: the amber ramp fails on `surface-2`. |
| s07 | cinema opener band, then a light body |
| s08 | cinema (game room) |
| s09 | cinema opener band, then a light body |
| s10 | alt (extension) |
| s11 | cinema for the board and the score, then light for the limits |
| s12 | light |

The nav must be dark over cinema sections at load, which fixes I2's MINOR.

## D22. Visual weight (settles I2 G2 I-5)

- **Main figure size.** On desktop, each scene's main figure fills the wide measure (68rem) and is at least 55svh tall.
  - The main figures are s00 duel cards, s01 636 card, s04 spotlight, s05 strip, s06 cloud, s07 lab, s08 scoreboard, s09 Magnify, s10 timeline and s11 board.
  - On phones they use the full width.
- **Headline scale.** A scene whose main figure must appear in its first screen uses the Display scale for its headline, not Hero. Only the page header uses Hero.
- **No small grey charts.** Context grey is for context marks only. The focus series uses its role colour at full strength, and empty fields are not allowed beside a chart: use the split layout.
- **Build order.** Builders build their signature moment first: s01 zoom, s05 drop, s07 Flip, s09 Magnify, s11 reveal.
- **G3 frames.** G3 reviews start, middle and end frames of each signature moment.

## D23. Fixes from I1 G2

**s11 key line.** Keep v1's inline key line (`s11.html:19-73`). Baseline numbers (Coin 50%) and the reader's or model's numbers have the same size and weight, and "(extension)" is never shrunk.

**s10 caveat.** It stays at v1's position, after the regime-forest and shortlist tiles (`story.md:277`). It is not moved above the timeline and not duplicated. The extension ribbon text at the top stays as in v1.

**s06 state-3 table.** The headers say MiniLM values are "after length and predictability controls" (v1 `s06.js:392`). The word-overlap value is labelled the median across pools.

**s05 readout.** It prints official contest numbers, from `contests.csv`/`descriptions.json`, for the 13 offset files.

**Headline scales.** The s05 headline rest is `full`, and the s03 headline uses the Title scale.

**Emphasis.** `**…**` is used only where V1/`story.md` already has it. B1's build emits `EMPHASIS.md`, listing every emphasised span per scene, for G3 review.

**Approved strings.** All X1 §9, X2 §8 and X3 §8 strings are approved, except the s06 table headers (fixed above). I1's conditions apply:
- "Vertical position carries no data." only on single-lane strips;
- "Show the crowd's pick" is allowed in the s07 "!" duel;
- the s04 table rows follow I1_G2.

## D24. Parity restorations (I2 G2 I-6)

Restore these v1 behaviours:
- the s10 step buttons and the s10 focus auto-select;
- the s07 "!" round counter;
- the s03 number tick (not a count-up moment).

## D9b. s09 tiles

The s09 tile row is a native horizontal scroller at every width, with Previous/Next buttons and arrow keys. This amends D9, and OV-45 is accepted.

## D25. I3 G2 fixes (B1 owns all four)

- **I-1. No JPEG or PNG in the artifact.** `package-artifact.mjs` must fail on any `.jpg` or `.png`.
- **I-2. Narrow `data-datum`.**
  - Put `data-datum` only on the element that holds the number, never on a `<p>` or a container.
  - The lint must reject `data-datum` on a block or container element.
  - Fix the `Axis` and `VoteBar` primitives to match.
- **I-3. Axis ticks at 390 px.** The shared `Axis` hides alternate ticks below about 440px, using a container query. Add `label_overlap_probe.js` to the test runs.
- **I-4. Test runner.** The `CLICKS` fix for SVG `role=button` from `v2/sandbox/I3/test/run_chrome.mjs` goes into `v2/test/`. Copy `I3/test` probes there.

The amber density ramp may never sit on `alt`, a tile or a cinema figure tile.

## D15b. Real claude.ai frame: verified (14 Dec, the user opened the smoke artifact)

The smoke artifact was checked in the real claude.ai frame. Every item worked:

- the inline script;
- the Astro module scripts;
- the fonts (Inter and Newsreader);
- the Svelte island with `client:near` and the relative `fetch`;
- ScrollTrigger.

The frame origin is `https://<slug>.frame.claudeusercontent.com`, which is not opaque.

Decisions that follow:
- No single-file fallback is needed.
- Keep the D15a watchdog as a safety net.

## D22a (G3)

- The s04 and s06 main figures at about 687px wide are accepted as an exception to D22's full-wide-measure rule (I2 G3 MINOR).
- The page-length target after centring the prose and trimming the padding is ≤42 screens at 1440×900 (I2 G3 I-1).
- WideScrolly for s09 and s10 is accepted, recorded as OV-46+.
- **D22b. Page length.** About 49 screens at 1440 is accepted. Most of the length is the s07, s09 and s10 scroll steps, with v1's copy kept verbatim, so nothing is cut just for length. This relaxes D22a's target of ≤42 screens.
- **s01 start frame.** Settled. B2's build keeps the h2 and the Lead readable from frame 0, with the sheet only over the card's column. The 8-run matrix passes.
