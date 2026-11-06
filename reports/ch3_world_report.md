# Chapter 3 EDA: do references to the outside world change how funny a caption is?

code and evidence: [`notebooks/zhiqian_ch3_world_eda.ipynb`](../notebooks/zhiqian_ch3_world_eda.ipynb) (§0–§8), logic in `src/models/world.py`, lexicon in `data/lexicon/`*

**Bottom line: Chapter 3 is feasible as a small, honest study.** We can find topical captions reliably
(a 20-topic lexicon, precision ≈ 0.98 on draft labels). They are rare (2.6% of the 138k captions), and
half of them are called by the cartoon image itself. Scores show no clear topical effect yet (P1). But
topical captions are **more divisive at equal score in 22 of 22 cartoons** (P2), which is the result
to test first.

### What was done
| step | result |
|---|---|
| World (§2) | Wikipedia *Current events* (3,128 items) + daily top-1000 pages → 43 candidate topics, with full pageview series (renames summed over redirects). |
| Captions (§3) | Capitalized names and log-odds distinctive words: captions mostly describe the **picture**; news words are rare. |
| Crossing (§4) | 18 articles appear in both lists; 25 are Wikipedia-only (crashes, shootings, foreign news: never joked about); 12 caption terms have no article (climate, tax returns, the wall, Banksy, brands). Notre-Dame burned one day after the last window. |
| Topic list (§4.1) | 20 topics: 11 `news_event` (shutdown, wall, elections, Kavanaugh, HQ2, Kondo, Fyre, polar vortex, Brexit, Banksy, anti-vax), 4 `persistent_politics` (Trump, Mueller/Russia, Trump's taxes, Fox/fake news), 2 `persistent_issue` (climate, #MeToo), 3 controls (Game of Thrones, dating apps, Amazon). |
| Lexicon (§5) | v0 seeds → v1 rules (include / ambiguous + context / exclude), strict–default–broad variants, co-occurrence expansion decided by hand (3 of 69 candidates accepted). Saved as `data/lexicon/world_topics_v1.json`. |
| Validation (§6) | Stratified sample of 877 captions (25 per topic, 300 "near" untagged, 100 other untagged; seed 2026). Pooled precision 0.98, recall 0.73 for v1 (recall rough). After fixes chosen on the same sample: 0.99 and 0.88, an optimistic in-sample estimate. Then the lexicon was **frozen**. |

### Key findings
- **Two kinds of topical captions** (§7). 54% sit in a cartoon whose image calls the topic (17
  topic–cartoon pairs; the shredder #647, the soup tornado #653 and the Earth debate #654 hold 54% of all
  topical captions). The rest are "free".
- **Free topics follow the news.** Shutdown, Kondo and Brexit never have an image trigger, and their
  weekly share moves with Wikipedia views (Spearman ρ = 0.74, 0.66, 0.36; n = 22, descriptive).
  Image-triggered topics do not (Mueller peaks in #647, two months before his report).
- **Trump is persistent**: present in all 22 cartoons, about 0.5% of captions each week, no "Trump week".
- **Scores (P1)**: topical − plain mean z per cartoon is positive in 11/22 cartoons (median +0.03);
  controls +0.14. #MeToo, Mueller, climate and the wall tend to be lower, Kondo and the shutdown higher,
  on few cartoons each.
- **Polarization (P2)**: the share of extreme votes is almost a function of the score (ρ = −0.85).
  After a within-cartoon quadratic in score, topical captions are more polarized in **22/22 cartoons**
  (median +0.013), also without 647/653/654, also for free references only, also after removing length;
  controls only +0.003 (12/16). The score and the polarization come from the same ~170 votes, so this could be partly an
  artefact of the quadratic adjustment; P2 must check it by matching and simulation before any claim.

### What P1 and P2 will do
- **P1**: $\Delta_c = \bar z_{c,\text{topical}} - \bar z_{c,\text{plain}}$ per cartoon; sign test and Wilcoxon
  over the 22 cartoons (unweighted); stratified permutation within cartoon; Holm across topic groups;
  controls: length, placebo proper nouns, brand/pop-culture topics, without 647/653/654, free vs image,
  strict/broad lexicon.
- **P2**: the same on the polarization residual after a within-cartoon quadratic in score, plus a
  model-free check (matching on score bins).

### Caveats
1. **Draft labels.** The 877 validation labels were written by an LLM assistant (`annotator =
   draft_llm`). A team member must check them (`label_check`) before P1/P2; if precision changes, make v2.
   The post-fix numbers are in-sample (fixes chosen on the same labels); a fresh sample is needed.
2. **n = 22 cartoons.** All cartoon-level statements (timing, ρ with views) are descriptive.
3. **Image confound.** Image-triggered references are also image jokes; we can split them off but not
   remove the image.
4. **Recall < 1.** Keyword-free allusions ("They're easier to count than votes") are missed and counted
   as plain, which biases differences toward zero.
5. The submission window is assumed to be [submission_end − 6, submission_end].

![Topics over time](figures/ch3_c_topics_over_time.png)
![Validation](figures/ch3_c_validation_v1.png)
![z by cartoon](figures/ch3_c_z_by_cartoon.png)
![Polarization](figures/ch3_c_polarization.png)
