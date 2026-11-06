# Chapter 2: does the wording of a joke matter?

*Preliminary results, 4 Nov 2026. Details: [`nathan_ch2_wording.ipynb`](../notebooks/nathan_ch2_wording.ipynb),
[`src/models/wording.py`](../src/models/wording.py)*

**Historical pilot:** the numerical results below belong to Nathan's original GPT-2 run. The executed
[main notebook](../results.ipynb) uses SmolLM2 scores, different provisional family cuts, train-only
prediction preprocessing and cartoon-clustered inference. These historical numbers are not the new
results. The 67/33 decomposition is conditional on the grouping/noise model, not a causal split.

**A little.** When we compare versions of the same joke, exclamation marks and wording that surprises GPT-2 lose
consistently. But the joke explains about twice as much as the differences between its versions (67% vs 33% of real
differences), and our 17 features capture only about 3% of those differences. So simple style rules won't make a
caption win.

## How we tested it
- **Score:** within-cartoon z-score. We don't use `#votes`: the voting system sets it, and it is nearly equal across captions (ρ ≈ 0.03 with the score; see the Data section of the notebook).
- **Comparison:** each joke gets its own baseline, so only wording differences count.
- **Data:** 41,964 captions in 12,119 joke clusters, from the 22 uniform cartoons.
- **Limit:** only 53% of within-joke differences are real. The rest is vote noise.

## What we found
| Feature | Effect (β) | Holm p | Cartoons agreeing | Verdict |
|---|---:|---:|---:|---|
| Exclamation mark | −0.048 | < 0.001 | 22/22 | Holds up |
| GPT-2 surprisal | −0.039 | < 0.001 | 21/22 | Holds up |
| No end punctuation | −0.028 | < 0.001 | 19/22 | Tentative |
| Lowercase start | −0.015 | < 0.001 | 18/22 | Rare (1% of captions) |
| All caps | −0.012 | < 0.001 | 17/22 | Rare (0.2% of captions) |
| Word count (log) | −0.030 | 0.005 | 17/22 | Not a straight line |
| Word frequency | +0.025 | 0.031 | 17/22 | Weak |
| End surprisal | −0.003 | 1.0 | 12/22 | No evidence |
| Scene fit | −0.004 | 1.0 | 13/22 | No evidence |
| Names, sentiment, pronouns | ≈ 0 | 1.0 | 12–14/22 | No evidence |

- **Size:** an exclamation mark costs about 0.2 z, or 0.02 points on the 1–3 scale. The version without one wins 59% of pairs that differ on it, and 67% of clear-cut ones.
- **Unexplained:** most differences between versions stay unexplained. They could be wording we can't measure, or different jokes mixed into a cluster.
- **Joke choice matters:** most effects shrink 25–50% once each joke has its own baseline.
- **Length:** versions more than 4 words from their joke's average do slightly worse, in either direction.
- **Sanity check:** on contest 540, one extra cartoon, exclamation marks and surprisal keep their sign, but end punctuation flips. One cartoon can't confirm or overturn a result.

## Picking the funnier version on unseen cartoons
Chance is 50%. Clear-cut pairs have a score gap above two standard errors.

| Model | All pairs (35,987) | Clear-cut pairs (5,981) |
|---|---:|---:|
| Our features | 53.6% | 58.8% |
| TF-IDF | 52.8% | 56.0% |
| Both | 54.4% | 60.7% |

## Limits
1. These are links, not causes. Nobody assigned the wording, and editors filtered the captions.
2. Results cover the 30% of captions in a cluster, and those score above the rest.
3. No person has checked the clusters yet. Some share a phrase, not a joke.
4. We have only 22 cartoons, all from one six-month window.
5. Surprisal also reflects rare phrasing and grammar, not only surprise.
6. We chose the polish features after seeing the data, so P3 must confirm them.

## Figures
![Same-joke effects](figures/ch2_same_joke_effects.png)
![Pair accuracy](figures/ch2_pair_accuracy.png)
![Length curve](figures/ch2_length_curve.png)
