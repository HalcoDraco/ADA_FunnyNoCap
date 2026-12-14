# Chapter 3, RQ6: do caption references follow Wikipedia attention?

Seed 0; pageview cache 2018-10-01 to 2019-04-30 (212 days, 19 topic series); 22 submission windows 2018-10-08 to 2019-04-14; rotation null = all 211 circular shifts (p floor 1/212); IAAFT 1999 surrogates; testable = at least 20 captions in at least 3 of the contests used; calibration 200 synthetic pairs per series type; downloads 0; runtime 3.1 min.

rho: Spearman between caption share per contest and mean daily views in its submission window. `free` drops the contests where the topic is image-triggered (primary); `all` keeps them. All p-values are one-sided (rho > 0). `p_shift`: rotation test (primary); `p_iaaft`: IAAFT surrogates (secondary; trust it only when `high_runs_iaaft` is close to `high_runs`, the number of attention episodes); `p_naive`: textbook Spearman test, which ignores autocorrelation. Holm within topical topics and within controls, per scope. `shift_q95`: rho needed for p_shift <= 0.05. `lag_k`: rho with views k weeks after the window. `mismatch_ge_obs`: share of other topics' view series that give at least the same rho with this topic's shares.

## Calibration (false-positive rate at alpha = 0.05, independent synthetic series)

`rotation_far_only` drops shifts under 8 weeks (the initially proposed design): it is anti-conservative and is not used.

| series | reps | naive | rotation_far_only | rotation | iaaft |
|---|---|---|---|---|---|
| smooth | 200 | 0.165 | 0.240 | 0.060 | 0.080 |
| spike | 200 | 0.145 | 0.255 | 0.040 | 0.035 |

## Testable topics, image-triggered contests excluded (`free`)

| topic | kind | contests | captions | nonzero | rho | p_naive | p_shift | p_shift_holm | shift_q95 | p_iaaft | p_iaaft_holm | high_runs | high_runs_iaaft | lag_-1 | lag_+0 | lag_+1 | lag_+2 | mismatch_median | mismatch_ge_obs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| shutdown | news_event | 22 | 69 | 5 | 0.738 | 0.000 | 0.075 | 0.604 | 0.748 | 0.001 | 0.005 | 2.000 | 5.000 | 0.573 | 0.738 | 0.749 | 0.748 | 0.062 | 0.000 |
| border_wall | news_event | 21 | 132 | 14 | 0.492 | 0.012 | 0.038 | 0.377 | 0.445 | 0.013 | 0.113 | 7.000 | 6.000 | 0.521 | 0.492 | 0.291 | 0.372 | 0.080 | 0.000 |
| us_elections | news_event | 21 | 138 | 19 | -0.296 | 0.903 | 0.811 | 1.000 | 0.389 | 0.827 | 1.000 | 3.000 | 6.000 | -0.321 | -0.296 | -0.211 | 0.078 | -0.009 | 0.778 |
| kondo | news_event | 22 | 48 | 6 | 0.664 | 0.000 | 0.090 | 0.627 | 0.742 | 0.051 | 0.404 | 3.000 | 3.000 | 0.742 | 0.664 | 0.553 | 0.553 | 0.286 | 0.167 |
| brexit | news_event | 22 | 27 | 9 | 0.355 | 0.052 | 0.038 | 0.377 | 0.332 | 0.054 | 0.404 | 9.000 | 10.000 | 0.132 | 0.355 | 0.169 | -0.007 | 0.105 | 0.056 |
| trump | persistent_politics | 21 | 696 | 21 | 0.313 | 0.084 | 0.175 | 1.000 | 0.457 | 0.207 | 1.000 | 18.000 | 19.000 | 0.269 | 0.313 | 0.453 | 0.535 | -0.075 | 0.056 |
| mueller_russia | persistent_politics | 21 | 84 | 20 | -0.130 | 0.713 | 0.736 | 1.000 | 0.307 | 0.723 | 1.000 | 11.000 | 12.000 | 0.156 | -0.130 | 0.000 | 0.609 | -0.047 | 0.667 |
| fake_news_media | persistent_politics | 21 | 141 | 16 | -0.072 | 0.622 | 0.675 | 1.000 | 0.258 | 0.652 | 1.000 | 20.000 | 21.000 | -0.125 | -0.072 | 0.292 | 0.013 | 0.003 | 0.722 |
| climate | persistent_issue | 20 | 306 | 19 | 0.065 | 0.393 | 0.425 | 1.000 | 0.363 | 0.397 | 1.000 | 14.000 | 17.000 | 0.014 | 0.065 | 0.298 | 0.060 | 0.066 | 0.500 |
| metoo | persistent_issue | 21 | 91 | 15 | 0.093 | 0.344 | 0.297 | 1.000 | 0.319 | 0.324 | 1.000 | 5.000 | 6.000 | -0.027 | 0.093 | 0.110 | -0.026 | -0.022 | 0.278 |
| dating_apps | brand | 21 | 269 | 15 | -0.129 | 0.711 | 0.750 | 0.750 | 0.374 | 0.730 | 0.730 | 21.000 | 18.000 | -0.017 | -0.129 | 0.114 | -0.028 | -0.164 | 0.389 |
| amazon | brand | 21 | 251 | 18 | 0.506 | 0.010 | 0.014 | 0.028 | 0.413 | 0.011 | 0.021 | 16.000 | 15.000 | 0.382 | 0.506 | 0.427 | 0.325 | 0.182 | 0.056 |

## Effect of the image-trigger exclusion (all topics with an article)

| topic | rho_all | rho_free | p_shift_all | p_shift_free | testable_all | testable_free |
|---|---|---|---|---|---|---|
| shutdown | 0.738 | 0.738 | 0.075 | 0.075 | True | True |
| border_wall | 0.440 | 0.492 | 0.014 | 0.038 | True | True |
| us_elections | -0.182 | -0.296 | 0.731 | 0.811 | True | True |
| kavanaugh | 0.416 | 0.302 | 0.108 | 0.175 | True | False |
| amazon_hq2 | -0.054 | -0.054 | 0.646 | 0.646 | False | False |
| kondo | 0.664 | 0.664 | 0.090 | 0.090 | True | True |
| fyre | 0.419 | 0.369 | 0.047 | 0.038 | False | False |
| polar_vortex | 0.343 | 0.332 | 0.132 | 0.071 | False | False |
| brexit | 0.355 | 0.355 | 0.038 | 0.038 | True | True |
| banksy | 0.317 | 0.210 | 0.080 | 0.142 | True | False |
| anti_vax | 0.421 | 0.339 | 0.047 | 0.066 | True | False |
| trump | 0.345 | 0.313 | 0.142 | 0.175 | True | True |
| mueller_russia | -0.078 | -0.130 | 0.646 | 0.736 | True | True |
| fake_news_media | -0.119 | -0.072 | 0.755 | 0.675 | True | True |
| climate | 0.126 | 0.065 | 0.354 | 0.425 | True | True |
| metoo | 0.213 | 0.093 | 0.127 | 0.297 | True | True |
| game_of_thrones | -0.247 | -0.114 | 0.712 | 0.646 | False | False |
| dating_apps | -0.076 | -0.129 | 0.651 | 0.750 | True | True |
| amazon | 0.371 | 0.506 | 0.047 | 0.014 | True | True |

## Pooled rotation test (mean rho, one common shift for all members)

| scope | family | members | topics | mean_rho | null_q95 | p_shift |
|---|---|---|---|---|---|---|
| free | news events | shutdown, border_wall, us_elections, kondo, brexit | 5 | 0.391 | 0.356 | 0.014 |
| free | all topical | shutdown, border_wall, us_elections, kondo, brexit, trump, mueller_russia, fake_news_media, climate, metoo | 10 | 0.222 | 0.263 | 0.104 |
| free | controls | dating_apps, amazon | 2 | 0.189 | 0.241 | 0.123 |
| all | news events | shutdown, border_wall, us_elections, kavanaugh, kondo, brexit, banksy, anti_vax | 8 | 0.396 | 0.348 | 0.014 |
| all | all topical | shutdown, border_wall, us_elections, kavanaugh, kondo, brexit, banksy, anti_vax, trump, mueller_russia, fake_news_media, climate, metoo | 13 | 0.281 | 0.281 | 0.057 |
| all | controls | dating_apps, amazon | 2 | 0.148 | 0.232 | 0.212 |

## Mismatch placebo (shares of one topic vs views of every other topic, `free`)

All pairs: n = 342, median rho = 0.038, 90th percentile = 0.311, 95th percentile = 0.421, max = 0.759. Top mismatched pairs:

| share_topic | views_topic | rho |
|---|---|---|
| kondo | fyre | 0.759 |
| shutdown | border_wall | 0.734 |
| kondo | polar_vortex | 0.723 |
| kondo | shutdown | 0.680 |
| shutdown | kondo | 0.608 |
| amazon | trump | 0.576 |
| brexit | us_elections | 0.567 |
| kondo | anti_vax | 0.550 |

## Not testable (`free`)

| topic | kind | contests | captions | nonzero | has_views |
|---|---|---|---|---|---|
| kavanaugh | news_event | 21 | 6 | 5 | True |
| amazon_hq2 | news_event | 22 | 7 | 4 | True |
| fyre | news_event | 21 | 1 | 1 | True |
| polar_vortex | news_event | 21 | 9 | 1 | True |
| banksy | news_event | 21 | 13 | 3 | True |
| anti_vax | news_event | 21 | 4 | 2 | True |
| trump_taxes | persistent_politics | 21 | 6 | 6 | False |
| game_of_thrones | pop_culture | 21 | 12 | 6 | True |
