# Chapter 3: are captions about the outside world rated differently?

code and evidence: [`notebooks/zhiqian_ch3_world_eda.ipynb`](../notebooks/zhiqian_ch3_world_eda.ipynb) (§0–§9), logic in `src/models/world.py`, lexicon in `data/lexicon/`

> **Status, 12 Dec 2026.** This report started as the P2 EDA; numbers below are updated with the blind
> human validation (7 Dec), the polarization checks (8 Dec, `reports/ch3_checks/summary.md`),
> intervals for the lexicon's precision and recall (10 Dec), the by-kind tests (11 Dec), and the
> attention test and placebo check (12 Dec, `reports/ch3_checks/attention/`, `reports/ch3_checks/placebo/`).
> Wording revised 13 Dec 2026 after a verification pass; numbers unchanged.

**Bottom line: topical jokes show no detectable rating difference, but they divide the crowd more (fewer
lukewarm votes).** A frozen 20-topic lexicon tags topical captions with high precision (0.94 against blind
human labels); its recall, 0.86, is in-sample and uncertain (Jeffreys interval 0.52–0.86, so it could be
about 0.5). They are rare (2.6% of the 138k captions), and about half of them sit in a cartoon whose image
calls the topic. Against plain captions their rating gap is not detectable (P1: mean +0.06 SD, 95% CI
−0.08 to +0.20; 11/22 cartoons). At equal rating their extreme-vote share is **about 1.4
percentage points (pp) higher, in 22 of 22 cartoons** (P2), and this survives splitting the votes
into two halves and a simulated null with no effect. Captions naming evergreen references that are not news
(myths, fairy tales, classic films) show a small but real gap (+0.24 pp, 95% CI 0.06–0.42 pp), about a
sixth of the topical one (paired per cartoon, topical − canon +1.18 pp, CI 0.83–1.53), so naming something
explains little of it: the extra divisiveness is concentrated in political and dated-news references, and
"current" cannot be separated from "political". All of these are associations, not causes.

### What was done
| step | result |
|---|---|
| World (§2) | Wikipedia *Current events* (3,128 items) + daily top-1000 pages → 43 candidate topics, with full pageview series (renames summed over redirects). |
| Captions (§3) | Capitalized names and log-odds distinctive words: captions mostly describe the **picture**; news words are rare. |
| Crossing (§4) | 18 articles appear in both lists; 25 are Wikipedia-only (crashes, shootings, foreign news: never joked about); 12 caption terms have no article (climate, tax returns, the wall, Banksy, brands). Notre-Dame burned one day after the last window. |
| Topic list (§4.1) | 20 topics: 11 `news_event` (shutdown, wall, elections, Kavanaugh, HQ2, Kondo, Fyre, polar vortex, Brexit, Banksy, anti-vax), 4 `persistent_politics` (Trump, Mueller/Russia, Trump's taxes, Fox/fake news), 2 `persistent_issue` (climate, #MeToo), 3 controls (Game of Thrones, dating apps, Amazon). |
| Lexicon (§5) | v0 seeds → v1 rules (include / ambiguous + context / exclude), strict–default–broad variants, co-occurrence expansion decided by hand (5 of 69 candidate words accepted, as 3 rules). Saved as `data/lexicon/world_topics_v1.json`. |
| Validation (§6) | Stratified sample of 877 captions (up to 25 per topic, 300 "near" untagged, 100 other untagged; seed 2026). Against the LLM draft labels, with the same pooled formula as below (recall = ΣTP/Σ(TP+FN)): precision 0.98, recall 0.59 for v1; after fixes chosen on the same sample 0.99 and 0.86. (P2 reported recall 0.73 → 0.88 with a tag-weighted mean of per-topic recalls, which the TA asked us to replace.) Then the lexicon was **frozen**. |
| Human validation (7 Dec) | Two annotators (Zhihao, Pablo) labelled all 877 captions blind to the lexicon tags and the LLM drafts; κ = 0.99, 8 disagreements adjudicated together. Frozen lexicon vs human labels: precision 0.94 (ΣTP/Σtagged), recall 0.86 (ΣTP/Σ(TP+FN), TA formula), with stratum weights. Before the fixes: 0.93 and 0.69. The LLM drafts agreed with the final human labels (κ = 0.98; 17 labels corrected, mostly indirect allusions to Trump and Mueller). Weakest topics: `trump` precision 0.76, `border_wall` recall ≈ 0.48. |
| Polarization checks (8 Dec) | `src/models/polarization_checks.py`, `src/models/polarization_null.py`, `src/scripts/ch3_polarization_checks.py` → `reports/ch3_checks/`. Split-vote halves (200 replicates; 100 for the robustness variants) and a simulated null (200 simulations, with a planted-effect positive control; 100 for the robustness variants, topical only), on four variants: main, without 647/653/654, without `trump`, strict lexicon; plus the three topical kinds (100 replicates, 100 simulations). |
| Revision pinning (9 Dec) | The 212 *Current events* pages are pinned to the revision IDs current at the 5 Nov 2026 download: `data/lexicon/current_events_revisions.csv` (SHA-1 matches the cached text for 212/212). Only 15 revisions date from 2018–2019, so the pages are a retrospective record of each day. |

### Key findings
- **Two kinds of topical captions** (§7). 54% sit in a cartoon whose image calls the topic (14 topical topic–cartoon pairs, plus 3 control pairs; the shredder #647, the soup tornado #653 and the Earth debate #654 hold 54% of all
  topical captions). The rest are "free".
- **Free topics only partly co-move with the news.** Shutdown, Kondo and Brexit never have an image trigger;
  their weekly share moves with Wikipedia views (Spearman ρ = 0.74, 0.66, 0.36; n = 22). Tested against
  a null that rotates each daily pageview series (it keeps the series' autocorrelation; on synthetic data
  the naive test gives 14.5–16.5% false positives at the 5% level, the rotation 4–6%), the five testable
  news events together co-move with Wikipedia attention (mean ρ = 0.39, one-sided p = 0.014). That p is
  uncorrected across the pooled families (Holm over the three primary families ≈ 0.04) and fragile:
  recomputed by leaving one topic out, dropping border wall, Kondo or Brexit lifts it to 0.08–0.10.
  No single topic survives Holm under the primary rotation test (shutdown p = 0.08: a single January
  episode, it would need ρ ≈ 0.75 with 22 windows; Kondo 0.09); only the control Amazon does (ρ = 0.51,
  p = 0.014, Holm 0.028), through drawings that invite delivery jokes (#648, #650), not attention to
  Amazon. Persistent topics show nothing (all topical pooled p = 0.10). In the mismatch placebo, other
  January-peaking series fit about as well (Kondo shares vs Fyre views ρ = 0.76, shutdown shares vs
  border-wall views 0.73). So: co-movement with the season's news cycle, not timing-specific,
  topic-by-topic tracking (`reports/ch3_checks/attention/summary.md`).
  Image-triggered topics do not co-move (Mueller peaks in #647, two months before his report).
- **Trump is persistent**: present in all 22 cartoons, about 0.4% of captions in a median week, no news-driven "Trump week" (the 6.3% peak in the shredder cartoon #647 is image-triggered).
- **Scores (P1)**: no detectable rating difference. Topical − plain mean z per cartoon is positive in
  11/22 cartoons (mean +0.06 SD, 95% CI −0.08 to +0.20; median +0.03; sign test and Wilcoxon, Holm p = 1).
  Free controls +0.11 (10/16). Most single topics have too few cartoons with ≥ 5 captions to compare
  their ratings; `trump` (22 cartoons) is covered by the without-`trump` variant (z gap +0.061 → −0.027).
- **Polarization (P2)**: the share of extreme votes is almost a function of the score (ρ = −0.85).
  At equal rating (score-bin matching or a within-cartoon quadratic), topical captions get more extreme
  votes in **22/22 cartoons**: +0.014, i.e. 1.4 pp of the extreme-vote share (median +0.013), Holm-adjusted
  sign/Wilcoxon p = 2.4e-6. At equal mean rating the gap must split equally between "funny" and "not
  funny" (derived from that constraint, not estimated separately: about +0.007 each), so "somewhat funny"
  shrinks by the full 1.4 pp. Without matching, plain captions
  average 16.6% lukewarm votes and topical ones 15.3% (equal cartoon weights).
  - *Same votes?* Rating and split come from the same votes (mean ~194 per caption, median 171). With each caption's votes
    split into two disjoint halves (rating from one, split from the other) the gap is unchanged:
    +0.014 (the random split itself moves it only between 0.012 and 0.016), above plain in a median 21/22
    cartoons (18–22 across replicates; `above_min`/`above_max` in `summary.csv`).
  - *Method artefact?* In 200 simulations with no topical effect, the same pipeline gives a mean of
    0.000 (95%: −0.001 to +0.001) and 11/22 cartoons above plain; none reaches the observed value
    (p = 1/201 ≈ 0.005, the smallest attainable with 200 simulations). A planted +0.014 effect is recovered (+0.0139).
  - *Robustness*: without 647/653/654 +0.015 (19/19); strict lexicon +0.014 (22/22); free references
    +0.014 (22/22); image-triggered +0.010 (8/8); without `trump`, the least precise topic (all 964 trump-tagged captions removed, including
    multi-topic ones), +0.010 (21/22).
  - *By kind* (`summary.csv`, variant `main_by_kind`; a caption tagged with two kinds counts in both;
    Holm across the three kinds): persistent politics +0.018 (22/22, p = 1.4e-6), news events +0.012
    (18/20, p = 1e-4), persistent issues +0.005 (13/16 with matching, p = 0.025; 11/16 and p = 0.06 with the
    quadratic). All three stay positive with split halves (politics +0.018, news +0.013, issues +0.007,
    replicate intervals above 0) and exceed the simulated null (p = 1/101, 100 simulations). The issues'
    split value is likely inflated: issue captions are rated below plain, and for such groups the split
    estimator is biased upward (canon, also rated below plain, +0.0016 on null data), so the full-data
    +0.005 is the better estimate. No detectable rating difference by kind (z: politics +0.06, news −0.00,
    issues −0.18; Holm p ≥ 0.477). Free controls (pop culture, brands) show a small
    gap, +0.005 (14/16; 12/16 and Holm p = 0.07 with the quadratic), that exceeds the simulated null but shrinks to +0.003 with split halves
    (replicate interval includes 0). Part of that shrinkage is an artefact: on null data the split
    estimator is biased downward for groups rated above plain (free controls −0.0015 over 30 null datasets,
    `reports/ch3_checks/placebo/split_null_bias.csv`; topical −0.0003). Corrected, the control gap is about
    +0.004: small and uncertain rather than clearly absent.

### Methods used for P1 and P2
- **P1**: $\Delta_c = \bar z_{c,\text{topical}} - \bar z_{c,\text{plain}}$ per cartoon; sign test and Wilcoxon
  over the 22 cartoons (equal weights); Holm across the five groups (topical, free, image, free controls,
  image-triggered controls); variants without 647/653/654, without `trump` and with the strict lexicon.
- **P2**: the same on the extreme-vote share, (funny + not funny) / votes, compared at equal rating by
  score-bin matching (20 within-cartoon quantile bins) and by a within-cartoon quadratic residual; plus the
  split-vote and simulated-null checks above. Gaps are written as fractions of the extreme-vote share
  (+0.014) or as percentage points (pp) of the extreme-vote share (1.4 pp).
- **Length**: topical captions are longer, but the P2 gap is unchanged after also removing a
  within-cartoon quadratic in word count (notebook §8.3: +0.014, 22/22).
- **Placebo** (`src/scripts/ch3_placebo_check.py` → `reports/ch3_checks/placebo/`): plain captions
  naming evergreen references that are not news, with rules frozen before any rating was read: a curated
  canon of myths, fairy tales, history, composers, writers and classic films (precision 0.98 on 60
  captions, LLM-labelled) and a broad automatic rule for capitalized names (precision 0.85, LLM-labelled;
  it also catches brands, celebrities and places, so it is not purely evergreen). They are
  compared with plain' (plain minus all named captions; the topical gap moves from +0.0139 to +0.0142)
  exactly as topical captions are. Canon: +0.0024 (95% CI 0.0006–0.0042, 18/22); automatic rule +0.0028;
  both far below topical (paired per cartoon, topical − canon +0.0118, CI 0.0083–0.0153, 19/22; with
  split votes +0.010) and like free controls (canon − free controls −0.003, CI −0.008 to +0.003). A planted
  topical-size effect in the canon group was recovered every time, so the small placebo gap is not a lack
  of power. Reading fixed in advance: "current events" in all 12 cells (3 outcomes × 2 rules × all/free);
  that label only means the placebo gap is at most a third of the topical one, not that it is zero.
  Caveats: the placebo has almost no politics, so it cannot separate "current" from "political"; canon
  captions are rated lower than plain (z −0.13), so the comparison leans on matching at equal rating.
- The stratified within-cartoon permutation planned in P2 was replaced by the simulated null.

### Caveats
1. **In-sample validation.** The lexicon fixes were chosen on the same 877 captions that were later
   labelled by humans, so precision 0.94 / recall 0.86 are optimistic; a fresh sample would be needed for
   an unbiased estimate. `trump` is the least precise topic (0.76), hence the without-`trump` variant.
   Recall is also fragile: each "rest" caption stands for ~1,285 captions, so one missed reference there
   would lower recall from 0.86 to 0.69. 95% intervals (`world.pooled_interval`, 4,000 draws): stratified
   bootstrap precision 0.90–0.97, recall 0.83–0.89, but the recall interval assumes no misses in
   'rest', so it is too narrow if 'rest' does contain misses. Jeffreys posterior draws, which allow
   misses where none were sampled, give precision 0.88–0.95 and recall ≈0.52–0.86; their prior alone
   adds ~640 missed references in 'rest', so the point estimate sits near the upper end. 0 of 100 only rules out a 'rest' miss rate above ~3%
   (one-sided 95%), i.e. recall ≈0.50. Restricted to the 17 topical topics (no controls):
   precision 0.92 (bootstrap 0.87–0.96), recall 0.82 (bootstrap 0.79–0.86; Jeffreys 0.46–0.83).
2. **n = 22 cartoons.** Timing statements are descriptive. The link with Wikipedia views now has a formal
   rotation test, but its pooled result is fragile and single topics have little power.
3. **Image confound.** Image-triggered references are also image jokes; we can split them off but not
   remove the image.
4. **Recall < 1.** Keyword-free allusions ("They're easier to count than votes") are missed and counted
   as plain, which biases differences toward zero.
5. **Aggregated votes only.** We see counts per caption, not who voted, so "divisive" means fewer
   lukewarm votes, not a split between identifiable groups of voters. The null model is a model:
   it is calibrated on plain captions but cannot rule out every alternative explanation.
6. **Dates.** The submission window is assumed to be [submission_end − 6, submission_end]. The contest
   end date is taken in UTC (`src/data/nextml.py:168`), which shifts 7 of 22 weekly windows by one day
   (637, 638, 639, 641, 643, 644, 648), and 642, 644 and 651 probably ran about two weeks. This affects
   timing and attention only, not divisiveness or ratings (the extension uses New York dates).
7. **Lexicon slips seen in the attention test.** "Trip to the Amazon" (#650) is tagged as the company, and
   the image cues for `amazon` only list drones, so delivery-themed drawings count as free. Left as frozen
   (changing them now would be a post-hoc choice).
8. **Undocumented vote assignment.** Exposure is approximately uniform in these contests, but the files
   still carry a KLUCB label and the assignment mechanism is undocumented; we do not assume random
   assignment.
9. **Associations, not causes.** Topical and plain captions differ in many ways besides the reference;
   every gap above is an association.

![Topics over time](figures/ch3_c_topics_over_time.png)
![z by cartoon](figures/ch3_c_z_by_cartoon.png)

*Gray dots: all controls (free and image-triggered); the text quotes free controls only.*

![Polarization](figures/ch3_c_polarization.png)
![Polarization checks](ch3_checks/ch3_polarization_checks.png)
