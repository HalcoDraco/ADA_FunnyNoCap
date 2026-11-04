# What other papers found, compared with our results

*Read 4 Nov 2026. Parked for P3.*

**Bottom line.** Published work also finds small effects and no simple formula. Most of our results agree with it.

| Question | Published finding | Our result |
|---|---|---|
| Same joke: simple or unusual wording? | Simpler wins. The funnier version had higher perplexity in only 45–46% of pairs (Shahaf) | Agrees: GPT-2 surprisal −0.039, 21/22 |
| Proper nouns within a joke? | No significant difference (Shahaf) | Agrees: about 0 |
| Does bag-of-words predict the winner? | Barely: 52% (Shahaf) | Agrees: TF-IDF 52.8%, all pairs |
| Crowd-like joke or outlier? | Central captions beat outliers (Radev) | Agrees: isolated captions lose, 22/22 |
| Sentiment? | Papers disagree: positive wins in Shahaf, negative is strongest in Radev | About 0 |
| Punchline late? | Weak yes (Shahaf) | No effect, but a different measure |

Pair accuracy is not comparable: Shahaf reaches 69% on 754 length-matched pairs from 10 cartoons, kept only with
80% judge agreement. We reach 58.8–60.7% on confident pairs.

## The anomaly idea was partly tested before
Shahaf et al. compared joke words with tags for each cartoon's context and anomaly (different-joke pairs):
- **Tiny effects.** Similarity features sit at 47–48%, where 50% means no difference.
- **Bridging.** They read this as funny captions linking the normal and strange parts. This fits our sweet spot.
- **Less is more.** Funnier captions used fewer joke words (42%), and "making the extraordinary sound mundane"
  often won. This is close to "leave the anomaly unsaid".

So our sweet spot would be a replication, not a discovery. A direct P3 test is their bridge measure,
|similarity to anomaly − similarity to context|, which we have not run.

## How hard is the task?
- **Hessel et al.:** on ranking (chance 50%), GPT-4 reaches 73.3% and humans 83.7%. A caption-only model gets 59.4%.
- **Zhang et al.:** GPT-4 Turbo picks the better caption 67% of the time; crowd workers 61.7%.
- **Bridging the Gap:** top 10 vs around rank 1000: experts 84%, best fine-tuned model 82.4%. Top 30 vs around
  rank 300: experts 66%, model 63.2%. Closer comparisons are much harder for everyone.

## Why strong patterns are rare
1. Holding the joke fixed removes the biggest source of variation.
2. Scores are noisy: 53% of within-joke variance is signal. In Shahaf, 35% of same-joke pairs reached 80% agreement.
3. Humor depends on the caption and cartoon together, which surface features miss.
4. Captions can be funny in different ways, so averages blur them (Radev).

## Sources
- [Shahaf, Horvitz & Mankoff, *Inside Jokes* (KDD 2015)](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/11/phumor.pdf)
- [Radev et al., *Humor in Collective Discourse*](https://arxiv.org/pdf/1506.08126)
- [Hessel et al., *Do Androids Laugh at Electric Sheep?*](https://arxiv.org/html/2209.06293)
- [Zhang et al., *Humor in AI*](https://arxiv.org/html/2406.10522v2)
- [*Bridging the Creativity Understanding Gap*](https://arxiv.org/html/2502.20356)
