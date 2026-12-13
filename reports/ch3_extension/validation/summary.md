# Extension lexicon: LLM validation

- Sample: 1413 captions (8 per topic, 88 near, 88 rest, 8 more in-window per news_event topic; seed 2026). Recall uses the main strata only.
- Two blind LLM passes: Cohen's kappa 0.932 on the full label; 92 disagreements adjudicated by a third pass.
- These are LLM labels, not human labels; `label_check_1/2` are left for the human check.

| index | precision | precision_low | precision_high | recall | recall_low | recall_high | scope |
|---|---|---|---|---|---|---|---|
| bootstrap | 0.856 | 0.793 | 0.908 | 0.689 | 0.522 | 0.843 | all topics |
| jeffreys | 0.856 | 0.753 | 0.867 | 0.689 | 0.424 | 0.753 | all topics |
| bootstrap | 0.813 | 0.713 | 0.897 | 0.577 | 0.389 | 0.790 | confirmatory topical |
| jeffreys | 0.813 | 0.677 | 0.856 | 0.577 | 0.305 | 0.657 | confirmatory topical |
| bootstrap | 0.831 | 0.745 | 0.902 | 0.615 | 0.431 | 0.807 | all topical |
| jeffreys | 0.831 | 0.710 | 0.861 | 0.615 | 0.348 | 0.691 | all topical |
| in-window point | 0.938 | nan | nan | nan | nan | nan | all topics |
| in-window point | 0.941 | nan | nan | nan | nan | nan | confirmatory topical |
| in-window point | 0.948 | nan | nan | nan | nan | nan | all topical |

## Reading

- The analysis groups use **in-window** matches: their precision is 0.94 for the confirmatory topical topics (point estimate, tagged-count weighted). The lower any-date precision (0.81) comes from matches outside a topic's news window, which the groups do not count as topical (e.g. ukraine_war 0.13 at any date vs 0.60 in window: "Putin" in 2017-19).
- Recall about 0.58 (wide interval): roughly 4 in 10 topical captions are missed by the lexicon and sit in `plain`. If the missed topical captions resemble the tagged ones, this dilutes topical-vs-plain differences (attenuation) rather than creating them.
- Weak topics in window (confirmatory topical): trump_taxes 0.50 ("taxes" without Trump), anti_vax 0.50, ukraine_war 0.60, north_korea 0.63.
- Control film topics score low (godzilla_vs_kong 0.00, dc_films 0.13, marvel_mcu 0.38) because both LLM passes read bare character names (Godzilla, Batman, Superman) as generic, while the lexicon counts them as the franchise. This is an ambiguity of the instructions for controls; it does not affect topical groups.
- Per-topic values: `per_topic.csv`. Round 1 (78 topics, archived) gave κ 0.921 and pooled any-date precision 0.834 / recall 0.491 for confirmatory topical topics.
