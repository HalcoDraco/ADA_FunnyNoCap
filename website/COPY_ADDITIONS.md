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
| 1 | Rating gap: dots on both sides of zero. · Split: every dot right of zero. | `charts/s09/NewsSeason.svelte`, `aria-label` of each strip plot | aria text | v1's single strip `aria-label` ("Two strips of one dot per contest. Rating gap: … Split: …", `s09.js:453`) split over the two HTML plots. **18 Dec:** the second label is now "Divided votes: …" (D1, OV-59b) | B5 | approved (I1 G3); = a7_extreme_gap_above, 22 of 22 |
| 2 | {label}: chart updated. (also after the three s09 mode pills and the three s10 view pills) | s09/s10 live regions | announced | v1 used it for the `data-go` step buttons and the s10 view pills (`s09.js:323`, `s10.js:350`); now also for the s09 mode pills. **18 Dec:** the s10 view pills and step buttons are gone (OV-59c); s09 keeps it | B5 | approved (I1 G3) |
| 3 | Table: the split under each voting regime | `S10Extension.astro`, forest `TableView` summary + region label | table label | X3 §8 #9 (approved at G2). **Replaced 18 Dec by D12** (OV-59b, OV-59e) | B5 | approved (I1 G3) |
| 4 | Regime · Contests · Positive · Split (pp) · Likely range · Null band | `S10Extension.astro`, forest table headers | table labels | X3 §4.2 B (table of the v1 forest values; "Likely range" = glossary term). **Replaced 18 Dec by D12** | B5 | approved (I1 G3) |
| 5 | {verdict title}. {match line} | `sections/s11/board.ts`, the one board-level live region on reveal | announced | R5 / X1 §3.13: one board region instead of v1's per-card `aria-live` match lines; text = v1 title + v1 match line | B5 | approved (I1 G3) |


## P3 integration (OV-52; Nathan, 15 Dec)

Story copy written after the merge is listed verbatim in `STORY_P3.md`; the rows below are the UI micro-copy and data
labels that come with it. Each change traces to `docs/P3_HANDOFF.md` (D1–D9, V2, rigor review A/B/C).

| # | String (exact) | Where (file, element) | Kind | Why | Builder |
|---|---|---|---|---|---|
| P1 | separate replication case · (separate case) · (random allocation, a separate replication case) · is drawn apart as a separate replication case. | S04 table, ExposureChart, LengthStrip, S06 `groupName`, SimilarityExplorer lanes | labels | D4: the notebook (cells 10, 46) treats contest 540 as its own replication case, not a sanity check | Nathan |
| P2 | Image fit in ten groups per drawing · Middle groups against the lowest-fit group · Highest-fit group against the middle groups · figure caption · Table: image-fit groups | `s06/ImageFitAside.astro` | figure labels | D9 / C2: notebook cell 30 image-fit groups, marked post hoc | Nathan |
| P3 | Pair accuracy on unseen drawings, by group and model · Random-allocation contest · coin · figure caption · Table: pair accuracy | `S08GameVsModel.astro` | figure labels | D8: notebook cells 47–49 | Nathan |
| P4 | Which news splits the crowd? · Table: the split by kind of topic · group/section labels from `p3_divisive.json` | `S10Extension.astro` | figure labels | D7 / C6: notebook cells 78–79. **Replaced 18 Dec** by S10-6 and S10-9 (Ch3 plain rewrite), worded as D10 and D13 | Nathan |
| P5 | Voting · Contests in the split · COVID share of news · Without COVID (cells marked planned / post hoc) | `S10Extension.astro` era table headers | table labels | **Replaced 18 Dec** by the Technical details period table (S10-8, D14). D3: rebuilt from notebook cell 84 (`p3_eras.json`) | Nathan |
| P6 | example pair, family not verified | `s07/FamilyContrast.astro` badge | label | V2 #1: the pair is picked at a target similarity, not "the closest pair" | Nathan |
| P7 | not clearly above zero · none shown · Caveat: … | `ch3_checks.json` (s09 stamps, via p3_update.py) | data labels | A6 (controls = notebook cell 63 row, +0.36 pp), B3 (single topics: low power) | Nathan |
| P8 | Team contributions table · Research context · Code and data · AI disclosure (notebook cell 90 verbatim) | `S12Methods.astro` | credits | D6; contributions verbatim from the root README | Nathan |

## Tips edition (OV-54; 18 Dec)

Strings inside components that came with the tips edition; the story copy is in `STORY_P3.md`.

| # | String (exact) | Where (file, element) | Kind | Why |
|---|---|---|---|---|
| T1 | Switch to the dark theme · Switch to the light theme | `components/LocalNav.astro`, `scripts/nav.ts`: theme button `aria-label` | aria text | OV-54a. **Removed 18 Dec** with the button (OV-59a: light only) |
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

## Ch3 plain rewrite · s10

Strings inside s10 components that are not `text=` story strings (those are bullets in `STORY_P3.md`, same heading).
Vocabulary as decided for the chapter (User, 18 Dec): "divides opinion", "strong reactions", "lukewarm votes",
"per 100 votes", "news joke", "ordinary caption", "margin of error", plain period names.

| # | String (exact) | Where (file, element) | Kind | Why |
|---|---|---|---|---|
| S10-1 | Does it still hold? Yes. · What do nine years add? · It's mostly politics. · Editors almost never pick them. · People joke about what they read. · Technical details | `S10Extension.astro`: h3, h4, details summary | headings | G1, G3, G4 of the rewrite |
| S10-2 | How much news jokes divide opinion, period by period · Every period · COVID year · Without COVID · Chart view · Show every period · Show the COVID year · Leave COVID jokes out | `S10Extension.astro`: stage title, pills (`data-pstate`), step buttons | figure title, controls | G2. **Replaced 18 Dec by D7:** the pills and step buttons are gone (OV-59c) |
| S10-3 | Each bar compares news jokes with ordinary captions with the same average score, in the contests of that period with enough news jokes to measure. The line across the end of each bar is its margin of error. | `S10Extension.astro`: stage figcaption | caption | G2 |
| S10-4 | Chart: every period, news jokes against ordinary captions with the same average score. · Chart: the COVID year highlighted. · Chart: the markers show each period without COVID jokes. | `sections/s10/periods.ts`: live region | announcements | G2. **18 Dec:** "highlighted" is now "outlined" (D8) |
| S10-5 | news jokes, with margin of error · without COVID jokes (planned check) · without COVID jokes (checked later) · no difference · Extra strong reactions per 100 votes · The election campaign · Early Trump years · Late Trump years · The COVID year · Vaccines and reopening · Inflation and Ukraine · AI and pop culture | `sections/s10/PeriodChart.astro`, `sections/s10/periodNames.ts` | figure labels | plain period names (years from `ext_timeline` epochs). **18 Dec:** the x title is now D9 |
| S10-6 | Politics (Trump, the Russia inquiry, Biden…) · Other news (Brexit, COVID, AI chatbots…) · Social issues (climate, #MeToo, guns) · Naming something that isn’t news (a fairy tale, a classic film) · Extra strong reactions per 100 votes, compared with ordinary captions with the same average score · aria: Politics divides opinion most ({x}), then other news ({y}); social issues and naming something that isn't news ({z}) divide it only a little. Every bar is above zero. | `S10Extension.astro` + `sections/s10/KindBars.astro` | figure labels | examples are topics of each kind in `data/lexicon/world_topics_ext_v1.json`. **18 Dec:** the x title and aria are now D10 |
| S10-7 | Finalists picked by the editors, {month year} to {month year} · a news joke if editors picked at random · a news joke the editors picked · aria: Editors picked {n} news jokes as finalists, where a random pick would give {x}. | `sections/s10/Finalists.astro` | figure labels | span from fact `a10_fin_range` + `ext_timeline` deadlines. **Removed 18 Dec** with the finalist rings (OV-59d) |
| S10-8 | How votes were collected (voting regimes) · The seven periods · The five checks fixed in advance · Other checks and limits · All contests · U · even voting · A1 · mildly adaptive · A2 · strongly adaptive · A3 · floor and boosted top · {n} contests, above zero in {k} · Extra extreme votes, pp · news minus plain captions at equal rating; mean over contests with 95% interval · table headers (Period, Dates, Voting, Contests measured, News share of captions, COVID share of news, Effect, pp (95% interval), Without COVID, pp; planned / post hoc) | `S10Extension.astro`, Technical details | technical labels | G4: codes and technical terms only here. **18 Dec:** the voting-regime chart moved to the main text as D11–D12 (OV-59e); the table headers read as D14 |
| S10-9 | Table: how much news jokes divide opinion, period by period · Table: how much each kind of topic divides opinion · Table: the seven periods · their column headers | `S10Extension.astro` TableView regions | screen-reader tables | A§9 table view. **18 Dec:** the "divide opinion" / "strong reactions" strings are now D13 |


## Ch3 plain rewrite · checks, Wikipedia, s11 news card

Strings inside the s09 boxes and the s11 news card (User, 18 Dec; OV-57a–c). The story copy is in `STORY_P3.md`
under the same heading.

| # | String (exact) | Where (file, element) | Kind | Why |
|---|---|---|---|---|
| P1 | For the curious · Could it be a fluke? · Is it just Trump? · Is it just a few drawings? · Could our method create it by itself? · Does naming anything do it? · Holds | `sections/s09/FlukeChecks.astro`: eyebrow, h3, the four doubts, the mark under each answer | labels | OV-57a: four reader doubts replace the eleven tiles |
| P2 | More checks · Numbers in grey: the difference in percentage points (pp, the same as per 100 votes), and how many contests point the same way. · A smooth curve instead of score bands to match average scores (a quadratic adjustment): the same. · Average score from one half of each caption's votes, strong reactions from the other half: the same. · A stricter word list for finding news jokes: the same. · Allowing for caption length (news jokes are longer): the same. · Naming something that isn't news, but popular, like Game of Thrones, dating apps or Amazon (our control topics): smaller, not clearly above zero. · A limit: fairy tales and myths are almost never political, so that check cannot tell 'news' apart from 'political'. · The four doubts above, in numbers · Without Trump jokes: · Without the three drawings with the most news jokes: · Simulated contests with no difference: · Myths, fairy tales and classic films (placebo): | `sections/s09/FlukeChecks.astro`: the closed disclosure; each line is followed by the committed `result` of `ch3_checks.json` (data-datum) | disclosure text | OV-57a; the placebo limit is the `placebo_evergreen` caveat in plain words. **18 Dec:** the vote-halves line is now D5 |
| P3 | For the curious · Do people joke about what they read? · Why not: · see the next section · The numbers behind this · ρ (rho): rank correlation between a topic's weekly share of captions and its Wikipedia views; zero means no link. p: how often chance alone gives a link this strong. Holm: p corrected for testing several topics at once. | `sections/s09/WikiAttention.astro`: eyebrow, h3, reasons label, link to #s10, closed disclosure (the four `attention*` rows of `ch3_checks.json` follow, data-datum) | labels, disclosure text | OV-57b |
| P4 | expected by chance | `S11Verdicts.astro` `meters.news.baseLab` (meter label, aria-hidden) | label | OV-57c; replaces "random draw" |


## Ch3 plain rewrite · s09 main flow

Strings inside s09 components that came with the plain rewrite (OV-56); the story copy is in `STORY_P3.md` under the
same heading.

| # | String (exact) | Where (file, element) | Kind | Why |
|---|---|---|---|---|
| N1 | Examples · What a news joke looks like: one per topic, across the season · The news: {explanation}. · One example per topic, picked to be easy to read, not at random. | `sections/S09News.astro`, example cards and figcaption | labels | OV-56b; the explanations are the `NEWS` map in the same file |
| N2 | How we find news jokes · What we found | `sections/S09News.astro`, h3 | headings | the method and the results get their own visible heading |
| N3 | Show the vote mix · Enlarge the difference · Show the Reaper's week · Show every contest | `sections/S09News.astro`, step buttons | buttons | step 1 and 3 renamed to say what they show |
| N4 | Score difference (SD) · Extra strong reactions (pp) · One row per contest: week, share of news jokes, score difference and extra strong reactions. | `sections/S09News.astro`, table header and caption | table labels | one word per idea (replaces Rating gap, Split). **18 Dec:** now D4 (OV-59b) |
| N5 | Vote mix · Magnify · Every contest · The mix of votes · The difference between the two bars, enlarged · Every contest: score and strong reactions · All {n} contests, all votes added up · {The Reaper, contest / Contest} {n}, week of {week}, {k} news jokes · contests | `charts/s09/NewsSeason.svelte`, pills, panel title, scope line, "All" tile | labels | OV-56c (replaces Points vs split). **18 Dec:** the panel title is now D1 |
| N6 | All news jokes (every vote they got, added up) · Ordinary captions, same average score (picked on the same drawings to match) · not funny · lukewarm · funny · ↑ Lukewarm votes, news jokes: {d} per 100 votes · Most votes in these contests are 'not funny' anyway, so the grey part is long in both bars. · Each bar is a group of captions with all their votes added up, not one caption. The ordinary captions are picked on the same drawings to have the news jokes' average score, because the mix of votes depends heavily on how good a caption is. | `charts/s09/NewsSeason.svelte`, vote mix | figure labels | each bar is a group; lukewarm highlighted, the rest muted |
| N7 | 'not funny' · lukewarm ('somewhat funny') · 'funny' · Strong reactions ('funny' + 'not funny') · ← fewer for news jokes · votes per 100 votes · more for news jokes → · The whisker on the last bar is its margin of error. · One contest has few news jokes, so its numbers are noisy. · Lukewarm votes go down by about as much as strong reactions go up. · News jokes minus ordinary captions with the same average score. Strong reactions are 'funny' plus 'not funny' votes. · margin of error (tooltip) | `charts/s09/NewsSeason.svelte`, Magnify | figure labels | says what Magnify shows, in plain units. **18 Dec:** the "strong reactions" strings are now D2 |
| N8 | Score (news jokes minus ordinary captions) · Strong reactions (extra, compared with ordinary captions) · ← news jokes score lower · news jokes score higher → · ← fewer strong reactions · more strong reactions → · Better score in only {a7_rating_above} contests: no clear winner · More strong reactions in {a7_extreme_gap_above} contests: every time · no difference · difference in standard deviations (SD) of the drawing's scores · extra strong reactions per 100 votes · the Reaper · One dot per contest. Average score difference {a7_rating_gap_sd} (margin of error {a7_rating_gap_ci}); strong reactions compared with ordinary captions with the same average score. · aria: Score: the dots fall on both sides of no difference. · Strong reactions: every dot is on the 'more' side. · tooltip: Contest {n}: {v} SD / per 100 votes | `charts/s09/NewsSeason.svelte`, Every contest (key visual) | figure labels | OV-56c. **18 Dec:** the "strong reactions" strings are now D1 |
| N9 | announcements: All contests: news jokes get {d} strong reactions per 100 votes. · Contest {n}: news jokes get {d} strong reactions per 100 votes, from {k} news jokes. · {n} of captions are news jokes. | `charts/s09/NewsSeason.svelte`, live region, tile sr text | announced | vocabulary. **18 Dec:** the first two are now D3 |


## Divided votes and voting methods (OV-59; 18 Dec, merged onto the Ch3 plain rewrite)

Pablo's request, applied on top of the Ch3 plain rewrite: one name for the Chapter 3 finding ("divided votes"; never
"split", "extreme votes", "strong reactions" or "divides opinion"), "voting method" for "regime", the four methods
explained in the main text before the s10 charts, no s10 view pills or step buttons (the COVID toggle is the one
control), no finalists chart, and no dark theme. The story copy is in `STORY_P3.md` (plain-rewrite bullets reworded in
place, new strings under "Divided votes and voting methods"); the rows below are the strings inside components,
markup and data.

| # | String (exact) | Where (file, element) | Kind | Why |
|---|---|---|---|---|
| D1 | Every contest: score and divided votes · Divided votes (extra, compared with ordinary captions) · ← less divided · more divided → · More divided votes in {a7_extreme_gap_above} contests: every time · extra votes at the two ends per 100 votes · aria: Divided votes: every dot is on the 'more' side. · One dot per contest. Average score difference {a7_rating_gap_sd} (margin of error {a7_rating_gap_ci}); divided votes compared with ordinary captions with the same average score. | `charts/s09/NewsSeason.svelte`, "Every contest" panel title, second strip, caption | figure labels | OV-59b; replaces the "strong reactions" strings of N5 and N8 |
| D2 | Both ends ('funny' + 'not funny') · Lukewarm votes go down by about as much as votes at the two ends go up: divided votes. · News jokes minus ordinary captions with the same average score. Both ends: 'funny' plus 'not funny' votes, the divided votes. | `charts/s09/NewsSeason.svelte`, Magnify | figure labels | OV-59b; replaces the "strong reactions" strings of N7 |
| D3 | All contests: divided votes, {d} per 100 votes for news jokes. · Contest {n}: divided votes, {d} per 100 votes for news jokes, from {k} news jokes. | `charts/s09/NewsSeason.svelte`, live region | announced | OV-59b; replaces the first two of N9 |
| D4 | Divided votes (pp) · One row per contest: week, share of news jokes, score difference and divided votes. | `sections/S09News.astro`, table header and caption | table labels | OV-59b; replaces the "strong reactions" strings of N4 |
| D5 | Average score from one half of each caption's votes, divided votes from the other half: the same. | `sections/s09/FlukeChecks.astro`, "More checks" | check line | OV-59b; replaces that line of P2 (checks section) |
| D6 | More divided votes at equal rating? · Same votes used twice? (rating from one half, divided votes from the other) | `src/data/ch3_checks.json` `question` of `main_gap` and `vote_halves`; also set by `scripts/p3_update.py` `ch3_checks()` | data | OV-59b; not rendered at present, renamed at the source |
| D7 | How much news jokes divide the crowd, period by period · Leave COVID jokes out (toggle, `aria-pressed`) | `S10Extension.astro`, stage title, `#s10-covid` | figure title, control | OV-59b, OV-59c; replaces S10-2 |
| D8 | Chart: the COVID year outlined. | `sections/s10/periods.ts`, live region | announced | OV-59c; replaces "highlighted" in S10-4 (nothing fades now) |
| D9 | Divided votes: extra votes at the two ends per 100 votes | `sections/s10/PeriodChart.astro`, x title | axis title | OV-59b; replaces "Extra strong reactions per 100 votes" in S10-5 |
| D10 | Divided votes: extra votes at the two ends per 100 votes, compared with ordinary captions with the same average score · aria: Politics divides the crowd most ({x}), then other news ({y}); social issues and naming something that isn't news ({z}) divide it only a little. Every bar is above zero. | `sections/s10/KindBars.astro` x title, `S10Extension.astro` kinds aria | figure labels | OV-59b; replaces the two strings of S10-6 |
| D11 | Divided votes under each voting method · News jokes against ordinary captions with the same average score, with the margin of error. · aria: Divided votes are above zero under every voting method, largest with even voting and smallest with floor and boosted top. · Voting method and period changed together, so we can't tell which one weakens the effect. | `S10Extension.astro`, per-method tile (h3, sub, `KindBars` aria, note) | figure labels | OV-59e |
| D12 | Table: divided votes under each voting method · Voting method · Contests · Above zero in · Divided votes per 100 votes · Margin of error | `S10Extension.astro`, per-method `TableView` | table labels | OV-59e |
| D13 | Table: how much news jokes divide the crowd, period by period · Divided votes per 100 votes, news jokes against ordinary captions with the same average score, by period, with the margin of error and the value without COVID jokes (planned for the two COVID periods, checked later for the others). · Divided votes per 100 votes · Table: how much each kind of topic divides the crowd | `S10Extension.astro`, TableView regions, caption, headers | screen-reader tables | OV-59b; replaces the "divide opinion" / "strong reactions" strings of S10-9 |
| D14 | Voting methods and the reference contests · Voting method · Divided votes, pp (95% interval) · the method names in the period table cells | `S10Extension.astro`, Technical details | technical labels | OV-59e; replaces "How votes were collected (voting regimes)", "Voting", "Effect, pp (95% interval)" and the codes U/A1–A3 of S10-8 |
| D15 | Even voting · Mildly adaptive · Strongly adaptive · Floor and boosted top | `sections/s10/voting.ts` (per-method bars, period table) | labels | OV-59e |
| D16 | Divided votes | `S12Methods.astro` glossary term (its definition is in `STORY_P3.md`) | label | OV-59b |

**Removed 18 Dec (OV-59):** the s10 pills "Every period · COVID year · Without COVID" (group "Chart view") and the step
buttons "Show every period · Show the COVID year · Leave COVID jokes out" (OV-59c); the finalist rings
(`sections/s10/Finalists.astro`, all of S10-7) and the line "What to notice: most rings stay empty. Editors pick news
jokes far less often than chance would." (OV-59d); the voting-regime chart in Technical details with its title, row
labels with codes, x title "Extra extreme votes, pp" and sub (OV-59e; now the per-method tile, D11–D12); the theme
button (T1, OV-59a).
