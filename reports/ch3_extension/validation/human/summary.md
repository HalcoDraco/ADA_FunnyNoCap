# Extension lexicon: human check of in-window matches

- Rows: 437 in-window matches (`inwin:<topic>` strata, 55 news_event topics, up to 8 per topic), checked by two human reviewers. Rules: docs/ch3_extension_design.md, change log "Human check (13 Dec 2026)" and "Human check, adjudication (13 Dec 2026)".
- A row is correct if its stratum topic is in the human label. **Headline: the adjudicated label** (`label_check`): the reviewers' label where they agree; for the 9 rows where their labels differ, the team's adjudication (0 rows unresolved). 6 of those disagreements are about the stratum topic itself; the adjudication kept it in 4 and rejected it in 2.
- Strict (both reviewers keep the topic) and lenient (either keeps it) are kept as the bounds of the reviewer disagreement; the adjudicated value lies between them.
- Pooled precision = sum_t w_t p_t / sum_t w_t; weighted: w_t = in-window tagged count of topic t (as in the LLM score, `stratum_sizes.csv`); unweighted: w_t = 1. 95% interval: stratified bootstrap over rows within topic (2,000 draws, seed 2026), the same draws for the four label sets.

## all news_event topics

| labels | weighted | unweighted | weighted without covid (post hoc) |
|---|---|---|---|
| human adjudicated | 0.926 [0.806, 0.995] | 0.975 [0.961, 0.986] | 0.970 [0.936, 0.994] |
| human strict | 0.925 [0.805, 0.993] | 0.966 [0.950, 0.980] | 0.967 [0.932, 0.991] |
| human lenient | 0.927 [0.807, 0.995] | 0.980 [0.966, 0.991] | 0.971 [0.936, 0.995] |
| LLM (same rows) | 0.984 [0.966, 0.997] | 0.982 [0.970, 0.993] | 0.971 [0.936, 0.995] |

`covid` carries 46.0% of the weight in this scope; its 8 checked rows include 1 human-rejected match(es) (adjudicated).

## confirmatory news_event topics

| labels | weighted | unweighted | weighted without covid (post hoc) |
|---|---|---|---|
| human adjudicated | 0.904 [0.748, 0.994] | 0.968 [0.946, 0.986] | 0.948 [0.887, 0.991] |
| human strict | 0.903 [0.747, 0.993] | 0.957 [0.936, 0.979] | 0.946 [0.885, 0.989] |
| human lenient | 0.904 [0.748, 0.994] | 0.971 [0.954, 0.986] | 0.948 [0.888, 0.991] |
| LLM (same rows) | 0.979 [0.955, 0.996] | 0.975 [0.957, 0.989] | 0.948 [0.888, 0.991] |

`covid` carries 60.1% of the weight in this scope; its 8 checked rows include 1 human-rejected match(es) (adjudicated).

## Agreement (all news_event topics)

| comparison | measure | n | percent_agreement | kappa |
|---|---|---|---|---|
| adjudicated human vs LLM | full label | 437 | 0.986 | 0.986 |
| adjudicated human vs LLM | topic kept | 437 | 0.993 | 0.839 |
| reviewer 1 vs reviewer 2 | full label | 437 | 0.979 | 0.979 |
| reviewer 1 vs reviewer 2 | topic kept | 437 | 0.986 | 0.743 |
| reviewer 1 vs LLM | full label | 437 | 0.984 | 0.984 |
| reviewer 1 vs LLM | topic kept | 437 | 0.993 | 0.839 |
| reviewer 2 vs LLM | full label | 437 | 0.986 | 0.986 |
| reviewer 2 vs LLM | topic kept | 437 | 0.989 | 0.756 |

Kappa on "topic kept" is sensitive to the very high base rate (almost every row keeps its topic, so chance agreement is close to 1): read it together with the raw agreement.

## Topics with at least one rejected row (by either reviewer)

| topic | set | n | adjudicated | strict | lenient | llm_same_rows | weight_N |
|---|---|---|---|---|---|---|---|
| ukraine_war | confirmatory | 8 | 0.625 | 0.625 | 0.625 | 0.625 | 311 |
| kavanaugh | confirmatory | 8 | 0.875 | 0.625 | 1.000 | 1.000 | 45 |
| covid | confirmatory | 8 | 0.875 | 0.875 | 0.875 | 1.000 | 21782 |
| us_elections | confirmatory | 8 | 0.875 | 0.875 | 0.875 | 0.875 | 3095 |
| ai_chatbots | confirmatory | 8 | 0.875 | 0.875 | 0.875 | 0.875 | 1119 |
| clinton_2016 | confirmatory | 8 | 0.875 | 0.875 | 0.875 | 0.875 | 714 |
| isis_syria | confirmatory | 8 | 0.875 | 0.875 | 0.875 | 0.875 | 122 |
| united_airlines | exploratory | 8 | 0.875 | 0.875 | 1.000 | 1.000 | 71 |
| solar_eclipse | exploratory | 8 | 0.875 | 0.875 | 0.875 | 0.875 | 21 |
| supply_chain | exploratory | 8 | 1.000 | 0.875 | 1.000 | 1.000 | 382 |
| taylor_swift | confirmatory | 8 | 1.000 | 0.875 | 1.000 | 1.000 | 127 |

Rows rejected by at least one reviewer: 15 (9 by both reviewers); 11 rejected after adjudication, in 9 topics: `rejected.csv` (column `rejected_adjudicated`).

## Coverage of the analysis groups

In-window topical captions (caption groups of `captions.pkl`) by the validation of their topics: human-checked = news_event topics; LLM-only = persistent_politics / persistent_issue topics. "any human-checked topic" = human-checked only + both.

| scope | sample | category | n | share |
|---|---|---|---|---|
| confirmatory topical (groups of Q2-Q4) | all captions | human-checked topics only | 34173 | 0.515 |
| confirmatory topical (groups of Q2-Q4) | all captions | both | 1513 | 0.023 |
| confirmatory topical (groups of Q2-Q4) | all captions | LLM-only topics only | 30726 | 0.463 |
| confirmatory topical (groups of Q2-Q4) | all captions | any human-checked topic | 35686 | 0.537 |
| confirmatory topical (groups of Q2-Q4) | all captions | total | 66412 | 1.000 |
| confirmatory topical (groups of Q2-Q4) | votes >= 20 | human-checked topics only | 32855 | 0.515 |
| confirmatory topical (groups of Q2-Q4) | votes >= 20 | both | 1408 | 0.022 |
| confirmatory topical (groups of Q2-Q4) | votes >= 20 | LLM-only topics only | 29492 | 0.463 |
| confirmatory topical (groups of Q2-Q4) | votes >= 20 | any human-checked topic | 34263 | 0.537 |
| confirmatory topical (groups of Q2-Q4) | votes >= 20 | total | 63755 | 1.000 |
| all topical (variant topical_all) | all captions | human-checked topics only | 44257 | 0.579 |
| all topical (variant topical_all) | all captions | both | 1882 | 0.025 |
| all topical (variant topical_all) | all captions | LLM-only topics only | 30357 | 0.397 |
| all topical (variant topical_all) | all captions | any human-checked topic | 46139 | 0.603 |
| all topical (variant topical_all) | all captions | total | 76496 | 1.000 |
| all topical (variant topical_all) | votes >= 20 | human-checked topics only | 42729 | 0.580 |
| all topical (variant topical_all) | votes >= 20 | both | 1734 | 0.024 |
| all topical (variant topical_all) | votes >= 20 | LLM-only topics only | 29166 | 0.396 |
| all topical (variant topical_all) | votes >= 20 | any human-checked topic | 44463 | 0.604 |
| all topical (variant topical_all) | votes >= 20 | total | 73629 | 1.000 |

Match-level shares (caption-topic pairs) by kind: `coverage.csv`.

## Caveats

- The workbook was pre-filled with the LLM label: reviewers may have been anchored towards the LLM, so human-LLM agreement may overstate independent agreement.
- Reviewer names are not recorded (only the columns label_check_1 / label_check_2).
- The 9 reviewer disagreements were adjudicated by the team (workbook sheet NO_COINCIDEN), not by an independent third reviewer; strict and lenient show how far the result could move.
- Precision only: the human check sampled in-window matches, so there is no human recall estimate (the lexicon's misses stay estimated by the LLM labels only).
- Only news_event topics were checked. persistent_politics / persistent_issue topics (in the confirmatory topical groups) and control topics remain LLM-validated only.
- At most 8 rows per topic (5 for epstein): per-topic values are coarse (one row = 0.125), and the weighted pooled value is driven by the largest strata (`covid`, `remote_work`, `us_elections`); the unweighted value and the value without covid (post hoc) are shown for this reason. The wide weighted interval comes from resampling the 8 `covid` rows.
- The LLM in-window precision of `../summary.md` (0.941, confirmatory topical) also counts `topic:<t>` rows and persistent topics; the LLM column here uses only the 437 human-checked rows.
