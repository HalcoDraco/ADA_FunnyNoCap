# Do winning captions link to the cartoon's anomaly?

*Exploratory, 4 Nov 2026. Not part of Milestone 2. Sample: the 22 uniform cartoons, with contest 540 as replication.*

**Bottom line.** We found no automatic link between captions and the Hessel `image_uncanny_description`. One
pattern is worth following: captions at a middle distance from their own cartoon do best. It is not specific
to the anomaly, and it failed on contest 540.

## Background
`load_descriptions()` joins the literal and uncanny text, so `scene_fit` (Ch.2) and the description test (Ch.1)
use them blended. These tests are the first to look at the anomaly on its own.

## First pilot: direct similarity
Median within-cartoon Spearman ρ with the z-score (`src/scripts/p3/uncanny/uncanny.py`).

| Measure | Median ρ | Positive cartoons | Contest 540 |
|---|---:|---:|---:|
| MiniLM similarity to literal description | −0.021 | 9/22 | −0.043 |
| MiniLM similarity to anomaly | −0.015 | 11/22 | −0.001 |
| TF-IDF similarity to anomaly | −0.052 | 5/22 | +0.064 |
| Uses an anomaly word (crude word match) | −0.002 | 10/22 | +0.124 |
| Control: another cartoon's anomaly | −0.001 | 10/22 | +0.022 |

The fifth of captions closest to the anomaly scores lowest (−0.08 z). The top 1% of captions are slightly
further from it than the rest in 16 of 22 cartoons.

**Illustrations only (two cartoons).** Winners seem to use the anomaly without stating it. In 635 (knight on a
date), the winners play on "Middle-Aged". In 643 (pianist in boxing gloves), they joke that every piece sounds
the same and never mention gloves.

## Pre-specified tests for indirect links
Protocol: tests fixed in advance, explored on 11 cartoons and checked on the other 11 and contest 540. A
pattern had to keep its sign in all three and beat a control using another cartoon's anomaly, where one exists.
Correlation tests control for length. GPT-2 uses 1,200 random captions per cartoon. Values are medians per
half (`src/scripts/p3/uncanny/hidden_uncanny.py`, full table in `results/results.csv`).

| Test | First 11 | Held-back 11 | Contest 540 | Verdict |
|---|---:|---:|---:|---|
| Anomaly gain: log p(c \| literal + anomaly) − log p(c \| literal) | −0.012 | −0.013 | −0.035 | No effect |
| Same, captions without anomaly words | +0.021 | −0.018 | −0.024 | No effect |
| Anomaly-only meaning (literal direction removed) | −0.028 | −0.002 | +0.044 | No effect |
| Wikipedia entity similarity | −0.060 | −0.033 | +0.023 | No effect |
| Words enriched in the top 5% vs ordinary words | +0.003 | −0.009 | +0.006 | No effect |
| Joke-level similarity | −0.151 | −0.043 | −0.275 | Vanished in held-back cartoons |
| Sweet spot (quadratic term, negative = middle wins) | −0.790 | −0.708 | +0.171 | Failed on 540 |

## The sweet spot
Middle-distance captions beat both extremes by about 0.18 z in 18 of 22 cartoons. The test had no built-in
control, so these were run **after** seeing the results (`src/scripts/p3/uncanny/t3_control.py`). They are exploratory.
Values are unchanged in substance after controlling for length.

| Distance from | Median quadratic term | Cartoons showing it | p | Contest 540 |
|---|---:|---:|---:|---:|
| Own anomaly | −0.74 | 18/22 | 0.003 | +0.17 |
| Own literal description | −0.49 | 18/22 | 0.0002 | +0.22 |
| Another cartoon's anomaly | −0.15 | 13/22 | 0.18 | +0.15 |
| Another cartoon's literal description | +0.04 | 7/22 | 0.23 | −0.13 |

**Reading.** The pattern is tied to the cartoon but not to the anomaly: captions do best when related to the
cartoon, but not too closely. This connects to Pablo's Ch.1 Q3 (sweet spot in closeness to the image).

## Limits
- Similarity measures cannot detect implied links, so null results do not show the anomaly is irrelevant.
- The many tests raise the risk of chance findings, and the sweet-spot controls were post hoc.
- Contest 540 is a single cartoon, but it is our only replication.

## Next steps for P3
1. Share the sweet-spot lead with Pablo, and test it with CLIP or TF-IDF distance.
2. Do not run more automatic anomaly searches: six angles found nothing.
3. To test "leave the anomaly unsaid", label a sample as *ignores it*, *states it* or *uses it indirectly*, by
   hand or with a validated model.

## Rerun
From the repo root (`hidden_uncanny.py` writes to the given folder and reuses its GPT-2 files):

```bash
python src/scripts/p3/uncanny/uncanny.py
python src/scripts/p3/uncanny/hidden_uncanny.py data/interim/ms3_uncanny
python src/scripts/p3/uncanny/t3_control.py
```
