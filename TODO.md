# P3 integration checklist

This branch is the base for the final submission. The data audit, Chapters 1–2,
family audit and public feature release are ready for team review. Open
[results.ipynb](results.ipynb) for the analysis and [the reproduction guide](docs/reproduction.md)
for setup.

- [ ] **Zhiqian** · Integrate the latest Chapter 3 from
  [commit 686211c](https://github.com/HalcoDraco/ADA_FunnyNoCap/commit/686211c).
  Bring in its checks, tables, figures, validation intervals and Wikipedia revision
  register. Keep the 22 original contests and use the shared P3 data loader where needed.
  The standalone checks use caption text, scores, vote counts, descriptions and dates.
  The timing check also needs the Wikipedia pageviews. Include a few annotated examples
  from the existing review if they help explain where the lexicon succeeds and fails.
- [ ] **Zhihao** · Review Chapter 3 and the combined notebook. Check the label-review
  description, reported estimates and links. Run the full notebook from a fresh kernel
  after integration.
- [ ] **Data story** · Build the web story from the
  [project figures](reports/figures/project/) and the Chapter 3 checks. Link the
  published story from the README and merge the reviewed P3 into the official repository.

The [P3 instructions](https://epfl-ada.github.io/teaching/fall2026/cs401/projects/)
describe the final notebook, repository and data story.
