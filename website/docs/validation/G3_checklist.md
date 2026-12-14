# I3 checklist for Gate G3 (technical and UX pass/fail)

**Owner:** I3. **Sources:** R5 §4 (items 1–25) and T5 B2/B3 (runner, `dist_check.py`, sub-path serving), updated to match DECISIONS D5–D15 and `validation/I3_G1.md`.

**How to read it.**
- Each item is **PASS** only if every criterion holds. "Tool" names the command or probe.
- Items marked **[manual]** are checked by a human, or by I3 with the browser on 127.0.0.1. The real claude.ai frame is opened only by the coordinator or the user.
- Superseded R5 values:
  - item 6: ≤2 woff2 becomes 3 files (D7);
  - item 9: "no Lenis/Flip request" becomes "no Lenis instance" (G1 M-3);
  - rule 4: `client:visible` becomes `client:near` (D8).

## 0. Setup (exact commands)

```bash
# run from website/ (the repository's website folder)
T=tools/browser-test
S=${TMPDIR:-/tmp}/cw-g3; OUT=$S/shots
while ! mkdir /tmp/astro_build.lock 2>/dev/null; do sleep 5; done
npm run check && npm run build; rc=$?; rmdir /tmp/astro_build.lock; [ $rc = 0 ]   # check = astro check + lint-paths + lint-story (run in the git worktree, or lint-paths skips); build = lint-story + astro build + relativize + lint-digits
node scripts/package-artifact.mjs dist > artifact-files.json
python3 -I $T/dist_check.py dist                                # WARN-only digits (I3_G1 I-4)
node $T/js_budget.mjs dist
rm -rf $S/sub && mkdir -p $S/sub/story && cp -R dist $S/sub/story/v2        # copy, never serve node_modules
CLICKS=1 POST_EVAL="({svg: $(cat $T/svgtext_probe.js), labels: $(cat $T/label_overlap_probe.js)})" \
RUNS="390x844:light 390x844:dark 834x1194:dark 834x1194:none-light 1440x900:light 1440x900:dark 1440x900:none-dark:rm 390x844:none-dark:rm:nostore 390x844:none-light:nojs 1440x900:none-light:nojs" \
  bash $T/check.sh $S/sub story/v2/index.html $OUT/full
bash $T/frame/run.sh $S/sub/story/v2 $OUT/frame.json      # frame test (D14); expect 0 page errors
```

Then **read the PNGs**. The runners do not judge layout.

## 1. Build and static (files)

| # | Check | Tool | PASS when |
|---|---|---|---|
| 1 | Artifact file rules | `package-artifact.mjs`, `dist_check.py` | No `.avif` files and no AVIF references. ≤256 files (target ≤200). No file over 16 MiB. No path segment starts with `_` or `.`. `index.html` exists. Both tools exit 0 |
| 2 | Relative paths only | `relativize.mjs` (second run rewrites 0), `dist_check.py` | 0 root-absolute `/assets/` or `/data/`. Every `./…` reference resolves. Served under `/story/v2/`: 0 HTTP ≥400 |
| 3 | No external loads | `static_check.py` (svelte.dev error-link WARNs allowed), `dist_check.py` | 0 external `<script>`, `<link>`, `<img>` or CSS `url()`. Plain `<a href>` links are allowed |
| 4 | Head | `dist_check.py` | `<meta name="claude:search">` directly after `<title>`, naming no person. No `data-theme` on `<html>`. `<html lang="en" class="no-js">` |
| 5 | Facts and digits | `npm run build` (`lint-digits.mjs`, binding), `npm run check` (`lint-story.mjs`) | "clean"; every `data-fact` id exists. `<Fact>` throws on an unknown id. Every `data-fact` on the page appears in the s12 index. Only the 102 used ids render (D2a). **`data-datum` only on leaf elements** whose text is the number plus at most 3 words (I3_G2 I-2); lint FAILs otherwise. lint-story: every story string verbatim |
| 6 | Initial JS ≤150 KB gz; total ≤250 KB gz | `js_budget.mjs dist` | Exit 0. Report both numbers |
| 7 | Fonts | `find dist -name '*.woff2'` | Exactly 3 (Inter latin, Inter greek, Newsreader latin italic). Inter latin is preloaded with `crossorigin`. 0 Fontsource `opsz.css` imports |
| 8 | Images | `find dist -name '*.webp' -o -name '*.jpg' -o -name '*.jpeg' -o -name '*.png'`; `package-artifact.mjs` FAILs on a raster that is not WebP (I3_G2 I-1) | WebP only: **26 files** (D1a: 24 × 480 + 636 and 635 at 720) and **0 JPEG/PNG**. 636 at 720 ≤200 KB. Every `<img>` has `width` and `height`. **No eager image except one inside the first viewport** at 1440×900 and 390×844. With D17's type-only header, expect 0 eager images and no `fetchpriority="high"`; every drawing is `loading="lazy"` |
| 9 | Alt text (R5 §2) | DOM dump, grep | Every drawing `<img>` has a non-empty alt of ≤160 characters, with no "Image of / Picture of / Cartoon of", no "New Yorker" and no caption text. `alt=""` only on the s00 summary thumbnails and the s09 tiles. The same id has the same alt everywhere |
| 10 | Island props | grep `props="` lengths | Each ≤40 KB raw (≈20 KB JSON). No island imports `facts.json` or an image file. Chunk names contain no `facts` blob |
| 11 | HTML weight | `wc -c`, `gzip -9c` | `index.html` ≤700 KB raw and ≤160 KB gz |
| 12 | Folder names | `npm run lint:paths` in the worktree (D20) | No ignored source file. Shared state is in `src/state/` (D5); no `lib/` folder |
| 13 | Directive | grep | Every chart island uses `client:near` (T1's `src/motion/client-near.ts`, with the margin hardening from I-3). `client:load` only for the nav badge and the s00 duel. No `client:visible` |
| 14 | Favicons | `ls dist` | No `favicon.*`, and no `<link rel=icon>` |

## 2. Console and frame

| # | Check | Tool | PASS when |
|---|---|---|---|
| 15 | Errors | `check.sh` full matrix (runner with the SVG-click fix, I3_G2 I-4) | 0 console errors and 0 uncaught exceptions in every run, with `CLICKS=1`. Only svelte.dev link WARNs are allowed |
| 16 | Cross-site frame | T3 `run.sh` | `frame-1440-lenis`, `-native`, `-390` and `-rm`: 0 page errors; wheel reaches the bottom; sticky top = 56; steps go 0→n; a nav anchor lands at `target − scroll-padding-top` (±2 px); `#s12-index` opens and takes focus |
| 17 | Opaque fallback (I-2) | T3 `run.sh` `frame-1440-opaque` | `<html>` ends with class `no-js`, and every `.nojs-only` `<details>` is visible |
| 18 | Real claude.ai frame [manual] | private artifact | 0 visible breakage. Fonts render. `fetch` 200. ScrollTrigger steps toggle. Lenis smooths or is off. `self.origin` noted. `localStorage` throwing does not break the reader state |

## 3. No-JS (`:nojs` runs at 390 and 1440)

| # | Check | PASS when |
|---|---|---|
| 19 | Story complete | For every scene: its h2, prose, caveat and at least one SSR `<svg>` with more than 0 marks are present. 0 visible `.js-only` elements. No text matches `/needs JavaScript|Swipe|Point at|Tap a/`. Runner: 0 "text hidden at rest" |
| 20 | Games answerable | `<details>` "Show the crowd's pick": s00 has 4, the s07 "!" duel has 7, s08 has 7. Every s11 verdict back is visible. The s12 index is a plain table |

## 4. Reduced motion (`:rm` runs)

| # | Check | PASS when |
|---|---|---|
| 21 | No smoothing | `html` has no `lenis` class and `data-smooth` ≠ `lenis`. Nothing is sticky or pinned except the nav (≥900) |
| 22 | No long animation | After `CLICKS=1`: 0 WAAPI or GSAP animations over 150 ms (`document.getAnimations()` plus `gsap.globalTimeline.getChildren()` durations). Count-ups show their final value at load. Step changes are instant or a fade of ≤150 ms |

## 5. Keyboard [semi-manual: CDP Tab walk + I3 by hand]

| # | Check | PASS when |
|---|---|---|
| 23 | Order and reach | Tab order follows the DOM. Every control can be reached, and none is a `div` with an `onclick`. Total tab stops ≤220. Prose `.fact` has `tabindex=-1` |
| 24 | Composite charts | s05 strip, s06 map, s09 tiles and s10 timeline each respond to ←/→/Home/End, and the visible ring (an extra SVG shape) moves |
| 25 | Escape and popover | Esc closes every tooltip and the popover, and focus returns to the opener. Opening from the keyboard focuses `.pop-close` |
| 26 | Not obscured | The focused element is never under the sticky nav or a stage, at 390, 834 and 1440 (WCAG 2.4.11) |
| 27 | Game focus flow | After a pick, focus stays on the picked button (`aria-disabled`, not `disabled`). After "Next", it is the first option. At the end, it is the score heading (`tabindex=-1`) |

## 6. Screen reader (CDP `Accessibility.getFullAXTree`)

| # | Check | PASS when |
|---|---|---|
| 28 | Names and headings | 0 buttons, links or inputs with an empty name. Exactly one `h1`, one `h2` per scene, no skipped levels |
| 29 | No early answers | In JS mode, before a pick, no AX node contains the round's answer text (s00, s07 "!", s08) |
| 30 | Live regions | Each island has exactly one polite region, present at load and empty. Each click causes at most one live mutation. Scroll-driven steps and the nav badge are not live |

## 7. Visual

| # | Check | PASS when |
|---|---|---|
| 31 | Text contrast | ≥4.5:1 (≥3:1 for 24px, or bold 19px) for every text node against its composited background. Checked in light, dark and absent `data-theme`, and in every `data-tone="cinema"`/`"alt"` section. No series colour used for text |
| 32 | Non-text | Focus rings and data marks ≥3:1, or carry a label plus the table view (vote-1, context, covid by design). `.paper` stays white in every mode and tone |
| 33 | Sizes | Every button or pill is ≥44×44. Chart hit radius ≥24px. Inputs ≥16px. **No text below 13px, including rendered SVG text** (`svgtext_probe.js`: `svgTextBelow13 = 0` at 390, in both JS and no-JS). **No tick or direct labels closer than 4px** (`label_overlap_probe.js`: `labelsTouching = 0` at 390, 834 and 1440). Nav menu links ≥44px |
| 34 | Sticky and overflow | Nothing is sticky at 390 or 834 (nav sticky only ≥900 with `scroll-padding-top` = 16px below and 72px above; stages only ≥1024 with motion allowed). No horizontal overflow at 390, 834 or 1440, before and after `CLICKS=1`. Captions wrap (`overflow-wrap:anywhere`). Charts carry no scaling `viewBox` (X1 §5.1: only `preserveAspectRatio="none"` line layers and icons ≤24px) |
| 34b | Palette surfaces | No `fill-tfidf-q*` mark sits on `surface-2` (no `alt` section, no `.tile`, no cinema figure tile behind the s06 cloud). q1 is 2.0:1 on white and 1.8–1.85:1 on surface-2 |
| 35 | Encoding [manual] | No meaning carried by colour alone. Dashed means only the coin; dotted plus a badge means post hoc. Legends and labels are read in the screenshots |

## 8. Performance (CDP; Lighthouse only if the coordinator approves)

| # | Check | PASS when |
|---|---|---|
| 36 | Loading | LCP <2.5 s and CLS <0.05 (layout-shift entries without `hadRecentInput`, through a full scroll), with 4× CPU throttling and 1.6 Mbps / 150 ms RTT |
| 37 | Interaction | During `CLICKS=1`, no click task over 200 ms. DOM ≤10,000 nodes |
| 38 | Sticky budget | `sum([data-sticky-scene].offsetHeight) / scrollHeight ≤ 0.40` at 1440×900 (T3 §4) |

## 9. v1 regressions (all must stay fixed)

W3_G2 B2–B4, I3, I5, I8–I16 and W3_G3 I-3 to I-5, M-2, M-3 and M-5. Items 15–35 above encode each of them. The ones most at risk in v2:
- the sticky nav ≥900 (item 34);
- SVG text scaling (item 33);
- the no-JS hints (item 19);
- the focus ring on paper and cinema (item 32).

## Notes for later gates (I3)

- **G2 (design) watch-list:**
  - SSR charts use a phone-first `viewBox` or HTML labels;
  - every chart has its table view and its SSR state matches its h2;
  - the duel and game use `<details>` for no-JS;
  - nothing in the hero is split or hidden.
- **G3 tools.** These live in `v2/sandbox/I3/test/`. B1 should copy them into `design/test/` together with the T5 patch:
  - `js_budget.mjs`;
  - `svgtext_probe.js` and `label_overlap_probe.js`;
  - the `run_chrome.mjs` CLICKS fix for SVG `role=button` (I3_G2 I-4);
  - the `POST_EVAL` hook (one line in `run_chrome.mjs`, after `R.layout = L;`);
  - `serve_acao.py` and `frame_run.sh` (ports 47911/47912), for the opaque experiment.
