# Semantic family audit

Open [the visual appendix](../../notebooks/family_review.ipynb) as a notebook.
Its images are embedded: **no execution, HTML viewer or dataset download is needed**.
Each sheet shows one drawing and the distinct caption texts in one sampled family.
Repeated wording is shown once with ×n for its number of source rows; the initial assessment hid ratings.
PNG copies can be regenerated locally with `python -m src.scripts.build_family_review`
when the drawing files are available.

## Fixed sampling design

The unit is a main-cut family of at least two captions, formed **inside one caption pool**.
We sample without replacement using family size as the selection weight, seed 42:
20 families from predominantly uneven exposure, two from approximately uniform exposure,
and two from random contest 540. All 78 captions in the 24 selected families are inspected,
covering 22 drawings. There is no score-based selection or reroll after seeing examples.

The implementation is in [family_review.py](../../src/models/family_review.py).
[sampling.json](sampling.json) records candidate counts and quotas. Larger families have
more chance of selection, and source-group quotas are deliberate. Unweighted label counts
therefore **do not estimate population-wide family purity**.

## Semantic assessments

The author-confirmed assessment contains **19 shared punchlines, three contrastive groups
and two uncertain groups**. Reassurance versus contradiction and an added second pun show
how close wording can hide different meanings. Seven extra caption rows repeat an identical
string within a family; those repeats add no wording variation. All 78 caption IDs and source
rows are distinct, with 71 distinct texts. Repetitions already occur in the raw source,
rather than being created by our joins. The source cannot distinguish independent repeated
submissions from export duplication, so the analysis preserves them.

The stricter existing cut splits all five flagged families, but also fragments 18 of the
19 families judged to share a punchline. We retain the three existing cuts:
this pilot does not identify a better global threshold. No family assignments or rating
analyses were changed. [cut_diagnostics.csv](cut_diagnostics.csv) records this geometry-only check.

## Review record

[family_review.csv](family_review.csv) preserves the initial assessments (`proposed_label`)
and the labels accepted by Roger Baiges (`human_label`, `reviewer`). Roger explicitly
confirmed the 24 assessments on 12 December 2026. The blank decision and notes fields
have been removed from the figures.

[protocol.json](protocol.json) records the initial assessment and author confirmation.
This is assisted verification, rather than a second independent blind annotation.

If semantic evidence justifies changing grouping, document the rule before repeating
Chapter 2. Do not select a cut because it improves a rating association.
