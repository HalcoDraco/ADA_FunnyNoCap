# P3 integration: handoff (state on 2026-12-14)

## Status on 2026-12-15 (Nathan's session took over; nothing committed or pushed)
- **Final reader pass (15 Dec, Nathan's request; overrides AGENTS §1/§2 reader traceability, §7 footnotes/sources,
  §8 reveal/masked-line/lit/count-up vocabulary and the D1b "Caveat." label).** The page is self-contained:
  - No source popovers, per-scene source lists, facts index or reader badge. Numbers are still checked at build
    time (`facts.ts` fails on unknown ids; lint-digits). The lint's `#s12-index` cross-check was removed with the index.
  - No notebook/cell references, "post hoc" badges, ribbons or "Caveat:" prefixes. Caveats are folded into the prose
    ("an extra view we added later", "a check we planned in advance"); the guess gates in s04/s07/s09 are gone.
  - Motion: no text reveals; s09's mix→magnify Flip became a 0.3 s crossfade; stamp pops, tab-in and the bouncy pin
    drop removed. Kept: s07 Flip regroup, scrolly state changes, s05 dot drop, s03 ladder.
  - Bugs: s05 dots hidden before the guess + "Guess again"; s03 "Clear and vote again"; s07 "!" duel "Play again";
    s10 COVID step highlights its tab, era P5 labelled "Ukraine", regime codes replaced by plain names; s06 fades
    0.3 s; s07 all-capitals row marked "very rare"; s12 team list no longer clipped; s04 recomputation badge removed.
  - New: s09 opens with six real news captions (exported examples, one per topic, spread over the season,
    "picked for readability, not at random"). An s11 summary chart was skipped: the verdict cards already show each
    result against its baseline.
- **Step 1 done.** `scripts/p3_update.py` now also writes `p3_eras.json` (cell 84, cross-checked with
  `q5_time/effects_by_time.csv` and `composition_by_epoch.csv`), refreshes the era rows of `ext_split_by_regime.json`
  at full precision with "without COVID" planned for P3/P4 and post hoc elsewhere (D1, revised), patches two s09 stamps in `ch3_checks.json` (A6:
  controls = cell 63 row, +0.36 pp; B3), and adds `p3_covid_share_topical_P3`, `p3_q3_covid_P3`, `p3_fin_p_pct`,
  `p3_q1_controls_rho`/`_p` (B13). It re-reads `a7_precision`/`a7_recall`/`a7_topical_share`/`a7_lexicon_topics` and
  `a10_core_recall_floor` ("52%", D5) from the merged notebook; a `meta()` helper relabels facts (V2 #2, D1). Facts
  whose source is a v1 working file are re-pointed to the `website/src/data/` or `public/data/` file and flagged `new`.
- **Step 2 done.** `STORY_P3.md` holds every new story string (33), grouped by scene, plus the new table labels.
- **Step 3 done.** s04/s06/s12 contest-540 labels (D4); s06 "travels, but smaller" + image-fit figure (D9, C2,
  C10); s07 V2 #1, #3–#7 and B11; s08 extension paragraph + accuracy figure, caveat and model wording (D8, V2 #2,
  #8); s09 recall (A3, D5), "votes at both ends of the scale" (B1), single-topic wording (B3); s10 COVID note and
  steps (D1, D2), era table from the notebook (D3), "Which news splits the crowd?" figure (D7, C6), finalists p,
  limits of the checks (B9), headline (B12), control topics (B13), human-check caveat; s11 B6, B7, "What travels"
  and the limits line; s12 extension tag, precision weights, glossary (B10), contributions table (README),
  research links, Hugging Face link, AI disclosure = notebook cell 90 verbatim (D6). New shared component:
  `src/components/IntervalChart.astro` (SSR dot-and-interval rows, used by the three new figures).
- **Step 4 done** for `OVERRIDES.md` (OV-52) and `COPY_ADDITIONS.md` (P1–P8). Not edited: `docs/DECISIONS.md`,
  AGENTS.md §6 (still says the LM gain is uncertain; ask the team).
- **Step 5 done.** `npm run check`, `npm run build` (lint-story, lint-digits clean), `dist_check` PASS, `js_budget`
  PASS (156.9 KB gz), full `check.sh` matrix PASS (8 runs, 0 console errors). Chrome on this machine: the Playwright
  build, `CHROME=$HOME/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome`. Node: `nvm use 22.24.0`
  (22.23.4 is not installed; `engines` accepts it).
- **D1 revised (later on 15 Dec).** P3/P4 "without COVID" (+1.19, +0.84 pp) are now labelled **planned**
  (Zhiqian's `q5_time/summary.md`: "The P3–P4 with/without COVID rows were planned"; `p3_update.py` checks them
  against `covid.csv`). P0–P2, P5–P6, the trend, the overall top-10% and the finalist variants stay post hoc. s10:
  no post hoc badge on the COVID toggle, note and step 3 reworded, era table cells marked "(planned)"/"(post hoc)".
  The notebook's cell 84 comment (Zhihao's merge) calls the whole column post hoc. **Resolved 15 Dec: Zhihao confirmed
  P3/P4 were planned and the other periods post hoc; the notebook comment was a mistake.** The site already matches.
  Fixed by Nathan on 15 Dec: `results.ipynb` cell 83 ("planned for P3–P4; … other periods … after seeing the results")
  and the cell 84 comment; cells 75–76 (overall and finalist variants) are post hoc and unchanged. Text-only edit, outputs
  unchanged, so `reports/execution_summary.json` `notebook_sha256` was updated to the edited file.
  After this change: p3_update, `npm run check` and `npm run build` pass; the `check.sh` browser matrix was not re-run.
- **Step 6 done (15 Dec).** V1 (s00–s06) and V3 (s09–s11) re-run; every finding checked against the notebook
  before fixing. Fixed:
  - s00: no head count ("readers send in thousands of captions, and online voting rates them").
  - s03: rule for the three Reaper examples (cell 4); pp glossary says "at the same rating" (also s12). The matched
    shares 15.3%/16.7% differ by exactly the extreme gap 1.39 pp; V1's "16.6%" is the notebook's unmatched share, so
    the numbers stay. The "Likely range" glossary uses the s12 (B10) text.
  - s04: "plays favourites" → exposure described, not an algorithm (cell 10); uneven files labelled "Pool", not
    "Contest" (cell 12), also in the s04 chart and the s05 strip.
  - s06: why the uneven link is smaller (noisier, adaptive ratings, cell 28); "the single random-allocation contest";
    the TF-IDF claim limited to the course contests (TF-IDF is lower on 540); image fit defined as CLIP scene
    alignment plus the drawing-635 selection rule (cell 29); "no further gain above the middle" (C2); `p3_fit_*` facts
    now `post_hoc: true`, matching the badge (C2).
  - s09: the recall sentence follows cell 58 (none of the 100 "other" captions; rule fixes chosen on the same sample);
    the attention test adds the Amazon control (cell 60); core gaps at 2 dp from the cell 65 robustness table (1.39,
    1.77, 1.01, 0.24 pp; cross-checked with `reports/ch3_checks`); `length` stamp re-sourced to
    `reports/ch3_world_report.md` (+0.014, 22/22; not in the merged notebook).
  - s10: COVID toggle announcement "left out (planned for the two COVID eras, post hoc for the others)"; the COVID note
    says "other eras" (P0–P2 are post hoc too).
  - s11: no "often typos"; the news verdict follows cell 76 ("not higher", not "lower"; the top-10% shortfall comes from
    COVID captions, post hoc); "What travels" says the language scores' extra edge over style (52.4% vs 52.1%) does not
    hold up.
  New strings are in `STORY_P3.md` (42). Checks after the fixes: p3_update `--check`, `npm run check` (0 errors),
  build (lint-story, lint-digits clean), dist_check PASS, js_budget PASS (157.0 KB gz), `check.sh` matrix PASS (8 runs,
  0 console errors).
- **Open:** the website AI sentence for the team to confirm, B5 (19/24 interval),
  `docs/DECISIONS.md`, and the team items below.


The task, from the user:
0. check the site runs;
1. merge `origin/zhihao/p3-integration` into `website`;
2. read the merged `results.ipynb`;
3. plan the story changes;
4. implement them;
5. verify that every number uses the correct data;
6. check that the story is rigorous and statistically correct.

The work stopped partway (usage limit). This file is the complete state.

## Done
- **Step 0.** Before the merge: `npm ci`, `npm run check` and `npm run build` OK; lint-digits clean; `dist_check` PASS; `js_budget` PASS (104 KB gz); full check.sh matrix of 8 runs PASS.
- **Step 1.** Merge commit **46f8408**, not pushed. The user's request overrode the AGENTS.md rule "never merge"; tell them. The teammates' branch deleted root `CLAUDE.md`, `PLAN.md`, `project_statement.md`, `docs/development.md` and `reports/review/semantic_families_review.csv` (still at f532ff1). It also renamed `zhiqian_ch3_world_eda.ipynb` to `notebooks/topic_lexicon.ipynb`.
- **Environment.** Node comes from nvm in `~/.nvm` (v22.23.4, not in the shell profile). Run: `export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"; cd website && nvm use`. Browser checks need: `CHROME=/usr/bin/google-chrome TMPDIR=/tmp/claude-1000/cwt SCRATCH=<dir>` (the short TMPDIR avoids "socket path too long").
- **Permissions.** At the user's request, `~/.claude/settings.json` now allows Bash/Read/Edit/Write/NotebookEdit; `gh` and `git push` still ask. To revert: remove `allow` and put `Bash(git *)` back under `ask`.
- **New `scripts/p3_update.py`** (stdlib only; docstring explains it).
  - Reads facts and figure data from the merged `results.ipynb` (rendered tables and Markdown) and `reports/`, with cross-checks against the notebook. Regenerates `fact_ids.ts` and `fact_index.json` from usage in `src/`. Adds `p3_story` (the `- ` bullets of `STORY_P3.md`) to `scripts/story_corpus.json`, and a `p3_update` block to the manifest.
  - `python3 -I website/scripts/p3_update.py --check`: all readers now pass; it reports 8 outputs stale, meaning **not yet written**. Run it without `--check` once STORY_P3.md exists.
  - Facts it adds: `p3_pools_total`, `p3_captions_total`, `p3_positive_minilm_uneven`, `p3_rho_minilm_540`, `p3_rho_tfidf_uniform`/`_uneven`, `p3_fit_mid_vs_low(_ci)`, `p3_fit_high_vs_mid(_ci)`, `p3_review_contrastive`/`_uncertain`/`_strict_fragments`, `p3_acc_style_ext`, `p3_pools_pred_ext`, `p3_acc_stylelm_540`, `p3_acc_style_540`, `p3_lm_gain_orig(_ci)`, `p3_q3_politics`/`_news`/`_issues`/`_no_trump` and `p3_fin_p`.
  - Facts it re-reads: `a3_rho_minilm_uneven359`, `a4_review_families`, `a4_review_same_punchline` and `a6_acc_stylelm_ext`.
  - Figure files: `p3_prediction.json`, `p3_image_fit.json`, `p3_divisive.json`.
- **`scripts/lint-story.mjs`** also accepts strings that are `- ` bullets of STORY_P3.md (`corpus.p3_story`; empty until p3_update runs). This change still needs `npm run check`.
- Nothing else in `src/` has been edited yet.

## Next steps, in order
1. **Extend `p3_update.py`:**
   - (a) `p3_eras.json` from notebook cell 84 (`extension.epoch_table()`: regimes, contests in the split, topical share, COVID share of topical, gap, gap without COVID), cross-checked with `reports/ch3_extension/q5_time/{effects_by_time,composition_by_epoch}.csv`.
   - (b) Refresh `src/data/ext_split_by_regime.json` from the merged CSVs at full precision. Its 4-decimal values are rounded again on display: P5 without COVID 0.69499 shows **+0.70** where the notebook prints **+0.69**. Also set `post_hoc: true` on all `epoch_no_covid` rows (see D1).
   - (c) New facts:
     - `p3_covid_share_topical_P3` (72.92 → "73%", cell 84)
     - `p3_q3_covid_P3` (COVID vs plain, Q3, P3 in `q5_time/covid.csv`, 0.2268 → "+0.23 pp"; cell 85)
     - `a10_core_recall_floor` re-read from cell 58 ("could be as low as 0.52" → "52%"; was "about 50%")
     - the finalist p as a percentage ("0.13%")
   - (d) A `meta(fid, **fields)` helper for label- and provenance-only patches.
   - (e) Re-point facts whose `source_file` is `W/…`, `ch3_website_artifact/…` or a deleted notebook, or whose branch is stale, to merged files where a reader exists (`reports/ch12_replication.json` structure: `neighbours`, `families`, `mean_family_icc`, `wording_fits`, `prediction`, `family_review`, `repeated_text_sensitivity`).
2. **Write `website/STORY_P3.md`** (the draft bullets below), then run p3_update.
3. **Edit the sections** (drafts below):
   - New SSR figures:
     - s06 image-fit two-row interval chart (`p3_image_fit.json`)
     - s08 accuracy by group × model with a 50% coin line (`p3_prediction.json`)
     - s10 "Most of it is political" forest (`p3_divisive.json`; reuse the `.s10-fo__*` CSS)
   - Each figure gets a table view.
4. **Docs:**
   - `COPY_ADDITIONS.md`: a "P3 integration" table, plus updates to B3 rows #3 and #7 (the 540 labels).
   - `OVERRIDES.md` OV-52: the P3 copy corpus, `p3_update.py`, and the merge override.
   - Also `docs/DECISIONS.md`, `NOTES.md` and the README data section.
   - AGENTS.md §6 still says the language-model gain is uncertain: ask the user before editing it.
5. **Checks:**
   - `python3 -I scripts/p3_update.py --check`
   - `npm run check`
   - `npm run build`
   - dist_check, js_budget and the full check.sh matrix; look at the screenshots
6. **Re-run the audits that were stopped:** V1 (s00–s06 contest/idea), V3 (s09–s11 world) and the statistical-rigor review. Their partial scratch work was in the session scratchpad and may be gone. Only V2 (wording) finished; its findings are below.
7. **Final report to the user:** the merge and override; the deleted root files; nvm; the permissions change; the new numbers; the items for the team (section "For the team").

## Verified discrepancies (website vs merged notebook)
- **D1 COVID, planned or post hoc.**
  - The site says removing COVID was "planned for the two COVID eras".
  - The notebook (cells 74, 83, and the cell 84 code comment) says all "without COVID" values were added after seeing the results. `effects_by_time.csv` marks `topical_no_covid` as `post_hoc=True` for every era.
  - `docs/ch3_extension_design.md` Q5 ("COVID as a super-event", `q5_time/covid.csv`) and `ch3x_results.py` call the P3/P4 rows planned.
  - Decision: follow the notebook and label everything post hoc (conservative). Report the conflict to the team.
  - **Revised 15 Dec (Nathan):** P3 and P4 are labelled planned (`q5_time/summary.md`: "The P3–P4 with/without COVID rows were planned"; values cross-checked against `covid.csv`). P5–P6, the trend, the overall top-10% and the finalist variants stay post hoc. The notebook's cell 84 comment is too broad; asked the team.
- **D2 Mechanism.** The s10 step 3 text "Count them as plain" is wrong for the era values and the overall +0.95. In `ch3x_q5_time.py:391` (`topical & ~covid`) and `ch3x_q4_checks.py:392` ("captions dropped"), COVID captions are **dropped**: the plain group is unchanged. For the finalists, the `remove` method does make COVID captions plain (design doc, post hoc log), so that label is right.
- **D3 Era table.**
  - Site: contests per era from the timeline (42/87/53/41/55/36/64 = 378).
  - Notebook: contests in the split (35/86/51/40/55/36/63 = 366).
  - The site's "COVID share" is a share of all captions; the notebook's is a share of topical captions (P3 72.9%).
  - Rebuild the table from `p3_eras.json`.
- **D4 Contest 540.** The site calls it "sanity check only" in S04 step 2 and table, ExposureChart (label and svgLabel), LengthStrip line 289, S06 `groupName`, SimilarityExplorer `N540` and its lane labels, and S12. The notebook (cells 10, 46): "its own replication case; already inspected during development".
- **D5 Recall floor.** "About 50%" should be 52% (cell 58).
- **D6 s12 is stale:**
  - the extension tag names a deleted notebook;
  - the AI disclosure is older than cell 90;
  - "Meet the data" calls 540 a sanity check.
- **D7 s10 lacks:**
  - "most of it is political" (cell 79);
  - "after correcting for 48 tests, no individual topic passes" (cell 73);
  - finalists p = 0.0013 (cell 76);
  - "the human check covers dated news topics only, and reviewers could see the LLM labels" (cells 69, 88).
- **D8 Prediction.** s08 lacks "The language scores do not consistently improve transfer" (cell 48): 52.4% vs Style 52.1% in 356 uneven pools; 47.5% vs 54.5% on 540; the even-contest gain is +2.57 pp [+0.83, +4.31] (cell 49).
- **D9 Idea.** s06 lacks "the association travels, but weakens" (cell 25: uneven 0.133, positive in 352 of 359; 540 0.430; TF-IDF at least as strong) and the image-fit deciles (cell 30: +0.14 SD [+0.08, +0.20]; −0.04 [−0.12, +0.04]).
- **Still to settle in the V3 rerun:** the s09 controls stamp (+0.48 pp on the site vs +0.36 in cell 63), and the re-pointing of `a7_precision`/`a7_recall` (cell 57).

## Wording audit (V2), verified by me where marked ✓
All s07/s08 numbers match `ch12_replication.json` and cells 35/38/42/47/49. The examples, pairs and game rounds reproduce from raw data. A family reconstruction from cached vectors gives P3's families to within 1. Corrections:
1. ✓ **s07 FamilyContrast, Reaper tile.** "closest pair by meaning" is wrong. `neighbour_examples()` picks pairs at target similarities of 0.55 and 0.93, and 45 captions in 636 have a neighbour at 0.93 or more. Say "an example pair picked by meaning similarity, without looking at ratings".
2. ✓ **s08 caveat.** "5 pairs from an earlier family review we could not re-check" is wrong: the f532ff1 review CSV has `same_joke` and `reviewer` empty in all 24 rows (never judged). Also relabel the facts `a10_game_pairs_unchecked` and `a6_game_vs_pairs` ("within reviewed families" holds for only 2 of 7).
3. ✓ **s07 body 3.** "pairs differing only by an exclamation mark" is wrong; other punctuation differs too (`wording_pairs.json` caveats). Say "pairs with the same words, one with '!'".
4. ✓ **s07 "False friend".** "a human reviewer marked them 'shared topic only'" is wrong: an LLM proposed the label and Roger accepted it (`protocol.json` `reviewer_provenance`). The notebook's term is "contrastive".
5. **s07 BadCopTwins note.** "the noise floor any wording difference has to beat" overclaims. The gap is 4.8 SE with 209 vs 43 votes. In uneven pools, exact duplicates exceed 2 SE in 18% of pairs (2.1% with balanced votes, 41% without), so this is adaptive lock-in.
6. **s07 CoefPlot.** All capitals shows as clear after Holm with no caveat. Cell 41: very rare (about 20 captions in families), so it "cannot support a general writing rule".
7. **s07 caveat and s12.** "19 of 24" omits 3 contrastive and 2 uncertain, the quota sample (20 of 24 from uneven contests; not a purity estimate), and that the strict cut fragments 18 of 19 good families.
8. **s08 prose.** 53.8% is the mean of 22 per-drawing accuracies, not a pooled rate over 11,137 pairs. "Word choice" should be word frequency (Style sees no word identities).
9. **s12 "The wording".** Add precision weights; in the even contests neither association passes Holm at the strictest cut (cell 45).
10. **Provenance.**
    - Facts tagged `origin/roger/p3-preparation (f11858d)` point to files byte-identical at 46f8408.
    - The locator "results.ipynb cell 63" should be cell 87 (cells 47/48 for `a6_acc_stylelm_ext`).
    - `W/…` and `ch3_website_artifact/…` files do not exist; the values come from raw data plus `src/data/*.json`.

## Draft copy for STORY_P3.md (one `- ` bullet per string; `{{id}}` = fact)
- So the {{a2_uniform_pools}} even contests ({{a2_uniform_captions}} captions, {{a2_uniform_ratings}} ratings) carry the main results; the uneven ones are a separate replication, never pooled with them in rating comparisons. One contest where captions were shown at random is kept as its own replication case; we had already looked at it while building the analysis.
- The link travels, but weaker: in the {{a2_uneven_pools}} uneven contests the typical correlation is {{a3_rho_minilm_uneven359}}, positive in {{p3_positive_minilm_uneven}}, and in contest 540 it is {{p3_rho_minilm_540}}. Shared words alone do at least as well ({{p3_rho_tfidf_uniform}} in the even contests, {{p3_rho_tfidf_uneven}} in the uneven ones), so the pattern does not hinge on the meaning model.
- Ten fit groups per drawing show why: captions unrelated to the drawing lose, since the middle groups rate {{p3_fit_mid_vs_low}} above the loosest-fit group (likely range {{p3_fit_mid_vs_low_ci}}), but fitting it ever more closely adds nothing: the closest-fit group sits at {{p3_fit_high_vs_mid}} against the middle (likely range {{p3_fit_high_vs_mid_ci}}).
- One illustration, not evidence, from an uneven-exposure contest: the identical caption "Oh? You think I'm the bad cop?" scored {{a10_badcop_high}} and {{a10_badcop_low}}, the lower copy with far fewer votes. Among {{a5_excl_pairs_n}} pairs with the same words, one with an exclamation mark, the one without it wins {{a5_excl_pairs_without_higher}} times, never clearly (post hoc).
- Same text, same drawing, two scores: in uneven contests the software shows a copy that starts badly less often, so an early low score can stick.
- Close in words, opposite in meaning: the machine put these two together; our audit (an LLM's first reading, accepted by a team member) calls them contrastive.
- An example pair from the Reaper drawing, picked by meaning similarity without looking at ratings.
- All capitals is very rare in the even-contest families, so its coefficient cannot support a writing rule.
- Less predictable phrasing and exclamation marks keep their sign at looser and stricter cuts and with precision weights; in the even contests neither clears the multiple-testing bar at the strictest cut, a cut that also splits {{p3_review_strict_fragments}} audited families that shared a punchline.
- Families are machine-made: in an audit of {{a4_review_families}} of them (an LLM's first reading, accepted by a team member; bigger families were likelier to be drawn, so not a purity rate), {{a4_review_same_punchline}} shared one punchline, {{p3_review_contrastive}} reversed a claim and {{p3_review_uncertain}} were unclear. Family agreement is not the share of humour an idea causes.
- Your opponents are a model trained on other drawings, which reads length, punctuation, how common the words are and how predictable the phrasing is, and a coin. On {{a2_uniform_pools}} drawings it had never seen ({{a6_pairs_orig}} pairs), the model was right {{a6_acc_stylelm_orig}} of the time on average (likely range {{a6_acc_stylelm_orig_ci}}), against {{a6_chance}} for the coin; models that read only the words or only the style were barely above the coin ({{a6_acc_tfidf_orig}}, {{a6_acc_style_orig}}). In these rounds the crowd's own gaps are only {{a6_game_vs_gap_range}} (post hoc), so do not be surprised if you feel like a coin.
- The edge does not travel well. On unseen drawings in {{p3_pools_pred_ext}} uneven contests, the model is right {{a6_acc_stylelm_ext}} of the time, barely above style alone ({{p3_acc_style_ext}}); on contest 540 it falls to {{p3_acc_stylelm_540}}, below style alone ({{p3_acc_style_540}}), though one drawing is an unstable test. The predictability scores add {{p3_lm_gain_orig}} in the even contests (likely range {{p3_lm_gain_orig_ci}}), but not consistently elsewhere.
- With only {{a6_game_vs_pairs}} rounds nobody can be told apart from a coin; {{a10_game_pairs_unchecked}} of the pairs come from families drawn for an earlier review that recorded no verdicts, so their punchlines were never checked, and the model's per-pair answers were not saved, so you face its overall score.
- Its recall, {{a7_recall}}, was measured on the captions used to tune it, so true recall could be as low as {{a10_core_recall_floor}}; missed allusions count as plain, pulling gaps toward zero.
- **Then COVID arrives.** COVID jokes flood in, about {{p3_covid_share_topical_P3}} of news captions, and the split dips to {{a8_q3_epoch_P3}}.
- **Remove COVID captions.** They divide the crowd much less ({{p3_q3_covid_P3}} against plain captions); leave them out and the COVID era is back to {{a8_q5_P3_nocovid}} (post hoc). A smaller dip remains in later years, when voting rules also changed.
- Leaving COVID captions out is a check added after seeing the results (post hoc).
- Most of it is political. Persistent politics (Trump, the Mueller inquiry) splits the crowd most ({{p3_q3_politics}}), dated news events less ({{p3_q3_news}}) and persistent issues least ({{p3_q3_issues}}); without Trump captions the overall split falls to {{p3_q3_no_trump}}.
- As a group, {{a8_q1_positive}} topics move with their news, but no single topic passes once we correct for testing that many.
- Editors shortlisted {{a8_fin_observed}} news captions where a random draw predicts {{a8_fin_expected}}; random draws are that far off only {{p3_fin_p_pct}} of the time.
- Voting rules and the news changed together after COVID, so the decline is described, not explained; captions and Wikipedia views may both just follow the same events; an LLM check suggests this list catches about {{a8_llm_recall}} of news captions, and the human check covers dated news topics only, with the model's labels in view; and how editors use crowd ratings is not documented.
- **Isolated captions rate lowest; a familiar idea is no handicap, and on average goes with slightly higher ratings** ({{a3_positive_minilm_uniform22}} even contests, {{p3_positive_minilm_uneven}} uneven ones).
- **Limits.** These are associations in past contests, not recipes. Votes are anonymous totals, and the crowd is not the editors. The core is one season of {{a2_uniform_pools}} contests with approximately even exposure. Joke families are provisional. The news lists miss allusions (recall possibly as low as {{a10_core_recall_floor}} in the core, about {{a8_llm_recall}} in the extension, whose voting rules changed over time).
- Each caption's votes are averaged and compared only with captions for the same drawing. Of {{a2_course_pools}} course pools, the {{a2_uniform_pools}} even contests carry the main results and the {{a2_uneven_pools}} uneven ones are a separate replication; one random-allocation contest, already inspected during development, is its own replication case. In all, {{p3_pools_total}} pools and {{p3_captions_total}} captions.
- AI disclosure: notebook cell 90 verbatim ("LLMs assisted with coding, debugging, presentation, the initial semantic review of joke families and labelling caption samples to check the topic lists. A project author confirmed the family assessments; Chapter 3 reports human and model labels separately. The authors take responsibility for the submission."). Also propose a sentence that the data story website was built with substantial AI assistance; the user must confirm it.
- s12 also needs:
  - the extension tag "results.ipynb · Nine years: 378 contests, 2016–2024";
  - the contributions table from the root README;
  - research-context links from cell 89 (Radev et al. 2016, Shahaf et al. 2015);
  - the Hugging Face features release v1.0.

Labels (COPY_ADDITIONS): replace "sanity check only" with "separate replication case" (narrow lane label: "separate case").

## For the team (do not edit analysis files; AGENTS.md: ask first)
- The design doc and `ch3x_results.py` call the P3/P4 no-COVID rows planned; the notebook says post hoc (D1).
- The README AI paragraph differs slightly from notebook cell 90.

## Statistical-rigor review (finished; my summary; not yet acted on)
The core results are sound: the extreme-vote split (+1.39 pp, 22/22), the extension split (+0.79 pp, 332/366) and the finalist deficit (5 vs 19.7). Under a null where finalists are drawn from the crowd's top 10%, about 20.5 news finalists are still expected, so the deficit stands. The problems are in how results are described.

**Website errors (A):**
- **A1** = D2: COVID captions are set aside, not counted as plain. Only the finalist variant counts them as plain.
- **A2** = D6: the AI disclosure is incomplete.
- **A3** Recall wording:
  - S09:92 blames the ~50% on tuning. It actually comes from 0 misses among 100 sampled "other" captions (cell 57: 0.86; 0.83–0.89; 0.52–0.86 allowing misses; 0.69 before the rule fixes).
  - Misses do not necessarily pull gaps "toward zero". Cell 58 says the direction depends on which references are missed, and the dilution is only ~3%.
  - S11 Limits pairs a pessimistic core bound with an extension point estimate (0.577; bootstrap 0.39–0.79).
- **A4** = D3.
- **A5** = V2 item 8: 53.8% is a mean over 22 drawings.
- **A6** The s09 "controls" stamp: +0.48 pp is `control_free` (−0.01 to +0.98). The notebook row (cell 63) is +0.36 (−0.10 to +0.82), 14/16. Show it as "not clearly above zero".
- **A7** = D1.

**Overstatements and missing caveats (B):**
- **B1** "Love-it-or-hate-it votes": at equal rating, extra "not funny" and "funny" votes rise equally by algebra. Say "more votes at both ends of the scale, fewer lukewarm 'somewhat funny' votes", and put the "not two camps" caveat near the headline.
- **B2** = D8: the predictability gain does not replicate.
- **B3** The s09 "single topic: no" stamp reflects too few contests per topic (low power), not evidence of no link.
- **B4** = V2 item 6: all capitals is 0.2% of captions.
- **B5** = V2 item 7: the Clopper–Pearson interval for 19/24 is 58–93%.
- **B6** s11 "a familiar idea is no handicap" reads as advice; add "this does not mean copying a common idea would help".
- **B7** s11 "No more points" → "No clear rating advantage".
- **B8** = D4.
- **B9** "passes all 5 checks": add the limits from cell 82:
  - the replays test calibration;
  - the split halves give the sign only;
  - the p-values assume independent contests;
  - the sign count 332/366 does not need that assumption.
- **B10** The "Likely range" glossary (S03:58, S12:27): it is a 95% interval, sometimes from resampling or simulation, and not widened for multiple comparisons.
- **B11** s07 ICC: "captions in the same family (often near-identical wordings)".
- **B12** s10 headline "less often than chance" → "than their share of entries would predict".
- **B13** The s10 attention claim omits that control topics also track attention (0.08, p = 0.0055; q1_news/pooled.csv).
- **B14** Minor wording.

**Notebook issues for the team (C; do not edit the notebook):**
- **C1** Cell 73's "no individual topic passes" is uninformative. 23 of 48 topics cannot pass Holm at their number of shifts, and the IAAFT test flags 8 topics.
- **C2** Cell 30's image-fit sentence overreaches:
  - the "middle" tenths were chosen after seeing the curve;
  - low CLIP fit does not mean "unrelated";
  - there is no length control.
  If the site uses the image-fit deciles, call them post hoc and say "lowest-fit tenth rates 0.14 SD below the middle; no further gain above it".
- **C3** Cell 85's "change of topic, not of audience" claims too much; say "goes with a change of topic".
- **C4** = D1.
- **C5** Ratio language ("five/four/six times"): report differences with intervals instead.
- **C6** "Most of it is political": politics has the largest gap per caption and contributes ~60%; two-thirds of the gap remains without Trump. Prefer "political captions show the largest gap". This changes the s10 draft above.
- **C7** The all-caps cluster SE is fragile.
- **C8** The prediction t-interval ignores shared training folds, and the LM gain is fragile.
- **C9** ICC: singletons enter as groups, and max(·,0) makes the shuffled value a floor.
- **C10** "Travels, but weakens" (0.203 → 0.133) is expected from noisier ratings alone; say "smaller, as expected with noisier ratings". This changes the s06 draft above.
- **C11** The crowd top-10% result varies strongly by regime (U +0.62, A1 −4.00, A2 +1.50, A3 −2.56).
- **C12** `docs/ch3_extension_design.md` was first committed together with the results (cc86386). Say "pre-specified in a dated plan", never "registered".

**Do not re-run:** the rigor review is complete. Re-run only the stopped V1 and V3 audits; they stopped before reporting and their scratch output is unreviewed.
