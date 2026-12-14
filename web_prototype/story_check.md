# story_check.md (A10): placeholder verification, data gaps, open questions

## Changelog

**G3 fixes (14 Dec)** to `validation/W1_G3.md` (B1, I2, I4, M1–M9 where story-side) and `W2_G3.md` (I1, I4):
- **W2 I1:**
  - Scene 10 gets a "Does it survive the checks?" sentence. It says news captions do no better with the crowd (`a8_q2_top10_share_topical` vs `_plain`; planned, not post hoc). It also lists exactly what "passes all `a8_q4_checks_passed` checks" means, per `q4_checks/confirmation.csv`: pooled > 0, anchor positive, group-prior null rejected in every regime, no false-positive excess in replays, split-vote sign kept.
  - Card 4 carries the same content in one sentence.
  - `display` strings were added for all `a8_q2_*` and `a8_q4_*` facts.
  - Correction to W2: the 5 checks are **not** "placebo, null, planted recovery, controls, human audit".
- **W1 B1:**
  - The scene 2 card prompts are now reader-facing: "Writing a long caption…", with the answers higher / no difference / lower.
  - A grading map was added: short → `hurts`, original → `hurts`, wording → `none helps`, news → `none`.
  - Card 1 is now "Long captions go with lower ratings… the shortest tenth is no better than average (below it in `a10_shortest_below_uniform` even contests)" (new fact).
  - The punchline now says "not long-winded".
- **W1 I1:** the `VOTES_SAY` lines are now written out in story.md scene 11. Wording accepts "no difference" and "higher". The coordinator's line is used with "effect" replaced by "difference", to keep the wording associative.
- **W1 I2:** the finalist scope is now "the `a8_fin_contests` contests numbered `a10_fin_range`" (new fact, from the `ext_finalists.json` note) in scene 10 and card 4. "2016–2024" was removed from the finalist claim.
- **W1 I4:** "attention swings far more" was removed.
- **W2 I4:** scene 12 now has a "Methods in plain words" accordion: five items, each tagged with its notebook section (§0–§3, plus the extension notebook, which is not yet in `results.ipynb`). This replaces the dense methods paragraph.
- **W1 MINOR items applied:**
  - M1: "Long captions rate lower", "Length goes with rating", "barely goes with the rating".
  - M2: "barely above the coin".
  - M3: core pp values are shown at 1 decimal (placebo 0.2 pp).
  - M6/M7: the `VOTES_SAY` lines for original and news.
  - M8: "captions with the same idea get similar ratings".
- **Word count:** cuts in scenes 2–4, 6–10, 11 (cards, Limits) and 12 kept the total under the 2,950 ceiling.
- **Checker:**
  - The total ceiling is now 2,950.
  - The digit whitelist now allows the notebook section tags `§0`–`§3` and `zhiqian_ch3_extension.ipynb`.

**G1 fixes (14 Dec)** to `validation/W1_G1.md` (B1, B2, I1–I7, plus most MINOR items) and to the story items in `W2_G1.md` (I1–I7):

- **B1 (no causal or prescriptive wording):**
  - The scene 2 options are now "goes with higher ratings / no difference / goes with lower ratings".
  - Scene 7's headline reads "wording goes with only hair-thin rating differences".
  - Scene 9 now says "largest for political topics" and "goes with only".
  - Scene 6 now says "Fitting the picture closely barely goes with rating".
  - The verdict cards are phrased as associations.
  - The punchline is now "Our reading: in past contests the crowd favoured…".
- **B2 (card 4):**
  - It now states "By crowd rating there is no detectable difference".
  - The finalist result is labelled "(extension, 2016–2024, the 213 contests with finalist data)".
  - "High-variance bet that rarely wins" was removed.
- **I1:** the scene 6 headline is now "familiar ideas rate higher, and isolated captions rate lowest". "Typos or keyboard mash" is marked as an illustration.
- **I2:** the Reaper top-10 line is balanced: none in the loneliest tenth and none in the most crowded (new fact `a10_636_top10_in_bottom_decile`).
- **I3:** families are now "very similar captions… provisional", not "near-identical" or "joke is fixed". The scene 7 caveat keeps the 19-of-24 audit.
- **I4:** 0.06 is described as the level "chance alone rarely exceeds" (95th percentile of the null). "May both just follow the same events" was added to the caveat.
- **I5:** the finalists claim now carries its scope (`a8_fin_contests`) and the undocumented-editor caveat. The scene 10 headline says "less often than chance".
- **I6:** the extension placebo was added to scene 10: `a8_q4_canon`, "only partly about the news".
- **I7:** card 1 is now "Mostly: long captions tend to rate lower" and carries the trimming-never-tested caveat.
- **W2 I1:** scene 0 says "Later in the story". Card 5 is the "Final score" closing beat.
- **W2 I2:** scene 7 gains the ICC sentence (`a3_icc_main_uniform22`, shuffled baseline, uneven value), and the caveat says "not the share of humour an idea causes". The scene 6 bridge was softened.
- **W2 I3 and I4:** scene 6 now carries the length and predictability control (`a3_rho_minilm_uniform22_fluency_adj`) and the symmetric word-overlap curve (−0.42 to +0.42 SD, post hoc).
- **W2 I5:** scene 9 says that in one season attention passes only weakly "as a set". Scene 10 explains that over many years attention swings more, gives the extension correlation, and puts "may both follow the same events" in the caveat.
- **W2 I6:** a "Limits" block was added under the verdict cards.
- **W2 I7:** the scene 8 caveat now says that 5 pairs come from an unchecked earlier review (new fact `a10_game_pairs_unchecked`). The words-only and style-only baselines were added (`a6_acc_tfidf_orig`, `a6_acc_style_orig`).
- **MINOR items applied:**
  - Scene 9 numbers are shown unsigned at consistent precision.
  - The `ci_low` display gains its SD unit.
  - Scene 4: "exposure was about even" and "never pooled in rating comparisons".
  - The anchor is now "23 evenly voted" contests.
  - "A smaller dip remains in later years" was added.
  - The bad-cop line says "the lower copy with far fewer votes".
  - Scene 9 says "Not detectably", gives the shares as a comparison, and says "nearly every contest".
  - Card 3 says "consistent in direction but weak in strength".
  - Extension recall is labelled "an LLM check".
  - The glossary gives SD and the "likely range" across drawings or contests.
  - The scene 7 guess is "Pick any".
  - Bridges vary their openings.
- **Not applied:**
  - The W1 M15 provenance change for `a1_window` and `a10_core_years`; the values are unchanged.
  - The W2 M8 "chance would give about half" baseline, which has no fact id.
  - The W2 items aimed at design.md, the data files and the code copies (W2 B1, B2, I8, I9, M2–M5, M11). These belong to the design and data owners, not story.md.

## How this was verified

`W/a10_check_story.py` reads `W/story.md` and `W/facts.json` and runs these checks:
1. Every `{{id}}` exists in `facts.json` and has a `display` string.
2. Every id used is canonical.
3. Reader-facing lines (`>`) contain no bare digits. Two literal strings are whitelisted: the citation "Hessel et al. (2023)" and the model name "SmolLM2".
4. Every caption quoted with `"..."` in reader text exists verbatim in `W/assets/data/*.json`, after normalising curly apostrophes.
5. Every post-hoc fact in reader text carries "(post hoc)" on the same line. Game round counts are exempt.
6. No sentence mixes Ch1–2 pool and caption counts with extension contest counts.
7. Word counts are computed after rendering the displays.

`facts.json` itself is built by `W/a10_build_facts.py`, which also checks id uniqueness. Its build log is pasted at the end.

Commands (run from any directory; the build needs `heavy.lock` because it rereads the 378 raw extension files):

```
/Users/zhiqian/miniconda3/envs/ada/bin/python W/a10_build_facts.py      # -> facts.json, a10_dup_table.md
/Users/zhiqian/miniconda3/envs/ada/bin/python W/a10_write_conflicts.py  # -> facts_conflicts.md
/Users/zhiqian/miniconda3/envs/ada/bin/python W/a10_check_story.py --render   # report below; -> story_rendered.md
```

`W/story_rendered.md` is the script with every placeholder replaced by its display string, for proofreading only. Do not build the page from it.

## Output of `a10_check_story.py` (pasted verbatim, rerun after G3)

## 1. Placeholders vs facts.json

| fact id | exists | display | post hoc | canonical? | used in |
|---|---|---|---|---|---|
| `a10_636_extreme_gap_pp` | yes | +2.88 pp | False | yes | Scene 9 |
| `a10_636_top10_in_bottom_decile` | yes | none | True | yes | Scene 6 |
| `a10_636_top10_in_top_decile` | yes | none | True | yes | Scene 6 |
| `a10_636_top10_n` | yes | 10 | True | yes | Scene 6 |
| `a10_636_topical_captions` | yes | 24 | False | yes | Scene 9 |
| `a10_badcop_high` | yes | 1.40 | False | yes | Scene 7 |
| `a10_badcop_low` | yes | 1.09 | False | yes | Scene 7 |
| `a10_core_recall_floor` | yes | about 50% | False | yes | Scene 9, Scene 11 |
| `a10_core_years` | yes | 2018–19 | False | yes | Scene 9 |
| `a10_ext_years` | yes | 2016–2024 | False | yes | Scene 9, Scene 10, Scene 11 |
| `a10_fin_range` | yes | 615 to 831 | False | yes | Scene 10, Scene 11 |
| `a10_game_pairs_unchecked` | yes | 5 | False | yes | Scene 8 |
| `a10_hero_drawing` | yes | 636 | False | yes | Scene 1 |
| `a10_hook_gap_range` | yes | 0.31 to 0.47 points | True | yes | Scene 0 |
| `a10_longest_below_uneven` | yes | 350 of 359 | False | yes | Scene 5 |
| `a10_longest_below_uniform` | yes | 21 of 22 | False | yes | Scene 5 |
| `a10_scale` | yes | 1–3 | False | yes | Scene 1 |
| `a10_shortest_below_uniform` | yes | 17 of 22 | False | yes | Scene 11 |
| `a1_ch3x_anchor` | yes | 23 | False | yes | Scene 10 |
| `a1_window` | yes | October 2018 to April 2019 | False | yes | Scene 4 |
| `a2_c636_best_mean` | yes | 1.66 | False | yes | Scene 1 |
| `a2_c636_captions` | yes | 2,930 | False | yes | Scene 1 |
| `a2_c636_longest_z` | yes | −0.29 SD | False | yes | Scene 5 |
| `a2_c636_median_mean` | yes | 1.29 | False | yes | Scene 1 |
| `a2_c636_median_votes` | yes | 375 | False | yes | Scene 3 |
| `a2_c636_share_funny` | yes | 6% | False | yes | Scene 1 |
| `a2_c636_share_not_funny` | yes | 76% | False | yes | Scene 1 |
| `a2_c636_total_ratings` | yes | 1,098,739 | False | yes | Scene 1 |
| `a2_course_pools` | yes | 381 | False | yes | Scene 5, Scene 11, Scene 12 |
| `a2_longest_below_avg` | yes | 371 | False | yes | Scene 5, Scene 11 |
| `a2_longest_z_uniform` | yes | −0.22 SD | False | yes | Scene 5 |
| `a2_rho_uneven` | yes | 0.96 | False | yes | Scene 4 |
| `a2_rho_uniform` | yes | 0.03 | False | yes | Scene 4 |
| `a2_uneven_pools` | yes | 359 | False | yes | Scene 4, Scene 12 |
| `a2_uniform_captions` | yes | 137,879 | False | yes | Scene 4, Scene 9 |
| `a2_uniform_pools` | yes | 22 | False | yes | Scene 4, Scene 6, Scene 9, Scene 11, Scene 12 |
| `a2_uniform_ratings` | yes | 26.7 million | False | yes | Scene 4 |
| `a3_decile_gap_minilm_uniform22` | yes | 0.77 SD | False | yes | Scene 6 |
| `a3_decile_gap_minilm_uniform22_ci_high` | yes | 0.88 SD | False | yes | Scene 6 |
| `a3_decile_gap_minilm_uniform22_ci_low` | yes | 0.65 SD | False | yes | Scene 6 |
| `a3_icc_main_uneven359` | yes | 0.15 | False | yes | Scene 7 |
| `a3_icc_main_uniform22` | yes | 0.66 | False | yes | Scene 7 |
| `a3_icc_main_uniform22_shuffled` | yes | 0.04 | False | yes | Scene 7 |
| `a3_ph_tfidf_decile_bottom_z_uniform22` | yes | −0.42 SD | True | yes | Scene 6 |
| `a3_ph_tfidf_decile_top_z_uniform22` | yes | +0.42 SD | True | yes | Scene 6 |
| `a3_positive_minilm_uniform22` | yes | 22 of 22 | False | yes | Scene 6, Scene 11 |
| `a3_rho_minilm_uniform22` | yes | 0.20 | False | yes | Scene 6 |
| `a3_rho_minilm_uniform22_fluency_adj` | yes | 0.20 | False | yes | Scene 6 |
| `a4_clip_median_rho` | yes | 0.020 | False | yes | Scene 6 |
| `a4_clip_positive_drawings` | yes | 14 of 22 | False | yes | Scene 6 |
| `a4_fam_uniform_main_coverage` | yes | 9.6% | False | yes | Scene 7 |
| `a4_review_families` | yes | 24 | False | yes | Scene 7, Scene 12 |
| `a4_review_same_punchline` | yes | 19 | False | yes | Scene 7, Scene 12 |
| `a5_beta_exclamation_orig` | yes | −0.037 SD | False | yes | Scene 7 |
| `a5_beta_surprisal_orig` | yes | −0.039 SD | False | yes | Scene 7 |
| `a5_caption_se_median` | yes | 0.039 points | True | yes | Scene 7 |
| `a5_excl_pairs_n` | yes | 7 | True | yes | Scene 7 |
| `a5_excl_pairs_without_higher` | yes | 4 | True | yes | Scene 7 |
| `a5_ext_r2` | yes | 0.44% | False | yes | Scene 7 |
| `a5_n_features` | yes | 17 | False | yes | Scene 7, Scene 12 |
| `a5_orig_r2` | yes | 1.7% | False | yes | Scene 7, Scene 11 |
| `a5_rating_sd_median` | yes | 0.090 points | True | yes | Scene 7 |
| `a6_acc_style_orig` | yes | 51.2% | False | yes | Scene 8 |
| `a6_acc_stylelm_orig` | yes | 53.8% | False | yes | Scene 8, Scene 11 |
| `a6_acc_stylelm_orig_ci` | yes | 52.2% to 55.3% | False | yes | Scene 8 |
| `a6_acc_tfidf_orig` | yes | 50.6% | False | yes | Scene 8 |
| `a6_chance` | yes | 50% | False | yes | Scene 8, Scene 11 |
| `a6_game_hook_pairs` | yes | 4 | True | yes | Scene 0 |
| `a6_game_vs_gap_range` | yes | 0.06 to 0.22 points | True | yes | Scene 8 |
| `a6_game_vs_pairs` | yes | 7 | True | yes | Scene 8, Scene 11 |
| `a6_pairs_orig` | yes | 11,137 | False | yes | Scene 8 |
| `a7_extreme_gap_above` | yes | 22 of 22 | False | yes | Scene 9, Scene 11 |
| `a7_extreme_gap_pp` | yes | 1.4 pp | False | yes | Scene 9, How to read the numbers (glossary, placed as a small sidebar after scene 3 and repeated in scene 12) |
| `a7_kind_persistent_politics_pp` | yes | 1.8 pp | False | yes | Scene 9 |
| `a7_lexicon_topics` | yes | 20 | False | yes | Scene 9, Scene 12 |
| `a7_matched_plain_somewhat_funny` | yes | 16.7% | False | yes | Scene 9, How to read the numbers (glossary, placed as a small sidebar after scene 3 and repeated in scene 12) |
| `a7_matched_topical_somewhat_funny` | yes | 15.3% | False | yes | Scene 9, How to read the numbers (glossary, placed as a small sidebar after scene 3 and repeated in scene 12) |
| `a7_no_trump_pp` | yes | 1.0 pp | False | yes | Scene 9 |
| `a7_placebo_canon_pp` | yes | 0.2 pp | False | yes | Scene 9 |
| `a7_precision` | yes | 94% | False | yes | Scene 9 |
| `a7_rating_above` | yes | 11 of 22 | False | yes | Scene 9, Scene 11 |
| `a7_rating_gap_ci` | yes | −0.08 to +0.20 SD | False | yes | Scene 9 |
| `a7_rating_gap_sd` | yes | +0.06 SD | False | yes | Scene 9 |
| `a7_recall` | yes | 86% | False | yes | Scene 9 |
| `a7_topical_share` | yes | 2.6% | False | yes | Scene 9 |
| `a8_fin_contests` | yes | 213 | False | yes | Scene 10, Scene 11 |
| `a8_fin_expected` | yes | 19.7 | False | yes | Scene 10, Scene 11 |
| `a8_fin_nocovid_expected` | yes | 11.7 | True | yes | Scene 10 |
| `a8_fin_nocovid_observed` | yes | 3 | True | yes | Scene 10 |
| `a8_fin_observed` | yes | 5 | False | yes | Scene 10, Scene 11 |
| `a8_lex_topics` | yes | 100 | False | yes | Scene 12 |
| `a8_llm_recall` | yes | 58% | False | yes | Scene 10, Scene 11 |
| `a8_n_captions` | yes | 2,255,721 | False | yes | Scene 10 |
| `a8_n_contests` | yes | 378 | False | yes | Scene 10, Scene 12 |
| `a8_q1_mean_rho` | yes | 0.31 | False | yes | Scene 10 |
| `a8_q1_null_q95` | yes | 0.06 | False | yes | Scene 10 |
| `a8_q2_top10_share_plain` | yes | 10.0% | False | yes | Scene 10, Scene 11 |
| `a8_q2_top10_share_topical` | yes | 9.2% | False | yes | Scene 10, Scene 11 |
| `a8_q3_all` | yes | 0.79 pp | False | yes | Scene 10 |
| `a8_q3_all_above` | yes | 332 of 366 | False | yes | Scene 10, Scene 11 |
| `a8_q3_anchor` | yes | 1.36 pp | False | yes | Scene 10 |
| `a8_q3_epoch_P3` | yes | 0.47 pp | False | yes | Scene 10 |
| `a8_q4_canon` | yes | 0.34 pp | False | yes | Scene 10 |
| `a8_q4_checks_passed` | yes | 5 | False | yes | Scene 10, Scene 11, Scene 12 |
| `a8_q5_P3_nocovid` | yes | 1.19 pp | False | yes | Scene 10 |

105 distinct ids, 164 placeholder uses; all exist: True; all have display: True

## 2. Reader-text checks

- caption verified in assets/data: "Yes, we all had the potato salad. Why?" (Scene 1)
- caption verified in assets/data: "Yes, we all had the potato salad. Why?" (Scene 3)
- caption verified in assets/data: "The Grim Reaper is not allowed!!!" (Scene 3)
- caption verified in assets/data: "Oh? You think I'm the bad cop?" (Scene 7)
- caption verified in assets/data: "Still managing Trump Tower?" (Scene 9)

## 3. Word counts (reader-facing text, placeholders rendered)

| Section | body words | all reader words |
|---|---|---|
| Page title | 0 | 19 |
| Scene 0 · Hook game | 75 | 121 |
| Scene 1 · Hero 636 | 88 | 127 |
| Scene 2 · Four questions | 57 | 129 |
| Scene 3 · How the contest works | 77 | 123 |
| Scene 4 · Can you trust this data? | 89 | 163 |
| Scene 5 · Advice 1: keep it short | 81 | 159 |
| Scene 6 · Advice 2: be original? | 139 | 198 |
| Scene 7 · Advice 3: polish the wording | 144 | 217 |
| Scene 8 · Game vs model | 126 | 197 |
| Scene 9 · Advice 4: joke about the news | 131 | 279 |
| Scene 10 · Extension: does it hold beyond {{a10_core_years}}? | 116 | 250 |
| Scene 11 · Verdicts and limits | 13 | 459 |
| Scene 12 · Methods, data, team, AI disclosure | 20 | 368 |
| How to read the numbers (glossary, placed as a small sidebar after scene 3 and repeated in scene 12) | 0 | 134 |

Total reader-facing words: 2943 (target 2,200-2,950 after G3; the methods block may exceed 2,800)

## 4. Problems

None.

## Output of `a10_build_facts.py` (pasted verbatim)

```
facts merged: 645 from agents + 25 A10-derived = 670 unique ids
within-agent repeated ids: [('a2_random540_captions', 'A2', 'DIFFERENT')]
duplicate groups: 68; duplicate ids: 85; disagreements: []
ids used in story: 105; displays written: 134
a10_ch3x_rows_contests_csv 2255867
a10_ch3x_no_text_rows 146
a8_n_captions 2255721
a10_core_recall_floor 0.5
a10_core_rest_weight 1285
a10_core_rest_sample 100
a10_core_rest_missrate_bound 3
a10_636_top10_in_top_decile 0
```

## Scenes with missing or weak data

| Scene | Gap | Effect on the page |
|---|---|---|
| 0, 8 | Hook pairs are hand-picked (post hoc). The 5 of 7 vs-model families (`a10_game_pairs_unchecked`, now stated in the scene 8 caveat) come from the P2 review file, and their P3 family membership could not be re-checked (A6). There are no per-pair model predictions. | The reader is compared with the model's overall `a6_acc_stylelm_orig`, never round by round. This is stated in the scene 8 caveat. |
| 1, 6 | `similarity_636.json` captions are unfiltered. The pool contains swearing and keyboard mash, and **no profanity list ships in W**. | The builder must add a small blocklist and hide flagged captions by default (D3 scenes 1 and 6). |
| 4 | The D1/A9 idea of one dot per *export* file (Gini and ρ per source file, figure 02) has no export. Per-*pool* `exposure_gini` and `exposure_rho` exist in `length_by_pool.json`. | Use the per-pool strip, as written in scene 4. |
| 6 | Per-pool MiniLM ρ is not available locally. The 636 cloud and the per-pool beeswarm are a TF-IDF reconstruction (post hoc), while the reader text quotes the official MiniLM medians. "Winners are rarely the most copied" rests on **one drawing** (`a10_636_top10_in_top_decile`, post hoc). | Decision 2 applied: the claim now follows the 22-pool evidence. The 636 detail is labelled a one-drawing illustration (post hoc). |
| 7 | There is no predictability pair (the SmolLM2 scores are not local). The coefficient table is digitised from the committed SVG. Family membership on 636 is not verified, so the "beam me up" pair is not used in reader text. The noise example (bad cop) comes from an **uneven** drawing (613). | Decision 3 applied: it is labelled "one illustration, not evidence, from an uneven-exposure contest". |
| 9 | The optional Wikipedia weekly headline per tile is still [P] (not exported). | The tiles use `top_topics` (D3 says this is enough). |
| 10 | 12 contests have `q3_gap_pp = null`. The "Without COVID" finalist and epoch rows are post hoc. | Draw those contests hollow. The post-hoc badge on the toggles is specified in the component notes. |
| 12 | No repo URL is published (decision 1). | Plain text "results.ipynb in the project repository". |

No scene lacks the data for its headline claim.

## Coordinator decisions applied (14 Dec)

1. **Notebook link.** No URL. Scene 12 reads "Code and full analysis: results.ipynb in the project repository". The repo and notebook URLs were removed from the component notes; only the public data-credit links (arXiv, ACL Anthology) remain there.
2. **"Be original".** Scene 6 now follows the 22-pool evidence:
   - crowdedness goes with a higher rating in `a3_positive_minilm_uniform22` contests, typical ρ `a3_rho_minilm_uniform22`;
   - the official decile gap is `a3_decile_gap_minilm_uniform22` (`_ci_low` to `_ci_high`);
   - the steepest step is at the isolated end, `a3_ph_tfidf_decile_bottom_z_uniform22` (post hoc);
   - the drawing 636 top captions are shown only as "one drawing as illustration" (post hoc).

   The verdict card reads "Don't be odd or garbled; a familiar idea is no handicap — and on average it helps a bit." Note: "mostly because isolated captions lose" was softened to "the steepest step is at the lonely end". The TF-IDF decile curve is roughly symmetric, with bottom −0.42 vs top +0.42 SD (see `facts_conflicts.md` C9).
3. **Noise example.** The bad-cop caption is kept, labelled in the text as "one illustration, not evidence, from an uneven-exposure contest". The builder note asks for the same label.
4. **Names and contest.** The team is listed as in BRIEF. "The New Yorker Cartoon Caption Contest" is named once in scene 0 and once in the data credits, with no branding. Scene 0's caveat now says "not the contest's official winner".

## Remaining open questions

1. **Rounding choices.** All displays live in `facts.json` and can be changed in one place: core gap "1.4 pp", without Trump "+1.0 pp", model "53.8%", CLIP "0.020", recall floor "about 50%". Are these OK?
2. **A8 caveat 9** (2,255,867 vs 2,255,721) is resolved: the difference is the 146 no-text rows, `a10_ch3x_no_text_rows`. Updating the repo is the owner's call.
3. **Word budget.** After G3 the page has about 2,950 reader-facing words. The coordinator set the ceiling at 2,950, and the checker now enforces it. Any new text needs an equal cut.
