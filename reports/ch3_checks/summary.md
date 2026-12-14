# Chapter 3 polarization checks

Seed 0; split-vote replicates 200 (robustness 100); null simulations 200 (robustness 100, topical only); by kind 100/100 (on: True); positive control +0.014; min_n 5; runtime 7.4 min.

Differences are group minus plain captions of the same drawing, averaged with equal drawing weights. `full`: observed; `p` = Holm-adjusted Wilcoxon (two-sided, across the five groups within an outcome). `split`/`same_half`: mean and 2.5–97.5 percentiles over replicates, `above` = median drawings > 0 (`above_min`–`above_max` over replicates). `main_by_kind`: Holm across the three topical kinds. `null_model`: null distribution of the mean (`null_planted`: with the planted topical effect); `p` = one-sided share of null means ≥ observed, `p_count` the same for drawings above plain.

## Caption counts

| variant | captions | drawings | plain | topical | free | image | control_free | control_image |
|---|---|---|---|---|---|---|---|---|
| main | 137879 | 22 | 133252 | 3597 | 1649 | 1948 | 520 | 510 |
| no_dominant | 121482 | 19 | 118788 | 1672 | 1426 | 246 | 512 | 510 |
| no_trump | 136915 | 22 | 133252 | 2633 | 967 | 1666 | 520 | 510 |
| strict | 137879 | 22 | 133436 | 3412 | 1572 | 1840 | 523 | 508 |

## Formal tests (full data)

| variant | outcome | group | drawings | mean | median | above | p_sign | p_wilcoxon | p_sign_holm | p_wilcoxon_holm |
|---|---|---|---|---|---|---|---|---|---|---|
| main | z | topical | 22 | 0.0608 | 0.0305 | 11 | 1.0000 | 0.5028 | 1.0000 | 1.0000 |
| main | polar_matched | topical | 22 | 0.0139 | 0.0132 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| main | polar_adjusted | topical | 22 | 0.0140 | 0.0129 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| main | z | free | 22 | 0.0214 | 0.0075 | 11 | 1.0000 | 0.8987 | 1.0000 | 1.0000 |
| main | polar_matched | free | 22 | 0.0143 | 0.0135 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| main | polar_adjusted | free | 22 | 0.0144 | 0.0130 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| main | z | image | 8 | 0.0851 | 0.0302 | 4 | 1.0000 | 0.6406 | 1.0000 | 1.0000 |
| main | polar_matched | image | 8 | 0.0101 | 0.0092 | 8 | 0.0078 | 0.0078 | 0.0156 | 0.0234 |
| main | polar_adjusted | image | 8 | 0.0102 | 0.0091 | 8 | 0.0078 | 0.0078 | 0.0234 | 0.0234 |
| main | z | control_free | 16 | 0.1099 | 0.1316 | 10 | 0.4545 | 0.2114 | 1.0000 | 1.0000 |
| main | polar_matched | control_free | 16 | 0.0048 | 0.0051 | 14 | 0.0042 | 0.0155 | 0.0125 | 0.0310 |
| main | polar_adjusted | control_free | 16 | 0.0045 | 0.0046 | 12 | 0.0768 | 0.0335 | 0.1536 | 0.0671 |
| main | z | control_image | 2 | 0.1760 | 0.1760 | 1 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| main | polar_matched | control_image | 2 | 0.0038 | 0.0038 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| main | polar_adjusted | control_image | 2 | 0.0037 | 0.0037 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| no_dominant | z | topical | 19 | 0.0667 | 0.0628 | 10 | 1.0000 | 0.5153 | 1.0000 | 1.0000 |
| no_dominant | polar_matched | topical | 19 | 0.0153 | 0.0138 | 19 | 3.8e-06 | 3.8e-06 | 1.9e-05 | 1.9e-05 |
| no_dominant | polar_adjusted | topical | 19 | 0.0154 | 0.0135 | 19 | 3.8e-06 | 3.8e-06 | 1.9e-05 | 1.9e-05 |
| no_dominant | z | free | 19 | 0.0630 | 0.0167 | 10 | 1.0000 | 0.5412 | 1.0000 | 1.0000 |
| no_dominant | polar_matched | free | 19 | 0.0153 | 0.0138 | 19 | 3.8e-06 | 3.8e-06 | 1.9e-05 | 1.9e-05 |
| no_dominant | polar_adjusted | free | 19 | 0.0154 | 0.0135 | 19 | 3.8e-06 | 3.8e-06 | 1.9e-05 | 1.9e-05 |
| no_dominant | z | image | 5 | 0.1082 | 0.2297 | 3 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| no_dominant | polar_matched | image | 5 | 0.0135 | 0.0099 | 5 | 0.0625 | 0.0625 | 0.1250 | 0.1250 |
| no_dominant | polar_adjusted | image | 5 | 0.0136 | 0.0112 | 5 | 0.0625 | 0.0625 | 0.1875 | 0.1437 |
| no_dominant | z | control_free | 15 | 0.1416 | 0.1321 | 10 | 0.3018 | 0.0833 | 1.0000 | 0.4163 |
| no_dominant | polar_matched | control_free | 15 | 0.0051 | 0.0064 | 13 | 0.0074 | 0.0215 | 0.0222 | 0.0646 |
| no_dominant | polar_adjusted | control_free | 15 | 0.0047 | 0.0061 | 11 | 0.1185 | 0.0479 | 0.2369 | 0.1437 |
| no_dominant | z | control_image | 2 | 0.1760 | 0.1760 | 1 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| no_dominant | polar_matched | control_image | 2 | 0.0038 | 0.0038 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| no_dominant | polar_adjusted | control_image | 2 | 0.0037 | 0.0037 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| no_trump | z | topical | 22 | -0.0265 | 0.0197 | 11 | 1.0000 | 0.7745 | 1.0000 | 1.0000 |
| no_trump | polar_matched | topical | 22 | 0.0101 | 0.0104 | 21 | 1.1e-05 | 9.5e-07 | 5.5e-05 | 4.8e-06 |
| no_trump | polar_adjusted | topical | 22 | 0.0102 | 0.0103 | 20 | 1.2e-04 | 2.4e-06 | 6.1e-04 | 1.2e-05 |
| no_trump | z | free | 21 | -0.0916 | -0.0041 | 10 | 1.0000 | 0.4319 | 1.0000 | 1.0000 |
| no_trump | polar_matched | free | 21 | 0.0096 | 0.0103 | 20 | 2.1e-05 | 1.3e-05 | 8.4e-05 | 5.3e-05 |
| no_trump | polar_adjusted | free | 21 | 0.0096 | 0.0103 | 19 | 2.2e-04 | 1.8e-05 | 8.9e-04 | 7.2e-05 |
| no_trump | z | image | 8 | 0.1008 | 0.0335 | 4 | 1.0000 | 0.5469 | 1.0000 | 1.0000 |
| no_trump | polar_matched | image | 8 | 0.0099 | 0.0092 | 8 | 0.0078 | 0.0078 | 0.0156 | 0.0234 |
| no_trump | polar_adjusted | image | 8 | 0.0099 | 0.0091 | 8 | 0.0078 | 0.0078 | 0.0234 | 0.0234 |
| no_trump | z | control_free | 16 | 0.1100 | 0.1319 | 10 | 0.4545 | 0.1928 | 1.0000 | 0.9641 |
| no_trump | polar_matched | control_free | 16 | 0.0048 | 0.0051 | 14 | 0.0042 | 0.0155 | 0.0125 | 0.0310 |
| no_trump | polar_adjusted | control_free | 16 | 0.0045 | 0.0046 | 12 | 0.0768 | 0.0335 | 0.1536 | 0.0671 |
| no_trump | z | control_image | 2 | 0.1760 | 0.1760 | 1 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| no_trump | polar_matched | control_image | 2 | 0.0038 | 0.0038 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| no_trump | polar_adjusted | control_image | 2 | 0.0037 | 0.0037 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| strict | z | topical | 22 | 0.0744 | 0.0292 | 12 | 0.8318 | 0.4060 | 1.0000 | 1.0000 |
| strict | polar_matched | topical | 22 | 0.0142 | 0.0128 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| strict | polar_adjusted | topical | 22 | 0.0142 | 0.0126 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| strict | z | free | 22 | 0.0355 | -6.0e-04 | 11 | 1.0000 | 0.7990 | 1.0000 | 1.0000 |
| strict | polar_matched | free | 22 | 0.0146 | 0.0133 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| strict | polar_adjusted | free | 22 | 0.0147 | 0.0128 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 | 2.4e-06 |
| strict | z | image | 8 | 0.1339 | 0.0170 | 4 | 1.0000 | 0.4609 | 1.0000 | 1.0000 |
| strict | polar_matched | image | 8 | 0.0106 | 0.0095 | 8 | 0.0078 | 0.0078 | 0.0156 | 0.0234 |
| strict | polar_adjusted | image | 8 | 0.0106 | 0.0093 | 8 | 0.0078 | 0.0078 | 0.0234 | 0.0234 |
| strict | z | control_free | 16 | 0.1038 | 0.1320 | 10 | 0.4545 | 0.2114 | 1.0000 | 1.0000 |
| strict | polar_matched | control_free | 16 | 0.0050 | 0.0051 | 14 | 0.0042 | 0.0155 | 0.0125 | 0.0310 |
| strict | polar_adjusted | control_free | 16 | 0.0047 | 0.0046 | 12 | 0.0768 | 0.0335 | 0.1536 | 0.0671 |
| strict | z | control_image | 2 | 0.1764 | 0.1764 | 1 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| strict | polar_matched | control_image | 2 | 0.0038 | 0.0038 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| strict | polar_adjusted | control_image | 2 | 0.0037 | 0.0037 | 2 | 0.5000 | 0.5000 | 0.5000 | 0.5000 |
| main_by_kind | z | news_event | 20 | -0.0023 | -0.0232 | 9 | 0.8238 | 0.9273 | 1.0000 | 1.0000 |
| main_by_kind | polar_matched | news_event | 20 | 0.0124 | 0.0141 | 18 | 4.0e-04 | 4.8e-05 | 8.0e-04 | 9.5e-05 |
| main_by_kind | polar_adjusted | news_event | 20 | 0.0124 | 0.0145 | 18 | 4.0e-04 | 1.0e-04 | 8.0e-04 | 2.1e-04 |
| main_by_kind | z | persistent_politics | 22 | 0.0562 | 0.0037 | 11 | 1.0000 | 0.7024 | 1.0000 | 1.0000 |
| main_by_kind | polar_matched | persistent_politics | 22 | 0.0177 | 0.0152 | 22 | 4.8e-07 | 4.8e-07 | 1.4e-06 | 1.4e-06 |
| main_by_kind | polar_adjusted | persistent_politics | 22 | 0.0177 | 0.0154 | 22 | 4.8e-07 | 4.8e-07 | 1.4e-06 | 1.4e-06 |
| main_by_kind | z | persistent_issue | 16 | -0.1813 | -0.1264 | 6 | 0.4545 | 0.1591 | 1.0000 | 0.4772 |
| main_by_kind | polar_matched | persistent_issue | 16 | 0.0052 | 0.0047 | 13 | 0.0213 | 0.0250 | 0.0213 | 0.0250 |
| main_by_kind | polar_adjusted | persistent_issue | 16 | 0.0050 | 0.0047 | 11 | 0.2101 | 0.0577 | 0.2101 | 0.0577 |

## Topical captions: all checks

| variant | check | outcome | group | drawings | mean | low | high | above | p | above_min | above_max | p_count |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | full | polar_adjusted | topical | 22.0000 | 0.0140 | 0.0108 | 0.0172 | 22.0000 | 2.4e-06 |  |  |  |
| main | null_model | polar_adjusted | topical | 22.0000 | 8.2e-05 | -0.0011 | 0.0013 | 11.0000 | 0.0050 |  |  | 0.0050 |
| main | null_planted | polar_adjusted | topical | 22.0000 | 0.0139 | 0.0126 | 0.0151 | 22.0000 | 0.4378 |  |  | 0.9900 |
| main | same_half | polar_adjusted | topical | 22.0000 | 0.0139 | 0.0127 | 0.0149 | 22.0000 |  | 20.0000 | 22.0000 |  |
| main | split | polar_adjusted | topical | 22.0000 | 0.0137 | 0.0119 | 0.0155 | 21.0000 |  | 18.0000 | 22.0000 |  |
| no_dominant | full | polar_adjusted | topical | 19.0000 | 0.0154 | 0.0121 | 0.0186 | 19.0000 | 1.9e-05 |  |  |  |
| no_dominant | null_model | polar_adjusted | topical | 19.0000 | 2.5e-06 | -0.0014 | 0.0012 | 9.0000 | 0.0099 |  |  | 0.0099 |
| no_dominant | same_half | polar_adjusted | topical | 19.0000 | 0.0153 | 0.0139 | 0.0166 | 19.0000 |  | 18.0000 | 19.0000 |  |
| no_dominant | split | polar_adjusted | topical | 19.0000 | 0.0153 | 0.0133 | 0.0173 | 18.0000 |  | 17.0000 | 19.0000 |  |
| no_trump | full | polar_adjusted | topical | 22.0000 | 0.0102 | 0.0072 | 0.0131 | 20.0000 | 1.2e-05 |  |  |  |
| no_trump | null_model | polar_adjusted | topical | 22.0000 | -2.7e-05 | -0.0014 | 0.0015 | 12.0000 | 0.0099 |  |  | 0.0099 |
| no_trump | same_half | polar_adjusted | topical | 22.0000 | 0.0102 | 0.0088 | 0.0118 | 20.0000 |  | 18.0000 | 22.0000 |  |
| no_trump | split | polar_adjusted | topical | 22.0000 | 0.0107 | 0.0082 | 0.0128 | 19.0000 |  | 16.0000 | 22.0000 |  |
| strict | full | polar_adjusted | topical | 22.0000 | 0.0142 | 0.0110 | 0.0175 | 22.0000 | 2.4e-06 |  |  |  |
| strict | null_model | polar_adjusted | topical | 22.0000 | 4.4e-05 | -8.8e-04 | 0.0011 | 11.0000 | 0.0099 |  |  | 0.0099 |
| strict | same_half | polar_adjusted | topical | 22.0000 | 0.0143 | 0.0133 | 0.0152 | 22.0000 |  | 21.0000 | 22.0000 |  |
| strict | split | polar_adjusted | topical | 22.0000 | 0.0138 | 0.0120 | 0.0156 | 21.0000 |  | 18.0000 | 22.0000 |  |
| main | full | polar_matched | topical | 22.0000 | 0.0139 | 0.0107 | 0.0171 | 22.0000 | 2.4e-06 |  |  |  |
| main | null_model | polar_matched | topical | 22.0000 | 2.8e-05 | -0.0011 | 0.0013 | 11.0000 | 0.0050 |  |  | 0.0050 |
| main | null_planted | polar_matched | topical | 22.0000 | 0.0139 | 0.0125 | 0.0152 | 22.0000 | 0.4826 |  |  | 0.9900 |
| main | same_half | polar_matched | topical | 22.0000 | 0.0139 | 0.0126 | 0.0149 | 22.0000 |  | 20.0000 | 22.0000 |  |
| main | split | polar_matched | topical | 22.0000 | 0.0137 | 0.0120 | 0.0156 | 21.0000 |  | 18.0000 | 22.0000 |  |
| no_dominant | full | polar_matched | topical | 19.0000 | 0.0153 | 0.0121 | 0.0186 | 19.0000 | 1.9e-05 |  |  |  |
| no_dominant | null_model | polar_matched | topical | 19.0000 | -6.3e-05 | -0.0015 | 0.0011 | 9.0000 | 0.0099 |  |  | 0.0099 |
| no_dominant | same_half | polar_matched | topical | 19.0000 | 0.0153 | 0.0138 | 0.0166 | 19.0000 |  | 17.0000 | 19.0000 |  |
| no_dominant | split | polar_matched | topical | 19.0000 | 0.0153 | 0.0134 | 0.0172 | 18.0000 |  | 17.0000 | 19.0000 |  |
| no_trump | full | polar_matched | topical | 22.0000 | 0.0101 | 0.0073 | 0.0130 | 21.0000 | 4.8e-06 |  |  |  |
| no_trump | null_model | polar_matched | topical | 22.0000 | -3.1e-05 | -0.0016 | 0.0014 | 12.0000 | 0.0099 |  |  | 0.0099 |
| no_trump | same_half | polar_matched | topical | 22.0000 | 0.0102 | 0.0089 | 0.0118 | 21.0000 |  | 18.0000 | 22.0000 |  |
| no_trump | split | polar_matched | topical | 22.0000 | 0.0107 | 0.0082 | 0.0128 | 19.0000 |  | 16.0000 | 22.0000 |  |
| strict | full | polar_matched | topical | 22.0000 | 0.0142 | 0.0109 | 0.0175 | 22.0000 | 2.4e-06 |  |  |  |
| strict | null_model | polar_matched | topical | 22.0000 | -8.0e-06 | -9.6e-04 | 9.5e-04 | 11.0000 | 0.0099 |  |  | 0.0099 |
| strict | same_half | polar_matched | topical | 22.0000 | 0.0143 | 0.0132 | 0.0152 | 22.0000 |  | 21.0000 | 22.0000 |  |
| strict | split | polar_matched | topical | 22.0000 | 0.0138 | 0.0121 | 0.0157 | 21.0000 |  | 18.0000 | 22.0000 |  |

## All groups, main variant

| variant | check | outcome | group | drawings | mean | low | high | above | p | above_min | above_max | p_count |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | full | z | topical | 22.0000 | 0.0608 | -0.0803 | 0.2019 | 11.0000 | 1.0000 |  |  |  |
| main | full | polar_matched | topical | 22.0000 | 0.0139 | 0.0107 | 0.0171 | 22.0000 | 2.4e-06 |  |  |  |
| main | full | polar_adjusted | topical | 22.0000 | 0.0140 | 0.0108 | 0.0172 | 22.0000 | 2.4e-06 |  |  |  |
| main | full | z | free | 22.0000 | 0.0214 | -0.1285 | 0.1712 | 11.0000 | 1.0000 |  |  |  |
| main | full | polar_matched | free | 22.0000 | 0.0143 | 0.0113 | 0.0174 | 22.0000 | 2.4e-06 |  |  |  |
| main | full | polar_adjusted | free | 22.0000 | 0.0144 | 0.0113 | 0.0175 | 22.0000 | 2.4e-06 |  |  |  |
| main | full | z | image | 8.0000 | 0.0851 | -0.2558 | 0.4259 | 4.0000 | 1.0000 |  |  |  |
| main | full | polar_matched | image | 8.0000 | 0.0101 | 0.0047 | 0.0156 | 8.0000 | 0.0234 |  |  |  |
| main | full | polar_adjusted | image | 8.0000 | 0.0102 | 0.0048 | 0.0155 | 8.0000 | 0.0234 |  |  |  |
| main | full | z | control_free | 16.0000 | 0.1099 | -0.0508 | 0.2705 | 10.0000 | 1.0000 |  |  |  |
| main | full | polar_matched | control_free | 16.0000 | 0.0048 | -1.4e-04 | 0.0098 | 14.0000 | 0.0310 |  |  |  |
| main | full | polar_adjusted | control_free | 16.0000 | 0.0045 | -4.8e-04 | 0.0096 | 12.0000 | 0.0671 |  |  |  |
| main | full | z | control_image | 2.0000 | 0.1760 | -4.6389 | 4.9910 | 1.0000 | 1.0000 |  |  |  |
| main | full | polar_matched | control_image | 2.0000 | 0.0038 | -0.0308 | 0.0385 | 2.0000 | 0.5000 |  |  |  |
| main | full | polar_adjusted | control_image | 2.0000 | 0.0037 | -0.0267 | 0.0341 | 2.0000 | 0.5000 |  |  |  |
| main | split | polar_matched | topical | 22.0000 | 0.0137 | 0.0120 | 0.0156 | 21.0000 |  | 18.0000 | 22.0000 |  |
| main | split | polar_matched | free | 22.0000 | 0.0147 | 0.0124 | 0.0167 | 21.0000 |  | 18.0000 | 22.0000 |  |
| main | split | polar_matched | image | 8.0000 | 0.0087 | 0.0047 | 0.0121 | 7.0000 |  | 4.0000 | 8.0000 |  |
| main | split | polar_matched | control_free | 16.0000 | 0.0027 | -0.0016 | 0.0078 | 10.0000 |  | 5.0000 | 14.0000 |  |
| main | split | polar_matched | control_image | 2.0000 | 0.0013 | -0.0020 | 0.0044 | 1.0000 |  | 0.0000 | 2.0000 |  |
| main | split | polar_adjusted | topical | 22.0000 | 0.0137 | 0.0119 | 0.0155 | 21.0000 |  | 18.0000 | 22.0000 |  |
| main | split | polar_adjusted | free | 22.0000 | 0.0147 | 0.0124 | 0.0167 | 21.0000 |  | 18.0000 | 22.0000 |  |
| main | split | polar_adjusted | image | 8.0000 | 0.0087 | 0.0048 | 0.0119 | 7.0000 |  | 4.0000 | 8.0000 |  |
| main | split | polar_adjusted | control_free | 16.0000 | 0.0028 | -0.0018 | 0.0078 | 10.0000 |  | 5.0000 | 14.0000 |  |
| main | split | polar_adjusted | control_image | 2.0000 | 0.0014 | -0.0018 | 0.0045 | 1.0000 |  | 0.0000 | 2.0000 |  |
| main | same_half | polar_matched | topical | 22.0000 | 0.0139 | 0.0126 | 0.0149 | 22.0000 |  | 20.0000 | 22.0000 |  |
| main | same_half | polar_matched | free | 22.0000 | 0.0143 | 0.0131 | 0.0155 | 22.0000 |  | 20.0000 | 22.0000 |  |
| main | same_half | polar_matched | image | 8.0000 | 0.0102 | 0.0078 | 0.0124 | 8.0000 |  | 7.0000 | 8.0000 |  |
| main | same_half | polar_matched | control_free | 16.0000 | 0.0044 | 0.0016 | 0.0071 | 11.0000 |  | 7.0000 | 14.0000 |  |
| main | same_half | polar_matched | control_image | 2.0000 | 0.0037 | 0.0014 | 0.0055 | 2.0000 |  | 1.0000 | 2.0000 |  |
| main | same_half | polar_adjusted | topical | 22.0000 | 0.0139 | 0.0127 | 0.0149 | 22.0000 |  | 20.0000 | 22.0000 |  |
| main | same_half | polar_adjusted | free | 22.0000 | 0.0143 | 0.0132 | 0.0155 | 22.0000 |  | 20.0000 | 22.0000 |  |
| main | same_half | polar_adjusted | image | 8.0000 | 0.0101 | 0.0079 | 0.0123 | 8.0000 |  | 7.0000 | 8.0000 |  |
| main | same_half | polar_adjusted | control_free | 16.0000 | 0.0044 | 0.0020 | 0.0072 | 11.0000 |  | 7.0000 | 14.0000 |  |
| main | same_half | polar_adjusted | control_image | 2.0000 | 0.0037 | 0.0015 | 0.0055 | 2.0000 |  | 1.0000 | 2.0000 |  |
| main | null_model | polar_adjusted | control_free | 16.0000 | 6.4e-06 | -0.0030 | 0.0032 | 8.0000 | 0.0050 |  |  | 0.0398 |
| main | null_model | polar_adjusted | control_image | 2.0000 | -1.2e-04 | -0.0022 | 0.0018 | 1.0000 | 0.0050 |  |  | 0.2189 |
| main | null_model | polar_adjusted | free | 22.0000 | 1.1e-04 | -0.0012 | 0.0016 | 11.0000 | 0.0050 |  |  | 0.0050 |
| main | null_model | polar_adjusted | image | 8.0000 | -7.6e-05 | -0.0020 | 0.0024 | 4.0000 | 0.0050 |  |  | 0.0050 |
| main | null_model | polar_adjusted | topical | 22.0000 | 8.2e-05 | -0.0011 | 0.0013 | 11.0000 | 0.0050 |  |  | 0.0050 |
| main | null_model | polar_matched | control_free | 16.0000 | -7.3e-05 | -0.0032 | 0.0030 | 8.0000 | 0.0050 |  |  | 0.0050 |
| main | null_model | polar_matched | control_image | 2.0000 | -2.9e-04 | -0.0024 | 0.0017 | 1.0000 | 0.0050 |  |  | 0.1891 |
| main | null_model | polar_matched | free | 22.0000 | 1.0e-04 | -0.0013 | 0.0017 | 11.0000 | 0.0050 |  |  | 0.0050 |
| main | null_model | polar_matched | image | 8.0000 | -1.4e-04 | -0.0020 | 0.0025 | 4.0000 | 0.0050 |  |  | 0.0050 |
| main | null_model | polar_matched | topical | 22.0000 | 2.8e-05 | -0.0011 | 0.0013 | 11.0000 | 0.0050 |  |  | 0.0050 |
| main | null_model | z | control_free | 16.0000 | 0.1148 | 0.0269 | 0.1874 | 10.0000 | 0.5771 |  |  | 0.8159 |
| main | null_model | z | control_image | 2.0000 | 0.1748 | 0.1251 | 0.2285 | 1.0000 | 0.5124 |  |  | 1.0000 |
| main | null_model | z | free | 22.0000 | 0.0241 | -0.0107 | 0.0561 | 12.0000 | 0.5622 |  |  | 0.8607 |
| main | null_model | z | image | 8.0000 | 0.0861 | 0.0219 | 0.1443 | 4.0000 | 0.5224 |  |  | 0.9701 |
| main | null_model | z | topical | 22.0000 | 0.0635 | 0.0371 | 0.0950 | 12.0000 | 0.5672 |  |  | 0.9254 |
| main | null_planted | polar_adjusted | topical | 22.0000 | 0.0139 | 0.0126 | 0.0151 | 22.0000 | 0.4378 |  |  | 0.9900 |
| main | null_planted | polar_matched | topical | 22.0000 | 0.0139 | 0.0125 | 0.0152 | 22.0000 | 0.4826 |  |  | 0.9900 |
| main | null_planted | z | topical | 22.0000 | 0.0631 | 0.0312 | 0.0898 | 12.0000 | 0.6020 |  |  | 0.9254 |

## By topical kind (main variant)

| variant | check | outcome | group | drawings | mean | low | high | above | p | above_min | above_max | p_count |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main_by_kind | full | z | news_event | 20.0000 | -0.0023 | -0.1567 | 0.1520 | 9.0000 | 1.0000 |  |  |  |
| main_by_kind | full | polar_matched | news_event | 20.0000 | 0.0124 | 0.0081 | 0.0168 | 18.0000 | 9.5e-05 |  |  |  |
| main_by_kind | full | polar_adjusted | news_event | 20.0000 | 0.0124 | 0.0079 | 0.0169 | 18.0000 | 2.1e-04 |  |  |  |
| main_by_kind | full | z | persistent_politics | 22.0000 | 0.0562 | -0.1481 | 0.2606 | 11.0000 | 1.0000 |  |  |  |
| main_by_kind | full | polar_matched | persistent_politics | 22.0000 | 0.0177 | 0.0146 | 0.0208 | 22.0000 | 1.4e-06 |  |  |  |
| main_by_kind | full | polar_adjusted | persistent_politics | 22.0000 | 0.0177 | 0.0145 | 0.0209 | 22.0000 | 1.4e-06 |  |  |  |
| main_by_kind | full | z | persistent_issue | 16.0000 | -0.1813 | -0.3963 | 0.0336 | 6.0000 | 0.4772 |  |  |  |
| main_by_kind | full | polar_matched | persistent_issue | 16.0000 | 0.0052 | 2.2e-04 | 0.0103 | 13.0000 | 0.0250 |  |  |  |
| main_by_kind | full | polar_adjusted | persistent_issue | 16.0000 | 0.0050 | -2.1e-04 | 0.0103 | 11.0000 | 0.0577 |  |  |  |
| main_by_kind | split | polar_matched | news_event | 20.0000 | 0.0129 | 0.0096 | 0.0176 | 17.0000 |  | 14.0000 | 20.0000 |  |
| main_by_kind | split | polar_matched | persistent_issue | 16.0000 | 0.0074 | 0.0036 | 0.0115 | 13.0000 |  | 9.0000 | 15.0000 |  |
| main_by_kind | split | polar_matched | persistent_politics | 22.0000 | 0.0175 | 0.0152 | 0.0199 | 22.0000 |  | 20.0000 | 22.0000 |  |
| main_by_kind | split | polar_adjusted | news_event | 20.0000 | 0.0129 | 0.0096 | 0.0176 | 17.0000 |  | 15.0000 | 20.0000 |  |
| main_by_kind | split | polar_adjusted | persistent_issue | 16.0000 | 0.0072 | 0.0032 | 0.0113 | 12.5000 |  | 9.0000 | 15.0000 |  |
| main_by_kind | split | polar_adjusted | persistent_politics | 22.0000 | 0.0176 | 0.0153 | 0.0199 | 21.0000 |  | 19.0000 | 22.0000 |  |
| main_by_kind | same_half | polar_matched | news_event | 20.0000 | 0.0125 | 0.0101 | 0.0145 | 18.0000 |  | 15.0000 | 19.0000 |  |
| main_by_kind | same_half | polar_matched | persistent_issue | 16.0000 | 0.0053 | 0.0027 | 0.0079 | 12.0000 |  | 9.0000 | 15.0000 |  |
| main_by_kind | same_half | polar_matched | persistent_politics | 22.0000 | 0.0175 | 0.0161 | 0.0188 | 22.0000 |  | 21.0000 | 22.0000 |  |
| main_by_kind | same_half | polar_adjusted | news_event | 20.0000 | 0.0125 | 0.0101 | 0.0145 | 18.0000 |  | 16.0000 | 19.0000 |  |
| main_by_kind | same_half | polar_adjusted | persistent_issue | 16.0000 | 0.0050 | 0.0025 | 0.0074 | 12.0000 |  | 9.0000 | 13.0000 |  |
| main_by_kind | same_half | polar_adjusted | persistent_politics | 22.0000 | 0.0176 | 0.0163 | 0.0189 | 22.0000 |  | 21.0000 | 22.0000 |  |
| main_by_kind | null_model | polar_adjusted | news_event | 20.0000 | 1.5e-04 | -0.0022 | 0.0024 | 10.0000 | 0.0099 |  |  | 0.0099 |
| main_by_kind | null_model | polar_adjusted | persistent_issue | 16.0000 | 2.4e-04 | -0.0022 | 0.0025 | 8.0000 | 0.0099 |  |  | 0.1881 |
| main_by_kind | null_model | polar_adjusted | persistent_politics | 22.0000 | -1.9e-05 | -0.0014 | 0.0015 | 11.0000 | 0.0099 |  |  | 0.0099 |
| main_by_kind | null_model | polar_matched | news_event | 20.0000 | 1.2e-04 | -0.0022 | 0.0024 | 10.0000 | 0.0099 |  |  | 0.0099 |
| main_by_kind | null_model | polar_matched | persistent_issue | 16.0000 | 5.0e-04 | -0.0024 | 0.0029 | 8.5000 | 0.0099 |  |  | 0.0099 |
| main_by_kind | null_model | polar_matched | persistent_politics | 22.0000 | -9.5e-05 | -0.0016 | 0.0015 | 11.0000 | 0.0099 |  |  | 0.0099 |
| main_by_kind | null_model | z | news_event | 20.0000 | 0.0088 | -0.0471 | 0.0910 | 10.0000 | 0.5743 |  |  | 0.9109 |
| main_by_kind | null_model | z | persistent_issue | 16.0000 | -0.1485 | -0.2176 | -0.0947 | 6.0000 | 0.8713 |  |  | 0.6931 |
| main_by_kind | null_model | z | persistent_politics | 22.0000 | 0.0543 | 0.0185 | 0.0936 | 11.0000 | 0.4356 |  |  | 0.7921 |
