# Chapter 3 placebo check: current events or any specific reference?

Seed 0; split-vote replicates 200; null simulations 200 (plus 200 each with a planted +0.014 effect in canon and in auto); min_n 5; runtime 12.5 min. Rules: `data/lexicon/placebo_names_v1.json` (version v1, frozen on 2026-12-12; 20 canon entries, 1184 auto tokens).

**Rule.** Placebo captions are plain captions (no topic-lexicon tag) naming a canon entry or an auto token; set aside: 'contemporary' (news/politics names 2016-2019 absent from the lexicon, case-sensitive) and named captions matching project_analysis.NEAR. plain' = plain minus named and contemporary captions. Image-triggered: name in the drawing description, or >= min_count captions in the drawing and share >= min_ratio x its mean share elsewhere.

**Interpretation grid (fixed before the first run).** On polar_matched, with t intervals over drawings: T = topical gap vs plain', P = placebo gap vs plain', D = per-drawing T - P. 'current events' if D > 0 and (P covers 0 or P <= T/3); 'partial' if D > 0 and P > 0; 'specific reference' if P > 0, D covers 0 and P >= 2T/3 ('placebo larger' if D < 0); otherwise 'inconclusive'. Canon governs; auto, free-only, polar_adjusted, split votes, null and length checks are reported as robustness.

Differences are group minus plain' captions of the same drawing, equal drawing weights. `p` = Holm-adjusted two-sided Wilcoxon within a family (topic: 5 groups; placebo: 6 groups). Split: replicate mean and 2.5–97.5 percentiles. Null: null distribution of the mean, `p` one-sided.

## Pre-registered reading

| outcome | topical | placebo | reading |
|---|---|---|---|
| polar_matched | topical | canon | current events |
| polar_matched | topical | auto | current events |
| polar_matched | free | canon_free | current events |
| polar_matched | free | auto_free | current events |
| polar_adjusted | topical | canon | current events |
| polar_adjusted | topical | auto | current events |
| polar_adjusted | free | canon_free | current events |
| polar_adjusted | free | auto_free | current events |
| polar_length | topical | canon | current events |
| polar_length | topical | auto | current events |
| polar_length | free | canon_free | current events |
| polar_length | free | auto_free | current events |

## Caption counts

| group | captions |
|---|---|
| plain | 133252 |
| plain_prime | 121219 |
| contemporary | 341 |
| near_named | 357 |
| topical | 3597 |
| free | 1649 |
| image | 1948 |
| control_free | 520 |
| control_image | 510 |
| canon | 4973 |
| canon_free | 803 |
| canon_image | 4170 |
| auto | 9653 |
| auto_free | 3543 |
| auto_image | 6110 |

## Captions per drawing (plain' and groups)

| official | plain_prime | topical | free | image | control_free | control_image | canon | canon_free | canon_image | auto | auto_free | auto_image |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 635 | 7111 | 117 | 27 | 90 | 6 | 261 | 127 | 34 | 93 | 207 | 137 | 70 |
| 636 | 2803 | 24 | 24 | 0 | 1 | 0 | 25 | 10 | 15 | 76 | 59 | 17 |
| 637 | 3420 | 104 | 85 | 19 | 4 | 0 | 58 | 32 | 26 | 197 | 133 | 64 |
| 638 | 4777 | 44 | 44 | 0 | 9 | 249 | 36 | 28 | 8 | 293 | 124 | 169 |
| 639 | 3898 | 118 | 118 | 0 | 8 | 0 | 395 | 41 | 354 | 441 | 99 | 342 |
| 640 | 4467 | 91 | 91 | 0 | 9 | 0 | 62 | 34 | 28 | 304 | 170 | 134 |
| 641 | 7346 | 183 | 91 | 92 | 53 | 0 | 699 | 62 | 637 | 1269 | 262 | 1007 |
| 642 | 3242 | 37 | 37 | 0 | 13 | 0 | 25 | 25 | 0 | 187 | 141 | 46 |
| 643 | 4002 | 49 | 49 | 0 | 4 | 0 | 1093 | 83 | 1010 | 1349 | 224 | 1125 |
| 644 | 7067 | 110 | 110 | 0 | 6 | 0 | 192 | 33 | 159 | 308 | 140 | 168 |
| 645 | 5025 | 205 | 205 | 0 | 25 | 0 | 559 | 41 | 518 | 407 | 194 | 213 |
| 647 | 3083 | 948 | 64 | 884 | 6 | 0 | 47 | 17 | 30 | 139 | 94 | 45 |
| 648 | 6847 | 97 | 97 | 0 | 77 | 0 | 47 | 35 | 12 | 416 | 239 | 177 |
| 649 | 7239 | 67 | 67 | 0 | 11 | 0 | 103 | 52 | 51 | 232 | 138 | 94 |
| 650 | 8777 | 35 | 35 | 0 | 42 | 0 | 71 | 26 | 45 | 340 | 185 | 155 |
| 651 | 8735 | 208 | 182 | 26 | 17 | 0 | 686 | 62 | 624 | 812 | 233 | 579 |
| 652 | 4960 | 81 | 62 | 19 | 29 | 0 | 115 | 34 | 81 | 890 | 287 | 603 |
| 653 | 6091 | 317 | 18 | 299 | 1 | 0 | 154 | 24 | 130 | 408 | 101 | 307 |
| 654 | 4240 | 660 | 141 | 519 | 1 | 0 | 111 | 18 | 93 | 258 | 93 | 165 |
| 655 | 6278 | 19 | 19 | 0 | 1 | 0 | 284 | 65 | 219 | 688 | 261 | 427 |
| 657 | 5358 | 51 | 51 | 0 | 26 | 0 | 49 | 29 | 20 | 211 | 126 | 85 |
| 658 | 6453 | 32 | 32 | 0 | 171 | 0 | 35 | 18 | 17 | 221 | 103 | 118 |
| drawings >= 5 | 22 | 22 | 22 | 8 | 16 | 2 | 22 | 22 | 21 | 22 | 22 | 22 |

## Formal tests (full data)

| baseline | family | outcome | group | drawings | mean | low | high | median | above | p_sign | p_wilcoxon | p_wilcoxon_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| plain | topic | z | topical | 22 | 0.0608 | -0.0803 | 0.2019 | 0.0305 | 11 | 1.0000 | 0.5028 | 1.0000 |
| plain | topic | polar_matched | topical | 22 | 0.0139 | 0.0107 | 0.0171 | 0.0132 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain | topic | polar_adjusted | topical | 22 | 0.0140 | 0.0108 | 0.0172 | 0.0129 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain | topic | z | free | 22 | 0.0214 | -0.1285 | 0.1712 | 0.0075 | 11 | 1.0000 | 0.8987 | 1.0000 |
| plain | topic | polar_matched | free | 22 | 0.0143 | 0.0113 | 0.0174 | 0.0135 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain | topic | polar_adjusted | free | 22 | 0.0144 | 0.0113 | 0.0175 | 0.0130 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain | topic | z | image | 8 | 0.0851 | -0.2558 | 0.4259 | 0.0302 | 4 | 1.0000 | 0.6406 | 1.0000 |
| plain | topic | polar_matched | image | 8 | 0.0101 | 0.0047 | 0.0156 | 0.0092 | 8 | 0.0078 | 0.0078 | 0.0234 |
| plain | topic | polar_adjusted | image | 8 | 0.0102 | 0.0048 | 0.0155 | 0.0091 | 8 | 0.0078 | 0.0078 | 0.0234 |
| plain | topic | z | control_free | 16 | 0.1099 | -0.0508 | 0.2705 | 0.1316 | 10 | 0.4545 | 0.2114 | 1.0000 |
| plain | topic | polar_matched | control_free | 16 | 0.0048 | -1.4e-04 | 0.0098 | 0.0051 | 14 | 0.0042 | 0.0155 | 0.0310 |
| plain | topic | polar_adjusted | control_free | 16 | 0.0045 | -4.8e-04 | 0.0096 | 0.0046 | 12 | 0.0768 | 0.0335 | 0.0671 |
| plain | topic | z | control_image | 2 | 0.1760 | -4.6389 | 4.9910 | 0.1760 | 1 | 1.0000 | 1.0000 | 1.0000 |
| plain | topic | polar_matched | control_image | 2 | 0.0038 | -0.0308 | 0.0385 | 0.0038 | 2 | 0.5000 | 0.5000 | 0.5000 |
| plain | topic | polar_adjusted | control_image | 2 | 0.0037 | -0.0267 | 0.0341 | 0.0037 | 2 | 0.5000 | 0.5000 | 0.5000 |
| plain' | topic | z | topical | 22 | 0.0551 | -0.0875 | 0.1978 | 0.0182 | 11 | 1.0000 | 0.5446 | 1.0000 |
| plain' | topic | polar_matched | topical | 22 | 0.0142 | 0.0109 | 0.0174 | 0.0133 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain' | topic | polar_adjusted | topical | 22 | 0.0142 | 0.0110 | 0.0174 | 0.0131 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain' | topic | z | free | 22 | 0.0157 | -0.1354 | 0.1667 | -0.0021 | 11 | 1.0000 | 0.9493 | 1.0000 |
| plain' | topic | polar_matched | free | 22 | 0.0146 | 0.0114 | 0.0177 | 0.0135 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain' | topic | polar_adjusted | free | 22 | 0.0146 | 0.0115 | 0.0177 | 0.0131 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain' | topic | z | image | 8 | 0.0789 | -0.2678 | 0.4256 | 0.0286 | 4 | 1.0000 | 0.6406 | 1.0000 |
| plain' | topic | polar_matched | image | 8 | 0.0105 | 0.0049 | 0.0161 | 0.0093 | 8 | 0.0078 | 0.0078 | 0.0234 |
| plain' | topic | polar_adjusted | image | 8 | 0.0104 | 0.0049 | 0.0158 | 0.0092 | 8 | 0.0078 | 0.0078 | 0.0234 |
| plain' | topic | z | control_free | 16 | 0.1059 | -0.0556 | 0.2673 | 0.1320 | 10 | 0.4545 | 0.1928 | 0.9641 |
| plain' | topic | polar_matched | control_free | 16 | 0.0049 | 1.4e-05 | 0.0098 | 0.0055 | 14 | 0.0042 | 0.0155 | 0.0310 |
| plain' | topic | polar_adjusted | control_free | 16 | 0.0048 | -2.6e-04 | 0.0098 | 0.0049 | 13 | 0.0213 | 0.0250 | 0.0499 |
| plain' | topic | z | control_image | 2 | 0.1797 | -4.7822 | 5.1415 | 0.1797 | 1 | 1.0000 | 1.0000 | 1.0000 |
| plain' | topic | polar_matched | control_image | 2 | 0.0038 | -0.0286 | 0.0361 | 0.0038 | 2 | 0.5000 | 0.5000 | 0.5000 |
| plain' | topic | polar_adjusted | control_image | 2 | 0.0038 | -0.0266 | 0.0342 | 0.0038 | 2 | 0.5000 | 0.5000 | 0.5000 |
| plain' | placebo | z | canon | 22 | -0.1348 | -0.2209 | -0.0487 | -0.1125 | 4 | 0.0043 | 0.0029 | 0.0114 |
| plain' | placebo | polar_matched | canon | 22 | 0.0024 | 5.7e-04 | 0.0042 | 0.0026 | 18 | 0.0043 | 0.0066 | 0.0199 |
| plain' | placebo | polar_adjusted | canon | 22 | 0.0023 | 5.3e-04 | 0.0041 | 0.0028 | 18 | 0.0043 | 0.0059 | 0.0178 |
| plain' | placebo | z | canon_free | 22 | -0.3577 | -0.4457 | -0.2698 | -0.3577 | 1 | 1.1e-05 | 9.5e-07 | 5.7e-06 |
| plain' | placebo | polar_matched | canon_free | 22 | 0.0032 | 0.0011 | 0.0052 | 0.0020 | 18 | 0.0043 | 0.0013 | 0.0050 |
| plain' | placebo | polar_adjusted | canon_free | 22 | 0.0033 | 0.0013 | 0.0052 | 0.0026 | 18 | 0.0043 | 6.9e-04 | 0.0028 |
| plain' | placebo | z | canon_image | 21 | -0.0068 | -0.1486 | 0.1349 | -0.0296 | 8 | 0.3833 | 0.4948 | 0.4948 |
| plain' | placebo | polar_matched | canon_image | 21 | 0.0012 | -0.0017 | 0.0041 | 0.0019 | 15 | 0.0784 | 0.0822 | 0.0822 |
| plain' | placebo | polar_adjusted | canon_image | 21 | 9.5e-04 | -0.0021 | 0.0040 | 0.0017 | 15 | 0.0784 | 0.1281 | 0.1281 |
| plain' | placebo | z | auto | 22 | -0.0549 | -0.1169 | 0.0072 | -0.0335 | 7 | 0.1338 | 0.0917 | 0.1835 |
| plain' | placebo | polar_matched | auto | 22 | 0.0028 | 0.0016 | 0.0040 | 0.0025 | 18 | 0.0043 | 4.2e-05 | 2.1e-04 |
| plain' | placebo | polar_adjusted | auto | 22 | 0.0028 | 0.0016 | 0.0040 | 0.0025 | 18 | 0.0043 | 5.2e-05 | 2.6e-04 |
| plain' | placebo | z | auto_free | 22 | -0.2606 | -0.3381 | -0.1830 | -0.2784 | 1 | 1.1e-05 | 9.1e-06 | 4.5e-05 |
| plain' | placebo | polar_matched | auto_free | 22 | 0.0033 | 0.0020 | 0.0046 | 0.0029 | 19 | 8.6e-04 | 1.6e-05 | 9.4e-05 |
| plain' | placebo | polar_adjusted | auto_free | 22 | 0.0033 | 0.0020 | 0.0046 | 0.0028 | 19 | 8.6e-04 | 1.2e-05 | 7.2e-05 |
| plain' | placebo | z | auto_image | 22 | 0.1122 | 0.0246 | 0.1998 | 0.0897 | 16 | 0.0525 | 0.0209 | 0.0626 |
| plain' | placebo | polar_matched | auto_image | 22 | 0.0019 | 4.0e-04 | 0.0035 | 0.0021 | 16 | 0.0525 | 0.0229 | 0.0458 |
| plain' | placebo | polar_adjusted | auto_image | 22 | 0.0019 | 3.9e-04 | 0.0034 | 0.0023 | 15 | 0.1338 | 0.0190 | 0.0379 |
| plain' | topic | polar_length | topical | 22 | 0.0139 | 0.0107 | 0.0171 | 0.0127 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain' | topic | polar_length | free | 22 | 0.0143 | 0.0112 | 0.0174 | 0.0127 | 22 | 4.8e-07 | 4.8e-07 | 2.4e-06 |
| plain' | topic | polar_length | image | 8 | 0.0101 | 0.0048 | 0.0154 | 0.0086 | 8 | 0.0078 | 0.0078 | 0.0234 |
| plain' | topic | polar_length | control_free | 16 | 0.0046 | -2.9e-04 | 0.0095 | 0.0049 | 13 | 0.0213 | 0.0250 | 0.0499 |
| plain' | topic | polar_length | control_image | 2 | 0.0030 | -0.0371 | 0.0432 | 0.0030 | 1 | 1.0000 | 1.0000 | 1.0000 |
| plain' | placebo | polar_length | canon | 22 | 0.0022 | 3.7e-04 | 0.0040 | 0.0026 | 18 | 0.0043 | 0.0127 | 0.0382 |
| plain' | placebo | polar_length | canon_free | 22 | 0.0030 | 9.9e-04 | 0.0051 | 0.0023 | 18 | 0.0043 | 0.0037 | 0.0147 |
| plain' | placebo | polar_length | canon_image | 21 | 8.9e-04 | -0.0021 | 0.0039 | 0.0016 | 14 | 0.1892 | 0.1790 | 0.1790 |
| plain' | placebo | polar_length | auto | 22 | 0.0026 | 0.0014 | 0.0038 | 0.0024 | 19 | 8.6e-04 | 6.5e-05 | 3.3e-04 |
| plain' | placebo | polar_length | auto_free | 22 | 0.0031 | 0.0017 | 0.0044 | 0.0028 | 18 | 0.0043 | 4.2e-05 | 2.5e-04 |
| plain' | placebo | polar_length | auto_image | 22 | 0.0019 | 3.3e-04 | 0.0034 | 0.0023 | 15 | 0.1338 | 0.0301 | 0.0602 |

## Topical minus placebo, paired by drawing (full data)

| outcome | pair | drawings | mean | low | high | above | p_sign | p_wilcoxon |
|---|---|---|---|---|---|---|---|---|
| z | topical - canon | 22 | 0.1900 | 0.0558 | 0.3241 | 17 | 0.0169 | 0.0083 |
| z | topical - auto | 22 | 0.1100 | -0.0140 | 0.2340 | 15 | 0.1338 | 0.1207 |
| z | free - canon_free | 22 | 0.3734 | 0.2153 | 0.5315 | 19 | 8.6e-04 | 1.5e-04 |
| z | free - auto_free | 22 | 0.2762 | 0.1525 | 0.4000 | 19 | 8.6e-04 | 1.5e-04 |
| z | image - canon_image | 8 | -0.0700 | -0.2734 | 0.1334 | 3 | 0.7266 | 0.6406 |
| z | image - auto_image | 8 | -0.0407 | -0.3579 | 0.2765 | 4 | 1.0000 | 0.6406 |
| z | canon - control_free | 16 | -0.2561 | -0.4576 | -0.0546 | 3 | 0.0213 | 0.0155 |
| polar_matched | topical - canon | 22 | 0.0118 | 0.0083 | 0.0153 | 19 | 8.6e-04 | 9.1e-06 |
| polar_matched | topical - auto | 22 | 0.0114 | 0.0079 | 0.0149 | 21 | 1.1e-05 | 9.5e-07 |
| polar_matched | free - canon_free | 22 | 0.0114 | 0.0082 | 0.0145 | 21 | 1.1e-05 | 9.5e-07 |
| polar_matched | free - auto_free | 22 | 0.0112 | 0.0076 | 0.0148 | 21 | 1.1e-05 | 9.5e-07 |
| polar_matched | image - canon_image | 8 | 0.0093 | 0.0012 | 0.0174 | 6 | 0.2891 | 0.0547 |
| polar_matched | image - auto_image | 8 | 0.0103 | 0.0038 | 0.0169 | 7 | 0.0703 | 0.0156 |
| polar_matched | canon - control_free | 16 | -0.0027 | -0.0080 | 0.0026 | 6 | 0.4545 | 0.2744 |
| polar_adjusted | topical - canon | 22 | 0.0119 | 0.0084 | 0.0153 | 19 | 8.6e-04 | 6.7e-06 |
| polar_adjusted | topical - auto | 22 | 0.0114 | 0.0080 | 0.0148 | 21 | 1.1e-05 | 9.5e-07 |
| polar_adjusted | free - canon_free | 22 | 0.0114 | 0.0083 | 0.0144 | 22 | 4.8e-07 | 4.8e-07 |
| polar_adjusted | free - auto_free | 22 | 0.0113 | 0.0078 | 0.0148 | 22 | 4.8e-07 | 4.8e-07 |
| polar_adjusted | image - canon_image | 8 | 0.0095 | 0.0016 | 0.0174 | 6 | 0.2891 | 0.0547 |
| polar_adjusted | image - auto_image | 8 | 0.0102 | 0.0039 | 0.0165 | 7 | 0.0703 | 0.0156 |
| polar_adjusted | canon - control_free | 16 | -0.0026 | -0.0081 | 0.0028 | 7 | 0.8036 | 0.3225 |
| polar_length | topical - canon | 22 | 0.0117 | 0.0083 | 0.0151 | 19 | 8.6e-04 | 6.7e-06 |
| polar_length | topical - auto | 22 | 0.0112 | 0.0079 | 0.0146 | 21 | 1.1e-05 | 9.5e-07 |
| polar_length | free - canon_free | 22 | 0.0113 | 0.0082 | 0.0143 | 22 | 4.8e-07 | 4.8e-07 |
| polar_length | free - auto_free | 22 | 0.0112 | 0.0078 | 0.0147 | 22 | 4.8e-07 | 4.8e-07 |
| polar_length | image - canon_image | 8 | 0.0092 | 0.0017 | 0.0168 | 6 | 0.2891 | 0.0547 |
| polar_length | image - auto_image | 8 | 0.0100 | 0.0039 | 0.0162 | 7 | 0.0703 | 0.0156 |
| polar_length | canon - control_free | 16 | -0.0026 | -0.0080 | 0.0028 | 7 | 0.8036 | 0.3225 |

## Topical minus placebo, split votes

| mode | outcome | pair | mean | low | high | share_above |
|---|---|---|---|---|---|---|
| split | polar_matched | topical - canon | 0.0101 | 0.0074 | 0.0125 | 1.0000 |
| split | polar_matched | topical - auto | 0.0104 | 0.0086 | 0.0123 | 1.0000 |
| split | polar_matched | free - canon_free | 0.0071 | 0.0040 | 0.0103 | 1.0000 |
| split | polar_matched | free - auto_free | 0.0081 | 0.0056 | 0.0106 | 1.0000 |
| same_half | polar_matched | topical - canon | 0.0118 | 0.0101 | 0.0131 | 1.0000 |
| same_half | polar_matched | topical - auto | 0.0114 | 0.0100 | 0.0125 | 1.0000 |
| same_half | polar_matched | free - canon_free | 0.0114 | 0.0096 | 0.0132 | 1.0000 |
| same_half | polar_matched | free - auto_free | 0.0113 | 0.0100 | 0.0127 | 1.0000 |
| split | polar_adjusted | topical - canon | 0.0101 | 0.0075 | 0.0125 | 1.0000 |
| split | polar_adjusted | topical - auto | 0.0104 | 0.0085 | 0.0122 | 1.0000 |
| split | polar_adjusted | free - canon_free | 0.0069 | 0.0036 | 0.0101 | 1.0000 |
| split | polar_adjusted | free - auto_free | 0.0080 | 0.0055 | 0.0106 | 1.0000 |
| same_half | polar_adjusted | topical - canon | 0.0118 | 0.0101 | 0.0131 | 1.0000 |
| same_half | polar_adjusted | topical - auto | 0.0113 | 0.0101 | 0.0125 | 1.0000 |
| same_half | polar_adjusted | free - canon_free | 0.0113 | 0.0095 | 0.0132 | 1.0000 |
| same_half | polar_adjusted | free - auto_free | 0.0113 | 0.0100 | 0.0127 | 1.0000 |

## Split-vote check

| mode | outcome | group | drawings | mean | low | high | above_median | above_min | above_max | observed | observed_above |
|---|---|---|---|---|---|---|---|---|---|---|---|
| split | polar_matched | topical | 22.0000 | 0.0141 | 0.0124 | 0.0160 | 21.0000 | 18 | 22 | 0.0142 | 22 |
| split | polar_matched | free | 22.0000 | 0.0151 | 0.0129 | 0.0170 | 21.0000 | 18 | 22 | 0.0146 | 22 |
| split | polar_matched | image | 8.0000 | 0.0091 | 0.0051 | 0.0126 | 7.0000 | 4 | 8 | 0.0105 | 8 |
| split | polar_matched | control_free | 16.0000 | 0.0030 | -0.0013 | 0.0081 | 10.0000 | 5 | 14 | 0.0049 | 14 |
| split | polar_matched | control_image | 2.0000 | 0.0013 | -0.0020 | 0.0044 | 1.0000 | 0 | 2 | 0.0038 | 2 |
| split | polar_matched | auto | 22.0000 | 0.0036 | 0.0028 | 0.0045 | 18.0000 | 15 | 22 | 0.0028 | 18 |
| split | polar_matched | auto_free | 22.0000 | 0.0070 | 0.0058 | 0.0082 | 21.0000 | 17 | 22 | 0.0033 | 19 |
| split | polar_matched | auto_image | 22.0000 | 4.6e-04 | -0.0012 | 0.0019 | 13.0000 | 9 | 17 | 0.0019 | 16 |
| split | polar_matched | canon | 22.0000 | 0.0040 | 0.0023 | 0.0057 | 18.0000 | 14 | 21 | 0.0024 | 18 |
| split | polar_matched | canon_free | 22.0000 | 0.0080 | 0.0056 | 0.0108 | 18.0000 | 14 | 22 | 0.0032 | 18 |
| split | polar_matched | canon_image | 21.0000 | 9.5e-04 | -0.0020 | 0.0036 | 14.0000 | 10 | 18 | 0.0012 | 15 |
| split | polar_adjusted | topical | 22.0000 | 0.0140 | 0.0123 | 0.0159 | 21.0000 | 18 | 22 | 0.0142 | 22 |
| split | polar_adjusted | free | 22.0000 | 0.0150 | 0.0127 | 0.0170 | 21.0000 | 18 | 22 | 0.0146 | 22 |
| split | polar_adjusted | image | 8.0000 | 0.0090 | 0.0051 | 0.0122 | 7.0000 | 4 | 8 | 0.0104 | 8 |
| split | polar_adjusted | control_free | 16.0000 | 0.0030 | -0.0015 | 0.0081 | 10.0000 | 5 | 14 | 0.0048 | 13 |
| split | polar_adjusted | control_image | 2.0000 | 0.0014 | -0.0018 | 0.0044 | 1.0000 | 0 | 2 | 0.0038 | 2 |
| split | polar_adjusted | auto | 22.0000 | 0.0036 | 0.0027 | 0.0045 | 18.0000 | 15 | 22 | 0.0028 | 18 |
| split | polar_adjusted | auto_free | 22.0000 | 0.0070 | 0.0057 | 0.0081 | 20.0000 | 17 | 22 | 0.0033 | 19 |
| split | polar_adjusted | auto_image | 22.0000 | 4.1e-04 | -0.0012 | 0.0018 | 13.0000 | 8 | 17 | 0.0019 | 15 |
| split | polar_adjusted | canon | 22.0000 | 0.0039 | 0.0023 | 0.0056 | 18.0000 | 15 | 21 | 0.0023 | 18 |
| split | polar_adjusted | canon_free | 22.0000 | 0.0081 | 0.0055 | 0.0106 | 19.0000 | 14 | 22 | 0.0033 | 18 |
| split | polar_adjusted | canon_image | 21.0000 | 8.6e-04 | -0.0021 | 0.0034 | 14.0000 | 10 | 18 | 9.5e-04 | 15 |
| same_half | polar_matched | topical | 22.0000 | 0.0142 | 0.0128 | 0.0152 | 22.0000 | 20 | 22 | 0.0142 | 22 |
| same_half | polar_matched | free | 22.0000 | 0.0146 | 0.0134 | 0.0158 | 22.0000 | 20 | 22 | 0.0146 | 22 |
| same_half | polar_matched | image | 8.0000 | 0.0105 | 0.0082 | 0.0126 | 8.0000 | 7 | 8 | 0.0105 | 8 |
| same_half | polar_matched | control_free | 16.0000 | 0.0046 | 0.0019 | 0.0074 | 11.0000 | 7 | 15 | 0.0049 | 14 |
| same_half | polar_matched | control_image | 2.0000 | 0.0038 | 0.0016 | 0.0056 | 2.0000 | 1 | 2 | 0.0038 | 2 |
| same_half | polar_matched | auto | 22.0000 | 0.0028 | 0.0022 | 0.0033 | 19.0000 | 15 | 21 | 0.0028 | 18 |
| same_half | polar_matched | auto_free | 22.0000 | 0.0033 | 0.0025 | 0.0041 | 19.0000 | 16 | 22 | 0.0033 | 19 |
| same_half | polar_matched | auto_image | 22.0000 | 0.0020 | 0.0011 | 0.0030 | 16.0000 | 12 | 20 | 0.0019 | 16 |
| same_half | polar_matched | canon | 22.0000 | 0.0024 | 0.0015 | 0.0035 | 17.0000 | 14 | 20 | 0.0024 | 18 |
| same_half | polar_matched | canon_free | 22.0000 | 0.0032 | 0.0019 | 0.0046 | 16.0000 | 10 | 20 | 0.0032 | 18 |
| same_half | polar_matched | canon_image | 21.0000 | 0.0012 | -4.1e-04 | 0.0028 | 15.0000 | 11 | 18 | 0.0012 | 15 |
| same_half | polar_adjusted | topical | 22.0000 | 0.0141 | 0.0130 | 0.0151 | 22.0000 | 20 | 22 | 0.0142 | 22 |
| same_half | polar_adjusted | free | 22.0000 | 0.0146 | 0.0135 | 0.0158 | 22.0000 | 20 | 22 | 0.0146 | 22 |
| same_half | polar_adjusted | image | 8.0000 | 0.0104 | 0.0081 | 0.0125 | 8.0000 | 7 | 8 | 0.0104 | 8 |
| same_half | polar_adjusted | control_free | 16.0000 | 0.0047 | 0.0023 | 0.0074 | 11.0000 | 7 | 14 | 0.0048 | 13 |
| same_half | polar_adjusted | control_image | 2.0000 | 0.0038 | 0.0016 | 0.0055 | 2.0000 | 1 | 2 | 0.0038 | 2 |
| same_half | polar_adjusted | auto | 22.0000 | 0.0028 | 0.0022 | 0.0033 | 18.0000 | 15 | 21 | 0.0028 | 18 |
| same_half | polar_adjusted | auto_free | 22.0000 | 0.0033 | 0.0026 | 0.0040 | 19.0000 | 15 | 22 | 0.0033 | 19 |
| same_half | polar_adjusted | auto_image | 22.0000 | 0.0020 | 0.0011 | 0.0029 | 16.0000 | 12 | 20 | 0.0019 | 15 |
| same_half | polar_adjusted | canon | 22.0000 | 0.0024 | 0.0014 | 0.0034 | 17.0000 | 14 | 20 | 0.0023 | 18 |
| same_half | polar_adjusted | canon_free | 22.0000 | 0.0033 | 0.0019 | 0.0047 | 16.0000 | 11 | 20 | 0.0033 | 18 |
| same_half | polar_adjusted | canon_image | 21.0000 | 0.0011 | -4.0e-04 | 0.0027 | 15.0000 | 11 | 18 | 9.5e-04 | 15 |

## Bias of the split-vote estimator under the null

Split-vote estimator run on 30 simulated null datasets (10 replicates each; same-rating-bin outcome). With half the votes the rating used for matching is noisier, so a group rated differently from plain' (here the free placebo groups, z ≈ −0.3) is under-adjusted and gets a spurious positive gap; the full-data estimator stays near 0 (`null_full_mean`). `split_minus_null` = observed split mean − its null value.

| mode | group | split_mean | observed | null_split_mean | null_full_mean | split_minus_null |
|---|---|---|---|---|---|---|
| split | topical | 0.0141 | 0.0142 | -3.4e-04 | -1.4e-04 | 0.0144 |
| split | free | 0.0151 | 0.0146 | 2.4e-04 | -1.4e-04 | 0.0149 |
| split | image | 0.0091 | 0.0105 | -0.0010 | 1.5e-05 | 0.0101 |
| split | control_free | 0.0030 | 0.0049 | -0.0015 | -2.6e-04 | 0.0046 |
| split | control_image | 0.0013 | 0.0038 | -0.0024 | 1.6e-04 | 0.0038 |
| split | auto | 0.0036 | 0.0028 | 9.1e-04 | 8.2e-05 | 0.0027 |
| split | auto_free | 0.0070 | 0.0033 | 0.0037 | 2.0e-04 | 0.0033 |
| split | auto_image | 4.6e-04 | 0.0019 | -0.0013 | 8.8e-06 | 0.0018 |
| split | canon | 0.0040 | 0.0024 | 0.0016 | 1.2e-04 | 0.0023 |
| split | canon_free | 0.0080 | 0.0032 | 0.0048 | 2.5e-04 | 0.0032 |
| split | canon_image | 9.5e-04 | 0.0012 | -4.4e-05 | 1.5e-04 | 9.9e-04 |
| same_half | topical | 0.0142 | 0.0142 | -1.8e-04 | -1.4e-04 | 0.0144 |
| same_half | free | 0.0146 | 0.0146 | -2.0e-04 | -1.4e-04 | 0.0148 |
| same_half | image | 0.0105 | 0.0105 | 6.9e-05 | 1.5e-05 | 0.0104 |
| same_half | control_free | 0.0046 | 0.0049 | -4.5e-04 | -2.6e-04 | 0.0051 |
| same_half | control_image | 0.0038 | 0.0038 | 8.3e-05 | 1.6e-04 | 0.0037 |
| same_half | auto | 0.0028 | 0.0028 | 5.3e-05 | 8.2e-05 | 0.0028 |
| same_half | auto_free | 0.0033 | 0.0033 | 1.5e-04 | 2.0e-04 | 0.0031 |
| same_half | auto_image | 0.0020 | 0.0019 | -6.6e-06 | 8.8e-06 | 0.0020 |
| same_half | canon | 0.0024 | 0.0024 | 1.1e-04 | 1.2e-04 | 0.0023 |
| same_half | canon_free | 0.0032 | 0.0032 | 2.5e-04 | 2.5e-04 | 0.0030 |
| same_half | canon_image | 0.0012 | 0.0012 | 1.1e-04 | 1.5e-04 | 0.0011 |

## Simulated null (fitted on plain')

| outcome | group | drawings | obs_mean | null_mean | null_low | null_high | excess | p_mean | obs_pos | null_pos_median | null_pos_95 | p_count |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| polar_adjusted | auto | 22 | 0.0028 | -4.2e-06 | -5.8e-04 | 6.1e-04 | 0.0028 | 0.0050 | 18 | 11.0000 | 14.0500 | 0.0050 |
| polar_adjusted | auto_free | 22 | 0.0033 | -9.6e-06 | -7.8e-04 | 8.3e-04 | 0.0033 | 0.0050 | 19 | 11.0000 | 15.0000 | 0.0050 |
| polar_adjusted | auto_image | 22 | 0.0019 | -1.6e-05 | -9.6e-04 | 9.0e-04 | 0.0019 | 0.0050 | 15 | 11.0000 | 15.0000 | 0.0746 |
| polar_adjusted | canon | 22 | 0.0023 | 1.6e-06 | -0.0011 | 0.0011 | 0.0023 | 0.0050 | 18 | 11.0000 | 15.0000 | 0.0100 |
| polar_adjusted | canon_free | 22 | 0.0033 | -1.1e-04 | -0.0017 | 0.0016 | 0.0034 | 0.0050 | 18 | 11.0000 | 14.0500 | 0.0050 |
| polar_adjusted | canon_image | 21 | 9.5e-04 | 5.6e-05 | -0.0014 | 0.0017 | 9.0e-04 | 0.1542 | 15 | 11.0000 | 14.0000 | 0.0448 |
| polar_adjusted | control_free | 16 | 0.0048 | 3.2e-05 | -0.0031 | 0.0028 | 0.0047 | 0.0100 | 13 | 8.0000 | 11.0000 | 0.0149 |
| polar_adjusted | control_image | 2 | 0.0038 | -2.8e-05 | -0.0023 | 0.0021 | 0.0038 | 0.0050 | 2 | 1.0000 | 2.0000 | 0.2338 |
| polar_adjusted | free | 22 | 0.0146 | 4.3e-05 | -0.0011 | 0.0013 | 0.0146 | 0.0050 | 22 | 11.0000 | 15.0000 | 0.0050 |
| polar_adjusted | image | 8 | 0.0104 | -1.4e-04 | -0.0023 | 0.0021 | 0.0105 | 0.0050 | 8 | 4.0000 | 6.0000 | 0.0249 |
| polar_adjusted | topical | 22 | 0.0142 | 2.4e-05 | -0.0011 | 0.0011 | 0.0142 | 0.0050 | 22 | 11.0000 | 15.0000 | 0.0050 |
| polar_matched | auto | 22 | 0.0028 | 2.8e-05 | -5.5e-04 | 6.6e-04 | 0.0028 | 0.0050 | 18 | 11.0000 | 15.0000 | 0.0050 |
| polar_matched | auto_free | 22 | 0.0033 | 1.3e-04 | -6.5e-04 | 9.6e-04 | 0.0032 | 0.0050 | 19 | 12.0000 | 15.0500 | 0.0050 |
| polar_matched | auto_image | 22 | 0.0019 | -5.4e-05 | -0.0010 | 8.5e-04 | 0.0020 | 0.0050 | 16 | 11.0000 | 15.0000 | 0.0199 |
| polar_matched | canon | 22 | 0.0024 | 6.5e-05 | -9.7e-04 | 0.0011 | 0.0023 | 0.0050 | 18 | 11.0000 | 15.0000 | 0.0050 |
| polar_matched | canon_free | 22 | 0.0032 | 1.8e-05 | -0.0016 | 0.0019 | 0.0032 | 0.0050 | 18 | 11.0000 | 15.0000 | 0.0149 |
| polar_matched | canon_image | 21 | 0.0012 | 1.1e-04 | -0.0014 | 0.0017 | 0.0011 | 0.0846 | 15 | 10.5000 | 14.0000 | 0.0348 |
| polar_matched | control_free | 16 | 0.0049 | -3.3e-05 | -0.0030 | 0.0028 | 0.0049 | 0.0100 | 14 | 8.0000 | 11.0000 | 0.0100 |
| polar_matched | control_image | 2 | 0.0038 | -1.8e-04 | -0.0023 | 0.0021 | 0.0039 | 0.0050 | 2 | 1.0000 | 2.0000 | 0.2040 |
| polar_matched | free | 22 | 0.0146 | 5.2e-05 | -0.0012 | 0.0014 | 0.0145 | 0.0050 | 22 | 11.0000 | 14.0500 | 0.0050 |
| polar_matched | image | 8 | 0.0105 | -2.1e-04 | -0.0026 | 0.0021 | 0.0107 | 0.0050 | 8 | 4.0000 | 6.0000 | 0.0100 |
| polar_matched | topical | 22 | 0.0142 | -2.2e-05 | -0.0012 | 0.0011 | 0.0142 | 0.0050 | 22 | 11.0000 | 15.0000 | 0.0050 |
| z | auto | 22 | -0.0549 | -0.0574 | -0.0697 | -0.0455 | 0.0025 | 0.3632 | 7 | 8.0000 | 10.0000 | 0.9303 |
| z | auto_free | 22 | -0.2606 | -0.2651 | -0.2887 | -0.2472 | 0.0046 | 0.3532 | 1 | 1.0000 | 3.0000 | 1.0000 |
| z | auto_image | 22 | 0.1122 | 0.1117 | 0.0884 | 0.1332 | 4.9e-04 | 0.5075 | 16 | 16.0000 | 17.0000 | 0.5423 |
| z | canon | 22 | -0.1348 | -0.1358 | -0.1631 | -0.1069 | 0.0010 | 0.4577 | 4 | 5.0000 | 6.0000 | 0.8806 |
| z | canon_free | 22 | -0.3577 | -0.3625 | -0.4049 | -0.3192 | 0.0048 | 0.4080 | 1 | 1.0000 | 2.0000 | 0.8358 |
| z | canon_image | 21 | -0.0068 | -0.0057 | -0.0495 | 0.0368 | -0.0011 | 0.5025 | 8 | 8.0000 | 10.0000 | 0.7313 |
| z | control_free | 16 | 0.1059 | 0.1069 | 0.0150 | 0.1893 | -0.0010 | 0.4577 | 10 | 10.0000 | 12.0000 | 0.7612 |
| z | control_image | 2 | 0.1797 | 0.1778 | 0.1176 | 0.2270 | 0.0018 | 0.5174 | 1 | 1.0000 | 1.0000 | 1.0000 |
| z | free | 22 | 0.0157 | 0.0165 | -0.0157 | 0.0490 | -8.6e-04 | 0.5423 | 11 | 11.0000 | 13.0000 | 0.8109 |
| z | image | 8 | 0.0789 | 0.0795 | 0.0144 | 0.1385 | -5.5e-04 | 0.5323 | 4 | 4.0000 | 4.0000 | 0.9851 |
| z | topical | 22 | 0.0551 | 0.0562 | 0.0269 | 0.0878 | -0.0011 | 0.5572 | 11 | 12.0000 | 14.0000 | 0.8557 |

Clipped share 0.0013; calibration gap 0.0012.

## Planted topical-size effect in the placebo

`p_below_planted`: share of planted simulations with a mean at or below the observed placebo gap (small = the observed gap is smaller than a topical-size effect would give). `power`: share of planted means above the 97.5th percentile of the no-effect null.

| group | outcome | observed | planted_mean | planted_low | planted_high | p_below_planted | power |
|---|---|---|---|---|---|---|---|
| canon | polar_matched | 0.0024 | 0.0139 | 0.0129 | 0.0149 | 0.0050 | 1.0000 |
| canon | polar_adjusted | 0.0023 | 0.0138 | 0.0128 | 0.0149 | 0.0050 | 1.0000 |
| auto | polar_matched | 0.0028 | 0.0140 | 0.0134 | 0.0145 | 0.0050 | 1.0000 |
| auto | polar_adjusted | 0.0028 | 0.0139 | 0.0133 | 0.0144 | 0.0050 | 1.0000 |

## Length

Words per caption:

| group | median | mean |
|---|---|---|
| plain | 10.0 | 10.4 |
| plain_prime | 9.0 | 10.3 |
| topical | 11.0 | 12.2 |
| free | 12.0 | 12.8 |
| image | 10.5 | 11.6 |
| control_free | 11.0 | 11.6 |
| control_image | 10.0 | 11.2 |
| canon | 10.0 | 11.0 |
| canon_free | 10.0 | 11.7 |
| canon_image | 10.0 | 10.9 |
| auto | 10.0 | 11.4 |
| auto_free | 11.0 | 12.4 |
| auto_image | 10.0 | 10.8 |

## Precision of the placebo rules (text-only sample)

| variant | labelled | yes | precision | low | high |
|---|---|---|---|---|---|
| auto | 60 | 51 | 0.8500 | 0.7389 | 0.9190 |
| canon | 60 | 59 | 0.9833 | 0.9114 | 0.9971 |

Type of name in the sample:

| variant | type | n |
|---|---|---|
| auto | brand | 11 |
| auto | celebrity_pop | 6 |
| auto | current_event | 1 |
| auto | evergreen | 24 |
| auto | name_not_reference | 6 |
| auto | other | 2 |
| auto | place | 10 |
| canon | evergreen | 59 |
| canon | name_not_reference | 1 |
