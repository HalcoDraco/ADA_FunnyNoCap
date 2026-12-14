# Q4: does the Q3 result survive the checks?

Question: topical captions get a higher extreme-vote share than plain captions of the same drawing at equal rating (Q3: `ch3x_effects.matched_diffs(d, "topical")`, captions with >= 20 votes, mean over cartoons). Does that hold under the checks of the design (docs/ch3_extension_design.md, Q4 and 'What counts as a confirmation')?

Command: `python -m src.scripts.ch3x_q4_checks`  
Runtime: 31.5 min (steps: observed, null, replay, perm, split, variants, report). Seeds fixed (base 2026).  
Sizes: null_check 200 null + 200 planted simulations per regime (one simulation of all four regimes took about 2 s); replay 30 replays per allocator with 20 label randomisations each, plus 20 null-count replays per allocator; 1000 label permutations; 50 split-vote replicates.

Differences are in percentage points (pp) of extreme-vote share, topical minus plain.

## Confirmation criteria (design)

| item | value | met |
|---|---|---|
| 1. pooled mean > 0, p < 0.05 | +0.79 pp, p = 3.4e-69 | True |
| 2. uniform anchor positive | +1.36 pp (23 cartoons) | True |
| 3. group-prior null rejects (pooled and every regime) | all: p = 0.00498; U: p = 0.00498; A1: p = 0.00498; A2: p = 0.00498; A3: p = 0.00498 | True |
| 4. replay: no false-positive excess for adaptive allocators (randomised labels) | klucb: 5.3% (excess p = 0.38); a3: 4.7% (excess p = 0.67) | True |
| 5. split-vote estimate keeps the sign | +1.00 pp (100% of replicates > 0) | True |

## All checks (one row per check)

| check | estimate | interval | verdict |
|---|---|---|---|
| Observed Q3 (pooled, >= 20 votes) | +0.79 | [+0.72, +0.86], p = 3.4e-69 | positive |
| Observed Q3, uniform anchor | +1.36 | [+1.05, +1.67], p = 6.9e-09 | positive |
| Group-prior null, all | excess +0.80 | null 95% [-0.04, +0.03], p = 0.00498 | rejects |
| Group-prior null, U | excess +1.37 | null 95% [-0.12, +0.14], p = 0.00498 | rejects |
| Group-prior null, A1 | excess +1.21 | null 95% [-0.07, +0.16], p = 0.00498 | rejects |
| Group-prior null, A2 | excess +0.90 | null 95% [-0.08, +0.06], p = 0.00498 | rejects |
| Group-prior null, A3 | excess +0.49 | null 95% [-0.06, +0.05], p = 0.00498 | rejects |
| Replay lil-KLUCB-like (A2) | bias +0.04, ratio 1.03 | FP 5.3% [3.7, 7.4] | no FP excess |
| Replay floor + boosted top (A3) | bias -0.05, ratio 0.97 | FP 4.7% [3.1, 6.7] | no FP excess |
| Replay uniform subsample (reference) | bias +0.02, ratio 1.01 | FP 2.8% [1.7, 4.5] | no FP excess |
| Label permutation in score bins, all | +0.79 | p = 0.000999 (1000 perms) | rejects |
| Label permutation in score bins, U | +1.37 | p = 0.000999 (1000 perms) | rejects |
| Label permutation in score bins, A1 | +1.25 | p = 0.000999 (1000 perms) | rejects |
| Label permutation in score bins, A2 | +0.89 | p = 0.000999 (1000 perms) | rejects |
| Label permutation in score bins, A3 | +0.49 | p = 0.000999 (1000 perms) | rejects |
| Split-vote halves, all | +1.00 | reps 95% [+0.96, +1.05] | sign kept |
| Split-vote halves, U | +1.48 | reps 95% [+1.33, +1.67] | sign kept |
| Split-vote halves, A1 | +1.68 | reps 95% [+1.53, +1.83] | sign kept |
| Split-vote halves, A2 | +0.93 | reps 95% [+0.85, +1.01] | sign kept |
| Split-vote halves, A3 | +0.82 | reps 95% [+0.76, +0.88] | sign kept |
| Variant: primary | +0.79 | [+0.72, +0.86], p = 3.4e-69 | positive, p < 0.05 |
| Variant: strict lexicon | +0.80 | [+0.73, +0.87], p = 1.7e-68 | positive, p < 0.05 |
| Variant: without wiki topics | +0.80 | [+0.73, +0.88], p = 1.9e-67 | positive, p < 0.05 |
| Variant: without Trump | +0.53 | [+0.47, +0.60], p = 3.4e-41 | positive, p < 0.05 |
| Variant: without COVID | +0.95 | [+0.87, +1.02], p = 1.1e-80 | positive, p < 0.05 |
| Variant: without dominant cartoons | +0.80 | [+0.73, +0.87], p = 2.5e-69 | positive, p < 0.05 |
| Variant: without epoch P0 | +0.74 | [+0.67, +0.81], p = 3.7e-61 | positive, p < 0.05 |
| Variant: without epoch P1 | +0.70 | [+0.62, +0.78], p = 1.1e-47 | positive, p < 0.05 |
| Variant: without epoch P2 | +0.74 | [+0.66, +0.81], p = 1.8e-57 | positive, p < 0.05 |
| Variant: without epoch P3 | +0.83 | [+0.76, +0.91], p = 2.2e-64 | positive, p < 0.05 |
| Variant: without epoch P4 | +0.86 | [+0.78, +0.94], p = 1.9e-62 | positive, p < 0.05 |
| Variant: without epoch P5 | +0.82 | [+0.75, +0.90], p = 5.3e-65 | positive, p < 0.05 |
| Variant: without epoch P6 | +0.85 | [+0.77, +0.93], p = 3.9e-60 | positive, p < 0.05 |
| Variant: without low_votes contests | +0.79 | [+0.72, +0.86], p = 1.8e-68 | positive, p < 0.05 |
| Variant: without approximate dates | +0.79 | [+0.72, +0.86], p = 3.4e-69 | positive, p < 0.05 |
| Variant: Hessel descriptions only | +0.96 | [+0.87, +1.05], p = 5.2e-53 | positive, p < 0.05 |
| Variant: Hessel descriptions only (free) | +0.98 | [+0.89, +1.08], p = 7.7e-53 | positive, p < 0.05 |
| Variant: Hessel descriptions only (image) | +0.76 | [+0.49, +1.02], p = 8.6e-07 | positive, p < 0.05 |
| Variant: topical_all (confirmatory + exploratory) | +0.77 | [+0.70, +0.84], p = 1.5e-66 | positive, p < 0.05 |
| Variant: control topics | +0.25 | [+0.18, +0.32], p = 1.8e-11 | positive, p < 0.05 |
| Variant: length adjusted (tercile x score bin) | +0.78 | [+0.71, +0.85], p = 6.7e-69 | positive, p < 0.05 |
| Variant: placebo: evergreen names (canon) | +0.34 | [+0.29, +0.39], p = 4.1e-33 | placebo shows a gap |
| Variant: topical vs plain' (placebo baseline) | +0.81 | [+0.74, +0.88], p = 8.6e-72 | positive, p < 0.05 |
| Variant: topical minus placebo (paired per cartoon; post hoc) | +0.47 | [+0.38, +0.55], p = 4.4e-23 | positive, p < 0.05 |

## 1. Group-prior null (`polarization_null.null_check`)

Fake counts with no extra divisiveness for any group: each group keeps its own prior on true quality, each caption its vote total. Fitted per regime on the >= 20-vote captions that are plain, topical or control, in contests with >= 5 topical captions (the 366 cartoons of the Q3 estimate; the model cannot be fitted on contests with < 2 plain captions, e.g. 850 has one caption with >= 20 votes). The pooled null pairs simulation i of every regime. Planted control: +0.8 pp extra extreme share on topical captions (the observed pooled mean, rounded).

| regime | drawings | obs_mean | null_mean | null_low | null_high | excess | p_mean |
|---|---|---|---|---|---|---|---|
| all | 366 | +0.79 | -0.00 | -0.04 | +0.03 | +0.80 | 0.00498 |
| U | 26 | +1.37 | +0.01 | -0.12 | +0.14 | +1.37 | 0.00498 |
| A1 | 37 | +1.25 | +0.04 | -0.07 | +0.16 | +1.21 | 0.00498 |
| A2 | 149 | +0.89 | -0.01 | -0.08 | +0.06 | +0.90 | 0.00498 |
| A3 | 154 | +0.49 | -0.01 | -0.06 | +0.05 | +0.49 | 0.00498 |

Planted-effect recovery (planted-run mean minus null-run mean) and power (share of planted runs above the null 95th percentile):

| regime | effect | recovered | recovered_share | power |
|---|---|---|---|---|
| A1 | +0.80 | +0.75 | 0.94 | 1.00 |
| A2 | +0.80 | +0.72 | 0.91 | 1.00 |
| A3 | +0.80 | +0.75 | 0.94 | 1.00 |
| U | +0.80 | +0.81 | 1.01 | 1.00 |
| all | +0.80 | +0.74 | 0.93 | 1.00 |

## 2. Replay of adaptive allocation on the uniform anchor

Anchor = cartoons 635-659 and 540 (every caption there has >= 20 votes). Each replay re-allocates a budget (share of the contest's real votes) and draws each allotted vote without replacement from the caption's own votes; a caption cannot get more votes than it had. lil-KLUCB-like: 3 votes each, then rounds giving one vote to the 1% of captions with the highest lil-KL upper bound on the mean rating (threshold log(log2(2n)/0.1)). A3-like: a floor of 25% of the contest's mean votes for every caption, then rounds giving one vote to the 1% of captions with the highest current mean. Uniform: the same share of every caption's votes (reference: fewer votes, no adaptivity). The Q3 estimate is recomputed on each replay (>= 20-vote rule applied to the replayed counts). Real regimes for comparison (median over contests, contests.csv): A2 Gini 0.50, median/mean votes 0.57, 5.7% of captions < 20 votes; A3 Gini 0.33, median/mean 0.71, 0.6% < 20.

| allocator | share | gini | med_mean | lt20 | median_votes | replay_mean | replay_low | replay_high | bias | attenuation | power |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 1 |  |  |  |  | +1.36 |  |  | +0.00 | 1.00 |  |
| klucb | 0.3 | 0.42 | 0.73 | 18.5% | 43 | +1.40 | +1.24 | +1.63 | +0.04 | 1.03 | 1.00 |
| a3 | 0.4 | 0.30 | 0.63 | 0.0% | 50 | +1.31 | +1.15 | +1.51 | -0.05 | 0.97 | 1.00 |
| uniform | 0.3 | 0.04 | 1.00 | 0.0% | 60 | +1.38 | +1.23 | +1.52 | +0.02 | 1.01 | 1.00 |

False positives (two-sided t over anchor cartoons, α = 0.05). Randomised labels: topical labels shuffled within contests among topical + plain captions (design). Null counts (additional check, not in the design): counts drawn from the group-prior null model fitted on the anchor (no extra divisiveness, groups keep their own true-quality distribution), real labels; this is the case where adaptive allocation could create a gap from quality differences.

| allocator | fp_tests | fp_rate | fp_low | fp_high | fp_p_excess | null_runs | null_fp_rate | null_mean |
|---|---|---|---|---|---|---|---|---|
| none | 600 | 3.8% | 2.4% | 5.7% | 0.925 | 20 | 10.0% | +0.00 |
| klucb | 600 | 5.3% | 3.7% | 7.4% | 0.38 | 20 | 5.0% | -0.02 |
| a3 | 600 | 4.7% | 3.1% | 6.7% | 0.672 | 20 | 5.0% | +0.01 |
| uniform | 600 | 2.8% | 1.7% | 4.5% | 0.997 | 20 | 0.0% | +0.01 |

## 3. Label permutation within score bins

| sample | cartoons | observed | null_low | null_high | p_two_sided |
|---|---|---|---|---|---|
| all | 366 | +0.79 | -0.03 | +0.04 | 0.000999 |
| U | 26 | +1.37 | -0.12 | +0.13 | 0.000999 |
| A1 | 37 | +1.25 | -0.11 | +0.12 | 0.000999 |
| A2 | 149 | +0.89 | -0.06 | +0.06 | 0.000999 |
| A3 | 154 | +0.49 | -0.05 | +0.05 | 0.000999 |

## 4. Split-vote halves

`split`: rating (bins) from half A, extreme share from half B; `same_half`: both from half B (same number of votes, coupled noise).

| mode | sample | reps | cartoons | mean | low | high | positive_share |
|---|---|---|---|---|---|---|---|
| same_half | A1 | 50 | 37 | +1.27 | +1.14 | +1.39 | 1.00 |
| same_half | A2 | 50 | 149 | +0.89 | +0.84 | +0.95 | 1.00 |
| same_half | A3 | 50 | 154 | +0.49 | +0.44 | +0.52 | 1.00 |
| same_half | U | 50 | 26 | +1.38 | +1.25 | +1.49 | 1.00 |
| same_half | all | 50 | 366 | +0.79 | +0.76 | +0.83 | 1.00 |
| split | A1 | 50 | 37 | +1.68 | +1.53 | +1.83 | 1.00 |
| split | A2 | 50 | 149 | +0.93 | +0.85 | +1.01 | 1.00 |
| split | A3 | 50 | 154 | +0.82 | +0.76 | +0.88 | 1.00 |
| split | U | 50 | 26 | +1.48 | +1.33 | +1.67 | 1.00 |
| split | all | 50 | 366 | +1.00 | +0.96 | +1.05 | 1.00 |

## 5. Variants (all cartoons and uniform anchor; mean [95% t-interval] in pp)

| variant | group | all | p_all | n_all | anchor | n_anchor |
|---|---|---|---|---|---|---|
| primary | topical | +0.79 [+0.72, +0.86] | 3.37e-69 | 366 | +1.36 [+1.05, +1.67] | 23 |
| primary (free) | free | +0.82 [+0.74, +0.89] | 7.03e-70 | 365 | +1.40 [+1.10, +1.70] | 23 |
| primary (image) | image | +0.51 [+0.30, +0.72] | 7.3e-06 | 63 | +1.17 [+0.44, +1.90] | 8 |
| strict lexicon | topical | +0.80 [+0.73, +0.87] | 1.75e-68 | 366 | +1.39 [+1.08, +1.70] | 23 |
| without wiki topics | topical | +0.80 [+0.73, +0.88] | 1.91e-67 | 366 | +1.40 [+1.09, +1.71] | 23 |
| without Trump | topical | +0.53 [+0.47, +0.60] | 3.37e-41 | 364 | +1.00 [+0.72, +1.28] | 23 |
| without COVID | topical | +0.95 [+0.87, +1.02] | 1.13e-80 | 366 | +1.36 [+1.05, +1.67] | 23 |
| without dominant cartoons | topical | +0.80 [+0.73, +0.87] | 2.49e-69 | 363 | +1.36 [+1.05, +1.67] | 23 |
| without epoch P0 | topical | +0.74 [+0.67, +0.81] | 3.69e-61 | 331 | +1.37 [+1.04, +1.69] | 22 |
| without epoch P1 | topical | +0.70 [+0.62, +0.78] | 1.1e-47 | 280 | +1.21 [+0.84, +1.58] | 14 |
| without epoch P2 | topical | +0.74 [+0.66, +0.81] | 1.8e-57 | 315 | +1.55 [+1.00, +2.10] | 10 |
| without epoch P3 | topical | +0.83 [+0.76, +0.91] | 2.2e-64 | 326 | +1.36 [+1.05, +1.67] | 23 |
| without epoch P4 | topical | +0.86 [+0.78, +0.94] | 1.93e-62 | 311 | +1.36 [+1.05, +1.67] | 23 |
| without epoch P5 | topical | +0.82 [+0.75, +0.90] | 5.33e-65 | 330 | +1.36 [+1.05, +1.67] | 23 |
| without epoch P6 | topical | +0.85 [+0.77, +0.93] | 3.85e-60 | 303 | +1.36 [+1.05, +1.67] | 23 |
| without low_votes contests | topical | +0.79 [+0.72, +0.86] | 1.79e-68 | 364 | +1.36 [+1.05, +1.67] | 23 |
| without approximate dates | topical | +0.79 [+0.72, +0.86] | 3.37e-69 | 366 | +1.36 [+1.05, +1.67] | 23 |
| Hessel descriptions only | topical | +0.96 [+0.87, +1.05] | 5.22e-53 | 234 | +1.36 [+1.05, +1.67] | 23 |
| Hessel descriptions only | free | +0.98 [+0.89, +1.08] | 7.74e-53 | 234 | +1.40 [+1.10, +1.70] | 23 |
| Hessel descriptions only | image | +0.76 [+0.49, +1.02] | 8.62e-07 | 40 | +1.17 [+0.44, +1.90] | 8 |
| topical_all (confirmatory + exploratory) | topical_all | +0.77 [+0.70, +0.84] | 1.45e-66 | 366 | +1.35 [+1.04, +1.66] | 23 |
| control topics | control | +0.25 [+0.18, +0.32] | 1.77e-11 | 347 | +0.28 [-0.02, +0.59] | 21 |
| length adjusted (tercile x score bin) | topical | +0.78 [+0.71, +0.85] | 6.71e-69 | 366 | +1.35 [+1.05, +1.66] | 23 |
| placebo: evergreen names (canon) | canon | +0.34 [+0.29, +0.39] | 4.06e-33 | 365 | +0.24 [+0.08, +0.40] | 23 |
| topical vs plain' (placebo baseline) | topical | +0.81 [+0.74, +0.88] | 8.65e-72 | 366 | +1.37 [+1.06, +1.68] | 23 |
| topical minus placebo (paired per cartoon; post hoc) | topical-canon | +0.47 [+0.38, +0.55] | 4.36e-23 | 365 | +1.14 [+0.79, +1.48] | 23 |

Notes per variant:

- strict lexicon (topical): topical 61786, plain 2039778
- without wiki topics (topical): 16 topics removed; 3644 captions moved to plain
- without Trump (topical): 14030 captions dropped
- without COVID (topical): 24276 captions dropped
- without dominant cartoons (topical): dropped 630, 751, 733
- without low_votes contests (topical): 7 contests dropped
- without approximate dates (topical): 0 contests have approx/interpolated dates
- Hessel descriptions only (topical): 238 contests
- Hessel descriptions only (free): 238 contests
- Hessel descriptions only (image): 238 contests
- placebo: evergreen names (canon) (canon): canon 41623, plain' 1925656
- topical minus placebo (paired per cartoon; post hoc) (topical-canon): post hoc (added after the smoke run showed a canon gap). Core placebo grid: 'current events' if this is > 0 and the canon gap covers 0 or is <= 1/3 of the topical gap; 'partial' if both are > 0

Figures: `fig_q4_null.png`, `fig_q4_replay.png`, `fig_q4_variants.png` (and SVG).


## Reading

Q3 **passes all five pre-specified checks of the design, with the limits below**: Q3 is confirmed in the extension. Topical captions get about +0.8 pp more extreme votes than plain captions of the same drawing at equal rating (+1.4 pp on the uniform anchor).

- **Not a quality artefact (under the group-prior null model, which keeps vote totals fixed).** The group-prior null keeps each group's own true-quality distribution and gives no gap (null 95% within ±0.16 pp in every regime); it recovers a planted +0.8 pp at 91–101%.
- **Not shared-vote noise.** Taking the rating from one half of the votes and the extreme share from the other half keeps the sign in every replicate (+1.00 pp). The value is larger than the full-data +0.79 pp, which noisier binning on half the votes would predict (largest growth in A3, 0.49 → 0.82), so it is read as "sign kept", not as extra evidence. On null data the split estimator is also biased upward for groups rated below plain (core placebo `reports/ch3_checks/placebo/split_null_bias.csv`: canon +0.16 pp), and topical captions reach the top 10% slightly less often than plain ones (Q2); so the split value is not independent evidence of size.
- **Not created by adaptive allocation, as far as the replay can show.** On the uniform anchor, re-allocating votes like a lil-KLUCB or a floor + boosted-top allocator moves the estimate with the real labels by only +0.04 / −0.05 pp. Criterion 4 (labels shuffled after the replay, 5.3% / 4.7% false positives) checks the calibration of the t-test, not allocation bias; the informative checks are this real-label bias and the null-count replays (real labels, counts from the group-prior null: 5.0% for both allocators, but only 20 runs per allocator). The lil-KLUCB-like replay does not fully reproduce A2's skew (Gini 0.42 vs 0.50 in real A2 contests).
- **Lower in A3 (+0.49 pp) than in U/A1 (+1.3 pp).** The A3-like replay does not reproduce this drop (ratio 0.97), so allocation mechanics alone do not explain it in the replay; A3 also coincides with epochs P4–P6 (see Q5). Descriptive only.
- **Robust to the variants.** Every variant stays positive over all cartoons with p < 1e-6 (all but the image subgroups have p < 1e-10: Hessel-only image 8.6e-7, and the primary image subgroup 7.3e-6, which is a split of the primary rather than a variant; anchor-only rows have fewer cartoons and larger p). Removing Trump captions lowers the pooled gap the most (+0.53 pp); removing COVID captions raises it (+0.95 pp). Length adjustment, lexicon strictness, leaving out the `wiki` topics, the dominant cartoons, low-vote contests or any one epoch change little.
- **Partly a "named reference" effect (placebo: partial).** Naming any specific thing draws slightly fewer lukewarm votes (canon names +0.34 pp overall, +0.24 on the uniform anchor; controls +0.25). Current-events captions draw more: about 6× the canon gap on the anchor and about 2.4× overall (post hoc paired contrast: +1.14 and +0.47 pp); most of the excess comes from political references (persistent politics +1.41 pp, stable across epochs; news events +0.51, about +0.3 after 2020; Q3). Applying the core grid (post hoc; the design gives the placebo no decision rule) this reads as "partial": current-events captions are more divisive than other specific references, but part of the gap is shared by any specific name.

## Caveats

- Lexicon recall ≈ 0.58 (LLM-label validation): mostly a limit of scope (captions that name a topic explicitly); the missed topical captions are about 2% of the plain group, so they shrink the gap by only about that fraction.
- Votes are not randomly assigned; the regimes' allocation rules are only approximated by the replay.
- Replays are capped at each caption's real votes, so they cannot reach A2's long tail (Gini 0.42 vs 0.50; more captions below 20 votes than real A2), and use only the 23 anchor cartoons (2018–19).
- Pop-culture control topics have low LLM-validation precision (godzilla_vs_kong 0.00, dc_films 0.13, marvel_mcu 0.38): the control gap is a rough reference.
- Randomised-label false-positive rates mainly check the calibration of the t-test; the null-count replays (20 per allocator) resolve false-positive rates only to about 5%.
- Null p-values sit at the simulation floor (1/201). The very small t-test p-values treat cartoons as independent; sign counts (332/366) and leave-one-epoch-out (+0.70 to +0.86) do not need that assumption.
- `null_check` was fitted per regime on plain, topical and control captions of the 366 estimable cartoons (`fit_null_model` fails on contest 850, one caption with ≥ 20 votes).
- The placebo's `contemporary` set-aside list covers only 2016–19 names.
- 16 topics have source `wiki` (17 hand additions, squid_game dropped for support).
- This Reading/Caveats section was appended by hand to the script-generated summary; `--steps report` regenerates only the part above.
- Regime and epoch differences are descriptive. Nothing here claims causal effects of news.
