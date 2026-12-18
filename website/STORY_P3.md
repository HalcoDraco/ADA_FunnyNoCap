# STORY_P3.md: story copy written after the merge of zhihao/p3-integration (OV-52)

Every `- ` bullet below is one story string, verbatim (with `{{fact_id}}` placeholders and `**…**` emphasis), that a
section passes to a text component. `scripts/p3_update.py` copies the bullets into `scripts/story_corpus.json`
(`p3_story`), and `scripts/lint-story.mjs` accepts them next to the v1 copy. Sources: the merged `../results.ipynb`
and `../reports/`, `docs/P3_HANDOFF.md` (D1–D9, V2 and the rigor review). Change a bullet and its section together,
then run `python3 -I scripts/p3_update.py` and `npm run check`.

## s00 · The hook
- You are a contestant. Every week The New Yorker Cartoon Caption Contest runs a cartoon without words; readers send in thousands of captions, and online voting rates them.

## s03 · How the contest works
- Try it: vote on three captions, then compare with the crowd. Some drawings are simply funnier than others, so we only compare a caption with the others for the same drawing. The three follow a fixed rule: a higher-, a middle- and a lower-rated caption of four to eighteen words.

## s04 · Can you trust this data?
- So the {{a2_uniform_pools}} even contests ({{a2_uniform_captions}} captions, {{a2_uniform_ratings}} ratings) carry the main results; the uneven ones are a separate replication, never pooled with them in rating comparisons. One contest where captions were shown at random is kept as its own replication case; we had already looked at it while building the analysis.
- In most contests, some captions were shown far more often than others, || so our main tests use the {{a2_uniform_pools}} contests where every caption was shown about equally.
- In the other {{a2_uneven_pools}}, the captions that started well were shown much more: the correlation jumps to {{a2_rho_uneven}}. That is less fair. A caption that gets a few unlucky early votes is shown less, so its low score sticks, while a lucky one keeps collecting votes.

- We do not know exactly how the even contests were run: their files still carry the name of an adaptive method. But their vote counts show that every caption had about the same chance of being seen.
- Across all {{a2_course_pools}} contests, the typical caption has {{p3_median_words_all}} words and averages {{p3_median_rating_all}}: most captions are short, and most land near 'not funny'. The typical caption collected {{p3_median_votes_all}} votes across all contests, against {{p3_median_votes_uniform}} in the even contests, so many averages rest on fewer votes.

- In {{a2_uniform_pools}} contests from {{a1_window}}, the Reaper among them, every caption was shown about equally often. There, how often a caption was shown says almost nothing about its rating: the typical correlation is {{a2_rho_uniform}} (ρ: zero means no link, one a perfect match).

- On the Reaper every caption got about the same number of votes, but most contests were not run that way. So before testing any tip, we checked which contests give every caption a fair chance.
- Voters never see all the captions. The contest website shows each voter one caption at a time and asks for a vote, and software decides which caption comes next. So each caption is shown a different number of times (we call this its exposure), and its score is the average of the votes it collected.

## s05 · Keep it short
- Rank every contest's captions from shortest to longest and the shape is clear: close to average for most lengths, then a drop at the long end, in the uneven contests ({{p3_longest_z_uneven}} for the longest tenth) as in the even contests.

- Keep it **short**. || Do long captions really rate lower?
- Take the longest tenth of captions in each contest. In how many of the {{a2_course_pools}} contests does that group score below average? Drag the slider to your guess, then lock it in.
- **Long captions go with lower ratings.** The longest tenth sits below its drawing's average in {{a2_longest_below_avg}} of {{a2_course_pools}} contests, while the shortest tenth is no better than average (below it in {{a10_shortest_below_uniform}} even contests).
- **{{a2_longest_below_avg}} of {{a2_course_pools}}** contests, baseline: about half if length told nothing
- a long caption goes with lower ratings ({{a2_longest_below_avg}} of {{a2_course_pools}} contests); the shortest are only average.

## s12 · Methods, data, team
- Each caption's votes are averaged and compared only with captions for the same drawing. Of {{a2_course_pools}} course contests, the {{a2_uniform_pools}} even contests carry the main results and the {{a2_uneven_pools}} uneven ones are a separate replication; one random-allocation contest, already inspected during development, is its own replication case. In all, {{p3_pools_total}} contests and {{p3_captions_total}} captions.

## s06 · Be original?
- The link travels, but it is smaller: in the {{a2_uneven_pools}} uneven contests, whose ratings are noisier and were collected adaptively, the typical correlation is {{a3_rho_minilm_uneven359}}, positive in {{p3_positive_minilm_uneven}}; in the single random-allocation contest it is {{p3_rho_minilm_540}}. In the course contests, shared words alone do at least as well, so the pattern does not hinge on the meaning model.
- Ten fit groups per drawing: the middle groups rate {{p3_fit_mid_vs_low}} above the loosest-fit group (likely range {{p3_fit_mid_vs_low_ci}}), with no further gain above the middle: the closest-fit group sits at {{p3_fit_high_vs_mid}} against the middle (likely range {{p3_fit_high_vs_mid_ci}}).
- Image fit measures how closely a caption matches the scene (CLIP), not how funny it is. This drawing was chosen before we looked at ratings; the three captions sit near the fifth, fiftieth and ninety-fifth image-fit percentiles among short captions (four to eighteen words, at most a hundred and thirty characters).

## UI labels (new micro-copy for the P3 figures)
- Table: image-fit groups

## s07 · Polish the wording
- We grouped very similar captions into provisional joke families; {{a4_fam_uniform_main_coverage}} of captions in the even contests belong to one. Ratings agree strongly within a family ({{a3_icc_main_uniform22}} on a zero-to-one scale, against {{a3_icc_main_uniform22_shuffled}} for shuffled ratings), so captions in the same family (often near-identical wordings) get similar ratings; in the uneven contests the agreement is weaker ({{a3_icc_main_uneven359}}).
- Close in words, opposite in meaning: the machine put these two together; our audit (an LLM's first reading, accepted by a team member) calls them contrastive.
- An example pair from the Reaper drawing, picked by meaning similarity without looking at ratings.
- All capitals is very rare in the even-contest families, so its coefficient cannot support a writing rule. Less predictable phrasing and exclamation marks keep their sign at looser and stricter cuts and with precision weights; in the even contests neither clears the multiple-testing bar at the strictest cut, a cut that also splits {{p3_review_strict_fragments}} audited families that shared a punchline.
- One illustration, not evidence, from an uneven-exposure contest: the identical caption "Oh? You think I'm the bad cop?" scored {{a10_badcop_high}} and {{a10_badcop_low}}, the lower copy with far fewer votes. Among {{a5_excl_pairs_n}} pairs with the same words, one with an exclamation mark, the one without it wins {{a5_excl_pairs_without_higher}} times, never clearly (post hoc).
- Same text, same drawing, two scores: in uneven contests the software shows a copy that starts badly less often, so an early low score can stick.
- Families are machine-made: in an audit of {{a4_review_families}} of them (an LLM's first reading, accepted by a team member; bigger families were likelier to be drawn, so not a purity rate), {{a4_review_same_punchline}} shared one punchline, {{p3_review_contrastive}} reversed a claim and {{p3_review_uncertain}} were unclear. Family agreement is not the share of humour an idea causes.

## s08 · Game vs model
- Your opponents are a model trained on other drawings, which reads length, punctuation, how common the words are and how predictable the phrasing is, and a coin. On {{a2_uniform_pools}} drawings it had never seen ({{a6_pairs_orig}} pairs), the model was right {{a6_acc_stylelm_orig}} of the time on average (likely range {{a6_acc_stylelm_orig_ci}}), against {{a6_chance}} for the coin; models that read only the words or only the style were barely above the coin ({{a6_acc_tfidf_orig}}, {{a6_acc_style_orig}}). In these rounds the crowd's own gaps are only {{a6_game_vs_gap_range}} (post hoc), so do not be surprised if you feel like a coin.
- The edge does not travel well. On unseen drawings in {{p3_pools_pred_ext}} uneven contests, the model is right {{a6_acc_stylelm_ext}} of the time, barely above style alone ({{p3_acc_style_ext}}); on the random-allocation contest it falls to {{p3_acc_stylelm_540}}, below style alone ({{p3_acc_style_540}}), though one drawing is an unstable test. The predictability scores add {{p3_lm_gain_orig|long}} in the even contests (likely range {{p3_lm_gain_orig_ci}}), but not consistently elsewhere.
- With only {{a6_game_vs_pairs}} rounds nobody can be told apart from a coin; {{a10_game_pairs_unchecked}} of the pairs come from families drawn for an earlier review that recorded no verdicts, so their punchlines were never checked, and the model's per-pair answers were not saved, so you face its overall score.
- Table: pair accuracy

## s09 · Joke about the news
- A frozen list of {{a7_lexicon_topics}} topics from Wikipedia's news pages finds the news captions; when it tags one it is right {{a7_precision}} of the time (two people labelling blind). Recall is harder to pin down: none of a hundred sampled captions without political, weather or brand words hid a missed reference; if that holds for all such captions, recall is about {{a7_recall}}, but a small hidden miss rate would allow as low as {{a10_core_recall_floor}}. Both figures are somewhat optimistic, because the list's rule fixes were chosen on this same sample. Missed allusions count as plain, which blurs the comparison in a direction that depends on which ones are missed.
- At the same average rating, news captions get {{a7_extreme_gap_pp}} more votes at both ends of the scale than plain captions, in {{a7_extreme_gap_above}} contests; their rating is ahead in only {{a7_rating_above}}.
- Weekly Wikipedia reading tracks caption choice only weakly in this season: the news events pass as a set, fragilely, and no single topic can be shown on its own, with too few contests per topic to tell. A non-news control (Amazon) passes too, so the link is only suggestive.

## s10 · Extension 2016–2024
- Leaving COVID captions out was planned for the two COVID eras; for the other eras it was added after seeing the results (post hoc, dotted).
- **Remove COVID captions.** They divide the crowd much less ({{p3_q3_covid_P3}} against plain captions); leave them out and the COVID era is back to {{a8_q5_P3_nocovid}}, a check we planned in advance. A smaller dip remains in later years (post hoc), when voting rules also changed.
- As a group, {{a8_q1_positive}} topics move with their news, but no single topic passes once we correct for testing that many.
- Voting rules and the news changed together after COVID, so the decline is described, not explained; captions and Wikipedia views may both just follow the same events; an LLM check suggests this list catches about {{a8_llm_recall}} of news captions, and the human check covers dated news topics only, with the model's labels in view; and how editors use crowd ratings is not documented.

## s11 · Verdicts and limits
- **Isolated captions rate lowest; a familiar idea is no handicap, and on average goes with slightly higher ratings** ({{a3_positive_minilm_uniform22}} even contests, {{p3_positive_minilm_uneven}} uneven ones). This does not mean that copying a common idea would help.
- **Limits.** These are associations in past contests, not recipes. Votes are anonymous totals, and the crowd is not the editors. The main results come from {{a2_uniform_pools}} contests with approximately even exposure; the uneven contests are a separate replication, and the news chapter's core is one season. Joke families are provisional. The news lists miss allusions (recall possibly as low as {{p3_recall_floor_news}} in the core; about {{a8_llm_recall}} in the extension, whose voting rules changed over time).
- an idea few others had goes with lower ratings, as far as 'unlike the others' can be measured: isolated captions rate lowest.

## s12 · Methods (chapter texts and glossary)
- Similar captions form provisional joke families ({{a4_review_same_punchline}} of {{a4_review_families}} audited share a punchline). Inside families, {{a5_n_features}} wording features were fitted together, checked at stricter and looser cuts and with precision weights. A model trained on other drawings then picked the better caption of a pair on unseen drawings.
- A conventional confidence interval, sometimes from resampling or simulation: the range of values compatible with the data. It is not widened for the many comparisons on this page.
- The plain difference between two percentages. At the same rating, news captions get {{a7_matched_topical_somewhat_funny}} 'somewhat funny' votes and plain ones {{a7_matched_plain_somewhat_funny}}: a difference of {{a7_extreme_gap_pp}}.

## Final pass (15 Dec): self-contained copy, caveats folded into the text
- Test your instincts first: here are {{a6_game_hook_pairs}} pairs of real captions, each pair written for the same drawing. Tap the one you think the crowd rated higher, meaning a higher average vote. We picked pairs with a clear-cut verdict; later in the story you will play again, on much harder pairs, against a computer model and a coin.
- On the Reaper every caption got about the same number of votes, but most contests were not run that way. So we checked whether the votes themselves can be trusted.
- So the {{a2_uniform_pools}} even contests ({{a2_uniform_captions}} captions, {{a2_uniform_ratings}} ratings) are our fair comparison and give the main results. We repeat the main tests on the other {{a2_uneven_pools}} contests and show both results side by side. The contest where captions were shown fully at random is an extra check.
- On the Reaper drawing, the longest tenth of captions scores {{a2_c636_longest_z}} relative to the drawing's average. Zoom out, and the same happens almost everywhere: the longest tenth falls below its contest's average in {{a2_longest_below_avg}} of {{a2_course_pools}} contests, including {{a10_longest_below_uniform}} even contests and {{a10_longest_below_uneven}} uneven ones. In the even contests the longest group averages {{a2_longest_z_uniform}}. The shortest captions, though, are only about average: rambling tends to go with doing worse, but brevity alone is no guarantee. And because we compared different captions, this does not show that trimming your own would help.
- Zoom out to every contest. The chart uses shared words: the typical correlation between crowdedness and rating is {{p3_rho_tfidf_uniform}} in the {{a2_uniform_pools}} even contests and {{p3_rho_tfidf_uneven}} in the {{a2_uneven_pools}} uneven ones. Our main measure, meaning, agrees: positive in {{a3_positive_minilm_uniform22}} even contests (typical correlation {{a3_rho_minilm_uniform22}}), and still {{a3_rho_minilm_uniform22_fluency_adj}} after accounting for length and predictability.
- Drawn here with shared words (an extra view we added later), the even contests climb evenly from {{a3_ph_tfidf_decile_bottom_z_uniform22}} in the loneliest tenth to {{a3_ph_tfidf_decile_top_z_uniform22}} in the most crowded. With our main measure, meaning, the most crowded tenth beats the most isolated by {{a3_decile_gap_minilm_uniform22}} (likely range, the values compatible with the data: {{a3_decile_gap_minilm_uniform22_ci_low}} to {{a3_decile_gap_minilm_uniform22_ci_high}}).
- On the Reaper alone, {{a10_636_top10_in_bottom_decile}} of the {{a10_636_top10_n}} best captions sits in the loneliest tenth and {{a10_636_top10_in_top_decile}} in the most crowded (one drawing only).
- A pattern, not a recipe: captions whose idea many other entrants also had tend to rate a little higher, but we only observed this. We never tested whether switching to a more common idea would make a caption rate higher.
- Here are three captions for one drawing, picked by image fit alone before we looked at their ratings, from a close match to a loose one.
- Three captions cannot show a trend. Here the closest fit happens to rate lowest, but across the {{a2_uniform_pools}} even contests the closest-fitting captions rate about the same as the middle ones (below).
- How can a computer tell whether a caption is original? We turn every caption into a long list of numbers, so that two captions can be compared. We do it in two ways. Shared words (TF-IDF) records which words a caption uses, giving rare words more weight than common ones like “the”. Meaning (MiniLM, a small pretrained language model) gives captions that say the same thing similar numbers, even when they use different words.
- Comparing two lists gives a closeness score, where one means identical. A caption's crowdedness is its average closeness to the ten nearest captions written for the same drawing: high when many entrants had nearly the same idea, low when the caption stands alone.
- The map below is a flat picture of the Reaper's captions by shared words. Each caption's list has thousands of numbers, so we squeeze it down to two with principal component analysis (PCA). Dots close together usually share words, but not always, and the two directions have no meaning of their own. The colours and the closest captions listed under the map use the full lists.
- Pick two captions of the same drawing at random and they rarely say the same thing. Pick a caption and its closest neighbour and they usually do: most captions have a close relative in the contest. We drew the family line where only one caption in ten has a neighbour that close, and chose it without looking at ratings.
- Families are grouped by a computer, so we audited {{a4_review_families}} of them, favouring bigger ones. A language model, shown no ratings, judged whether the captions share one joke, and a team member confirmed every verdict: {{a4_review_same_punchline}} shared one punchline, {{p3_review_contrastive}} reversed a claim and {{p3_review_uncertain}} were unclear.
- All capitals is very rare in the even-contest families, so its coefficient cannot support a writing rule. Less predictable phrasing and exclamation marks point the same way however strictly we draw the families, but with the strictest families neither stands out from the noise once we allow for testing many features at once.
- Vote noise alone can open gaps like these. In an uneven contest the identical caption "Oh? You think I'm the bad cop?" scored {{a10_badcop_high}} and {{a10_badcop_low}}, the lower copy with far fewer votes. And among {{a5_excl_pairs_n}} pairs with the same words, one with an exclamation mark, the one without it wins {{a5_excl_pairs_without_higher}} times, never by more than the noise.
- Close in words, opposite in meaning: the computer put these two in one family, but they tell different jokes.
- With only {{a6_game_vs_pairs}} rounds, a good guesser and a coin can end up with the same score. The model's score is its average over all its test pairs, not its answers to these {{a6_game_vs_pairs}}.
- You play against two opponents: a coin, and a model that compares the two captions on length, punctuation, how common the words are and how predictable the phrasing is. The model learned from other drawings. On {{a2_uniform_pools}} drawings it had never seen ({{a6_pairs_orig}} pairs), it was right {{a6_acc_stylelm_orig}} of the time on average (likely range {{a6_acc_stylelm_orig_ci}}), against {{a6_chance}} for the coin. In these rounds, the two captions' average ratings are only {{a6_game_vs_gap_range}} apart on a scale from one (not funny) to three (funny), so do not be surprised if you feel like a coin.
- Per-contest values recomputed from the raw vote files; pooled, they reproduce the {{a7_extreme_gap_pp}} gap.
- A fixed list of {{p3_news_topics}} news topics, built from Wikipedia's news pages, finds the news captions. When it tags a caption it is right {{p3_precision_news}} of the time (two people checked blind). It misses some indirect references: it catches about {{p3_recall_news}} of news captions, possibly as few as {{p3_recall_floor_news}}. Missed ones count as plain, which blurs the comparison.
- Leaving COVID captions out was planned for the two COVID eras; for the other eras it is an extra check we added after seeing the results (dotted).
- **Remove COVID captions.** They divide the crowd much less ({{p3_q3_covid_P3}} against plain captions); leave them out and the COVID era is back to {{a8_q5_P3_nocovid}}, a check we planned in advance. A smaller dip remains in later years, when voting rules also changed.
- Without COVID captions, a check we added later: {{a8_fin_nocovid_observed}} where a random draw predicts {{a8_fin_nocovid_expected}}.
- Next, nearly every contest from {{a10_ext_years}}: {{a8_n_contests}} contests and {{a8_n_captions}} captions, most of them voted adaptively. Captions follow the news: a topic's share of captions rises and falls with its own Wikipedia views (average correlation {{a8_q1_mean_rho}}, where chance alone rarely exceeds {{a8_q1_null_q95}}), though control topics such as films and brands track their views a little too ({{p3_q1_controls_rho}}).
- Each card puts the evidence next to the call you made at the start.
- We compared different captions; trimming one was never tested.
- A pattern, not a recipe: we never tested whether switching to a more common idea helps.
- Vote noise is bigger than the wording effect.
- We only catch captions that name a topic outright.
- How we did it, || and who did it.
- Every result on this page is an association in past contests, not a recipe. Here is how each chapter was tested, where the data came from and who did what.
- For each caption, how close are its nearest neighbours in the same contest, by meaning (MiniLM) and by shared words (TF-IDF)? We correlated that with rating contest by contest, controlling for length and predictability. Image fit is CLIP similarity between drawing and caption. These pretrained models may have seen public captions during training. The Reaper map is drawn in two steps, without ratings: each caption's shared-words list (one number per word or word pair) is first cut down to fifty numbers with truncated singular value decomposition (SVD), a version of PCA made for word counts, and normalised; PCA then reduces those to the two map positions. The fit uses all of the drawing's captions. The map shows only rough nearness; crowdedness and the listed neighbours use the full lists.
- To measure how well a caption matches its drawing, we use CLIP, an AI model trained on a huge number of pictures paired with their descriptions. It turns the drawing and each caption into lists of numbers that can be compared: the closer they are, the more the caption talks about what is drawn. We call this the caption's image fit.
- The answer is: barely. Across the even contests, the typical correlation between image fit and rating is {{a4_clip_median_rho}}, positive in only {{a4_clip_positive_drawings}} drawings. Image fit tells whether a caption describes the scene, not whether it is funny.
- **Polish** the wording. || Same joke, different words: the wording barely shows in the rating.

## Tips edition (18 Dec): one word for the four tips, terms explained where they first appear
- What wins over a crowd this tough? We put four tips to the test.
- Four tips for a winning caption. || Which ones hold up?
- Keep it short, be original, polish the wording, joke about the news. Tell us what you expect from each tip; at the end, we check your answers against the votes.
- Voters press 'not funny', 'somewhat funny' or 'funny', worth one, two or three points; a caption's score is its average. On the Reaper drawing the typical caption collected {{a2_c636_median_votes}} votes, so one extra vote barely moves it.
- Each number on the ladder says how far a caption's average sits from the average of all captions for the same drawing, in standard deviations (SD), the drawing's usual spread. Zero is exactly average; above zero is better, below zero is worse. We use this scale, a z-score, in every chapter, because it lets us compare a caption for a hard drawing with one for an easy drawing.
- Tip one
- Tip two
- Be **original**. || Not exactly: familiar ideas rate higher, and isolated captions rate lowest.
- Tip three
- Tip four
- So we put the four tips side by side.
- Now every contest, from the oldest to the newest. Top: how unequally the votes were shared out (Gini index; zero means every caption got the same number). Bottom: how closely the votes follow the rating (ρ again). Only the {{a2_uniform_pools}} even contests and the one contest with random allocation sit near zero on both.
- So, with a fair test in hand, we began with the simplest tip: keep it short.
- The {{a4_review_families}} families we audited

## Ch3 plain rewrite · s10
Rewrite of s10 for a reader who never saw the analysis (User, 18 Dec; OV-58a/b): one thread, the mandatory vocabulary ("divides opinion", "strong reactions", "lukewarm votes", "per 100 votes", "news joke", "ordinary caption", "margin of error", plain period names). Codes and technical terms only in the closed "Technical details". Supersedes the s10 bullets above for the live page.
- Nine years later, news jokes still divide the crowd, || and editors almost never pick them.
- **Not a better score.** {{a8_q2_top10_share_topical}} of news jokes reach their contest's best-rated tenth, against {{a8_q2_top10_share_plain}} of ordinary captions: no better.
- **Still divides the crowd.** Compared with ordinary captions with the same average score, news jokes get more divided votes in {{a8_q3_all_above}} contests: on average {{a8_q3_all_v100}} more per 100 votes.
- **Above zero in every period.** Each bar shows how many more divided votes news jokes get per 100 votes, compared with ordinary captions with the same average score. Every bar is above zero: news jokes divide the crowd every time.
- **Then COVID arrives.** In the COVID year, about {{p3_covid_share_topical_P3}} of news jokes were about COVID, and COVID jokes barely divided the crowd ({{p3_q3_covid_P3_v100}} per 100 votes). The bar drops to {{a8_q3_epoch_P3_v100}}.
- **Leave COVID jokes out**, and the COVID year is back to {{a8_q5_P3_nocovid_v100}}, like the years before (a check we planned in advance). Later periods stay lower even without COVID jokes (hollow rings: checked later). After the COVID year the voting method changed too, so we can describe this drop but not explain it.
- Political jokes get the most divided votes: {{p3_q3_politics_v100}} per 100 votes, against {{p3_q3_news_v100}} for other news and only {{a8_q4_canon_v100}} for naming something that isn't news.
- **What to notice:** the politics bar is far longer than the others. Naming anything divides the crowd a little; politics divides it much more.
- Each week the editors pick a few finalists. If they picked at random, we would expect {{a8_fin_expected}} news jokes among the finalists of these {{a8_fin_contests}} contests. They picked {{a8_fin_observed}}.
- We don't know how editors choose, or how much they look at the crowd's votes.
- In weeks when a topic was read more on Wikipedia, more captions joked about it. Over nine years the link is positive for {{a8_q1_positive}} topics (average correlation {{a8_q1_mean_rho}}; chance alone rarely gives more than {{a8_q1_null_q95}}).
- **What to notice:** one season left this open; over nine years the answer is clearer, but only for topics as a group. No single topic can be shown on its own, films and brands track their readership a little too ({{p3_q1_controls_rho}}), and captions and reading may both just follow the same events.
- Here are the analysis terms the story leaves out. Divided votes are the extra share of votes at the two ends ('funny' plus 'not funny') of news ('topical') captions against plain captions of the same contest in the same rating band, in percentage points (pp): the same number as divided votes per 100 votes.
- The even-voting bar holds every evenly voted contest with enough news captions; {{a1_ch3x_anchor}} of them (the {{a2_uniform_pools}} contests of {{a10_core_years}} plus one earlier contest where captions were shown at random) are the clean reference used in the checks: {{a8_q3_anchor}} there.
- Voting method and period changed together: the COVID year (P3) used only strongly adaptive voting, and every later period (P4 to P6) only floor and boosted top.
- Divided votes pass all {{a8_q4_checks_passed}} checks we fixed in advance: they are above zero over all contests ({{a8_q3_all}}) and in the evenly voted reference contests ({{a8_q3_anchor}}); simulated contests with no extra effect, keeping each caption's number of votes, stay within {{a8_q4_null_all}}; replays of adaptive voting raise no more false alarms than expected and, with the real labels, move the reference estimate by only {{a8_q4_replay_klucb_bias}} and {{a8_q4_replay_a3_bias}}; and taking the rating and the vote mix from separate halves of each caption's votes keeps the sign.
- Limits: the false-alarm replay tests the statistical test more than adaptive voting itself, the two halves are read for the sign only, and the p-values assume that contests are independent; the count of contests above zero ({{a8_q3_all_above}}) needs no such assumption.
- Without Trump captions, divided votes fall to {{p3_q3_no_trump}}, still above zero. Control topics that are not news (films, brands, stars) give {{a8_q4_controls}} and evergreen names {{a8_q4_canon}}; news captions divide the crowd {{a8_q4_ratio_topical_canon}} as much as evergreen names (post hoc). The word list catches about {{a8_llm_recall}} of news captions (checked with a language model), so the results describe captions that name a topic outright; the human check covers the precision of dated news topics only. For the Wikipedia link, no single topic passes after Holm correction for testing that many, and for long-running topics part of the link comes from slow changes over the years.
- These are patterns in past contests, not causes, and we see vote totals, not voters: 'divided votes' means fewer lukewarm votes and more at the two ends, not two camps we can name.
- One season could be a fluke. So we checked nearly every contest from {{a10_ext_years}}: {{a8_n_contests}} contests and {{a8_n_captions}} captions.
- News jokes divide the crowd in every period: the bar is above zero each time. Divided votes drop to {{a8_q3_epoch_P3_v100}} per 100 votes in the COVID year and are back to {{a8_q5_P3_nocovid_v100}} without COVID jokes. Later periods stay lower, with or without COVID jokes.


## Ch3 plain rewrite · checks, Wikipedia, s11 news card
- Before trusting this, we tried to break it. Four doubts a sceptical reader might have:
- No. Leave out every Trump joke and news jokes still get {{a7_no_trump_pp_v100}} more divided votes per 100 votes: smaller, but still there.
- No. Leave out the three drawings with the most news jokes and the difference stays: {{p3_no_dominant_v100}} more divided votes per 100 votes.
- No. In simulated contests where news jokes are no different from ordinary captions, our method never finds a difference this large.
- Mostly not. Naming something that isn't news, like a fairy tale, a myth or a film, adds only {{a7_placebo_canon_pp_v100}} divided votes per 100 votes, about a sixth as much.
- When more people read about a topic on Wikipedia, do more captions joke about it?
- **In this one season, there is a hint, but we can't trust it yet.**
- Each topic appears in only a few weeks, too few to judge it on its own.
- Many news stories peaked in January, so they all look alike: another January story fits about as well as the right one.
- A topic that isn't news (Amazon) passes the same test, thanks to drawings that invite delivery jokes.
- Across {{a10_ext_years}} the answer is clearer:
- **News jokes don't score better with the crowd, but they divide it, mostly when political:** compared with ordinary captions with the same average score, they get more divided votes in {{a7_extreme_gap_above}} contests of one season and {{a8_q3_all_above}} across {{a10_ext_years}}. Editors almost never pick them as finalists: {{a8_fin_observed}}, against about {{a8_fin_expected}} if picked at random.
- **{{a8_fin_observed}}** finalists picked by editors, baseline: {{a8_fin_expected}} expected by chance
- We only catch jokes that name the news outright.
- the crowd rates news jokes about the same as ordinary captions. If you said 'lower': editors do pick them less often, and among each contest's top-scoring tenth they are slightly rarer, but only because of COVID jokes (a check we added later), so the safe reading is 'not higher', not 'lower'.


## Ch3 plain rewrite · s09 main flow
- Joke about the **news**. || News jokes don't score higher, but they divide the crowd.
- On the Reaper drawing, one contestant wrote "Still managing Trump Tower?". The joke is not only about the drawing: it names something in the news. Such captions are rare, {{a7_topical_share}} of the {{a2_uniform_captions}} captions in the even contests of {{a10_core_years}}. Do they score higher? And do voters react to them differently?
- Before the results, here is what we mean by a news joke: a caption that names something in the news that week. Every other caption is an ordinary caption: it jokes about the drawing, not the news.
- We used a fixed list of news keywords for {{p3_news_topics}} topics, taken from Wikipedia's news pages. A caption that names one counts as a news joke. When the list says 'news', it is right {{p3_precision_news}} of the time (two people checked by hand, without seeing the list's choice). It finds about {{p3_recall_news}} of all news jokes, possibly as few as {{p3_recall_floor_news}}: jokes that only hint at the news are missed.
- **Missed news jokes end up among the ordinary captions.** If they behave like the ones we find, that makes the two groups look more alike, so the true difference is, if anything, larger than what we show.
- **Result one: not a better score.** On the same drawing, news jokes score about the same as ordinary captions, and they come out ahead in only {{a7_rating_above}} contests. No clear winner.
- **Result two: news jokes divide the crowd.** Each vote is 'funny', 'somewhat funny' or 'not funny'. Some captions get divided votes: fewer of their votes land in the lukewarm middle ('somewhat funny') and more on one of the two ends ('funny' or 'not funny'). News jokes get more divided votes than ordinary captions.
- Think of two students with the same middling average. One always gets middling marks; the other gets top marks and bottom marks. News jokes are the second student. So we compare them with ordinary captions with the same average score: the mix of votes depends heavily on how good a caption is, so we compare like with like, and a difference shows how divided the votes are, not how funny the caption is.
- News jokes score higher than ordinary captions in only {{a7_rating_above}} contests, but they get more divided votes in {{a7_extreme_gap_above}} contests: of every hundred votes, about {{a7_extreme_gap_pp_v100}} more land on the two ends, compared with ordinary captions with the same average score.
- **Two groups, all their votes added up.** Top bar: every news joke. Bottom bar: ordinary captions with the same average score. Most votes are 'not funny' anyway, hence the long grey part. Look at the lukewarm middle.
- **The difference, enlarged.** Of every hundred votes, about {{a7_extreme_gap_pp_v100}} more land on the two ends for news jokes, and as many fewer in the lukewarm middle ({{a7_matched_topical_somewhat_funny}} lukewarm, against {{a7_matched_plain_somewhat_funny}}): divided votes. Small, but even the margin of error stays above zero.
- **One contest at a time.** The Reaper has the most divided votes of all {{a2_uniform_pools}} contests: {{a10_636_extreme_gap_pp_v100}} more of every hundred votes on the two ends, from only {{a10_636_topical_captions}} news jokes. It is the outlier, not the typical case. Tap any week to compare.
- **Every contest, two questions.** One dot per contest. Score: the dots fall on both sides, and news jokes score higher in only {{a7_rating_above}} contests. Divided votes: every dot is on the 'more' side, in {{a7_extreme_gap_above}} contests.
- 'Divided votes' means fewer lukewarm votes and more at the two ends, not two camps of voters we can see. It is a pattern in past contests, not a cause, and this is one season, heavy on Trump.
- One season could be a fluke. So we checked nearly every contest from {{a10_ext_years}}.


## Divided votes and voting methods (18 Dec, OV-59): one name for the finding, the voting methods in the main text
Merged onto the Ch3 plain rewrite above (Pablo, 18 Dec). The finding is called "divided votes" everywhere (defined once in
s09 "Result two"; verb "divide the crowd"); never "split", "extreme votes", "strong reactions", "divides opinion",
"polarizing" or "trend". The plain-rewrite bullets above were reworded in place; the strings below are new.
- How votes were collected changed over these years. With even voting, every caption is shown about equally often, as in our even contests. Adaptive voting, the kind we met in the uneven contests at the start, lets software show promising captions more: mildly in the earliest contests, strongly later on, so some captions collect many more votes than others. In the most recent contests every caption seems to get a minimum number of votes and the leading ones many more; we call this 'floor and boosted top', our reading of the vote counts, not a documented method.
- Both the news and the voting method changed over these years. Divided votes appear under every voting method, so the finding is not an artefact of one of them. They are largest with even voting and smallest with the latest method, but because method and period changed together, we cannot tell whether news jokes divide the crowd less today or the voting method hides it.
- Voting method and period changed together, so we can't tell which one weakens the effect.
- Our reading: in past contests the crowd favoured captions that were not long-winded and were easy to place, and news jokes divided the crowd.
- **What travels.** Beyond the {{a2_uniform_pools}} even contests, a familiar idea still goes with a higher rating, but less strongly ({{a3_rho_minilm_uneven359}}, positive in {{p3_positive_minilm_uneven}}); families cover a similar share of captions, but ratings agree much less inside them ({{a3_icc_main_uneven359}} against {{a3_icc_main_uniform22}}); the language scores' extra edge over style alone does not hold up ({{a6_acc_stylelm_ext}}, against {{p3_acc_style_ext}}); and across {{a10_ext_years}} news captions still get more divided votes, though the gap is smaller ({{a8_q3_all}}).
- A frozen list of {{p3_news_topics}} news topics and {{p3_control_topics}} control topics, built from Wikipedia, tags the captions. News captions are compared with plain captions of the same drawing on rating and, at equal rating, on divided votes (the share of votes at the two ends), then checked with vote halves, simulated null contests, leave-outs, a stricter list and a placebo.
- The same comparison over {{a8_n_contests}} contests, with {{a8_lex_topics}} dated topics and four voting methods tracked separately: even voting, mildly adaptive, strongly adaptive, and floor and boosted top (inferred: our reading of the vote counts, not a documented method). Each contest's method comes from the algorithm its file records where one is named (LilUCB, KL-LUCB, RoundRobin or Random), otherwise from its contest number; our even contests count as even voting, although their files name an adaptive method. A check on how unequal the vote counts are (Gini index and the ratio of high to low counts) agrees with this grouping for nearly all contests. The extension's {{a8_q4_checks_passed}} checks were fixed in advance. Leaving COVID jokes out was planned for the COVID years; for the other years it is an extra check we added after seeing the results.
- Fewer votes in the middle ('somewhat funny') and more at the two ends ('funny' or 'not funny'), compared with ordinary captions with the same average score. It shows how divided the votes are, not how funny a caption is.
