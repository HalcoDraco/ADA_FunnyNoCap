# OVERRIDES: v2 departures from `AGENTS.md`

`AGENTS.md` sets the stack and design. The team brief for v2 (rebuild the v1 prototype "What makes a caption
win?" in this stack, delivered as a claude.ai artifact) wins where the two conflict, and every such
departure is recorded here (AGENTS preamble, D16).

Started from I2's draft (`V1/v2/plan/OVERRIDES_draft.md`, gate G1, OV-01 to OV-35) and the coordinator's
decisions D1–D20 (`V1/v2/DECISIONS.md`, including the G1 amendments). B1 resolved the three pending
items (section E) and added OV-36 to OV-51 (OV-39 to OV-45 from X1_system.md §10, OV-46 to OV-51 from I2 G3). Owner: B1. Builders propose new entries through `NOTES.md`.

Every entry cites its AGENTS rule (`A§section:line`) and its authority:
- the user/BRIEF, which wins over AGENTS;
- a coordinator decision (D#);
- a hard artifact constraint.

**Status:**
- **adopt:** a real override.
- **tighten:** stricter than AGENTS, so not a conflict; listed so nobody "fixes" it back.
- **clarify:** compatible with AGENTS, but the reading needs recording.

## A. Scope and content (the user's rules win)

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-01 | A§2.5:33, A§5:142, A§6:188: only the 22 study drawings; results for the 22-drawing window | Chapters 0–2 on all 381 pools; Chapter 3 core on the 22 uniform contests; extension on 378 contests, 2016–2024. 24 distinct drawings ship: 22 uniform, 774 and 783. 636 and 635 also ship at 720 px. | BRIEF scope | R1 O-1, T1, T5 A6.5 | adopt |
| OV-02 | A§2.5:33 "no raw caption tables" | The 60 allowlisted captions of `similarity_636_safe.json` and the captions already in v1's data files ship as in v1. Nothing else: the full similarity pool is never read (T5 A1). | BRIEF | R1 O-17 | adopt |
| OV-03 | A§9:495–504 default outline (highlights, sample, "What travels") | v1's 13 scenes s00–s12, in v1 order. No highlights block: s02 takes the highlight *form*, s11 the highlight *content*. | BRIEF, D1 | R1 O-2 | adopt |
| OV-04 | A§7:243–244: headlines of 2–7 words ending in a period; leads of at most 2 sentences | `story.md` copy is verbatim. Two-tone `<h2>`: a lead part in `ink`, the rest in `ink-2`, Title scale when long. The first ≤2 sentences use the Lead style, the rest Body. The h1 and s00 keep their "?". | BRIEF, D1 | R1 O-3, O-4 | adopt |
| OV-05 | A§7:246–247: follow 636; other drawings only where the notebook uses them | v1's drawings stay: 635/654/659 (s00), 649/774/783 (s07), the s08 pairs and the 22 week tiles (s09). The 613 family is labelled "illustration · uneven-exposure contest". | BRIEF | R1 O-5 | adopt |
| OV-06 | A§6:194–219: claims stay inside `results.ipynb` (Ch3 ≈2.6 %, 1.4 pp, 22 drawings) | The extension and the website recomputations come from v1's `facts.json` sources (Chapter 3 extension notebook, `reports/`). They are labelled "extension" or "website recomputation" everywhere, and post-hoc items carry the badge. | BRIEF rule 4 | R1 O-12 | adopt |
| OV-07 | A§9:477–493: default figure treatments 04 (deciles), 07 (635 drag histogram) and 08 (cut switch) | v1 interaction parity: s05 keeps the 381-dot strip, s06 the three-caption image-fit list, s07 the family tabs. There is no grouping-cut switch and no 635 histogram, because those would need data and caption texts v1 does not ship. | BRIEF "every v1 interaction", "no new captions" | R1 O-13 | adopt |
| OV-08 | A§7:268: five nav chapters | Six: The contest (s00–s04), The idea (s05–s06), The wording (s07–s08), The world (s09–s10), Verdicts (s11), Methods (s12). The v1 reader badge sits in the nav. | D3 | R1 O-11 | adopt |
| OV-09 | A§6:233–234: credit by official contest number plus artist | "Contest {official}" from `descriptions.json`: files 644–659 are offset; 774 and 783 keep their numbers (`reports/ch3_extension/contests.csv`). Source line: "drawing from the NextML caption-contest dataset". No artist names: no metadata exists after contest 575. | D4 | R1 O-15, T5 A6, R5 §2 | adopt |
| OV-10 | A§6:235–236 team from the root README; A§9:503 notebook and repo links | Team names exactly as in v1's credits. "results.ipynb in the project repository" with no URL. | v1 decision of 14 Dec, BRIEF rule 6 | R1 O-16 | adopt |
| OV-11 | A§6:227–229: jargon goes to footnotes | v1 copy is kept, including the s03 glossary's "pp, ρ, likely range and post hoc". The body text already says "correlation". | BRIEF, D1 | I2 | clarify |
| OV-12 | A§7:251: no modals or banners | The provenance popover is a non-modal `role="dialog"` (Esc closes it, focus returns). The extension ribbon is a label badge, not a banner. | v1 function kept | R1 O-10 | clarify |
| OV-13 | A§7:251: no decorative illustrations | Not a conflict. v1's doodles, face stamps and girders are dropped. Listed so nobody restores them as "v1 parity". | AGENTS | R1 O-18 | clarify |
| OV-14 | A§8:409–411, A§8:406: never rotate text; no overshoot | v1 motions replaced: the `rotate(-6deg)` stamps (s00, s07, s08) become scale 0.92→1 plus opacity. The s11 3D `rotateY` flip becomes a `clip-path` wipe. The `scale(1.18)` dots in s10 become an opacity fade. Same interactions, new motion. | AGENTS plus D9 | T3 O-4 | tighten |

## B. Delivery: claude.ai artifact (hard constraints)

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-15 | A§2.4:30–31, A§3:59: static files for GitHub Pages | The deliverable is a claude.ai artifact (`publish_files`, by the coordinator only). No Pages, deploy or commits. `npm run build:pages` stays available for later. | BRIEF | R1 O-7, T1 | adopt |
| OV-16 | A§4:118–121: `base` from `BASE_PATH`; `url()` on `BASE_URL`; implicit `_astro/` | `build.assets: 'assets'` (claude.ai refuses paths starting with `_`). `base: '/'` plus the post-build `scripts/relativize.mjs`. `vite.experimental.renderBuiltUrl` gives relative chunk preloads. `url()` resolves against `document.baseURI` when the base is `/`. | artifact constraint, D5 | R1 O-6, T1 §0, §8 | adopt |
| OV-17 | A§10:520–521: `<Picture>` with AVIF/WebP | `<Image format="webp">` or `getImage()` only. Never `<Picture>`, never AVIF (AVIF blocks sharing outside the organisation). | artifact constraint, D6 | R1 O-8, T1, T5 A6.6, R5 | adopt |
| OV-18 | A§7:257–260: dark sections via `data-theme="dark"` | The viewer owns `<html data-theme>` (light, dark or absent). Sections use `data-tone="cinema"` (forces dark) or `data-tone="alt"`. `.paper` stays white. | artifact constraint, D11 | R1 O-14, T4 §2 | adopt |
| OV-19 | A§9:454: `client:visible={{ rootMargin: "200px" }}` | Custom `client:near` (an IntersectionObserver with `root: document`, plus a scroll fallback). `rootMargin` is ignored in a cross-origin iframe (tested by T1 and T2). `client:load` only for the nav badge and, if above the fold, the s00 duel. | D8 | T1 §8, T2 §0 | adopt |
| OV-20 | A§8:390–393: Lenis always on, with `anchors` and the nav-height offset | Lenis runs only for `(pointer: fine) and (prefers-reduced-motion: no-preference)`, and can be switched off with `setupMotion({smooth:'off'})`. Lenis gets `anchors: false` and our own handler, which opens `<details>` and moves focus. The offset comes from CSS `scroll-padding-top` (a Lenis offset doubled it in T3's test). | D9 | R1 O-19, T3 O-1, O-2 | adopt |
| OV-21 | (none) | Auto-sized frame guard: if `innerHeight > 2.5 × screen.availHeight`, set `html[data-frame=autosized]`, with no Lenis and no tall scenes. | artifact-only addition | T3 O-5 | adopt |
| OV-22 | A§8:377–380: `matchMedia (min-width:1024px)` for choreography | CSS `position: sticky` stages are also limited to ≥1024 px with motion allowed. v1 used 900 px. The nav stays sticky from 900 px (OV-33). | D9 | T3 O-3, R5 G4 | tighten |

## C. Data pipeline

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-23 | A§5:130–133: the export mirrors the notebook through `src.models.*`, in the analysis venv | `scripts/export_data.py` (= `T5_export_data.py`) converts v1's validated data through v1's own `trim_data.py`. It recomputes nothing, needs no venv (stdlib), and reads the analysis repo only for the `execution_summary.json` cross-check. | BRIEF "same numbers as v1", D13 | T5 A6.1 | adopt |
| OV-24 | A§1:19–20, A§11:555–557: nothing may depend on one machine | **I2:** the export needs `--v1 <ch3_website_artifact>`, a folder outside any git repository. Builds and `npm run check` do not need it, because the exports are committed. Regenerating the exports is possible only on a machine that has V1. `website/README.md` must say so. | consequence of OV-23 | I2 | adopt (record) |
| OV-25 | A§5:135–137, A§5:149: `facts.json` as `{value, of, source}`; formatting in `format.ts`; 4 significant digits | 134 facts with v1's `display` strings copied verbatim, `value` not rounded, `source` = `source_file · locator`, plus `branch`, `post_hoc` and `caveat`. Prose renders `display` only. `format.ts` is used only for chart ticks and tooltips. | BRIEF rule 3 ("same text"), D13 | R1 O-9, T1, T5 A4, A6.2 | adopt |
| OV-26 | A§5:155–156: new numbers are marked `"new": true` | The labels "website recomputation", "extension" and "post hoc" replace `"new": true`, as in v1. | v1 provenance | R1 O-9 | adopt |
| OV-27 | A§5:140–141: `public/data/cartoon-<id>.json` | v1's snake_case names. Lazy files: `similarity_636.json`, `ext_timeline.json`, `length_by_pool.json`. | D13 | T5 A6.3 | adopt |
| OV-28 | A§5:144–145: the manifest has the git commit | V1 is not a git repository, so the manifest has the SHA-256 of every input plus `notebook_sha256`. No timestamps. | T5 | T5 A6.4 | adopt |

## D. Fonts, accessibility and testing

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-29 | A§7:316–319: import `opsz.css` / `opsz-italic.css`; A§10:519: two families, Latin subset | Three files, declared by hand with `@font-face` pointing into Fontsource's `files/`: Inter latin opsz, **Inter greek opsz** (so ρ in v1 copy renders in Inter) and Newsreader latin opsz italic. Inter is preloaded. Still two families. | D7 (v1 text exact; 256-file cap) | T1 §0.5, T4 §3 | adopt |
| OV-30 | A§9:470, A§10:513: targets ≥24 px | Buttons and pills ≥44×44 px (v1 rule). Chart hit areas ≥24 px. | D12 | R5 G5 | tighten |
| OV-31 | A§11:538–542: Playwright screenshots | v1's CDP runner (`design/test/check.sh` + `run_chrome.mjs`, with T5's patch): `WxH` runs, `:rm`, the four theme states, `:nojs`, and the hidden-text probe, served under a sub-path. No Playwright and no browser download. **Look at the PNGs.** | D14 | T5 B1 | adopt |
| OV-32 | A§10:522: Lighthouse targets | No Lighthouse install (D14). The binding automated proxies are R5 items 20 and 23 (CDP LCP/CLS/INP proxy). Lighthouse runs only by hand in Chrome DevTools, if at all. | D14 | R5 item 24 | adopt |

## E. Resolved at the start of Phase 3 (were pending at G1)

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-33 | A§7:266: sticky local nav | The nav is sticky only from 900 px, as in v1 (W3_G2 I15). Below 900 px it sits in normal flow. `--nav-h` is the bar height (56 px); `--nav-offset` is the sticky offset (0 below 900 px, `--nav-h` above) and feeds `scroll-padding-top` and the sticky stage tops. | D9a | I2 I-2, I3 I-1 | adopt |
| OV-34 | A§3:69–73, A§11:563: approved D3 modules, `@types/d3-*`, Prettier | Installed locally in `website/` (approved packages, not an override): `d3-array`, `d3-shape`, `d3-format`, `@types/d3-{scale,array,shape,format}`, `prettier` + `prettier-plugin-astro` + `prettier-plugin-svelte` (`.prettierrc.json`). `d3-delaunay` is **not** installed: hit tests use R5 G5's linear nearest-point search within 24 px (≤600 points). | D19 | I2 I-3 | clarify |
| OV-35 | A§4:91, A§11:558–559: `website/README.md` | Written: Node from `.nvmrc`, `npm ci`, the export note from OV-24, build, artifact packaging, tests. | D13a | I2 | clarify |

## G. Added in Phase 3 (B1)

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-36 | A§7:330 chart text ≥12 px | Chart and label text ≥13 px (v1 rule), `--text-chart: 0.8125rem`. Meaningful SVG labels live in HTML, because SVG text shrinks with `viewBox`; `svgtext_probe.js` checks the rendered size at 390 px. | D9a, I3 I-5 | I3 | tighten |
| OV-37 | A§2.1, A§5:135: every number from `facts.json` | Only the 102 fact ids v1 renders (`src/data/fact_index.json`) may be rendered. `src/data/fact_ids.ts` (generated by the export) types them; `fact()` and `lint-digits.mjs` fail on any other id. The other exported facts need I1 sign-off via `COPY_ADDITIONS.md`. | D2a | I1 I1 | tighten |
| OV-38 | A§8:420–421 lit paragraph "scrubbed colour/opacity"; A§8 count-up | The lit paragraph toggles `[data-on]` per phrase and CSS owns the colour (theme-safe: GSAP cannot tween `var()` colours). The count-up animates an `aria-hidden` ghost; the fact span is never rewritten (R5 G7). Used only in s05 (D17). | D9, D17 | I3 M-8, T4 flag 3 | clarify |
| OV-39 | A§9:448–451 (D3 computes, Svelte renders; examples assume a `viewBox`) | Plot SVGs carry no `viewBox`: marks use % coordinates in a fixed-height area, paths sit in an inner `0 0 100 100` box with non-scaling strokes, all text (ticks, labels, tooltips) is HTML, bars and columns are HTML. Fixes SVG text shrinking by construction. | X1 §5.1, I3 I-5 | X1 | clarify |
| OV-40 | A§7:273–274 footnotes: superscript numbers to chapter notes | No superscripts. Each scene ends with v1's "Sources for this section (n)" (`Sources.astro`); caveats and method text never move there (D1b, I1 I5). | X1 §3.10 | X1 | adopt |
| OV-41 | A§7:271–272 emphasis paragraphs (body `ink-2`, key phrases `ink`) | Opt-in only (`<Prose lit>`), at most one per chapter, never on a caveat or on s11. Default body is `ink`. | I1 I6, X1 §0.3.7 | X1 | adopt |
| OV-42 | A§7 secondary text for labels | Badges ("post hoc", "website recomputation", "extension" …) use `ink` text: labels that flag a caveat are not demoted. | D1b | X1 | tighten |
| OV-43 | A§9:469–473 "everything works with keyboard" | Prose facts are not tab stops (`tabindex=-1`, v1 rule W3_G2 I8). The keyboard path to provenance is each scene's Sources list plus the s12 index `<button>`s. | v1, X1 §4.1 | X1 | adopt |
| OV-44 | A§8 count-up "tween on enter" | One count-up only (s05 tally), played after "Lock in my guess" / "Skip", not on scroll (`scripts/countup.ts playCountUp`). | D17 | X1 §0.3.8 | tighten |
| OV-45 | A§2.1 digit rule | Besides `<Fact>`, two lint exemptions: `data-datum` (numbers from export JSON or computed from it at v1's decimals: ticks, vote counts, credits, tooltip values) and `data-nolint` (structural UI digits only). Typed digits elsewhere fail `lint-digits.mjs`. Story strings must be verbatim v1 copy (`lint-story.mjs`). | X1 §0.3.1, §8 | X1, B1 | clarify |
| OV-46 | A§9:477–493 default figure treatments 02 (exposure dots), 06 (decile curve + "22/22"), 11 (22-week timeline with news events), 12 (two steps) | v1's own figures replace them: s04 spotlight states, s06 four-state similarity chart, s09 vote mix / Magnify / per-contest strips with v1 data only, s10 extension timeline. No hand-written news-event labels. | BRIEF (same story, every v1 interaction), D18 | I2 G3 I-5 | adopt |
| OV-47 | A§9:482 figure 01 (hero: 636 on a paper card with three captions); A§8 zoom-and-frame from the hero | The page header is type only; 636 is shown large once, in s01, with the zoom-and-frame moment on a dark stage inside a light section. | D17, D21 | I2 G3 I-5 | adopt |
| OV-48 | A§7:255 a credit line beneath each cartoon | Thumbnails (`CartoonCard size="thumb"`, s09 tiles, s00 summary) carry only "Contest N" in their label; the full credit line ("Contest N · drawing from the NextML caption-contest dataset") appears where the drawing is shown at card size. | D4, X1 §3.8 | I2 G3 I-5 | adopt |
| OV-49 | A§7:257–260 light/dark rhythm per section (`data-theme="dark"` sections) | Tone is set per block: a scene's head, stage, body and tail each carry `data-tone` (cinema/alt/default), e.g. cinema opener bands over light bodies (s05/s07/s09) and s11's cinema board with a light tail. | D11, D21, X1 §0.3.4 | I2 G3 I-5 | adopt |
| OV-50 | A§8:371–372 scrollytelling: text steps scroll over a sticky graphic | s09 and s10 (WideScrolly): the figure needs the full wide measure, so the step triggers are hidden markers and each step's verbatim v1 text is cloned into the stage caption; the steps stay in the DOM for no-JS, reduced motion and screen readers, and every state stays reachable by a button. | D22, X3 | I2 G3 I-5 | adopt |
| OV-51 | A§8:428 horizontal track: sticky `translateX` on desktop, scroll-snap on mobile | The s09 tile row is a native horizontal scroller at every width, with Previous/Next buttons and arrow keys. | D9b | R4 A9, I2 G3 I-5 | adopt |
| OV-52 | A§2.1 / A§6 (copy verbatim from v1; numbers from the export); A§2.4 never merge | After the merge of `zhihao/p3-integration` (46f8408, done at the user's request, overriding "never merge"), the merged `../results.ipynb` and `../reports/` are the source. `scripts/p3_update.py` (stdlib) reads them without recomputation and cross-checks report values against the numbers the notebook prints; new story copy lives as `- ` bullets of `STORY_P3.md` (`lint-story.mjs` accepts them as `p3_story`). New facts are prefixed `p3_`; facts built for v1 from raw data are re-pointed to the `website/src/data/` or `public/data/` file that holds them and flagged `new: true`. | User (15 Dec: take over the P3 handoff) | `docs/P3_HANDOFF.md` | adopt |

## H. Sketchbook edition (user, 16 Dec 2026)

The user asked for a design "closer to the caption contest": more sketchy and more colourful, keeping the premium
feel and changing no animation. Motion code, keyframes and durations are untouched; the changes live in
`src/styles/global.css` (tokens, components, section 7) plus small scoped edits in s02, s08 and s11. Code
comments cite the whole group as OV-53.

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-53a | A§1:14 visual bar "Apple product pages"; A§2.10:42 no borrowed branding | The story is dressed as a contestant's desk; layout, scale, spacing and motion stay. Warm paper surfaces with a faint grain, ink-blue bands instead of black, brushed paper edges where a band meets paper, pencil outlines behind tiles. No magazine logo, Irvin/Caslon or masthead look: headlines use Newsreader roman (already in the stack), notes use Caveat. | User | — | adopt |
| OV-53b | A§7:248–251 restraint: one accent per view; no decorative illustrations | A small layer of drawn marks: the red-pencil loop around "win?", pencil underlines under kickers and the current nav chapter, a pencil dash above bridges, the band edges and the grain. All are CSS masks (on pseudo-elements) or background images from inline data URIs: no requests, nothing added to the DOM, never on top of data. Each scene's handwritten note takes one colour (`--accent`) from the advice it tests: short = amber, original = coral, wording = blue, news = green. | User | — | adopt |
| OV-53c | A§3:57 fonts row (Newsreader italic only); A§3:67 approved packages; A§7:253–254 "everything else is set in Inter"; A§7:316–318; A§10:519 "two font families … preload the Inter file" | Three families. Newsreader **roman** (`newsreader-latin-opsz-normal.woff2`, 132 KB, preloaded next to Inter: the h1 uses it) for h1–h3, headlines, stat values, the big figures of s00/s05/s07, and the nav and footer titles. **Caveat Variable** (`@fontsource-variable/caveat`, latin wght file, 75 KB, OFL-1.1, not preloaded) for kickers, option letters and verdict numbers. Captions stay Newsreader italic in quotes; body, UI and chart text stay Inter. | User (approved Caveat when asked, A§2.7) | — | adopt |
| OV-53d | A§7:324–326 type scale weights and tracking (Hero 700/−0.035em, Display 650/−0.03em, Title 600/−0.02em) | Serif cuts at the same sizes: Hero 600, line height 0.98, −0.028em; Display 560, 1.02, −0.022em; Title 560, 1.12, −0.012em; soft rests 400–420. The opener eyebrow is a stamped uppercase label at 13 px. | User | — | adopt |
| OV-53e | A§7:280–297 colour tokens | Paper and ink: surface `#FBF7EF`/`#121419`, surface-2 `#F3EBDD`/`#1C1F27`, ink `#221E19`/`#F2ECE0`, ink-2 `#675E52`/`#A9A397`, link `#2A4A9E`/`#9DB6F2`, grid `#E6DDCD`/`#282C36`, axis `#C8BCA8`/`#464B57`, context `#B1A898`/`#62666F`, diverging midpoint `#E3DACB`/`#34383F`. Cinema blocks are ink blue (surface `#17203A`, tiles `#222C4A`). series-1 and series-3 unchanged; series-2 amber deepened to `#BC7126` (light) for 3:1 on the cream tile; the TF-IDF quintile ramp re-stepped for the new surfaces in both modes. Checked with the dataviz validator (all pairs: CVD, normal vision, contrast) on both surfaces of each mode and on the ink-blue surfaces; text pairs pass WCAG AA (ink-2 ≥ 4.5:1 on every surface and card wash). | User ("not only grey scale") | — | adopt |
| OV-53f | A§7:309–310 no added colours; text in `ink`/`ink-2` | Non-data colours, never used for marks: `--pencil` (hero loop, nav progress line, current-chapter underline), `--marker` (selected pills and segmented controls, text selection), four card washes `--wash-short/original/wording/news` and their note inks `--hand-*` (≥ 4.8:1 on paper). Chart colours are unchanged in number and role. Coloured text is limited to the handwritten notes and links. | User | — | adopt |
| OV-53g | A§7:262 tiles "radius 28px, surface-2, no heavy shadows"; A§7:255 paper cards; A§7:266–267 nav | Tiles keep `surface-2` with a hand-cut asymmetric radius and an offset pencil outline. The s02 advice cards and s11 verdict cards are pastel index cards, light in both themes like the drawings. Cartoon paper cards stay white with the hairline edge and gain a soft paper shadow. Buttons get a 1.5 px ink border and a flat offset shadow. The cinema nav is 95 % opaque (was 88 %) so it reads ink blue over the paper at the top. | User | — | adopt |

## I. Tips edition (user, 18 Dec 2026)

A review of the whole story by a teammate: every chart readable on its own, one word per concept, no answer given
away early, one look for every visitor. Code comments cite the group as OV-54. The copy is in `STORY_P3.md`
("Tips edition"), the strings inside components in `COPY_ADDITIONS.md`.

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-54a | A§7 light/dark rhythm; global.css followed the system theme | The page is light for everyone. A sun/moon button in the nav switches to dark; the choice is kept in `localStorage`, written only after a click (no cookie, no tracking). | User | — | superseded by OV-59a (no button, light only) |
| OV-54b | OV-53a paper surfaces with a faint grain | The light paper is crumpled: one seamless 44 KB tile (`scripts/paper_texture.py` → `src/assets/paper.webp`), visible on the page background only. Tiles, ink bands and the dark theme keep the plain grain, so charts stay calm. | User | — | adopt |
| OV-54c | I3 M-6: no favicon | A tab icon, inline as a `data:` URI, so it still costs no request; `dist_check.py` accepts only that form. | User | — | adopt |
| OV-54d | OV-53c Caveat for kickers and option letters only; A§8 "never rotate or skew text" | "Tip one … four" are large handwritten numbers. The keyword of each tip is drawn as the tip says, in its question card, headline and verdict: **short** squashed, **original** handwritten, **Polish** highlighted, **news** as a generic newspaper nameplate in Newsreader (no magazine's lettering). Static look only; the text stays plain. | User | — | adopt |
| OV-54e | A§7:273 nav chapters "The contest · The idea · The wording · The world · Methods" | The four tips are four chapters: The length (s05), The idea (s06), The wording (s07, s08), The news (s09, s10). "Tip" replaces "advice", which has no plural. | User | — | adopt |
| OV-54f | A§7 colour roles: `series-1` = focus | Teal means one thing in the analysis charts: the even contests. The reader is the blue pen (`--link`), highlights and the model are ink. The three-step vote ramp is unchanged. | Review | — | tighten |
| OV-54g | A§9 figure 02 exposure; OV-46 | The last state of the exposure chart is the notebook's own figure (cell 15): Gini index and correlation ρ of every contest by contest number, appearing from the oldest to the newest with the scroll, and going back with it. It replaces the histogram of correlations; "Rating by number of votes" is removed, because the same point is made there. | User | — | adopt |
| OV-54h | D17 interaction of s05 | Drag, lock in, compare, try again; nothing locks. The "Longest / Shortest" switch is removed. Hovering an even contest shows its drawing and a typical long caption, chosen by rule (`scripts/ch0_export.py`): in the longest tenth, the rating closest to that group's median. | User | — | adopt |
| OV-54i | — | Running text, notes and checklists share one centred column (`measure center`); headlines stay on the page's left edge and figures keep the wide measure. | User | — | adopt |

## J. Pablo's review (user, 18 Dec 2026)

Changes Pablo asked for after the tips edition. Code comments cite the group as OV-55.

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-55a | A§2.5 / A§5 "only the 22 study drawings" ship | The family gallery shows each audited family's drawing, so 18 more drawings ship (42 in all), resized to 480 px by `scripts/review_drawings.py` from `data/raw/course/images/`, with official numbers from `reports/ch3_extension/contests.csv`. Re-run the script after any `export_data.py` run. | User | — | adopt |
| OV-55b | A§7 light/dark rhythm: dark sections for "the game" | s08 (the rematch) is the light closing block of the wording chapter with a Title-size headline, not a dark band that reads as a new chapter. | User | — | adopt |
| OV-55c | — | The coefficient chart in s07 is a sticky scene on desktop (A§8): scrolling switches it from the even to the uneven contests at the scene's halfway line; the pills still work, and below 1024 px or with reduced motion only the pills switch it. | User | — | adopt |

## Ch3 plain rewrite · s09 main flow (user, 18 Dec 2026)

s09 retold for a reader who never saw the analysis: one message ("news jokes don't score higher, but they divide
opinion"), one word per idea (OV-54), the method and its takeaway visible. Code comments cite the group as OV-56.

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-56a | A§6 "Jargon goes to footnotes"; A§9 number formats (pp) | In s09's main text the vote-share gaps read "per 100 votes" / "in every hundred votes", from display-only fact variants `a7_extreme_gap_pp_v100` and `a10_636_extreme_gap_pp_v100` (same sources and cross-checks as the pp facts, unit-less display). SD, pp, "split", "plain", "topical", "matched", "lexicon", "precision", "recall" stay out of the main text (tables, axis notes and tooltips keep the units). | User, 18 Dec | — | adopt |
| OV-56b | A§6 "Examples follow a stated rule" | The example cards add one plain, neutral line per topic on the news behind it (a map in `S09News.astro`, no digits, reviewed by the team), an "Examples" label and the selection rule under the cards. | User, 18 Dec | — | adopt |
| OV-56c | NOTES §6 "SSR chart in the state its h2 claims"; D17 Magnify as the chapter hero | The key visual is "Every contest": two panels with the same layout, one dot per contest, score difference and extra strong reactions, sides labelled in words. It is the SSR / no-JS state and stays the default on phones and under reduced motion; on desktop the scroll still starts on the vote mix. The week tiles show only with the vote mix and Magnify. Step 3 now shows all contests, not the Reaper. | User, 18 Dec | — | adopt |


## K. Divided votes, voting methods, a simpler s10 (user, 18 Dec 2026; merged onto the Ch3 plain rewrite)

Changes Pablo asked for on 18 Dec, applied on top of the Ch3 plain rewrite (OV-56 to OV-58) when the two were merged.
Code comments cite the group as OV-59. The copy is in `STORY_P3.md` (plain-rewrite bullets reworded in place, new
strings under "Divided votes and voting methods"), the strings inside components in `COPY_ADDITIONS.md` (D1–D16).

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-59a | A§7 light/dark rhythm; OV-54a theme button | The page is light only: no theme button, nothing stored, and neither the system setting nor a `data-theme` set from outside changes it. The ink-blue cinema bands stay and still use the dark half of each `light-dark()` token pair. The browser runs no longer need dark variants. | User | — | adopt |
| OV-59b | A§6 Chapter 3 "votes are slightly more divided"; the vocabulary of OV-56a, OV-57c and OV-58a | The finding has one name, **divided votes** (verb: "divide the crowd"), defined once in s09 "Result two": fewer of a caption's votes in the lukewarm middle ('somewhat funny'), more at the two ends ('funny' or 'not funny'), against ordinary captions with the same average score. It replaces the plain rewrite's "divides opinion" and "strong reactions"; the numbers keep the rewrite's "per 100 votes" displays. Reader-facing text, charts, the check data (`ch3_checks.json`, set in `p3_update.py`) and the glossary never call it "split", "extreme votes", "strong reactions", "polarized" or a "trend". The definition counts votes, not people (A§6), so "More people react strongly" is gone. File, key and fact names keep their old words; the Team credit stays verbatim from the root README. | User | — | clarify |
| OV-59c | OV-50 "every state stays reachable by a button"; OV-58b three pills and step buttons | The s10 period chart has no view pills and no step buttons; its one control is the COVID toggle "Leave COVID jokes out" (`aria-pressed`, states 2 and 0). The chart stays at full strength: the COVID-year state outlines that row instead of fading the others. At `full` the scroll steps still drive the three states and the stage caption shows the matching step; elsewhere the caption stays empty, so the steps read as plain text under the chart. The outline is a scroll-only emphasis. s09 keeps its pills and step buttons. | User | — | adopt |
| OV-59d | OV-58b finalist rings | The finalists chart is removed (`sections/s10/Finalists.astro` deleted). The editors' result stays in words: the s10 headline, the "Editors almost never pick them." finding (text only) and Verdict 4's key line and gauge. `src/data/ext_finalists.json` stays (the export still writes it) but is no longer imported; the three facts only the chart used drop out of `fact_ids.ts`. | User | — | adopt |
| OV-59e | A§6 jargon goes to footnotes and methods; A§2.1 no hand-typed statistics; OV-58b voting regimes in Technical details | The reader sees "voting method", never "regime", with four plain names: Even voting, Mildly adaptive, Strongly adaptive, Floor and boosted top (`src/sections/s10/voting.ts`). A paragraph before the s10 charts defines them, pointing back to the even and uneven contests of the start, and says "floor and boosted top" is our reading of the vote counts. After the period chart a paragraph says why the method matters, and "Divided votes under each voting method" (bars like the kinds chart, with a table view) moves out of Technical details into the main text. The codes U/A1–A3 are gone from the page; algorithm names and the Gini check appear only in Methods. The per-method values are chart data only, never typed into copy. Pablo's "era" reads "period", the plain rewrite's word for the same thing. | User | — | adopt |

## F. Considered and NOT overrides (do not record)

- **R4 A9, native horizontal scroll on all widths.** Rejected by D9 at G1, then adopted for the s09 tile row by D9b: now OV-51.
- **T4/R5, Newsreader wght-only file (64.5 KB).** Not adopted (D7 keeps opsz). It would need an override if adopted later.
- **T4, preloading Newsreader.** Optional. AGENTS names only Inter. Record it only if it is done. Done for the roman file (headlines): OV-53c.
- **T4, vote ramp starting at ramp-5.** Within AGENTS ("no lighter than").
- **D9/T3, the lit paragraph animates colour, not opacity.** Within AGENTS (A§8:421 allows either).
- **R5 G1, the `no-js`/`js` class swap set by an inline head script.** Compatible with A§8:386–387: answers are hidden only once JS has run.
- **R1, footnote superscript digits.** Handled by the digit-lint whitelist, not an override.

## Ch3 plain rewrite · s10 (User, 18 Dec 2026)

s10 rewritten for a reader who never saw the analysis (one thread, the chapter's plain vocabulary). Code comments
cite the group as OV-58a/b.

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-58a | A§9 number formats ("pp" differences); NOTES §1 no hand-typed digits | Main-text differences of the vote mix are shown as "extra strong reactions per 100 votes" (1 dp, no unit). Each display is a separate fact `<id>_v100` in `scripts/p3_update.py` (block "ch3 plain rewrite · s10") that reads the same report row as `<id>`, is cross-checked against its committed value and source file, and changes only the display. The unit's digits are structural: `sections/s10/Txt.astro` renders story strings like StoryText and wraps the literal "per 100 votes" in `data-nolint`; the whole string stays a literal `text=` prop, so lint-story still checks it. | User, 18 Dec | — | adopt; wording amended by OV-59b |
| OV-58b | A§9 "every chart has hover and focus tooltips"; A§9 figure 11/12 treatments; X3 §4 (s10 three-lane timeline, regime forest, shortlist toggle) | s10 shows one server-rendered period chart (bars from zero with margin of error, "without COVID jokes" markers: filled = planned, hollow = checked later) with three scroll steps and three pills, four bars for kinds of topic and the finalist rings. Values are printed next to every bar instead of tooltips; each chart has a screen-reader table. The three-lane timeline (`ExtTimeline.astro`, `timeline.ts`) is removed; the regime chart, the period table with codes, the five planned checks and "without Trump" move into one closed "Technical details" disclosure, the only place with codes (U/A1–A3, P0–P6) and technical terms. | User, 18 Dec | — | adopt; amended by OV-59c, OV-59d and OV-59e |


## Ch3 plain rewrite · checks, Wikipedia, s11 news card (user, 18 Dec 2026)

| ID | AGENTS rule | v2 decision | Authority | From | Status |
|---|---|---|---|---|---|
| OV-57a | D9b / OV-51 s09 check tiles (11 rows, the first two the results) | s09's checks become a secondary "For the curious" box (`sections/s09/FlukeChecks.astro`): four reader doubts (Trump, a few drawings, the method itself, naming anything) with a plain one-line answer and a "holds" mark. The two result rows are not shown there. The other five checks and the raw numbers sit in one closed "More checks" disclosure. Effects in that box read "per 100 votes": new display-only facts `a7_no_trump_pp_v100`, `a7_placebo_canon_pp_v100`, `p3_no_dominant_v100` (same sources as the pp facts, 1 dp, unit-less). `data-nolint` on those answer paragraphs covers only the unit "per 100 votes"; the numbers stay `<Fact>` spans. | User, 18 Dec | — | adopt |
| OV-57b | s09 attention tile | The Wikipedia check is a short aside (`sections/s09/WikiAttention.astro`): question, a plain answer for this season ("a hint, but we can't trust it yet"), three plain reasons, a pointer to s10. ρ, p, Holm and the four attention rows only in a closed "The numbers behind this" disclosure. | User, 18 Dec | — | adopt |
| OV-57c | s11 news card copy | The news verdict card and its "votes say" line use the chapter's vocabulary (divides opinion, strong reactions, ordinary captions, news jokes); the key line and meter say "picked by editors" against "expected by chance". Grading unchanged (`dir="none"`). | User, 18 Dec | — | adopt; wording amended by OV-59b |
