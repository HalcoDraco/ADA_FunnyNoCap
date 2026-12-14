# X3 · Redesign of scenes s07–s12 and whole-page rhythm

Agent X3 (Phase 2), 14 Dec 2026. Nothing outside this file was written.

**Read for this plan:**
- `v2/BRIEF_v2.md`, `v2/DECISIONS.md` (D1–D20, G1 amendments, D18);
- `website/AGENTS.md` §6–§9;
- `v2/plan/R1–R5`, `T2`, `T3`, `T4_tokens.md`;
- `v2/validation/I1_G1.md`, `I2_G1.md`, `I3_G1.md`;
- V1 `story.md:184–391`, `site/src/scenes/s07–s12.{html,js}`, `design.md`, `site/NOTES.md`;
- V1 `validation/W1_G3.md` and `W2_G3.md`;
- the exported data in `v2/sandbox/I1/export/` (field names and sizes below were measured there);
- the `dataviz` skill (form, marks, anti-patterns).

**X1 dependency.** `v2/plan/X1_system.md` did not exist when this was written. Component names follow T2 §1 and R1 §0. Where X1 renames a shared piece, X1's name wins. The behaviour, props and data in this file stay. The shared pieces assumed are:

| Shared piece | Assumed name | Role |
|---|---|---|
| Scene wrapper | `Scene.astro {id, tone?: 'cinema'\|'alt', chapter?}` | One `<section id="sNN" aria-labelledby>` |
| Headline | `Headline.astro {kicker?, lead, rest?, restInk?: 'ink'\|'ink-2'}` | One `<h2>` |
| Prose numbers | `Fact.astro` / `Fact.svelte` | `{id, display}` |
| Caption text | `CaptionQuote` | Newsreader italic |
| Drawings | `PaperCard.astro {drawing, size, credit}` | Paper card with credit line |
| Labels | `Badge.astro {kind: posthoc\|recompute\|extension\|fragile\|illustration}` | Pill badges |
| Caveat and bridge | `Caveat.astro`, `Bridge.astro` | Scene closers |
| Table view | `TableView.astro {summary}` | `<details class="table-view">` |
| Section sources | `SourcesList.astro {ids}` | "Sources for this section" |
| Live region | `LiveRegion` (one per island) | Polite announcements |
| Data loader | `loadData(name)` (D15a) | Inline JSON first, then `fetch` |
| Shared state | `src/state/reader.svelte.ts`, `src/state/story.svelte.ts` (D20) | Cross-island state |
| Motion | `src/motion/` (T3 §5): `scene`, `regroup`, `scrollySteps`, `scrubBuild`, `revealBatch`, `maskedLines`, `requestRefresh` | All motion |

**Conventions in this file:**
- `story.md:NNN` is a V1 `story.md` line.
- `sNN.js:NNN` is a v1 scene file line.
- "v1 string" means visible text v1 already ships in HTML or JS. It is kept verbatim and is **not** a COPY_ADDITIONS entry.
- "NEW" marks a string that is new and must be listed in `website/COPY_ADDITIONS.md` (D2).
- `full`, `compact` and `reduce` are T3's motion variants: `full` is ≥1024 px with motion allowed; `compact` is below 1024 px with motion allowed; `reduce` is reduced motion.

---

## 0. Rules this plan applies everywhere (s07–s12)

1. **Headline split (D1, D1b, I1 I6).**
   - The `lead` part is Display size in `ink`. The `rest` part is Title size.
   - **The `rest` is `ink`, not `ink-2`, in s07, s08, s09 and s10.** In all four the second clause carries the finding or its qualifier: "only hair-thin", "A coin gets 50%", "but they split the crowd", "but shrinks … less often than chance".
   - Only s12's rest ("and where to check every number.") uses `ink-2`. s11 has no split.
2. **Caveats.** Every story (d) caveat is set in `ink` at the scene's body size, directly next to its claim. It is never inside a tooltip and never animated or hidden (T3 s10 rule, extended to every scene).
3. **Facts.**
   - Prose numbers are `Fact` spans (`tabindex="-1"`, popover on hover or long-press).
   - JS-computed labels keep v1's per-call decimals (D2a); each card lists them.
   - Only ids from the 102 `fact_index` ids are rendered (D2a). Section 8 gives the per-scene id lists.
4. **Hydration and data.**
   - Islands use `client:near` (D8a), one live region each (R5 G3), and props of about 20 KB or less.
   - `ext_timeline` is never passed as a prop: it is SSR'd from a build-time import and loaded lazily with `loadData('ext_timeline')` (D13, D15a).
5. **No-JS (D12, R5 G1/G2).**
   - Every chart is server-rendered in the state its h2 claims.
   - Games fall back to `<details><summary>Show the crowd's pick</summary>`.
   - Interactive-only hints are `.js-only`.
6. **Motion (D9).**
   - Each scene has one primary motion.
   - Global rise-in for `[data-reveal]`.
   - Masked line reveal only on headlines with **no** `.fact` span: s07, s09, s11 and s12. s08 and s10 headlines contain facts, so they use the rise-in (D9: SplitText never touches `.fact`).
   - No rotation of text or stamps, no bounce, no overshoot (OV-14).
   - Every v1 `rotate(-6deg)` stamp becomes `scale .92→1` plus opacity, 0.2 s.
7. **Colour (D10, T4 §4).**
   - Teal (`--c-you`, `--c-minilm`, `--c-uniform`) for You, Holm-passing rows and regime U.
   - Teal ramp (`--vote-1/2/3`) for vote levels.
   - Violet (`--c-topical`) for news; pale violet (`--c-covid`) for COVID.
   - Grey (`--c-plain`, `--context`) for plain captions, adaptive regimes and null bands.
   - `ink` with a text label for the Model and for selection rings, including the Reaper ring.
   - Dashed `--c-coin` (`ink-2`) only for chance.
   - Post hoc is a dotted stroke plus the `posthoc` badge.
   - One accent per view.
8. **Dataviz checks** (skill `anti-patterns.md`): one axis per plot; no number on every point; direct labels selective; gridlines solid hairlines; a 2px surface gap between fills; a table view per figure; hit areas of at least 24 px through a nearest-point search; tooltips that never gate a value.
   - Chart and label text is at least 13 px and lives in HTML overlays, not in `viewBox`-scaled SVG `<text>` (D9a, I3 I-5).
9. **D18 is respected in every card.** The checks are summarised in §7.

---

## 1. s07 · Wording: "Same joke, different words" (chapter opener + hero of The wording)

**Tone and layout.**
- `Scene id="s07" chapter="wording"`.
- The **opener band** is `data-tone="cinema"`, about 70svh, type only. It holds the nav eyebrow "The wording" (nav label reuse, NEW-visible), v1's kicker "Advice three: polish the wording" and the h2.
- The body is light (`surface`). It is a sequence of single-idea blocks at `--measure-wide`, each about one screen at ≥1024. There is no sticky stage (budget, §B).

### 1.1 Copy, in order (story.md:184–206; v1 `s07.html` paragraph split kept)

| # | Block | Source | Treatment |
|---|---|---|---|
| 1 | h2 | story.md:187 | lead "Same joke, different words:" + rest "wording goes with only hair-thin rating differences." Rest in `ink` (§0.1). Masked line reveal (no facts). |
| 2 | Guess | story.md:190 | `WordingGuess` (§1.2 D). Tile at `--measure-prose`, `surface-2`, radius 28. v1 strings: "Your guess" eyebrow, the 3 pills "Exclamation marks" / "Long words" / "Unusual phrasing", "Check my guess", the link "Skip to the answer" (→ `#s07-coef-h`). |
| 3 | Body ¶1 | story.md:193, the first 3 sentences (as `s07.html:21`) | Lead style for sentence 1; the rest Body. |
| 4 | Family lab | v1 `s07.html:24–53` | Figure, wide (§1.2 A) |
| 5 | Contrast pair | v1 `s07.html:56–67` | Two tiles in one row ("False friend", "Meanwhile, on the Reaper") |
| 6 | Body ¶2 | story.md:193, the "Less predictable … uneven contests)" sentence | Body |
| 7 | Coefficient figure + R² sliver | v1 `s07.html:72–108` | Figure, wide (§1.2 C) |
| 8 | Body ¶3 | story.md:193, "One illustration … (post hoc)." | Body. The caption is `<q class="cq">` with the straight quotes moved into the markup (I2 M-9). |
| 9 | Bad-cop twins + "!" duel | v1 `s07.html:112–140` | Two tiles in one row (§1.2 E, F) |
| 10 | Caveat | story.md:201 | `ink`, directly under row 9 |
| 11 | Bridge | story.md:204 | Lead style |
| 12 | Sources | v1 sources list | `SourcesList ids=[s07 ids]` |

### 1.2 Interactions → v2 components

**A. Families lab: `FamilyLab.svelte` (`client:near`). Chapter hero (D17): "Group by idea" with Flip.**

Props (about 6 KB), sliced in `S07.astro`:

```ts
{ families: { title: string; drawing: 649 | 774; cohort: 'even' | 'uneven';
              members: { caption: string; mean: number; votes: number;
                         counts: [n1: number, n2: number, n3: number] }[] }[];   // human_label === 'same_punchline' only (2 families)
  images: Record<649|774, {src: string; width: number; height: number; alt: string; credit: string}>; }  // getImage() webp 480
```

- The data comes from `families_examples.families[]`, using `title`, `human_label`, `drawing`, `cohort` and `members[].caption|mean_rating|votes|counts`.
- SE is computed in the island, exactly as v1 `seRating` (`s07.js:17`).
- Credits are "Contest 648" for file 649 and "Contest 774" (D1a, D4).
- **Never pass `meta`** (I2 M-15: it names a team member).

States, as in v1 `s07.js:71–206`:
1. **`loose`.** Chips scattered on the "desk". The prompt (v1 string): "Entries sent for one drawing, loose on the desk. Do they tell one joke?"
2. **`grouped`.** The prompt is v1's `'One family: "' + title + '". Which wording did the crowd rate highest? Tap one.'` Chips become buttons.
3. **`revealed`.** Chips are re-sorted best-first. Each shows a mean dot, a ±2 SE whisker, the mean (2 dp) and "N votes" (0 dp). The badge reads "crowd's top" / "your pick". The axis line (v1 string) reads "Rating zoomed in: {lo} to {hi} on the 1-to-3 scale. Dot: mean; line: about ±2 standard errors of vote noise." The result sentence is v1's (`s07.js:190–197`), including the uneven-exposure vote-count clause for 774.

Controls (v1 labels):
- tabs "Eminent domain" / "Shivering timbers" (`aria-pressed` pills);
- "Group by idea", which becomes "Scatter again" after the reveal;
- "Just show the ratings".

**SSR default (no-JS, and the state the h2 claims):**
- both families stacked as two `<section>`s (R5), each **grouped and revealed**;
- chips in rating order, with ±2 SE whiskers and numbers;
- each family's PaperCard (649 → Contest 648; 774 → Contest 774; D1a: 774 ships, so there is no blank card, I1 M5);
- the folder label (v1 string) "Provisional family: similar captions, mostly one punchline".

**JS mode.** On hydrate, if the lab is below the viewport:
- `gsap.set` puts tab 1 into `loose` and the ratings get `hidden`. Initial hidden states come from JS only (AGENTS §8). The answer leaves the AX tree, as R5 item 18 requires.
- If the lab is already in view, it stays revealed and "Scatter again" is offered.

**Loose layout, without rotation.**
- v1 rotated chips ±4.5° (`s07.js:83`); D9 forbids rotating text.
- v2 places the 5 chips in a 3×2 jittered grid on a desk area of `min(56rem, 100%)` × 18rem.
- Offsets are ±24 px x and ±14 px y from v1's seeded `rng(17 + i*31)`, deterministic per family.
- The desk is a `surface-2` tile with a hairline edge. The v1 folder skeuomorph is dropped (R1).

**Primary motion: regroup (T3 `regroup`, GSAP Flip, dynamically imported in the `full`/`compact` branch only; R5 §3.2).**
- **Group:** `Flip.getState(chips)` → move the chips into the family column (`ol.family`) → `Flip.from(state, {duration: .8, ease: 'power2.inOut', stagger: .06, absolute: true})`. The family label arrives **before** the chips move, with a 0.2 s fade (R4 D6). Total ≤ 1.1 s.
- **Reveal:** a second Flip re-sorts by mean (0.5 s, `power2.inOut`). The whiskers then grow with `scaleX` 0→1 from the dot (0.4 s, no stagger).
- **compact:** the same Flip. The desk becomes a two-column jitter of ±10 px.
- **reduce:** `mutate()` only. Gsap/Flip is not loaded.

**Keyboard and touch.**
- After "Group by idea", focus moves to the first chip (v1 `s07.js:132`).
- Chips are `<button aria-disabled>` until grouped.
- Targets are 44 px.
- Tabs are buttons, not ARIA tabs (R5).

**Announcements.** One live region. Grouping announces v1's "Grouped into one provisional family. Now pick the wording you think the crowd rated highest." The reveal announces v1's result sentence.

**Table.** The chips are text; the revealed list is the table (mean ±2 SE, votes).

**JS decimals (v1):** means 2 dp, gap 2 dp, noise ±2 dp, votes 0 dp, axis bounds 2 dp.

**B. Contrast pair: `FamilyContrast.astro` (no island).** Build-time HTML.
- **"False friend" tile.** v1 eyebrow and tag: "False friend · uneven-exposure contest". The lead is v1's. The two slips come from the `human_label !== 'same_punchline'` family, as `CaptionQuote sm` plus meta "rating {mean 2dp}, {votes} votes".
  - v1 showed no drawing here. Keep it that way: no new drawing use.
- **"Meanwhile, on the Reaper" tile.** v1 tag "nearest twins, family not verified". The top-similarity pair comes from `extras.drawing_636_neighbour_pairs.pairs`, plus "Meaning similarity {sim 2dp} of 1."
  - Reaper mark: 2px `ink` ring on the tile edge plus the word "Reaper" in the eyebrow (`--c-mark`). This is v1's accent ring.
- The 2-dp numbers are computed at build time with the ported `CW.num` (D2a). `lint-digits` sees them as data-derived. Mark the container `data-nolint-computed` if T1's lint needs it.

**C. Coefficient plot + R² sliver: `CoefPlot.svelte` (`client:near`).**

Props (about 6 KB):

```ts
{ rows: {cohort:'original'|'extension'; feature:string; label:string; estimate:number; ci_low:number; ci_high:number; holm:boolean}[34];
  order: string[17];                                   // wording_coefs.sort_order_original
  r2: {original:number; extension:number};             // cohorts.*.r2_within
  keyFacts: {surprisal:{id:'a5_beta_surprisal_orig',display:string}; exclamation:{id:'a5_beta_exclamation_orig',display:string}};
  r2Facts: {original:{id:'a5_orig_r2',display}; extension:{id:'a5_ext_r2',display}} }
```

- It reads `story.s07Guess` (a `Set<feature>`) written by `WordingGuess.svelte`.

**Form.**
- A dot-and-whisker plot (dataviz "magnitude with uncertainty") with 17 rows on one shared x axis, domain fixed at `[-0.06, 0.06]` (v1). The zero line is the `axis` token.
- Holm-passing dots are solid `--c-minilm` teal (series-1, "focus"). The others are hollow `--context` rings. The CI whisker is a 2px `ink-2` line.
- **No post-hoc badge** (I1 I10, D18).
- Direct value labels **only** on Holm-passing rows (selective labelling). The even cohort uses the fact displays "−0.039 SD" and "−0.037 SD"; other rows show `estimate` at 3 dp signed plus " SD" (v1).
- Row labels are HTML, at least 13 px. v1's label map `label.replace(/\s*·\s*(.+)$/,' ($1)')` turns "Length · log words" into "Length (log words)" (W2_G3 M9).
- Below 560 px, labels stack above their row (v1 layout).

**Controls** (v1): cohort pills "Even exposure" / "Uneven exposure" in one row above the plot (AGENTS §9).

**Legend** (v1 strings):
- "clear after correcting for testing many features (Holm)" (solid dot);
- "not clear" (hollow);
- "line: likely range".

**Guess highlight.**
- Rows the reader picked get a `surface-2` row band plus the small label "Your guess" (NEW, I1 I8 allows "Your guess" labels).
- No pin, no gap shading, no rescale (D18).

**R² sliver.**
- Two thin bars, one per cohort, each spanning the full `--measure-wide` width (100%).
- The explained part is `max(3px, r2×100%)` in teal with a 4px rounded data end. The rest is `--context` at 35% with the v1 label "the rest: the joke's execution, taste and vote noise".
- At 68rem, 1.7% is about 18 px wide: the "hair-thin" headline made literal, with nothing exaggerated.
- The active cohort row is `ink`; the inactive row is `ink-2` (v1 `is-active`).

**Tooltip** (hover and focus; rows are focusable as one roving group, ↑/↓):
- "{label}: {est 3dp} SD, approximate 95% interval {lo} to {hi}; {clear|not clear} after the Holm correction" (NEW template; AGENTS §6 wording).

**Table** (`TableView`, v1 summary "Show the numbers as a table"):
- columns Feature / Cohort / Estimate / Likely range / Holm;
- **both cohorts, 34 rows** (R5: "tables carry every state of a toggle");
- the "Cohort" column header is NEW.

**SSR default:**
- the even cohort, every whisker drawn, legend, R² bars;
- the `aria-label` is v1's dynamic sentence for the even cohort (`s07.js:313`).

**Motion.**
- On a cohort switch, dots and whiskers tween `cx`/`x1`/`x2` (0.45 s `power2.inOut`, Svelte `Tween`). 17 marks, so attribute tweens are fine.
- reduce: instant.

**Live region:** announces "Even exposure" / "Uneven exposure" + the v1 `aria-label` sentence.

**D. Guess: `WordingGuess.svelte` (`client:near`, about 0.5 KB props: `{keyFacts, wordLen:{estimate}}`).**
- Writes `story.s07Guess`.
- "Check my guess" announces the v1 result sentence (`s07.js:368–373`, with "You matched the data on k of 3 …"). The pills then get v1's `is-right`/`is-wrong` styling: an `ink` check or cross icon **inside the pill, next to the reader's own option**. This grades the reader's guess, not the advice (D17).
- No-JS: the guess tile is `.js-only`. The answer is in the coefficient figure and the prose.

**E. Bad-cop twins: `BadCopTwins.astro` (static).**
- Two CaptionQuote tiles, each "Oh? You think I'm the bad cop?" with Facts `a10_badcop_high` / `a10_badcop_low`.
- Vote counts come from `extras.identical_text_noise.family.members` (`caption_id` `613:413` / `613:6362`, 0 dp, "N votes").
- Eyebrow (v1) "Same words, twice"; badge `illustration` = "illustration · uneven-exposure contest" (story.md:198).
- Note (v1): "Same text, same drawing, different crowd luck: this is the noise floor any wording difference has to beat."

**F. "!" mini-duel: `BangDuel.svelte` (`client:near`).**

Props (about 3.5 KB):

```ts
{ pairs: {with:{caption,mean,se,votes}; without:{caption,mean,se,votes}; gapInSe:number; gapWithoutMinusWith:number}[7];
  summary: {max_abs_gap_in_se:number};
  facts: {n:{id:'a5_excl_pairs_n',display}; withoutHigher:{id:'a5_excl_pairs_without_higher',display}} }
```

- Data: `wording_pairs.all_pairs[]` and `summary`.
- Eyebrow "With or without '!'" + `posthoc` badge (I1 I10: the badge stays here).
- Flow, as v1 `s07.js:411–501`:
  - two option tiles; the left/right order alternates by index;
  - after a pick, both show a mean ±2 SE meter, the mean (2 dp) and votes;
  - the pill badge "within the noise" (v1 string) appears with scale 0.92→1 and opacity, 0.2 s, with no rotation;
  - the message is v1's sentence (gap 2 dp, SE 2 dp);
  - "Next pair" and "Show all pairs";
  - the summary (v1) after 7 pairs, or on "Show all pairs".
- **Strip.** One horizontal axis from −2.5 to +2.5 SE. A `surface-2` band shades −2…+2 with its label "within the noise (under 2 SE)" in HTML. Played pairs are 12 px `ink` dots in three lanes; the current pair has a ring. The end labels (v1) read "← with '!' higher" / "without '!' higher →".
- **No-JS:** pair 1 is SSR'd with the question. All 7 pairs are listed in `<details><summary>Show the crowd's pick</summary>` (NEW summary text, already accepted by I1/I2) with both captions, the means and the gap in SE. The strip is SSR'd with **all 7 dots** (the state of "Show all pairs").
- **Live region:** the result message only. v1 also double-announced (R5 G3); v2 announces once.
- **Table:** the 7-row `<details>` above (with "!" / without / gap in SE).
- **reduce:** instant meters.

### 1.3 Motion summary

| Variant | Behaviour |
|---|---|
| Primary | Flip regroup (§1.2 A) |
| Everything else | Global rise-in |
| Opener h2 | Masked lines |
| compact | Same Flip, smaller jitter |
| reduce | Static mutate; no Flip import |

### 1.4 Facts used (15)
`a4_fam_uniform_main_coverage`, `a3_icc_main_uniform22`, `a3_icc_main_uniform22_shuffled`, `a3_icc_main_uneven359`, `a5_n_features`, `a5_orig_r2`, `a5_ext_r2`, `a5_beta_surprisal_orig`, `a5_beta_exclamation_orig`, `a10_badcop_high`, `a10_badcop_low`, `a5_excl_pairs_n` (ph), `a5_excl_pairs_without_higher` (ph), `a4_review_same_punchline`, `a4_review_families`.

### 1.5 What makes it striking (within Pablo's language)
- **A dark opener** with one sentence, then a white desk where five Newsreader-italic captions sit loose beside the Contest 648 paper card.
- **One press** gathers them into a family; a second press re-ranks them and their whiskers overlap almost completely.
- **The R² sliver** runs the full wide measure. Its 1.7% teal sliver is the honest picture of "hair-thin", with no zoom.

---

## 2. s08 · Rematch: you vs the Model and the Coin (dark game room)

**Tone and layout.**
- `Scene id="s08" tone="cinema" chapter="wording"`, the whole scene (AGENTS: "the game"). `color-scheme: dark`.
- Paper cards stay white (D11).
- The opener line is v1's `band-field` kicker "Rematch: you against the Model and the Coin", at 14 px weight 600 in `ink-2`. The coin doodle is dropped (R1).

### 2.1 Copy, in order (story.md:208–226)

| # | Block | Treatment |
|---|---|---|
| 1 | Kicker | "Rematch: you against the Model and the Coin" (v1 string) |
| 2 | h2, story.md:211 | **Two lines at the same Display size, both `ink`**: "A model picks the better-rated wording {{a6_acc_stylelm_orig}} of the time." / "A coin gets {{a6_chance}}." Both numbers are weight 700, proportional figures. This is I1 I6 and D1b: the coin clause is never demoted. Rise-in, not SplitText (the h2 contains facts). |
| 3 | Body, story.md:214 | The first 2 sentences in Lead style; the rest Body at `--measure-prose`. |
| 4 | Arena | 12-column grid: game tile in columns 1–7, scoreboard tile in columns 8–12. Below 1024 they stack: game, then scoreboard. |
| 5 | Caveat, story.md:221 | `ink`, directly under the arena, inside the cinema section |
| 6 | Bridge, story.md:224 | Lead |
| 7 | Sources | `SourcesList` |

### 2.2 Interactions → components

**A. Game: `GameVsModel.svelte` (`client:near`).**

Props (about 3.5 KB):

```ts
{ pairs: { id:number; drawing:number; order:('winner'|'loser')[]; photo:boolean; gap:number;
           winner:{text,mean,z,se_z,votes,v1,v2,v3}; loser:{…} }[7];                 // game_pairs.vs_model_pairs, sorted by id
  images: Record<number,{src,width,height,alt,credit}>;                             // 659, 653, 651, 649, 654, 641, 635 → Contest 658, 652, 650, 648, 653, 641, 635
  modelFact: {id:'a6_acc_stylelm_orig', display:string} }
```

**Writes** `reader.game[i] = boolean`. "Play again" resets `reader.game = []`.

**Round card.**
- A 4-column PaperCard thumbnail with full alt (R5 §2) and the credit "Contest N" in the tile label.
- The question (v1) "Which wording did the crowd rate higher?" and two CaptionQuote md option tiles in `display_order`.

**After a pick:**
- the options become `aria-disabled`;
- each gets "{mean 2dp} mean of {votes} votes", the tag "crowd's pick" on the winner (v1 strings), and a vote-composition bar in the teal vote ramp (`--vote-1/2/3`, 2px surface gaps, words in the tooltip and table; T4: never a teal "You" dot inside the bar);
- the pill badge "Photo finish" or "Clearer gap", plus "gap {mean_gap 2dp} points = {gapSE 1dp} SE[, under 2 SE]" (v1);
- the message sentence (v1 `s08.js:241`), including **"The Model has no saved answer for this round; overall it is right 53.8% of the time."** That sentence is kept: it is the honesty line.

**Pips.** An `<ol>` of 7 with sr-only "Round k: right/wrong/not played" (v1).

**Buttons** (v1): "Next round" moves focus to the first option; "Play again".

**Restore.** If `reader.game` already has answers (hot reload), restore them, as v1 `s08.js:331`.

**No-JS** (R5 s08, replaces v1's "The rounds need JavaScript"):
- an SSR `<ol>` of the 7 rounds, each with the thumbnail, both wordings, and `<details><summary>Show the crowd's pick</summary>`;
- inside the details: the means, votes, gap, gap in SE and the "Photo finish"/"Clearer gap" label (all build-time, v1 decimals).

**Live region:** one region for the result and, after round 7 only, the summary line (R5).

**B. Scoreboard: `ScoreRace.svelte` (`client:near`), shared with s11.**

Props (about 1 KB):

```ts
{ bench:{model:number /*53.8*/; ci:[number,number] /*52.2,55.3*/; chance:number /*0.5*/};    // game_pairs.model_benchmarks
  facts:{model, ci, pairs, chance, nRounds};                                                 // ids below
  showCoins:boolean;  title:string; context:'s08'|'s11' }
```

**Form.** A lane chart on **one shared percent axis**, 0%–100%, with ticks at 0/25/50/75/100 (v1 `s08.js:76`). This is D17: percent axis, CP, model's overall rate.

| Lane | Mark |
|---|---|
| **You** | 12 px teal dot at k/n, plus the exact Clopper–Pearson 95% interval as a 6 px teal-tinted bar. The interval code is ported verbatim from `s08.js:35` (`cpInterval`) and must match W1_G3 for k = 0, 3, 5, 7. Value text (v1): "k/n = x%, 95% interval a% to b% (exact binomial)". Before play (v1): "Play a round to get on the board." |
| **The Model** | `ink` dot at 53.8 plus a `context` band 52.2–55.3. The value text is v1's "{{a6_acc_stylelm_orig}}, likely range {{a6_acc_stylelm_orig_ci}}, over {{a6_pairs_orig}} pairs": this labels it as the model's overall rate (D17), with no new copy. **No "scaled to n" marker** (D18, I1 I7). |
| **The Coin** | A dashed `--c-coin` vertical line at 50% across all lanes (v1 overlay), plus a lane label "{{a6_chance}}, every time, in the long run" (v1). |
| **Coin players** | v1's lane "Coin players · simulated" (I1 M7: keep the label): 9 seeded coins (`rng(636)`, v1). From round 1 on, each is a 10 px `context` dot at wins/n, stacked into lanes. Value text (v1): "9 coins, n flips each: from lo/n to hi/n." Before play: "Each one flips a coin every time you play a round." `.js-only` (randomness; R5). |

**Summary line** (v1 `s08.js:262–275`): after n<7 rounds, "your likely range still runs from …"; at 7, the final sentence including v1's tail "a coin scores this well X% of the time" (1 dp). No distribution chart (D18).

**Primary motion ("race tracks", T3 s08).**
- After each round the You dot and interval tween to the new values (Svelte `Tween`, 0.45 s `power2.inOut`).
- The coin players **slide** horizontally to their new share (0.45 s, stagger 0.04 s, total < 0.4 s). v1's `rotateY` coin flip is dropped (D9, OV-14).
- Watching the teal interval shrink round by round while it still straddles the dashed 50% line is the scene's argument.
- reduce: instant.

**Keyboard.** The You and Model marks are focusable `<g tabindex=0>` with a focus tooltip (value, likely range, n; T2 tested). The tooltip template is NEW: "{who}: {x}%, likely range {a}–{b}%, n = {n}".

**Table.** An sr-only table: Player / Share / Likely range / n. The caption "Scoreboard: share of rounds won, with a likely range" reuses v1's sub-line. Coin players are not tabulated (R5).

**SSR default:**
- Model band and dot;
- the dashed Coin line;
- the You lane text "Play a round to get on the board.";
- the coin lane `.js-only`.

### 2.3 Motion
- Primary: race tracks.
- The photo-finish pill: scale 0.92→1 plus opacity, 0.2 s.
- The vote bars fill with `clip-path: inset(0 100% 0 0)` → `inset(0)`, 0.45 s.
- compact: the same.
- reduce: instant.
- The arena tiles rise in. Nothing is sticky.

### 2.4 Facts used (9)
`a6_acc_stylelm_orig`, `a6_chance`, `a6_pairs_orig`, `a6_acc_stylelm_orig_ci`, `a6_acc_tfidf_orig`, `a6_acc_style_orig`, `a6_game_vs_gap_range` (ph), `a6_game_vs_pairs` (ph), `a10_game_pairs_unchecked`.

### 2.5 Striking
- **The cinema room:** a black section, a two-line headline at equal size (the model number and the coin number are equally loud), and white paper drawings.
- **The scoreboard** in which the reader's own interval keeps covering the coin. Honest suspense, not a leaderboard.

---

## 3. s09 · News: 22 weeks, Magnify (chapter opener + hero of The world)

**Tone and layout.**
- `Scene id="s09" chapter="world"`.
- The **opener** is cinema and continues the s08 dark run (§B). A hairline plus the nav eyebrow "The world" (NEW-visible, nav label) mark the chapter turn. Then come the kicker "Advice four: joke about the news" (v1 string; the doodle is dropped) and the h2.
- The body is light from the guess on.
- The scrolly is sticky at `full`.

### 3.1 Copy, in order (story.md:228–254; v1 order, with one I1-directed move)

| # | Block | Source | Treatment |
|---|---|---|---|
| 1 | h2 | story.md:231 | lead "News jokes do not score higher," + rest "but they split the crowd." in `ink`. Masked lines. |
| 2 | Guess | story.md:234 | v1 pills "Higher" / "Lower" / "The same", plus the link "Skip the guess". The result lines are v1's `GUESS` strings (`s09.js:16–20`). No pin or arrow (D18). |
| 3 | Body | story.md:237 | One paragraph; "Still managing Trump Tower?" as `<q class="cq">`. |
| 4 | "How we measured this" | story.md:240, the first two sentences (the lexicon, precision, recall and recall floor; v1 `s09.html:97–100`) | **Closed `<details>`, directly under the body** (I1 I5 fix text, D1b), styled as a `surface-2` tile (R3 #10). Not in chapter notes. The facts inside stay live. |
| 5 | Sticky scrolly | v1 `s09.html:22–76` | §3.2 A–C; steps 0–3 verbatim from v1 |
| 6 | Table | v1 `s09.html:78–82` | `TableView` "Table: the contests behind the chart" (v1), plus the v1 recompute note |
| 7 | Checks | v1 `s09.html:84–103` | h3 "Does the split survive our checks?" (v1), lead line (v1), 11 tiles (§3.2 D) |
| 8 | Attention block | v1 `s09.html:89–96`; text = story.md:240, 3rd sentence | `fragile` badge "weak, fragile" + "The attention test", the paragraph, then `<details>` "The attention checks, one by one" with the 4 `attention*` rows (v1) |
| 9 | Caveat | story.md:249 | `ink` |
| 10 | Bridge | story.md:252 | Lead |
| 11 | Sources | | `SourcesList` |

Row 4 is placed as I1 I5 asks: "directly under the s09 body". v1 had it after the stamps. The words do not change. Flag it for I1 to confirm (§9).

### 3.2 Interactions → components

**A. `NewsSeason.svelte` (`client:near`): tiles + modes + chart.**

Props (about 10.3 KB, measured):

```ts
{ weeks: {contest, cartoon_file_id, window_start, window_end, topical_share, rating_gap_sd,
          date_caveat, long_window_probable, topics:string[≤3]}[22];          // ch3_weekly.weeks, top_topics[].label only
  perContest: {contest, extreme_gap_pp, topical:{…}, plain_matched:{…}, topical_captions}[22];   // ch3_split.per_contest
  matched: {topical:{not_funny,somewhat,funny}, plain:{…}, extreme_gap_pp, ci95_pp:[lo,hi]};      // ch3_split.matched
  thumbs: Record<number,{src,width,height}>;                                  // 22 × 480 webp, alt="" (R5 §2: the button text names it)
  facts: {rating_above, extreme_gap_above}  }                                 // for the strip counts (v1 s09.js:404)
```

- State is `story.s09 = {mode:'mix'|'magnify'|'strips', sel:-1..21}`, so the steps (Astro markup) and the island stay in sync.
- Week labels use `Intl.DateTimeFormat('en-US',{timeZone:'UTC', month:'short', day:'numeric'})` (I2 M-20), giving v1's "Oct 1–7"-style strings.

**Tile row** (v1 `s09.js:97–167`):
- A **native horizontal scroller** inside the sticky stage, at every width.
- 23 `aria-pressed` buttons: "All 22 / contests, pooled", then 22 tiles. Each tile has a thumbnail, "No. N" (or "Reaper"), "≈" plus the week, 2 topics (from data, `(control)` filtered out), and a share bar in `--c-topical` with "x% news" (1 dp).
- Prev/Next arrow buttons (v1 aria "Previous contest" / "Next contest").
- Roving ←/→/Home/End (v1 `s09.js:141`).
- `data-lenis-prevent`, `tabindex=0 role=region` (R5 G5).
- The note (v1): "≈ submission dates uncertain by a day or more (timing only; votes unaffected)."
- **Not** a sticky `translateX` horizontal-track scene. See §9 flag F2: it keeps the sticky budget and follows R4 A9 and NN/g.

**Mode pills** (v1): "Vote mix" / "Magnify" / "Points vs split", in one row above the chart.

**Panel title** (v1 strings, from data): "All 22 contests, pooled", or "The Reaper, contest 636, week of …, 24 news captions".
- The `recompute` badge "website recomputation" shows whenever a single contest is selected or the mode is `strips` (W1_G3 I3).

**Figcaption:** the v1 `CAPS[mode]` strings.

**Phone step caption:** `stepcap` (v1, W2_G3 I5). Below 1024 the active step's text is cloned under the pills. It is `aria-live=off`, because the island's live region already announces the change.

**B. The three chart states.** All are HTML/SVG with labels in HTML (D9a).

1. **Vote mix (step 0; the first JS state, not the SSR default, see "SSR default" below).**
   - Two 100% stacked bars, "News captions" and "Plain captions, same rating" (v1 labels).
   - Segments use `--vote-1/2/3` (not funny / somewhat / funny) with 2px surface gaps. The words and % (1 dp) sit in the value row under each bar, with a 10 px swatch (R1: swatches replace v1's face stamps).
   - v1 note: "At this scale the two bars look the same. Press Magnify."

2. **Magnify (step 1): the chapter hero (D17).** It **ends on v1's pp-difference view with its CI** (I1 I4, D18). The end state is exactly v1 `drawMagnify` (`s09.js:287–347`):
   - 4 rows: "Not funny", "Somewhat funny", "Funny" (bars in their vote-ramp colour) and "Both extremes" (bar in `--c-topical` violet, weight 600 label).
   - Diverging bars from 0 on a symmetric pp axis `[-m, m]`, `m = max(2, ceil(1.3·max(|d|, ci_hi)))` (= 3 pooled).
   - Ticks every 1 pp, with "0" as the solid `axis` zero line.
   - The CI whisker (`ci95_pp`) sits on "Both extremes" in the pooled state only (v1: per-contest has no CI).
   - Value labels are 1 dp signed "pp" in a **fixed label gutter**: negative values sit right of zero, positive values are clamped to the track edge, and they have a `paint-order: stroke` halo (the W2_G3 I3 fix).
   - Note (v1): "Percentage points, news minus plain. Whisker: likely range of the extremes gap. Fewer lukewarm votes, more of both extremes."

   **The transition (mix → magnify), triggered, not scrubbed** (R4 principle 2: no frame of a scrub may show a half-rescaled axis as if it were data). One GSAP timeline, 1.2 s total, played on step enter or pill press and reversed on scroll-back:

   | Time | What happens |
   |---|---|
   | 0–0.3 s | The "Plain" bar collapses to a hairline at its own position; its label fades to `ink-2`. It becomes the reference. |
   | 0.3–0.8 s | The news bar's three segments detach (2px gaps open), move into three rows and re-anchor at x = 0. Each segment's width tweens from its share (in %) to \|news − plain\| (in pp) on the new axis. At the same moment the axis cross-fades from "0%…100%" ticks to "−3…+3 pp" ticks, and the figcaption swaps to the v1 magnify caption, so the unit change is stated in words as it happens (no hidden rescale). |
   | 0.8–1.0 s | The "Both extremes" row rises in (24 px, opacity). |
   | 1.0–1.2 s | The CI whisker draws with DrawSVG, 0→100% from the mean outward. |

   - The **final frame is the v1 view**. The no-JS, `reduce` and `compact`-without-motion states render it directly.
   - Flip is not used on SVG (R4 flag 3): the bars are HTML `div`s (v1 used HTML too), so `gsap.to` on `transform`/`width` is safe. Width tweens on 4 elements are acceptable; 3 of the 4 can use `scaleX` with `transform-origin` at 0.
   - **Per-contest variant (step 2, the Reaper).** The same view for `per[sel]`, with no whisker, the recompute badge and the panel title. The step text carries v1's microcopy "Reaper: {{a10_636_extreme_gap_pp}} from only {{a10_636_topical_captions}} news captions."

3. **Points vs split (step 3).**
   - Two 22-dot strips sharing the `NewsSeason` x logic (each strip has its own symmetric axis: SD for points, pp for split; two separate plots, never a dual axis).
   - Dots are 12 px `ink-2` with a 2px surface ring. The Reaper gets the `--c-mark` ring plus the HTML label "the Reaper". The selected contest gets a second ring.
   - Count labels (v1) "ahead in {{a7_rating_above}}" / "right of zero in {{a7_extreme_gap_above}}" are **lifted above the dot rows** with a halo (W2_G3 I3).
   - Hints (v1): "← plain ahead" / "news ahead →".
   - The v1 deterministic swarm (`s09.js:373–392`) is computed during SSR.
   - Hover and tap use a nearest-dot search within 24 px. The tooltip is v1's `<title>` text "Contest N: +x pp" (v1 decimals: SD 2 dp, pp 1 dp), now an HTML tooltip.
   - recompute badge on.

**C. Steps (`[data-step]`, Astro markup, v1 text verbatim, `s09.html:58–75`).**
- `scrollySteps(sceneEl, e => applyStep(e.index))` at `full`.
- The steps keep their v1 "Show …" link buttons (`data-go`), which also work below 1024. Below 1024, the steps stack under the stage and the pills drive the state (no scroll-driven state; T3).
- `applyStep` is v1 `s09.js:194`: 0 = pooled mix; 1 = pooled magnify; 2 = the Reaper's magnify; 3 = strips with the Reaper selected.
- Each step is 75svh; the stage is `stage--sticky`; the scene is `--scene-h` ≈ 300svh. Inactive steps stay `ink-2` (≥4.5:1, v1 I11).

**SSR default (no-JS; the state the h2 claims, "split the crowd"):**
- the pooled **Magnify** end view with the CI, and the pill "Magnify" pressed;
- the tile row with "All 22" pressed;
- the static sentence (v1 `s09.html:46`) in an sr-only `<p>`.

At hydration, if the stage is below the viewport and the variant is `full`, `gsap.set` moves it to step 0 (mix). The table is SSR'd.

**Live region** (one, in the island; v1 `#s09-live`):
- for tiles, v1's "Contest N: news captions get +x pp more extreme votes, from k news captions.";
- for pills and steps-by-button, "{label}: chart updated." (v1);
- scroll steps are not announced (R5 G3).

**Table** (`<details>`, v1): Contest / Week / Top topics / News share / Rating gap (SD) / Split (pp). 22 rows, `table stack` on phones, `data-lenis-prevent`. The first line is the v1 recompute note.

**D. Check tiles: `CheckStamps.astro` (no island) plus a 1 KB `<script>` for "Open every stamp".**
- Data: `ch3_checks.checks`, build-time, filtered `!/^attention/` → **11 tiles**: rating, main_gap, quadratic, vote_halves, simulated_null, no_dominant, no_trump, strict_lexicon, length, placebo_evergreen, controls.
- Each tile is a native `<details>` (R5) in a 3-column grid of `surface-2` radius-28 tiles (2 columns at 768, 1 column at 390). The summary holds:
  - an inline-SVG verdict icon (v1 `ICON` paths, 1.5px stroke, `aria-hidden`);
  - the `label` as a pill (`ink` text; the verdict is carried by icon plus word, never colour alone);
  - the `question`.
- The body holds `result` and, if present, "Caveat: {caveat}" (v1).
- **No tilt, no rotation, no rubber-stamp skeuomorph** (v1 `--tilt` is dropped; task brief). On open, the result rises 8 px plus opacity, 0.2 s (reduce: none).
- "Open every stamp" / "Close every stamp" (v1 strings) is `.js-only`.
- `placebo_evergreen` reads "mostly not: about a sixth"; its text comes only from the JSON (design.md table rule).

**E. Attention list** (v1): 4 `<li>` with "**question** (label) result", build-time.

### 3.3 Motion summary

| Variant | Behaviour |
|---|---|
| Primary (full) | Magnify transition, triggered on step 1. Other step changes are 0.45 s state tweens. |
| compact | Pill-driven. The same 1.2 s timeline on pill press. |
| reduce | Instant (≤150 ms fade). |
| Opener h2 | Masked lines |
| Tiles, check tiles | Rise-in |

### 3.4 Facts used (21)
`a7_matched_topical_somewhat_funny`, `a7_matched_plain_somewhat_funny`, `a7_extreme_gap_pp`, `a2_uniform_pools`, `a2_uniform_captions`, `a7_topical_share`, `a10_core_years`, `a7_rating_gap_sd`, `a7_rating_gap_ci`, `a7_rating_above`, `a7_extreme_gap_above`, `a7_kind_persistent_politics_pp`, `a7_no_trump_pp`, `a7_placebo_canon_pp`, `a10_636_extreme_gap_pp`, `a10_636_topical_captions`, `a7_lexicon_topics`, `a7_precision`, `a7_recall`, `a10_core_recall_floor`, `a10_ext_years`.

### 3.5 Striking
- Two bars that look identical, and then, in one motion, the same numbers re-expressed as differences, with the unit change spoken in the caption. The scene ends on a violet "+1.4 pp" with its likely range.
- After that come 22 dots all right of zero, beside 22 dots straddling zero.
- The honesty is the drama: we show how small the effect is before showing that it is everywhere.

---

## 4. s10 · Beyond 2016–2024: the extension

**Tone and layout.**
- `Scene id="s10" tone="alt" chapter="world"`: the whole section on `surface-2`. It marks a different regime without cinema (R1).
- Tiles inside the section use `surface` (T4).
- The timeline uses `--measure-media` (90rem) at ≥1024.

### 4.1 Copy, in order (story.md:256–282)

| # | Block | Source | Treatment |
|---|---|---|---|
| 1 | Ribbon | story.md:259, **verbatim** "Extension · {{a10_ext_years}} · different voting regimes" (I1 M6) | `Badge kind="extension"` at the top of the section. It is **repeated inside the sticky stage** (top-left of the chart tile), so it is visible on every state (story.md:274). Never animated. |
| 2 | Kicker | "Does it hold beyond {{a10_core_years}}?" (v1 `s10.html:4`) | Small kicker |
| 3 | h2 | story.md:262 | lead "Across {{a10_ext_years}} the split holds almost everywhere but shrinks," + rest "and editors shortlist news jokes less often than chance." (Title scale for both, as R1; rest in `ink`). Rise-in (contains a fact). |
| 4 | Body | story.md:265 | Body; includes the placebo "({{a8_q4_canon}}), so the split is only partly about the news" (W1 partial placebo) |
| 5 | "Does it survive the checks?" | story.md:268 | `<details open>` tile (v1). It holds the extension's "no better with the crowd" (9.2% vs 10.0%) and "passes all 5 checks fixed in advance" (W2_G3 I1). |
| 6 | **Caveat, moved above the chart** | story.md:277, verbatim | `ink`, set directly after block 5 and **before** the timeline stage (coordinator: "caveat above chart"; R2 #12). Its four clauses cover the timeline decline, the Wikipedia link (body), LLM recall (body) and editors (finalists, below), so above all three figures it is still adjacent to its claims. Flag F3. |
| 7 | Sticky scrolly | v1 `s10.html:14–61` | §4.2 A |
| 8 | Era table | v1 "Table: the seven eras" | `TableView` |
| 9 | Two-tile grid | v1 `s10.html:68–92` | Regime forest; "Who reaches the shortlist?" |
| 10 | Bridge | story.md:280 | Lead |
| 11 | Sources | | `SourcesList` |

### 4.2 Interactions → components

**A. Timeline: `ExtTimeline.astro` (SSR SVG) wrapped by `ExtTimelineControls.svelte` (`client:near`).**

The full timeline is drawn **at build time** in Astro, inside the island's `children` slot (static HTML). The island never receives the 378 contests as a prop.
- `S10.astro` frontmatter imports `public/data/ext_timeline.json` at build time (T5 A3 allows this; the file is never passed as a prop).
- It computes the scales with `d3-scale` (`scaleUtc` x, `scaleLinear` share and gap).
- It emits the SVG with one `<circle>` per contest carrying `data-i`, `data-dy` (the COVID offset, precomputed exactly as v1 `s10.js:130`) and `class="hollow"` when `q3_gap_pp == null` (12 contests).
- Era marks are emitted twice per era (`g.with`, `g.without`) from `ext_split_by_regime.rows` sections `epoch` and `epoch_no_covid`. Each `without` group carries `data-ph` from `post_hoc`: true for P0, P1, P2, P5 and P6; false for P3 and P4, which were planned.

Island props (about 3 KB):

```ts
{ epochs: {epoch,name,start,end}[7]; regimes:{regime,name}[4];
  eraRows: Record<P0..P6,{with:{mean_pp,low_pp,high_pp}; without:{mean_pp,low_pp,high_pp,post_hoc}}>;
  readoutFacts: {} }
```

On hydrate the island runs `loadData('ext_timeline')` (lazy, 75 KB raw / 8.4 KB gz), but only to build the **readout** strings and the keyboard index (v1 `show()`, `s10.js:276`). The SVG is already there. If `loadData` fails, the chart and toggles still work; only the per-contest readout is missing.

**Marks** (v1 `drawTimeline`, with v2 colours):

| Mark | Encoding |
|---|---|
| Era bands | Alternating `surface`/`surface-2`. The P3 band gets a `grid` fill. Names come from `epochs[].name`, in HTML, at least 13 px; below the width threshold they fall back to the code (v1 rule). |
| Share lane | Title (v1) "Captions naming the news, % of each contest". Dots are 5–6 px `--c-topical` violet; hollow ones are violet rings. |
| COVID layer | Bars at `--c-covid` pale violet with the HTML label "pale: COVID captions" (v1 "← pale: COVID captions"), always text-labelled (T4: below 3:1). |
| Reaper | `--c-mark` ring plus the label "Reaper", from data (contest 636). |
| Split lane | Title (v1) "The split: extra extreme votes (pp), by era". Per era: a CI band in violet at 22% plus a 3px mean line plus a 2 dp signed label. The core reference line (`core_reference_pp`, data) is labelled "core season +1.4 pp" (v1, 1 dp). Gridlines are solid hairlines. |
| Regime underline | 8 px rects: `--c-uniform` teal for U, `--context` grey for A1–A3. Bracket labels "A1 mild adaptive" etc. come from `regimes[].name` (v1 `s10.js:193`). |
| Year ticks | Data years 2016–2024 only |
| Annotations | **No other annotations** and **no connecting or trend line** (D18, I1 I13). |

**Controls** (one row above the chart):
- view pills "Timeline" / "Split by era" / "COVID era" (v1);
- the separate pill "Remove COVID captions" ↔ "Put COVID captions back" (v1 label swap; R5 prefers a fixed label, but v1 swaps, so keep v1) with `aria-pressed` and the `posthoc` badge beside it;
- the note under the chart (v1, verbatim): "Removing COVID captions was planned for the two COVID eras; for the other eras it was added afterwards (post hoc)."

**States** (v1 `applyStep`):
- 0: timeline;
- 1: the split lane emphasised (`em-gap`);
- 2: the COVID era emphasised;
- 3: COVID removed (`is-nocovid`).

**Primary motion: "COVID out".** At step 3, or when the toggle is pressed:
- the 378 dots translate down by `data-dy` (CSS `transform` transition, compositor; T2: >300 marks use CSS transitions), 0.6 s `power2.inOut`;
- **at the same time** the era marks cross-fade from `g.with` to `g.without` while translating (`translateY(oldY−newY)` → 0, 0.6 s): the P3 mark climbs from 0.47 to 1.19 pp;
- `without` rows with `post_hoc` get the dotted stroke (`.is-ph`) and their labels get the suffix "(post hoc)" in HTML, as in the v1 era table text;
- step 1 draws the era marks with DrawSVG (existing marks only, I1 I13), 0.6 s, before any COVID state.
- reduce: instant class swaps.

**Readout and keyboard.**
- The SVG wrapper is `tabindex=0 role=group` with the aria-label (v1) "Timeline of 378 contests. Use the left and right arrow keys to read each contest." and `aria-describedby="s10-readout"`.
- ←/→/Home/End move an `ink` focus ring (an extra `<circle>`; Safari, R5 G4).
- The readout `<p id="s10-readout">` holds the v1 template (`s10.js:285`). It is **not** live while arrowing (R5); it is live only for button-triggered state changes, with the v1 COVID announcement strings (`s10.js:233`).
- Pointer: nearest x within 12 px (v1).
- v1 decimals: share 1 dp, gap 2 dp, SE 2 dp.

**Below 1024.**
- The chart is a native horizontal scroller (`min-width: 720px`, `data-lenis-prevent`, `tabindex=0 role=region`) with the v1 hint "Swipe the chart sideways to see every year →" (`.js-only`).
- The COVID toggle scrolls the P3 band into view (v1).
- Steps stack, pills drive the state, and v1's `stepcap` clone sits under the pills.

**SSR default (the h2 claims "holds almost everywhere but shrinks"):**
- step 1 ("Split by era"), with all era marks with COVID;
- the share dots and the COVID layer;
- the COVID toggle off.

At hydration, if below the viewport in `full`, set step 0. The static sentence (v1 `s10.html:34`) is sr-only.

**B. `RegimeForest.svelte` (`client:near`; props about 2.5 KB: the 6 `overall`+`regime` rows plus `core_reference_pp`).**
- A dot-and-interval forest on one axis from −0.2 to 1.8 pp (v1). Ticks 0, 0.5, 1, 1.5.
- Rows, with v1 names: "All contests"; "Evenly voted (the 22 core contests plus one)" (W1 M9); "Even voting (U)"; "Mildly adaptive (A1)"; "Strongly adaptive (A2)"; "Floor and boosted top (A3)".
- Each row has the sub-label "N contests, positive in P" (v1).
- The null band (`null_band_pp`) is `--context` grey, with the v1 sub-line "Grey band: what no extra split would look like."
- Dots are violet; the U row's dot is violet too: colour follows the entity (topical), and regime identity is carried by the label.
- The core line is labelled "core season" (v1).
- Tooltip (NEW template): "{name}: {mean 2dp} pp, approximate 95% interval {lo}–{hi}, {n} contests".
- Note (v1): "Regime and era change together, so these rows describe; they do not explain."
- **Table:** a `TableView` "Table: the split under each voting regime" (NEW summary) with Regime / Contests / Positive / Split / Likely range / Null band.

**C. `FinalistInk.astro` (no island; R5: both states SSR'd, the toggle is CSS plus a 0.5 KB script).**
- Data: `ext_finalists.overall` and the `rows` entry with variant "Without COVID (covid captions become plain)" and split "all".
- Header (v1): "Who reaches the shortlist?". The sub-line (v1) is scoped to "{{a8_fin_contests}} contests numbered {{a10_fin_range}}" (W1_G3 I2).
- **Pills:**
  - "All news captions";
  - "Without COVID" + `posthoc` badge.
- **Dot unit chart:**
  - expected = 20 hollow violet rings, the last one clipped to 0.74 (fractional clip, v1);
  - observed = 5 filled violet dots, overlaid in the first slots;
  - the legend (v1): "expected by a random draw" / "picked by the editors".
- **Readouts** (v1, both SSR'd; the no-JS page shows **both**, the post-hoc one labelled):
  - "Editors shortlisted {{a8_fin_observed}} news captions where a random draw predicts {{a8_fin_expected}}.";
  - "Without COVID captions (post hoc): {{a8_fin_nocovid_observed}} where a random draw predicts {{a8_fin_nocovid_expected}}.";
  - the share note (v1, W1 M5): "News captions were 3.3% of all entries in those 213 contests (mean per contest) but 0.9% of finalists." It is computed at build time from `ext_finalists.overall` at v1 decimals (1 dp); the numbers come from data, not typed.
- **Motion:** on first view the rings draw (DrawSVG / dashoffset, 0.5 s, stagger 0.035 s, total < 0.8 s), then the filled dots fade in (opacity only, no `scale(1.18)` overshoot; OV-14). reduce: static.
- **Table:** 2 rows, Variant / Observed / Expected (NEW summary "Table: the shortlist").

### 4.3 Era table (v1)
- Era / Dates / Contests / News share / COVID share / Split (pp) / Without COVID.
- "(post hoc)" / "(planned)" per row from `post_hoc` (v1 `s10.js:323`).
- SSR'd at v1 decimals.

### 4.4 Facts used (24)
`a7_extreme_gap_pp`, `a10_core_years`, `a10_ext_years`, `a8_n_contests`, `a8_n_captions`, `a8_q1_mean_rho`, `a8_q1_null_q95`, `a8_q3_all_above`, `a8_q3_all`, `a8_q3_anchor`, `a1_ch3x_anchor`, `a8_q3_epoch_P3`, `a8_q5_P3_nocovid`, `a8_q4_canon`, `a8_fin_contests`, `a10_fin_range`, `a8_fin_observed`, `a8_fin_expected`, `a8_q2_top10_share_topical`, `a8_q2_top10_share_plain`, `a8_q4_checks_passed`, `a8_fin_nocovid_observed` (ph), `a8_fin_nocovid_expected` (ph), `a8_llm_recall`.

### 4.5 Striking
- A 90rem-wide band of 378 violet dots over eight years.
- The pale COVID layer swells in 2020; pressing "Remove COVID captions" lets the dots sink while the COVID-era split climbs back.
- Every state wears the extension ribbon and the post-hoc marks.
- The editors' shortlist is drawn as 20 empty rings with only 5 filled.

---

## 5. s11 · Verdicts (closing reveal)

**Tone and layout.**
- `Scene id="s11" chapter="verdicts"` is split into **two wrappers** (I2 M-8):
  - `div[data-tone="cinema"]`: h2, lede, board, final score, punchline;
  - a light `div`: limits, caveat, bridge.
- There is no `data-tone="light"`. The cinema part simply ends.

### 5.1 Copy, in order (story.md:284–333)

| # | Block | Treatment |
|---|---|---|
| 1 | h2 "Four verdicts for the contestant." (story.md:287) | Display, no split. Masked lines. |
| 2 | Lede (story.md:290) | Lead |
| 3 | "Flip all four" | v1 button (`.js-only`), above the board |
| 4 | Board | 4 cards (§5.2 A), with the card backs from story.md:294–304 verbatim |
| 5 | Final score | h3 + prose (story.md:307, v1 `s11.html:76`), then `ScoreRace` |
| 6 | Punchline (story.md:319) | Lead, `ink`, **not lit** (I1 I6: the lit treatment would risk recessive "in past contests") |
| 7 | — the cinema wrapper ends — | |
| 8 | Limits (story.md:322) | h3 "What this can't tell you" (v1), tile on `surface-2`, text `ink` |
| 9 | Caveat (story.md:328) | `ink` |
| 10 | Bridge (story.md:331) | Lead |

### 5.2 Interactions → components

**A. `VerdictBoard.svelte` (`client:near`).**

Props (about 4 KB). The card backs are **Astro-rendered children** (they contain Fact spans and must be byte-identical to story.md). The island receives only:

```ts
{ cards: {key:'short'|'original'|'wording'|'news'; dir:string; no:number; title:string; prompt:string}[4];
  votesSay: Record<key,string>;            // story.md:309–316 verbatim, facts pre-substituted at build (display strings)
  meters: Record<key,{lo,hi,v,base,baseLab,zero?:boolean}> }   // computed at build from fact values, as v1 METERS (s11.js:28)
```

**Grading map** (binding, W1_G3 B1/I1, I1 §6.4): `short = 'hurts'`, `original = 'hurts'`, `wording = 'none helps'`, `news = 'none'`. The test is `dir.split(' ').includes(p)`.

**Card layout.** A 2×2 grid at `--measure-wide`, one column below 768. Each card is a `surface-2` tile, radius 28. Two faces share one grid cell:
- **front:**
  - "Verdict N" (Small kicker, v1);
  - the title ("Keep it short" …);
  - the prompt ("Writing a long caption…" …);
  - "You said: {SAID[p] | 'no guess yet'}" (v1 `SAID`).
- **back:**
  - "Verdict N: {title}";
  - the story.md verdict text;
  - the key meter;
  - "*Caveat:* …" in `ink`;
  - the match line.

**Key meter** (v1 `METERS`, `s11.js:28–36`):
- a bullet bar in `ink` from the axis start to v;
- the baseline tick: **dashed `--c-coin`** for chance-type baselines ("half", "the Coin", "random draw"), solid `axis` for "no link" (v1: dashed = chance only);
- the baseline label from v1;
- the text line above the meter is v1's `.s11-key__txt` (Fact spans).
- The meters are built at build time; they are data, not JS.

**Match line** (reader guess only):
- ✓ or ✗ icon plus v1's text: "Your call matches. The votes say: …" / "You said it {SAID}. The votes say: …" / "You did not make a call here. The votes say: …".
- The icon sits **inside the "You said" line**, never next to the advice title. It grades only the reader's call, never the advice (D17, D18, I1 I12).
- There is no grid or table of ticks.

**Reveal (D17 closing moment): a wipe, not a flip.**
- "See the verdict" / "See your guess" (v1 labels; `aria-expanded`, `aria-controls` = back).
- The back wipes over the front with `clip-path: inset(0 100% 0 0)` → `inset(0 0 0 0)`, 0.4 s `power2.inOut` (T3 / I2 M-5). The front then gets `hidden`.
- Reverse: the back wipes out to the right, and the front loses `hidden` before the wipe.
- "Flip all four" ↔ "Back to your guesses" (v1) plays the four wipes with a 0.1 s stagger (total 0.7 s).
- **No 3D, no `rotateY`, no rotated text.**
- reduce: an instant face swap (≤150 ms fade).

**No-JS / SSR.**
- All 4 **backs** are visible with their meters.
- The front title and prompt stay visible as the card header.
- "You said" and the match line are `.js-only`. Without JS there is no reader state, so the verdict is shown plainly.
- The flip buttons are `.js-only`.

**JS init.** Fronts are shown and backs `hidden` (v1 `showBack(card,false)`), set from JS only.

**Focus.** Focus stays on the button (R5).

**Live region.** One board-level region (R5): on reveal it announces the match line of that card.

**B. Calls line** (v1 `#s11-calls`, static, refreshed from the store, not live):
- "Your four calls: k of c match the verdicts (n skipped)." or, with no calls, "Your four calls: none made yet. Answer the four questions and come back." The link text is v1's, linking to `#s02`.

**C. Final score: `ScoreRace.svelte` with `showCoins=false`, `context='s11'`** (the same component as s08; percent axis; Clopper–Pearson; Model with band; dashed Coin).
- You (v1 strings): "k of n (x%)" plus "likely range a–b%". When not played: "not played yet" plus the link "Play the game against the Model" (→ `#s08`) "to put yourself on the board."
- Note (v1): "You have not finished the game yet." when n < 7, then "A handful of pairs cannot tell you apart from the Coin; the Model was tested on thousands."
- **No count-up** (D17: s05 is the page's only count-up; this overrides T3's s11 row).

### 5.3 Reader-score store consumption (`src/state/reader.svelte.ts`)

| Read | Shape | Used for | Writer |
|---|---|---|---|
| `reader.predictions` | `{short?, original?, wording?, news?}: 'helps'\|'none'\|'hurts'` | "You said", match lines, calls line | s02 (form script) |
| `reader.game` | `boolean[]` (sparse, index = round) | the You lane: `answered = filter(b => b !== undefined).length`, `hits = filter(Boolean).length`, `cp95(hits, answered)` | s08 `GameVsModel` |
| `reader.duel` | `boolean[]` | **not used in s11** (the nav badge only) | s00 |

- s11 reads via `$derived` inside the islands. There is no subscription boilerplate; v1's `CW.onReader` becomes Svelte reactivity.
- s11 **never writes** the store.
- `localStorage` is not used (frame rule): memory only, as v1.
- The nav badge ("Your calls x/4 · Game x/7") reads the same store and is not live (R5 G3).

### 5.4 Motion
- Primary: the verdict wipe (D17 closing).
- The board and the score tile rise in.
- compact: the same wipe.
- reduce: instant.

### 5.5 Facts used (23)
`a2_uniform_pools`, `a2_longest_below_avg`, `a2_course_pools`, `a3_positive_minilm_uniform22`, `a3_rho_minilm_uniform22`, `a5_orig_r2`, `a6_acc_stylelm_orig`, `a6_chance`, `a6_game_vs_pairs` (ph), `a7_rating_above`, `a7_extreme_gap_above`, `a10_core_recall_floor`, `a10_ext_years`, `a8_q3_all_above`, `a8_fin_contests`, `a10_fin_range`, `a8_fin_observed`, `a8_fin_expected`, `a8_q2_top10_share_topical`, `a8_q2_top10_share_plain`, `a8_q4_checks_passed`, `a8_llm_recall`, `a10_shortest_below_uniform`.

Card 4 keeps the W2_G3 I1 fix (extension "no better with the crowd" 9.2% vs 10.0%, "all 5 planned checks (extension)") and the W1_G3 I2 fix (finalists: "the 213 contests numbered 615 to 831").

### 5.6 Striking
- **The last dark room.** Four tiles show the reader's own words, and each reveal wipes the verdict across them like a page being turned flat: no gimmick, no 3D.
- **The reader's game score** returns on the same percent axis as s08, still crossing the dashed coin line.

---

## 6. s12 · Methods, data, team

**Tone and layout.** `Scene id="s12" chapter="methods"`, light `surface`. `--measure-prose` for text; credits at `--measure-wide` in 3 columns (1 column below 768). No sticky.

### 6.1 Copy, in order (story.md:335–391; v1 `s12.html`)

| # | Block | Treatment |
|---|---|---|
| 1 | Kicker "Methods, data and team" (v1) | |
| 2 | h2 (story.md:338) | lead "How we did it, who did it," + rest "and where to check every number." in `ink-2` (no qualifier). Masked lines. |
| 3 | Lede (story.md:341) | Lead |
| 4 | Accordion "How each chapter was tested" (story.md:344–352) | `MethodsAccordion.astro`: 5 native `<details>`, with summary = chapter name plus a tag pill verbatim ("results.ipynb §0 Meet the data", …, "Extension notebook (zhiqian_ch3_extension.ipynb)"). Hairline rows, closed by default as v1. Tags are `data-nolint` (v1). |
| 5 | Credits (story.md:357, 360, 363, 366) | 3 tiles: **Data credits** (the text verbatim plus **exactly v1's two links and link texts**: "The NextML caption-contest dataset paper (arXiv)" → `https://arxiv.org/abs/2406.10522`; "Hessel et al., caption-contest annotations (ACL Anthology)" → `https://aclanthology.org/2023.acl-long.41/`); **Team** "Roger Baiges, Pablo, Nathan, Zhihao Chen, Zhiqian Zhou." plus **Code** "Code and full analysis: results.ipynb in the project repository." (no URL; I1 I14, D18); **AI disclosure**, verbatim: "LLMs assisted with debugging, presentation, and code refinement. The authors take responsibility for the final work." |
| 6 | Caveat (story.md:374) | `ink` |
| 7 | Glossary `<details>` "How to read the numbers" (story.md:383–391) | `<dl>` verbatim. The ρ glyph uses Inter greek (D7). No formulas (D18). |
| 8 | `<details id="s12-index">` "Every number on this page, with its source" | `FactsIndex.astro` (§6.2) |
| 9 | Bridge (story.md:377) + pill "Play the first game again ↑" (v1) → `#s00` | |

### 6.2 `FactsIndex.astro` (no island) + `FactPopover` (global, X1)
- **Exactly the 102 `fact_index.json` ids in v1 first-use order** (D2a, I1 I1).
- Columns as v1: Label / Value / Source / Where / Branch / Status / Used in.
- The value cell is a real `<button data-fact>` opening the same popover (W2 M6 keyboard path). The 15 facts with a `caveat` show it in the popover (I1 M10).
- The hint text is v1's (`s12.html:65`).
- The scroll wrapper is `data-lenis-prevent` and `tabindex=0 role=region`.
- **No-JS:** a plain table; every source is visible.
- Links to `#s12-index` open the `<details>` (T3 anchor handler).

### 6.3 Motion
- Rise-in only (T3).
- `<details>` open natively (no height animation; `reduce`-safe).

### 6.4 Facts used (13)
`a7_matched_topical_somewhat_funny`, `a7_matched_plain_somewhat_funny`, `a7_extreme_gap_pp`, `a2_uniform_pools`, `a2_uneven_pools`, `a2_course_pools`, `a5_n_features`, `a4_review_same_punchline`, `a4_review_families`, `a7_lexicon_topics`, `a8_n_contests`, `a8_q4_checks_passed`, `a8_lex_topics`. The index shows all 102.

### 6.5 Striking
- Restraint is the design: the provenance index is our differentiator (R3 #14).
- Style it as a well-set reference table: tabular figures, hairlines, a sticky header row inside its own scroller, and the post-hoc status as a dotted pill.

---

## 7. D18 and validation compliance check (s07–s12)

| Rule | Where it applies | Status in this plan |
|---|---|---|
| No new toggles in s07, no cut switch, no rating-points toggle | s07 | Only v1's tabs, cohort pills, guess, Group/Show, "!" duel |
| No chance-distribution chart, no "1 in X", no Wilson, no model scaled to n | s08 | Percent axis; CP ported; v1 coin players and tail sentence |
| No guess pins or gap shading for categorical guesses | s07, s09 | s07: row band + "Your guess"; s09: text only |
| No post-hoc badge on the coefficient plot | s07 | Badge only on the "!" duel |
| No s11 tick/cross grid grading the advice | s11 | The ✓/✗ sits in the reader's "You said" line only |
| No hand-written news labels, no "2016–2024 line" | s09, s10 | Topics from `top_topics`; eras and regimes from data; no connecting line |
| Magnify not drawn as stretched bars without CI | s09 | Ends on the v1 pp view with the CI (§3.2 B) |
| No repo or notebook links; references as v1 | s12 | Two v1 links only |
| No formulas | s12 | Glossary verbatim |
| Hero number tiles with new labels | all | None. s08 big numbers sit inside the verbatim h2. |
| Caveat-bearing method text stays in scene (I1 I5) | s09 | "How we measured this" stays in s09 |
| Qualifier salience (I1 I6, D1b) | s07–s10 | Rest in `ink`; s08 two lines equal; caveats `ink` |
| W1_G3 / W2_G3 fixes | s07–s12 | "goes with the rating" bridge; "barely above the coin"; s09 recompute badges, label gutter, phone step caption; s10 crowd 9.2% vs 10.0% + 5 checks, "22 core contests plus one", finalist share base, the 213 / 615–831 scope, COVID post hoc per era, placebo 0.34 pp "only partly"; s11 grading map, VOTES_SAY, CP "You" interval; s12 accordion |

---

## 8. New UI micro-copy introduced in s07–s12 (for `COPY_ADDITIONS.md`)

Everything else visible in these scenes is story.md text or a v1 string.

| # | Scene | String | Kind |
|---|---|---|---|
| 1 | s07, s09, s11, s12 | Nav eyebrows "The wording", "The world", "Verdicts", "Methods" on chapter openers | Nav label reuse (D3) |
| 2 | s07 | "Your guess" (row label on guessed coefficient rows) | Label (I1 I8 permits) |
| 3 | s07 | Coefficient tooltip: "{label}: {est} SD, approximate 95% interval {lo} to {hi}; {clear\|not clear} after the Holm correction" | Tooltip template |
| 4 | s07 | Table column header "Cohort" | Table label |
| 5 | s07, s08 | `<summary>` "Show the crowd's pick" (no-JS `<details>`) | No-JS (I1 accepted) |
| 6 | s08 | Scoreboard focus tooltip: "{who}: {x}%, likely range {a}–{b}%, n = {n}" | Tooltip template |
| 7 | s08 | sr-only table caption "Scoreboard: share of rounds won, with a likely range" | Table label (adapts v1 sub-line) |
| 8 | s10 | Forest tooltip: "{name}: {mean} pp, approximate 95% interval {lo}–{hi}, {n} contests" | Tooltip template |
| 9 | s10 | `<summary>` "Table: the split under each voting regime"; "Table: the shortlist" | Table labels |
| 10 | s09, s10 | `aria-label`s of the tile-row region and the timeline scroller: "The season, week by week" (v1 string) and "Timeline, scroll sideways" (NEW) | Aria |

Not new (v1 strings, listed for I1's convenience):
- s07: lab prompts, result sentences, the "within the noise" pill;
- s08: "Photo finish" / "Clearer gap", "simulated";
- s09: `GUESS`, `CAPS`, "Open every stamp";
- s10: view labels, readout template, "core season";
- s11: `SAID`, match lines, "Flip all four".

---

## 9. Flags for the coordinator and validators

- **F1 (I1).** s09 "How we measured this" moves from after the stamps (v1) to directly under the body, per I1 I5's own fix text. The words do not change. Confirm.
- **F2 (D9).** The s09 tile row stays a **native scroller inside the sticky stage**, not a separate sticky `translateX` horizontal-track scene. Reasons:
  - it saves about 2.5 sticky screens (§B);
  - it avoids changing scroll direction (R4 A9, NN/g);
  - it keeps v1's parity.

  If the coordinator wants the AGENTS track, add a 150svh `horizontalTrack` pre-scene; the budget still passes (about 33%).
- **F3 (task brief).** The s10 (d) caveat moves above the timeline (after "Does it survive the checks?"). The text is verbatim. This changes v1's position, so I1 should confirm the adjacency is still acceptable for the finalist clause, which now sits about one screen above the finalist tile.
- **F4.** The s10 COVID pill keeps v1's swapping label. R5 proposes a fixed label; v1 parity wins unless I3 objects.
- **F5.** The s07 R² sliver at full wide measure is a presentation choice (no new data). The minimum is 3 px, as v1.
- **F6.** The s11 ✓/✗ icons in the reader's line are v1's (`st-check`/`st-cross`). Keep them as inline SVG, 1.5px stroke, `aria-hidden`; the text says the result.
- **F7.** X1 was absent. If X1 renames components or defines `Scene`/`Headline` props differently, adapt the names; the behaviour stays.

---

# Task B · Whole-page rhythm (s00–s12)

## B1. Tone sequence, chapter openers and nav starts

The tones are D11's: `cinema` is section-level dark; light is `surface`; `alt` is `surface-2`. The s00–s06 tones are my proposal for X2 to confirm; s07–s12 are binding from this plan.

| # | Block | Tone | Nav chapter (D3; `data-chapter` wrapper) | Opener? | Hero / primary motion | Sticky? | Est. screens at 1440×900 |
|---|---|---|---|---|---|---|---|
| — | Header: h1 + dek, type only (D17) | cinema | **The contest starts** | Page opener | Masked h1 (LCP never hidden) | no | 0.9 |
| s00 | Duel | cinema (continues the header) | The contest | — | Vote bars fill | no | 1.5 |
| s01 | Reaper 636 | light (the zoom starts near full-bleed on light; the paper stays white) | The contest | — | **Page hero:** `zoomFrame` 636 | yes, 175svh | 2.3 (1.75 sticky) |
| s02 | Four questions | light | The contest | — | Lit paragraph | no | 1.3 |
| s03 | How the contest works + glossary aside | alt | The contest | — | Count-up on interaction (tallies) | no | 1.5 |
| s04 | Can you trust this data? | light | The contest | — | Scrolly, 3 steps | yes, ~240svh | 3.2 (2.4) |
| s05 | Keep it short | **opener band cinema** (~60svh), then light | **The idea starts** | yes | **Chapter hero:** 381 pools fall into place (the only count-up) | no | 2.6 |
| s06 | Be original | light; the image-fit aside as an alt tile | The idea | — | Scrolly, 4 states | yes, ~320svh | 4.2 (3.2) |
| s07 | Wording | **opener band cinema** (~70svh), then light | **The wording starts** | yes | **Chapter hero:** Flip regroup | no | 5.5 |
| s08 | Rematch | cinema (whole scene) | The wording | — | Race tracks | no | 2.7 |
| s09 | News | **opener cinema** (continues s08's dark run, chapter hairline + eyebrow), then light | **The world starts** | yes | **Chapter hero:** Magnify | yes, ~300svh | 7.0 (3.0) |
| s10 | Extension | alt (whole scene, ribbon) | The world | — | COVID out | yes, ~300svh | 6.3 (3.0) |
| s11a | Verdict board + final score + punchline | cinema | **Verdicts starts** | yes (the whole block is the chapter) | **Closing:** verdict wipe | no | 3.2 |
| s11b | Limits + caveat + bridge | light | Verdicts | — | Rise-in | no | 0.9 |
| s12 | Methods | light | **Methods starts** | — (quiet) | Rise-in | no | 3.0 |
| — | Footer | alt | Methods | — | — | no | 0.3 |

**Light/dark rhythm (reading top to bottom):**

```
DARK  header·s00 ──────────┐
light s01 s02              │ The contest
alt   s03                  │
light s04 ─────────────────┘
DARK  s05 opener ──────────┐ The idea
light s05 body, s06 ───────┘
DARK  s07 opener ──────────┐ The wording
light s07 body             │
DARK  s08 game ────────────┘
DARK  s09 opener ──────────┐ The world  (one continuous dark run with s08; the chapter hairline marks the turn)
light s09 body             │
alt   s10 extension ───────┘
DARK  s11 board ───────────┐ Verdicts
light s11 limits ──────────┘
light s12, alt footer ───── Methods
```

- **Cinema share:** about 10 of 46–47 screens, about 22%. The table's rows sum to 46.4 screens.
- No two cinema scenes sit back to back except s08 → s09-opener. That run is deliberate: the game ends, the lights stay down, and the next chapter's title rises.
- Every chapter opens on dark (header, s05, s07, s09, s11). Methods opens light, because it is an appendix.
- **The extension is the only `alt` scene.** Its tone change marks "different rules", alongside the ribbon.

**Chapter wrappers (for the nav).**
- `<div data-chapter="contest|idea|wording|world|verdicts|methods">` wraps the scenes listed.
- Each wrapper has one ScrollTrigger `onToggle` that sets `aria-current` on the nav item (R4 A7).
- The nav anchors are `#s00`, `#s05`, `#s07`, `#s09`, `#s11` and `#s12`.
- The nav is sticky only at ≥900 (D9a). Below 900 it is in-flow, with "Menu" (R1).

## B2. Page length and sticky share

**Estimate (1440×900, AGENTS section padding `clamp(6rem,12vw,12rem)`): about 47 screens.**
- That is about 42,000 px.
- v1 was about 34 screens at 1240 (W3_G3 M-7) and 30,915 px.
- The growth comes from Pablo's larger padding and type, the s08 no-JS round list (in `<details>`, so closed) and the wider s10.

**Sticky scenes at `full`:**

| Scene | svh |
|---|---|
| s01 | 175 |
| s04 | ≈240 |
| s06 | ≈320 |
| s09 | ≈300 |
| s10 | ≈300 |
| **Total** | **≈1,335 svh ≈ 13.4 screens** |

- **Sticky share ≈ 13.4 / 47 ≈ 28%**, inside AGENTS' ≤40%.
- Margins:
  - if the page comes out shorter, as low as 34 screens, the share is 39%, still passing;
  - with F2's optional s09 track, about 15.9 / 49.5 ≈ 32%.
- **The binding probe** stays T3's `sum([data-sticky-scene].offsetHeight) / scrollHeight ≤ 0.40` at 1440×900.
- **Below 1024** nothing is sticky (0%).
- **Phone estimate (390×844):** about 60–65 screens. v1 had 38,336 px at 360, about 52 screens; v2 adds the stacked stages and larger type. This is acceptable, because nothing is sticky and every state is pill-driven.

**Where to cut if the probe fails** (in order):
1. s06 steps 80→65svh;
2. s09 and s10 steps 75→60svh;
3. s01 175→150svh.

Never cut a state.

## B3. Hero-moment ledger (D17, one per chapter)

| Chapter | Hero | Count-ups |
|---|---|---|
| The contest | s01 zoomFrame (page hero) | — |
| The idea | s05 "381 pools fall into place" | **the page's only count-up** |
| The wording | s07 Flip regroup | none (s08 race tracks are its game, not a second hero) |
| The world | s09 Magnify | none (s10 "COVID out" is a state change) |
| Verdicts | s11 verdict wipe (closing) | none (T3's s11 count-up dropped) |
| Methods | none | — |

The ScoreRace scoreboard in s08 and s11 deliberately looks the same in both scenes: the s11 one is the callback, not a new moment.
