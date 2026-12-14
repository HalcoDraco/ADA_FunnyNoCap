# X2 · Build cards for scenes s00–s06 (The contest + The idea)

Agent X2 (Phase 2, redesign), 14 Dec 2026. Output: one build-ready card per scene for B-agents.

**Inputs read:** `BRIEF_v2.md`; `DECISIONS.md` (D1–D20 incl. G1 amendments D1a, D1b, D2a, D8a, D9a, D13a, D14a, D15a, D16a, D17, D18); `website/AGENTS.md` §6–§9; `plan/R1`, `R4`, `R2`, `R3` (ideas only), `R5`, `T2`, `T3`, `T4`; `validation/I1_G1`, `I2_G1`, `I3_G1`, `plan/I3_checklist.md`; V1 `story.md` (Scenes 0–6 + glossary), `site/src/scenes/s00–s06.{html,js,css}`, `design.md`, `site/NOTES.md`; the T5/I1 export in `v2/sandbox/I1/export/` (sizes and fields below were measured there); the `dataviz` skill (its validator was run for the s06 ramp, §0.4).

**X1 status:** `plan/X1_system.md` did not exist when this was written. Component names below follow T1 §1 (`src/charts/*.svelte`, `src/components/*.astro`) with T2's names in brackets. Tokens follow T4 + `T4_global.css` with the I3 I-1 edits. **If X1 renames a component or token, X1 wins; nothing in the cards depends on a name.**

**What this file does not do:** no new copy (D1/D2), no new chart, state or label (D18), no number typed by hand (every number is a fact id or computed from export JSON exactly as v1 computes it, at v1's decimals — D2a/I1 I2).

---

## 0. Shared conventions for the seven cards

### 0.1 Notation
- **Copy refs** point to `story.md` blocks: `S1(a)` = Scene 1 headline, `S1(b)` body, `S1(d)` caveat, `S1(e)` bridge. Body sentences are numbered `b1, b2…`. "v1 UI" = a string that exists verbatim in v1 `sNN.html`/`sNN.js` (kept; not a new string). "NEW" = goes into `COPY_ADDITIONS.md` (§8).
- **Tone** (D11): `cinema` = `data-tone="cinema"`; `alt` = `data-tone="alt"` (surface-2); `light` = no attribute (reading section, follows the viewer).
- **Grid:** 12 columns, gap `gap-grid`, measures `max-w-measure` 42rem / `max-w-wide` 68rem / `max-w-media` 90rem; section padding `py-section`.
- **Headline** = `Headline.astro {kicker?, lead, rest?}` (R1 §0.2): one `<h2>`, `.h-lead` Display/`ink`, `.h-rest` Title/`ink-2`, `display:block`. D1b: a qualifier never sits alone in `.h-rest` while its claim is in `.h-lead`.
- **Caveat** = `Caveat.astro`: v1 sentence in `ink`, body size, directly under the figure it qualifies (D1b). **Bridge** = Lead size, `ink`, prose measure.
- **Captions** = `CaptionQuote.astro`/`.caption-quote` (Newsreader italic, CSS curly quotes). Where `story.md` prose already carries straight quotes, move them into markup when wrapping (I2 M-9: never two pairs).
- **Drawings** = `Cartoon.astro` (`.paper`, white in every tone, 12px radius, hairline) + credit line `Contest {official} · drawing from the NextML caption-contest dataset` (D4; `official` from `drawings.json`). Thumbnails ≤120px put "Contest {official}" in their visible label instead.
- **Facts** = `Fact.astro` in prose, `FactSpan.svelte` inside islands, fed `{id, display}` pairs (D8). Only ids in `fact_index.json` (D2a). Each scene ends with `Sources.astro ids=[…]` listing exactly the ids in its card.
- **Data-derived numbers in SSR text** (vote counts, means, ticks, "k of N") come from export JSON through the `format(x, dp, {sign, unit})` port of `CW.num` with v1's `dp` per call (I1 I2). They are not facts. **Flag for X1/B1:** `lint-digits.mjs` must accept them; v1 never linted JS output. Proposal: wrap them in `<span data-datum>` (or keep them inside `svg`/`table`/`[data-nolint]`) and whitelist that attribute.
- **Hydration** (D8a): chart islands `client:near` (T1's `src/motion/client-near.ts`, margin in viewport heights). Only s00 uses `client:load` (I3 checklist #13 allows it). Props ≤20 KB JSON (sizes measured on the export, compact arrays).
- **Build-time data:** `src/data/*.json` imported in frontmatter. `length_by_pool` and `similarity_636` live in `public/data/` (D13 lazy) but s04/s05 need slices at build: read them in frontmatter with `fs.readFileSync(new URL('../../public/data/x.json', import.meta.url))` (helper name for X1: `readExport(name)`). Islands fetch lazy files only through `loadData(name)` (D15a).
- **One live region per island** (R5 G3), clear-then-set 60 ms. Scroll-driven step changes are silent.
- **No-JS / boot failure** (D12, D15a): `.js-only` controls, `.nojs-only` `<details>`. Charts SSR in the state the h2 claims. v1's "The chart needs JavaScript…" notes are **dropped** (SSR replaces them; I3 checklist #19 forbids the phrase).
- **Motion helpers** (T3 §5, D9): `scene`, `revealBatch`, `maskedLines`, `litParagraph`, `zoomFrame`, `scrollySteps`, `regroup`, `countUp`, `requestRefresh`. Variants: `full` (≥1024 + motion), `compact` (<1024 + motion), `reduce`. SplitText never on an element containing `.fact` (D9) → **h2s of s01, s04, s05 use the plain rise-in, not `maskedLines`**.
- **Table view** = `TableView.svelte`/`<details class="table-view"><summary>Show the numbers as a table</summary>` (R5 G8), SSR'd, every state of every toggle included, `data-lenis-prevent` on the scroller.

### 0.2 Colour roles used in these scenes (D10 / T4 §4)

| Entity | Token | Scenes |
|---|---|---|
| You (your pick, your guess, your draw) | `--c-you` = series-1 teal | s00, s01, s05 |
| Vote levels not / somewhat / funny | `--vote-1/2/3` teal ramp, 2px surface gaps, always with words | s00, s03 |
| Uniform (even) contests | `--c-uniform` teal | s04, s05 |
| Uneven contests | `--c-adaptive` = context grey (s04 bars keep v1's hatch, because v1's label says "(hatched)") | s04, s05 |
| TF-IDF / word overlap (cloud, curve, per-pool dots) | `--c-tfidf` amber + the amber ordinal ramp of §0.4 | s06 |
| MiniLM / meaning (official medians) | `--c-minilm` teal | s06 |
| Reaper 636, selection, winner, stars | `--c-mark` = 2px `ink` ring + text label "Reaper" (v1 UI) | s01, s04, s05, s06 |
| Coin / chance | `--c-coin` dashed `ink-2` (the only dashes) | s02 cast, s05 tally |
| The crowd's count | `ink` | s05 tally |
| Post hoc | dotted stroke + "post hoc" badge, no hue | s06 |
| Context marks, histogram bars | `--context` | s01, s03 |

One teal role per view (I1 M19): s05 teal = even contests; the guess marker is the teal triangle **with its "you:" label**, outside the strip.

### 0.3 Reader-score store (feeds the nav badge and s11)
`src/state/reader.svelte.ts` (D5/D20), T2's tested shape, memory only (no `localStorage`), `window.claude?.hot` snapshot through `attachHotReload()`:
```ts
export const reader = $state({
  duel: [] as (boolean | undefined)[],                       // s00 writes, nav badge reads
  predictions: { short: null, original: null, wording: null, news: null } as
    Record<'short'|'original'|'wording'|'news', 'helps'|'none'|'hurts'|null>,  // s02 writes, s11 reads
  game: [] as (boolean | undefined)[],                       // s08 writes (X3), nav + s11 read
});
export function score(key: 'duel'|'game') { /* {hits, answered}, reactive when read */ }
```
`src/state/story.svelte.ts`: `story = $state({ s04: 2, s06: 3, … })` (SSR value = the h2 state; ScrollTrigger and the pills write the same field; T2 field names, I3 M-1).
- s04 and s05 guesses stay **local** (v1: no reader state). s11 never reads them. No new store field (D18).
- Store-dependent markup is gated on `onMount` (T2 G4) so the first client render equals SSR.

### 0.4 s06 amber ramp (validated, `dataviz/scripts/validate_palette.js --ordinal`)
v1 coloured the 600 cloud dots on a 10-step mix to a cobalt; the measure is word overlap, so v2 uses **amber** (TF-IDF, D10). A ramp from the surface to amber **fails** the 2:1 light-end floor (validator: `#F0D7C3` = 1.38:1), and 10 classes exceed the ~7-class limit. Adopted: **5 classes (deciles 1–2, 3–4, 5–6, 7–8, 9–10), single hue, extended through amber toward ink:**
- light, on `surface #FFF`: `#DFAD83 #D29359 #C77B2D #A2672F #7E542E` → **ALL CHECKS PASS**;
- dark, on `surface #000`: `#5E3A16 #8A5726 #B8743A #DE9F66 #EDCBAE` (lonely → crowded = least → most salient) → **ALL CHECKS PASS**.
- Both **fail on `surface-2`** (1.70:1 and 1.80:1), so **s06 must not be an `alt` section.** Dots keep a 0.8px stroke of the next-darker step; the legend is v1's "lonely ▭ crowded" gradient strip; the exact decile is in the readout and the table. Tokens for X1: `--tfidf-q1…q5` as `light-dark()` pairs. This is a visual quantisation only; no data changes (the decile stays in text).

---

## Card s00 · Hook game ("Warm-up round") — chapter *The contest* opener

**Copy (story.md order):**
1. Kicker "Warm-up round" (v1 UI, `s00.html:3`; now visible text, not `aria-hidden`).
2. Headline S0(a). Split: lead "Before we explain anything:" / rest "which caption did the crowd prefer?" (R1).
3. S0(b): b1–b2 ("You are a contestant. Every week The New Yorker … vote online.") in Lead style; b3–b6 as body (emphasis mode: `<strong>` on "pairs of real captions", "the crowd rated higher"; nothing else). Fact `a6_game_hook_pairs`. *The New Yorker* named here once (BRIEF rule 5).
4. Game (below).
5. S0(d) caveat, directly under the game tile.
6. S0(e) bridge.

**Tone / layout:** `cinema`. Prose at `measure` (cols 3–10). Game tile at `wide`: `surface-2` tile, radius 28. Inside, ≥1024: paper thumbnail cols 1–5, options cols 6–12 stacked vertically with v1's "or" between; <1024: thumbnail full width (max 360px), options stacked below. Progress row ("Pair 1 of 4" + 4 round dots) above, foot row (result line + Next) below.

**Drawings:** files 635, 654, 659, 636 in v1 round order (data-pair 1, 2, 3, 0) → credits "Contest 635", "Contest 653", "Contest 658", "Contest 636" (D4 offsets). 480 px WebP, full alt from `drawings.json` (R5 §2: the duel needs the full alt). The 636 here is a thumbnail; 636 large appears only at s01 (D17).

**v1 interactions → v2**

| v1 (s00.js) | v2 component · props · behaviour |
|---|---|
| 4 rounds, two caption buttons each (`answer`:156) | `HookGame.svelte` [CaptionDuel]. Options = `<button aria-pressed>` with `CaptionQuote size=md` inside a `surface` tile (≥44px, whole tile is the button), tag "A"/"B" in Small Inter `aria-hidden` (v1). Group `role="group" aria-labelledby` = v1 ask "Which caption did the crowd rate higher?". After a pick: both buttons `aria-disabled="true"` (not `disabled`; R5 G4); picked tile 2px `--c-you` ring + label "Your pick" (v1 UI); winner gets the "Crowd's pick" pill with an inline check icon (1.5px stroke, replaces v1's ink doodle). |
| Vote bars under both captions (`voteBlock`:101) | `VoteBar.svelte` (shared with s03): one segmented bar, `--vote-1/2/3`, 2px gaps, 8px tall, widths ∝ counts; `role="img"` + v1 aria-label "{n1} not funny, {n2} somewhat funny and {n3} funny votes"; meta line "{mean 2dp} average from {total} votes" (v1); legend row (swatch + count, `aria-hidden`, v1). |
| Hint "Tap a caption to lock in your call…" (JS-added) | v1 UI, `.js-only` paragraph under the options. |
| Result line `#s00-result` aria-live (`answer`) | The island's single polite region. Text v1: "Right. The crowd preferred B, by 0.47 points." / "Not this time. …" (`gap` from `mean_gap`, `format(gap, 2)`). Visible copy of the same sentence next to it (`aria-hidden`), so it is announced once. |
| Round dots `#s00-dots` (`renderDots`) | 4 dots, `aria-hidden`; current = ring, hit = filled `ink` + check, miss = hollow + cross (icons, not colour alone). |
| "Next pair" / "See your score" (`nextBtn`) | Pill button (v1 strings). Focus → first option of the next round (R5 G4). Round swap: 0.3s cross-fade of the round body; thumbnail paper stays in place. |
| Summary (`finish`:211) | "You called {k} of {N}." as `<p tabindex="-1">` that receives focus (not also announced; R5 G4). v1's four "said" lines verbatim (perfect / sharp / "Exactly what a coin would expect…" / "The crowd is hard to read…"). Marks row: 4 thumbnails (`alt=""`, I3 #9) each with check/cross icon. v1 note "Your calls are kept for the last screen. Now meet the drawing behind the last pair." |
| "Play the pairs again" (`againBtn`) | Resets local state and `reader.duel = []`; focus to round 1 first option. |
| Data fallback (static `data-win`) | Not needed: the winner side comes from props at build time. |

**Props (≈2.5 KB):** `rounds: {drawing:{src,width,height,alt,official}, a:{text}, b:{text}, win:'A'|'B', gap:number, votes:{A:[n1,n2,n3,mean], B:[…]}}[4]` built from `game_pairs.hook_pairs[]` (`display_order`, `winner|loser.text`, `votes_1_not_funny`, `votes_2_somewhat`, `votes_3_funny`, `mean`, `mean_gap`) in v1 round order; `facts: [{id:'a6_game_hook_pairs', display}]`. Image URLs from `getImage()` in `S00HookGame.astro` (D6, T2 G12).

**SSR default / no-JS (D12, R5 G2):** all four rounds stacked, each with its thumbnail, the two captions as plain text tiles, and a closed `<details class="nojs-only"><summary>Show the crowd's pick</summary>` holding v1's reveal sentence "The crowd preferred B, by 0.47 points." plus the two vote-count sentences (v1 aria-label wording) — nothing else (I1 §4). v1 static progress line "{{a6_game_hook_pairs}} pairs, each written for one drawing. The crowd's pick is named under each pair." stays `.nojs-only`. Buttons, hint, dots, Next and summary are `.js-only`. JS mode before a pick: no AX node contains the answer (I3 #29; the `<details>` is `display:none`).

**Hydration:** `client:load` (first scene under a type-only header).

**Keyboard / touch:** Tab/Enter/Space only; no arrow shortcuts (R5). Option tiles stack at <768px; ≥44px everywhere; captions `overflow-wrap:anywhere`.

**Table view:** none; the `<details>` blocks are the text twin (R5).

**Store:** `reader.duel[i] = ok` on each pick (i = round index in display order); "Play again" → `reader.duel = []`. Read by the nav badge (v1 text "Duel –/4, Game –/7", owned by X1). s11 does not read `duel` (v1 `s11.js` reads only `predictions` and `game`).

**Primary motion (T3 s00):** *state change* — after a pick, both vote bars build from the left (`clip-path: inset(0 100% 0 0)` → `inset(0)`, 0.45s `power2.inOut`, 0.12s delay), the "Crowd's pick" pill fades/scales .92→1 in 0.2s (v1's `rotate(-6deg)` stamp is dropped, T3 O-4). Same in `full` and `compact`. `reduce`: instant. The h2 is never split or hidden (T3).

**Facts:** `a6_game_hook_pairs` (in 102). `a10_hook_gap_range` is a builder note only and **not** in the 102 → never rendered.

**Visually striking, honestly:** the scene is a dark room with one lit object per round: a white paper drawing and two large Newsreader-italic captions. Nothing else competes. The reveal is the data itself: two thin teal-ramp bars grow under the captions and show, in the crowd's own counts, how lopsided "clear-cut" was. The summary row of four tiny paper cards ends on the Reaper, and the next screen opens on that same drawing as a full white page (s01). The game hands over to the hero without a cut.

---

## Card s01 · The Reaper (636) — **page hero moment: zoom and frame (D17)**

**Copy:**
1. Headline S1(a). Split: lead "One drawing, {{a2_c636_captions}} punchlines," / rest "and a very tough crowd." (no qualifier involved).
2. Paper card 636 with v1 figcaption "The Reaper, drawing {{a10_hero_drawing}}" (v1 UI; the ring marker before it becomes the 2px ink ring swatch), then the D4 credit "Contest 636 · drawing from the NextML caption-contest dataset".
3. S1(b): b1–b2 ("Meet the Reaper… among them." + "Contestants sent … ratings.") in Lead style on the stage; b3–b6 as body (light part). Emphasis: `<strong>` on "The crowd is harsh" and on "still closer to 'not funny' than to 'funny'" (the qualifier is the point here, so it is the emphasised phrase; D1b satisfied). The caption "Yes, we all had the potato salad. Why?" becomes inline `<q class="cq">` (strip the straight quotes).
4. Draw column + histogram figure (below).
5. S1(d) caveat under the figure. 6. S1(e) bridge.

**Tone / layout:** a sticky **stage** `div data-tone="cinema"` (the zoom) followed by the light rest of the section; one `<section id="s01">`, one h2.
- Stage (≥1024, motion): `.scene--tall` `--scene-h:175svh` holding `.stage--sticky`. End layout: paper card cols 1–6 (≤720px wide, never upscaled), h2 + Lead cols 7–12, vertically centred.
- Light part: body at `measure` (cols 3–10); then at `wide` a 12-col row: draw column cols 1–4 (button, slip, pool note), histogram `<figure>` cols 5–12.

**v1 interactions → v2**

| v1 (s01.js) | v2 |
|---|---|
| Histogram of caption averages on 1–3 (`render`:33) | `HeroCaptions.svelte` [HeroHistogram]. 14 bins from `rating_hist`, bars `--context`, 2px gaps, 4px rounded tops; x axis 1–3 with ticks every 0.5 and HTML labels under 1/2/3 "not funny / somewhat funny / funny" (v1 words; the face stamps become 10px `--vote-1/2/3` swatches, R1 §0.1); y gridlines every 200 with "captions" on the top label (v1); median marker solid `ink-2` "median {1.29}" (`format(med,2)`); v1 annotation "Not one caption / averages 'somewhat funny'" with its arrow, in the empty right part, **as an HTML overlay** (D9a). |
| Pin "best" at load (`top5[0]`) | Ink ring pin "best {1.66}" (`--c-mark`). |
| "Zoom in" ↔ "Show the full scale" (`setDomain`:149) | `Pills.svelte` single toggle above the chart, `aria-pressed`, v1 labels. x domain tweens 1–3 ↔ 1–1.75 (svelte `Tween`, 0.45s `power2.inOut`; `reduce` 0). Zoomed ticks 0.1 (every other on phones, v1); v1 label "'somewhat funny' is at 2 →" / "somewhat funny →" on phones. |
| "Draw a random caption" / "Draw another" (`draw`:163) | Button above the slip (v1 strings; the hat icon is dropped as decorative). Draws from a shuffled bag of the **60 allowlisted** captions only (design §5b); `Math.random` only in the handler (T2 G11). Slip = `CaptionQuote lg` in a `surface-2` tile, label "Drawn at random", meta "Average {2dp} from {votes} votes: higher than {k} of the {600} sampled captions." (v1). The slip is the live region (`aria-live` + `aria-atomic`, v1). A teal (`--c-you`) pin "this one {2dp}" drops onto the chart and its bin fills teal. |
| Static slip "The best caption of all" | v1 UI; SSR default slip with "Average {{a2_c636_best_mean}}: the top of all {{a2_c636_captions}}, and still nearer 'not funny' than 'funny'." |
| Pool note (JS text) | v1 UI, SSR'd from data: "Each draw is one of {60} hand-checked captions from a random sample of {600} (of all {2,930}); unchecked text is never shown." The no-JS variant keeps v1's static note "Draws come only from hand-checked captions in a random sample of this drawing's captions." (`.nojs-only`). |
| Chart note `s01-chart__note` | v1 UI with facts `a2_c636_median_mean`, `a2_c636_best_mean`. |

**Props (≈4.5 KB):** `hist:{edges[15],counts[14]}`, `median`, `best:{text,mean}`, `bag: [text, mean(2dp), votes, below][60]` where `below` = number of the 600 sampled points with a lower `mean_rating`, **precomputed at build** from `similarity_636.points[].mean_rating` (same count v1 computes in JS, so the 600 means do not ship), `nSample:600`, `nAllow:60`, `nCaptions`, facts `{a2_c636_captions, a2_c636_median_mean, a2_c636_best_mean, a10_hero_drawing}`.

**SSR default:** full scale, all bars, median marker, best pin, best slip, annotation; Draw and Zoom `.js-only`. Figure title v1: "How the {{a2_c636_captions}} captions rated: average vote, from 'not funny' to 'funny'". SVG uses a phone-first `viewBox` width ≤400 with HTML labels (I3 I-5).

**Hydration:** `client:near` (default margin 0.5).

**Keyboard / touch:** both buttons; zoom `aria-pressed`; focus stays on Draw. No hover-only information.

**Table view:** 14 rows "Average rating (bin) · Captions" + rows "median" and "best" (R5). NEW headers.

**Store:** none.

**Primary motion — the page's zoom-and-frame (D17, T3 `zoomFrame`, R4 A2):**
- `full`: the stage opens as a **white sheet of paper filling the black stage**, with drawing 636 centred at its natural size (≤720 CSS px, start scale capped at `naturalWidth/renderedWidth`, T3). Scrubbed over 175svh (`scrub: 0.6`, `ease:"none"`): the **paper** element's `clip-path: inset(0% 0% 0% 0% round 0px)` → the final card rect `inset(t r b l round 12px)` (same number of values at both ends), and the card group `scale 1 → 0.92` plus `x` to cols 1–6. **The cartoon itself is never clipped, tinted or upscaled** (AGENTS §7, R4 A2). At progress 0.7 the h2 and the Lead rise in once (24px, 0.8s `power3.out`; triggered, not scrubbed; R4 principle 2; no SplitText because of `.fact`).
- `compact` (<1024): no sticky. Cinema band with the card at its final size, h2 and Lead stacked below; global rise-in only.
- `reduce`: final layout at once.
- The histogram has **no** second primary motion: the figure uses the global rise-in; the draw pin drops with a 0.42s translate (state change, `reduce` instant).
- Image: `Cartoon.astro size="lg"`, 720px WebP (D6), **not** the LCP any more (the header is type only, D17): `loading="lazy"`, `decoding="async"`, width/height set. **Flag for I3:** checklist #8 ("the hero has `fetchpriority=high`") needs rewording, because no image is in the first screen now.

**Facts:** `a2_c636_captions`, `a10_hero_drawing`, `a2_c636_total_ratings`, `a2_c636_share_not_funny`, `a2_c636_share_funny`, `a10_scale`, `a2_c636_median_mean`, `a2_c636_best_mean` (all in 102). **No stat tiles** (D18, I1 I11): the numbers stay in the sentence.

**Visually striking, honestly:** the most Apple-like moment on the page, and the only one. After the dark duel, the screen turns into one white page with one drawing on it. Scrolling folds that page into a card that takes its seat in the grid, and the headline arrives beside it: "One drawing, 2,930 punchlines…". Then the lights come up on the histogram: a crowd of grey bars piled against the 'not funny' end of an axis that runs empty to 'funny'. The emptiness is the finding, and v1's own annotation names it. "Draw a random caption" pins a real, hand-checked caption into that pile.

---

## Card s02 · Four questions (prediction cards)

**Copy:** Headline S2(a), split lead "Contestants hear four pieces of advice." / rest "We tested each one." · S2(b) b1–b2 Lead, b3–b4 body ("Our cast: …" "Do not underestimate the coin.") · cast row · four cards (story.md "Prediction cards" block verbatim: title + prompt; the options are v1 UI "goes with higher ratings / makes no difference / goes with lower ratings") · status line (v1 UI) · S2(d) caveat · S2(e) bridge.

**Tone / layout:** `alt` (surface-2 section; tiles inside switch to `surface`, T4). Prose at `measure`. Cast row at `wide`, one line of five chips. Cards: 2×2 grid at `wide` (each tile 6 cols, radius 28); <768: one column (not a horizontal track: radios inside a snap track hurt keyboard use, R5).

**Cast row (v1 `s02-cast`, `aria-label="The cast"` v1):** each chip = the entity's real chart encoding, so the row is the page's colour key: You = teal dot; the Reaper = 2px ink ring; the Crowd = three `--vote-1/2/3` swatches; the Model = ink square; the Coin = dashed `ink-2` circle. Labels v1 ("You", "the Reaper", "the Crowd", "the Model", "the Coin").

**v1 interactions → v2**

| v1 (s02.js) | v2 |
|---|---|
| Four `<fieldset>` radiogroups (`helps/none/hurts`), `data-key`, `data-dir` | `PredictionCards.astro` (no island, T2 #3): native radios inside 44px pill labels (segmented look, `:has(:checked)` → `ink` fill, `surface` text). `data-key` and the grading map `data-dir` kept verbatim (`short`=`hurts`, `original`=`hurts`, `wording`=`none helps`, `news`=`none`; W1_G3 B1/I1). The four doodles are dropped (decorative, R1 O-18). |
| On change → `reader.predictions[key]`, "You said: higher/no difference/lower" + arrow doodle (`paint`) | Astro `<script>` importing `reader` (T2 tested): writes `reader.predictions[key] = value`; renders v1 "You said: {higher\|no difference\|lower}" with an inline up / equals / down arrow icon (1.5px stroke; the icon carries the direction, AGENTS §7). On load, if the store already has values (hot reload), checks the radios and paints them. |
| Status `#s02-status` aria-live: "{n} of 4 answered…" / "All 4 calls are in…" + link "the verdicts" | v1 strings, polite, link `#s11`. One message per change (R5 s02). |
| — | **NEW (I1 accepted):** a small arrow link in each tile's corner to its test scene (`#s05`, `#s06`, `#s07`, `#s09`), `aria-label="Go to the test"`. It does not reveal the answer. |

**SSR / no-JS:** the four cards with working native radios (not stored); `.nojs-only` line **NEW** "Without JavaScript, the verdicts show the answers directly." (R5).

**Hydration:** none (Astro `<script>`, ~1 KB).

**Keyboard:** native radio arrows within a group (W3_G2 M7). **Table view:** none (a form).

**Store:** `reader.predictions.{short, original, wording, news}` ∈ `helps | none | hurts`. s11 reads them with `dir.split(' ').indexOf(p) >= 0` (story.md grading map). This is the main hand-off to X3's s11.

**Primary motion (T3 s02): lit paragraph** on S2(b) b1: the four tips "keep it short", "be original", "polish the wording", "joke about the news" are `<strong>` and scrub from `ink-2` to `ink` in order (`litParagraph`, colour only, D9; no `.fact` in this paragraph, so it is safe). `full` scrub 0.6; `compact` `scrub:true`; `reduce`/no-JS fully lit (CSS default). Tiles use the global rise-in (0.08s stagger). The "You said" line fades in 0.2s.

**Facts:** none.

**Visually striking, honestly:** a calm grey room after the hero. Four big questions in Title-size Inter ("Keep it short?" "Be original?" "Polish the wording?" "Joke about the news?"), each with a three-way pill switch, read like a product comparison grid. The scroll lights up the four tips in the paragraph above them one by one. The cast row is not decoration: every chip is the exact mark that entity wears in later charts, so the reader learns the colour key here.

---

## Card s03 · How the contest works (mini contest + glossary)

**Copy:** Headline S3(a), **no split** (Display, 11 words; R1's mid-sentence split is declined) · S3(b) b1–b2 Lead, b3–b6 body; the two quoted captions become `<q class="cq">` · mini contest · ladder · glossary aside (story.md glossary block = v1 `s03-gloss`: "z within drawing" open, `<details>` "pp, ρ, likely range and post hoc") · S3(d) caveat · S3(e) bridge.

**Tone / layout:** `light`. Prose at `measure`. Contest at `wide`: ballot cols 1–7, ladder figure cols 8–12 (<1024: stacked, ladder below). Glossary: `surface-2` tile radius 28 at `measure`, after the contest and before the caveat (story.md: "sidebar after scene 3"). ρ needs the Inter greek face (D7).

**v1 interactions → v2**

| v1 (s03.js) | v2 |
|---|---|
| Ballot head "Rate each caption for the Reaper drawing, as a voter would." (the "Ballot" badge is dropped) | v1 UI text. |
| 3 captions × 3 vote buttons (`aria-pressed`, group "Your vote on caption A/B/C") | `MiniContest.svelte`. Captions `CaptionQuote md` in `surface-2` tiles, tag A/B/C. Vote pills 44px with a `--vote-n` swatch + word (v1 words). |
| Reveal per caption (`reveal`:53): crowd bar + legend "of {votes} votes" + ticker "Average {m0} → {m1}", "z in drawing {z0} → {z1}" | `VoteBar.svelte` (shared) + ticker rows (v1 labels "Average", "z in drawing"; `format(m,3)`, `format(z,2,{sign:true})`). **D17 allows one count-up on the page (s05), so the v1 number tick (600 ms) becomes an instant swap of the "→ new" value with a 0.2s fade.** |
| Live region `#s03-live` | v1 sentence "Your 'funny' moved the mean of caption A from 1.660 to 1.663. The crowd: 219 not funny, 94 somewhat funny, 84 funny." (values computed). |
| Ladder (`renderLadder`:114): vertical z axis −3…+4, rungs every 0.5, sideways grey histogram "grey bars: all {2,930} captions", "average" at 0, ghost rungs "? one of your three", revealed marks with tag, z, "you: {word}", caption | SVG ladder (rails + rungs) + **HTML** labels positioned in % (D9a). Ghost marks hollow `ink-2`; revealed marks `ink` dot + label; "you:" chip with the vote swatch. |
| Ladder note (`renderNote`) | v1 sentences verbatim (speck sentence with `format(biggest,3)` and `format(gap,2)`; "Your ranking matches the crowd's order." / "You rated A above B; the crowd did the opposite." / "You gave all three the same vote…" / "Vote on the others to place them too."). |
| "Skip the vote: show the crowd's verdict" | v1 UI button, `.js-only`; reveals all three, announces "All three captions are on the ladder." (v1), focus to the ladder title (`tabindex=-1`, R5). |

**Props (≈2 KB):** `examples:[{caption, not_funny, somewhat_funny, funny, votes, z}][3]` (from `cartoon_636.examples`, ballot order 1, 2, 0 as v1), `rating:{mean, sd}`, `hist:{edges,counts}`, `nCaptions`, facts `{a2_c636_captions}`.

**SSR default / no-JS:** the three captions with v1's static crowd lines ("The crowd: right about average…", "…far below average…", "…the top caption of all {{a2_c636_captions}}.") visible; the ladder rendered with all three marks placed (v1's "skip" end state, T2 #4); the static ladder note (v1 `s03-ladder-note`). Vote pills and Skip are `.js-only`. JS mode: crowd lines hidden until that caption is voted (state set from JS on hydrate, never CSS; AGENTS §8); ladder starts with ghost rungs.

**Hydration:** `client:near`.

**Keyboard:** pills Tab/Enter; focus stays on the pressed pill. **Table view:** 3 rows "Caption · not funny · somewhat funny · funny · votes · z" (T2) inside the ladder figure.

**Store:** none.

**Primary motion:** *rung reveal* — when a caption is revealed, its ghost rung resolves into the labelled mark sliding in 10px from the left (0.36s `power2.inOut`, v1 timing), and the vote bar builds (0.45s clip-path). `compact` same; `reduce` instant. No count-up (D17).

**Facts:** `a2_c636_median_votes`, `a2_c636_captions`; glossary: `a7_matched_topical_somewhat_funny`, `a7_matched_plain_somewhat_funny`, `a7_extreme_gap_pp` (all in 102). **No SE bar** on the live mean (I1 M22: omitted).

**Visually striking, honestly:** the reader votes like the crowd and immediately sees how small one vote is: the average moves in the third decimal while the three captions sit metres apart on the ladder. The ladder is a tall, quiet axis with the whole drawing's distribution as a grey shadow behind it, so "z within drawing" is learned by placing three real captions, before the glossary defines it.

---

## Card s04 · Can you trust this data? (exposure)

**Copy:** Headline S4(a), split: lead "In most contests the voting software plays favourites," / rest "so the main tests use the {{a2_uniform_pools}} contests where exposure was about even." The lead uses the Title scale (22 words; R1). The qualifier "about even" stays with its claim in the rest (D1b). · Guess (story.md "Guess" block = v1 `s04-guess-q`) · three steps = S4(b) split exactly as v1 `data-step` 0/1/2 · S4(d) caveat · S4(e) bridge.

**Tone / layout:** `light`. Guess row at `measure`. Scrolly at `wide`: steps cols 1–5, sticky figure cols 6–12 (≥1024 + motion; `--scene-h` ≈240svh, 1 step per ~80svh, T3). <1024: figure stacks **above** the steps; v1's live caption `#s04-cap` under the pills replaces the step stack (v1 W2_G3 I5).

**v1 interactions → v2**

| v1 (s04.js) | v2 |
|---|---|
| Guess: "No link / A little / Strongly" (`aria-pressed`) + "Skip the guess" link | Pills (v1 labels) + link. Output `#s04-guess-out` (v1 text): "**You said: A little.** It depends on the contest: almost no link where every caption was shown equally, a strong one where the software picked favourites. Compare the two below." **No guess pin on the chart** (D18, I1 I8). Skip moves focus to the figure (`tabindex=-1`). |
| State pills "Even: the Reaper / Uneven example / All pools" (`go`) | `Pills.svelte` in the figure header (v1 labels, `aria-pressed`). Write `story.s04`. |
| Scrolly steps (`CW.scrolly`, offset 0.55) | `scrollySteps(sceneEl, e => story.s04 = e.index)` (T3), `full` only. |
| States 0/1: 400-caption scatter, x = mean rating 1–1.65, y = times shown (log, ticks 50…1000), dot area ∝ votes; annotations "Contest 636, the Reaper: even exposure" / "every caption shown about equally often" / "Contest {855}: uneven exposure" / "shown most, rated high" + arrow; key "A random sample of 400 of N captions… from {min} to {max} votes per caption." + two size-legend dots (`setKey`) | `ExposureChart.svelte` [ExposureSpotlight]. Even dots `--c-uniform` (fill .55, stroke .9); uneven dots `--c-adaptive` (fill .25, `ink-2` stroke); bigger dots behind. All annotation text in HTML overlays (D9a); numbers computed as v1. |
| State 2: stacked histogram of per-contest exposure ρ (20 bins of 0.05); even solid, uneven hatched; labels "{22} even contests", "{359} uneven (hatched)"; "Reaper" ring; 855 ringed; contest 540 hollow below "contest 540 (random allocation): sanity check only"; key "Each bar counts contests. Solid: … Hatched: …"; recompute badge | Same marks: even bars `--c-uniform`, uneven bars `--c-adaptive` + 45° hatch (`<pattern>`; v1's label says "(hatched)", so the hatch stays), 2px gaps; 636 ink ring + "Reaper"; 855 small ink ring; 540 hollow `ink` circle in its own row. Badge "website recomputation" (Badge `recompute`) shown in state 2 (W2_G3 I3). Header line v1: "Typical correlation between exposure and rating: even {{a2_rho_uniform}} uneven {{a2_rho_uneven}}". |
| `svgLabel()` + `#s04-live` (button-driven only, wide) | The island's polite region; announced on pill clicks only (R5). |
| `#s04-twin` sr sentence | Becomes the table-view caption (v1 sentence, computed). |

**Props (≈11 KB):** `even:{pts:[votes, mean(3dp)][400], rho, median_votes, min_votes, max_votes, n_captions, sampled, file}`, `uneven:{…same…}` from `exposure_two_contests`; `bins:{even:int[20], uneven:int[20]}`, `p636`, `p855`, `p540` (ρ), `cohortStats:{even:{n,min,median,max}, uneven:{…}}`, all precomputed at build from `length_by_pool.pools[].{exposure_rho, cohort, image_id}` (public/data, read with `readExport`); facts `{a2_rho_uniform, a2_rho_uneven}`. The 381 per-pool values do not ship.

**SSR default / no-JS:** state 2 "All pools" (the h2's claim; D12, R5), recompute badge visible, the three step texts in reading order. Pills and the guess are `.js-only`. JS mode: the state follows the scroll position on hydration (step 0 when the reader arrives from above).

**Hydration:** `client:near`.

**Keyboard:** pills; marks `aria-hidden`; one `role="img"` label per state (v1 `svgLabel`). **Table view (NEW headers):** "Group · Contests · Lowest · Median · Highest correlation" for even and uneven, plus a "Contest 540 (sanity check)" row; and per scatter contest "Contest · Captions sampled · Correlation". Every state is in it.

**Store:** none (v1: the guess is local).

**Primary motion — scrollytelling (T3 `scrollySteps`):**
- 0 → 1: the 400 dots glide from the even layout (a flat band: all shown about equally) to the uneven layout (a rising diagonal: shown most, rated high). Dots are paired by rating rank, as v1 does, so each dot visibly moves. 0.75s in v1; v2 uses 0.5s `power2.inOut`, CSS `transform` on `<circle>` (more than 300 marks, T2).
- 1 → 2 (`full` only): the 400 dots of contest 855 **contract into the single ringed 855 marker** at its place in the histogram while the bars fade in around it (0.5s). One contest becomes one count among 381; the reverse plays on scroll-back. This is a transition between v1's existing states, with no new state, mark or label. If it proves fiddly, fall back to v1's cross-fade.
- `compact`: pills drive the state, same tweens. `reduce`: instant (≤150ms fade).

**Facts:** `a2_uniform_pools`, `a1_window`, `a2_rho_uniform`, `a2_uneven_pools`, `a2_rho_uneven`, `a2_uniform_captions`, `a2_uniform_ratings` (all in 102).

**Visually striking, honestly:** the argument is made by movement. The same 400 dots go from a flat line (even contest, shown equally) to a slope (the software's favourites got more votes). They then collapse into a single dot that takes its place among the 381 contests, where the 22 even contests sit in a teal pile at zero, far from the grey hatched mass near one. The reader sees why the main tests use only the teal ones.

---

## Card s05 · Advice one: keep it short — **chapter *The idea* hero moment: "381 pools fall into place" (D17)**

**Copy:** Kicker "Advice one: keep it short" (v1) · Headline S5(a), split: lead "Long captions rate lower:" (Display) / rest "the longest tenth sits below its drawing's average in {{a2_longest_below_avg}} of {{a2_course_pools}} pools." (Title; the two facts weight 700 in `ink`, R1) · Guess (story.md "Guess" block = v1 `<label for="s05-range">`) · strip · S5(b) as one body paragraph after the figure (v1 order: panel first, then body) · S5(d) caveat · S5(e) bridge.

**Tone / layout:** head band `cinema` (kicker + h2, ~70svh, chapter opener; R1) then the rest `light`. Guess panel at `measure`. Strip figure at `media` width (90rem): counter + toggle row on top, recompute line, strip, tally, readout. <1024: same order, strip full width, readout below.

**v1 interactions → v2**

| v1 (s05.js) | v2 |
|---|---|
| Slider 0…381 (`<input type=range>`, `aria-valuetext` "{v} of {N} pools"), output "?", "Lock in my guess", "Skip, just show me" | `LengthStrip.svelte` [T1 `LengthDeciles`; renamed because v1 is a strip, not deciles]. Native range, 16px+, single-tap on the track works (WCAG 2.5.7). v1 strings. After lock: range disabled, `aria-valuetext` "… (your guess)"; after skip, the output shows "–". Focus → the counter after the reveal (R5). |
| Reveal (`moveTo(field, 1700, 1)`): dots drop from 0 to `longest_z`, the counter follows landed dots | **The hero moment** (below). |
| Counter `#s05-counter` (`aria-hidden`): "**{n}** of {N} pools where the longest tenth scores below its pool's average" | v1 strings; big number weight 650–700, proportional figures. The visible number is an `aria-hidden` animated copy; the real value is the h2 fact (R5 G7, I3 M-8). |
| Toggle "Longest tenth / Shortest tenth" (`aria-pressed`) | `Pills.svelte` (v1 labels). Clicking before the reveal reveals (v1). Dots glide (0.45s); the counter **jumps** to the new total (the count-up is used once only, D17). Live message v1: "Shortest tenth: below its pool's average in {n} of {N} pools." |
| Strip: 381 dots in contest order, y = z (−0.6…0.45, ticks ±0.25/−0.5, "average", "below average" band), even dots filled teal, uneven hollow grey, bracket "filled: {22} even contests", "Reaper" ring, axis note "one dot per pool, in contest order; height = SD above or below its pool's average" | Same encodings: even `--c-uniform` filled + 0.6 surface ring; uneven hollow `--context` stroke; below band = `surface-2` rect; zero line `axis`; 636 2px ink ring + "Reaper" HTML label; bracket + labels in HTML (D9a). Contest 540 excluded (`in_381_count:false`). |
| Tally (`drawTally`): track 0…N, crowd bar (`ink`) to the count, coin dashed at N/2 "coin flip: about half", "the crowd: {n}", your guess triangle "you: {g}" (live while dragging) | Same. Crowd bar `ink`, 4px rounded end; coin `--c-coin` dashed; **your guess: teal triangle + "you: {g}" label, drawn while dragging and kept after the reveal; the axis never rescales** (D17). No gap shading (D18 lists gap shading among rejected devices; the guess mark and the crowd bar on one fixed axis already show the gap). |
| Browse pools: hover (mouse), tap, ←/→ ±1, PgUp/PgDn ±10, Home/End, `r` = Reaper; `role="slider"` on the box with `aria-valuetext` (`showPool`, `nearest`) | Same model. One focusable strip `role="slider"`; hit test = linear nearest-x search with v1's 0.35 y-weight inside a 24px radius (R5 G5; no `d3-delaunay`); `touch-action: pan-y`. Focus ring = extra SVG circle (Safari, R5 G4). |
| Readout `#s05-readout`: thumbnail + "Contest {id}, even exposure, {n} captions" + "Longest tenth: −0.29 SD. Shortest tenth: … SD." + v1 key sentence | v1 strings. Thumbnail = `.paper` 96px (alt from `drawings.json`) for the 22 uniform pools only (v1: only pools with a drawing). **Flag (D4 vs v1):** v1 prints the *file* id. For the 22 uniform pools, print `drawings[id].official_contest` (file 654 → "Contest 653"). For the 359 uneven pools no mapping ships, so keep v1's id. I1 to confirm. |
| Recompute line: badge "website recomputation" + v1 sentence | Kept verbatim (W2_G3 I3). |
| `#s05-table` (sr-only) | Visible `TableView` with v1's own caption and headers ("Group · Pools · Longest tenth below average · Mean z of longest tenth · Shortest tenth below average"; I1 M9: no medians). Both toggle states are in it. |

**Props (≈13 KB):** `pools: [image_id, isUniform(0/1), longest_z(2dp), shortest_z(2dp), n_captions][381]` (9.3 KB measured; v1 order = sort by `image_id`), `summary.by_cohort` (pools, `longest_below_zero`, `mean_longest_z`), `thumbs: Record<id, {src,w,h,alt,official}>` for the 22 uniform ids (~3 KB, `getImage` 480 px), `i636`, facts `{a2_longest_below_avg, a2_course_pools}`. Source: `public/data/length_by_pool.json` read at build (`readExport`).

**SSR default / no-JS:** the **revealed** strip (dots at `longest_z`), counter "371 of 381 …" (computed), tally with the crowd bar, no guess mark, readout on the Reaper, table view; guess block `.js-only`. JS mode on hydration: if the reader has not guessed **and the figure is still below the viewport**, set the dots to the zero line and the counter to "?" (`gsap.set`/state from JS only; T2 §0). If the figure is already on screen (deep link), keep it revealed and treat it as skipped.

**Hydration:** `client:near` (margin 1, so the pre-guess state is set well before the figure is seen).

**Store:** none (v1: the guess is local; s11 does not use it).

**Primary motion — the hero moment (D17, R4 S2):**
- On "Lock in my guess" / "Skip": the 381 dots fall from the zero line to their `longest_z` **in contest order** (v1). Each dot takes 0.42s `power3.out`; starts are spread over 0.8s (AGENTS: stagger ≤0.8s total), with **636 held to the end**. Its 2px ink ring then draws itself (DrawSVG 0.3s) and the "Reaper" label fades in.
- At the same time the counter counts up with the landed dots below zero (v1 logic) and ends on the exact computed string. This is **the page's only count-up** (D17; `countUp` on the `aria-hidden` copy). The tally's ink bar grows to the count, next to the teal "you" triangle that stays where the reader put it.
- `compact`: same (the moment is click-driven, not scroll-driven). `reduce`: final state at once, counter final, ring drawn. No-JS: final state.
- After the moment: a single polite announcement (v1): "Longest tenth: below its pool's average in 371 of 381 pools. Your guess was {g}."

**Facts:** `a2_longest_below_avg`, `a2_course_pools`, `a2_c636_longest_z`, `a10_longest_below_uniform`, `a10_longest_below_uneven`, `a2_longest_z_uniform` (all in 102).

**Visually striking, honestly:** the chapter's one big moment. The reader commits a number on a slider, then watches 381 contests fall one after another below a line, almost all of them, while a big counter climbs past their guess. The axis never moves, so a wrong guess stays visibly wrong (the teal "you" mark against the ink bar), and the dashed coin mark at half shows what "no effect" would have looked like. The Reaper drops last and gets its ring. "Shortest tenth" then lets the same dots settle back around zero: brevity alone is no guarantee.

---

## Card s06 · Advice two: be original?

**Copy:** Kicker "Advice two: be original?" (v1) · Headline S6(a), split: lead "Not exactly: familiar ideas rate higher," / rest "and isolated captions rate lowest." · four steps = S6(b) split exactly as v1 (`data-state` 0, 3, 2, 1; the last sentence of S6(b), "Fitting the picture closely…", belongs to the image-fit aside, as v1) · aside "And fitting the picture?" (v1 h3) · S6(d) caveat · S6(e) bridge.

**Tone / layout:** `light`, **on `surface`, not `alt`** (the amber ramp needs it, §0.4). Scrolly: steps cols 1–4, sticky figure cols 5–12 at up to `media` (≥1024 + motion; `--scene-h` ≈320svh, T3). Controls in one row above the plot (A§9): state pills; then the state's sub-row (lonely/crowded + ←/→ for states 0–1; Measure + Neighbours for state 3). <1024: figure above, v1's live caption `#s06-cap` under the pills. Image-fit aside at `wide`: 635 paper card cols 1–5 (credit "Contest 635"), text and list cols 7–12.

**v1 interactions → v2**

| v1 (s06.js) | v2 |
|---|---|
| State pills (v1 order): "The Reaper's map" (0) · "All pools" (3) · "Even contests, by tenth" (2) · "The Reaper, by tenth" (1) | `Pills.svelte`, v1 labels and order; writes `story.s06`. `scrollySteps` (`full`). Never both measures at once (story.md S6(c)). |
| State 0: 600-point map (equal-scale axes, "the axes mean nothing"), coloured lonely→crowded; outlined = 60 readable captions; header "The Reaper: 600 of 2,930 captions, similar wording sits close…" + ramp "lonely ▭ crowded" + post hoc badge | `SimilarityExplorer.svelte` [SimilarityCloud]. Dots on the **amber 5-class ramp** (§0.4); readable dots 1.3px `ink` stroke; selection = 2px ink ring (an extra circle). Header and ramp legend in HTML (v1 text). Post hoc badge. |
| Select a point: hover (mouse, 18px), tap, ←/→ through readable captions by density, Home/End; "Show a lonely caption" / "Show a crowded caption" (deciles 1–2 / 9–10, random); Prev/Next buttons (v1 aria-labels) | Same. Hit = linear nearest within 24px (R5 G5). The map is one `role="group" aria-roledescription="caption map"` (v1 label). The readout shows the caption as `CaptionQuote md` only if `allowlisted` (design §5b), else v1 "Caption text not shown: only hand-checked captions are displayed."; plus "Rating {2dp} ({z} SD), {votes} votes, crowdedness tenth {d} of 10." and "Nearest neighbour in the pool: ‹q›" (v1). Live: "{text or 'Hidden caption'}. Rating x, crowdedness tenth d." (v1). |
| State 1: the same dots poured into 10 tenth-columns by rating (1–1.7), decile mean bars (light fill + 2.5px ink mean line), ten-best stars above the columns ("none" where zero), end labels | Same; bars = the decile's ramp class at 0.45 opacity; mean line `ink`; stars **ink** (`--c-mark`), 2px surface ring; "none" text (v1). Header v1 "The Reaper, by crowdedness tenth. Each star is one of the 10 best captions." + badge "post hoc, one drawing". |
| State 2: even contests' mean z by tenth (word overlap, post hoc), bars around 0, end labels "−0.42 SD"/"+0.42 SD" (computed), "drawing's average" | Bars `--c-tfidf` amber with the **dotted** `ink` outline (post hoc, T4), 4px rounded data end; v1 header and readout text; badge "post hoc". |
| State 3, Measure "Word overlap": 3-lane beeswarm of per-pool TF-IDF ρ (22 / 359 / 540), medians, Reaper ring, "no link" at 0; badge "website recomputation, post hoc" | Deterministic v1 swarm (`swarm()`, 20 lines) **computed in SSR** (T2, I2 M-19). Even lane amber filled; uneven lane amber hollow (1px); 540 amber hollow, larger, with v1 label "contest 540 (random allocation, sanity check only)". **Amber in every lane; lanes are told apart by position and label** (I1 M19). Median ticks `ink` + "median {2dp}". |
| State 3, Measure "Meaning": official MiniLM medians per group, Neighbours 5/10/20 (`aria-pressed`, aria-label "{k} nearest neighbours"), tween 0.45s; v1 readout "Per-pool MiniLM values were not available to us…" | Teal (`--c-minilm`) median ticks + labels; amber dots hidden; badge "official". k pills built from `official_k_sizes_fluency_adjusted_median` keys. **No count-up, no lighting of 22 dots** (I1 I3, D18). |
| `#s06-table` (decile table) | Visible `TableView` with v1's caption and headers ("Tenth · Reaper: mean rating of all its captions · Reaper: how many of the 10 best captions · Even contests: mean z, word-overlap measure (post hoc)") + a second **NEW** table for state 3: "Group · Word overlap (post hoc): median per pool · Meaning (MiniLM), 5 / 10 / 20 neighbours" (every toggle state; R5 G8). |
| Image-fit list (JS-built from `families_examples`) | `ImageFitAside.astro`, **SSR**, no island (T2 #7b). Three items sorted by `image_fit` descending: `CaptionQuote md` + v1 meta "Image fit: {fit_level} ({3dp})" and "Crowd rating: {2dp} from {votes} votes". `<ol>` aria-label v1 "Three captions for this drawing, from closest to loosest image fit". The 635 card is flat (v1's tilt is dropped). |

**Props (≈9 KB):** `lanes:{uniform22:[pool, tfidf_rho(3dp)][22], uneven359:[…][359], random540:[…][1]}` (~6.4 KB), `swarm` offsets precomputed at build (or computed in the island from the same function), `decMeans[10]`, `top10Deciles[10]`, `curve[10]` (`tfidf_decile_curve_uniform22.mean_z_by_decile`), `kMedians` (`official_k_sizes_fluency_adjusted_median`), `poolCaptions`, facts for the step texts. **The 600 cloud points are not props** (compact they are 21 KB, over D8): they are fetched lazily with `loadData('similarity_636')` (D13, D15a) right after hydration. Until they arrive, the state 0/1 pills are `aria-disabled` and the chart stays in state 3. If the fetch fails, it stays there; the step texts carry the finding.

**SSR default / no-JS:** state 3, "All pools", measure "Word overlap" (R5; the four step texts in reading order), with the "website recomputation, post hoc" badge and the readout sentence (v1 "Dots: our website recomputation…"). The image-fit aside is fully SSR'd. JS mode: state follows the scroll position (state 0 when arriving from above).

**Hydration:** `client:near`.

**Keyboard:** pills; map ←/→/Home/End over the readable captions (I3 #24); Prev/Next and lonely/crowded duplicate it for touch. Escape clears the selection. Live region: button and keyboard selections only.

**Store:** none.

**Primary motion — scrollytelling, with v1's "pour" as the signature transition:**
- Entering state 1 (the last step) from the map layout: the 600 dots **pour from their map positions into the ten tenth-columns**, staggered by density as in v1 (`tt = t·1.35 − density·0.6`), 0.9s total with ≤0.8s stagger, CSS transforms. The decile bars rise under them, then the stars land above (0.2s fade).
- Other state changes: 0.45s `power2.inOut` cross-fades; Measure and k tweens 0.45s.
- `compact`: pills, same tweens. `reduce`: instant.
- This is not a chapter hero (D17 puts The idea's hero in s05). It is the scene's one primary motion.

**Facts:** `a2_uniform_pools`, `a3_positive_minilm_uniform22`, `a3_rho_minilm_uniform22`, `a3_rho_minilm_uniform22_fluency_adj`, `a3_decile_gap_minilm_uniform22`, `a3_decile_gap_minilm_uniform22_ci_low`, `a3_decile_gap_minilm_uniform22_ci_high`, `a3_ph_tfidf_decile_bottom_z_uniform22`, `a3_ph_tfidf_decile_top_z_uniform22`, `a10_636_top10_in_bottom_decile`, `a10_636_top10_n`, `a10_636_top10_in_top_decile`, `a4_clip_median_rho`, `a4_clip_positive_drawings` (all in 102; the post-hoc ones keep "(post hoc)" in the copy).

**Visually striking, honestly:** a field of 600 real captions as warm amber points, pale where an idea is lonely and deep where it is crowded. The hand-checked ones can be read in serif italics as you step from lonely to crowded, and the reader finds for themselves that many lonely captions are keyboard mash. Zooming out turns each contest into one amber dot on a "no link" line, with the even contests all to its right. In the last step the cloud pours into ten columns, and the ten best captions land as stars in the middle tenths, "none" at either extreme. The twist (crowded means common, not best) appears without a word added.

---

## 6. Sticky and motion budget for s00–s06

| Scene | Sticky (≥1024, motion) | Primary motion | Count-up |
|---|---|---|---|
| s00 | none | vote bars build (click) | no |
| s01 | 175svh stage | **zoom and frame** (page hero, D17) | no |
| s02 | none | lit paragraph | no |
| s03 | none | rung reveal (click) | no (v1 tick → instant) |
| s04 | ≈240svh | scrollytelling; dots → one tally mark | no |
| s05 | none | **381 dots fall** (click; The idea's hero, D17) | **yes, the only one** |
| s06 | ≈320svh | scrollytelling; cloud pours into tenths | no |

Total sticky for these scenes is about 7.4 screens, within T3's whole-page plan (≈15–16 screens; I3 #38 ≤40%).

## 7. v1 parity checklist (every v1 control in s00–s06 has a v2 twin)

s00: picks ×8, Next, See your score, Play again, result live, dots, summary, `reader.duel` ✔ · s01: Draw, Zoom, slip live, best pin, pool note ✔ · s02: 12 radios, You said, status + link, `reader.predictions` ✔ · s03: 9 vote pills, Skip, live, ticker, ladder, note, glossary `<details>` ✔ · s04: 3 guess pills + output, Skip link, 3 state pills, steps, live, twin ✔ · s05: slider, Lock, Skip, 2 toggle pills, strip keys (←/→/PgUp/PgDn/Home/End/r), hover/tap readout, tally, live, table ✔ · s06: 4 state pills, lonely, crowded, prev, next, map keys, hover/tap, 2 measure pills, 3 k pills, live, table, image-fit list ✔.

**Dropped as decoration only (R1 O-18, T3 O-4):** stamps/face icons (→ labelled swatches), hat, doodles, ink-draw ticks (→ 1.5px icons), card tilt, `rotate()` stamp animations.

## 8. New UI strings for `COPY_ADDITIONS.md` (D2)

| String | Where | Note |
|---|---|---|
| "Show the crowd's pick" | s00, ×4 `<summary>` | R5/I1 accepted; the body holds only v1's reveal sentence + vote counts |
| "{n1} not funny, {n2} somewhat funny and {n3} funny votes." as visible text | s00 `<details>` | v1 aria-label wording, now visible |
| "Contest {official} · drawing from the NextML caption-contest dataset" | s00 thumbnails (label form "Contest {official}"), s01, s05 readout, s06 aside | D4 format |
| "Go to the test" (aria-label) | s02, 4 tile links | I1 accepted |
| "Without JavaScript, the verdicts show the answers directly." | s02 `.nojs-only` | R5, flagged |
| "Show the numbers as a table" | s01, s03, s04, s05, s06 table views | R5 G8 |
| "Average rating (bin)", "Captions", "median", "best" | s01 table headers | — |
| "Caption", "not funny", "somewhat funny", "funny", "votes", "z" | s03 table headers | words from v1 |
| "Group", "Contests", "Lowest", "Median", "Highest correlation", "Contest 540 (sanity check)", "Contest", "Captions sampled", "Correlation" | s04 table | — |
| "Group", "Word overlap (post hoc): median per pool", "Meaning (MiniLM), 5 / 10 / 20 neighbours" | s06 second table | — |
| "official" (badge) | s06 state 3 Meaning | v1 badge text already; listed for completeness |

Not new (v1 UI, kept verbatim): "Warm-up round", "Your pick", "Crowd's pick", "Pair i of N", "Next pair", "See your score", "You called k of N.", the four "said" lines, "Play the pairs again", "Drawn at random", "Draw a random caption", "Draw another", "Zoom in", "Show the full scale", "this one", "best", "median", "You said: …", "Skip the vote: show the crowd's verdict", "you:", "coin flip: about half", "the crowd:", "Reaper", every s04/s06 pill and annotation, the s05/s06 table captions and headers.

## 9. Open flags for X1 / X3 / validators

1. **Digit lint vs SSR data values** (§0.1): B1/X1 to whitelist `data-datum` (or equivalent) for export-derived numbers.
2. **I3 checklist #8** assumes a hero image with `fetchpriority=high`. Under D17 the header is type only; s01's 636 is lazy. Reword the check.
3. **s05 readout contest numbers** (file id vs official, D4): use the official number for the 22 uniform pools; v1's id for the uneven pools. I1 to confirm. The same question applies to s04's "Contest {855}" and "contest 540" (v1 file ids; no drawing is shown, so no credit rule applies).
4. **s03 ticker** loses its v1 number tick because D17 allows one count-up. If the coordinator reads D17 as covering only scroll and hero count-ups, the 0.6s tick can return.
5. **s06 lazy points:** the first hydration of s06 waits on `similarity_636.json` (112 KB raw, 16 KB gz). If the frame blocks `fetch` (D15 / I3 I-6 F2), states 0–1 stay disabled and the page still reads. B1's inline-JSON `loadData` path fixes it.
6. **s04 "dots contract into 855" transition** is a motion proposal between existing states. I1 and I2 should confirm that it adds no claim; the fallback is v1's cross-fade.
7. **Component names** follow T1, except `LengthStrip` (T1 had `LengthDeciles`) and `MiniContest` / `PredictionCards.astro` (from T2). X1 owns the final list.
