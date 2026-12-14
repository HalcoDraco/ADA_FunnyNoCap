# I1 · Gate G3: scientific fidelity of the built page

Validator: I1. Date: 14 Dec 2026. I wrote nothing outside this file and `v2/sandbox/I1/g3/`.

**Build and runs**
- `npm run build` under `/tmp/astro_build.lock`: rc 0. `lint-story`, `relativize` and `lint-digits` were clean.
- B2 rebuilt at 15:16 with the s01 fix. I re-ran on that `dist`, served under the sub-path `/story/v2/`:
  - `v2/test/check.sh` with `DUMP_DOM=1`, `RUNS="1440x900:light 390x844:none-light:nojs"` (plus a first run at `1440x900:none-light:nojs`);
  - result: **PASS**, 0 errors.
  - The earlier warning "s01 h2/Lead opacity 0 after scroll" is **gone** after B2's `zoom.ts` change ("opacity stays 1").
- Evidence: `v2/sandbox/I1/g3/out2/*.dom.html`, `out/`, `focus/` (focused shots of the s01/s05/s08 headlines and the s11 cards).
- Scripts (session scratchpad): `story_check.py` (story.md vs DOM), `newtext.py` (DOM text not found in v1, story.md or COPY_ADDITIONS).

**Summary: 0 BLOCKING · 0 IMPORTANT · 4 MINOR.** The page is scientifically faithful to v1.

---

## 1. Checks

| Check | Result |
|---|---|
| **Story strings verbatim** | Checked all 204 reader sentences of `story.md`, with facts substituted, against the rendered `<main>` text. **All present.** The only differences are structural or accepted ones:<br>• the methods tags render as pills without the final period;<br>• glossary terms are `<dt>`s;<br>• the ribbon is v1's "Extension · 2016–2024 · different voting regimes" (G1 M6);<br>• the four "The votes say" lines are in `<template>`s, shown after a pick. They are JS-only, as in v1 `s11.js:17-22`.<br>The s03 glossary matches v1 `s03.html` word for word. |
| **No new prose** | Every rendered sentence missing from v1 dist, the v1 scene JS, `story.md` and COPY_ADDITIONS is data: captions, topics, stamp results from `ch3_checks.json`, or computed labels. Each templated sentence (s07 family result, s09 tile and readout text, s04 twin, s05 readout, s11 "to put yourself on the board") was traced to its v1 source line. |
| **Numbers** | JS and no-JS DOM: **307/319 `.fact` spans covering exactly the 102 `fact_index` ids. 0 text ≠ `display`, 0 ids outside the 102, every one of the 102 rendered.** Inline `#cw-facts` has 102 entries, all equal to `facts.json`. `lint-digits` is clean, so every other digit is `data-datum`, `data-nolint`, SVG or table. Spot-checked against data: Magnify bar +1.39 pp with CI drawn 1.07–1.71 (from the % geometry); s06 MiniLM 10-nn even = 0.20 (`a3_rho_minilm_uniform22_fluency_adj` 0.2036); s08 gaps in SE 3.5/2.1/1.8/1.4/2.2/1.3/0.8 = W1_G3's 3.46…0.85. |
| **Caveats** | 13 `p.caveat`, one per scene, each after its figure and before the bridge. CSS `.caveat` is `ink` at body size (`global.css:405`), and `.step .caveat` is `ink`. None is animated. s09 "How we measured this" sits under the body, closed (F1 accepted). |
| **s10** | Caveat sits **after the forest and shortlist tiles** (DOM order: stage → era table → forest → shortlist → caveat → bridge), per D23. Ribbon is verbatim, top and inside the stage. "Does it survive the checks?" is `<details open>` with **9.2% vs 10.0%** and "all 5 checks". Shortlist: "In the **213** contests numbered **615 to 831**", 5 vs 19.7; "Without COVID (post hoc): 3 … 11.7". Placebo `a8_q4_canon` 0.34 pp "only partly about the news" is in the body. Era rows are tagged "(post hoc)" or "(planned)" from data (P3 +1.19 "(planned)"). |
| **s11 grading** | `data-dir`: short = `hurts`, original = `hurts`, wording = `none helps`, news = `none`. `board.ts:100` tests `dir.split(' ').includes(p)`. ✓/✗ only in the reader's line; no grid. |
| **s08 / s11 weights** | s08 h2: two equal Display lines, both `ink` (shot). s11 key lines are inline (`.verdict__key strong { font-size: inherit }`); "53.8% … the Coin, 50%" and "5 … 19.7 … (extension)" render at the same size and weight (shot `focus/w1440_light_focus_li8.png`). |
| **s05** | Headline rest `full` (`ink`). Readout uses `contest(id) = thumbs[id]?.official ?? id` (`LengthStrip.svelte:34`), and the build asserts that no offset file prints its file id (`S05KeepShort.astro:42-45`). The no-JS strip is revealed with "371 of 381". The recompute badge and v1 sentence are present. |
| **s06 table headers** | Exactly the D23 wording: "Word overlap: median of per-pool correlations, 10 neighbours, no controls (website recomputation, post hoc)" and "Meaning (MiniLM): official median, after length and predictability controls, 5 / 10 / 20 neighbours". No "22/22" count-up. "Vertical position carries no data." is not used anywhere. |
| **Post-hoc, extension and recompute labels** | Badges or tags in s06 (post hoc ×5, recompute), s07 ("!" duel post hoc; "illustration · uneven-exposure contest"), s08 ("(post hoc)" game gaps), s10 (COVID toggle and shortlist post hoc; ribbon ×2), s04/s05/s09 (website recomputation). No post-hoc badge on the s07 coefficient plot. |
| **No-JS answers** | s00: all 4 `<details>` name the correct option (B/A/B/A, matching `display_order` and winner), with gaps 0.47/0.32/0.33/0.31 and v1 vote counts. s08: all 7 put "crowd's pick" on the higher mean; "Photo finish" exactly where `clearer_pair_notebook_rule` is false. s07 "!": 7 pairs, all "within the noise (under 2 SE)", correct since `max_abs_gap_in_se` = 1.75. s11: all 4 backs visible. SSR states match their h2s: s04 all pools, s05 revealed, s06 state 3, s09 pooled Magnify with CI, s10 split by era. |
| **s12** | Only v1's two links (arXiv, ACL Anthology); no repo or notebook URL. AI disclosure verbatim. Team names as in v1. "The New Yorker" appears only in s00 and the s12 credits. |

## 2. COPY_ADDITIONS.md: rulings (B1: please write these into the I1 column)

| Rows | Ruling |
|---|---|
| B1 #1–#10 | All approved. #9 is unused on the page; it stays approved for single-lane strips only. |
| B2 #1–#10 | All approved. #7 is v1's aria-label minus its numbers. #6 tooltip is data only. |
| B3 #1–#7 | All approved. #6 is the I1 G2 wording, verbatim. |
| B4 #1–#9 | All approved. #6: verified that every pair is < 2 SE, so "within the noise" is true for all 7. |
| B5 #1–#5 | All approved. #1 "Split: every dot right of zero." = `a7_extreme_gap_above` 22 of 22. |

## 3. EMPHASIS.md

17 spans, all with a V1 match: the s09/s10 step leads, the s11 verdict leads, the key numbers and "Limits.". **Approved.** No emphasis sits in a caveat, and none separates a claim from its qualifier.

## 4. MINOR

| # | Issue → fix | Owner |
|---|---|---|
| M1 | COPY_ADDITIONS' "I1" column is still empty. Fill it from §2 (all ✓). | B1 |
| M2 | The s09 Magnify CI is `aria-hidden`. Screen readers get "+1.4 pp" without its likely range. The range is in text in the s09 check tile "main_gap" (+1.39 pp, 95% CI 1.07 to 1.71), so no information is lost. Optional: add `aria-describedby` from the Magnify figure to that tile. | B5 (optional) |
| M3 | In the s11 key lines, v1's `<strong>` stays on the main number only. Baseline facts match it through CSS (same size; the `.fact` weight renders equally bold in the shot). That meets D23. Re-check it if the `.fact` weight ever changes. | B5 |
| M4 | **Story-level note, not a page change** (carried from G2): in the extension, the top-tenth gap 9.2% vs 10.0% has a likely range of −1.44 to −0.20 pp (`a8_q2_top10_ci`), so news captions do slightly worse there. Its post-hoc no-COVID version (−0.17 pp) has a range that includes 0. The page's "no better" is correct but cautious. Worth one line in the README or notebook. | coordinator |

**Fidelity verdict:** ready to publish. The G1/G2 items are all closed: D2a, D23, D17/D18, s10 caveat, s11 weights, s06 headers, s05 numbers and the s01 visibility fix.
