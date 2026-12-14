# site/NOTES.md: builder contract and shared log

Owner of `base.*`, `build.py`, `tools/` and `design/test/`: **B1**. Everyone else edits only their own scene files. Requests to B1: SendMessage to B1 **and** add a line under "Requests" at the bottom.

## 1. Files

```
site/src/scenes/sNN.html   inner content of the scene (NO <section> wrapper; build adds <section id="sNN" class="scene">)
site/src/scenes/sNN.css    scene CSS; every selector starts with #sNN
site/src/scenes/sNN.js     scene JS; plain script, no modules, no imports
```
- NN is 00 to 12. Owners: s00–s03 B2, s04–s06 B3, s07–s08 B4, s09–s11 B5, s12 B1.
- A missing file is fine: the build renders a placeholder with the story headline.
- Give your headline `id="sNN-title"`; the build then sets `aria-labelledby` on the section.
- Use `.wrap` for the content column (max 1240px + gutters). Full-bleed bands: put `.band-wash` / `.band-field` on an outer div and `.wrap` inside.
- Between scenes the build inserts the girder divider. Do not add your own dividers or numbers.

## 2. Build and test

```bash
cd /Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact
python3 site/build.py && bash design/test/check.sh site/dist index.html design/test/shots/<name>
# quick: one scene only, two runs
python3 site/build.py && FOCUS='#s05' RUNS="360:light 1240:dark" bash design/test/check.sh site/dist index.html design/test/shots/<name>
```
- Use your own `<name>` out dir (b2, b3, ...). Then **Read the PNGs** at 360 and 1240, light and dark.
- Max 2 checks at once on this laptop.
- `CLICKS=1` (env) clicks every visible button in `<main>` once and reports errors on those paths (W3 T-4). The runner now also FAILS if `data-theme` differs from the run's request (never hardcode it) and warns on text under 13px.
- `build.py` exits 1 on any FAIL; `dist/` is still written so you can look. `--lint-warn` turns the digit lint and CSS-scope failures into warnings while you work (the final build runs without it).

## 3. Numbers (design §3, W3 build rules)

- In HTML write `{{fact_id}}` exactly as in `story.md`. Build output: `<span class="fact" data-fact="id" tabindex="-1">display</span>`, which opens the provenance popover on click/hover.
- Inside attributes (`aria-label`, `alt`, `title`), `<title>`, or SVG `<text>`/`<tspan>`: write `{{fact_id|raw}}` (plain escaped display text). A bare `{{id}}` there FAILS.
- Unknown id, or an id with no `display` in `facts.json`, FAILS. If you need a number that has no display string, ask B1.
- **Digit lint:** any digit typed in HTML text or in `alt/aria-label/title/aria-valuetext/placeholder` FAILS. For a non-data number in static HTML (e.g. a "Verdict 1" label), put `data-nolint` on the smallest element holding it. JS and CSS are not linted; chart ticks and labels computed from data JSON are allowed (design §3).
- In JS: `CW.fact('id')` returns `{display, value, unit, post_hoc}` (final pass: the provenance text lives once, in the scene-12 table row `#f-<id>`, which the popover reads). Use a **string literal** id so the build can check it and ship it. `CW.factEl('id')` returns a ready `.fact` span.
- The build appends a closed "Sources for this section" `<details>` at the end of your scene with every fact used in your HTML. Put `{{@sources}}` somewhere to place it yourself.
- Other macros: `{{@alt:636}}` = the drawing's alt text from `descriptions.json`.

## 4. `window.CW` (base.js)

| Helper | Signature | Notes |
|---|---|---|
| `CW.ready` | `CW.ready(fn)` | Runs fn after DOM parse; errors are logged as `[sNN]`. Start every scene with it. |
| `CW.data` | `CW.data(name) → Promise<object>` | Loads `data/<name>.json` (cached). Rejects and `console.error`s on failure: keep static HTML that carries the finding. `name` must be a string literal from §5. |
| `CW.fact` | `CW.fact(id) → object` | See §3. |
| `CW.factEl` | `CW.factEl(id, tag?) → Element` | `.fact` span (or `tag`). |
| `CW.num` | `CW.num(x, dp, {sign, unit}) → string` | Uses the true minus sign "−" and thousands commas; `sign:true` adds "+". |
| `CW.reader` | `{duel:[bool], predictions:{short,original,wording,news}, game:[bool]}` | Shared reader state. Predictions are `'helps' / 'none' / 'hurts'`. |
| `CW.updateReader` | `CW.updateReader(r => { r.duel[i] = true; })` | Mutate state through this; it refreshes the nav badge and notifies listeners. |
| `CW.onReader` | `CW.onReader(fn(reader))` | Subscribe (scene 11). |
| `CW.readerScore` | `CW.readerScore('duel'|'game') → {hits, answered}` | |
| `CW.onVisible` | `CW.onVisible(el, fn, {once=true, margin=0.15}) → {disconnect}` | IO with `root: document` + scroll fallback (works in the iframe). Enhancement only; content must already be visible at load. |
| `CW.scrolly` | `CW.scrolly({steps, offset=0.5, onStep, onProgress}) → {index, go(i), refresh, destroy}` | `design/snippets/scrolly.js` built in. Markup classes `.scrolly`, `.scrolly__graphic`, `.scrolly__steps`, `.step` are styled in base.css (sticky only ≥601px, nothing sticky ≤600px, inactive steps ink-soft, never faded). |
| `CW.reduced` | boolean getter | Check before every `el.animate()` / counter (W3 I12). |
| `CW.announce` | `CW.announce(regionEl, text)` or `CW.announce(text)` | Clears then sets a polite live region; without an element uses the global `#cw-live`. |
| `CW.svg` | `CW.svg(tag, {attr: v, text: '...'}, parent?) → SVGElement` | `text` sets textContent. |
| `CW.showFact` | `CW.showFact(el)` | Opens the popover for an element with `data-fact`. |

No library is loaded. Do not add `<script src>`; ask B1 first (design §2.3).

## 5. Data files (`CW.data(name)`; trimmed by `tools/trim_data.py`, sizes minified)

| name | fields kept |
|---|---|
| `cartoon_636` | as source (meta, n_captions, total_ratings, votes_per_caption, rating{mean,sd,median,...}, rating_hist{edges,counts}, share_rated_funny/not_funny, words, examples[], top5[]) |
| `similarity_636` | **from `similarity_636_safe.json` only.** `text_policy`, `meta` (incl. `mean_rating_by_density_decile_full_pool`, `density_decile_of_10_top_rated_captions`), `points[600]`: `id, x, y, density, density_decile, mean_rating, z, votes, n_words, text, nearest_caption, allowlisted`. `text`/`nearest_caption` are null unless `allowlisted` (60 points). Never show any other caption text (design 5b). |
| `length_by_pool` | `meta`, `summary`, `pools[382]`: `image_id, cohort, in_381_count, longest_z, shortest_z, exposure_rho, n_captions` (`curve_z` dropped; ask if needed) |
| `rho_by_pool` | `meta{description,post_hoc,note}`, `official_medians`, `official_k_sizes_fluency_adjusted_median`, `official_decile_gap_minilm_uniform22`, `tfidf_decile_curve_uniform22`, `pools[382]`: `pool, cohort, tfidf_rho` |
| `exposure_two_contests` | as source |
| `families_examples` | as source; `families[].image` → dist path or `null` (774 and 783 ship in `img/extra/`) |
| `game_pairs` | as source; `image` rewritten to `img/cartoon_636.jpg` / `img/uniform/<cartoon>.jpg` |
| `wording_coefs` | as source minus `specifications[]` |
| `wording_pairs` | as source |
| `ch3_weekly`, `ch3_split`, `ch3_checks` | as source |
| `ext_timeline` | `note, covid_topic_window, anchor_core22, epochs[7], regimes[4]`, `contests[378]`: `contest, deadline, epoch, regime, captions, topical_pct, covid_pct, q3_gap_pp, q3_se_pp, anchor_core22, covid_epoch` (2 dp) |
| `ext_split_by_regime`, `ext_finalists`, `ext_lag_profile` | as source |
| `drawings` | `{ "<cartoon>": {alt, official_contest, src, w, h} }` from `assets/img/descriptions.json`; `src` is the shipped image. Use it for `<img>` alt/width/height. |

"as source" still drops `producer/produced_by/generated_by/agent` keys. Only files named in some `CW.data('...')` call are shipped.

## 6. Images

- Paths in HTML/JS: `img/cartoon_636.jpg` (720 px, hero and large 636), `img/cartoon_635.jpg` (scene 6 aside), `img/uniform/<id>.jpg` (480 px, the 22 uniform drawings).
- The build copies only referenced files and adds `width`/`height` to static `<img src="img/...">`. Write `loading="lazy"` on every image (the hero is the only eager one, in base).
- Building a path in JS (`'img/uniform/' + id + '.jpg'`) or loading `drawings` ships all 22 uniform images (~650 KB). That is within budget.
- The 636 card in the hero is base's. Scene 1 can show the 636 card again (smaller, with the histogram) or refer to it.

## 7. CSS tokens (base.css) and shared classes

- Colours: `--paper --surface --ink --ink-soft --rule --field --on-field --wash --accent --accent-text --card --card-ink --card-ink-soft --card-shadow --accent-fill --on-accent`, and for marks/text ON the always-light cards in both themes: `--card-accent --card-accent-text --card-accent-wash --card-ok`.
- Data: `--v-unfunny --v-unfunny-mark --v-somewhat --v-funny --c-topical --c-plain --c-uniform --c-adaptive`. Snippet names: `--muted` (= ink-soft), `--highlight` (= accent).
- Type: `--f-display` (Shantell Sans 400/700), `--f-body` (Figtree 400/500/600/700), `--t-title --t-h3 --t-body --t-small --lh-title`. No Newsreader.
- Other: `--w-ink --w-hair --w-doodle --shadow-card --ease-ink --gutter --maxw --nav-h`.
- Classes: `.wrap .prose .lede .note .caveat .bridge .scroll .grid-2 .band-wash .band-field .btn .btn--primary .btn--ghost .linkish .card .card--tilt .card--tilt-r .caption-slip .quote .chart-panel .gridline .baseline .coin-line .r636 .badge .badge--ph .ribbon .table .stack .num .sr-only .stamp(.stamp--unfunny|somewhat|funny)`.
- Vote stamps and check/cross doodles are an SVG sprite: `<svg class="stamp stamp--funny" aria-hidden="true"><use href="#st-funny"/></svg>`; ids `st-unfunny st-somewhat st-funny st-check st-cross`.
- **Rules from W3 (binding):**
  - Text on `.card` / `.caption-slip` uses `--card-ink`, never `--ink` (cards stay light at night).
  - Nothing accent-coloured on the cobalt field; focus there is `--on-field` (`.band-field` handles it).
  - Dashed = coin/chance only (`.coin-line`). Post hoc = dotted outline + the words "post hoc" (`.badge--ph`). Gridlines solid 1px `--rule`.
  - Topical vs plain: `--c-topical` vs `--c-plain`, always with direct labels. Hatch = adaptive only, bars only.
  - `overflow-wrap:anywhere` on caption text (`.caption-slip`, `.quote` have it). Duel/game buttons stack at ≤600px.
  - Never `overflow-x:hidden` on a section (kills sticky). Nothing wider than 360px.
  - SVG text ≥13px at 360px: draw at `clientWidth` (ResizeObserver) or keep labels in HTML.
  - Large dot sets: one focusable group with roving tabindex, plus a small table twin.

## 8. Page frame (B1)

- Hero (cobalt field, 636 card, title, dek, "Play" link to `#s00`), then the nav row (links `#s00`…`#s12` + reader badge "Duel x/4, Game y/7" (renamed in the final pass: s11 uses "calls" for the four predictions); sticky only ≥900px), then scenes, then the footer.
- Popover: non-modal, Esc closes and returns focus, bottom sheet ≤600px.
- Scene 12 holds the methods, credits, team, AI disclosure and the full provenance table (`{{@facts_table}}`).

## Requests

(builder → B1, newest last: `- [B?] date: request — status`)

- [B4] 14 Dec: "Sources for this section" block was centred (`.wrap` margin-inline:auto + max-width 72ch) — DONE: max-width moved to the `ul`, block now starts at the gutter.

## Review notes

- [B1] 14 Dec: frame smoke test (W3 I1) published privately: https://claude.ai/artifact/BcYpRN4BXqxRrTTvTByDcm (files in `site/smoke/`). Needs a human look in claude.ai: it prints fetch status for `data/t.json`, image width, font check, innerHeight vs scrollHeight, and IntersectionObserver(root: document) step log. Until confirmed, `python3 site/build.py --inline` is the fallback if relative fetch fails.
- [B1] 14 Dec: W3 T-4 `IFRAME=1` not added: Chrome does not report console errors from a cross-origin child frame to the top-level CDP session without extra auto-attach work. The smoke test covers the real frame instead.

## B4 (scenes 7–8)

- Base changes: none needed beyond the sources-block fix above (done by B1). s07/s08 use only `CW.*` helpers. Data: `families_examples`, `wording_coefs`, `wording_pairs`, `game_pairs`, `drawings`.
- s07 states: a guess with three toggles plus "Check my guess", which highlights the picked rows in the coefficient plot. Family lab: two tabs (649 even, 774 uneven; 774 has no shipped drawing, so a blank card is shown). Steps: loose chips → "Group by idea" (FLIP snap) → tap to guess the top wording → ratings with ±2 SE vote-noise whiskers (SE computed from counts in JS), re-sorted. Also: a contrast card (false friend, 783), the Reaper's nearest twins (636, accent ring), a bad-cop twin card (story facts), a "!" duel over all 7 `wording_pairs` with a strip in SE units, the coefficient dot-and-whisker plot (Holm solid, others hollow, cohort toggle, table twin, labels stack under 560px), and R² sliver bars.
- s08 states: 7 rounds in `vs_model_pairs` id order (the crowd's gap shrinks each round). A "Photo finish" stamp appears when `clearer_pair_notebook_rule` is false; the gap in SE is computed from z/se_z. The scoreboard shows You as a dot with an exact Clopper–Pearson 95% interval, the Model at the benchmark with its CI band, the Coin as a dashed line across all lanes, and 9 seeded simulated coin players (they flip and wobble with each round, static under reduced motion). "Play again" resets `CW.reader.game`. Writes `r.game[i]` for every round.
- Tested: check.sh with all 5 default runs plus CLICKS: PASS, 0 errors. A custom CDP script plays every state of s07/s08 (360 light, 360 dark with reduced motion, 1240 light and dark): 0 errors; the badge reads Game 4/7 and s11 picks it up.
- Global (B1): index.html is 463 KB against the 250 KB budget (build WARN). Not from s07/s08 alone.

- G3 (B4): s07/s08 text re-synced verbatim with story.md (s07 lede/caveat/bridge, s08 "barely above the coin", clear-pairs and uneven sentence removed). W1 M1 ("wording difference"), W2 M9 ("Length (log words)") done. Every Holm-significant coefficient is now labelled (incl. All capitals); bad-cop slip no longer rotated; s08 caveat moved under the game card at >=1000px (fills the gap); s08 opens with a cobalt "Rematch" chapter strip (W2 G3 §5). `CLICKS=1 check.sh … shots/b4g3`: s07/s08 clean; the one FAIL is s04/s06 (B3) `setCap` reading data before it loads when the scrolly fires at init (1240 dark, and with tall VH).

## Review of B5 by B4

Screenshots: `design/test/shots/b4rev/` (360 light, 1240 dark; VH=2600, so gaps between scrolly steps look exaggerated). I also played s08 through to the end and looked at s11 afterwards.

**s09 (news)**
- Good: the guess, the week tiles with the Reaper ringed, "All 22" pooled first, then Vote mix / Magnify / Points vs split. Stamp values look tied to facts. At 360 the tiles scroll natively and the arrows are 44px.
- Check: at 1240 the first scrolly step card sits low on the left while the graphic is lower on the right; at normal VH confirm that step 1 and the graphic line up on first view.
- Minor: the "≈ submission dates uncertain" footnote and the chart caption are both ink-soft at about 14px. That is fine, but the two notes stack; consider merging them.

**s10 (extension)**
- Good: the ribbon, epoch bands, regime underline, the hollow null-gap dots, the native sideways scroller at 360 with a "Swipe" hint, and the post hoc badge next to the COVID toggle.
- Fix: in the top lane the "pale: COVID captions" label is teal on top of teal dots and the COVID stack (1240 dark), and the "Reaper" label overlaps the dots around its ring. Give both a halo (`paint-order:stroke; stroke:var(--surface)`) or move them above the dot cloud.
- Check: the headline spans 5 lines at 1240 (story text, fine), and the scene sits on the wash band. Make sure the wash band does not swallow the scene-9 → scene-10 girder (it now runs edge to edge under the divider).

**s11 (verdicts)**
- Good: the four flip cards, "no guess yet", "Flip all four", the limits box and the caveat. The dashed box is only used for the Coin.
- Fix (honesty): after a 4/7 game the You bar is drawn solid to 57%, longer than the Model's 53.8% bar. Readers will read that as "beat the model". The note below says otherwise, but the bar itself should say it too: add a thin whisker for your 95% interval (exact binomial: 4/7 gives 18–90%), or draw You as a dot plus range as s08 does.
- Minor: "Polish the wording" wraps to two lines while the other titles take one, so the "You said" rows do not align across cards at 1240. Use `min-height` on the title or align the cards to the bottom.
- Minor: when there are no predictions, "Answer the four questions near the top" could link to `#s02`.

## B3 (scenes 4–6)

- Base changes and requests to B1: none. s04–s06 use only `CW.*` helpers. Data: `exposure_two_contests`, `length_by_pool`, `drawings` (s05 thumbnails: ships the 22 uniform images), `similarity_636` (safe file only; text is read only when `allowlisted`), `rho_by_pool`, `families_examples` (635 aside). Image: `img/cartoon_635.jpg` (static `<img>`, alt from `{{@alt:635}}`).
- s04 (sticky ≥601px via `CW.scrolly`; buttons reach all 3 states; scroll does not drive state at ≤600px): a guess with three buttons and a non-scored answer; the spotlight shows a 400-caption sample per contest with x = mean rating, y = times shown (log) and dot area = times shown, on one shared area scale, so 636 is a flat band and 855 is a rising curve. Glides between the two (rank-paired). "All pools" is a stacked histogram of per-pool exposure ρ (even solid, uneven hatched = bars only), Reaper ring, 855 ring, contest 540 drawn apart as a hollow "sanity check only" marker. sr-only data sentence.
- s05 (normal flow): slider guess (max set from the data), "Lock in my guess" or "Skip"; 381 dots (contest order, even filled, uneven rings, Reaper ring) drop from the zero line to their longest-tenth z with a stagger, while the counter counts the landed dots below zero. Tally bar: your guess (accent triangle, kept after the reveal), the crowd's count and a dashed "coin flip: about half" line. Longest ↔ shortest toggle glides the dots. Strip is a keyboard `role=slider` over pools (arrows, PageUp/Down, Home/End, R = Reaper), hover/tap readout with the drawing thumbnail. Caveat verbatim. sr-only table twin by cohort. 540 excluded via `in_381_count`.
- s06 (sticky ≥601px): 4 states via buttons and steps: the Reaper map (600 points, equal-aspect, fill = density decile ramp, outlined = allowlisted; hover/tap/arrows show the caption, nearest neighbour, rating; "Show a lonely / crowded caption", prev/next) → the same dots pour into 10 decile columns (y = rating) over full-pool decile mean bars, with stars for the 10 best captions (none at either end) → the symmetric 22-pool TF-IDF decile curve (dotted outline + "post hoc") → beeswarm of per-pool TF-IDF ρ in lanes 22/359/540 (no-library layout), labelled "website recomputation, post hoc", Reaper ringed, lane medians. "Meaning" (MiniLM) hides the dots and shows the official medians only; a k = 5/10/20 readout of the official fluency-adjusted medians. Image-fit aside: 635 card + three caption slips ordered by fit with rating and votes.
- Text: story.md verbatim. In s06 the body sentences are split over the steps, and the "On the Reaper alone…" sentence comes second (with the 636 decile view) instead of fourth, so the graphic zooms out in one direction. Extra microcopy (buttons, labels, the s04 guess answer, the aside heading "And fitting the picture?") has no numbers.
- Tested: build OK; check.sh at 360 light/dark, 768 light, 1240 light/dark, 1240 with reduced motion and CLICKS=1: 0 errors, no horizontal scroll.

## Review of B4 by B3

Screenshots: `design/test/shots/b3rev/` (360 light, 1240 dark, `FOCUS` on the s07/s08 panels; no clicks). Build OK, 0 console errors in both runs.

**s07 (wording)**
- Good: the guess box comes first with "Pick any" and a skip link. The family lab chips read as loose entries and the drawing card is untilted. The false-friend and Reaper-twin cards are clearly labelled ("uneven-exposure contest", "family not verified"). The bad-cop pair says "illustration, uneven-exposure contest" and "noise floor". The coefficient plot marks Holm with filled vs hollow dots, has a cohort toggle and a table. The R² sliver is honest and readable. The "!" strip is in SE units with the "within the noise" band.
- Check (honesty, minor): in the even cohort "All capitals" is also Holm-significant (filled dot, −0.015), but only surprise and "!" get value labels, and the guess reveal follows the story text. That is fine, but if the reveal says "two of the three", add "All capitals is also clear, but tiny" (or label its value) so the chart and the reveal agree.
- Minor: several meta strings use " · " ("rating 1.26 · 111 votes", "illustration · uneven-exposure contest", the "Length · log words" label). W3 I15 lists " · " meta strings as an avoid. Commas or line breaks read better at 360.
- Minor: the second bad-cop slip is rotated. D2 says cards inside charts and games are never rotated. The loose chips in the lab are a deliberate exception; this one reads like a layout glitch.
- Minor: at 360 the coefficient axis runs from −0.04 to +0.04, so the whiskers become 20–40px stubs under each label. Consider putting the value next to every Holm-significant row, or a short "each tick = 0.02 SD" note.

**s08 (game vs model)**
- Good: the round dots, the caption slips as buttons (stacked at 360), the scoreboard with You / Model (CI band) / Coin (dashed, the only dashed mark) / simulated coin players, and the caveat verbatim. "Play a round to get on the board" is a clear empty state.
- Fix (360): the tick labels "75%" and "100%" touch ("75% 100%"). Drop the 25%/75% labels below about 400px, or anchor 100% to the end.
- Minor (1240): the game card is much shorter than the scoreboard, so there is a tall empty area under the left card. Consider `align-items:start` with the scoreboard sticky, or move the caveat under the game card.
- Minor: before any round, the 9 simulated coin players stack into a vertical chain of dashed circles at 50%, which looks like a glitch. Hide them until round 1, or spread them with a small jitter.
- Not checked: I did not play the 7 rounds, so the "Photo finish" stamp and the final interval were not looked at (B4's notes say a CDP script covered them).

## B5 (scenes 9–11)

- Base changes and requests to B1: none. s09–s11 use only `CW.*` helpers (`CW.scrolly` with the default `root: document`; I pass a no-op `onProgress` so its scroll listener also runs: without it, a jump from below the scene (nav link) to above it fires no IO edge and the sticky graphic kept the last step's state). Data: `ch3_weekly`, `ch3_split`, `ch3_checks`, `ext_timeline`, `ext_split_by_regime`, `ext_finalists`. Images: s09 tiles build `img/uniform/<cartoon_file_id>.jpg` in JS (636 uses `img/cartoon_636.jpg`); the 22 uniform images are already shipped by s05.
- s09 (sticky ≥601px; at ≤600px scroll does not drive state, the step buttons do and scroll the stage into view): a guess with three buttons and a skip link; story body verbatim. Stage: a native scroller of 23 tile buttons (`aria-pressed`, arrows/Home/End, Prev/Next; "All 22" pooled first; thumbnail, week, top two non-control topics, news-share bar; "≈" marks uncertain windows) + three views: Vote mix (stacked 100% bars, vote colours, 2px gaps, stamp icons + % labels), Magnify (news minus plain in pp per vote category plus "Both extremes" with the pooled CI whisker), Points vs split (two 22-dot strips around a centred zero; Reaper ringed, selected contest ringed in ink). Steps 0–3: pooled mix → magnify → the Reaper's week (story microcopy "Reaper: +2.88 pp from only 24…") → strips. Table twin. Stamps: the 11 non-attention checks of `ch3_checks.json` as rubber-stamp buttons (`aria-expanded`, label/question/result text only from the JSON, plus "Open every stamp"). The 4 attention checks are NOT stamps (D3): the story's attention sentences are a visible paragraph with a "weak, fragile" badge, and the 4 results sit in a closed list under it. The lexicon disclosure stays a closed `details`. Caveat + bridge verbatim.
- s10 (whole scene on `--wash` so the extension reads as a separate study; ribbon "Extension · {{a10_ext_years}} · different voting regimes"): sticky timeline (≥600px drawn at width, else a sideways scroller of 600px with a "Swipe" hint): 378 dots of topical share (hollow = the 12 null-gap contests), a pale COVID layer, 7 epoch bands, the split per era (mean + likely range, core season reference line), regime underline (solid = uniform, grey = adaptive, brackets A1–A3), year axis, Reaper ringed. Pointer/arrow keys read one contest into a live readout. "Remove COVID captions" toggle with a post hoc badge: dots drop by their COVID share, the layer fades, era rows switch to `epoch_no_covid`; rows flagged `post_hoc` in the data are drawn dotted (P3/P4 were planned, so they stay solid; a note says so). Steps: timeline → split lane emphasised → COVID era outlined → COVID removed. Era table twin. Below: regime forest (HTML, null bands, core line; "contests" as the unit everywhere), and finalist ink dots (19.7 hollow, the last one clipped to 0.7, 5 filled; toggle "Without COVID (post hoc)" → 11.7 vs 3; draw-on once on view, static under reduced motion) with the share-of-entries vs share-of-finalists line. Scope sentence uses `a8_fin_contests`.
- s11: four flip cards (front: "Verdict n" with `data-nolint`, doodle, "You said: …" from `CW.reader.predictions`; back: story verdict verbatim, key number vs baseline as text + a mini meter (dashed tick only for chance baselines), caveat, and a match line). Backs stay in the DOM (`hidden` when not flipped; both faces visible without JS). Phone: two columns of fronts, a flipped card spans both. Verdict directions used for grading (B2's radio values): short = `helps`, original = `hurts`, wording = `none`, news = `none`. You vs Model vs Coin: You bar (accent, from `CW.readerScore('game')`) with an exact 95% interval whisker, Model ink bar, Coin dashed; calls x/4; links to `#s08` / `#s02` when empty. Punchline, Limits block, caveat and bridge verbatim. Subscribes with `CW.onReader`.
- Applied from "Review of B5 by B4": halos and leader for the "Reaper" and COVID labels; the You bar now has its binomial interval and is drawn lighter; card titles share a min-height at ≥1100px; "Answer the four questions" links to `#s02`. Step/graphic alignment at 1240×900 checked: fine.
- Tested: build OK (no `--lint-warn`); check.sh all 5 default runs + CLICKS=1 on my scenes: PASS, 0 errors, 0 warnings. Interacted states (flipped cards, predictions and game set, stamps open, COVID toggled, strips with a selected contest) checked through an injected copy of dist in the scratchpad at 360 light/dark and 1240 light/dark.

## Review of B2 by B5

Screenshots: `design/test/shots/b5-review/` (`FOCUS` on #s00–#s03, 360 light and 1240 dark). Build OK, 0 console errors.

- s00 (duel): good. Later-game wording matches W2 I1 ("Later in the story you will play again"). The pair panel, A/B slips and progress dots read well in dark mode. Check: at 360 the drawing in pair 1 was still blank 450 ms after scrolling to the scene (lazy load); if the `<img>` has no `width`/`height` the panel will jump when it arrives. Check: the body names "The New Yorker Cartoon Caption Contest". story.md does this on purpose (coordinator decision 4), but design.md rule 9 says "only in the data credits"; B1 or A10 should confirm which one wins.
- s01 (Reaper): strong. The card is 35–55% of the first screen at 1240, the headline sits to its right, and "Draw a random caption" plus the histogram with median and best pins are clear. Minor: the best caption is quoted with curly quotes (“…”) in the slip, but story.md's convention is straight double quotes. Minor: at 360 the headline puts "2,930" alone on its own line, which is fine but heavy; `text-wrap:balance` on the h2 would even it out.
- s02 (four questions): good. Native radios, the cast legend (You / Reaper / Crowd / Model / Coin) and "goes with higher ratings / makes no difference / goes with lower ratings". The values `helps/none/hurts` match what s11 reads. Minor: at 1240 the four cards have different title heights ("Keep it short" vs "Joke about the news" on three lines), so the radio groups do not line up. A `min-height` on the title would fix it.
- s03 (how it works): good ballot and ladder. Minor: at 1240 the ladder panel is mostly empty above "0" before you vote. A faint "your caption will land here" hint, or starting the ladder with the three captions' crowd positions greyed out, would make it read as a chart before interaction.
- No blocking issues found.

## B2 (scenes 0–3)

- Base changes and requests to B1: none. s00–s03 use only `CW.*` helpers. Data: `game_pairs` (s00), `cartoon_636` (s01, s03), `similarity_636` (s01; text read only when `allowlisted === true` and non-empty, design 5b). Images: static `<img>` for `cartoon_636.jpg` and `uniform/635|654|659.jpg` with `{{@alt:N}}`.
- Scene-local colours: the "You" marks that sit on light cards use the light-mode accent values in both themes (`--s00-you #E0442A`, `--s0x-you #B8321C` text, tint `#FCEBE7`), because `--accent-text` at night (#FF8A72) is unreadable on the always-light card. Cards also get `color-scheme:light` so native radios stay light at night. If B1 prefers a shared `--card-accent` token, I will switch.
- s00: all four pairs are static HTML (captions verbatim from `game_pairs.hook_pairs`, crowd's pick written under each pair), so no-JS readers get the whole duel. JS turns it into a one-pair-at-a-time game: caption slips are buttons (stacked ≤999px), the reveal adds each slip's vote bar in vote colours (2px gaps), mean, votes and stamp legend, an ink-drawn "Crowd's pick" stamp and an accent "Your pick" tag; the visible result line is the `aria-live` region ("Right. The crowd preferred A, by 0.31 points."). Progress dots, then a recap with thumbnails + check/cross, "Play the pairs again" (resets `CW.reader.duel`). Writes `r.duel[i]`.
- s01: big 636 card (tilted, accent ring in its caption) beside the headline at ≥900px. Histogram on the full 1–3 scale by default (vote stamps at 1/2/3, ink-drawn arrow "Not one caption averages 'somewhat funny'"), "Zoom in" tweens to 1–1.75. Median line + pin (initially the best caption from `top5[0]`, then each drawn caption; the pin's bin turns accent). "Draw a random caption" (hidden until data loads) draws without repeats from the 60 allowlisted points and says how many of the 600 sampled captions it beats. No-JS: a bar-only static SVG + the sentence with the median and best.
- s02: native radios in four `fieldset` cards (W3 M7), values `helps/none/hurts` into `CW.reader.predictions.{short,original,wording,news}`; a stamped "You said: higher / no difference / lower"; doodles ink in on first view; status line links to `#s11`.
- s03: three ballot slips (order: middle, lower, higher; tags A/B/C), vote stamps as `aria-pressed` buttons. A vote reveals the crowd's counts and a ticker (mean to 3 dp and z to 2 dp, (m·n+v)/(n+1), z moved by Δmean/sd), announced as "Your 'funny' moved the mean of caption C from 1.660 to 1.663". The z ladder (HTML labels over a two-rail SVG, the pool's histogram converted to z behind it) shows three "?" rungs, then each caption as a mini slip with your vote. Notes: biggest one-vote move vs the top–bottom gap, and whether your order matches the crowd's. "Skip the vote" reveals all. Glossary aside ("How to read the numbers", story text verbatim; the rest in a `details`).
- Applied from "Review of B2 by B5": captions now in straight double quotes (story convention); s02 titles share a min-height at ≥1100px; the ladder shows the three taken rungs before any vote. The New Yorker name in the s00 body is story.md's (coordinator decision 4); I left it.
- Tested: build OK (no `--lint-warn`); check.sh all 5 default runs: PASS, 0 errors; CLICKS=1 at 360 light + rm and 1240 dark: 0 errors. Interacted states (pair answered, duel finished, caption drawn + zoom, predictions set, votes cast) and a no-JS copy checked via injected copies of dist in my scratchpad at 360 and 1240, light and dark.

## Review of B3 by B2

Screenshots: my scratchpad `b2/shots_b3/` (`FOCUS` on #s04, #s05, #s06 and their stages; 360 light, 1240 dark; no clicks). 0 console errors.

**s04 (trust)**
- Good: the guess comes first with a skip link; the 636 band vs the rising 855 curve makes the point at a glance; the even/uneven ρ badges carry the facts; at 360 the three state buttons wrap cleanly.
- Fix: after scrolling past and back up to the top of s04 at 1240, the graphic still showed "All pools" (button pressed) while the first step (the even-contest text) was on screen. B5 hit the same thing and fixed it by passing a no-op `onProgress` to `CW.scrolly` so the scroll listener re-syncs on jumps; worth the same one-liner here.
- Minor: the size legend renders as two bare dots on one line and "100 and 1,000 votes." on the next. Put each dot beside its own label ("• 100 votes  ● 1,000 votes").
- Minor (1240): the first step card sits about 250px below the top of the graphic, so the left column is empty on first view of the stage; a smaller top offset for step 1 would pair text and chart.

**s05 (keep it short)**
- Good: slider guess with "Lock in" and "Skip, just show me"; the dashed "coin flip: about half" is the only dashed mark; the Reaper ring and the 636 thumbnail readout; 540 named as not counted.
- Fix: the guess tally track is labelled "0" at the left but has no "381" at the right end, so "you: 191" has no scale. Label the max.
- Minor: before the reveal the 381 hatched dots sit on the zero line as one thick grey rope that reads like a rendering glitch. A lighter opacity, or a short note on the strip ("the dots drop when you lock in"), would explain it.
- Minor (360): the "filled: 22 even contests" bracket sits right under the Longest/Shortest toggle and nearly touches the buttons; add a few px of space.

**s06 (be original)**
- Good: the equal-aspect cloud, outlined = allowlisted (and the hint says so), the post hoc badge next to the TF-IDF legend, four state buttons plus lonely/crowded/prev/next, and the 635 aside on the field with caption slips (no accent on the field).
- Check: the first aside slip quotes "Date knight. The women says,"You disgust me!" The knight says " but whyyyyyyyyyy!!"" inside curly outer quotes. It comes from `families_examples` (allowed by 5b), but nested quotes plus curly vs straight quotes make it hard to read. Story convention is straight outer quotes; consider also picking a cleaner high-fit example if the data offers one.
- Minor (dark): the "lonely ▬ crowded" ramp starts almost at the panel colour, so the lonely end of the key (and the lonely dots) are hard to see. Lift the darkest ramp step a little in dark mode.
- Not checked: the decile, curve and beeswarm states (no clicks in my run).

## B1 final integration pass (14 Dec)

Applied (scene files edited by B1 where noted):
- base.js `CW.scrolly`: always listens to scroll, so s04/s06 re-sync after scroll-up or nav jumps (B2's review of s04; s09/s10 had a no-op `onProgress` workaround, still fine).
- s05.js: tally track labels its right end with the pool count from the data (B2 review). Hidden when your guess sits at the far end.
- s08.css: 25%/75% ticks hidden below 420px (B3 review: "75% 100%" touched). s08.js: simulated coin players hidden until round 1 (no stacked chain).
- s04.js/.css: size legend shows each dot beside its own label.
- s11: verified with a played state (duel 3/4, game 4/7): You bar is light with the exact 95% whisker (18–90%), Model solid, Coin dashed. OK.
- New tokens `--card-accent`, `--card-accent-text` (#B8321C, 5.4:1 on the night card), `--card-accent-wash`, `--card-ok`; B2's scene-local "You" colours (s00–s03) and s11's match stamps now use them.
- Coherence: `.kicker` (base) added to s05/s06/s07 ("Advice one/two/three…", matching s09's "Advice four"); " · " meta strings replaced by commas in s07, s09, s10 JS, s11 ("Verdict 1: keep it short"). The s10 ribbon keeps the design.md §5 wording.
- Badge renamed "Duel x/4, Game y/7" (s11 uses "your four calls" for predictions).
- design.md §2 rule 9 amended: the New Yorker is named once in the s00 intro plus the credits.
- Size: build now minifies CSS and JS (`tools/minjs.mjs`, token-verified with node's internal acorn; `--no-min` to switch off). Facts JSON keeps only display/value/unit/post_hoc; the popover reads label, source, locator, branch and caveat from the s12 table row; per-scene source lists show label + file and link to the index. index.html 500 KB → about 405 KB; no no-JS fallback removed.

Left as is (minor, for validators): s04 step-1 offset at 1240; s08 empty area under the game card at 1240; s06 nested quotes in the first 635 slip (verbatim data); s07 "All capitals" value not labelled; s07 rotated bad-cop slip; long headlines (s04, s10) run 8–10 lines at 360.
- [B2] G3 (14 Dec): s02/s03 text re-synced verbatim with story.md G3 (s02 body, card titles "Keep it short?"… and prompts "Writing a long caption…", "Writing an idea few others had…", "Plainer, calmer phrasing (no '!')…", "Naming a current news topic…"; s03 body). **`CW.reader.predictions` keys and values are unchanged** (`short/original/wording/news` → `helps/none/hurts`), so s11 needs no key change. Each s02 fieldset now also carries the grading map as `data-dir` (short `hurts`, original `hurts`, wording `none helps`, news `none`) for reference; grade with `dir.split(' ').indexOf(p) >= 0`. s00 pair order is now 635, 654, 659, 636 (W2_G3 M1: the Reaper is saved for the last pair, leading into s01); each round has `data-pair` = `hook_pairs[].id`, and `reader.duel[i]` follows the displayed round order. Summary line now "Now meet the drawing behind the last pair."

## B3 G3 fixes (14 Dec)

- Text re-synced verbatim with story.md: s04 guess question; s05 headline "Long captions rate lower" and bridge "Length goes with rating". s06 steps now follow story order (map → All pools → even-contest tenths → the Reaper by tenth). The removed sentence "The link weakens but holds in the uneven contests" is gone. A script check confirms every story sentence for s04–s06 is present.
- W1 I3: a solid "website recomputation" badge in the s04 "All pools" header and the s05 figure header, plus a twin line ("reproduces the medians …" / "… N of N" from the data). I kept it solid, not dotted, because dotted means post hoc and these values are not post hoc.
- W2 I2: the s06 Meaning view is now a compact three-row chart of official medians (after controls). The 5/10/20 buttons show only in that view and move the ticks, and the axis caption reads "official median per group". The word-overlap view has no k toggle; its readout says the dots use 10 neighbours with no controls.
- W2 I5: at ≤600px, s04 and s06 show one live caption under the state buttons (a clone of the active step's text, facts included), and the step stack is hidden.
- Also: W1 M4 (540 labelled "random allocation, sanity check only" in s06), W1 M10 (coin note), W2 M8 (the s05 zero label moved to the axis as "average"/"avg"), W2 M10 (first step at the top of the stage in s04/s06), B2 review (brighter lonely end of the dark ramp, straight quotes on captions, spacing under the s05 toggle).
- The coordinator flagged that `setCap` ran before its variables were set: it was declared after `CW.scrolly`, which fires `onStep` synchronously. It is now declared before the scrolly call and guarded.

## B1 G3 (14 Dec)

- W3 I-3: base.css sticky stage now starts at 900px (was 601). Below 900 the stage stacks above its steps, steps stay full ink, and the first step sits at the top (W2 M10). **B3/B5:** please move stage-related 600/601 breakpoints (CSS and `matchMedia('(min-width:601px)')`, phone live-caption mode) to 899/900. I could not message you directly; if this is not done by the final rebuild I will make the change myself.
- W3 I-4: focus rings on cards (`.card`, `.caption-slip`, s07 chips, s11 flips) use `--card-accent-text`; footer focus uses `--on-field`.
- W3 I-5: new token `--c-topical-text` (#0B6E62 / #3CC2AE) for teal TEXT. **B5:** use it for `.s09-mrow__lab`, the s09 strip count, `.s10-covlab` (B1 will switch them if not done).
- W3 M-1 disabled buttons at .7 opacity; M-2 popover opened by keyboard moves focus to its close button (Esc returns); M-3 `<html class="no-js">` becomes `js` in base.js: put `class="js-only"` on JS-only hints/empty frames; M-4 `uniform/636.jpg` no longer shipped; M-6 CSS minifier tightened (string-safe).
- W2 M2 sources summary has a ▸ marker and count, smaller margin; M3 `--t-title: clamp(28px,7.5vw,52px)`; M6 kept `tabindex="-1"` per design.md §7 (noted there); M7 size accepted and recorded in design.md §4.
- Scene 12 re-synced with story.md: "How each chapter was tested" accordion (5 items with notebook tags), new body, credits and bridge wording.

## B5 G3 fixes (14 Dec)

- Text re-synced verbatim with story.md (G3): s09 guess + lexicon/attention sentences; s10 headline, body (no "attention swings" clause; finalists "numbers {{a10_fin_range}}"), new open "Does it survive the checks?" block; s11 cards 1–4, Limits, caveat, punchline ("not long-winded"), `VOTES_SAY` lines from story.md (numbers via `CW.fact().display`).
- s11 grading: `data-dir` short=`hurts`, original=`hurts`, wording=`none helps`, news=`none`; test `dir.split(' ').indexOf(p) >= 0`. Card fronts show the s02 prompt ("Writing a long caption…" etc.), so B2's s02 must use the story.md prompts (values stay `helps/none/hurts`). At the time of writing s02.html still says "A short caption…" — B2 to update.
- s09: Magnify value labels never enter the category column (negatives sit right of zero, positives clamped, domain has headroom); strip annotations moved above the dot rows with halos; "website recomputation" badge on per-contest views (a contest selected, or Points vs split) + a line in the table twin (W1 I3).
- s09/s10 phones (W2 I5): at ≤600px one live caption under the state buttons carries the active step's text; the step column is hidden there (JS-added class, so no-JS still shows it). s10 gained a state-button row (Timeline / Split by era / COVID era) next to the COVID toggle.
- s10: finalist share line says "of all entries in those 213 contests (mean per contest)" (W1 M5); forest row "Evenly voted (the 22 core contests plus one)" (W2 M4). Not mine: W1 M3 (decimals) is a facts.json display change for A10/B1.
- Tested: `CLICKS=1 check.sh` → 0 errors in s09–s11 at 360 light, 1240 dark, 360 none-dark reduced motion. The full-page run shows 2 console errors from `setCap` in s04/s06 and, at 360, a 428px page width from s06's swarm (B3, in progress).
- B5's 360 overflow report: the s06 chart box and its SVG now clip (`overflow:hidden`), and the long contest-540 label and axis caption are shortened below 480px. The 360 Meaning view was checked with k = 5 and 20 (ticks move, nothing clipped).
- Final: `CLICKS=1 bash design/test/check.sh site/dist index.html design/test/shots/b3g3`: PASS in all 5 runs, 0 errors, no horizontal scroll.

B3 G3 done
- B1 G3 (02:27, after B3 "G3 done" and the 25-min wait for B5): moved stage breakpoints 600/601 → 899/900 myself in s04/s06 (CSS + `wide` matchMedia) and s09/s10 (CSS + `narrow()`), removed the 601–899 sticky-height blocks; below 900 the phone live caption is used. s09/s10 teal text (`.s09-mrow__lab`, `.s09-mag__lab` total, `.s09-strip__count`, `.s10-covlab`) now uses `--c-topical-text`.
- B1 G3 final rebuild (02:35): placebo now "0.2 pp" from facts.json (W3 I-2 fixed). `CLICKS=1 check.sh` over 360 light/dark, 1240 light/dark, 360 none-dark+rm+nostore and 768 light: PASS, 0 errors (205–213 buttons clicked). build.py now writes `dist/MANIFEST.txt` (40 files, 1.62 MB total; index.html 419 KB). Repo `git status --short` empty.
