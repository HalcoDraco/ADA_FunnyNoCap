# Drawing-suggested topics: LLM agreement

Two independent LLM passes (A, B; Claude subagents reading only the drawing descriptions and the topic glossary, blind to captions and votes) over 376 described drawings x 63 topics.

- Both yes: 13; A only: 5; B only: 3; both no: 23667.
- Cohen's kappa over drawing x topic cells: 0.765.
- The 8 disagreements were adjudicated by a third LLM pass (the lead agent), reasons in `data/lexicon/image_topics_ext_v1.csv`.
- Final suggested pairs: 15.

## Primary rule: cue in the drawing AND unusual caption share

- The neighbour share rule proposed 661 (topic, cartoon) pairs with a description (caption counts only).
- They were mixed with 663 random decoy pairs and judged blind by two LLM passes ("is there a concrete hook in the drawing for this topic?"): Cohen's kappa 0.723 (93.1% agreement).
- Yes rates: rule pairs 23.6% (A) / 28.7% (B); decoys 2.9% / 3.5%, so the passes judge the drawing, not the pairing.
- The 92 disagreements were adjudicated by a third blind pass (26 yes).
- Final image pairs: 158 of 661 rule pairs (`data/lexicon/image_topics_ext_v1.csv`); decoys judged yes after adjudication: 16.
- Calibration on the core window (`core_calibration.csv`, final labels): the core `IMAGE_CUES` give 17 (topic, drawing) pairs; 15 were proposed by the rule (Banksy and us_elections in #648 were not: Banksy is outside its news window there) and 13 of those 15 were judged yes (not kavanaugh in #635, not anti_vax in #653).
- Caveat: the annotation instructions used some core pairs as examples (shredder → Mueller / Trump's taxes / Banksy, roped-off yard → border wall, knight on a date → Game of Thrones / #MeToo / dating apps, island of sweets → Fyre, soup swirl → polar vortex). On the 8 core pairs that were **not** prompt examples, the rule proposed 7 and 5 were judged yes (amazon #638, climate #654 and #655, fake_news_media #641, trump #648).

## Round 2: the 17 topics added from the Wikipedia lists

- The neighbour rule proposed 137 new (topic, cartoon) pairs with a description (3 more have no description: 605, 890).
- Mixed with 137 random decoys (seed 2026) and judged blind by two LLM passes with the round-1 instructions: Cohen's kappa 0.780 (96.4% agreement).
- Yes rates: rule pairs 19.7% (A) / 14.6% (B); decoys 1.5% / 0.7%.
- The 10 disagreements were adjudicated by a third blind pass (2 yes).
- Final: 21 of 137 new rule pairs are image pairs; 1 decoy ended yes. Total image pairs: 179 of 798 rule pairs (`data/lexicon/image_topics_ext_v1.csv`, decision prefixed "round 2").

## Round 3: the 22 topics added by the written Wikipedia rule

- The neighbour rule proposed 67 new (topic, cartoon) pairs with a description (mostly controls: Godzilla, DC, Marvel, Elton John).
- Mixed with 67 random decoys (seed 2026), judged blind by two LLM passes: Cohen's kappa 0.768 (91.8% agreement); yes rates on rule pairs 38.8% (A) / 50.7% (B), on decoys 0.0% / 1.5%.
- The 11 disagreements were adjudicated by a third blind pass (0 yes).
- Final: 25 of 67 new rule pairs are image pairs; 0 decoys ended yes. Total image pairs: 204 of 865 rule pairs.
