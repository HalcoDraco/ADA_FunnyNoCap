# Chapter 3: are captions about the outside world rated differently?

code and evidence: [`notebooks/zhiqian_ch3_world_eda.ipynb`](../notebooks/zhiqian_ch3_world_eda.ipynb) (§0–§8), logic in `src/models/world.py`, lexicon in `data/lexicon/`

> **Status, 11 Dec 2026.** This report started as the P2 EDA; numbers below are updated with the blind
> human validation (7 Dec), the polarization checks (8 Dec, `reports/ch3_checks/summary.md`),
> intervals for the lexicon's precision and recall (10 Dec) and the by-kind tests (11 Dec).

**Bottom line: topical jokes are not rated higher, but they divide the crowd more (fewer lukewarm
votes).** A frozen 20-topic lexicon finds topical captions reliably (precision 0.94, recall 0.86 against
blind human labels, both in-sample). They are rare (2.6% of the 138k captions), and about half of them sit
in a cartoon whose image calls the topic. Their ratings do not differ from plain captions (P1: 11/22 cartoons). At equal rating they get
**about 1.4 points more extreme votes in 22 of 22 cartoons** (P2), and this survives splitting the
votes into two halves and a simulated null with no effect.

### What was done
| step | result |
|---|---|
| World (§2) | Wikipedia *Current events* (3,128 items) + daily top-1000 pages → 43 candidate topics, with full pageview series (renames summed over redirects). |
| Captions (§3) | Capitalized names and log-odds distinctive words: captions mostly describe the **picture**; news words are rare. |
| Crossing (§4) | 18 articles appear in both lists; 25 are Wikipedia-only (crashes, shootings, foreign news: never joked about); 12 caption terms have no article (climate, tax returns, the wall, Banksy, brands). Notre-Dame burned one day after the last window. |
| Topic list (§4.1) | 20 topics: 11 `news_event` (shutdown, wall, elections, Kavanaugh, HQ2, Kondo, Fyre, polar vortex, Brexit, Banksy, anti-vax), 4 `persistent_politics` (Trump, Mueller/Russia, Trump's taxes, Fox/fake news), 2 `persistent_issue` (climate, #MeToo), 3 controls (Game of Thrones, dating apps, Amazon). |
| Lexicon (§5) | v0 seeds → v1 rules (include / ambiguous + context / exclude), strict–default–broad variants, co-occurrence expansion decided by hand (3 of 69 candidates accepted). Saved as `data/lexicon/world_topics_v1.json`. |
| Validation (§6) | Stratified sample of 877 captions (up to 25 per topic, 300 "near" untagged, 100 other untagged; seed 2026). Against the LLM draft labels, with the same pooled formula as below (recall = ΣTP/Σ(TP+FN)): precision 0.98, recall 0.59 for v1; after fixes chosen on the same sample 0.99 and 0.86. (P2 reported recall 0.73 → 0.88 with a tag-weighted mean of per-topic recalls, which the TA asked us to replace.) Then the lexicon was **frozen**. |
| Human validation (7 Dec) | Two annotators (Zhihao, Pablo) labelled all 877 captions blind to the lexicon tags and the LLM drafts; κ = 0.99, 8 disagreements adjudicated together. Frozen lexicon vs human labels: precision 0.94 (ΣTP/Σtagged), recall 0.86 (ΣTP/Σ(TP+FN), TA formula), with stratum weights. Before the fixes: 0.93 and 0.69. The LLM drafts agreed with the final human labels (κ = 0.98; 17 labels corrected, mostly indirect allusions to Trump and Mueller). Weakest topics: `trump` precision 0.76, `border_wall` recall ≈ 0.48. |
| Polarization checks (8 Dec) | `src/models/polarization_checks.py`, `src/models/polarization_null.py`, `src/scripts/ch3_polarization_checks.py` → `reports/ch3_checks/`. Split-vote halves (200 replicates; 100 for the robustness variants) and a simulated null (200 simulations, with a planted-effect positive control; 100 for the robustness variants, topical only), on four variants: main, without 647/653/654, without `trump`, strict lexicon; plus the three topical kinds (100 replicates, 100 simulations). |
| Revision pinning (9 Dec) | The 212 *Current events* pages are pinned to the revision IDs current at the 5 Nov 2026 download: `data/lexicon/current_events_revisions.csv` (SHA-1 matches the cached text for 212/212). Only 15 revisions date from 2018–2019, so the pages are a retrospective record of each day. |

### Key findings
- **Two kinds of topical captions** (§7). 54% sit in a cartoon whose image calls the topic (14 topical topic–cartoon pairs, plus 3 control pairs; the shredder #647, the soup tornado #653 and the Earth debate #654 hold 54% of all
  topical captions). The rest are "free".
- **Some free topics follow the news.** Shutdown, Kondo and Brexit never have an image trigger; the
  weekly share of the first two moves with Wikipedia views, Brexit's only weakly (Spearman ρ = 0.74, 0.66,
  0.36; n = 22, descriptive).
  Image-triggered topics do not (Mueller peaks in #647, two months before his report).
- **Trump is persistent**: present in all 22 cartoons, about 0.4% of captions in a median week, no news-driven "Trump week" (the 6.3% peak in the shredder cartoon #647 is image-triggered).
- **Scores (P1)**: topical − plain mean z per cartoon is positive in 11/22 cartoons (mean +0.06,
  median +0.03; sign test and Wilcoxon, Holm p = 1). Free controls +0.11 (10/16). Single topics have
  too few cartoons with ≥ 5 captions to compare their ratings.
- **Polarization (P2)**: the share of extreme votes is almost a function of the score (ρ = −0.85).
  At equal rating (score-bin matching or a within-cartoon quadratic), topical captions get more extreme
  votes in **22/22 cartoons**: +0.014 (median +0.013), Holm-adjusted sign/Wilcoxon p = 2.4e-6. "Funny"
  and "not funny" each rise by about +0.007, so "somewhat funny" shrinks by the full 1.4 points (at
  equal mean rating this equal split is expected by construction). Without matching, plain captions
  average 16.6% lukewarm votes and topical ones 15.3% (equal cartoon weights).
  - *Same votes?* Rating and split come from the same ~194 votes per caption. With each caption's votes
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
    (18/20, p = 1e-4), persistent issues +0.005 (13/16 with matching, p = 0.02; 11/16 and p = 0.06 with the
    quadratic). All three stay positive with split halves (politics +0.018, news +0.013, issues +0.007,
    replicate intervals above 0) and exceed the simulated null (p = 1/101, 100 simulations). Ratings do
    not differ by kind (z: politics +0.06, news −0.00, issues −0.18; Holm p ≥ 0.48). Free controls (pop culture, brands) show a small
    gap, +0.005 (14/16; 12/16 and Holm p = 0.07 with the quadratic), that exceeds the simulated null but shrinks to +0.003 with split halves
    (replicate interval includes 0), so it is not robust.

### Methods used for P1 and P2
- **P1**: $\Delta_c = \bar z_{c,\text{topical}} - \bar z_{c,\text{plain}}$ per cartoon; sign test and Wilcoxon
  over the 22 cartoons (equal weights); Holm across the five groups (topical, free, image, free controls,
  image-triggered controls); variants without 647/653/654, without `trump` and with the strict lexicon.
- **P2**: the same on the extreme-vote share, (funny + not funny) / votes, compared at equal rating by
  score-bin matching (20 within-cartoon quantile bins) and by a within-cartoon quadratic residual; plus the
  split-vote and simulated-null checks above.
- **Length**: topical captions are longer, but the P2 gap is unchanged after also removing a
  within-cartoon quadratic in word count (notebook §8.3: +0.014, 22/22).
- **Not done**: placebo proper nouns. The stratified within-cartoon permutation planned in P2 was
  replaced by the simulated null.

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
2. **n = 22 cartoons.** All cartoon-level statements (timing, ρ with views) are descriptive.
3. **Image confound.** Image-triggered references are also image jokes; we can split them off but not
   remove the image.
4. **Recall < 1.** Keyword-free allusions ("They're easier to count than votes") are missed and counted
   as plain, which biases differences toward zero.
5. **Aggregated votes only.** We see counts per caption, not who voted, so "divisive" means fewer
   lukewarm votes, not a split between identifiable groups of voters. The null model is a model:
   it is calibrated on plain captions but cannot rule out every alternative explanation.
6. The submission window is assumed to be [submission_end − 6, submission_end].

![Topics over time](figures/ch3_c_topics_over_time.png)
![z by cartoon](figures/ch3_c_z_by_cartoon.png)

*Gray dots: all controls (free and image-triggered); the text quotes free controls only.*

![Polarization](figures/ch3_c_polarization.png)
![Polarization checks](ch3_checks/ch3_polarization_checks.png)
