# COPY_ADDITIONS: new visible strings in v2

D2: the copy of `V1/story.md` stays verbatim. New words are allowed **only as UI micro-copy** (button,
toggle and table labels, "Show the crowd's pick" for no-JS, credit lines, nav labels, skip links, aria
text). No new claims and no new numbers.

**Every builder adds a row for each new visible or announced string** (including `aria-label`, live-region
messages, `<summary>` text and table captions) in the same change that introduces it. I1 reviews the table;
the "I1" column records the rulings (I1 G3, `V1/v2/validation/I1_G3.md` §2: all approved). Strings taken verbatim from v1 (`story.md`, `site/src/scenes/*.html`,
`base.html`) do not need a row.

## B1 (shared files)

| # | String (exact) | Where (file, element) | Kind | Why (v1 equivalent or decision) | Builder | I1 |
|---|---|---|---|---|---|---|
| 1 | Skip to content | `layouts/Base.astro`, `a.skip-link` | skip link | R5; v1 had only "Skip to the first game" (kept) | B1 (X1 §9) | approved (I1 G3) |
| 2 | The contest · The length · The idea · The wording · The news · Verdicts · Methods | `components/LocalNav.astro` (from `utils/chapters.ts`) | nav labels | D3; OV-54e (was "The world", without "The length"; opener eyebrows removed) | B1 (X1 §9) | approved (I1 G3) |
| 3 | Chapters | nav `aria-label`; compact nav summary before a chapter is current | nav micro-copy | X1 §9 | B1 | approved (I1 G3) |
| 4 | Menu | compact nav summary | nav micro-copy | R1, X1 §9 | B1 | approved (I1 G3) |
| 5 | Show the numbers as a table | `Figure.astro`, `TableView.astro` summary | table toggle | R5 G8, X1 §9 | B1 | approved (I1 G3) |
| 6 | Show the crowd's pick | `DetailsReveal.astro` summary | no-JS game answer | R5 G2 (accepted by I1 at G1) | B1 | approved (I1 G3) |
| 7 | Close | popover close button `aria-label` | aria text | v1 had it (base.js) | B1 | approved (I1 G3) |
| 8 | Your score so far: | nav badge, sr-only prefix | sr text | X1 §9 | B1 | approved (I1 G3) |
| 9 | Vertical position carries no data. | caption of any beeswarm (when a builder uses one) | figure caption | dataviz rule; I1 to confirm (no claim) | B1 (X1 §9) | approved (I1 G3); unused on the page, single-lane strips only |
| 10 | {figure title}: table | `Figure.astro` table region `aria-label` | aria text (derived) | X1 §9 | B1 | approved (I1 G3) |

## B2 (s00–s03)

| # | String (exact) | Where (file, element) | Kind | Why (v1 equivalent or decision) | Builder | I1 |
|---|---|---|---|---|---|---|
| 1 | {n1} not funny, {n2} somewhat funny and {n3} funny votes. (visible, prefixed "A: " / "B: ") | `S00HookGame.astro`, no-JS `<details>` per round | no-JS game answer | v1 `s00.js:106` aria-label wording made visible (X2 §8); "A:"/"B:" name the option | B2 | approved (I1 G3) |
| 2 | Go to the test | `S02FourQuestions.astro`, `a.s02-go` `aria-label` (links to #s05, #s06, #s07, #s09) | aria text | X2 s02 (I1 accepted at G1); does not reveal the answer | B2 | approved (I1 G3) |
| 3 | Without JavaScript, the verdicts show the answers directly. | `S02FourQuestions.astro`, `.nojs-only` status line | no-JS note | R5 / X2 §8 | B2 | approved (I1 G3) |
| 4 | Average rating (bin) · Captions · median · best | `charts/s01/HeroCaptions.svelte`, table view headers and footer rows | table labels | X2 §8 ("median", "best" are v1 chart labels) | B2 | approved (I1 G3) |
| 5 | How the captions rated: table | `HeroCaptions.svelte`, table region `aria-label` | aria text (derived) | X1 §9 "{figure title}: table", number dropped from the v1 title | B2 | approved (I1 G3) |
| 6 | {n} captions / average {lo}–{hi} | `HeroCaptions.svelte`, hover tooltip on a histogram bin (mouse only; values also in the table) | tooltip | AGENTS §9 hover layer; v1 had none; data only, no claim | B2 | approved (I1 G3); tooltip is data only |
| 7 | Histogram of the average rating of every caption for this drawing. All captions sit at the 'not funny' end of the scale. | `HeroCaptions.svelte`, plot `svg` `aria-label` | aria text | v1 `s01.html` aria-label minus its numbers (they are in the caption and the table) | B2 | approved (I1 G3); v1's aria-label minus its numbers |
| 8 | Caption · not funny · somewhat funny · funny · votes · z | `charts/s03/MiniContest.svelte`, table view headers | table labels | X2 §8 (words from v1) | B2 | approved (I1 G3) |
| 9 | The drawing's ladder: table | `MiniContest.svelte`, table region `aria-label` | aria text (derived) | X1 §9 pattern | B2 | approved (I1 G3) |
| 10 | Your pick · Crowd's pick (as pills, with a check icon on "Crowd's pick") | `charts/s00/HookGame.svelte`, after a pick | v1 UI (not new) | listed for completeness: v1 `s00.js` strings, the ink doodle became a 1.5px check icon | B2 | approved (I1 G3) |

## B3 (s04–s06)

| # | String (exact) | Where (file, element) | Kind | Why (v1 equivalent or decision) | Builder | I1 |
|---|---|---|---|---|---|---|
| 1 | Group · Contests · Lowest · Median · Highest correlation | `S04TrustData.astro`, table view (first table) headers | table labels | X2 §8, approved D23; the subject is carried by the caption = v1's `#s04-twin` sentence, verbatim (I1 G2 M6) | B3 | approved (I1 G3) |
| 2 | Even exposure · Uneven exposure | `S04TrustData.astro`, row headers of the first table | table labels | v1 words (`s05.js` table rows) | B3 | approved (I1 G3) |
| 3 | contest {540} (random allocation): sanity check only | `S04TrustData.astro`, third row header | table label | v1 `s04.js` chart label, verbatim (I1 G2 M6); the number comes from data | B3 | approved (I1 G3) |
| 4 | Contest · Captions sampled · Correlation | `S04TrustData.astro`, second table headers | table labels | X2 §8, approved D23 | B3 | approved (I1 G3) |
| 5 | Contest {636}, even exposure · Contest {855}, uneven exposure · "{400} of {2,930}" | `S04TrustData.astro`, second table cells | table labels | v1 words (`s04.js` svgLabel); numbers from `exposure_two_contests.json` | B3 | approved (I1 G3) |
| 6 | Group · Word overlap: median of per-pool correlations, 10 neighbours, no controls (website recomputation, post hoc) · Meaning (MiniLM): official median, after length and predictability controls, 5 / 10 / 20 neighbours · 5 · 10 · 20 | `S06BeOriginal.astro`, second table headers (two-row header) | table labels | I1 G2-I3 wording, verbatim (D23) | B3 | approved (I1 G3); I1 G2 wording, verbatim |
| 7 | Even contests · Uneven contests · contest 540 (random allocation, sanity check only) | `S06BeOriginal.astro`, second table row headers | table labels | v1 lane names (`s06.js:390`) | B3 | approved (I1 G3) |

Not new (v1 strings kept verbatim, listed so I1 need not search): s04 guess pills, "Skip the guess", the "You said: …" output, the three state pills, "What the chart shows", the badges "even/uneven {fact}" and "website recomputation", every chart annotation and key sentence, the twin sentence (now the visible table caption); s05 "Lock in my guess", "Skip, just show me", "Which length group", "Longest tenth / Shortest tenth", the counter, tally, readout, key and live texts, "Browse the pools one by one with the arrow keys", the table caption and headers; s06 the four state pills, lonely/crowded buttons, the prev/next aria-labels (glyphs replaced by 1.5px SVG chevrons), "Measure", "Neighbours", "Word overlap", "Meaning", "{k} nearest neighbours", heads, readouts, live texts, "caption map" roledescription and label, "And fitting the picture?", the image-fit meta lines and list aria-label, the first table caption and headers. The s05 readout now prints official contest numbers (D23, I1 G2-I4), not new words.


## B4 (s07–s08)

| # | String (exact) | Where (file, element) | Kind | Why (v1 equivalent or decision) | Builder | I1 |
|---|---|---|---|---|---|---|
| 1 | Your guess | `charts/s07/CoefPlot.svelte`, label on the reader's guessed coefficient rows | label | X3 §8.2 (I1 I8 permits); v1 only shaded the row | B4 | approved (I1 G3) |
| 2 | {label}: {est} SD, likely range {lo} to {hi}; clear / not clear after the Holm correction | `CoefPlot.svelte`, row `aria-label` (JS only) and hover/focus tooltip (same words split over three lines) | tooltip template | X3 §8.3; "likely range" instead of "approximate 95% interval" per I1 G2 M8 | B4 | approved (I1 G3) |
| 3 | Cohort (column header); cells "Even exposure" / "Uneven exposure" | `S07PolishWording.astro`, coefficient table (both cohorts, 34 rows) | table label | X3 §8.4; cell texts are v1's pill labels | B4 | approved (I1 G3) |
| 4 | Writing habits | `charts/s07/WordingGuess.svelte`, `aria-label` of the three guess pills | aria text | names the v1 pill group | B4 | approved (I1 G3) |
| 5 | Show the crowd's pick | s07 "!" duel no-JS `<details>` (DetailsReveal) and s08 no-JS rounds | no-JS summary | B1 row 6; I1 G2 M7: the s07 details also carry the gap in SE and "within the noise (under 2 SE)" | B4 | approved (I1 G3) |
| 6 | {mean}, {votes} votes · Gap {x} standard errors: within the noise (under 2 SE). | `S07PolishWording.astro`, s07 "!" no-JS list, one line per pair | no-JS answer | v1 meter numbers + v1 message/strip-band words (s07.js:535, 603) recombined; no new claim | B4 | approved (I1 G3); every pair verified < 2 SE |
| 7 | {who}: {x}%, likely range {a}–{b}%, n = {n} | `charts/s08/ScoreRace.svelte`, You / The Model dot `aria-label` (JS only) and focus/hover tooltip | tooltip template | X3 §8.6 | B4 | approved (I1 G3) |
| 8 | Scoreboard: share of rounds won, with a likely range · Player · Share · Likely range · n | `ScoreRace.svelte`, sr-only table caption and headers | table label | X3 §8.7 (caption adapts v1's sub-line) | B4 | approved (I1 G3) |
| 9 | Contest {official} (game thumbnails) | `charts/s08/GameVsModel.svelte`, `sections/s08/GameNoJs.astro` | credit | D4 thumb label (X1 §3.8) | B4 | approved (I1 G3) |

## B5 (s09–s12)

| # | String (exact) | Where (file, element) | Kind | Why (v1 equivalent or decision) | Builder | I1 |
|---|---|---|---|---|---|---|
| 1 | Rating gap: dots on both sides of zero. · Split: every dot right of zero. | `charts/s09/NewsSeason.svelte`, `aria-label` of each strip plot | aria text | v1's single strip `aria-label` ("Two strips of one dot per contest. Rating gap: … Split: …", `s09.js:453`) split over the two HTML plots | B5 | approved (I1 G3); = a7_extreme_gap_above, 22 of 22 |
| 2 | {label}: chart updated. (also after the three s09 mode pills and the three s10 view pills) | s09/s10 live regions | announced | v1 used it for the `data-go` step buttons and the s10 view pills (`s09.js:323`, `s10.js:350`); now also for the s09 mode pills | B5 | approved (I1 G3) |
| 3 | Table: the split under each voting regime | `S10Extension.astro`, forest `TableView` summary + region label | table label | X3 §8 #9 (approved at G2) | B5 | approved (I1 G3) |
| 4 | Regime · Contests · Positive · Split (pp) · Likely range · Null band | `S10Extension.astro`, forest table headers | table labels | X3 §4.2 B (table of the v1 forest values; "Likely range" = glossary term) | B5 | approved (I1 G3) |
| 5 | {verdict title}. {match line} | `sections/s11/board.ts`, the one board-level live region on reveal | announced | R5 / X1 §3.13: one board region instead of v1's per-card `aria-live` match lines; text = v1 title + v1 match line | B5 | approved (I1 G3) |


## P3 integration (OV-52; Nathan, 15 Dec)

Story copy written after the merge is listed verbatim in `STORY_P3.md`; the rows below are the UI micro-copy and data
labels that come with it. Each change traces to `docs/P3_HANDOFF.md` (D1–D9, V2, rigor review A/B/C).

| # | String (exact) | Where (file, element) | Kind | Why | Builder |
|---|---|---|---|---|---|
| P1 | separate replication case · (separate case) · (random allocation, a separate replication case) · is drawn apart as a separate replication case. | S04 table, ExposureChart, LengthStrip, S06 `groupName`, SimilarityExplorer lanes | labels | D4: the notebook (cells 10, 46) treats contest 540 as its own replication case, not a sanity check | Nathan |
| P2 | Image fit in ten groups per drawing · Middle groups against the lowest-fit group · Highest-fit group against the middle groups · figure caption · Table: image-fit groups | `s06/ImageFitAside.astro` | figure labels | D9 / C2: notebook cell 30 image-fit groups, marked post hoc | Nathan |
| P3 | Pair accuracy on unseen drawings, by group and model · Random-allocation contest · coin · figure caption · Table: pair accuracy | `S08GameVsModel.astro` | figure labels | D8: notebook cells 47–49 | Nathan |
| P4 | Which news splits the crowd? · Table: the split by kind of topic · group/section labels from `p3_divisive.json` | `S10Extension.astro` | figure labels | D7 / C6: notebook cells 78–79 | Nathan |
| P5 | Voting · Contests in the split · COVID share of news · Without COVID (cells marked planned / post hoc) | `S10Extension.astro` era table headers | table labels | D3: rebuilt from notebook cell 84 (`p3_eras.json`) | Nathan |
| P6 | example pair, family not verified | `s07/FamilyContrast.astro` badge | label | V2 #1: the pair is picked at a target similarity, not "the closest pair" | Nathan |
| P7 | not clearly above zero · none shown · Caveat: … | `ch3_checks.json` (s09 stamps, via p3_update.py) | data labels | A6 (controls = notebook cell 63 row, +0.36 pp), B3 (single topics: low power) | Nathan |
| P8 | Team contributions table · Research context · Code and data · AI disclosure (notebook cell 90 verbatim) | `S12Methods.astro` | credits | D6; contributions verbatim from the root README | Nathan |

## Tips edition (OV-54; 18 Dec)

Strings inside components that came with the tips edition; the story copy is in `STORY_P3.md`.

| # | String (exact) | Where (file, element) | Kind | Why |
|---|---|---|---|---|
| T1 | Switch to the dark theme · Switch to the light theme | `components/LocalNav.astro`, `scripts/nav.ts`: theme button `aria-label` | aria text | OV-54a |
| T2 | Number of captions (per 0.05 / 0.01 points of rating) · screened captions · unscreened text | `charts/s01/HeroCaptions.svelte`: y title after zoom, draw note | labels | plan #5; s01 wording (no record of who checked) |
| T3 | 1 point · 2 points · 3 points · Your vote moves the average from {m0} to {m1} ({diff}). · Average: {m} | `charts/s03/MiniContest.svelte`: vote buttons, reveal line, live region | labels | plan #7 |
| T4 | The Reaper: even · Contest {n}: uneven · All contests · Times each caption was shown (votes, log scale) · Average vote of each caption (1 = not funny, 3 = funny) · shown most, rated high · How unequally votes were shared (Gini index; 0 = every caption got the same number) · How closely votes follow the rating (ρ; 0 = no link, 1 = a perfect match) · Contest number (oldest to newest) · {n} even contests · {n} uneven contests · contest 540 (random allocation) · uneven contest with corrupted vote counts · the vote counts in this file are corrupted · tooltip: Contest {n}, group, Gini index, ρ | `charts/s04/ExposureChart.svelte` | figure labels | OV-54g; notebook cell 15 (`project_plots.allocation`) |
| T5 | all contests ({n} captions) · 22 even contests ({n} captions) · median · Density (share of captions per point of rating / per word / per factor of ten in votes) · Average vote · Words per caption · Votes per caption (log scale) · tooltip: {range}: {x}% of all captions, {y}% of the even contests’ captions | `charts/s04/DataGlance.svelte` | figure labels | plan #10; notebook cell 15 histograms as densities |
| T6 | Lock in my guess · Skip, just show me · The dots drop in after your guess. · Your guess: {n} · {k} too low / too high / exactly right · Guess again · you: {n} · result: {n} · coin flip: about half · contests where the longest tenth scores below its contest’s average · Average rating of the longest tenth (SD against the contest’s average; below the line = rated lower) · even contest · uneven contest · the Reaper · A typical long caption here ({w} words, average {m}): · We show drawings for the {n} even contests only. · Hover, tap or use the arrow keys to visit any contest. | `charts/s05/LengthStrip.svelte` | interaction labels | OV-54h; typical long caption chosen by rule in `scripts/ch0_export.py` |
| T7 | shortest · longest · loosest · closest · middle half of contests · likely range · tooltip: Group {k} ({end word}): {z} SD | `charts/RankCurves.svelte` (s05 length curve, s06 image fit) | figure labels | plan #13, #15 |
| T8 | two random captions (median {m}) · a caption and its closest neighbour (median {m}) · family cut-offs · main cut-off {v} · broader {v} · stricter {v} · tooltip: Similarity {a} to {b}: {x} of random pairs, {y} of closest neighbours | `charts/s07/NeighbourHist.svelte` | figure labels | plan #17 |
| T9 | Even contest · Uneven contest · Even contests · Uneven contests | `charts/s07/FamilyLab.svelte` tabs, `charts/s07/CoefPlot.svelte` pills, `S05KeepShort.astro` / `S07PolishWording.astro` tables | labels | plan #16: one name per group |
| T10 | by shared words · (random allocation) | `charts/s06/SimilarityExplorer.svelte` | labels | one word per concept (replaces word overlap, separate replication case) |
| T11 | The {n} families we audited | `sections/s07/FamilyGallery.astro` | label | the 24 cards are open again, each with its drawing (R2; was folded behind "Read all {n} families and their verdicts") |
| T12 | of these: {n} even + contest 540 | `S10Extension.astro` forest sub-row | label | the anchor group shown as a subset of Even voting |
| T13 | Tip one · Tip two · Tip three · Tip four · The length · The news | `Section.astro` kickers, `utils/chapters.ts` nav | labels | OV-54d, OV-54e |

## Pablo's review (18 Dec)

Strings that came with Pablo's review of chapters 2–3 (scroll-driven wording chart, drawings in the family gallery,
s08 as the wording chapter's ending, news cards). No story copy changed; `STORY_P3.md` is untouched.

| # | String (exact) | Where (file, element) | Kind | Why |
|---|---|---|---|---|
| R1 | **All {n} features together explain only {orig} of the gap between versions of a joke** ({ext} in the uneven contests); the rest is the joke's execution, taste and vote noise. | `charts/s07/CoefPlot.svelte`, takeaway under the coefficient chart | figure takeaway | replaces the R² title and bars ("How much of the gap between versions of a joke do all the features explain?"); the numbers are the facts `a5_n_features`, `a5_orig_r2`, `a5_ext_r2`; "the rest" reuses the old bar label |
| R2 | Contest {n} · alt text of 18 drawings | `sections/s07/FamilyGallery.astro` credit under each card's drawing; `src/data/drawings.json` via `scripts/review_drawings.py` | credit, alt text | OV-55a; alt texts describe the scene only (from the scene descriptions and the drawings) |
| R3 | {topic} · {week} · The Reaper · Contest 636 · Contest {n} · ≈ submission dates uncertain by a day or more (timing only; votes unaffected). | `sections/S09News.astro`, news caption cards | labels | data labels on each card; the ≈ note repeats NewsSeason's own note and shows only when a card's dates are uncertain |
