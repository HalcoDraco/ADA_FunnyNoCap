# Chapter 3 extension: the whole archive (2016–2024) — analysis design

Written 12 Dec 2026, **before** any rating or vote outcome of the new contests was looked at.
Changes after this date are logged at the end with their reason; thresholds are not tuned on
outcomes.

The core Chapter 3 (22 uniform-exposure contests 635–659, frozen lexicon v1) is **not
modified**. The extension reuses its functions by import, writes only new files
(`src/models/ch3x_*.py`, `src/scripts/ch3x_*.py`, `tests/test_ch3x_*.py`,
`data/lexicon/*_ext*`, `reports/ch3_extension/`; its results are shown in `results.ipynb`)
and never runs a core script with its default output path.

## Questions

1. **Follow the news (RQ6).** Do captions mention a topic more in weeks when Wikipedia readers
   pay more attention to it?
2. **Better rated?** Do topical captions end up higher in their contest?
3. **More divisive?** At equal mean rating, do topical captions get more extreme votes
   (funny + unfunny) than plain captions of the same drawing?
4. **Do the answers hold** under the checks used in the core chapter, adapted to adaptive
   vote allocation?
5. **Do they change over time** (news epochs, allocation regimes, old vs new topics), and does
   the extension reproduce the core result on 635–659?

## Contests (`src/models/ch3x_contests.py`, `reports/ch3_extension/contests.csv`)

- One summary file per cartoon: the `EVEN_EXPOSURE_CONTESTS` map for 635–659 (later snapshots, file 657 →
  cartoon 656); RoundRobin for 510–519 and lil-KLUCB for 559 (same caption pools were also run
  with other algorithms); the only file otherwise. 382 cartoons.
- **Excluded:** 591, 592, 599, 600 (corrupted counts: mean rating < 1.05). 378 usable,
  2,255,867 caption rows.
- **Flag `low_votes`** (median votes per caption ≤ 17; incomplete snapshots): 510–513,
  515–517, 606, 622, 690, 695, 716, 730, 850. Kept in the primary analysis; dropped in a check.
- **Regimes** (documented block): U uniform (33 cartoons: 510–519 RoundRobin, 540 Random,
  635–659), A1 LilUCB (520–558), A2 KL-LUCB (559–634, 660–740), A3 floor + boosted top
  (741–895). The data-driven check `regime_rule` agrees for 369/378 usable cartoons; the
  9 disagreements are low-vote snapshots (606, 622, 690, 716, 730) and borderline spreads
  (563, 596, 661, 887).
- **Epochs** (breaks in the caption vocabulary, found from term frequencies only):
  P0 510–552 (2016 campaign), P1 553–643 (Trump early), P2 644–699 (Trump late),
  P3 700–740 (COVID acute), P4 741–795 (vaccines, reopening), P5 796–831 (2022),
  P6 832–895 (2023–24). P3/P4 coincides with the A2/A3 regime change at 741, so epoch and
  regime effects cannot be separated there.
- **Dates** (`submission_end`, a Sunday in New York time; the submission window is the 7 days
  ending there): `exact` official deadline converted from UTC to New York time (615–831; the
  core chapter used the UTC date, one day late for deadlines after 8 pm),
  `corrected` (793: voting end − 14 days), `derived` the Sunday before the NextML voting
  start (512–586), `external` (recovered from public sources,
  `data/lexicon/contest_dates_ext.csv`), `interpolated` (between known dates) and `approx`
  (extrapolated); filled dates are snapped to the nearest Sunday. Analyses that need a week (RQ6) use only exact/corrected/derived/external
  in the primary version.
- **Descriptions:** Hessel human annotations up to 763, GPT-4o after; none for 605 and 890.
  `description_source` is a covariate; a check uses cartoons ≤ 763 only.

## Topics: lexicon `world_topics_ext_v1`

- Same format and matching engine as v1 (`world.tag_captions`), plus per topic:
  `active` = list of `[start, end]` date ranges where the topic counts as current news,
  `kind` ∈ {news_event, persistent_politics, persistent_issue, control}, `wiki` article(s).
- **Two topic sets**, so that Q1 is not circular (a topic found because its caption share
  rises with the news would pass Q1 by construction):
  - **Confirmatory set** (Q1 headline, and all of Q2–Q4): the v1 topics plus topics whose
    article is among the 60 most-linked Current Events articles or the 60 top trending
    articles of an epoch (W1/W2 tables, chosen from Wikipedia alone), kept if the topic is
    matched by ≥ 30 captions in ≥ 3 contests **counted over the whole archive** (no timing).
  - **Exploratory set:** topics found only through caption term bursts (counted without
    any vote or rating). Reported separately, never in the Q1 headline.
  - Every topic needs a Wikipedia article for RQ6. `active` ranges come from the news
    sources (portal mentions, attention peaks, event dates), never from caption timing.
- v1 topics are carried over with date gates: news events active only in their window;
  `trump` uses "the president" only before 20 Jan 2021; `anti_vax` is separated from a new
  `covid_vaccine` topic.
- A caption matching a topic **outside** its active range is `out_of_window`: neither topical
  nor plain in the primary analysis.
- Frozen before outcomes are computed; the draft is kept next to it.

## Groups (per caption, within its cartoon)

As in the core chapter: `topical` (any news_event / persistent_politics / persistent_issue
topic in window), split into `image` (the drawing suggests that topic) and `free`;
`control_image` / `control_free` for control topics; `plain` = no topic at all (any version,
in or out of window).

**Drawing-prompted (image) topic** (replaces the hand-written `IMAGE_CUES`; same logic as the
core: "a cue in the drawing AND an unusual share of captions"), fixed before outcomes:
- (b) neighbour share rule, from caption counts only: the topic's share in this cartoon is
  ≥ 3× its mean share in the ±10 neighbouring cartoons, with ≥ 5 captions
  (`reports/ch3_extension/image/rule_pairs.csv`);
- (a) an LLM reading of the drawing description (Hessel / GPT-4o), blind to captions and
  votes, decides for each rule pair whether an element of the drawing plausibly prompts the
  topic (two independent passes, κ, adjudication; `data/lexicon/image_topics_ext_v1.csv`).
- Primary: (a) and (b). Because (a) requires a cue in the drawing, a pure news burst is not
  labelled image-driven (the verifier's concern about (b) alone).
- Variant: the stricter reading "the drawing itself depicts the topic", made on every
  drawing (two passes, κ = 0.77, 8 disagreements adjudicated;
  `data/lexicon/image_suggested_ext_v1.csv`).
- Calibration: on 635–659 the primary pairs are compared with the core `IMAGE_CUES` pairs.

## Validation (LLM-based for now; human check later)

*(Note added 13 Dec 2026: the human check of the news_event in-window precision was done on 13 Dec 2026; see the change log entries "Human check" and "Human check, adjudication".)*

Stratified sample of about 800 captions from all usable contests (seed 2026): 8 per
topic (see change log), `near` stratum (untagged captions with political/news vocabulary), `rest` stratum.
Labelled blind to the lexicon by two independent LLM passes (Claude subagents, instructions
saved in the repo), disagreements adjudicated by a third; Cohen's κ between passes. Precision
and recall with `world.precision_recall` and `pooled_interval`. Empty `label_check_1/2`
columns for the later human check. LLM labels are reported as LLM labels.

## Analyses

All comparisons are made **within a cartoon** (topical vs plain captions of the same
drawing) and then summarised over cartoons with ≥ 5 captions in the group.

**Q1 Follow the news.** Testable topic: ≥ 20 captions in ≥ 3 contests, counted inside the
topic's analysis range and on contests with a usable date. Shares use **all** matches (any
date) over the analysis range: gating them by the active range would set the share to 0 in the
margins by definition and make ρ positive by construction (date gating is for the Q2–Q4 groups
only).
`attention_test.py` per topic on its analysis range (active range ± 8 weeks): Spearman ρ between
contest share and mean daily views in the submission window. Primary p from all circular
shifts of the daily series **within the topic's range**; IAAFT surrogates as a second null;
Holm within topical topics; pooled family test; lag profile; mismatch placebo. Also an event study around each topic's largest
attention peaks (share in the contests before/after). Free vs image-suggested captions are
compared.

**Q2 Better rated.** Primary: per cartoon, (share of topical captions in the top 10% of
all its captions) − (same share for plain captions), ranking by an empirical-Bayes shrunk
score: normal prior per contest, mean and τ² = var(score) − mean(se²) by moments,
shrunk = μ + (score − μ)·τ²/(τ² + se²). Summary over cartoons as for Q3. Secondary:
share among official finalists (615–831; finalist texts matched with `normalize_caption`,
match rate reported; within-contest permutation), z-score difference on uniform contests
only (as in the core). By regime, epoch, kind.

**Q3 More divisive.** Headline group: `topical`. Primary: extreme-vote share difference vs
plain at equal rating (20 within-contest score bins, as `_matched_polarization`), on captions
with ≥ 20 votes (the same sample as the split-vote check; the share dropped is reported by
regime and score bin, since under adaptive allocation low-scored captions get fewer votes).
Secondary: within-contest quadratic; vote-weighted bins. Summary: mean over cartoons with a
t-interval, sign count, and a random-effects meta-analysis; by regime (U / A1 / A2 / A3),
epoch, kind, free vs image. Uniform anchor: 635–659 and 540 (510–519 have too few votes;
sensitivity only). How much adaptive allocation biases or attenuates the estimate is
measured, not assumed, by the replay simulation of Q4.

**Q4 Checks.**
- **Primary null:** `polarization_null.null_check` (each group gets its own prior on true
  quality, so a group rated lower is not mistaken for a more divisive one; planted effect
  included), per regime.
- **Replay simulation** of adaptive allocation on the uniform contests 635–659 and 540:
  subsample each caption's votes without replacement through a lil-KLUCB-like and an
  A3-like (floor + boosted top) allocator, re-estimate Q3, and measure bias, attenuation and
  false-positive rate (labels randomised). This is what justifies reading adaptive-regime
  estimates.
- Secondary: label-permutation null within score bins (statistic = mean matched difference
  over cartoons, two-sided, 1,000 permutations, α = 0.05).
- Split-vote halves on the same ≥ 20-vote sample. variants: strict lexicon, without
dominant cartoons, without Trump, without COVID, leave one epoch out, without low-vote
contests, without approximate dates, Hessel descriptions only; placebo of evergreen names
(`placebo_names_v1` canon list, era-free); control topics; length adjustment.

**Q5 Time and the core.** Effects by epoch and regime; old (v1) vs new topics; COVID as a
super-event; the core window 635–659 re-run with the extension code must give the core
+1.39 pp with lexicon v1 (code check) and is also reported with the extension lexicon.

## What counts as a confirmation

- Q3 confirmed in the extension if the pooled mean difference over all usable cartoons is
  > 0 with p < 0.05 (t over cartoons, two-sided), the uniform anchor is positive, the
  group-prior null (`null_check`) rejects, the replay simulation shows no false-positive
  excess for the adaptive regimes, and the split-vote estimate keeps the sign.
- Q2: "no higher rating" stands if the top-decile difference interval includes 0 or is
  negative.
- Q1: per-topic results after Holm; the pooled family test on the confirmatory set is the
  headline; exploratory topics are reported apart.
- Regime/epoch differences are descriptive (no claim of causes).

## What we do not claim

Random vote assignment; that weighting removes adaptive selection; causal effects of news;
that LLM labels equal human validation.

## Change log

- 12 Dec 2026: design written; contest table built.
- 12 Dec 2026 (verifier review of Phase 0, before any outcome): dates converted to New York
  Sundays; low-vote list and A1 range corrected; Q1 split into confirmatory and exploratory
  topic sets (circularity); image rule (b) restricted to persistent and control topics
  (superseded on 13 Dec: the cue AND share rule applies to every kind);
  Q2/Q3 statistics, anchor and thresholds pinned; Q3 primary null switched to the
  group-prior `null_check` plus a replay simulation of adaptive allocation; the unsourced
  "10–20% attenuation" removed; one ≥ 20-vote sample for Q3 and its split check.
- 13 Dec 2026 (before outcomes): the strict LLM reading "the drawing depicts the topic" found
  only 15 drawings and recovered 1 of the 15 core image pairs on 635–659 (the core pairs are
  cue-prompted, e.g. a shredder prompting Mueller or Trump's taxes). The primary image rule
  now mirrors the core (cue AND share rule) with the LLM judging the cue; the strict reading
  becomes a variant.
- 13 Dec 2026 (topic freeze, before any vote or rating is read): the epoch top-60 lists
  (W1 news, W2 trends) were mapped to topics through each topic's Wikipedia articles, W2's
  redirect titles and a hand map for renamed or sibling articles
  (`data/lexicon/ext_wiki_topic_map.csv`; country pages are not mapped, except two COVID
  country pages). Top-60 articles with
  no candidate topic got 17 new topics written from the article subject
  (`world_topics_ext_wiki_additions.json`, source `wiki`). Selection
  (`src/scripts/ch3x_freeze.py`, `reports/ch3_extension/topics/topic_selection.csv`):
  55 confirmatory, 23 exploratory, 2 dropped for support (amazon_hq2: 22 captions;
  squid_game: 28). Frozen as `data/lexicon/world_topics_ext_v1.json` (78 topics).
- 13 Dec 2026: caption groups (`ch3x_groups.caption_flags`) follow the confirmatory set for
  Q2–Q4 as written above; captions matched only by exploratory topics are neither topical
  nor plain; `topical_all` (confirmatory + exploratory) is a variant.
- 13 Dec 2026: the 137 new neighbour-rule pairs of the added topics were judged with the
  same blind cue procedure (137 random decoys, seed 2026; `cue2_*` files).
- 13 Dec 2026 (before labelling): "up to 25 per topic" and "about 800" cannot both hold with
  78 topics; the sample keeps ~800 with 8 per topic, 88 `near`, 88 `rest`. The `near`
  vocabulary adds 2016–17 and 2020–24 news words (`ch3x_validation.NEAR_EXT`). Labelling
  instructions: `docs/ch3_extension_validation_prompt.md`.
- 13 Dec 2026 (verifier review of Phases 1–2, before any outcome):
  - Q1 shares use all matches over the analysis range (date gating made ρ positive by
    construction); gating stays for the Q2–Q4 groups.
  - Matched-difference SE: bins where a side has < 2 captions use the bin's pooled variance.
  - Q2 empirical-Bayes score: captions with < 2 votes (infinite se) are not ranked; a contest
    where τ² ≤ 1e-6 is not estimable and is left out of the Q2 primary (listed in the output);
    `low_votes` contests stay in the primary and are dropped in a sensitivity run.
  - Control group: a confirmatory control match and no non-control match of any set or date.
  - The anchor is the cartoons 635–659 and 540 (`ch3x_effects.anchor_mask`), not regime U.
  - v1 topics in the extension lexicon were extended beyond the date gates (us_elections +11
    include / +7 context patterns for later elections; anti_vax rewritten so COVID vaccines go
    to `covid_vaccine`; trump adds "president trump" and the hands patterns; fake_news_media
    +2). The Q5 old-vs-new comparison uses these extended v1 topics; the core reproduction uses
    the unchanged `world_topics_v1.json`.
  - Topics from the Wikipedia lists: the 17 hand additions were not mechanical. One written
    rule is now applied to every unmapped top-60 article (`wikipedia_skip_table.csv`,
    `wikipedia_rule_README.md`); topics it adds are kept by the same support rule. Q1 adds a
    sensitivity run without topics promoted to confirmatory only through the hand map
    (british_royals, musk_twitter, tiger_king).
  - Validation: precision is also scored on in-window matches (what the groups use) with a
    supplement of in-window captions for news_event topics; Putin is `mueller_russia` before
    Feb 2022 and `ukraine_war` after in the labelling instructions. Pooled recall ≈ 0.5 means
    about half of the topical captions sit in `plain`: an attenuation, stated with the results.
    (Note added 13 Dec 2026: the final validation on 1,413 captions gives recall ≈ 0.58 for the
    confirmatory topical topics; see the change log entry "Post hoc checks after verification".)
- 13 Dec 2026 (written Wikipedia rule applied, before any outcome): all 630 unmapped top-60
  rows (346 articles) classified (`wikipedia_skip_table.csv`); 22 topics pass support
  (source `wiki_rule`: 5 topical — afghanistan_war, depp_heard, david_bowie, muhammad_ali,
  alexandria_ocasio_cortez — and 17 controls), 30 articles added to the hand map as
  already covered. The 17 hand additions (source `wiki`) are kept; under the rule 7 of them
  would be classified differently (README), so Q1–Q3 add a sensitivity run without source
  `wiki` topics. Re-frozen lexicon: 100 topics (77 confirmatory, 23 exploratory). Image
  pairs for the new topics judged in a third blind cue round (`cue3_*`). The validation was
  redone on the final lexicon (round 1, on 78 topics, archived in
  `reports/ch3_extension/validation/round1/`): 8 per topic, 88 near, 88 rest and 8 more
  in-window matches per news_event topic (1,413 captions).
- 13 Dec 2026 (Phase 3, recorded for the verifier; this entry was first dated "14 Dec 2026" by mistake,
  corrected on 13 Dec 2026):
  - Counts: 2,255,867 caption rows in the usable files; 146 rows with no caption text are
    dropped when loading (`ch3x_contests.load_all`), leaving 2,255,721 analysed captions.
    16 topics have source `wiki` (17 hand additions; squid_game failed support).
  - Shared `ch3x_effects.top_share_diffs` SE changed to a pooled proportion (the unpooled SE was
    ~0 when no group caption reached the top and biased the random-effects means; the t-means
    used by the Q2 rule were unaffected). Q2 and Q5 were rerun after the change.
  - Agents' post hoc additions are labelled in their outputs (Q1 confirmatory − controls
    contrast; Q2 tagging of unmatched finalists; Q3 top-bin rating check and 40 bins; Q4 paired
    topical − canon placebo; Q5 "topical without COVID" series). Q1 raised IAAFT surrogates
    from 499 to 1,999 for p-value resolution (no threshold or sample changed).
  - Q4 ran `null_check` on the 366 estimable cartoons (plain, topical, control captions):
    `fit_null_model` fails on contest 850 (one caption with ≥ 20 votes).
- Human check (headline rule superseded by the adjudication entry below) (13 Dec 2026; rules written after reading the workbook's change counts and a
  provisional pooled precision, before any scored output or sensitivity run):
  - Scope: two human reviewers checked the 437 `inwin:<topic>` rows (8 in-window matches per
    news_event topic, 55 topics), in a workbook pre-filled with the LLM label (possible
    anchoring towards the LLM; reviewer names not recorded). Imported with
    `python -m src.scripts.ch3x_human import <workbook>` into `label_check_1/2` and
    `label_check` (agreed label; empty for the 9 rows where the reviewers disagree, left for a
    third human). No human recall, no human check of persistent or control topics: those stay
    LLM-only.
  - A row is correct if its stratum topic is in the human label. The 9 unresolved rows give
    bounds: strict (both reviewers keep the topic; headline, conservative) and lenient (either
    keeps it). Pooled in-window precision uses the same weights as the LLM score (in-window
    tagged count per topic) and is also given unweighted; 95% interval by stratified
    bootstrap over rows within topic (2,000 draws, seed 2026). The LLM labels of the same 437
    rows are scored with the same estimator for comparison. Agreement: Cohen's κ on the full
    label (reviewer 1 vs 2, each vs LLM) and on "topic kept".
  - Sensitivity (post hoc, labelled as such; no threshold was pre-registered): (a) Q3 and Q2
    topical − plain differences divided by the human precision (assumes wrongly tagged
    captions behave like plain ones; a bound, not a correction of recall); (b) Q3 and Q2
    rerun without topics whose strict human precision is < 0.75; (c) without every topic with
    at least one human-rejected match. Outputs in `reports/ch3_extension/validation/human/`.
  - After scoring (post hoc): the sensitivity outputs were written to
    `reports/ch3_extension/validation/human_sensitivity/` (not `human/`). After seeing variant (c) move the Q2
    top-10% difference to about 0, its largest topic was split off: (c) without covid only, and (c) without the
    other topics with covid kept. This decomposition was not planned; it is labelled as such in `sensitivity.csv`.
    No threshold, sample or primary estimate changed.
- Human check, adjudication (13 Dec 2026): the team adjudicated the 9 reviewer disagreements
  in the workbook's `NO_COINCIDEN` sheet (imported by `ch3x_human import`; 0 unresolved rows).
  As planned for a third human, the headline human precision is now the **adjudicated**
  label (`label_check`); strict and lenient stay as bounds of the reviewer disagreement. The
  post hoc sensitivity drop sets are recomputed on the adjudicated label ((b) precision
  < 0.75; (c) at least one adjudicated rejection); the earlier strict-label runs are kept as
  separate rows for transparency. No threshold or estimator changed.
- Post hoc checks after verification (13 Dec 2026; after all outcomes were read, so **post hoc**:
  no decision rule was pre-specified; `src/scripts/ch3x_posthoc.py`, outputs end in `_post_hoc.csv`):
  - Q2 finalists without COVID: the secondary-1 permutation test (same code path, 10,000 draws,
    seed 2026) with `covid` removed from the lexicon (its captions become plain, as in the
    human-check sensitivity) and with covid-matched captions excluded from the pool; also with
    `covid_vaccine` (the Q4/Q5 COVID definition); observed vs expected by regime, epoch and
    P3–P4 vs other epochs (`q2_rating/finalists_no_covid_post_hoc.csv`). Result: 3 topical
    finalists vs 11.7 expected (p = 0.0095) without covid; the finalist deficit does not depend
    on COVID, unlike the top-10% share.
  - Captions in no group: a confirmatory control match plus an exploratory topical match and no
    confirmatory topical match puts a caption in no group of `caption_flags` (not control, not
    exploratory_only, not plain). Counted, not changed: 102 captions (101 with ≥ 20 votes); also the
    news_event topics with no in-window match (chernobyl, david_bowie, muhammad_ali)
    (`topics/group_gaps_post_hoc.csv`).
  - Wording after verification (no number changed): "pre-registered" now reads "pre-specified" in
    the texts (the design is fixed in this file with a dated change log, not in an external
    registry; CSV note columns keep "pre-registered" in that sense); the Q4 confirmation is read
    with its limits (criterion 4 checks test calibration; split votes give the sign only); the
    placebo reading "partial" applies the core grid post hoc (the design gives the placebo no
    decision rule); the Q5 "without COVID" values for P5–P6 come from the post hoc series; low
    recall is described as a limit of scope plus a small dilution (missed topical captions are
    about 2% of the plain group at recall 0.58); `src/scripts/ch3x_validation.py score` now keeps
    the hand-written part of `validation/summary.md` after a marker (not rerun).
