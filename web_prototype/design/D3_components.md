# D3 · Interactive components, one per scene

**Data status** (checked 14 Dec):
- **[OK]** The file is in `W/assets/data/`.
- **[P]** The source exists, but the JSON still has to be exported.
- **[N]** Needs a new computation.

Bind every number to a `W/facts/*.json` id; never retype one.

## Global conventions

- **No JS:** the default HTML is a static SVG or PNG plus a sentence stating the finding. JS enhances it.
- **Reveals:** each component writes one sentence to its own `aria-live="polite"` region.
- **Controls:** real `<button>`s; sliders are `<input type=range>` with `aria-valuetext`; toggles use `aria-pressed`. Dot strips use a roving tabindex (arrow keys, Home/End).
- **Redundant encoding:** uniform is a filled dot, adaptive a ring; topical is blue with a hatch; post hoc results get a dashed outline plus the label "post hoc".
- **Reduced motion:** states change instantly.
- **Caveat:** a visible `<p class="caveat">` under each component, never only in a tooltip.
- **Tech:** vanilla JS + SVG; canvas only for more than 1,000 marks; `d3@7` (pinned, jsdelivr) only where noted.

## Scroll structure

| Scenes | Layout |
|---|---|
| 1→3 | **One sticky stage holding 636.** Steps: hero → "2,930 captions" → "votes 1/2/3". The mini contest docks under the image. |
| 4, 6, 9, 10 | Sticky graphic, with the text steps driving its state. |
| 0, 2, 5, 7, 8, 11, 12 | Normal flow. |

- Scrolling only suggests a state; buttons reach every state.
- At 600 px or less, stages unstick and stack above their steps (max 45vh).
- Reuse `snippets/scrolly.js` (IntersectionObserver). No scroll-jacking.

## Global "reader score"

- **State:** an in-memory `reader = {duel:[], predictions:{short,original,wording,news}, game:[]}`.
- **Start:** duel hits (scene 0), then four predictions (scene 2).
- **End:** game hits (scene 8), then a verdict board (scene 11) that sets each prediction against the finding.
- **Corner badge:** "Your calls –/4 · Game –/7".

---

### 0 · Caption duel (S)
- **Purpose:** the hook. It is the reader's baseline, not a finding.
- **Data [OK]:** `game_pairs.json` → `hook_pairs[4]` (`winner, loser, mean_gap, image`).
- **Steps:** tap one of two caption cards → reveal both means, the vote bars and the voter counts → next pair (4 rounds).
- **States:**
  - Initial: neutral cards.
  - Interacted: the reader's pick is outlined and the crowd's choice marked.
  - Reduced motion: no bar growth.
  - No-JS: one pair with its means.
- **Caveat:** "The crowd's average over a few hundred votes, not the magazine's winner."
- **A11y:** the cards are buttons. Live: "The crowd preferred B, by 0.3 points."

### 1 · Hero 636: "Draw a caption" (S)
- **Finding:** 2,930 captions; the median caption mean is 1.29 on the 1–3 scale.
- **Data [OK]:**
  - `cartoon_636.json` (`rating_hist`, `rating.*`, `share_rated_not_funny`);
  - captions from `similarity_636.json` `points[600]`. Label them "random sample of 600".
  - Run a **profanity filter** on drawn text: the pool contains swearing and keyboard mash (`cards/A3.md`).
- **Steps:** "Draw a caption" → the caption appears, and a pin drops on the 636 histogram at its rating.
- **States:**
  - Initial: a faint caption rain.
  - Interacted: the pin.
  - Reduced motion: a static count.
  - No-JS: the histogram plus the median.
- **Caveat:** "Ratings come from online voters, not editors."

### 2 · Four questions: prediction cards (S)
- **Purpose:** frames the four pieces of advice and records the reader's priors.
- **Steps:** four `radiogroup` cards (short / original / polished wording / news), each with *helps / no difference / hurts*.
- **States:**
  - Interacted: the answer chipped onto its card.
  - No-JS: a plain list.
- **Caveat:** "We test associations, not recipes."

### 3 · Mini contest on 636 (M)
- **Finding:**
  - A rating is the mean of about 375 votes (range 314–441).
  - "Winning" means a high z within the same drawing.
- **Data [OK]:** `cartoon_636.json` → `examples[3]` (vote counts, `mean`, `z`) and `rating.mean/sd`.
- **Steps:**
  1. Vote 1/2/3 blind on the three shuffled captions.
  2. Reveal the crowd's counts.
  3. A ticker shows the new mean (m·n+v)/(n+1) and the new z. One vote moves the mean by at most about 0.005.
  4. The reader's ranking appears next to the crowd's z ladder (+4.03 / −0.07 / −2.40).
- **States:**
  - Initial: unrated cards.
  - Interacted: ticker plus ladder.
  - Reduced motion: the ticker jumps.
  - No-JS: a table of the three captions.
- **Caveat:** "636 had approximately uniform exposure."
- **A11y:** live: "Your 3 moved the mean from 1.660 to 1.663."

### 4 · Spotlight: uniform vs adaptive exposure (M)
- **Finding:** the median exposure–rating correlation is 0.03 in the 22 uniform pools and 0.96 in the 359 uneven pools.
- **Data [OK]:**
  - `exposure_two_contests.json`: `uniform` (636, ρ 0.031) and `adaptive` (file 855, ρ 0.951), each with `points[400]` = [votes, rating];
  - per-pool `exposure_rho` from `length_by_pool.json`.
- **Steps:**
  - Toggle uniform ↔ adaptive. Dots sit at their rating on x, sized by votes; under adaptive exposure the big dots pile up on the right.
  - "All pools" → a strip of 381 ρ values in two clusters.
- **States:**
  - Initial: uniform, with equal dots.
  - Interacted: adaptive, then the strip.
  - Reduced motion: no tween.
  - No-JS: the two panels side by side.
- **Caveat:** "Adaptive pools give more votes to captions already doing well, so the 359 are analysed separately. Contest 540 is a sanity check only."

### 5 · Keep it short: 381-dot strip (M)
- **Finding:**
  - The longest-caption group sits below its pool's average in 371 of 381 pools.
  - The shortest group is about average.
- **Data [OK]:** `length_by_pool.json` (`longest_z, shortest_z, cohort, in_381_count, image_id`; `summary`).
- **Steps:**
  1. **Guess first.** Slider: "In how many of the 381 pools…?"
  2. The dots drop to their z, and a counter fills to 371. The reader's guess stays marked.
  3. Tab or hover through the pools; the 22 uniform pools show a thumbnail.
  4. Toggle longest ↔ shortest.
- **States:**
  - Initial: the slider.
  - Interacted: the strip.
  - Reduced motion: no fall.
  - No-JS: "371 of 381" plus a static strip.
- **Caveat:** "The shortest captions are only average; shortening a caption was never tested."
- **A11y:** contest 540 is excluded from the count via `in_381_count`.

### 6 · Be original? Similarity cloud → all pools (L)
- **Finding:** common ideas rate slightly *higher*.
  - Median ρ: TF-IDF 0.245 / MiniLM 0.203 in the uniform pools; 0.158 / 0.133 in the uneven pools.
  - MiniLM is positive in 352 of 359 pools.
  - The pattern survives the length and predictability controls.
- **Data:**
  - **[OK]** `similarity_636.json` (`x, y, density, density_decile, mean_rating, nearest_caption`; `mean_rating_by_density_decile_full_pool`);
  - **[OK]** `rho_by_pool.json`: per-pool TF-IDF ρ (post hoc, A3) plus a decile curve; `minilm` is null per pool.
  - Official medians from `ch12_replication.json` `neighbours`.
- **Steps:**
  1. The cloud lights its dense regions. Tapping a dot shows the caption, its nearest twin and its rating.
  2. The cloud morphs into 10 density-decile bars.
  3. Zoom out: a beeswarm of per-pool TF-IDF ρ in three lanes (22 / 359 / 540). The MiniLM toggle shows the official medians only.
  4. **Image-fit aside:** cartoon 635's low / median / high-fit captions have similar ratings (`families_examples.json` → `extras.drawing_635_image_fit_examples`).
- **k slider (5/10/20):** a readout of the official ρ tables only. It does not redraw the cloud (cloud density uses k = 10). Run the same profanity filter here.
- **States:**
  - Initial: a grey cloud.
  - Interacted: coloured density, then bars.
  - Reduced motion: a cut.
  - No-JS: the decile bars.
- **Caveat:** "Dense means common, not better; copying was not tested. This is a website TF-IDF recomputation (ρ 0.21 on 636); the 2-D map distorts distances."
- **Impl:** canvas, d3-quadtree.

### 7 · Polish the wording: families + coefficients (M)
- **Finding:** wording explains little within a family.
  - Within-family R² is 0.017 (original) and 0.0044 (extension).
  - Caption surprise and exclamation marks are consistently negative.
- **Data [OK]:**
  - `families_examples.json` (`families[3]`, `extras.drawing_636_neighbour_pairs`);
  - `wording_coefs.json` (`main[]`: `feature, cohort, estimate, ci_low, ci_high, holm_significant`; `cohorts.*.r2_within`).
- **Steps:**
  1. "Group by idea" snaps loose chips into a family.
  2. The reader guesses the top wording → reveal.
  3. A contrast family shows similar words carrying a reversed claim.
  4. Mini-duel, "same caption with or without '!'": 7 pairs from 4 drawings (`wording_pairs.json`); the largest gap is 1.75 SE, i.e. within the noise.
  5. A coefficient dot plot (with a cohort toggle) and an R² bar whose explained slice is a sliver.
- **States:**
  - Initial: chips.
  - Interacted: the family, then the plot.
  - Reduced motion: no snap.
  - No-JS: a table plus the plot.
- **Caveat:** "Audit of 24 families: 3 had similar words with a reversed claim or stance, and 2 were uncertain; families are provisional."
- **A11y:** grouping is a button, not a drag.

### 8 · Game vs model vs coin (M)
- **Finding:** on unseen drawings the model picks the higher-rated of two same-family captions 53.8% of the time (11,137 pairs), against 50% for chance.
- **Data [OK]:** `game_pairs.json` → `vs_model_pairs[7]` and `model_benchmarks` (including the CI).
- **Steps:**
  - Play 7 pairs → the scoreboard shows You x/7 (with a 95% binomial interval), Model 53.8%, Coin 50%.
  - A "photo finish" stamp appears when the crowd's own gap is under 2 SE.
- **States:**
  - Initial: pair 1.
  - Interacted: the scoreboard.
  - Reduced motion: static bars.
  - No-JS: the model-vs-coin bars.
- **Caveat:** "Seven pairs can't tell you apart from a coin; the model needed 11,137 pairs. Per-pair model picks were not saved."

### 9 · Joke about the news: timeline + split meter + stamps (L)
- **Finding:**
  - Rating gap: +0.06 SD (CI −0.08 to +0.20); topical captions are ahead in 11 of 22 cartoons.
  - At equal rating, topical captions draw +1.4 pp more extreme votes in 22 of 22, and "somewhat funny" shrinks to match.
- **Data [OK]:**
  - `ch3_weekly.json` → `weeks[22]` (`window_start/end, topical_share, extreme_gap_pp, rating_gap_sd, top_topics, examples, date_caveat`);
  - `ch3_split.json` (`matched.topical/plain` vote shares, `extreme_gap_pp`, `contests_above`, `by_kind`);
  - stamps from `ch3_checks.json` → `checks[15]` (`question, result, verdict`).
  - The Wikipedia headline is optional and still [P]: rank 1 in `reports/ch3_extension/news/weekly_news.csv`. Mind the cartoon/official mapping for 644–659.
- **Steps:**
  1. Tap a contest tile (thumbnail, week, top Wikipedia news article) → the split meter shows stacked 100% bars, topical vs plain.
  2. The gap is invisible at that scale, so **"Magnify"** re-plots it in pp on a labelled axis: small, but everywhere.
  3. Two 22-dot strips: "points" scatter around 0, while "split" sits all to the right.
- **Stamps** (button → value):
  - split-half: +1.4;
  - no-effect simulation: 0.0;
  - without Trump: +1.0 (21/22);
  - stricter list: +1.4 (22/22);
  - without the 3 heaviest cartoons: +1.5 (19/19);
  - placebo: +0.24;
  - politics: +1.8.
- **States:**
  - Initial: the overall pooled meter.
  - Interacted: one contest.
  - Reduced motion: no stamp "thunk".
  - No-JS: two static strips.
- **Caveat:** "Associations. Votes are aggregated: 'divisive' means fewer lukewarm votes, not identified camps." The attention test (0.39, fragile) stays in the text only.
- **A11y:** the timeline is a listbox; stamps use `aria-expanded`.

### 10 · Beyond 2018–19 (labelled "extension") (L)
- **Finding:**
  - Over 2016–2024, +0.79 pp, positive in 332 of 366 cartoons.
  - In 2020 (P3), +0.47 pp, rising to +1.19 pp without COVID captions.
  - Finalists: 5 found vs 19.7 expected; 3 vs 11.7 without COVID (**post hoc**).
- **Data [OK]:** `ext_timeline.json` (`contests[378]`: `topical_pct, covid_pct, q3_gap_pp`, plus `epochs` and `regimes`), `ext_split_by_regime.json` and `ext_finalists.json`. Optional: `ext_lag_profile.json` (0.31 vs a null of 0.06).
- **Steps:**
  1. A 378-dot topical-share timeline with epoch bands and a regime underline; COVID is a stacked layer.
  2. "Remove COVID captions" (post hoc) moves the 2020 marker.
  3. **Ink dots:** 19.7 hollow expected dots fill with only 5. Toggle to 3 vs 11.7.
- **States:**
  - Initial: the timeline.
  - Interacted: the toggles.
  - Reduced motion: no ink spill (`snippets/ink.js` static path).
  - No-JS: the finalist sentence plus the epoch table.
- **Caveat:** "The voting regime and the news era change together after 2020, so the decline is described, not explained. How editors use the crowd's ratings is not documented."

### 11 · Verdict board (S)
- **Purpose:** a synthesis of the four verdicts, each with its baseline and caveat.
- **Data:** the fact ids used in scenes 5–10, plus `reader`.
- **Steps:**
  - Four cards. The front reads "You said: helps".
  - The flip shows the verdict, the key number against its baseline, and the caveat. Example (news): "no extra points (11/22); splits the room (22/22); rarely a finalist (5 vs 19.7)".
  - A last row: You vs Model vs Coin.
- **States:**
  - Initial: face down ("No guess" if the reader skipped a card).
  - Reduced motion: a 0 ms crossfade.
  - No-JS: plain text.
- **A11y:** `aria-expanded`; the back stays in the DOM.

### 12 · "Where does this number come from?" (S)
- **Purpose:** provenance.
- **Data [OK, growing]:** `W/facts/*.json`.
- **Steps:**
  - Every number is a `<button data-fact=id>` that opens a popover with `label, source_file, locator, branch, post_hoc`.
  - Below: the methods accordion, the team, and the AI disclosure verbatim.
- **States:** no-JS renders a static facts table.
- **A11y:** the popover traps focus, and Esc closes it.

## Flags

- **[N]** Per-pool MiniLM ρ is not available locally, so MiniLM shows medians only.
- **[N, unavailable]** Per-pair model picks (scene 8): show the aggregate only.
- **[P, optional]** The weekly headline join for the scene 9 tiles. `top_topics` is enough without it.
- **Check:** 12 contests in `ext_timeline` have `q3_gap_pp = null`. Draw them hollow; never drop them.
