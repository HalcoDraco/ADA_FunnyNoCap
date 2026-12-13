# Chapter 3 story: do captions about the outside world win?

*A guide for the website and the merge with Chapters 1–2: each step asks a question, gives the finding and says why we took the next step. Methods and all numbers: `reports/ch3_world_report.md` (core) and `reports/ch3_extension_report.md` (extension).*

## Chapter 3 in 30 seconds

Some captions joke about the news (Trump, the shutdown, Brexit, COVID, AI chatbots). Do these **topical** captions do better than captions about the drawing alone? We tested 22 contests (Oct 2018–Apr 2019) where every caption got about the same number of votes, then 378 contests from 2016 to 2024 (2.26 million captions). Four findings hold:

1. **People write about the news.** As a group, topics are joked about more when more people read about them on Wikipedia.
2. **Topical captions are not rated higher** by the crowd.
3. **The editors rarely pick them as finalists:** 5 topical finalists where about 20 were expected; 3 where about 12 were expected without COVID captions (post hoc).
4. **They divide the crowd.** At the same average rating they get more "funny" and "not funny" votes and fewer lukewarm "somewhat funny" ones, mostly through political references.

**Take-away: a topical joke is a high-variance bet. It splits the room, and it rarely wins.** All of these are associations, not causes.

## Words used throughout

- **Plain caption**: one that names none of our topics.
- **Extreme-vote share** = (funny + not funny) / all votes. **Divisive** = a higher extreme-vote share than another caption with the same average rating: fewer voters sit on the fence.
- **pp** (percentage points): differences in the extreme-vote share, e.g. 85.4% instead of 84.0% is +1.4 pp.
- **At equal rating (matched comparison)**: the extreme-vote share depends strongly on the rating, so a topical caption is compared only with plain captions **of the same cartoon in the same rating band** (20 bands of 5% each). Gaps are averaged within each cartoon, then over cartoons.
- **Voting regime**: how the contest chose which captions to show each voter. In **uniform** contests every caption is shown about equally often; **adaptive** contests show promising captions more often.
- **Anchor**: the 23 uniform contests: the 22 core contests (2018–19) plus #540 (Oct 2016). They are our cleanest reference.
- **Epoch**: a news era (for example "acute COVID", 2020), defined from shifts in the words captions use.
- **Post hoc**: added after seeing the results; weaker evidence than the planned tests.

## 1. The question

Chapters 1–2 looked inside the caption. Chapter 3 looks *outside*: does it pay to name a politician, a scandal or the week's headline? Late-night shows live on topical humour, but the joke needs the reader to know the news, and politics can alienate half the audience. The answer could go either way.

→ **Next step because…** before we can compare topical and plain captions, we need a reliable way to find the topical ones.

## 2. The core test: 22 contests with uniform voting

### 2.1 Finding topical captions

We took the topics from the news itself (Wikipedia's *Current events* portal and most-viewed pages, crossed with frequent caption words): a **20-topic word list (lexicon)** of news events (shutdown, Brexit, Marie Kondo…), persistent politics (Trump, Mueller/Russia…), persistent issues (climate, #MeToo) and 3 non-news controls (Game of Thrones, dating apps, Amazon). The list was **frozen** before any rating was read. Two people then labelled 877 sampled captions blind to the list's tags, agreeing almost perfectly (κ = 0.99; 1 = perfect). Against their labels the list is right **94% of the time** when it tags a caption (precision 0.94) and finds about **86%** of the topical captions (recall 0.86). The recall is optimistic, since the list was tuned on the same sample, and could be as low as about 0.5.

**Topical captions are rare (2.6% of 137,879 captions), and about half of them (54%) are prompted by the drawing itself**, for example a paper shredder that invites Mueller and Trump jokes (#647). We therefore always also check the "free" topical captions, the ones the drawing did not prompt.

→ **Next step because…** once we can find them, we can ask whether the crowd treats them differently.

### 2.2 Are they rated higher? No detectable difference

Within each cartoon we compared the average rating of topical and plain captions, in standard deviations (SD) of that cartoon's ratings. **The topical − plain gap is +0.06 SD (95% confidence interval −0.08 to +0.20), and topical captions come out ahead in only 11 of 22 cartoons: no detectable difference.**

Figure: `reports/figures/ch3_c_z_by_cartoon.png`

→ **Next step because…** an average can hide a split crowd. If some voters love a joke and others hate it, the mean stays the same while the votes spread out.

### 2.3 Are they more divisive? Yes, in every cartoon

The extreme-vote share is almost a function of the rating (rank correlation −0.85), hence the comparison at equal rating. **At the same rating, topical captions get +1.4 pp more extreme votes, in 22 of 22 cartoons.** With the average held fixed, the extra extreme votes must split about equally between "funny" and "not funny", so "somewhat funny" shrinks by the full 1.4 pp.

Figure: `reports/figures/ch3_c_polarization.png`

We then tested the obvious alternatives:
- *Same votes used twice?* Rating from one random half of each caption's votes, extreme share from the other half: still +1.4 pp.
- *A quirk of the method?* 200 simulated data sets with no topical effect give 0.0 and never reach the observed value; a planted +1.4 pp effect is recovered.
- *A few cartoons, Trump, loose tagging?* Without the three cartoons holding most topical captions +1.5 pp (19 of 19); without Trump captions +1.0 pp (21 of 22); stricter word list +1.4 pp (22 of 22).
- *Which topics?* The gap is largest for **persistent politics (+1.8 pp, 22 of 22)**, then news events (+1.2 pp, 18 of 20), then persistent issues (+0.5 pp).

Figure: `reports/ch3_checks/ch3_polarization_checks.png`

*Placebo: does naming any specific thing do this?* Captions that name evergreen references that are not news (myths, fairy tales, classic films) show a small but real gap of **+0.24 pp (95% CI 0.06–0.42), about a sixth of the topical one**. So most of the gap is not just "naming something": it sits in political and dated-news references. This placebo contains almost no politics, so it cannot tell "current" apart from "political".

Figure: `reports/ch3_checks/placebo/ch3_placebo_check.png`

→ **Next step because…** if these captions really are about the news, their share should rise and fall with public attention.

### 2.4 Do captions follow the news? Only weakly, as a family

We compared each topic's weekly caption share with the Wikipedia views of its article, against a "null" (a reference with no real link) made by shifting the view series in time. **The five testable news events co-move with attention only as a family (average correlation 0.39, p = 0.014 before correction for multiple tests, and fragile: leaving out one topic raises it to 0.08–0.10). No single topic passes after correction.** Other January-peaking series fit about as well: captions follow the season's news cycle, not each topic.

### What the core suggests, and why it is not enough

**Writing about the news does not earn more points, but it divides the crowd.** Yet this is one season of 22 contests, dominated by Trump, with a weak attention test.

→ **Next step because…** the full archive (2016–2024) can test whether the pattern holds across many more contests, news eras and topics.

## 3. Extending to 2016–2024: why it is hard and what we built

The archive has **378 usable contests and 2,255,721 captions** (Feb 2016–May 2024). Two things make it harder than the core:

1. **Votes are not uniform.** Most contests used adaptive voting; we identified **four regimes**: U uniform, A1 mild adaptive, A2 strong adaptive, A3 a guaranteed minimum for every caption plus extra votes for the top. *Why it matters:* a caption's later votes depend on its early ratings, which could bias any comparison.
2. **The news changes.** We defined **seven epochs**: P0 2016 campaign, P1–P2 Trump years, P3 acute COVID (2020), P4 vaccines and reopening, P5 inflation and Ukraine, P6 AI and pop culture (2023–24). *Why it matters:* regimes and epochs overlap (P3 is all A2, P4–P6 are all A3), so differences between them can only be described, not attributed.

What we built:
- **A dated 100-topic word list** from each epoch's most-linked and most-viewed Wikipedia news articles, frozen before any vote was read. A topic counts only **in-window**, i.e. while it is news ("the president" means Trump only from 20 Jan 2017 to 19 Jan 2021). The 77 topics chosen by a fixed rule are the **confirmatory** ones used in the tests.
- **Validation.** Language-model (LLM) labels of 1,413 sampled captions: in-window precision 0.94, recall about 0.58. Two human reviewers then checked 437 in-window matches of the 55 news-event topics: **precision 0.93 to 0.98** (0.926 weighting each topic by its size, 0.975 counting each checked caption equally). *Scope limits:* with recall about 0.58 the results describe captions that **name a topic explicitly**; the human check covers news-event precision only.
- **Checks against adaptive voting:** a simulated null with no extra divisiveness that keeps each caption's vote count, and replays that re-run the anchor's votes the way the adaptive algorithms would.
- **A code check:** on the core data, the extension's code reproduces the core result exactly (**+1.394 pp**).

Figure: `reports/ch3_extension/q5_time/q5_topical_share.png`

→ **Next step because…** with these tools in place, we can ask the core questions again across nine years.

## 4. What we observed, 2016–2024

### Q1. Do captions follow the news? Yes, as a family

**Across the 48 testable confirmatory topics (enough captions and contests to test), a topic's caption share follows its own Wikipedia attention: average correlation 0.31, against 0.06 for the 95% point of the no-link null, and positive for 45 of 48 topics.** The link is strongest with attention in the week before or during submission, and it vanishes (−0.01) when a topic's shares are paired with another topic's views. No single topic passes after correction, and for long-running topics part of the link is slow trends over the years. Captions and attention may simply follow the same events.

Figure: `reports/ch3_extension/q1_news/fig_lag_profile.png`

→ **Next step because…** people clearly write about the news. Does it pay off?

### Q2. Do they win? No, and least of all with the editors

- **Crowd ratings:** topical captions are **not more likely to reach a cartoon's top 10%**: their share there is 0.82 pp *lower* than that of plain captions (95% CI −1.44 to −0.20). That lower share depends on COVID composition (COVID captions rank low): without them the gap is −0.17 pp (CI −0.88 to +0.55; post hoc). On the anchor the rating gap is about zero, as in the core.
- **Editors' finalists (contests 615–831):** **only 5 topical finalists against 19.7 expected if finalists were drawn at random from each contest's captions (p = 0.0013), and still 3 against 11.7 without COVID captions (p = 0.0095; post hoc).** This is the clearest "no" in the chapter. How far the editors use the crowd's ratings is not documented.

Figure: `reports/ch3_extension/q2_rating/fig_finalists.png`

→ **Next step because…** in the core, the real difference was in how the crowd splits, not in the average. Does that hold across nine years?

### Q3. Are they more divisive? Yes, everywhere

**At equal rating, topical captions get +0.79 pp more extreme votes (95% CI +0.72 to +0.86), positive in 332 of 366 cartoons and in every regime and epoch, and +1.36 pp on the uniform anchor (core: +1.39).** By regime: U +1.37, A1 +1.25, A2 +0.89, A3 +0.49 pp.

Figure: `reports/ch3_extension/q3_divisive/fig_q3_forest.png`

→ **Next step because…** the gap is smaller where voting is more adaptive, so we had to check that adaptive voting does not create or distort it.

### Q4. Does it survive the checks? Yes, all five planned ones, with limits

**The result passes all five checks fixed in advance**: it is positive overall and on the anchor; the simulated no-effect null is far from the observed gap in every regime; replays of adaptive voting show no excess of false positives, and with the real labels they move the anchor estimate by only +0.04 / −0.05 pp; and splitting the votes in two halves keeps the sign. Limits: the false-positive replay checks the statistical test more than adaptive voting itself, the replays imitate A2's skew only partly, and the split-vote estimate is read for its sign only. Every variant stays positive (stricter word list, without COVID, without any one epoch, length-adjusted).

Figure: `reports/ch3_extension/q4_checks/fig_q4_null.png`

→ **Next step because…** the effect is real but not constant: why is it smaller after 2020, and is it about news or just about naming something?

### Q5. Over time, and what exactly divides

- **Smaller after 2020.** 2016–19 (P0–P2): +1.10 to +1.26 pp; 2020–24 (P3–P6): +0.43 to +0.53 pp. In 2020 (P3) **about 70% of topical captions were about COVID, and COVID captions barely divide the crowd** (+0.23 pp vs plain). Without them, P3 is +1.19 pp, like the earlier years. From 2021 a smaller decline remains even without COVID (P4 +0.84 pp; P5 +0.69 and P6 +0.51 pp, post hoc). The A3 regime and the new news era start together, so we can only describe this decline.
- **Specificity.** Naming *any* specific thing divides a little: evergreen names +0.34 pp, control topics (films, brands) +0.25 pp. Current-events captions divide **about 2.4 times as much as evergreen names** (post hoc), and **most of the excess is political**: persistent politics is **+1.41 pp overall and between +1.13 and +1.75 pp in every epoch**, news events +0.51 pp. Without Trump captions the overall gap drops to +0.53 pp.

Figures: `reports/ch3_extension/q5_time/q5_effect_by_epoch.png`, `reports/ch3_extension/q5_time/q5_covid.png`

→ **Next step because…** the pieces now fit into one picture.

## 5. What it all suggests

**A topical joke is a high-variance bet.** People write about the news in step with public attention. Those jokes split the room (more love-it and hate-it votes, fewer shrugs), mostly when political. They do not reach the crowd's top 10% more often, and the editors rarely pick them as finalists: headline jokes go with controversy, not with victory.

Honest limits:
- **Associations, not causes.** Topical and plain captions differ in many ways besides the reference.
- **Aggregated votes.** We see vote counts, not voters: "divisive" means fewer lukewarm votes, not two identifiable groups.
- **Scope.** Recall is about 0.58, so the results describe captions that name a topic explicitly; allusions without a keyword are missed.
- **Validation.** The human check covers news-event precision only; persistent topics (including politics) and recall rely on LLM labels.
- **Adaptive era.** Regime and epoch differences are descriptive, because the two overlap.

## 6. Key numbers

| # | Finding | Value | Story step |
|---|---|---|---|
| 1 | Core sample | 22 uniform contests, 137,879 captions (Oct 2018–Apr 2019) | 2 |
| 2 | Topical share in core | 2.6% of captions; 54% prompted by the drawing | 2.1 |
| 3 | Core word list precision / recall (human labels) | 0.94 / 0.86 (recall optimistic; could be about 0.5) | 2.1 |
| 4 | Core rating gap | +0.06 SD, CI −0.08 to +0.20; ahead in 11/22 cartoons | 2.2 |
| 5 | Core divisiveness at equal rating | +1.4 pp, 22/22 cartoons | 2.3 |
| 6 | Core placebo (evergreen names) | +0.24 pp, about 1/6 of topical | 2.3 |
| 7 | Core attention (5 news events) | correlation 0.39, p = 0.014 (uncorrected, fragile) | 2.4 |
| 8 | Extension sample | 378 contests, 2,255,721 captions, 2016–2024 | 3 |
| 9 | Extension human check (437 matches) | precision 0.926 (weighted) to 0.975 (unweighted) | 3 |
| 10 | Q1 follows the news (48 testable topics) | correlation 0.31 vs null 0.06; 45/48 positive | 4 |
| 11 | Q2 top 10% of the crowd | −0.82 pp (CI −1.44 to −0.20); without COVID −0.17 pp (post hoc) | 4 |
| 12 | Q2 editors' finalists | 5 vs 19.7 expected; without COVID 3 vs 11.7 (post hoc) | 4 |
| 13 | Q3 divisiveness, all cartoons | +0.79 pp, 332/366; anchor +1.36 pp | 4 |
| 14 | Q3 gap in 2020 (P3) | +0.47 pp; without COVID captions +1.19 pp | 4 |
| 15 | Persistent politics | +1.41 pp; +1.13 to +1.75 pp in every epoch | 4 |
| 16 | Core reproduced by extension code | +1.394 pp | 3 |

## Figures for the website

One figure per story step; all paths verified.

| Step | Path | Caption |
|---|---|---|
| 2.2 | `reports/figures/ch3_c_z_by_cartoon.png` | Topical (blue) minus plain average rating in each 2018–19 cartoon: about half above zero, half below (mean +0.06 SD). Gray: non-news control topics. |
| 2.3 | `reports/figures/ch3_c_polarization.png` | Left: the share of extreme votes falls as the rating rises, so captions must be compared at equal rating. Right: after removing that curve, topical captions (blue) sit to the right of plain ones: more extreme votes. |
| 2.3 | `reports/ch3_checks/ch3_polarization_checks.png` | Left: simulated contests with no topical effect give about 0 (gray); the observed gap (diamonds) is far outside them. Right: rating and extreme share taken from separate halves of the votes give the same gap. |
| 2.3 | `reports/ch3_checks/placebo/ch3_placebo_check.png` | Captions naming evergreen things (myths, fairy tales, classics) are only slightly more divisive (+0.24 pp) than plain ones; topical captions +1.42 pp. (Here "plain" excludes all captions with names, so topical reads +1.42 rather than +1.39.) |
| 3 | `reports/ch3_extension/q5_time/q5_topical_share.png` | Share of each contest's captions that name a current topic, 2016–2024, by kind; labels give each epoch's leading topics. COVID made news-event jokes jump in 2020. |
| Q1 | `reports/ch3_extension/q1_news/fig_lag_profile.png` | Across 48 topics, caption share tracks Wikipedia attention in the week before and during submission (average correlation 0.31; black tick: 95% point of the no-link null, 0.06). Film and brand controls barely track. |
| Q2 | `reports/ch3_extension/q2_rating/fig_finalists.png` | Topical captions are 3.3% of submissions but 0.9% of official finalists: 5 found vs 19.7 expected (p = 0.0013). Without COVID captions: 3 vs 11.7 (post hoc; not shown). |
| Q3 | `reports/ch3_extension/q3_divisive/fig_q3_forest.png` | **Headline figure.** Extra extreme votes of topical captions at equal rating: +0.79 pp over 366 cartoons, +1.36 pp in the uniform anchor, positive in every voting regime and epoch. (The axis labels A1 "LilUCB" and A2 "KL-LUCB" are the mild and strong adaptive regimes.) |
| Q4 | `reports/ch3_extension/q4_checks/fig_q4_null.png` | Simulated contests with no extra divisiveness (gray) cluster at 0 in every regime; a planted effect (green) is recovered; the observed gap (red) is far from the null everywhere. |
| Q5 | `reports/ch3_extension/q5_time/q5_effect_by_epoch.png` | The gap is about +1.1 to +1.3 pp per epoch in 2016–19 and about +0.5 pp from 2020 (markers: epoch × regime; descriptive, since era and voting regime change together). Hollow markers: without COVID captions (post hoc). |
| Q5 (optional) | `reports/ch3_extension/q5_time/q5_covid.png` | In 2020–21 COVID captions were barely divisive (+0.23 pp) and ranked low, while other topical captions stayed near +1 pp (+1.19 in 2020). |

## Where to find more

- Reports: `reports/ch3_world_report.md` (core; checks in `reports/ch3_checks/`) and `reports/ch3_extension_report.md` (extension; per question `reports/ch3_extension/*/summary.md`; design and change log `docs/ch3_extension_design.md`).
- Notebooks: `notebooks/zhiqian_ch3_world_eda.ipynb` (core) and `notebooks/zhiqian_ch3_extension.ipynb` (extension). Reproduction: "Reproduce" in the extension report; for the core, the scripts named in the core report.

*LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work.*
