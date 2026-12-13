# Chapter 3 extension: the outside world, 2016–2024

The core Chapter 3 (`reports/ch3_world_report.md`) used only the 22 contests with uniform vote allocation (635–659, Oct 2018–Apr 2019). This extension repeats its three questions on the **whole archive** (378 usable contests, 2,255,721 captions, Feb 2016–Jun 2024), across four ways of collecting votes and seven news epochs. Nothing in the core chapter was changed: the extension imports core functions and writes only to its own files.

- Design (pre-registered, with change log): `docs/ch3_extension_design.md`
- Notebook (reads the saved results, runs in seconds): `notebooks/zhiqian_ch3_extension.ipynb`
- Per-question results and summaries: `reports/ch3_extension/{q1_news,q2_rating,q3_divisive,q4_checks,q5_time}/summary.md`
- Reproduction: section "Reproduce" below.

## Answers in one table

| Question | Answer | Key numbers |
|---|---|---|
| Q1 Do captions follow the news? | **Yes, as a family** of topics; not reliably topic by topic | mean ρ(share, Wikipedia views) 0.314 over 48 confirmatory topics vs rotation-null 95% point 0.062, p = 0.0026; 45/48 positive; no single topic after Holm |
| Q2 Are they better rated? | **No** | top-10% share −0.82 pp [−1.44, −0.20]; 5 topical finalists vs 19.7 expected (p = 0.0013); uniform anchor z ≈ 0 |
| Q3 Are they more divisive? | **Yes**; partly shared by any specific name (placebo: partial) | +0.79 pp extreme votes at equal rating [+0.72, +0.86], 332/366 cartoons; uniform anchor +1.36 pp (core: +1.39) |
| Q4 Does Q3 survive the checks? | **Yes, all 5 pre-registered criteria**; evergreen-names placebo also shows a smaller gap | group-prior null rejects in every regime; replay of adaptive voting: bias ±0.05 pp, no false-positive excess; split votes keep the sign; canon names +0.34 pp |
| Q5 Over time; core reproduced? | Effect smaller after 2020, largely COVID composition; core reproduced exactly | P0–P2 +1.10 to +1.26 pp, P3–P6 +0.43 to +0.53 pp; P3 without COVID +1.19 pp; core data +1.394 pp with the extension code |

## 1. Data and design

**Vote regimes** (from the shape of each contest's vote distribution; 369/378 agree with the file labels): U uniform (510–519, 540, 635–659), A1 mild adaptive (520–558), A2 strong adaptive (559–634, 660–740), A3 floor + boosted top (741–895). Excluded: 591, 592, 599, 600 (corrupted counts); one file per contest.

**Epochs** (breaks in caption vocabulary): P0 2016 campaign (510–552), P1 early Trump (553–643), P2 late Trump (644–699), P3 acute COVID (700–740), P4 vaccines and reopening (741–795), P5 inflation and Ukraine (796–831), P6 AI and pop era (832–895). Epoch and regime overlap (P3 is all A2, P4–P6 all A3), so their differences are descriptive.

**Dates**: New York Sunday submission deadlines; the 95 missing ones recovered from archived New Yorker pages (`data/lexicon/contest_dates_ext.csv`). No usable contest has an interpolated date.

**Wikipedia** (pinned): the *Current Events* portal for 3,104 days (`data/lexicon/current_events_revisions_ext.csv`), the daily top-1000 most-viewed articles and daily views of every topic article with its redirects (`data/lexicon/wikipedia_ext_manifest.csv`; a case-collision bug of the shared cache was worked around; it does not affect any core statistic).

**Lexicon** (`data/lexicon/world_topics_ext_v1.json`, frozen before any vote was read): 100 topics with dates when each counts as current. **Confirmatory** (77): the core topics plus every topic whose Wikipedia article is among an epoch's 60 most-linked news or 60 top trending articles, under one written rule applied to all 630 listed articles (`reports/ch3_extension/topics/`), kept with ≥ 30 captions in ≥ 3 contests. **Exploratory** (23): found only from caption-word bursts; never in a headline. A match outside a topic's dates is neither topical nor plain.

**Drawing-prompted topics**: a (topic, drawing) pair counts as image-prompted when its caption share is ≥ 3× the neighbouring drawings' and a blind LLM reading of the drawing description finds a concrete hook (three rounds, κ 0.72–0.78, decoys judged yes ≤ 3.5%): 204 pairs (`data/lexicon/image_topics_ext_v1.csv`).

**Validation (LLM labels; human check pending)**: 1,413 sampled captions, two blind passes (κ 0.93) and an adjudication pass. In-window precision for the confirmatory topical topics 0.94; any-date precision 0.81; recall ≈ 0.58 (wide interval). Low recall puts some topical captions among the plain ones; if they resemble the tagged ones, this attenuates differences rather than creating them (`reports/ch3_extension/validation/`).

**Samples.** Q3–Q5 use captions with ≥ 20 votes (2,158,419, 95.7%) and cartoons with ≥ 5 topical captions: 366. Q2 ranks all captions with ≥ 2 votes but leaves out 11 low-vote contests where the empirical-Bayes score cannot be estimated: 367 cartoons. The anchor has 23 cartoons everywhere.

**Comparisons** are always within a cartoon (a group vs the plain captions of the same drawing), then summarised over cartoons (t-interval, sign count, random-effects meta-analysis). The clean anchor is the uniform contests 635–659 and 540.

## 2. Q1 — Following the news

Spearman ρ between a topic's caption share per contest and the topic's mean daily Wikipedia views in the submission window, over its news range ± 8 weeks; primary null = all circular shifts of the attention series.

- **Family test (headline)**: 0.314 vs null 95% point 0.062 (p = 0.0026). Same without drawing-prompted contests (0.314), without the hand-added topics (0.325), without hand-mapped promotions (0.311). News events 0.352, persistent topics 0.222.
- **Specific to the topic's own attention**: mismatched pairs give ρ −0.008 (p = 0.001); the lag profile peaks with views from the week before or of submission (0.315/0.314) and falls to 0.162 four weeks later (the association is strongest with attention in the week before or during submission); shares rise after a topic's largest attention peaks (event study p = 0.001; median per-peak rise +0.36, 61% of peaks positive).
- **Per topic**: no topic survives Holm with the primary test (best musk_twitter 0.064). The rotation test is conservative here: shifts of 1–3 days are in the null and barely change weekly means, flooring per-topic p values. Long-running topics such as climate, border_wall, trump_taxes and anti_vax do not track attention (ρ ≤ 0.05).
- **Controls** track their own attention a little (0.082, p = 0.005): film releases are attention events too (the film controls have low LLM precision, so this is a rough reference). Topical topics track about 4× more (post hoc contrast 0.232, p = 0.003).
- Compared with the core (weak, not significant after Holm), the whole archive shows a clear family-level association. It is an association: captions and attention may both follow the same events.

## 3. Q2 — Rating

Share of a cartoon's topical captions in its top 10% (empirical-Bayes score) minus the same share for plain captions; 11 low-vote contests where the score cannot be shrunk are left out (367 cartoons).

- **−0.82 pp [−1.44, −0.20]**: "no higher rating" stands (design rule). Same without low-vote contests (−0.81), without the hand-added topics (−0.81); topical + exploratory −0.37 (interval includes 0).
- **Finalists (615–831)**, chosen by the editors (how far crowd ratings inform that choice is not documented here): 590 of 639 finalists matched to their caption (92%); 5 topical finalists vs 19.7 expected (p = 0.0013).
- **Uniform anchor**: top-10% +1.29 pp (interval includes 0); rating z +0.016 [−0.126, +0.158], as in the core.
- Periods differ (A2/P2 positive, A1/P0 and A3/P4–P6 negative; persistent politics +1.28 pp, news events −2.76 pp): descriptive only, since regime and epoch overlap and adaptive allocation affects shrinkage.

## 4. Q3 — Divisiveness

Extreme-vote share ((funny + not funny)/votes) of topical vs plain captions at equal rating (20 within-cartoon rating bins), captions with ≥ 20 votes (95.7% of captions).

- **All cartoons +0.79 pp [+0.72, +0.86]**, p = 3e-69, 332/366 positive; random effects +0.75. Quadratic adjustment +0.80; vote-weighted bins +1.16.
- **Uniform anchor +1.36 pp** (23/23); core window with the extension groups +1.37.
- **By regime**: U +1.37, A1 +1.25, A2 +0.89, A3 +0.49. **By epoch**: P0–P2 +1.10 to +1.26, P3–P6 +0.43 to +0.53.
- **By kind**: persistent politics +1.41, news events +0.51, persistent issues +0.35; free +0.82, drawing-prompted +0.51; control topics +0.25.
- The gap grows with rating rank (+0.13 pp in the lowest bin, +2.49 pp in the top bin).

## 5. Q4 — Checks

| Pre-registered criterion | Result |
|---|---|
| Pooled mean > 0, p < 0.05 | +0.79 pp, p = 3.4e-69 |
| Uniform anchor positive | +1.36 pp, 23 cartoons |
| Group-prior null rejects (pooled and every regime; model keeps vote totals fixed) | observed excess +0.80 pp (U +1.37, A1 +1.21, A2 +0.90, A3 +0.49), null 95% within ±0.16 pp, p = 0.005 (simulation floor); planted +0.8 pp recovered 91–101% |
| Replay of adaptive allocation: no false-positive excess | lil-KLUCB-like 5.3%, A3-like 4.7%; bias +0.04 / −0.05 pp vs the anchor |
| Split votes keep the sign | +1.00 pp, 100% of replicates (larger than +0.79, as noisier binning on half the votes predicts: read as sign kept) |

Also: label permutation within rating bins p = 0.001; every variant stays positive (p < 1e-6) (strict lexicon +0.80, without Trump +0.53, without COVID +0.95, leave one epoch out +0.70 to +0.86, length-adjusted +0.78, Hessel descriptions only +0.96). **Qualification (placebo: partial)**: plain captions naming evergreen canon figures are also more divisive (+0.34 pp; +0.24 on the anchor), as are pop-culture controls (+0.25 pp; low LLM precision for the film controls). Part of the effect is shared by any specific name; current events divide about 2.4× more (post hoc paired contrast +0.47 pp). As in the core grid this reads as **partial**: Q3 is confirmed as "more divisive than plain captions", and only partly specific to current events.

## 6. Q5 — Time and the core

- **Code check**: on the core data and lexicon v1 the extension estimator gives +1.394 pp, identical to the core per cartoon (max difference 3.5e-18). With the extension lexicon the same window gives +1.37 pp (in this window the result does not depend on lexicon v1's choices); the −0.03 pp is decomposed step by step (`q5_time/core_path_steps.csv`).
- **COVID**: in P3–P4 about 70% of topical captions are about COVID; they are barely more divisive than plain captions (+0.23 pp) and 0.73 pp less than other topical captions. P3 without COVID: +1.19 pp, like P0–P2, within the same regime (A2).
- **After 2021 (all A3)** a smaller decline remains without COVID (+0.84, +0.69, +0.51 pp in P4–P6). It coincides with both the A3 regime and a new news era; the A3-like replay gives a ratio of 0.97 (no attenuation), so allocation mechanics do not explain it in the replay. Descriptive.
- **Composition**: topical captions are 2–3.4% of submissions before 2020, 5.4% in P3 (COVID), 1.7% in P6; the leading topics move from Trump and elections to COVID, then climate, AI and inflation.

## What we do not claim

Random vote assignment outside the uniform contests; that weighting removes adaptive selection; causal effects of news; that LLM labels equal human validation. Regime and epoch differences are descriptive. Post hoc additions are labelled in each folder; every decision after the design is in its change log (including a pooled-SE fix in the shared Q2 estimator and the IAAFT surrogate count raised for p-value resolution).

## Reproduce

From the repository root, with the course data in `data/raw/` (Python: the project environment; no package installs):

```bash
python -m src.scripts.ch3x_contests                # contest table (7 s)
python -m src.scripts.ch3x_news --download --resolve --contests --revisions   # Wikipedia news (hours; cached)
python -m src.scripts.ch3x_trends --download top && python -m src.scripts.ch3x_trends --download pageviews && python -m src.scripts.ch3x_trends
python -m src.scripts.ch3x_topics                  # caption-burst candidates
python -m src.scripts.ch3x_freeze                  # frozen lexicon (7 min)
python -m src.scripts.ch3x_build tags && python -m src.scripts.ch3x_build tags --variant strict
python -m src.scripts.ch3x_build image-candidates && python -m src.scripts.ch3x_build captions
python -m src.scripts.ch3x_validation score        # LLM labels are saved; sampling: `sample`
python -m src.scripts.ch3x_q1_news --download && python -m src.scripts.ch3x_q1_news   # ~30 + 53 min
python -m src.scripts.ch3x_q2_rating               # 18 s
python -m src.scripts.ch3x_q3_divisive             # 30 s
python -m src.scripts.ch3x_q4_checks               # 32 min
python -m src.scripts.ch3x_q5_time                 # 25 s
```

The LLM judgements (drawing hooks, validation labels) are saved files with their instructions (`docs/ch3_extension_validation_prompt.md`, `reports/ch3_extension/image/agreement.md`); they are inputs, not recomputed.

*LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work.*
