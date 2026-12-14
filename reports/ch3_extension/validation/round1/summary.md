# Extension lexicon: LLM validation

- Sample: 800 captions (8 per topic, 88 near, 88 rest; seed 2026).
- Two blind LLM passes: Cohen's kappa 0.921 on the full label; 58 disagreements adjudicated by a third pass.
- These are LLM labels, not human labels; `label_check_1/2` are left for the human check.

| index | precision | precision_low | precision_high | recall | recall_low | recall_high | scope |
|---|---|---|---|---|---|---|---|
| bootstrap | 0.870 | 0.808 | 0.925 | 0.539 | 0.386 | 0.793 | all topics |
| jeffreys | 0.870 | 0.765 | 0.881 | 0.539 | 0.332 | 0.666 | all topics |
| bootstrap | 0.834 | 0.733 | 0.922 | 0.491 | 0.318 | 0.774 | confirmatory topical |
| jeffreys | 0.834 | 0.698 | 0.874 | 0.491 | 0.262 | 0.624 | confirmatory topical |
| bootstrap | 0.847 | 0.759 | 0.922 | 0.458 | 0.310 | 0.751 | all topical |
| jeffreys | 0.847 | 0.721 | 0.876 | 0.458 | 0.255 | 0.598 | all topical |

