# Chapter 3 extension: the outside world, 2016–2024

The core Chapter 3 (`reports/ch3_world_report.md`) used only the 22 contests with uniform vote allocation (635–659, Oct 2018–Apr 2019). This extension repeats its three questions on the **whole archive** (378 usable contests, 2,255,721 captions, submission deadlines Feb 2016–May 2024; Wikipedia views to Jun 2024), across four ways of collecting votes and seven news epochs. Nothing in the core chapter was changed: the extension imports core functions and writes only to its own files. The uniform anchor (23 cartoons, 22 of them the core's contests) reproduces a known result; the new evidence is the other 355 contests, 345 of them with adaptive vote allocation.

- Design (pre-specified before any outcome was read, with a dated change log; not registered externally, so "pre-specified" means "fixed in the repository's design file first"; some CSV note columns say "pre-registered" in this sense): `docs/ch3_extension_design.md`
- Notebook (reads the saved results, runs in seconds): `results.ipynb`, Chapter 3, part "Nine years: 378 contests, 2016–2024"
- Per-question results and summaries: `reports/ch3_extension/{q1_news,q2_rating,q3_divisive,q4_checks,q5_time}/summary.md`
- Reproduction: section "Reproduce" below.

## Answers in one table

| Question | Answer | Key numbers |
|---|---|---|
| Q1 Do captions follow the news? | **Yes, as a family** of topics; not reliably topic by topic | mean ρ(share, Wikipedia views) 0.314 over 48 confirmatory topics vs rotation-null 95% point 0.062 (p = 0.0026, near its resolution floor); 45/48 positive; no single topic after Holm |
| Q2 Are they better rated? | **Not higher** (robust); the significantly *lower* top-10% share depends on COVID composition (post hoc); the finalist deficit does not (post hoc) | top-10% share −0.82 pp [−1.44, −0.20]; without covid (human-check sensitivity, post hoc) −0.17 [−0.88, +0.55] pp, without the 9 topics with an adjudicated human rejection −0.03 [−0.77, +0.72] pp; 5 topical finalists vs 19.7 expected (p = 0.0013), without covid 3 vs 11.7 (p = 0.0095, post hoc); uniform anchor z ≈ 0 |
| Q3 Are they more divisive? | **Yes**, mostly through political references; partly shared by any specific name (placebo: partial) | +0.79 pp extreme votes at equal rating [+0.72, +0.86], 332/366 cartoons; uniform anchor +1.36 pp (core: +1.39); persistent politics +1.41 pp, without Trump captions +0.53 pp |
| Q4 Does Q3 survive the checks? | **Passes all 5 pre-specified checks, with limits** (the label-permutation replay checks test calibration; split votes give the sign only); evergreen-names placebo also shows a smaller gap | group-prior null rejects in every regime; replay of adaptive voting with real labels: bias ±0.05 pp; split votes keep the sign; canon names +0.34 pp |
| Q5 Over time; core reproduced? | Smaller after 2020: in 2020 (P3) explained by COVID composition; from 2021 (A3) a smaller decline remains without COVID (post hoc series; regime and era confounded, descriptive). Core reproduced exactly | P0–P2 +1.10 to +1.26 pp, P3–P6 +0.43 to +0.53 pp; without COVID P3 +1.19, P4 +0.84 pp (planned COVID rows), P5 +0.69, P6 +0.51 pp (post hoc series); core data +1.394 pp with the extension code |

## 1. Data and design

**Vote regimes** (documented allocation blocks; a check rule on the shape of each contest's vote distribution agrees for 369/378): U uniform (510–519, 540, 635–659), A1 mild adaptive (520–558), A2 strong adaptive (559–634, 660–740), A3 floor + boosted top (741–895). Excluded: 591, 592, 599, 600 (corrupted counts); one file per contest.

**Epochs** (breaks in caption vocabulary): P0 2016 campaign (510–552), P1 early Trump (553–643), P2 late Trump (644–699), P3 acute COVID (700–740), P4 vaccines and reopening (741–795), P5 inflation and Ukraine (796–831), P6 AI and pop era (832–895). Epoch and regime overlap (P3 is all A2, P4–P6 all A3), so their differences are descriptive.

**Dates**: New York Sunday submission deadlines; the 95 missing ones recovered from archived New Yorker pages (`data/lexicon/contest_dates_ext.csv`). No usable contest has an interpolated date.

**Wikipedia** (pinned): the *Current Events* portal for 3,104 days (`data/lexicon/current_events_revisions_ext.csv`), the daily top-1000 most-viewed articles and daily views of every topic article with its redirects (`data/lexicon/wikipedia_ext_manifest.csv`; a case-collision bug of the shared cache was worked around; it does not affect any core statistic).

**Lexicon** (`data/lexicon/world_topics_ext_v1.json`, frozen before any vote was read): 100 topics with dates when each counts as current. **Confirmatory** (77): the core topics plus every topic whose Wikipedia article is among an epoch's 60 most-linked news or 60 top trending articles, under one written rule applied to all 630 unmapped top-60 rows (346 articles; `reports/ch3_extension/topics/`), kept with ≥ 30 captions in ≥ 3 contests. **Exploratory** (23): found only from caption-word bursts; never in a headline. A match outside a topic's dates is neither topical nor plain. Three confirmatory news_event topics (chernobyl, david_bowie, muhammad_ali) have no match inside their dates. **Group gap (post hoc count)**: 102 captions (101 with ≥ 20 votes; 0.005%) have a confirmatory control match plus an exploratory topical match and no confirmatory topical match, so they belong to no group (not control, which requires no other topic; not exploratory-only, since a control match is confirmatory) and drop out of every comparison; 41 of them count in the `topical_all` variant (`reports/ch3_extension/topics/group_gaps_post_hoc.csv`). Negligible.

**Drawing-prompted topics**: a (topic, drawing) pair counts as image-prompted when its caption share is ≥ 3× the neighbouring drawings' and a blind LLM reading of the drawing description finds a concrete hook (three rounds, κ 0.72–0.78, decoys judged yes ≤ 3.5%): 204 pairs (`data/lexicon/image_topics_ext_v1.csv`).

**Validation (LLM labels; human check of news_event precision)**: 1,413 sampled captions, two blind LLM passes (κ 0.93) and an adjudication pass. In-window precision for the confirmatory topical topics 0.94; any-date precision 0.81; recall ≈ 0.58 (wide interval) (`reports/ch3_extension/validation/`). Low recall mostly limits the **scope**: the results describe captions that name a topic explicitly. Because topical captions are only 1.7–5.4% of an epoch's captions, the missed ones make up about 2% of the plain group at recall 0.58 (1–4% by epoch; at most about 8% at the interval's lower end, 0.39), so if they resemble the tagged ones they shrink topical-vs-plain gaps by only that fraction. Precision errors dilute more and are bounded by the human-check disattenuation below (Q3 +0.79 → at most +0.88 pp). A miss rate that is constant over time leaves a rank correlation (Q1) unchanged. **Human check**: two reviewers checked 437 in-window matches of the 55 news_event topics, their 9 disagreements adjudicated by the team: in-window precision 0.975 [0.961, 0.986] unweighted, 0.926 [0.806, 0.995] weighted by tagged count (reviewer bounds strict–lenient 0.966–0.980 / 0.925–0.927; LLM on the same rows 0.982 / 0.984); reviewer κ 0.979. Persistent and control topics and recall stay LLM-only; 46.3% of the confirmatory topical captions have no human-checked topic. In particular persistent politics (the largest Q3 component) and the persistent topics with the lowest LLM in-window precision (trump_taxes 0.50, anti_vax 0.50, north_korea 0.63) are LLM-validated only; the human check covers 55 of the 58 news_event topics (the other 3 have no in-window match) (section "Human check" below).

**Samples.** Q3–Q5 use captions with ≥ 20 votes (2,158,419, 95.7%) and cartoons with ≥ 5 topical captions: 366. Q2 ranks all captions with ≥ 2 votes but leaves out 11 low-vote contests where the empirical-Bayes score cannot be estimated: 367 cartoons. The anchor has 23 cartoons everywhere.

**Comparisons** are always within a cartoon (a group vs the plain captions of the same drawing), then summarised over cartoons (t-interval, sign count, random-effects meta-analysis). The clean anchor is the uniform contests 635–659 and 540. The very small p-values treat cartoons as independent, although cartoons of the same epoch share news and allocation; the sign counts and the leave-one-epoch-out variants are given next to them because they do not need that assumption.

## 2. Q1 — Following the news

Spearman ρ between a topic's caption share per contest and the topic's mean daily Wikipedia views in the submission window, over its news range ± 8 weeks (the whole archive for persistent topics and controls); primary null = all circular shifts of the attention series within that range (not within an epoch). For persistent topics and controls ρ's size therefore also includes slow co-trends over the years, not only week-to-week tracking.

- **Family test (headline)**: 0.314 vs null 95% point 0.062 (p = 0.0026; shifts of a few days barely change the alignment, so pooled p-values sit near their resolution floor: read the mean ρ against the null 95% point rather than the p). Same without drawing-prompted contests (0.314), without the hand-added topics (0.325), without hand-mapped promotions (0.311). News events 0.352, persistent topics 0.222.
- **Specific to the topic's own attention**: mismatched pairs give ρ −0.008 (p = 0.001); the lag profile peaks with views from the week before or of submission (0.315/0.314) and falls to 0.162 four weeks later (the association is strongest with attention in the week before or during submission); shares rise after a topic's largest attention peaks (event study p = 0.001; median per-peak rise +0.36, 61% of peaks positive).
- **Per topic**: no topic survives Holm with the primary test (best musk_twitter 0.064). The rotation test is conservative here: shifts of 1–3 days are in the null and barely change weekly means, flooring per-topic p values. With the secondary IAAFT null plus Holm 8 topics pass, but only after the surrogates were raised from 499 to 1,999 post-run: secondary, not per-topic evidence. Long-running topics such as climate, border_wall, trump_taxes and anti_vax do not track attention (ρ ≈ 0.05 or below).
- **Controls** track their own attention a little (0.082, p = 0.005): film releases are attention events too (the film controls have low LLM precision, so this is a rough reference). Topical topics track about 4× more (post hoc contrast 0.232, p = 0.003).
- Compared with the core pilot (22 contests: news events mean ρ 0.39, pooled p = 0.014 uncorrected and fragile; no topic after Holm), the whole archive shows a clear family-level association. It is an association: captions and attention may both follow the same events.

## 3. Q2 — Rating

Share of a cartoon's topical captions in its top 10% (empirical-Bayes score) minus the same share for plain captions; 11 low-vote contests where the score cannot be shrunk are left out (367 cartoons).

- **Not higher: −0.82 pp [−1.44, −0.20]**; "no higher rating" stands (design rule). Same without low-vote contests (−0.81), without the hand-added topics (−0.81); topical + exploratory −0.37 (interval includes 0).
- **Finalists (615–831)**, chosen by the editors (how far crowd ratings inform that choice is not documented here): 590 of 639 finalists matched to their caption (92%); 5 topical finalists vs 19.7 expected (p = 0.0013). **Without COVID (post hoc)** the deficit remains: covid removed from the lexicon (its captions become plain) 3 vs 11.7 expected, p = 0.0095; covid-matched captions excluded 3 vs 11.5, p = 0.0105; covid and covid_vaccine removed 3 vs 10.8, p = 0.014. Without covid, P3–P4 give 1 vs 4.5 and the other epochs 2 vs 7.2 (`q2_rating/finalists_no_covid_post_hoc.csv`; same permutation test, 10,000 draws, seed 2026).
- **Uniform anchor**: top-10% +1.29 pp (interval includes 0); rating z +0.016 [−0.126, +0.158], as in the core.
- **Human check (post hoc)**: "no higher rating" holds in every variant, but the significant negative top-10% share depends on COVID: without covid −0.17 [−0.88, +0.55] pp, p = 0.64; without the other 8 topics with an adjudicated rejection, covid kept, −0.70 [−1.33, −0.07] pp, p = 0.031 (section "Human check"). This is composition, not mis-tagging: COVID captions rank low (P3–P4, COVID vs other topical captions −1.92 pp in the top-10% share, `q5_time/covid.csv`), and dividing by the human precision keeps −0.84 to −0.91 pp.
- Periods differ (A2/P2 positive, A1/P0 and A3/P4–P6 negative; persistent politics +1.28 pp, news events −2.76 pp): descriptive only, since regime and epoch overlap and adaptive allocation affects shrinkage.

## 4. Q3 — Divisiveness

Extreme-vote share ((funny + not funny)/votes) of topical vs plain captions at equal rating (20 within-cartoon rating bins), captions with ≥ 20 votes (95.7% of captions).

- **All cartoons +0.79 pp [+0.72, +0.86]**, p = 3e-69 (assumes independent cartoons), 332/366 positive (309/343 outside the anchor); leave one epoch out +0.70 to +0.86; random effects +0.75. Quadratic adjustment +0.80; vote-weighted bins +1.16.
- **Uniform anchor +1.36 pp** (23/23); core window with the extension groups +1.37.
- **By regime**: U +1.37, A1 +1.25, A2 +0.89, A3 +0.49. **By epoch**: P0–P2 +1.10 to +1.26, P3–P6 +0.43 to +0.53.
- **By kind**: persistent politics +1.41, news events +0.51, persistent issues +0.35; free +0.82, drawing-prompted +0.51; control topics +0.25.
- **Concentrated in politics**: persistent politics stays at +1.13 to +1.75 pp in every epoch, while news events fall from +0.78 to +1.00 (P0–P2) to +0.30 to +0.38 (P3–P6); without Trump captions the pooled gap is +0.53 pp (Q4 variants).
- The gap grows with rating rank (+0.13 pp in the lowest bin, +2.49 pp in the top bin).

## 5. Q4 — Checks

| Pre-specified criterion | Result |
|---|---|
| Pooled mean > 0, p < 0.05 | +0.79 pp, p = 3.4e-69 |
| Uniform anchor positive | +1.36 pp, 23 cartoons |
| Group-prior null rejects (pooled and every regime; model keeps vote totals fixed) | observed excess +0.80 pp (U +1.37, A1 +1.21, A2 +0.90, A3 +0.49), null 95% within ±0.16 pp, p = 0.005 (simulation floor); planted +0.8 pp recovered 91–101% |
| Replay of adaptive allocation: no false-positive excess (labels shuffled after the replay) | lil-KLUCB-like 5.3%, A3-like 4.7% (checks the t-test's calibration; see limits) |
| Split votes keep the sign | +1.00 pp, 100% of replicates (read for the sign only; see limits) |

**Passes all five pre-specified checks, with these limits.** (i) Criterion 4 shuffles the labels after the replay, so it checks the calibration of the t-test, not allocation bias. The informative replay checks are the real-label replay (bias +0.04 / −0.05 pp vs the anchor) and the null-count replays (counts from the group-prior null, real labels: false-positive rate 5.0% for both allocators, but only 20 runs per allocator, so resolved to about 5%). The lil-KLUCB-like replay does not fully reproduce A2's skew (Gini 0.42 vs 0.50 in real A2 contests). (ii) Split votes are read for the sign only: on null data the split estimator is biased upward for groups rated below plain (core placebo `reports/ch3_checks/placebo/split_null_bias.csv`: canon +0.16 pp), and topical captions reach the top 10% slightly less often than plain ones (Q2), so the split +1.00 pp is not independent evidence of size.

Also: label permutation within rating bins p = 0.001; every variant stays positive over all cartoons (p < 1e-6) (strict lexicon +0.80, without Trump +0.53, without COVID +0.95, leave one epoch out +0.70 to +0.86, length-adjusted +0.78, Hessel descriptions only +0.96). **Qualification (placebo: partial)**: naming any specific thing draws slightly fewer lukewarm votes (canon names +0.34 pp overall, +0.24 on the uniform anchor; controls +0.25, low LLM precision for the film controls). Current-events captions draw more: about 6× the canon gap on the anchor and about 2.4× overall (post hoc paired contrast: +1.14 and +0.47 pp); most of the excess comes from political references (persistent politics +1.41 pp, stable across epochs; news events +0.51, about +0.3 after 2020). Applying the core grid (post hoc; the design gives the placebo no decision rule) this reads as **partial**: Q3 is confirmed as "more divisive than plain captions", and only partly specific to current events.

## 6. Q5 — Time and the core

- **Code check**: on the core data and lexicon v1 the extension estimator gives +1.394 pp, identical to the core per cartoon (max difference 3.5e-18). With the extension lexicon the same window gives +1.37 pp (in this window the result does not depend on lexicon v1's choices); the −0.03 pp is decomposed step by step (`q5_time/core_path_steps.csv`).
- **COVID**: in P3–P4 about 70% of topical captions are about COVID; they are barely more divisive than plain captions (+0.23 pp) and 0.73 pp less than other topical captions. P3 without COVID: +1.19 pp, like P0–P2, within the same regime (A2): the 2020 decline largely disappears when COVID captions are excluded. COVID captions also rank low (Q2: −1.92 pp vs other topical captions in the top-10% share, P3–P4), which is what makes Q2's negative depend on COVID.
- **From 2021 (P4, all A3)** a smaller decline remains without COVID: +0.84 pp in P4 (planned COVID row), +0.69 and +0.51 pp in P5–P6 (post hoc series). Persistent politics stays at +1.13 to +1.75 pp in every epoch; the decline is in news events and issues. It coincides with both the A3 regime and a new news era (confounded); the A3-like replay gives a ratio of 0.97 (no attenuation), so allocation mechanics do not explain it in the replay. Descriptive.
- **Composition**: topical captions are 2–3.4% of submissions before 2020, 5.4% in P3 (COVID), 1.7% in P6; the leading topics move from Trump and elections to COVID, then climate, AI and inflation.

## Human check of the lexicon

Two human reviewers checked the 437 in-window matches sampled for the 55 news_event topics (up to 8 per topic) in a workbook pre-filled with the LLM label (reviewer names not recorded); the team adjudicated the 9 rows where their labels differ (0 unresolved). Adjudicated in-window precision (headline): **0.975 [0.961, 0.986]** unweighted, **0.926 [0.806, 0.995]** weighted by tagged count; confirmatory news_event topics 0.968 [0.946, 0.986] / 0.904 [0.748, 0.994]. The reviewer disagreement bounds it between strict (both keep the topic: 0.966 / 0.925) and lenient (either keeps it: 0.980 / 0.927). The LLM labels of the same rows give 0.982 / 0.984. Agreement: reviewers κ 0.979, adjudicated label vs LLM κ 0.986 (full label). `covid` carries 46.0% of the weight and one covid match rejected by both reviewers drives the weighted value (without covid, post hoc: 0.970 [0.936, 0.994]). Weakest topics: ukraine_war 0.625 (the LLM agrees) and kavanaugh 0.875 (strict 0.625, lenient 1.000). Not covered: persistent politics (the largest Q3 component), the persistent topics with the lowest LLM precision (trump_taxes 0.50, anti_vax 0.50, north_korea 0.63) and the 3 news_event topics without in-window matches (55 of 58 news_event topics checked). Details: `reports/ch3_extension/validation/human/`.

**Sensitivity (post hoc; no threshold was pre-specified).** Q2 and Q3 rerun without the checked topics that look weak (`remove`: the topic leaves the lexicon and its captions become plain if nothing else matches; excluding the matched captions instead changes estimates by ≤ 0.02 pp), and the differences divided by the human precision (a bound that assumes wrong matches behave like plain captions). Drop sets and precision use the adjudicated label; the earlier strict-label runs ((b) kavanaugh and ukraine_war; (c) 11 topics) are kept in the files and change no conclusion. The covid / other split of (c) was added after seeing the strict (c) result.

| Variant (post hoc) | Q3 all cartoons (pp) | Q3 uniform anchor (pp) | Q2 top 10% (pp) |
|---|---|---|---|
| Baseline (published) | +0.79 [+0.72, +0.86] | +1.36 [+1.05, +1.67] | −0.82 [−1.44, −0.20], p = 0.0092 |
| (b) without topics with adjudicated precision < 0.75 (ukraine_war) | +0.79 [+0.72, +0.86] | +1.36 [+1.05, +1.67] | −0.80 [−1.42, −0.18], p = 0.012 |
| (c) without the 9 topics with ≥ 1 adjudicated rejection | +0.96 [+0.89, +1.04] | +1.38 [+1.06, +1.69] | −0.03 [−0.77, +0.72], p = 0.94 |
| (c) decomposition: without covid only | +0.93 [+0.86, +1.01] | +1.36 [+1.05, +1.67] | −0.17 [−0.88, +0.55], p = 0.64 |
| (c) decomposition: without the other 8 topics, covid kept | +0.81 [+0.74, +0.88] | +1.38 [+1.06, +1.69] | −0.70 [−1.33, −0.07], p = 0.031 |
| (a) divided by the human precision (bound) | +0.81 to +0.88 | +1.39 to +1.50 | −0.91 to −0.84 |

Q3 stands in every variant. Q2 "no higher rating" stands (no interval above 0), but the significantly negative top-10% share does not survive dropping covid; the pre-specified `topical_all` variant (−0.37 pp [−0.98, +0.24]) already included 0. Files: `reports/ch3_extension/validation/human_sensitivity/`.

## What we do not claim

Random vote assignment outside the uniform contests; that weighting removes adaptive selection; causal effects of news; that LLM labels equal human validation. The validation is now partly human: the human check covers only the in-window precision of the news_event topics; persistent and control topics, and recall, remain LLM-validated only, and the reviewers saw the LLM label. Regime and epoch differences are descriptive. Very small p-values treat cartoons as independent; sign counts and leave-one-epoch-out runs are the safer reading. Post hoc additions are labelled in each folder; every decision after the design is in its change log (including a pooled-SE fix in the shared Q2 estimator, the IAAFT surrogate count raised for p-value resolution, and the post hoc checks after verification: finalists without COVID, captions in no group).

## Reproduce

Follow the [setup guide](../docs/reproduction.md#chapter-3-checks-and-extension) first. Run these commands from the repository root to regenerate the extension. The reviewed labels are already in `data/lexicon/validation_ext_sample.csv`.

```bash
python -m src.scripts.ch3x_contests                # contest table (7 s)
python -m src.scripts.ch3x_news --download --resolve --contests --revisions   # Wikipedia news (hours; cached)
python -m src.scripts.ch3x_trends --download top && python -m src.scripts.ch3x_trends --download pageviews && python -m src.scripts.ch3x_trends
python -m src.scripts.ch3x_topics                  # caption-burst candidates
python -m src.scripts.ch3x_freeze                  # frozen lexicon (7 min)
python -m src.scripts.ch3x_build tags && python -m src.scripts.ch3x_build tags --variant strict
python -m src.scripts.ch3x_build image-candidates && python -m src.scripts.ch3x_build captions
python -m src.scripts.ch3x_validation score        # LLM labels are saved; sampling: `sample`
python -m src.scripts.ch3x_human score             # human check -> validation/human/ (5 s)
python -m src.scripts.ch3x_human_sensitivity       # post hoc Q2/Q3 sensitivity -> validation/human_sensitivity/ (~1.5 min)
python -m src.scripts.ch3x_q1_news --download && python -m src.scripts.ch3x_q1_news   # ~30 + 53 min
python -m src.scripts.ch3x_q2_rating               # 18 s
python -m src.scripts.ch3x_q3_divisive             # 30 s
python -m src.scripts.ch3x_q4_checks               # 32 min
python -m src.scripts.ch3x_q5_time                 # 25 s
python -m src.scripts.ch3x_posthoc finalists && python -m src.scripts.ch3x_posthoc gaps   # post hoc checks (45 s + 5 s)
```

The LLM judgements (drawing hooks, validation labels) are saved files with their instructions (`docs/ch3_extension_validation_prompt.md`, `reports/ch3_extension/image/agreement.md`); they are inputs, not recomputed.

*LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work.*
