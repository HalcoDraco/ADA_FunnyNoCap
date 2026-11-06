# Chapter 1 EDA: can we tell whether rare or common jokes win?

*Pablo · 3 Nov 2026 · code and evidence: [`notebooks/pablo_ch1_eda.ipynb`](../notebooks/pablo_ch1_eda.ipynb)*

**Historical pilot.** The executed [main notebook](../results.ipynb) now uses data-derived provisional
family resolutions and reports coverage and uncertainty separately. The values below describe the
original run and do not establish a validated definition of the same joke.

**Bottom line: Chapter 1 is feasible.** It runs on 22 uniformly voted cartoons (138k captions,
26.7M votes), and two of its three questions show a clear, robust signal. Two things were needed to get
there: the 635–659 files had to be repaired, and "common idea" had to be redefined, because the voting
pool is filtered and de-duplicated.

### Claims we relied on, checked
| claim | verdict |
|---|---|
| Votes come from a "recommendation algorithm" | **Partly.** It is a best-arm bandit (LilUCB → KL-LUCB). It is not personalised, but it shows likely winners more often. Votes then track the score (ρ ≈ 0.9–1.0), and rarely shown captions get downward-biased means. |
| 635–659 used uniform sampling | **True in the data** (Fig. 1), although NextML's docs and file labels (`lil-KLUCB`, from a blanket rename) say adaptive. The Gini of votes per caption is 0.04, as Poisson predicts, variance/mean is 0.9 and ρ(votes, score) is 0.03. The cause is undocumented. **Contest 540** (random sampling, 4.5k captions) is a usable 23rd cartoon. |
| 644/647/656 repeat 643/646/655, leaving 22 cartoons, 21 with descriptions (TA) | **True, and worse.** They are later cumulative snapshots, so we keep the larger file. **`657.csv` holds the captions of cartoon 656** (see [NextML issue #38](https://github.com/nextml/caption-contest-data-api/issues/38)). NextML numbers run one ahead of the official ones in 645–659, which matters for Ch.3 dates. After the repair, **all 22 cartoons have human descriptions**. |
| ~240 of 384 contests have a description | 250 of 385 have human descriptions (Hessel et al.). **GPT-4o descriptions already exist for 362** ([Zhang et al. 2024](https://arxiv.org/abs/2406.10522)), and 231 contests have both, a ready validation set. Little VLM work is left. |

### Findings that shape Chapter 1
- **There is a ceiling.** 78% of votes are "unfunny" and the within-cartoon SD of the score is only 0.09
  (1–3 scale). Still, **82% of the within-cartoon variance is signal** (reliability 0.74–0.90), which an
  independent re-vote of cartoon 643 confirms (r = 0.70 observed vs 0.68 predicted). No feature can
  explain more than that ~80%.
- **"Common" must be redefined.** Editors filter the pool, and from contest 620 on it has **no exact
  duplicates** (541–619 kept ~5%). We cannot count how many people submitted a joke. We can count how
  many **distinct phrasings** of it survived.
- **Common ideas score higher** (Fig. 2A). Similarity to a caption's 10 nearest neighbours predicts its
  z-score in **22/22 cartoons** (median ρ = 0.20, unchanged after controlling for length or for
  closeness to the image). TF-IDF agrees with MiniLM (ρ = 0.25). The effect lives mostly at the bottom
  (isolated captions are bad), and the densest decile reaches the top 1% only 1.7× as often.
- **The idea explains about half the variance** (Fig. 2B). Clusters at cosine distance 0.25 read as the
  same joke (*"are we there yeti?"*). The ICC is 0.46–0.60 depending on the threshold, against a null of
  0.005 and the 0.8 ceiling. Raw η² (0.78–0.95) is inflated by the ~70% singletons; do not report it.
- **Closeness to the cartoon is weak and asymmetric** (Fig. 2C). Captions least related to the image
  lose in 21/22 cartoons (−0.2 z), while the most literal ones gain nothing (CLIP: 15/22 lower, p = 0.13;
  description: 16/22, p = 0.05). CLIP picks the right cartoon for 27/29 caption sets but carries little
  humour signal, as in [Hessel et al. 2023](https://arxiv.org/abs/2209.06293) (zero-shot: 57% on
  matching vs 56% on ranking, chance 20% / 50%).

### Feasibility of the planned steps
| step | verdict |
|---|---|
| Clustering, cluster size vs funniness, variance explained | **Feasible, strongest signal.** Needs hand validation (TA request), threshold sensitivity, and ICC/ω² rather than η². ~1 min per threshold on CPU. |
| k-NN isolation scores | **Feasible, robust.** MiniLM embeddings take 30 s on GPU. |
| BoW / TF-IDF baseline | **Feasible.** It gives the same conclusions, so the lexical and semantic views agree. |
| Description–caption distance | **Feasible.** All 22 cartoons are described. The signal is weak (literal end only). |
| CLIP image–caption distance | **Feasible but weak.** Compare within cartoon only (CLIP "hubness"), and load the OpenAI weights with QuickGELU. |

**Risks.**
1. With 22 cartoons, caption-level effects are well powered but cartoon-level ones are not. Report
   per-cartoon consistency, use cartoon random effects, and replicate on cartoon 540.
2. Lexical clusters can merge different jokes that share a pun word (*abominable*).
3. The density effect sits mostly at the bottom, so frame Q1 as "isolated ideas lose" rather than
   "common ideas win".

**Suggested two questions:** Q1 (rare vs common) and Q2 (variance explained by the idea). They share
one pipeline and have the clearest signal. Q3 (sweet spot) works better as a control or a short side
result.

![Fig. 1: vote allocation per contest](figures/sampling_eras.png)
![Fig. 2: Chapter 1 pilots](figures/ch1_pilots.png)
