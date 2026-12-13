# Extension lexicon: LLM validation

- Sample: 1413 captions (8 per topic, 88 near, 88 rest, 8 more in-window per news_event topic; seed 2026). Recall uses the main strata only.
- Two blind LLM passes: Cohen's kappa 0.932 on the full label; 92 disagreements adjudicated by a third pass.
- These are LLM labels, not human labels; `label_check_1/2` hold the human labels (filled 13 Dec 2026; see Human check).

| index | precision | precision_low | precision_high | recall | recall_low | recall_high | scope |
|---|---|---|---|---|---|---|---|
| bootstrap | 0.856 | 0.793 | 0.908 | 0.689 | 0.522 | 0.843 | all topics |
| jeffreys | 0.856 | 0.753 | 0.867 | 0.689 | 0.424 | 0.753 | all topics |
| bootstrap | 0.813 | 0.713 | 0.897 | 0.577 | 0.389 | 0.790 | confirmatory topical |
| jeffreys | 0.813 | 0.677 | 0.856 | 0.577 | 0.305 | 0.657 | confirmatory topical |
| bootstrap | 0.831 | 0.745 | 0.902 | 0.615 | 0.431 | 0.807 | all topical |
| jeffreys | 0.831 | 0.710 | 0.861 | 0.615 | 0.348 | 0.691 | all topical |
| in-window point | 0.938 | nan | nan | nan | nan | nan | all topics |
| in-window point | 0.941 | nan | nan | nan | nan | nan | confirmatory topical |
| in-window point | 0.948 | nan | nan | nan | nan | nan | all topical |

<!-- reading: written by hand after the run; kept when `score` regenerates the part above -->

## Reading

- The analysis groups use **in-window** matches: their precision is 0.94 for the confirmatory topical topics (point estimate, tagged-count weighted). The lower any-date precision (0.81) comes from matches outside a topic's news window, which the groups do not count as topical (e.g. ukraine_war 0.13 at any date vs 0.60 in window: "Putin" in 2017-19).
- Recall about 0.58 (wide interval): roughly 4 in 10 topical captions are missed by the lexicon and sit in `plain`. This mostly limits the **scope**: the results describe captions that name a topic explicitly. Because topical captions are only 1.7–5.4% of an epoch's captions, the missed ones are about 2% of the plain group at recall 0.58 (1–4% by epoch; at most about 8% at the interval's lower end, 0.39), so if they resemble the tagged ones they shrink topical-vs-plain gaps by only that fraction. Precision errors dilute more; the human-check disattenuation bounds them (`human_sensitivity/`). A constant miss rate leaves a rank correlation (Q1) unchanged.
- Weak topics in window (confirmatory topical): trump_taxes 0.50 ("taxes" without Trump), anti_vax 0.50, ukraine_war 0.60, north_korea 0.63.
- Control film topics score low (godzilla_vs_kong 0.00, dc_films 0.13, marvel_mcu 0.38) because both LLM passes read bare character names (Godzilla, Batman, Superman) as generic, while the lexicon counts them as the franchise. This is an ambiguity of the instructions for controls; it does not affect topical groups.
- Per-topic values: `per_topic.csv`. Round 1 (78 topics, archived) gave κ 0.921 and pooled any-date precision 0.834 / recall 0.491 for confirmatory topical topics.

## Human check

Appended by hand after the human check; `python -m src.scripts.ch3x_validation score` regenerates only the part above the marker and keeps this section. Outputs: `human/` (`python -m src.scripts.ch3x_human score`) and, post hoc, `human_sensitivity/` (`python -m src.scripts.ch3x_human_sensitivity`). Rules fixed before scoring: `docs/ch3_extension_design.md`, change log "Human check (13 Dec 2026)" and "Human check, adjudication (13 Dec 2026)".

- **Scope.** Two human reviewers checked the 437 `inwin:<topic>` rows (55 news_event topics, up to 8 in-window matches each). This measures the **in-window precision of the news_event topics only**. A row is correct if its stratum topic is in the human label.
- **Adjudication.** The reviewers' labels differ on 9 rows (6 of them on the stratum topic itself); the team adjudicated all 9 (0 unresolved). Headline = the **adjudicated** label (`label_check`); strict (both reviewers keep the topic) and lenient (either keeps it) remain as the bounds of the reviewer disagreement.
- **Precision (adjudicated, headline).** All news_event topics: 0.975 [0.961, 0.986] unweighted, 0.926 [0.806, 0.995] weighted by in-window tagged count. Confirmatory news_event topics: 0.968 [0.946, 0.986] unweighted, 0.904 [0.748, 0.994] weighted. Reviewer bounds (strict–lenient): 0.966–0.980 unweighted, 0.925–0.927 weighted (confirmatory 0.957–0.971 / 0.903–0.904). LLM labels of the same rows: 0.982 / 0.984. 95% stratified bootstrap over rows within topic (2,000 draws, seed 2026).
- **Weights.** `covid` carries 46.0% of the weight (60.1% among confirmatory topics); one of its 8 rows was rejected by both reviewers (the LLM kept it), which explains the lower weighted value and its wide interval. Weighted without covid (post hoc): 0.970 [0.936, 0.994].
- **Agreement.** Reviewer 1 vs reviewer 2: Cohen's κ 0.979 on the full label (raw agreement 0.979); on "topic kept" κ 0.743 (raw 0.986; κ is low because almost every row keeps its topic). Adjudicated label vs the LLM (all 437 rows): κ 0.986 on the full label, 0.839 on "topic kept" (raw 0.993). Each reviewer vs the LLM: κ 0.984 and 0.986.
- **Weak topics.** ukraine_war 0.625 (all label sets; the LLM gives 0.625 too); kavanaugh 0.875 adjudicated (strict 0.625, lenient 1.000). 15 rows rejected by at least one reviewer (9 by both); 11 rejected after adjudication, in 9 topics: `human/rejected.csv`.
- **Coverage.** Of the confirmatory topical captions (the topical group of Q2–Q4: 66,412 in all, 63,755 with ≥ 20 votes), 53.7% in both samples have a match of a human-checked topic; 46.3% are matched only by persistent topics (e.g. trump), which are LLM-validated only (`human/coverage.csv`).
- **Effect on the results (post hoc, `human_sensitivity/`; drop sets on the adjudicated label: (b) precision < 0.75 = ukraine_war; (c) ≥ 1 adjudicated rejection = 9 topics).** Q3 keeps its sign with an interval above 0 in every variant (all cartoons +0.79 to +0.96 pp; earlier strict-label runs +0.78 to +0.97). Q2 "no higher rating" stands (no interval above 0), but its significantly negative top-10% difference depends on covid: without the 9 topics with an adjudicated rejection −0.03 [−0.77, +0.72] pp, p = 0.94; without covid only −0.17 [−0.88, +0.55] pp, p = 0.64; without the other 8, covid kept, −0.70 [−1.33, −0.07] pp, p = 0.031 (strict-label run, 11 topics: −0.01 [−0.75, +0.74] pp, p = 0.99).
- **Not covered.** Persistent politics (the largest Q3 component) and the persistent topics with the lowest LLM in-window precision (trump_taxes 0.50, anti_vax 0.50, north_korea 0.63) are LLM-validated only. The check covers 55 of the 58 news_event topics: chernobyl, david_bowie and muhammad_ali have no in-window match (`../topics/group_gaps_post_hoc.csv`).
- **Caveats.** The workbook was pre-filled with the LLM label, so reviewers may have been anchored towards it (human-LLM agreement may be overstated). Reviewer names are not recorded. The 9 disagreements were adjudicated by the team, not by an independent third reviewer; strict and lenient show how far the result could move. No human recall estimate (recall ≈ 0.58 above stays LLM-only). Persistent topics and control topics were not human-checked. At most 8 rows per topic, so per-topic values are coarse.
