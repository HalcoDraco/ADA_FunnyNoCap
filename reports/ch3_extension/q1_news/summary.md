# Q1 (RQ6): do captions follow the news? (Chapter 3 extension)

**Question.** Is a topic's caption share higher in contests whose submission window had more Wikipedia attention to the topic?

**Command** (repo root): `/Users/zhiqian/miniconda3/envs/ada/bin/python -m src.scripts.ch3x_q1_news --download` (once, needs internet; cached) then `... -m src.scripts.ch3x_q1_news` (`--quick` for a smoke run). Runtime of the analysis: 53.4 min (offline once cached). Seed 2026.

## Design as implemented

- Contests: 378 usable contests (2,255,721 caption rows). Date quality: exact 212, external 91, derived 74, corrected 1. All of them are usable dates for RQ6 (no interpolated/approximate dates remain), so the primary-dates restriction removes nothing.
- Analysis range per topic: `active` ranges ± 8 weeks, merged, clipped to the pageview period 2016-01-01..2024-06-30 (topics active 2016–2024, i.e. persistent topics and controls, use the whole archive). A contest is in range when its whole submission window (Monday `sub_start` .. Sunday `submission_end`) is inside one range segment.
- Share = captions of the contest matching the topic at any date (`tags_default.pkl`) / all captions of the contest. Testable: ≥ 20 matching captions and ≥ 3 contests with a match, in range.
- Attention = mean daily user views in the window, summed over the topic's `wiki` articles, each with its redirects (W2 `daily_views.csv` when the article is there, otherwise fetched with `ch3x_trends.views_exact`, case-safe cache). Table: `topic_articles.csv`; daily series per topic: `topic_daily_views.csv`.
- Primary p: one-sided rotation test over every circular shift of the topic's daily series restricted to its range (range days concatenated; p floor 1/range days). Second null: 1999 IAAFT surrogates of the same series (p floor 1/2000). Holm within each family (topical confirmatory, topical exploratory, controls) and scope.
- Pooled family test: mean ρ over the family under one common circular offset k applied to all topics (k = 1..3103; a topic with a shorter range is rotated by k mod its length).
- Mismatch placebo: each topic's share vs every other topic's attention; for the headline set, the matched mean ρ against 999 random derangements (each topic gets another member's views).
- Event study: peaks = the 3 highest Monday–Sunday weeks of mean daily views inside the topic's range, chosen greedily at least 8 weeks apart. Relative share = share / topic's mean share in range. Per peak: mean relative share of the contests whose window is 0..3 weeks after the peak week minus the one 1..4 weeks before. Null: 999 draws of random peak weeks (same greedy rule on random scores).
- Scopes: `all` (primary; every contest in range) and `free` (contests where the topic is an image pair, `image_topics_ext_v1.csv` suggested = yes, dropped). Image pairs: attention percentile of their window among the topic's contests.

## Headline: pooled family test (confirmatory topical set)

| set | scope | n_positive | topics | mean_rho | null_q95 | p_shift | n_shifts |
|---|---|---|---|---|---|---|---|
| HEADLINE: confirmatory topical | all | 45.000 | 48 | 0.314 | 0.062 | 0.003 | 3103 |
| confirmatory topical, image-pair contests dropped (free) | free | 42.000 | 45 | 0.314 | 0.064 | 0.003 | 3103 |
| sensitivity: confirmatory topical without source wiki | all | 33.000 | 36 | 0.325 | 0.073 | 0.003 | 3103 |
| sensitivity: confirmatory topical without hand-map promotions | all | 42.000 | 45 | 0.311 | 0.068 | 0.003 | 3103 |
| confirmatory topical, news_event only (descriptive) | all | 33.000 | 34 | 0.352 | 0.101 | 0.004 | 2185 |
| confirmatory topical, persistent only (descriptive) | all | 12.000 | 14 | 0.222 | 0.118 | 0.002 | 3103 |
| exploratory topical (apart) | all | 19.000 | 20 | 0.380 | 0.133 | 0.003 | 1624 |
| controls (reference) | all | 24.000 | 28 | 0.082 | 0.054 | 0.005 | 3103 |
| POST HOC: confirmatory topical minus controls (difference of mean rho) | all |  | 76 | 0.232 | 0.071 | 0.003 | 3103 |

Headline members (48): shutdown border_wall us_elections kavanaugh kondo fyre polar_vortex brexit banksy anti_vax trump mueller_russia trump_taxes fake_news_media climate metoo covid covid_vaccine biden clinton_2016 sanders blm_protests tiger_king crypto inflation ukraine_war musk_twitter roe_dobbs british_royals ai_chatbots taylor_swift barbenheimer olympics pokemon_go isis_syria north_korea obama israel_gaza zika guns mpox trade_war epstein qanon supreme_court world_cup afghanistan_war alexandria_ocasio_cortez.

## Per-topic results (scope `all`, testable topics)

Testable: 48 confirmatory topical, 20 exploratory topical, 28 controls. p_shift < 0.05 / Holm < 0.05: confirmatory 22/0, exploratory 13/0, controls 11/0. Positive ρ: confirmatory 45/48, exploratory 19/20, controls 24/28.

### Confirmatory topical

| topic | set | kind | source | n_contests | n_captions | n_contests_matched | rho | shift_q95 | p_shift | p_shift_holm | p_iaaft | p_iaaft_holm | mismatch_median | mismatch_ge_obs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| covid | confirmatory | news_event | burst | 169 | 21890 | 166 | 0.703 | 0.707 | 0.055 | 1.000 | 0.001 | 0.024 | 0.185 | 0.040 |
| covid_vaccine | confirmatory | news_event | burst | 132 | 3537 | 112 | 0.688 | 0.651 | 0.006 | 0.249 | 0.009 | 0.270 | 0.163 | 0.000 |
| pokemon_go | confirmatory | news_event | burst | 27 | 193 | 16 | 0.664 | 0.692 | 0.109 | 1.000 | 0.035 | 0.770 | -0.079 | 0.010 |
| roe_dobbs | confirmatory | news_event | burst | 39 | 67 | 20 | 0.595 | 0.424 | 0.007 | 0.265 | 0.001 | 0.024 | -0.055 | 0.000 |
| trump | confirmatory | persistent_politics | v1 | 378 | 14925 | 374 | 0.574 | 0.484 | 0.003 | 0.130 | 0.001 | 0.024 | -0.151 | 0.010 |
| barbenheimer | confirmatory | news_event | burst | 27 | 449 | 17 | 0.564 | 0.649 | 0.153 | 1.000 | 0.047 | 0.893 | -0.006 | 0.020 |
| ukraine_war | confirmatory | news_event | burst | 110 | 312 | 53 | 0.539 | 0.414 | 0.006 | 0.265 | 0.001 | 0.024 | 0.020 | 0.000 |
| mpox | confirmatory | news_event | wiki | 62 | 36 | 9 | 0.530 | 0.481 | 0.015 | 0.523 | 0.003 | 0.090 | -0.004 | 0.000 |
| kondo | confirmatory | news_event | v1 | 25 | 51 | 8 | 0.520 | 0.576 | 0.082 | 1.000 | 0.062 | 1.000 | 0.046 | 0.040 |
| kavanaugh | confirmatory | news_event | v1 | 28 | 46 | 9 | 0.513 | 0.538 | 0.112 | 1.000 | 0.018 | 0.486 | 0.011 | 0.030 |
| tiger_king | confirmatory | news_event | burst | 24 | 57 | 10 | 0.488 | 0.453 | 0.034 | 0.956 | 0.021 | 0.559 | 0.098 | 0.040 |
| olympics | confirmatory | news_event | burst | 83 | 191 | 33 | 0.483 | 0.488 | 0.058 | 1.000 | 0.041 | 0.861 | -0.077 | 0.000 |
| world_cup | confirmatory | news_event | wiki | 45 | 61 | 5 | 0.480 | 0.471 | 0.032 | 0.954 | 0.030 | 0.708 | -0.050 | 0.000 |
| israel_gaza | confirmatory | news_event | wiki | 58 | 32 | 17 | 0.445 | 0.381 | 0.028 | 0.879 | 0.004 | 0.132 | 0.026 | 0.000 |
| blm_protests | confirmatory | news_event | burst | 31 | 136 | 18 | 0.419 | 0.454 | 0.066 | 1.000 | 0.025 | 0.637 | -0.091 | 0.010 |
| metoo | confirmatory | persistent_issue | v1 | 309 | 716 | 135 | 0.417 | 0.423 | 0.052 | 1.000 | 0.004 | 0.122 | -0.045 | 0.010 |
| epstein | confirmatory | news_event | wiki | 48 | 22 | 15 | 0.395 | 0.306 | 0.007 | 0.292 | 0.006 | 0.201 | -0.029 | 0.010 |
| shutdown | confirmatory | news_event | v1 | 40 | 78 | 9 | 0.371 | 0.404 | 0.092 | 1.000 | 0.006 | 0.192 | 0.020 | 0.101 |
| obama | confirmatory | persistent_politics | wiki | 378 | 627 | 162 | 0.369 | 0.329 | 0.015 | 0.541 | 0.001 | 0.024 | -0.132 | 0.091 |
| sanders | confirmatory | news_event | burst | 114 | 309 | 68 | 0.344 | 0.253 | 0.022 | 0.733 | 0.002 | 0.060 | -0.194 | 0.081 |
| musk_twitter | confirmatory | news_event | burst | 96 | 584 | 65 | 0.339 | 0.200 | 0.001 | 0.064 | 0.002 | 0.074 | 0.008 | 0.000 |
| isis_syria | confirmatory | news_event | wiki | 147 | 122 | 41 | 0.319 | 0.341 | 0.076 | 1.000 | 0.015 | 0.420 | 0.000 | 0.061 |
| brexit | confirmatory | news_event | v1 | 232 | 247 | 66 | 0.304 | 0.230 | 0.011 | 0.417 | 0.001 | 0.041 | -0.016 | 0.000 |
| alexandria_ocasio_cortez | confirmatory | persistent_politics | wiki_rule | 378 | 31 | 26 | 0.300 | 0.246 | 0.006 | 0.249 | 0.001 | 0.024 | -0.000 | 0.000 |
| mueller_russia | confirmatory | persistent_politics | v1 | 150 | 1211 | 113 | 0.297 | 0.263 | 0.016 | 0.545 | 0.002 | 0.060 | 0.000 | 0.000 |
| biden | confirmatory | persistent_politics | burst | 241 | 764 | 199 | 0.291 | 0.274 | 0.032 | 0.954 | 0.004 | 0.122 | 0.006 | 0.081 |
| us_elections | confirmatory | news_event | v1 | 184 | 3962 | 169 | 0.278 | 0.214 | 0.003 | 0.116 | 0.042 | 0.861 | -0.109 | 0.071 |
| ai_chatbots | confirmatory | news_event | burst | 73 | 1128 | 64 | 0.278 | 0.379 | 0.148 | 1.000 | 0.131 | 1.000 | -0.084 | 0.081 |
| inflation | confirmatory | news_event | burst | 135 | 1054 | 91 | 0.271 | 0.358 | 0.151 | 1.000 | 0.074 | 1.000 | -0.055 | 0.020 |
| taylor_swift | confirmatory | news_event | burst | 60 | 132 | 38 | 0.270 | 0.301 | 0.083 | 1.000 | 0.075 | 1.000 | -0.024 | 0.030 |
| polar_vortex | confirmatory | news_event | v1 | 51 | 36 | 3 | 0.255 | 0.301 | 0.093 | 1.000 | 0.090 | 1.000 | 0.047 | 0.040 |
| qanon | confirmatory | persistent_politics | wiki | 352 | 162 | 80 | 0.236 | 0.223 | 0.026 | 0.841 | 0.029 | 0.708 | 0.031 | 0.000 |
| british_royals | confirmatory | news_event | burst | 133 | 456 | 39 | 0.231 | 0.132 | 0.004 | 0.168 | 0.002 | 0.060 | -0.036 | 0.000 |
| fake_news_media | confirmatory | persistent_politics | v1 | 352 | 2291 | 260 | 0.219 | 0.363 | 0.166 | 1.000 | 0.135 | 1.000 | -0.105 | 0.172 |
| north_korea | confirmatory | persistent_politics | wiki | 378 | 221 | 75 | 0.218 | 0.148 | 0.002 | 0.106 | 0.001 | 0.024 | -0.058 | 0.020 |
| afghanistan_war | confirmatory | news_event | wiki_rule | 268 | 27 | 10 | 0.154 | 0.148 | 0.042 | 1.000 | 0.076 | 1.000 | 0.028 | 0.162 |
| fyre | confirmatory | news_event | v1 | 42 | 32 | 6 | 0.149 | 0.248 | 0.145 | 1.000 | 0.170 | 1.000 | 0.000 | 0.162 |
| crypto | confirmatory | news_event | burst | 132 | 1037 | 102 | 0.149 | 0.225 | 0.217 | 1.000 | 0.048 | 0.893 | 0.013 | 0.253 |
| guns | confirmatory | persistent_issue | wiki | 378 | 948 | 122 | 0.136 | 0.107 | 0.012 | 0.429 | 0.009 | 0.275 | -0.029 | 0.010 |
| zika | confirmatory | news_event | wiki | 44 | 21 | 9 | 0.136 | 0.254 | 0.271 | 1.000 | 0.214 | 1.000 | -0.077 | 0.121 |
| banksy | confirmatory | news_event | v1 | 21 | 158 | 4 | 0.091 | 0.327 | 0.379 | 1.000 | 0.344 | 1.000 | 0.004 | 0.333 |
| clinton_2016 | confirmatory | news_event | burst | 46 | 968 | 46 | 0.084 | 0.393 | 0.339 | 1.000 | 0.348 | 1.000 | 0.000 | 0.293 |
| supreme_court | confirmatory | persistent_politics | wiki | 378 | 370 | 121 | 0.081 | 0.151 | 0.226 | 1.000 | 0.242 | 1.000 | -0.003 | 0.283 |
| climate | confirmatory | persistent_issue | v1 | 378 | 10011 | 319 | 0.051 | 0.088 | 0.176 | 1.000 | 0.155 | 1.000 | 0.009 | 0.141 |
| trade_war | confirmatory | news_event | wiki | 99 | 190 | 40 | 0.005 | 0.280 | 0.548 | 1.000 | 0.477 | 1.000 | -0.020 | 0.374 |
| anti_vax | confirmatory | persistent_issue | v1 | 378 | 587 | 121 | -0.013 | 0.357 | 0.559 | 1.000 | 0.537 | 1.000 | 0.102 | 0.646 |
| trump_taxes | confirmatory | persistent_politics | v1 | 318 | 305 | 58 | -0.064 | 0.125 | 0.834 | 1.000 | 0.841 | 1.000 | -0.015 | 0.747 |
| border_wall | confirmatory | news_event | v1 | 230 | 1083 | 133 | -0.099 | 0.196 | 0.764 | 1.000 | 0.826 | 1.000 | -0.068 | 0.596 |

### Exploratory topical (never in the headline)

| topic | set | kind | source | n_contests | n_captions | n_contests_matched | rho | shift_q95 | p_shift | p_shift_holm | p_iaaft | p_iaaft_holm | mismatch_median | mismatch_ge_obs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| united_airlines | exploratory | news_event | burst | 22 | 72 | 7 | 0.794 | 0.681 | 0.029 | 0.386 | 0.003 | 0.048 | 0.000 | 0.000 |
| wordle | exploratory | news_event | burst | 36 | 69 | 15 | 0.632 | 0.619 | 0.020 | 0.307 | 0.007 | 0.105 | 0.029 | 0.000 |
| oscars_slap | exploratory | news_event | burst | 21 | 71 | 3 | 0.620 | 0.558 | 0.011 | 0.195 | 0.001 | 0.010 | 0.033 | 0.000 |
| spy_balloon | exploratory | news_event | burst | 20 | 34 | 7 | 0.545 | 0.433 | 0.011 | 0.195 | 0.007 | 0.105 | 0.044 | 0.010 |
| space_billionaires | exploratory | news_event | burst | 31 | 126 | 16 | 0.527 | 0.511 | 0.038 | 0.421 | 0.009 | 0.117 | 0.029 | 0.030 |
| tax_reform_2017 | exploratory | news_event | burst | 31 | 142 | 13 | 0.513 | 0.579 | 0.120 | 0.599 | 0.068 | 0.408 | 0.000 | 0.010 |
| murder_hornets | exploratory | news_event | burst | 25 | 30 | 9 | 0.477 | 0.461 | 0.044 | 0.421 | 0.029 | 0.203 | 0.000 | 0.040 |
| stimulus | exploratory | news_event | burst | 55 | 123 | 34 | 0.462 | 0.443 | 0.044 | 0.421 | 0.006 | 0.096 | 0.041 | 0.000 |
| health_care_repeal | exploratory | news_event | burst | 50 | 656 | 40 | 0.446 | 0.401 | 0.007 | 0.145 | 0.014 | 0.154 | 0.000 | 0.000 |
| supply_chain | exploratory | news_event | burst | 96 | 386 | 58 | 0.435 | 0.406 | 0.028 | 0.386 | 0.018 | 0.175 | -0.130 | 0.000 |
| pruitt_epa | exploratory | news_event | burst | 79 | 193 | 27 | 0.323 | 0.256 | 0.011 | 0.195 | 0.009 | 0.117 | 0.000 | 0.000 |
| remote_work | exploratory | news_event | burst | 201 | 8416 | 175 | 0.323 | 0.290 | 0.039 | 0.421 | 0.004 | 0.081 | 0.083 | 0.030 |
| space_force | exploratory | news_event | burst | 105 | 104 | 21 | 0.314 | 0.279 | 0.028 | 0.386 | 0.018 | 0.175 | -0.023 | 0.000 |
| capitol_attack | exploratory | news_event | burst | 60 | 141 | 36 | 0.276 | 0.276 | 0.052 | 0.421 | 0.019 | 0.175 | 0.070 | 0.202 |
| super_bowl | exploratory | news_event | burst | 148 | 105 | 42 | 0.270 | 0.333 | 0.132 | 0.599 | 0.141 | 0.423 | 0.006 | 0.010 |
| solar_eclipse | exploratory | news_event | burst | 53 | 69 | 16 | 0.263 | 0.309 | 0.088 | 0.529 | 0.078 | 0.408 | -0.036 | 0.020 |
| karen | exploratory | news_event | burst | 88 | 105 | 36 | 0.251 | 0.201 | 0.009 | 0.163 | 0.005 | 0.085 | 0.021 | 0.010 |
| ozempic | exploratory | news_event | burst | 87 | 267 | 30 | 0.222 | 0.313 | 0.151 | 0.599 | 0.102 | 0.408 | -0.047 | 0.101 |
| trump_indictments | exploratory | news_event | burst | 84 | 132 | 35 | 0.123 | 0.194 | 0.186 | 0.599 | 0.154 | 0.423 | -0.006 | 0.081 |
| impeachment | exploratory | news_event | burst | 56 | 201 | 31 | -0.210 | 0.613 | 0.684 | 0.684 | 0.805 | 0.805 | 0.000 | 0.687 |

### Controls (reference; should not track news)

| topic | set | kind | source | n_contests | n_captions | n_contests_matched | rho | shift_q95 | p_shift | p_shift_holm | p_iaaft | p_iaaft_holm | mismatch_median | mismatch_ge_obs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| amazon | confirmatory | control | v1 | 378 | 4300 | 320 | 0.185 | 0.180 | 0.036 | 0.649 | 0.023 | 0.427 | 0.020 | 0.000 |
| rideshare | exploratory | control | burst | 378 | 3085 | 266 | 0.175 | 0.140 | 0.004 | 0.117 | 0.011 | 0.273 | -0.041 | 0.040 |
| queens_gambit | confirmatory | control | wiki_rule | 378 | 43 | 8 | 0.170 | 0.148 | 0.014 | 0.332 | 0.011 | 0.275 | 0.024 | 0.000 |
| game_of_thrones | confirmatory | control | v1 | 378 | 1320 | 115 | 0.162 | 0.180 | 0.097 | 1.000 | 0.059 | 0.826 | -0.064 | 0.071 |
| star_wars | confirmatory | control | wiki | 378 | 264 | 123 | 0.146 | 0.100 | 0.005 | 0.130 | 0.004 | 0.098 | 0.001 | 0.000 |
| westworld | confirmatory | control | wiki_rule | 378 | 50 | 20 | 0.141 | 0.150 | 0.080 | 1.000 | 0.022 | 0.427 | -0.014 | 0.051 |
| kim_kardashian | confirmatory | control | wiki_rule | 378 | 39 | 25 | 0.135 | 0.102 | 0.014 | 0.332 | 0.007 | 0.202 | -0.001 | 0.020 |
| food_fads | exploratory | control | burst | 378 | 16454 | 337 | 0.131 | 0.102 | 0.009 | 0.234 | 0.017 | 0.374 | -0.015 | 0.020 |
| kanye_west | confirmatory | control | wiki_rule | 378 | 88 | 53 | 0.124 | 0.096 | 0.016 | 0.332 | 0.018 | 0.374 | -0.015 | 0.040 |
| tom_cruise | confirmatory | control | wiki_rule | 378 | 50 | 25 | 0.124 | 0.101 | 0.022 | 0.445 | 0.017 | 0.374 | 0.022 | 0.051 |
| lionel_messi | confirmatory | control | wiki_rule | 378 | 43 | 4 | 0.122 | 0.089 | 0.008 | 0.209 | 0.012 | 0.288 | 0.016 | 0.040 |
| millennials | confirmatory | control | wiki | 378 | 1098 | 254 | 0.114 | 0.131 | 0.110 | 1.000 | 0.046 | 0.712 | -0.023 | 0.081 |
| elton_john | confirmatory | control | wiki_rule | 378 | 261 | 36 | 0.110 | 0.121 | 0.082 | 1.000 | 0.064 | 0.832 | 0.017 | 0.111 |
| marvel_mcu | confirmatory | control | wiki_rule | 378 | 173 | 75 | 0.106 | 0.086 | 0.033 | 0.624 | 0.014 | 0.322 | 0.024 | 0.030 |
| streaming | confirmatory | control | burst | 378 | 1263 | 215 | 0.105 | 0.107 | 0.064 | 1.000 | 0.134 | 1.000 | 0.013 | 0.111 |
| godzilla_vs_kong | confirmatory | control | wiki_rule | 378 | 563 | 69 | 0.094 | 0.084 | 0.014 | 0.332 | 0.031 | 0.527 | 0.010 | 0.051 |
| handmaids_tale | confirmatory | control | wiki_rule | 378 | 52 | 5 | 0.076 | 0.086 | 0.065 | 1.000 | 0.044 | 0.712 | -0.003 | 0.051 |
| lady_gaga | confirmatory | control | wiki_rule | 378 | 78 | 39 | 0.075 | 0.098 | 0.102 | 1.000 | 0.092 | 1.000 | 0.003 | 0.141 |
| stranger_things | confirmatory | control | wiki_rule | 378 | 124 | 27 | 0.052 | 0.097 | 0.185 | 1.000 | 0.185 | 1.000 | 0.012 | 0.172 |
| dating_apps | confirmatory | control | v1 | 378 | 2954 | 247 | 0.050 | 0.105 | 0.324 | 1.000 | 0.285 | 1.000 | -0.007 | 0.182 |
| dc_films | confirmatory | control | wiki_rule | 378 | 384 | 102 | 0.042 | 0.075 | 0.176 | 1.000 | 0.201 | 1.000 | -0.018 | 0.212 |
| tom_brady | confirmatory | control | wiki_rule | 378 | 43 | 24 | 0.034 | 0.060 | 0.204 | 1.000 | 0.238 | 1.000 | -0.002 | 0.141 |
| coffee_chains | exploratory | control | burst | 378 | 1479 | 169 | 0.034 | 0.108 | 0.247 | 1.000 | 0.259 | 1.000 | -0.028 | 0.263 |
| tiktok_social | confirmatory | control | burst | 378 | 4142 | 354 | 0.015 | 0.079 | 0.490 | 1.000 | 0.378 | 1.000 | 0.018 | 0.535 |
| it_2017 | confirmatory | control | wiki_rule | 378 | 54 | 7 | -0.024 | 0.058 | 0.745 | 1.000 | 0.722 | 1.000 | -0.006 | 0.707 |
| walking_dead | confirmatory | control | wiki_rule | 378 | 30 | 12 | -0.052 | 0.079 | 0.845 | 1.000 | 0.838 | 1.000 | -0.028 | 0.636 |
| facebook | confirmatory | control | wiki | 378 | 933 | 262 | -0.064 | 0.205 | 0.569 | 1.000 | 0.649 | 1.000 | -0.042 | 0.535 |
| leonardo_dicaprio | confirmatory | control | wiki_rule | 378 | 31 | 21 | -0.098 | 0.078 | 0.981 | 1.000 | 0.985 | 1.000 | -0.012 | 0.970 |

### Not testable

| topic | set | kind | source | n_contests | n_captions | n_contests_matched | rho |
|---|---|---|---|---|---|---|---|
| chernobyl | confirmatory | news_event | wiki | 23 | 4 | 3 | -0.201 |
| depp_heard | confirmatory | news_event | wiki_rule | 30 | 10 | 4 | 0.322 |
| david_bowie | confirmatory | news_event | wiki_rule | 11 | 1 | 1 | -0.200 |
| muhammad_ali | confirmatory | news_event | wiki_rule | 20 | 0 | 0 | 0.000 |

## Lag profile (mean ρ over testable topics; views k weeks after the window)

| family | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|---|---|---|---|
| control | 0.083 | 0.087 | 0.080 | 0.080 | 0.082 | 0.077 | 0.066 | 0.063 | 0.057 |
| topical confirmatory | 0.230 | 0.266 | 0.290 | 0.315 | 0.314 | 0.274 | 0.243 | 0.202 | 0.162 |
| topical exploratory | 0.128 | 0.195 | 0.272 | 0.342 | 0.380 | 0.323 | 0.276 | 0.222 | 0.149 |

## Mismatch placebo

| set | topics | matched_mean_rho | mismatched_mean_rho | derangement_q95 | p_derangement | reps |
|---|---|---|---|---|---|---|
| confirmatory topical | 48 | 0.314 | -0.008 | 0.038 | 0.001 | 999 |

All mismatched pairs (testable share topics × other topics' views): n = 9504, median ρ = -0.002, 95th percentile = 0.314.

## Event study around attention peaks

| family | topics | peaks_used | mean_diff | n_positive | null_mean | null_q95 | p_random_peaks | reps |
|---|---|---|---|---|---|---|---|---|
| topical confirmatory | 48 | 140 | 1.302 | 85 | 0.024 | 0.454 | 0.001 | 999 |
| topical exploratory | 20 | 53 | -0.052 | 25 | -0.027 | 0.430 | 0.547 | 999 |
| control | 28 | 81 | -0.192 | 36 | -0.017 | 1.056 | 0.650 | 999 |

Per-peak rows: `event_peaks.csv`; event-time curve: `event_curve.csv`.

## Free vs image

ρ with and without the image-pair contests (topics with ≥ 1 image pair in range, testable):

| topic | rho_all | rho_free | p_shift_all | p_shift_free | family | n_image_contests |
|---|---|---|---|---|---|---|
| amazon | 0.185 | 0.187 | 0.036 | 0.047 | control | 4 |
| anti_vax | -0.013 | -0.012 | 0.559 | 0.556 | topical confirmatory | 1 |
| barbenheimer | 0.564 | 0.479 | 0.153 | 0.177 | topical confirmatory | 2 |
| border_wall | -0.099 | -0.076 | 0.764 | 0.723 | topical confirmatory | 6 |
| british_royals | 0.231 | 0.240 | 0.004 | 0.004 | topical confirmatory | 1 |
| climate | 0.051 | 0.053 | 0.176 | 0.166 | topical confirmatory | 15 |
| coffee_chains | 0.034 | 0.013 | 0.247 | 0.377 | control | 4 |
| covid | 0.703 | 0.719 | 0.055 | 0.052 | topical confirmatory | 3 |
| covid_vaccine | 0.688 | 0.678 | 0.006 | 0.004 | topical confirmatory | 2 |
| dating_apps | 0.050 | 0.077 | 0.324 | 0.207 | control | 11 |
| dc_films | 0.042 | 0.038 | 0.176 | 0.190 | control | 3 |
| elton_john | 0.110 | 0.132 | 0.082 | 0.037 | control | 5 |
| facebook | -0.064 | -0.065 | 0.569 | 0.563 | control | 3 |
| fake_news_media | 0.219 | 0.213 | 0.166 | 0.164 | topical confirmatory | 4 |
| food_fads | 0.131 | 0.114 | 0.009 | 0.003 | control | 23 |
| fyre | 0.149 |  | 0.145 |  | topical confirmatory | 1 |
| game_of_thrones | 0.162 | 0.171 | 0.097 | 0.064 | control | 16 |
| godzilla_vs_kong | 0.094 | 0.071 | 0.014 | 0.053 | control | 4 |
| guns | 0.136 | 0.143 | 0.012 | 0.010 | topical confirmatory | 4 |
| handmaids_tale | 0.076 |  | 0.065 |  | control | 1 |
| health_care_repeal | 0.446 | 0.438 | 0.007 | 0.005 | topical exploratory | 2 |
| inflation | 0.271 | 0.274 | 0.151 | 0.151 | topical confirmatory | 5 |
| isis_syria | 0.319 | 0.322 | 0.076 | 0.068 | topical confirmatory | 1 |
| it_2017 | -0.024 |  | 0.745 |  | control | 3 |
| kondo | 0.520 | 0.449 | 0.082 | 0.112 | topical confirmatory | 1 |
| lady_gaga | 0.075 | 0.062 | 0.102 | 0.137 | control | 1 |
| leonardo_dicaprio | -0.098 | -0.103 | 0.981 | 0.986 | control | 1 |
| lionel_messi | 0.122 |  | 0.008 |  | control | 1 |
| marvel_mcu | 0.106 | 0.111 | 0.033 | 0.033 | control | 2 |
| metoo | 0.417 | 0.443 | 0.052 | 0.028 | topical confirmatory | 6 |
| millennials | 0.114 | 0.119 | 0.110 | 0.110 | control | 5 |
| mueller_russia | 0.297 | 0.288 | 0.016 | 0.018 | topical confirmatory | 5 |
| musk_twitter | 0.339 | 0.363 | 0.001 | 0.001 | topical confirmatory | 1 |
| north_korea | 0.218 | 0.219 | 0.002 | 0.002 | topical confirmatory | 2 |
| olympics | 0.483 | 0.482 | 0.058 | 0.037 | topical confirmatory | 1 |
| ozempic | 0.222 | 0.251 | 0.151 | 0.144 | topical exploratory | 2 |
| polar_vortex | 0.255 |  | 0.093 |  | topical confirmatory | 1 |
| pruitt_epa | 0.323 | 0.306 | 0.011 | 0.012 | topical exploratory | 1 |
| qanon | 0.236 | 0.249 | 0.026 | 0.022 | topical confirmatory | 1 |
| queens_gambit | 0.170 |  | 0.014 |  | control | 1 |
| remote_work | 0.323 | 0.372 | 0.039 | 0.039 | topical exploratory | 6 |
| rideshare | 0.175 | 0.164 | 0.004 | 0.004 | control | 8 |
| space_force | 0.314 | 0.307 | 0.028 | 0.009 | topical exploratory | 2 |
| star_wars | 0.146 | 0.142 | 0.005 | 0.006 | control | 2 |
| stranger_things | 0.052 | 0.051 | 0.185 | 0.188 | control | 1 |
| streaming | 0.105 | 0.123 | 0.064 | 0.064 | control | 6 |
| supreme_court | 0.081 | 0.070 | 0.226 | 0.291 | topical confirmatory | 2 |
| tiktok_social | 0.015 | 0.013 | 0.490 | 0.505 | control | 3 |
| trump | 0.574 | 0.588 | 0.003 | 0.002 | topical confirmatory | 7 |
| trump_taxes | -0.064 | -0.048 | 0.834 | 0.758 | topical confirmatory | 2 |
| us_elections | 0.278 | 0.254 | 0.003 | 0.012 | topical confirmatory | 3 |
| walking_dead | -0.052 |  | 0.845 |  | control | 1 |
| westworld | 0.141 | 0.128 | 0.080 | 0.136 | control | 1 |
| world_cup | 0.480 |  | 0.032 |  | topical confirmatory | 1 |

Attention percentile of the image-pair contests among the topic's contests (0.5 = typical week):

| family | pairs | mean_percentile | share_above_median |
|---|---|---|---|
| control | 110 | 0.541 | 0.582 |
| topical confirmatory | 78 | 0.537 | 0.577 |
| topical exploratory | 13 | 0.481 | 0.538 |

(201 image pairs in range; rows in `image_pairs_attention.csv`.)

## Articles

185 lexicon titles: 66 rows from W2, 119 fetched. Not obtained (or partially): stimulus/Economic_Impact_Payment (failed), inflation/2022–2023_United_States_egg_shortage (failed). Topics without any views: none.

<!-- reading: written by hand after the run; kept when the tables above are regenerated -->

## Reading

- **Do captions follow the news? Yes, as a family; not reliably topic by topic.**
  - Over the 48 testable confirmatory topical topics, contests whose submission window had more Wikipedia attention to a topic have a higher caption share for it: mean Spearman ρ = 0.314, rotation-null 95% quantile 0.062 (p = 0.0026); 45 of 48 topics positive. The pooled p-values here sit near their resolution floor (see Caveats), so the size reading is the mean ρ against the null 95% point, not the p.
  - ρ is computed over each topic's analysis range (active ± 8 weeks; the whole archive for persistent topics and controls) and the rotation runs within that range, not within an epoch. For persistent topics and controls ρ's size therefore includes slow co-trends over the years as well as week-to-week tracking.
  - It survives dropping image-pair contests (0.314, p = 0.0026), the hand-added `wiki` topics (0.325, p = 0.0029) and the hand-map promotions british_royals, musk_twitter, tiger_king (0.311, p = 0.0032).
  - Stronger for dated news events (0.352) than for persistent politics and issues (0.222).
- **The link is specific to the topic's own attention.**
  - Pairing each topic's shares with another topic's views gives mean ρ −0.008; the matched 0.314 is above all 999 derangements (p = 0.001).
  - The lag profile peaks when views are taken the week before or the week of the submission window (0.315 / 0.314) and fades for later weeks (0.162 at +4): the association is strongest with attention in the week before or during the submission window.
  - Around each topic's three largest attention weeks the caption share rises: relative share +1.30 higher in weeks 0..+3 than in weeks −4..−1 (random peaks: 95% point 0.45; p = 0.001). The mean is skewed by a few topics (median per-peak difference +0.36; 61% of peaks positive).
- **Per topic.** After Holm with the primary rotation test no single topic is significant (best musk_twitter 0.064): short ranges give a coarse rotation p and Holm runs over 48 topics. With the secondary IAAFT null plus Holm, 8 confirmatory topics pass (trump, covid, ukraine_war, roe_dobbs, brexit, north_korea, obama, alexandria_ocasio_cortez), but only after the surrogates were raised from 499 to 1,999 post-run, and IAAFT is liberal for trending series (covid: rotation p 0.055 vs IAAFT 0.0005): secondary, not per-topic evidence. Several long-running topics do not track attention at all: border_wall, trump_taxes, anti_vax, climate (ρ ≈ 0.05 or below).
- **Controls.** Pop-culture and brand controls also track their own attention a little (mean ρ 0.082, p = 0.005): film releases and celebrity news are attention events too. Topical topics track attention about 4× more (**post hoc** contrast 0.232, null 95% point 0.071, p = 0.003). Controls show no event-study rise (p = 0.65).
- **Exploratory topics** (burst-found, never in the headline) behave like the confirmatory ones (0.380, p = 0.003); not used as evidence because of how they were selected.
- **Image vs free.** Image-pair contests sit at ordinary attention weeks (mean attention percentile 0.54); removing them changes nothing.
- **Compared with the core chapter** (a pilot on 22 contests: news events mean ρ 0.39, pooled p = 0.014 uncorrected and fragile; no topic after Holm): the whole archive gives a clear family-level association.

## Caveats

- **Association, not causation.** Attention and captions may both respond to the same events; Wikipedia views measure reader attention, not "the news" itself.
- **Recall** ≈ 0.58 (LLM validation): shares use lexicon matches at any date and miss some topical captions. This mostly limits the scope (captions that name a topic explicitly); a miss rate that is constant over a topic's range scales its share and leaves the rank correlation ρ unchanged; only a miss rate that varies with attention would move ρ.
- Rotation p-values are conservative: shifts of 1–3 days are part of the null and barely change weekly means, which floors per-topic p near (a few days)/(range days) and is part of why no topic passes Holm; the pooled p = 0.0026 is 8/3104 for the same reason, i.e. near the resolution floor of the test. Valid as pre-specified, but compare the mean ρ with the null 95% point for size.
- Pop-culture control topics have low LLM-validation precision (film controls 0.00–0.38), so their attention ρ is a rough reference.
- Many contests in range have zero matches, so ρ is driven by contests with matches and ties are frequent.
- The rotation null assumes the attention series is circularly stationary within the range; multi-segment ranges add a few artificial seams.
- `Economic_Impact_Payment` (stimulus) and `2022–2023_United_States_egg_shortage` (inflation) no longer exist on English Wikipedia; these topics use their remaining articles.
- Attention is summed over a topic's articles and redirects, so a very-high-view article (Donald_Trump, Barack_Obama) sets most of the series.
- After a first run the IAAFT surrogates were raised from 499 to 1,999 (resolution: at 499 the p floor made Holm over 48 topics unable to go below 0.096); rotation, pooled, mismatch and event numbers were identical. The confirmatory-minus-controls contrast is post hoc.
- Not testable (too few captions in range): chernobyl, depp_heard, david_bowie, muhammad_ali.
