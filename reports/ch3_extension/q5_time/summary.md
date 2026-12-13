# Q5: does the effect change over time, and does the extension code reproduce the core?

**Question** (design `docs/ch3_extension_design.md`, "Q5 Time and the core", and change log):
(1) does the extension code give the core +1.39 pp on contests 635–659 with lexicon v1, and what does the extension lexicon give there? (2) Do the Q3 effect (more extreme votes at equal rating) and the Q2 effect (share in the top 10%) change by epoch, by vote-allocation regime, between old (v1) and new topics, and with COVID? (3) What does "topical" mean in each epoch?
All epoch and regime differences are **descriptive**. Epoch and regime cannot be separated after contest 741 (P4–P6 are all A3; P3 is all A2). Nothing here is a causal claim.

**Command** (repo root): `/Users/zhiqian/miniconda3/envs/ada/bin/python -m src.scripts.ch3x_q5_time` (`--quick`: part 1 only). Runtime 20–27 s, peak memory ~2 GB, no random draws. Code: `src/models/ch3x_q5_time.py`, `src/scripts/ch3x_q5_time.py`; tests `tests/test_ch3x_q5_time.py`.

**Samples.** Q3: `matched_diffs`, group vs plain at equal rating (20 score bins), captions with ≥ 20 votes (2,158,419), mean over cartoons with ≥ 5 group captions: 366 of 378 (missing: 510–513, 515–517, 606, 690, 695, 730, 850, all low-vote snapshots). Q2: `rank_frame` + `top_share_diffs`; 11 contests not estimable (τ² ≤ 1e-6): 511–513, 515–517, 606, 690, 695, 730, 850. Summaries: mean over cartoons with 95% t-interval, cartoons above 0, DerSimonian–Laird random-effects mean (`re_mean`). Effects in percentage points (pp).

## 1. Core reproduction (code check)

On the core data and lexicon v1 the extension estimator matches the core one exactly. Core data loaded with `load_uniform` + `load_descriptions`, grouped with `polarization_checks.world_groups`; score and polar recomputed from the counts. Per cartoon, `matched_diffs` and `project_analysis._matched_polarization` differ by at most 3.5e-18 (22 cartoons; `core_per_cartoon.csv`). The extension caption table has the same 137,879 rows on 635–659 (every core `file:source_row` found, identical scores); all have ≥ 20 votes.

| label | sample | cartoons | mean (pp) | low | high | p | above | re_mean |
|---|---|---|---|---|---|---|---|---|
| core value (reports/ch3_checks/summary.md) | all | 22 | 1.39 |  |  |  |  |  |
| core data + core estimator (`_matched_polarization`) | all | 22 | 1.39 | 1.07 | 1.71 | <0.001 | 22 |  |
| core data + EXTENSION estimator (`matched_diffs`) | all | 22 | 1.39 | 1.07 | 1.71 | <0.001 | 22 | 1.34 |
| core data + EXTENSION estimator | ≥ 20 votes | 22 | 1.39 | 1.07 | 1.71 | <0.001 | 22 | 1.34 |
| extension lexicon and groups (captions.pkl) | all | 22 | 1.37 | 1.04 | 1.69 | <0.001 | 22 | 1.32 |
| extension lexicon and groups (captions.pkl) | ≥ 20 votes | 22 | 1.37 | 1.04 | 1.69 | <0.001 | 22 | 1.32 |

(Unrounded: 0.013938 for both estimators on the core data; 0.013669 with the extension groups.)

**From the core groups to the extension groups** (`core_path_steps.csv`; same rows, all captions; each step changes one thing):

| step | cartoons | mean (pp) | low | high | above | topical | plain | neither |
|---|---|---|---|---|---|---|---|---|
| S0 core groups (lexicon v1, core flags) | 22 | 1.39 | 1.07 | 1.71 | 22 | 3597 | 133252 | 1030 |
| S1 extended v1 patterns, no date gate (plain: no v1 match) | 22 | 1.39 | 1.07 | 1.71 | 22 | 3610 | 133232 | 1037 |
| S2 + date gates on v1 topics (out of window = neither) | 22 | 1.40 | 1.07 | 1.72 | 22 | 3180 | 133232 | 1467 |
| S3 + new confirmatory topics (plain: no confirmatory match) | 22 | 1.36 | 1.04 | 1.69 | 22 | 3269 | 132183 | 2427 |
| S4 + exploratory matches out of plain = extension groups | 22 | 1.37 | 1.04 | 1.69 | 22 | 3269 | 129826 | 4784 |

S4 is identical, caption by caption, to `topical`/`plain` in captions.pkl. Caption cross-table (`core_vs_ext_groups.csv`):
- Of the 3,597 core topical captions, 3,174 stay topical, 416 become out of window, 7 become neither (S1 pattern changes).
- Of the 133,252 core plain captions, 129,826 stay plain; 95 become topical through new confirmatory topics (trade_war 35, supreme_court 17, obama 16, north_korea 9, AOC 7, guns 5, …); 2,357 become exploratory-only, 455 out of window, 519 neither (mainly new control topics: under the new control rule a caption with any non-control match is not a control).

The out-of-window captions are mostly us_elections (321 of 403 matches outside the election windows) and banksy (148 of 158), plus matches of later news topics before their window: ai_chatbots 88, ukraine_war 68, clinton_2016 67, zika 57, muhammad_ali 43, covid 40 (`core_window_topics.csv`).

**Reading.** The code check passes. With the extension lexicon the window gives +1.37 pp [1.04, 1.69], 22/22 cartoons above 0, vs +1.39 pp in the core. The −0.03 pp gap is a sum of small moves: extended v1 patterns −0.003 pp; date gating moves 430 captions from topical to neither group without putting them in plain (+0.007 pp; topical 3,610 → 3,180, neither 1,037 → 1,467 in `core_path_steps.csv`); new confirmatory topics and a stricter `plain` −0.034 pp; exploratory matches out of plain +0.003 pp; the control definition does not touch topical or plain. In the core window, the core result does not depend on lexicon v1's choices.

## 2. Time

### Q3 (extreme-vote share at equal rating, ≥ 20 votes), topical vs plain (`effects_by_time.csv`)

| by | level | cartoons | mean (pp) | low | high | p | above | re_mean |
|---|---|---|---|---|---|---|---|---|
| epoch | all | 366 | 0.79 | 0.72 | 0.86 | <0.001 | 332 | 0.75 |
| epoch | P0 | 35 | 1.26 | 0.99 | 1.54 | <0.001 | 34 | 1.18 |
| epoch | P1 | 86 | 1.10 | 0.95 | 1.25 | <0.001 | 81 | 1.09 |
| epoch | P2 | 51 | 1.13 | 0.92 | 1.35 | <0.001 | 49 | 1.08 |
| epoch | P3 | 40 | 0.47 | 0.32 | 0.63 | <0.001 | 35 | 0.45 |
| epoch | P4 | 55 | 0.43 | 0.33 | 0.53 | <0.001 | 48 | 0.39 |
| epoch | P5 | 36 | 0.53 | 0.33 | 0.73 | <0.001 | 26 | 0.52 |
| epoch | P6 | 63 | 0.51 | 0.40 | 0.62 | <0.001 | 59 | 0.44 |
| regime | U | 26 | 1.37 | 1.07 | 1.67 | <0.001 | 26 | 1.31 |
| regime | A1 | 37 | 1.25 | 1.00 | 1.50 | <0.001 | 36 | 1.19 |
| regime | A2 | 149 | 0.89 | 0.78 | 1.01 | <0.001 | 137 | 0.84 |
| regime | A3 | 154 | 0.49 | 0.41 | 0.56 | <0.001 | 133 | 0.44 |

Regime U here is 26 cartoons (635–659, 540, 514, 518, 519), not the anchor.

### Epoch × regime (cells with ≥ 5 cartoons; mean [95% t-interval], pp)

| cell | Q3 cartoons | Q3 topical | Q3 topical without COVID (post hoc) | Q2 cartoons | Q2 topical |
|---|---|---|---|---|---|
| P0 × A1 | 31 | 1.25 [0.96, 1.53] | 1.25 [0.96, 1.53] | 31 | −4.14 [−6.07, −2.20] |
| P0 × U | <5 | | | 5 | −4.20 [−8.44, 0.04] |
| P1 × A1 | 6 | 1.27 [0.70, 1.84] | 1.27 [0.70, 1.84] | 6 | −3.30 [−5.65, −0.94] |
| P1 × A2 | 71 | 1.02 [0.86, 1.18] | 1.02 [0.86, 1.18] | 71 | 0.51 [−0.97, 2.00] |
| P1 × U | 9 | 1.59 [0.98, 2.21] | 1.59 [0.98, 2.21] | 9 | 5.39 [−1.03, 11.80] |
| P2 × A2 | 38 | 1.10 [0.84, 1.37] | 1.10 [0.84, 1.37] | 38 | 4.73 [2.06, 7.39] |
| P2 × U | 13 | 1.21 [0.81, 1.62] | 1.21 [0.81, 1.62] | 13 | −0.82 [−4.36, 2.72] |
| P3 × A2 | 40 | 0.47 [0.32, 0.63] | 1.19 [0.94, 1.44] | 40 | 0.17 [−0.88, 1.22] |
| P4 × A3 | 55 | 0.43 [0.33, 0.53] | 0.84 [0.65, 1.03] | 55 | −2.37 [−3.48, −1.27] |
| P5 × A3 | 36 | 0.53 [0.33, 0.73] | 0.69 [0.48, 0.91] | 36 | −1.98 [−3.34, −0.62] |
| P6 × A3 | 63 | 0.51 [0.40, 0.62] | 0.51 [0.39, 0.63] | 63 | −3.04 [−4.37, −1.72] |

Within the same regime (A2), Q3 falls from 1.02–1.10 pp in P1–P2 to 0.47 pp in P3; without COVID captions P3 stays at 1.19 pp. After 741 (A3), even without COVID, the effect is lower: 0.84 → 0.69 → 0.51 pp in P4–P6 (whole column post hoc; P4 also equals the planned P4 COVID row, 0.84).

### Old (v1) vs new topics, Q3 (each vs plain; a caption in both counts in both)

| epoch | v1 topics: cartoons | mean (pp) [95%] | new topics: cartoons | mean (pp) [95%] |
|---|---|---|---|---|
| all | 356 | 1.05 [0.96, 1.13] | 292 | 0.55 [0.46, 0.63] |
| P0 | 35 | 1.38 [1.11, 1.65] | 33 | 0.99 [0.72, 1.26] |
| P1 | 86 | 1.12 [0.96, 1.27] | 47 | 0.96 [0.62, 1.31] |
| P2 | 51 | 1.17 [0.95, 1.40] | 20 | 0.74 [0.49, 0.99] |
| P3 | 40 | 1.23 [0.96, 1.49] | 40 | 0.26 [0.15, 0.38] |
| P4 | 54 | 0.83 [0.57, 1.09] | 55 | 0.33 [0.23, 0.43] |
| P5 | 32 | 0.99 [0.69, 1.30] | 36 | 0.32 [0.10, 0.53] |
| P6 | 58 | 0.73 [0.51, 0.94] | 61 | 0.44 [0.31, 0.56] |

By regime: v1 topics U 1.43, A1 1.34, A2 1.12, A3 0.82 pp; new topics U 0.95, A1 1.06, A2 0.61, A3 0.37 pp.

### Q2 (share in the top 10%, EB score), topical vs plain

| by | level | cartoons | mean (pp) | low | high | p | above | re_mean |
|---|---|---|---|---|---|---|---|---|
| epoch | all | 367 | −0.82 | −1.44 | −0.20 | 0.009 | 144 | −0.70 |
| epoch | P0 | 36 | −4.15 | −5.85 | −2.45 | <0.001 | 4 | −3.82 |
| epoch | P1 | 86 | 0.76 | −0.64 | 2.16 | 0.286 | 39 | 0.86 |
| epoch | P2 | 51 | 3.31 | 1.08 | 5.54 | 0.004 | 34 | 3.00 |
| epoch | P3 | 40 | 0.17 | −0.88 | 1.22 | 0.743 | 22 | 0.20 |
| epoch | P4 | 55 | −2.37 | −3.48 | −1.27 | <0.001 | 13 | −2.05 |
| epoch | P5 | 36 | −1.98 | −3.34 | −0.62 | 0.006 | 12 | −1.54 |
| epoch | P6 | 63 | −3.04 | −4.37 | −1.72 | <0.001 | 20 | −2.19 |
| regime | U | 27 | 0.62 | −2.24 | 3.49 | 0.660 | 14 | 0.22 |
| regime | A1 | 37 | −4.00 | −5.64 | −2.37 | <0.001 | 3 | −3.63 |
| regime | A2 | 149 | 1.50 | 0.45 | 2.54 | 0.005 | 82 | 1.34 |
| regime | A3 | 154 | −2.56 | −3.29 | −1.83 | <0.001 | 45 | −1.95 |

Q2 for v1 topics: all +0.37 [−0.44, 1.17]; P2 +3.79 [1.41, 6.17]; P3 +4.29 [1.36, 7.22]. New topics: all −3.15 [−3.96, −2.35], negative in every epoch except P2 (+0.24, interval includes 0).

### COVID as a super-event, P3–P4 (`covid.csv`)

COVID topics = `covid` and `covid_vaccine`, in window (`in_window_default.pkl`), among topical captions. `remote_work` is exploratory, so its captions are never topical or plain and it cannot join the COVID group without changing the groups. "Other topical" = topical with no in-window COVID match. "COVID vs other topical" uses other topical captions as the reference. Q3 counts are captions in the ≥ 20-vote sample.

| epochs | comparison | Q3 n group | Q3 cartoons | Q3 mean (pp) [95%] | Q2 cartoons | Q2 mean (pp) [95%] |
|---|---|---|---|---|---|---|
| P3 | all topical vs plain | 15741 | 40 | 0.47 [0.32, 0.63] | 40 | 0.17 [−0.88, 1.22] |
| P3 | COVID vs plain | 11007 | 40 | 0.23 [0.11, 0.34] | 40 | −1.13 [−2.53, 0.28] |
| P3 | other topical vs plain | 4734 | 40 | 1.19 [0.94, 1.44] | 40 | 3.57 [0.78, 6.36] |
| P3 | COVID vs other topical | 11007 | 40 | −0.87 [−1.11, −0.62] | 40 | −4.70 [−7.74, −1.65] |
| P4 | all topical vs plain | 14952 | 55 | 0.43 [0.33, 0.53] | 55 | −2.37 [−3.48, −1.27] |
| P4 | COVID vs plain | 10485 | 54 | 0.24 [0.14, 0.33] | 54 | −2.46 [−3.76, −1.16] |
| P4 | other topical vs plain | 4467 | 55 | 0.84 [0.65, 1.03] | 55 | −2.72 [−4.19, −1.25] |
| P4 | COVID vs other topical | 10485 | 54 | −0.62 [−0.85, −0.39] | 54 | 0.13 [−1.67, 1.93] |
| P3–P4 | all topical vs plain | 30693 | 95 | 0.45 [0.36, 0.53] | 95 | −1.30 [−2.11, −0.50] |
| P3–P4 | COVID vs plain | 21492 | 94 | 0.23 [0.16, 0.31] | 94 | −1.89 [−2.84, −0.94] |
| P3–P4 | other topical vs plain | 9201 | 95 | 0.99 [0.84, 1.14] | 95 | −0.07 [−1.63, 1.49] |
| P3–P4 | COVID vs other topical | 21492 | 94 | −0.73 [−0.89, −0.56] | 94 | −1.92 [−3.62, −0.23] |

The effect in P3–P4 is +0.45 pp with COVID captions and +0.99 pp without them.

### Smooth time trend of the per-cartoon Q3 effect (`time_trend.csv`; descriptive)

Random-effects meta-regression: weights 1/(se² + τ²), τ² by moments on the residuals, time in years since 1 Jan 2016 (contest deadline). Values in pp; τ² in pp².

| model | term | coef | low | high | p | τ² |
|---|---|---|---|---|---|---|
| M1 time | intercept | 1.25 | 1.13 | 1.38 | <0.001 | 0.23 |
| M1 time | years since 2016 | −0.12 | −0.14 | −0.09 | <0.001 | |
| M2 time + regime | years since 2016 | −0.07 | −0.12 | −0.01 | 0.022 | 0.22 |
| M2 time + regime | A1 vs U | −0.23 | −0.53 | 0.07 | 0.131 | |
| M2 time + regime | A2 vs U | −0.43 | −0.66 | −0.19 | <0.001 | |
| M2 time + regime | A3 vs U | −0.58 | −0.90 | −0.26 | <0.001 | |
| M1, topical without COVID (post hoc) | years since 2016 | −0.09 | −0.12 | −0.07 | <0.001 | 0.29 |
| M2, topical without COVID (post hoc) | years since 2016 | −0.03 | −0.09 | 0.04 | 0.393 | 0.29 |
| M2, topical without COVID (post hoc) | A3 vs U | −0.55 | −0.92 | −0.18 | 0.004 | |

Time and regime are strongly collinear (A3 exists only after 2021, U only before mid-2019); the split between the time slope and the regime terms is not identified in any substantive sense.

## 3. Composition: what "topical" means in each epoch (counts only)

Mean per-contest shares of all captions, in %. Kinds overlap; "covid" = topical with an in-window covid/covid_vaccine match (`composition_by_epoch.csv`, `composition_by_contest.csv`).

| epoch | contests | topical | news_event | persistent_politics | persistent_issue | covid | out_of_window | plain |
|---|---|---|---|---|---|---|---|---|
| P0 | 42 | 3.41 | 1.28 | 1.80 | 0.55 | 0.00 | 0.30 | 94.99 |
| P1 | 87 | 2.19 | 0.18 | 1.50 | 0.57 | 0.00 | 0.47 | 95.05 |
| P2 | 53 | 2.03 | 0.30 | 0.98 | 0.79 | 0.02 | 0.62 | 94.67 |
| P3 | 41 | 5.41 | 4.49 | 0.80 | 0.26 | 3.95 | 0.48 | 92.23 |
| P4 | 55 | 3.87 | 2.98 | 0.35 | 0.65 | 2.68 | 0.40 | 92.87 |
| P5 | 36 | 2.25 | 1.49 | 0.45 | 0.35 | 0.67 | 0.18 | 95.41 |
| P6 | 64 | 1.71 | 0.82 | 0.41 | 0.50 | 0.06 | 0.65 | 95.79 |

Top 5 confirmatory topical topics per epoch, by in-window captions (`top_topics_by_epoch.csv`):

| epoch | top 5 topics (in-window captions) |
|---|---|
| P0 | trump 3368, us_elections 1058, climate 860, clinton_2016 714, border_wall 321 |
| P1 | trump 5093, climate 2216, fake_news_media 1314, mueller_russia 759, metoo 424 |
| P2 | climate 2274, trump 1916, mueller_russia 402, british_royals 354, fake_news_media 260 |
| P3 | covid 11993, trump 2107, us_elections 1419, climate 643, fake_news_media 315 |
| P4 | covid 8322, covid_vaccine 2555, climate 1793, trump 789, crypto 737 |
| P5 | covid 1284, trump 670, inflation 636, climate 567, us_elections 263 |
| P6 | climate 1658, ai_chatbots 1119, trump 982, barbenheimer 429, inflation 300 |

## Figures

- `q5_effect_by_epoch.png/.svg`: left, Q3 by epoch × regime with the core +1.39 pp marked (hollow markers: post hoc without COVID); right, per-cartoon differences over time with the M1 trend.
- `q5_topical_share.png/.svg`: topical share per contest by kind (7-contest rolling mean), epoch boundaries and the 2 top topics of each epoch.
- `q5_covid.png/.svg`: COVID vs other topical captions in P3, P4 and P3–P4, for Q3 and Q2.

## Reading

- **Core reproduced.** The extension code gives exactly the core +1.39 pp on 635–659 with lexicon v1; the extension lexicon gives +1.37 pp there (22/22 positive).
- **The Q3 effect is positive in every epoch and regime but smaller later:** about 1.1–1.3 pp in P0–P2 (2016 to early 2020), about 0.4–0.5 pp in P3–P6; archive mean 0.79 pp [0.72, 0.86], 332/366 cartoons above 0.
- **The 2020 drop is composition.** In P3–P4, COVID captions are about 70% of topical captions and their extra extreme-vote share is small (0.23 pp; 0.73 pp below other topical captions at equal rating). Without them P3 is +1.19 pp, like P0–P2, and this P2→P3 drop happens within one regime (A2). Persistent politics stays at +1.13 to +1.75 pp in every epoch (Q3); the drop is in news events and issues. v1 topics keep a larger effect than new topics in every epoch (1.05 vs 0.55 pp over the archive).
- **From 2021 a smaller decline remains (P4–P6, all A3)**, also without COVID: 0.84 pp in P4 (planned COVID row), 0.69 and 0.51 pp in P5–P6 (post hoc series). The timing matches the start of A3 (floor + boosted top) but also the change of news era; the two cannot be separated here. In the post hoc meta-regression without COVID the time slope with regime indicators is about 0 (−0.03 pp/yr) while A3 vs U is −0.55 pp: consistent with a step at 741 rather than a smooth trend, still descriptive. The Q4 replay of an A3-like allocator gives a ratio of 0.97 (no attenuation in the replay).
- **Q2 changes sign between periods.** Overall topical captions are slightly less often in the top 10% (−0.82 pp [−1.44, −0.20]: "no higher rating" stands); more often in P2 (+3.3 pp) and P3 without COVID (+3.6 pp), less often in P0 (−4.1) and P4–P6 (−2.0 to −3.0). New topics are less often at the top than v1 topics in every epoch. Descriptive. The significantly lower overall share depends on COVID composition: COVID captions rank low (P3–P4: −1.92 pp vs other topical captions in the top-10% share) and the human-check sensitivity without covid gives −0.17 [−0.88, +0.55] pp (post hoc, `../validation/human_sensitivity/`).

## Caveats

- Descriptive only: epoch, regime and news era are confounded (P3 all A2; P4–P6 all A3; U and A1 only before mid-2019).
- **Post hoc:** the "topical without COVID" series (all epochs and the meta-regression) was added after seeing the COVID table; flagged `post_hoc = True` in `effects_by_time.csv` and labelled in `time_trend.csv`. The P3–P4 with/without COVID rows were planned.
- The ≥ 20-vote sample keeps 95.7% of captions; under adaptive allocation the dropped ones are mostly low-scored, and the share dropped differs by regime (see Q3).
- Lexicon recall ≈ 0.58 (LLM validation, not human): mostly a limit of scope (captions that name a topic explicitly); the missed topical captions are about 1–4% of the plain group by epoch, so they shrink differences by only about that fraction; recall may differ by epoch.
- Dates: the time axis uses `submission_end` (New York Sunday deadlines; exact, derived or from archived New Yorker pages; no usable contest has an interpolated date). Epochs come from contest numbers.
- Q2 per-cartoon SEs use the pooled proportion (current `ch3x_effects.top_share_diffs`); outputs were regenerated after that change (t-means unchanged).
