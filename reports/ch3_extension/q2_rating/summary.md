# Q2 — Are topical captions better rated? (Chapter 3 extension, 2016–2024)

**Question.** Within the same drawing, do captions about a current topic (confirmatory lexicon, topic inside its active window) end up higher in their contest than plain captions? Design: `docs/ch3_extension_design.md` (Q2, "What counts as a confirmation", change log of 13 Dec).

**Command** (repo root; ~18 s on the 8 GB laptop; seed 2026; 10,000 permutations):
`/Users/zhiqian/miniconda3/envs/ada/bin/python -m src.scripts.ch3x_q2_rating` (`--quick`: 1,000 permutations, no figures). Code: `src/models/ch3x_q2_rating.py`, `src/scripts/ch3x_q2_rating.py`; tests: `tests/test_ch3x_q2_rating.py`. Every table below is also written to `tables.md` by the script.

## Primary: share in the top 10% (empirical-Bayes score)

Per cartoon: (share of its topical captions in the top 10% of all its ranked captions) − (same share for its plain captions); ranking by the EB-shrunk score (`rank_frame`, `top_share_diffs`); cartoons need ≥ 5 topical captions; t-interval over cartoons.

Coverage: 2,193,232 of 2,255,721 rows ranked. Eleven contests are not estimable (τ² ≤ 1e-6; all `low_votes` snapshots) and are left out as the design says: 511, 512, 513, 515, 516, 517 (U); 606, 690, 695, 730 (A2); 850 (A3). All captions with < 2 votes are in these contests. 367 cartoons remain.

| Subset | Cartoons | Topical in top 10% | Plain in top 10% | Mean diff (pp) | 95% t-interval (pp) | p | Cartoons > 0 |
|---|---|---|---|---|---|---|---|
| **All** | 367 | 9.21% | 10.04% | **−0.82** | **−1.44 to −0.20** | 0.009 | 144 |
| Regime U | 27 | 10.61% | 9.99% | +0.62 | −2.24 to +3.49 | 0.66 | 14 |
| Regime A1 | 37 | 6.20% | 10.21% | −4.00 | −5.64 to −2.37 | <0.001 | 3 |
| Regime A2 | 149 | 11.48% | 9.98% | +1.50 | +0.45 to +2.54 | 0.005 | 82 |
| Regime A3 | 154 | 7.51% | 10.06% | −2.56 | −3.29 to −1.83 | <0.001 | 45 |
| Epoch P0 | 36 | 6.01% | 10.16% | −4.15 | −5.85 to −2.45 | <0.001 | 4 |
| Epoch P1 | 86 | 10.77% | 10.01% | +0.76 | −0.64 to +2.16 | 0.29 | 39 |
| Epoch P2 | 51 | 13.30% | 9.99% | +3.31 | +1.08 to +5.54 | 0.004 | 34 |
| Epoch P3 | 40 | 10.14% | 9.97% | +0.17 | −0.88 to +1.22 | 0.74 | 22 |
| Epoch P4 | 55 | 7.72% | 10.10% | −2.37 | −3.48 to −1.27 | <0.001 | 13 |
| Epoch P5 | 36 | 8.04% | 10.02% | −1.98 | −3.34 to −0.62 | 0.006 | 12 |
| Epoch P6 | 63 | 7.01% | 10.06% | −3.04 | −4.37 to −1.72 | <0.001 | 20 |
| Uniform anchor (635–659 + 540) | 23 | 11.25% | 9.97% | +1.29 | −2.00 to +4.57 | 0.43 | 13 |

Random-effects mean over all cartoons: −0.70 pp (SE 0.27, p = 0.009).

**By group** (all cartoons; regime / epoch / anchor splits of each group in `summary_top10.csv`):

| Group | Cartoons | Mean diff (pp) | 95% t-interval (pp) | Cartoons > 0 | RE mean (pp) |
|---|---|---|---|---|---|
| topical | 367 | −0.82 | −1.44 to −0.20 | 144 | −0.70 |
| image | 63 | −1.31 | −3.08 to +0.45 | 23 | −0.63 |
| free | 366 | −0.94 | −1.57 to −0.31 | 143 | −0.77 |
| control | 349 | −1.61 | −2.40 to −0.82 | 123 | −1.53 |
| control_image | 65 | −3.48 | −4.98 to −1.97 | 19 | −3.00 |
| control_free | 349 | −1.71 | −2.53 to −0.89 | 122 | −1.39 |
| news_event | 283 | −2.76 | −3.52 to −2.00 | 73 | −2.15 |
| persistent_politics | 342 | +1.28 | +0.20 to +2.36 | 166 | +1.63 |
| persistent_issue | 251 | −2.54 | −3.46 to −1.63 | 81 | −1.42 |
| v1_topics | 357 | +0.37 | −0.44 to +1.17 | 162 | +0.76 |
| new_topics | 299 | −3.15 | −3.96 to −2.35 | 69 | −2.33 |
| topical_all | 367 | −0.37 | −0.98 to +0.24 | 159 | −0.28 |

## Sensitivity (topical, all cartoons)

| Variant | Status | Cartoons | Mean diff (pp) | 95% t-interval (pp) |
|---|---|---|---|---|
| Primary (top 10%) | pre-registered | 367 | −0.82 | −1.44 to −0.20 |
| Without low_votes contests | pre-registered | 364 | −0.81 | −1.43 to −0.18 |
| Without source-wiki topics (16; flags rebuilt, their captions become plain) | pre-registered | 367 | −0.81 | −1.44 to −0.17 |
| topical_all | pre-registered | 367 | −0.37 | −0.98 to +0.24 |
| Top 5% cut-off | descriptive, not pre-registered | 367 | −0.40 | −0.79 to −0.01 |
| Top 25% cut-off | descriptive, not pre-registered | 367 | −2.31 | −3.23 to −1.39 |

(16 `wiki` topics: 17 hand additions, of which squid_game failed the support rule.)

## Secondary 1: official finalists (615–831)

Finalist texts matched with `normalize_caption` to captions of the same contest only. 213 of the 216 contests have caption data (646, 656, 659 do not). 590 of their 639 finalists matched (92.3%): 167 contests 3/3, 43 contests 2/3, 3 contests 1/3 (`finalists_per_contest.csv`); most unmatched texts are New Yorker copy-edits.

| | Value |
|---|---|
| Topical share among all captions (mean over contests) | 3.31% |
| Topical share among matched finalists | 0.86% |
| Topical finalists, observed / expected | 5 / 19.7 |
| Mean (finalist share − all-caption share) | −2.44 pp |
| Permutation null SD (10,000 permutations, seed 2026) | 0.73 pp |
| Two-sided permutation p | 0.0013 |
| Post hoc: unmatched finalists tagged with the lexicon (all 639) | 6 / 21.1, −2.37 pp, p = 0.0007 |
| Post hoc: without covid (removed from the lexicon; its captions become plain) | 3 / 11.7, p = 0.0095 |
| Post hoc: without covid (covid-matched captions excluded) | 3 / 11.5, p = 0.0105 |
| Post hoc: without covid and covid_vaccine (removed / excluded) | 3 / 10.8, p = 0.014 / 3 / 10.6, p = 0.022 |

The null shuffles the topical label among each contest's captions (an exact hypergeometric draw per contest). By regime (descriptive): A2 2 topical finalists / 10.0 expected, A3 2 / 8.0, U 1 / 1.7. By epoch block: P3–P4 3 / 11.9, other epochs 2 / 7.9; without covid (post hoc) P3–P4 1 / 4.5, other epochs 2 / 7.2. The post hoc rows (`finalists_no_covid_post_hoc.csv`, `python -m src.scripts.ch3x_posthoc finalists`) use the same permutation test (10,000 draws, seed 2026); the finalist deficit does not depend on COVID.

## Secondary 2: rating z on the uniform anchor

| Group | Cartoons | Mean z diff | 95% t-interval | Cartoons > 0 |
|---|---|---|---|---|
| topical | 23 | +0.016 | −0.126 to +0.158 | 11 |
| image | 8 | −0.063 | −0.364 to +0.238 | 3 |
| free | 23 | −0.017 | −0.167 to +0.132 | 11 |
| control | 21 | −0.034 | −0.183 to +0.116 | 11 |

## Confirmation

Topical top-decile difference −0.82 pp, interval [−1.44, −0.20], entirely negative: **"no higher rating" stands** (`confirmation.csv`), in every pre-specified sensitivity, on the anchor and for the finalists. ("pre-registered" in the tables above and in `sensitivity.csv` means fixed in the design file before outcomes, with a dated change log; there is no external registry.)

## Reading

Across the whole archive, topical captions are **not rated higher** than plain captions of the same drawing (the robust reading): they reach the top 10% slightly less often (9.2% vs 10.0%), but that significantly lower share depends on COVID captions (human-check sensitivity, post hoc: without covid −0.17 [−0.88, +0.55] pp). This is composition, not mis-tagging: COVID captions rank low (P3–P4: COVID vs other topical captions −1.92 pp in the top-10% share, `../q5_time/covid.csv`), and dividing by the human precision keeps −0.84 to −0.91 pp. They are clearly rarer among the official finalists (5 where about 20 would be expected from their share), and that deficit stays without covid (post hoc: 3 vs 11.7, p = 0.0095). On the uniform anchor the z difference is about 0 (interval includes 0), as in the core chapter.

The overall result hides differences between periods: topical captions did slightly better in A2 / P2 (late Trump years) and worse in A1 / P0 (2016) and in A3 / P4–P6 (2021–24). Political captions (persistent_politics) are slightly more often at the top; captions about news events, persistent issues and the topics new to the extension less often. These differences are descriptive: epoch and allocation regime overlap (the P3/P4 break coincides with the A2/A3 change), and under adaptive allocation the vote counts, and so the shrinkage, depend on early ratings. We do not attribute them to the news or to the algorithm.

## Caveats

- **Adaptive allocation.** Captions that look weak early get fewer votes and are shrunk harder toward the contest mean. No claim of random vote assignment; weighting does not remove adaptive selection.
- **Random-effects SE.** The first run used an unpooled per-cartoon SE that is ~0 when no group caption reaches the top, which biased the random-effects means. The shared `top_share_diffs` now uses a pooled-proportion SE (13 Dec, after this agent's report); the RE means above are from the rerun. The confirmation rule uses the t-interval and was not affected. The `ph_re_*` columns (the agent's post hoc pooled-SE version) now equal `re_*`.
- **Lexicon recall** ≈ 0.58 (LLM labels, not human validation): mostly a limit of scope (captions that name a topic explicitly); the missed topical captions are about 2% of the plain group, so they shrink differences by only about that fraction.
- **Finalists** are chosen by the editors (how far crowd ratings inform that choice is not documented here): this result describes editorial selection, not crowd ratings alone. 7.7% of finalists are unmatched; tagging them post hoc does not change the result.
- Top 5% / 25% cut-offs are not pre-specified; post hoc outputs are labelled in file and column names.

## Human check of the lexicon (post hoc, 13 Dec 2026)

Two reviewers checked the in-window matches of the news_event topics, their disagreements adjudicated by the team (`../validation/summary.md`, "Human check"). Rerunning Q2 without the topics rejected in the adjudicated label (`../validation/human_sensitivity/`, all post hoc): "no higher rating" stands in every variant (no interval above 0), but the significantly **lower** top-10% share depends on COVID. Without ukraine_war (adjudicated precision < 0.75): −0.80 [−1.42, −0.18] pp, p = 0.012; without the 9 topics with at least one adjudicated rejection: −0.03 [−0.77, +0.72] pp, p = 0.94; without covid only: −0.17 [−0.88, +0.55] pp, p = 0.64; without the other 8 topics, covid kept: −0.70 [−1.33, −0.07] pp, p = 0.031. The earlier strict-label run (11 topics: −0.01 [−0.75, +0.74] pp, p = 0.99) reads the same. The split into covid / other topics was added after seeing the first (strict) result. The pre-specified `topical_all` variant above (−0.37 pp [−0.98, +0.24]) already included 0. Read the negative difference as "not higher, possibly lower because of COVID captions", not as a robust penalty.
