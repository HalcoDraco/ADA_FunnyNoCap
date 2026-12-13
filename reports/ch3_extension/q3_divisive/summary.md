# Q3 (whole archive): are topical captions more divisive at equal rating?

**Question.** Within the same cartoon and at the same mean rating, do captions about current events (`topical`: confirmatory lexicon, in window) get a larger extreme-vote share ((funny + not_funny) / votes) than plain captions? Design: `docs/ch3_extension_design.md`, "Q3 More divisive", and the change log. Core result (22 uniform contests 635–659, lexicon v1): +1.39 pp.

**Command** (repo root): `/Users/zhiqian/miniconda3/envs/ada/bin/python -m src.scripts.ch3x_q3_divisive`; ~30 s, no random draws. `--quick`: smoke run on ~70 contests, written to `quick/`. Tables from `summary.csv`, `drop_by_regime.csv`, `drop_by_decile.csv`, `bin_profile.csv`, `posthoc_checks.csv`, `confirmation.csv`; full versions in `tables.md`.

**Design as run.**
- Sample: captions with ≥ 20 votes (2,158,419 of 2,255,721).
- Primary: `matched_diffs` (20 within-contest score bins, weighted by topical count), cartoons with ≥ 5 topical captions: 366 cartoons. Left out: 510–513 and 515–517 (no caption with ≥ 20 votes), 850 (one caption left), 606, 690, 695, 730 (low-vote snapshots).
- Summary: mean over cartoons with t-interval, two-sided p, sign count, DerSimonian–Laird random-effects (RE) mean; overall, by regime, by epoch, anchor (635–659 and 540). Anchor + 510–519 is a sensitivity row; core window 635–659 a descriptive row.
- Secondary: within-contest quadratic (`polar_diffs` 'polar_adjusted'); vote-weighted bins.
- Groups vs plain: topical, image, free, the three kinds, controls. Every estimate repeated on all captions (descriptive).

**Main result** (matched bins, ≥ 20 votes, topical; pp)

| row | cartoons | mean | 95% CI | p | above 0 | RE mean |
|---|---|---|---|---|---|---|
| all usable | 366 | +0.79 | [+0.72, +0.86] | 3.4e-69 | 332 | +0.75 |
| U | 26 | +1.37 | [+1.07, +1.67] | 1.3e-09 | 26 | +1.31 |
| A1 | 37 | +1.25 | [+1.00, +1.50] | 4e-12 | 36 | +1.19 |
| A2 | 149 | +0.89 | [+0.78, +1.01] | 8.9e-33 | 137 | +0.84 |
| A3 | 154 | +0.49 | [+0.41, +0.56] | 4.2e-27 | 133 | +0.44 |
| P0 | 35 | +1.26 | [+0.99, +1.54] | 5.4e-11 | 34 | +1.18 |
| P1 | 86 | +1.10 | [+0.95, +1.25] | 4e-25 | 81 | +1.09 |
| P2 | 51 | +1.13 | [+0.92, +1.35] | 2.2e-14 | 49 | +1.08 |
| P3 | 40 | +0.47 | [+0.32, +0.63] | 2.4e-07 | 35 | +0.45 |
| P4 | 55 | +0.43 | [+0.33, +0.53] | 3.5e-12 | 48 | +0.39 |
| P5 | 36 | +0.53 | [+0.33, +0.73] | 5.3e-06 | 26 | +0.52 |
| P6 | 63 | +0.51 | [+0.40, +0.62] | 5.9e-13 | 59 | +0.44 |
| **anchor** | 23 | **+1.36** | [+1.05, +1.67] | 6.9e-09 | 23 | +1.31 |
| anchor + 510–519 | 26 | +1.37 | [+1.07, +1.67] | 1.3e-09 | 26 | +1.31 |
| core window 635–659 | 22 | +1.37 | [+1.04, +1.69] | 2e-08 | 22 | +1.32 |

**Secondary estimators** (all cartoons [95% CI] / U / A1 / A2 / A3 / anchor)
- Quadratic: +0.80 [+0.73, +0.87] / +1.37 / +1.24 / +0.91 / +0.49 / +1.36.
- Vote-weighted bins: +1.16 [+1.05, +1.27] / +1.37 / +1.42 / +1.54 / +0.70 / +1.35.

The quadratic agrees with the bins. Vote weighting equals the primary on the uniform contests; under adaptive allocation it is larger because better-rated captions get more votes, shifting weight to the top bins where the gap is largest. It is a different weighting of the same profile, not a bias correction.

**By group** (all cartoons: mean [95% CI], positive cartoons / anchor: mean [95% CI], positive cartoons)

| Group | All cartoons | Anchor |
|---|---|---|
| topical | +0.79 [+0.72, +0.86], 332/366 | +1.36 [+1.05, +1.67], 23/23 |
| free | +0.82 [+0.74, +0.89], 332/365 | +1.40 [+1.10, +1.70], 23/23 |
| image | +0.51 [+0.30, +0.72], 48/63 | +1.17 [+0.44, +1.90], 8/8 |
| news_event | +0.51 [+0.43, +0.59], 222/280 | +1.06 [+0.64, +1.49], 16/19 |
| persistent_politics | +1.41 [+1.32, +1.50], 327/341 | +1.74 [+1.43, +2.05], 23/23 |
| persistent_issue | +0.35 [+0.23, +0.46], 157/247 | +0.57 [+0.11, +1.03], 13/16 |
| control | +0.25 [+0.18, +0.32], 239/347 | +0.28 [−0.02, +0.59], 15/21 |
| control_free | +0.27 [+0.20, +0.34] | +0.38 [+0.00, +0.75] |
| control_image | +0.17 [+0.02, +0.31], 42/65 | +0.39 [−0.05, +0.84], 4/4 |

By kind and epoch: persistent_politics stays between +1.13 and +1.75 in every epoch; news_event goes from +0.78 to +1.00 in P0–P2 down to +0.30 to +0.38 in P3–P6; persistent_issue stays between +0.12 and +0.48.

**All captions, no vote filter** (descriptive; the core +1.39 used all captions with lexicon v1)
- All cartoons +0.78 [+0.71, +0.85], 342 of 378 positive; anchor +1.36 (no anchor caption has < 20 votes); core window +1.37, 22/22.
- U +1.30 (33 cartoons), A1 +1.20, A2 +0.86, A3 +0.48.
- The exact +1.39 with lexicon v1 is the Q5 code check.

**Captions dropped by the ≥ 20-vote rule**

| Regime | Dropped | Topical | Plain |
|---|---|---|---|
| U | 18.2% | 16.0% | 18.6% |
| A1 | 1.8% | 1.4% | 1.8% |
| A2 | 5.7% | 6.1% | 5.6% |
| A3 | 0.6% | 0.1% | 0.6% |
| All | 4.3% | 4.0% | 4.3% |

- By score decile: 6.9% of the lowest-rated decile, 2.7% of the highest (topical 6.6% → 1.2%, plain 6.9% → 2.8%).
- All of U's drop is 510–519 (none from the anchor); all of A3's is contest 850.
- *Post hoc:* without the low-vote contests 0.8% are dropped (topical 0.7%), almost all from the lowest four deciles under A1/A2.

**Score-bin profile** (topical − plain, pp)

| Bin | 1 | 5 | 10 | 15 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|
| Gap | +0.13 | +0.29 | +0.69 | +0.92 | +1.32 | +1.50 | +2.49 |

- In the lowest-rated captions ~95% of votes are extreme (almost all "not funny") for both groups; the gap grows with rating rank.
- Rating balance within bins 1–19 is within 0.0003; in bin 20 topical captions are rated 0.0074 lower. *Post hoc:* a linear rating adjustment inside the top bin gives +1.86 pp there (~0.03 pp of the pooled estimate); with 40 bins the pooled estimate is still +0.79 pp [+0.72, +0.86].

**Confirmation (this analysis's part)**

| Criterion | Value | Met |
|---|---|---|
| Pooled mean > 0 with p < 0.05 | +0.79 pp, p = 3.4e-69 | yes |
| Uniform anchor positive | +1.36 pp, 23/23 | yes |

The null_check, replay and split-vote criteria are in `../q4_checks/`.

**Reading.** Topical captions get more extreme votes than plain captions of the same drawing at equal rating: +0.79 pp, positive in 332 of 366 cartoons, with all three estimators and in every regime and epoch. On the uniform anchor the gap is +1.36 pp, the size of the core result. The gap is about twice as large before 2020 (P0–P2, U/A1: +1.1 to +1.4 pp) as after (P3–P6, A3: about +0.5 pp); the LOWESS line falls around cartoons 670–710, inside A2 and before the A3 change at 741. The drop comes with weaker news-event and issue topics (news events +0.78 to +1.00 pp in P0–P2, +0.30 to +0.38 in P3–P6), while persistent politics stays at +1.1 to +1.8 pp in every epoch (+1.41 overall); without Trump captions the pooled gap is +0.53 pp (Q4). Most of the effect is carried by political references. The p-values treat cartoons as independent (cartoons of an epoch share news and allocation); the sign count (332/366; 309/343 outside the anchor) and the leave-one-epoch-out runs (+0.70 to +0.86, Q4) do not need that assumption. These differences are descriptive; how much adaptive allocation itself attenuates the estimate is measured by the replay simulation in Q4.

**Placebo qualification (from Q4).** Naming any specific thing draws slightly fewer lukewarm votes (canon names +0.34 pp overall, +0.24 on the uniform anchor; controls +0.25). Current-events captions draw more: about 6× the canon gap on the anchor and about 2.4× overall (post hoc paired contrast: +1.14 and +0.47 pp); most of the excess comes from political references (persistent politics +1.41 pp, stable across epochs; news events +0.51, about +0.3 after 2020). Applying the core grid (post hoc; the design gives the placebo no decision rule) this reads as **partial**: current-events captions are more divisive than other specific references, but part of the gap is shared by any specific name.

**Caveats.**
- Adaptive regimes do not assign votes at random and nothing here removes that selection. Regime, epoch and topic mix change together: their differences are not causal.
- Control topics are also more divisive than plain captions (+0.25 pp, about a third of the topical gap; their LLM precision is low for the film controls): part of the effect may be a general "named reference" effect. A topical − control contrast was not pre-specified.
- Over the whole archive image-prompted captions show a smaller gap than free ones (+0.51 vs +0.82 pp, 63 cartoons).
- Lexicon recall ≈ 0.58 (LLM labels): mostly a limit of scope (captions that name a topic explicitly); missed topical captions are about 2% of the plain group (1–4% by epoch), so they shrink the gap by only about that fraction.
- `official` and `cartoon` differ by one for 13 contests (644–658 → 645–659); the anchor uses `cartoon`.

**Figures.** `fig_q3_forest` (regime and epoch rows, anchor highlighted, all-caption estimates hollow, RE diamonds); `fig_q3_over_time` (per-cartoon differences by cartoon number, LOWESS, regime shading, anchor outlined); `fig_q3_bins` (topical vs plain extreme share and their difference by score bin).

**Human check (post hoc).** Q3 survives the human-check sensitivity: without low-precision or rejected topics (adjudicated human label) +0.79 to +0.96 pp (anchor +1.35 to +1.38), every interval above 0; the earlier strict-label runs give +0.78 to +0.97 pp (`../validation/human_sensitivity/`).
