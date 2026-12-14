# X1 · v2 visual system and shared components (binding spec for B1–B5)

Agent X1 (Phase 2, redesign), 14 Dec 2026.

**Deliverables**

| File | What it is |
|---|---|
| `v2/plan/X1_system.md` | This spec |
| `v2/plan/X1_global.css` | The final `website/src/styles/global.css`. B1 copies it verbatim. |
| `v2/sandbox/X1/` | Reference implementation of every shared component below, built with Astro 7.5, Svelte 5 and real export data. It builds, relativizes, passes `lint-digits` and passes `check.sh` (0 errors at `390:light`, `1440:light` and `1440:dark`). **B1 copies `src/components`, `src/charts` (minus `Ref*.svelte`), `src/state`, `src/utils`, `src/scripts`, `src/layouts` from there.** |
| `v2/sandbox/X1/shots/` | Screenshots of the reference page (look at `w1440_light_03`, `_04`, `w1440_dark_03`, `_08`, `_09`, `w390_light_00`, `_02`) |

**Read before this:** `BRIEF_v2.md`, `DECISIONS.md` (incl. G1), AGENTS §7–§10, `plan/R1 R4 R5 T1 T2 T3 T4`, `validation/I3_G1.md` I-1…I-6, V1 `design.md`, V1 `site/src/base.{html,css,js}`, `plan/X2_scenes_s00_s06.md`, `plan/X3_scenes_s07_s12.md`. The `dataviz` skill was read before the chart primitives (§5).

**Precedence.** BRIEF > DECISIONS > this file > AGENTS. Scene content, copy and per-scene choices belong to X2/X3. Shared names, markup, tokens and component behaviour belong to this file.

---

## 0. For X2 / X3: shared decisions (read first)

X2 and X3 wrote their files before this one existed. Both said "X1 wins on names". Here are the final names and the decisions on their flags.

### 0.1 Name map

| X2 / X3 / T1 / R1 name | **Final name** (path under `website/src/`) |
|---|---|
| `Scene.astro`, section wrapper | `components/Section.astro` |
| `Headline.astro {kicker, lead, rest, restInk}` | `components/SplitHeadline.astro {id, text, size, rest}`. The kicker is a `Section` prop. |
| `Cartoon.astro`, `PaperCard.astro` | `components/CartoonCard.astro` (Astro), `charts/CartoonCard.svelte` (island twin) |
| `Fact.astro` / `Fact.svelte` / `FactSpan` | `components/Fact.astro`, `charts/FactSpan.svelte` |
| `CaptionQuote` | `components/CaptionQuote.astro`, `charts/CaptionQuote.svelte` |
| `Caveat.astro`, `Bridge.astro` | same names |
| Lead and body | `components/Lead.astro`, `components/Prose.astro` (both through `StoryText.astro`) |
| `TableView` | the `table` slot of `components/Figure.astro`, or `components/TableView.astro` when there is no figure |
| `SourcesList.astro`, `Sources.astro` | `components/Sources.astro` |
| `Badge.astro {kind}` | `components/Badge.astro {kind: posthoc \| recompute \| fragile \| illustration \| extension}` |
| `LiveRegion` | markup `<p class="sr-only" aria-live="polite" aria-atomic="true">` + `utils/announce.ts announce(el, text)` |
| `Pills.svelte` | `charts/Segmented.svelte` |
| `Tooltip.svelte`, `Axis.svelte` | same names (+ `Plot`, `Gridlines`, `IntervalDot`, `DotStrip`, `LineSeries`, `Columns`, `BarRow`, `VoteBar`, `Annotation`) |
| `format(x, dp, {sign, unit})` | `utils/format.ts num(x, dp, {sign, unit})` (port of `CW.num`) |
| `readExport(name)` (X2) | `utils/exports.ts readExport(name)` (frontmatter only) |
| `loadData(name)` | `utils/data.ts loadData(name)` (inline JSON first, then fetch; D15a) |
| `countUp` (T3) | `scripts/countup.ts playCountUp(host)`. It is **only** for s05 (D17). It is called after "Lock in my guess" / "Skip", not on scroll. |
| store | `state/reader.svelte.ts`, `state/story.svelte.ts` (T2 field names) |

Scene islands keep the names X2/X3 gave them (`CaptionDuel`, `HeroHistogram`, `LengthStrip`, `FamilyLab`, `ScoreRace`, …).

### 0.2 Headline splits (D1, D1b): the marker and the per-scene table

A builder writes **the story.md headline verbatim, with one split marker ` || `** (space, two pipes, space) where the large part ends:

```astro
<SplitHeadline id="s05-title" rest="full"
  text="Long captions rate lower: || the longest tenth sits below its drawing's average in {{a2_longest_below_avg}} of {{a2_course_pools}} pools." />
```

- Removing ` || ` must give the story.md line exactly. B1's story lint checks this; the marker never appears in the DOM.
- `rest="soft"` (the default) renders the rest in `ink-2`, per D1. Use it only when the rest is framing or elaboration.
- `rest="full"` renders the rest in `ink`. It is **required** whenever the rest holds a qualifier, a baseline, a hedge, a scope, "(post hoc)" or "(extension)" (D1b, I1 I6).
- Facts inside a soft rest stay `ink` (CSS `.h-rest[data-rest=soft] .fact`), as X2 asked for s05.
- `size="title"` sets the lead at Title scale and the rest at Lead scale. Use it for headlines over 14 words.

| Scene | Split (lead ‖ rest) | `size` | `rest` | Owner, note |
|---|---|---|---|---|
| s00 | "Before we explain anything:" ‖ "which caption did the crowd prefer?" | display | soft | X2 |
| s01 | "One drawing, {{a2_c636_captions}} punchlines," ‖ "and a very tough crowd." | display | soft | X2. **The reference build uses no split; X2's split is fine.** |
| s02 | "Contestants hear four pieces of advice." ‖ "We tested each one." | display | soft | X2 |
| s03 | no split | **title** | — | X2 keeps it at Display. **X1: 11 words of Display at 5rem fill 4–5 lines at 1440, so use `size="title"`.** X2 decides. |
| s04 | "In most contests the voting software plays favourites," ‖ "so the main tests use the {{a2_uniform_pools}} contests where exposure was about even." | **title** | **full** | X2 (the qualifier "about even") |
| s05 | "Long captions rate lower:" ‖ "the longest tenth sits below its drawing's average in … pools." | display | **full** | X2 wrote soft + ink facts. **X1: full.** The rest narrows "long captions" to "the longest tenth" in "371 of 381": that is the scope, so D1b applies. |
| s06 | "Not exactly: familiar ideas rate higher," ‖ "and isolated captions rate lowest." | display | soft | X2 |
| s07 | "Same joke, different words:" ‖ "wording goes with only hair-thin rating differences." | display | full | X3 |
| s08 | "A model picks … {{a6_acc_stylelm_orig}} of the time." ‖ "A coin gets {{a6_chance}}." | display | full | X3, D1b |
| s09 | "News jokes do not score higher," ‖ "but they split the crowd." | display | full | X3 |
| s10 | "Across {{a10_ext_years}} the split holds almost everywhere but shrinks," ‖ "and editors shortlist news jokes less often than chance." | **title** | full | X3 |
| s11 | no split | display | — | X3 |
| s12 | "How we did it, who did it," ‖ "and where to check every number." | display | soft | X3 |

The page `<h1>` is not a SplitHeadline. It is `<h1 class="hero-title">What makes a caption win?</h1>`.

### 0.3 Decisions on X2/X3 flags

1. **Digit lint and export-derived numbers (X2 §9.1).** Adopted with two attributes:
   - **`data-datum`** marks a number that comes from export JSON or is computed from it at v1's decimals: vote counts, means, tick labels, drawing credits, "Contest 641" tile labels, tooltip values.
   - **`data-nolint`** marks structural UI digits that are not data: "Verdict 1", "Sources for this section (6)", the nav badge totals (v1 did the same).

   B1 adds `'data-datum' in a` to the skip test in `lint-digits.mjs` (one line; done in `sandbox/X1/scripts/lint-digits.mjs:52`). Typed digits stay forbidden everywhere else. Facts still go through `<Fact>`.
2. **`readExport(name)`** exists in `utils/exports.ts` (X2 §0.1).
3. **TF-IDF density classes (X2 §0.4).** Added as tokens `--tfidf-q1…q5` (`light-dark()` pairs) with Tailwind `fill-tfidf-q1…5`. They were validated on `surface` only, so **s06 is never `alt`**.
4. **Tone blocks (X3 §5, s11).**
   - `Section` puts `data-tone` on its blocks (head, body), not on `<section>`.
   - The new `tail` slot follows the viewer. So s11 is `<Section tone="cinema">` with limits, caveat and bridge in `slot="tail"`. No `data-tone="light"` is needed.
   - Openers (s05, s07, s09) are `opener` = a cinema head band with the chapter eyebrow, then a body in `tone`.
5. **Chapter wrappers (X3 B1).** No `<div data-chapter>` wrappers.
   - Each `<section>` carries `data-chapter`.
   - The nav marks the current chapter from the chapter's first scene (v1's 30%-line rule, `scripts/nav.ts`), so the DOM nesting stays flat.
   - This avoids ScrollTrigger and IO in the nav.
6. **I3 checklist #8 (X2 §9.2).** Under D17 the header is type only, so there is no `fetchpriority=high` image above the fold. 636 in s01 is `size="lg"`, `loading="lazy"`, unless s01's zoom-frame start state puts it in the first viewport at 1440×900 (it does not: the header is ≈92svh). **I3 rewords item 8: "no eager image except one in the first viewport".**
7. **Lit paragraph.** It is opt-in only (`<Prose lit>`), at most one per chapter, never on s11's punchline (X3, I1 I6). The default body is `ink`, not `ink-2`. AGENTS' emphasis mode is therefore an opt-in, not the default: R1 §0.2 is narrowed by I1 I6.
8. **Count-up.** `playCountUp` is the page's only count-up (s05). It is not wired to scroll. X3's s11 race has no count-up (X3 B3).

### 0.4 Default tone per block (from X3 B1, which X2 should confirm for s00–s06)

| Block | Tone |
|---|---|
| Header, s00 | cinema |
| s01, s02, s04 | default |
| s03 | alt (s06 may not be alt, see 0.3.3) |
| s05, s07, s09 | `opener` + default body |
| s08 | cinema |
| s10 | alt |
| s11 | cinema, with a default tail |
| s12 | default |
| Footer | alt |

---

## 1. File inventory (what B1 creates; reference code in `sandbox/X1/src/`)

```
src/
├─ styles/global.css            = plan/X1_global.css
├─ layouts/Base.astro           head order, boot watchdog, nav, main, footer, popover, inline facts, module bootstrap
├─ components/                  server-only Astro
│   Section · SplitHeadline · StoryText · Lead · Prose · Caveat · Bridge · Fact · Stat · CaptionQuote
│   CartoonCard · Figure · TableView · StickyScene · Step · Sources · DetailsReveal · Badge · Verdict
│   LocalNav · FactsIndex
├─ charts/                      Svelte 5 islands and primitives (runes only)
│   Plot · Axis · Gridlines · IntervalDot · DotStrip · LineSeries · Columns · BarRow · VoteBar
│   Annotation · Tooltip · Segmented · FactSpan · CaptionQuote · CartoonCard · ReaderBadge
│   scales.ts (pct, tickList) · layout.ts (beeswarm, rng)
├─ state/reader.svelte.ts · story.svelte.ts
├─ scripts/provenance.ts · nav.ts · countup.ts
├─ motion/                      T3 code (I3 build copy) + X1 patches: client-near margin fix (I3 I-3),
│                               litParagraph via tokenColor, maskedLines skips .fact
└─ utils/ facts.ts · cartoons.ts · chapters.ts · color.ts · format.ts · data.ts · exports.ts · announce.ts
```

The `Ref*.svelte` files and `pages/index.astro` in the sandbox are the reference page only. Do not copy them.

---

## 2. `global.css` (= `X1_global.css`): what it contains

**Structure**, in order:
1. `@import "tailwindcss"`.
2. Three `@font-face` rules (D7): Inter latin opsz, Inter greek opsz (unicode-range, so it loads only for ρ), Newsreader latin opsz italic.
3. `:root` raw tokens: T4's colours as `light-dark()`, plus
   - **type** `--fs-hero/display/title/lead/body/small/chart` (13px), `--fs-cq-lg/md/sm`, `--ff-sans/serif`;
   - **layout** `--nav-h: 56px` (bar height), `--nav-offset` (0 → `--nav-h` from 900px; I3 I-1.2), `--measure: 42rem`, `--wide: 68rem`, `--media: 90rem`, `--space-section`, `--space-block`, `--gutter`, `--gap`, `--target: 44px`, `--hit: 24px`, `--r-tile: 28px`, `--r-card: 12px`, `--r-pop: 20px`, `--gap-mark: 2px`;
   - **motion** `--dur-*`, `--ease-*`;
   - **roles** `--c-*` (D10, plus `--c-null`), `--vote-1..3`, `--tfidf-q1..5`.

   The `@supports not light-dark()` fallback comes next.
4. `@theme { --color-*: initial; --font-*: initial }`, then `@theme inline` mapping every role to a utility: `bg-you`, `fill-tfidf`, `stroke-model`, `text-ink-2`, `text-display`, `max-w-measure`, `py-section`, `rounded-tile` and so on.
   - Theme keys point at the raw `--fs-*` / `--ff-*` variables, so plain CSS never depends on Tailwind emitting a theme variable.
5. `@layer base`:
   - `html` font, opsz, `scroll-padding-top: calc(var(--nav-offset) + 1rem)`;
   - `body` with `overflow-x: clip`;
   - text-wrap, link style, `em` set as weight (no Inter italic ships);
   - inputs at 16px or more, `tabular-nums` in tables;
   - the **focus ring** (`2px var(--link)`, offset 2px, `Highlight` under forced colours);
   - `svg text` at 13px or more;
   - a reduced-motion transition kill.
6. `@layer components`: all shared classes (§3–§5).
7. **Unlayered** motion and sticky contract (T3 §3 + I3 I-1), which beats components:
   - nav sticky only ≥900;
   - `.scene--tall`, `.stage--sticky` and the scrolly grid only at ≥1024 with motion allowed and outside `data-frame=autosized`;
   - inactive steps go `ink-2` (colour, never opacity);
   - `.is-track`, `.track-viewport` (snap, `scroll-margin-inline: 1rem`);
   - the progress line via `animation-timeline: scroll()`;
   - `.no-js .js-only` / `.js .nojs-only`;
   - print.

**The five I3 I-1 edits are all in:**
- `.local-nav` is `position: relative`, sticky only in `@media (min-width: 900px)`;
- `--nav-offset` is separate from `--nav-h`;
- the greek face;
- 13px chart text;
- the `no-js`/`js` rules, T3's sticky contract (using `--nav-offset`) and `overflow-wrap: anywhere` on `.cq`.

**Rules for builders**
- Components use roles (`--c-you`, `bg-tfidf`, `fill-model`), never `--series-N` and never hex. The only hex outside `:root` is `::selection`'s fixed ink.
- Tailwind class names must be literal. Use lookup objects; the primitives show how (`FILL = {you:'fill-you', …}`).
- Never write `data-theme` anywhere. Never register colour tokens with `@property`. Never write the characters star-slash inside a CSS comment (T4 trap).
- Scene CSS goes in scoped `<style>` in the scene file. If two scenes need the same class, it moves here (ask B1).

---

## 3. Layout primitives (Astro, server-only)

All of them are in `sandbox/X1/src/components/`. Props are TypeScript `interface Props`.

### 3.1 `Base.astro` `{title, search}` (layout)

The head order is binding:

```html
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<title>What makes a caption win?</title>
<meta name="claude:search" content="…">          <!-- directly after </title>; package-artifact.mjs checks it -->
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<script is:inline>…D15a watchdog, verbatim from I3_G1 I-2…</script>
<link rel="preload" href={interLatin} as="font" type="font/woff2" crossorigin>   <!-- ?url import of the same file -->
</head>
```

**`<body>` content:**
- two skip links: `#main` "Skip to content" (NEW, R5) and `#s00` "Skip to the first game" (v1);
- `<LocalNav/>`;
- `<main id="main"><slot/></main>`;
- `<footer class="site-footer" data-tone="alt">` with v1's footer text;
- `<div id="cw-pop" class="cw-pop" role="dialog" aria-modal="false" aria-labelledby="cw-pop-title" hidden>`;
- `<script type="application/json" id="cw-facts">` holding `popoverFacts()`: `{display, value, unit, post_hoc}` for the 102 used ids, with `<` escaped (I3 M-7);
- one module `<script>`, whose first statements are `document.documentElement.dataset.boot='1'; …classList.replace('no-js','js')` (D15a). It then runs:
  - `attachHotReload()`, `initProvenance()`, `initNav()`;
  - `setupMotion()`, `revealBatch(document.body)`;
  - `maskedLines` on `[data-split]`, `litParagraph` on `[data-lit]`.

**Also:**
- No favicon and no `<link rel=icon>` (I3 M-6).
- `claude:search` text: reuse v1's first two sentences. **Drop v1's third sentence ("Blue-pencil look: …")**, because it describes a look v2 no longer has. That is the only meta change; it is not visible copy.

### 3.2 `LocalNav.astro` (no props)

**Layout:**
- `<nav class="local-nav" data-nav id="cw-nav" aria-label="Chapters">`, 56px tall;
- background `color-mix(var(--surface) 72%, transparent)` with `backdrop-filter: saturate(180%) blur(20px)`;
- a hairline `--grid` bottom edge, and a 2px `--ink` progress line at the bottom.

**Row, left to right:**
1. The title link "What makes a caption win?" → `#top`. 15px, weight 600, shown from 600px.
2. ≥1100px: `<ol class="nav__chapters">` with six links (D3, `utils/chapters.ts`) → `#s00 #s05 #s07 #s09 #s11 #s12`. 14px `ink-2`; the current one is `ink` 600 with `aria-current="true"`; 44px targets.
3. <1100px: `<details class="nav__menu">`.
   - Its summary is "{current chapter} · Menu", where the current chapter starts as "Chapters" (NEW).
   - The panel is a 20px-radius surface list: the six chapters, plus the 13 v1 scene labels as a second level ("Duel … Sources", v1 `base.html`).
   - It closes on link click or Esc.
4. `<ReaderBadge client:load>`: the v1 text, verbatim, "Duel –/4, Game –/7" (totals = facts `a6_game_hook_pairs` and `a6_game_vs_pairs`), with the sr-only prefix "Your score so far: ". A 13px/600 pill on `surface-2`. **Not a live region.**

**Behaviour (`scripts/nav.ts`):**
- A rAF-throttled scroll listener uses v1's 30%-line rule for the current chapter.
- It sets `data-tone="cinema"` on the nav while a `[data-tone=cinema]` block is under its bottom edge (T4's fix for muddy grey over black).
- It provides a `--p` progress fallback where `animation-timeline` is unsupported. No IntersectionObserver is used.
- **Sticky ≥900px only** (v1 W3_G2 I15); below that it scrolls away with the page.

### 3.3 `Section.astro` `{id, chapter, tone?='default'|'alt'|'cinema', opener?, kicker?, width?='wide'|'media'}`

Slots: `head`, default, `tail`, `sources`.

```html
<section id="s05" class="scene" data-chapter="idea" aria-labelledby="s05-title">
  <header class="scene__head scene__head--band" data-tone="cinema">   <!-- opener; otherwise data-tone={tone} -->
    <div class="wrap"><p class="eyebrow">The idea</p><p class="kicker">Advice one: keep it short</p> …head slot… </div>
  </header>
  <div class="scene__body" data-tone="default"><div class="wrap"> …default slot… …sources… </div></div>
  <!-- if slot tail: <div class="scene__tail" data-tone="default"><div class="wrap">…tail… …sources…</div></div> -->
</section>
```

- **Head:** padding `var(--space-section)` on top and `var(--space-block)` below.
- **Opener band:** `min-height: min(70svh, 44rem)`, content bottom-aligned.
  - The eyebrow is the nav label: 14px/600 `ink-2`.
  - The kicker is the v1 string: 15px/600 `ink-2`, `margin-bottom: .9rem`.
- **Body:** children of `.wrap` are spaced `var(--space-block)` (2.5–4rem). A `.caveat` after a figure gets only 1.25rem, so it sits on its claim. Bottom padding is `var(--space-section)`.
- **Width:** `.wrap` is `--wide` (68rem) plus gutters. `width="media"` gives 90rem.

### 3.4 `SplitHeadline.astro` `{id, text, size?='display'|'title', rest?='soft'|'full', level?='h2'}`

- One `<h2 id class="headline headline--{size}" data-split-headline>`: `<span class="h-lead">` + `" "` + `<span class="h-rest" data-rest>`. Both spans are `display:block`.
- Screen readers hear one heading.
- `{{fact}}` placeholders render as `<Fact>`.
- **Sizes:**
  - Display lead: `--fs-display` (40→80px), weight 650, line-height 1.05, tracking −0.03em, max 16ch (20ch unsplit).
  - Its rest: `--fs-title` (28→40px), weight 600, max 30ch, `margin-top: .35em`.
  - Title size: lead `--fs-title` (max 30ch), rest `--fs-lead` (20→28px) weight 600 (max 44ch).
- **Motion:** the component sets `data-split` (→ `maskedLines`) only when `text` holds no `{{fact}}` (D9): s00, s02, s03, s06, s07, s09, s11, s12. Headlines with facts get `data-reveal` (rise-in) instead. **Never on the `h1`.**

### 3.5 Text components (`StoryText`, `Lead`, `Prose`, `Caveat`, `Bridge`)

**`StoryText.astro {text}`** renders one story.md string verbatim. It is the only way copy enters the page:
- `{{id}}` → `<Fact id>`;
- `"caption"` (straight double quotes) → `<q class="cq">caption</q>`. The straight quotes move into markup and CSS draws curly ones, so there are never two pairs (I1 M17, I2 M-9);
- `**phrase**` → `<strong>`. This is builder emphasis; a qualifier always goes inside the same `**…**` as its claim (I1 I6).

**The other components:**
- **`Lead.astro {text}`** → `<p class="lead">`: `--fs-lead`, weight 500, `ink`, max 42rem. The first ≤2 sentences of a body (R1 §0.2).
- **`Prose.astro {paras: string[], lit?}`** → `.prose` (42rem, paragraphs 1.1em apart), body 17→19px/1.55 in `ink`.
  - `lit` adds `.lit` + `data-lit`: `ink-2` text with `<strong>` in `ink`, lit by scroll. Opt-in, max one per chapter, never on a caveat or on s11.
- **`Caveat.astro {text}`** → `<p class="caveat">`: body size, **`ink`** (D1b), with "Caveat. " in weight 650 from CSS `::before` (v1 `base.css:109`, same rendered text). It goes directly under its claim and is never animated, hidden or tool-tipped.
- **`Bridge.astro {text}`** → `<p class="bridge">`: Lead size, `ink`, max 42rem, `margin-top: var(--space-block)`, with a 1px `--grid` rule 2rem above it. It replaces v1's girder divider.

### 3.6 `StickyScene.astro {id, sceneH?='240svh', stage?='right'|'left'}` + `Step.astro {index}`

```html
<div id="s04-scrolly" class="scrolly scene--tall" data-sticky-scene style="--scene-h:240svh">
  <div class="scrolly__stage stage--sticky"> …slot stage: controls row + Figure/island… </div>
  <div class="scrolly__steps"><div class="step" data-step="0"><div class="step__card">…verbatim v1 step…</div></div> …</div>
</div>
```

**At ≥1024px with motion allowed:**
- grid 5fr (steps) / 7fr (stage);
- the stage is sticky at `--nav-offset`, height `100svh − nav-offset`, centred;
- steps are `min-height: 80svh` (first step top-aligned, last step 60svh);
- inactive steps are `ink-2` (AA), and a `.caveat` inside a step stays `ink`.

**Below 1024px, under reduce, or without JS:** the stage stacks above the steps and the stage's pills drive the state (v1: every state is reachable by a button).

**Island hook:**
```ts
$effect(() => {
  const off = scrollySteps(root.closest('[data-sticky-scene]')!, (e) => { story.s04 = e.index; });
  requestRefresh();
  return off;
});
```
Pills write the same `story` field. SSR renders the h2 state (X2 §0.3).

### 3.7 `Figure.astro {id, title?, caption?, tableLabel?, tableMode?='details'|'sr'|'none'}`

Slots: `badges`, `controls`, default (plot), `caption`, `table`.

**Anatomy, top to bottom, `gap: .9rem`:**
1. **Head row:** `.fig__title` (17px/600 `ink`) + badges.
   - The title says what the figure shows, never the finding.
   - Use v1's own panel heading where one exists (e.g. s01 "How the {{a2_c636_captions}} captions rated: …", s08 "Scoreboard"). A new title goes to COPY_ADDITIONS, with no numbers.
2. **Controls:** one row of pills (`.controls`; `.js-only` if they need JS).
3. **Plot:** `.fig__plot`, `position: relative`, which reserves its height so hydration causes no layout shift.
4. **Caption:** `figcaption.fig__caption`, 14px `ink-2`, max 42rem. One line on selection or uncertainty; v1's note text where it exists. A caveat sentence inside a caption gets `.caveat-inline` (`ink`).
5. **Table view:** `<details class="table-view"><summary>Show the numbers as a table</summary>` (R5 G8, NEW) with a `.scroll` region (`data-lenis-prevent tabindex=0 role=region aria-label`). It holds a `<table class="data-table">` that covers **every state of every toggle**.
   - `tableMode="sr"` puts the table in `.sr-only` instead, for when visible text already carries the numbers (e.g. the s08 scoreboard).

### 3.8 `CartoonCard.astro {id, size?='lg'|'md'|'thumb', priority?, decorative?, credit?=true}`

Slot: `label`.

```html
<figure class="cartoon cartoon--md" data-cartoon="659">
  <div class="paper" data-zoom-card><img src srcset sizes width height alt loading decoding></div>
  <figcaption class="cartoon__cap">[label slot]<span class="paper-credit" data-datum>Contest 658 · drawing from the NextML caption-contest dataset</span></figcaption>
</figure>
```

- **Image:** WebP via `getImage` (D6). Every drawing is 480px; `lg` on 636/635 adds a 720w `srcset` with `sizes="(min-width: 800px) 720px, 100vw"`.
- **Alt:** `drawings.json` alt; `decorative` gives `alt=""` (only the s00 summary thumbs and the s09 tiles, R5 §2).
- **Credit:** `utils/cartoons.ts creditLine(id)` uses `official_contest`, with 774/783 falling back to their own numbers (D1a). A missing number throws, so the build fails.
  - `thumb` shows only "Contest N" as its label (R1 §0.3).
- **Paper:** `#FFF` in every tone and mode, `color-scheme: light`, a 1px `#C7C7CC` edge, radius 12px, padding 12–20px. **The card is never filtered or tinted. Its `<img>` is never clipped or scaled: zoomFrame works on `.paper` (`data-zoom-card`), never on the image** (R4 A2).
- **Credit text:** 14px/1.4 `ink-2` of the *section* (it sits outside the paper), 0.6rem below it.
- The label slot holds v1 figcaptions such as "The Reaper, drawing {{a10_hero_drawing}}" (14px/600 `ink`).
- **Islands:** call `cartoonProps(id, size, decorative)` in frontmatter and pass the object to `charts/CartoonCard.svelte` (never import images in `.svelte`, D6).
- **Build gotcha:** an eager `import.meta.glob` of `src/assets/cartoons/*.jpg` emits any JPEG that no `getImage` call processes. All 24 must be used, or the glob must be narrowed, so that `dist` has 0 JPEGs (I3 checklist #8). The reference page shows the effect.

### 3.9 `CaptionQuote.astro {text, size?='sm'|'md'|'lg'}` (twin `charts/CaptionQuote.svelte`)

`<q class="cq cq--md">{text}</q>`:
- Newsreader Variable italic 400 (lg 420), opsz auto, `quotes: "\201C" "\201D" "\2018" "\2019"`, `::before`/`::after` = `open-quote`/`close-quote`;
- `overflow-wrap: anywhere`;
- the colour is inherited (`ink`).

**Sizes:**
- **lg:** 24→36px/1.2, `display:block`, with a hanging open quote (`text-indent: -.42em`). The s01 "best caption" tile.
- **md:** 20px/1.3, block. Options, chips, families.
- **sm:** 17px, inline. Tables, chips, readouts.

**Rules:**
- `text` is the data string exactly, with no quote characters added.
- Inner curly quotes in the data (e.g. 636 top 2 "‘the guy in the overalls?’") stay as they are.
- As a button, the caption keeps its typeface (`.option` below).

### 3.10 `Sources.astro {ids}` = chapter notes

This is v1 `build.py:303-313`, verbatim: `<details class="sources" data-nolint><summary>Sources for this section (n)</summary>` with `<li><b>display</b>: label (source_file). [post hoc badge]</li>` and the link "Exact locations and branches: the index in Sources" → `#s12-index`.
- Style: 14px `ink-2`, display values in `ink`, a 1px `--grid` top rule, at the end of each scene.
- **This is how AGENTS' "footnotes" are realised.** There are no superscript markers, because the notes hold no text that v1 did not already show (I1 I5: caveats and method text never move here). That goes to OVERRIDES (§10).

### 3.11 `FactsIndex.astro` (s12) and `DetailsReveal.astro {summary?}`

- **FactsIndex:** v1's `facts_table`, verbatim. Rows `#f-<id>`; the display is a `<button class="fact">` (tab stop, 44px); the `.fl .fc .fs .fw .fb` spans are what the popover reads. Inside `<details id="s12-index" class="disclosure">`, with `data-lenis-prevent` on the scroller.
- **DetailsReveal:** `<details class="reveal nojs-only"><summary>Show the crowd's pick</summary>…</details>` (R5 G2, NEW, accepted by I1).
  - Content: v1's reveal line plus vote counts only. Never "winner".
  - Summary: 44px, 600 `ink`, with a CSS chevron. **Disclosure chevrons are CSS borders, not ▸ glyphs** (no ▸ in Inter, T4).

### 3.12 `Badge.astro {kind, years?}` and `Stat.astro {id, label, countUp?}`

**Badge:** 24px tall pill, 13px/600 **`ink`** text (D1b: labels that flag a caveat are not demoted), 1px `ink-2` border; `posthoc` uses a 1.5px dotted border.

| Kind | Text (v1, verbatim) |
|---|---|
| `posthoc` | "post hoc" |
| `recompute` | "website recomputation" |
| `fragile` | "weak, fragile" |
| `illustration` | "illustration · uneven-exposure contest" |
| `extension` | `.ribbon`: "Extension · {{a10_ext_years}} · different voting regimes" (I1 M6). A filled `ink` pill, `surface` text, 15px/600, min 32px tall, **never rotated**. |

**Stat:** a big number from a fact.
- `.stat__value` at Display size, 650, proportional figures, the fact underline at 2px. `.stat__label` 14px `ink-2`, max 26ch.
- **The label must be a verbatim story fragment** (D18: no new tile labels).
- `countUp` sets `data-countup` for s05's `playCountUp`.
- Use sparingly. Candidates: the s05 tally and the s08 scoreboard values. Do not use it for hero tiles.

### 3.13 `Verdict.astro {key, dir, no, noBack, title, prompt, verdict, keyLine, caveat}` (s11)

```html
<li class="verdict" data-key="short" data-dir="hurts">
  <div class="verdict__face verdict__front js-only" id="s11-f-short" hidden>  no · h3 title · prompt · "You said: <b data-you>no guess yet</b>" </div>
  <div class="verdict__face verdict__back" id="s11-b-short">  noBack · verdict text · .verdict__key (big **N of M** + rest) · "Caveat:" + text · .verdict__match </div>
  <button class="btn btn--ghost verdict__flip js-only" aria-expanded="true" aria-controls="s11-b-short" hidden>See your guess</button>
</li>
```

**Without JS:** the back shows (v1). **The JS (X3 island or script)** un-hides the front and the button, and sets `aria-expanded="false"`. On click it reveals the back:
- `clip-path: inset(0 100% 0 0)` → `inset(0)` on the back, 0.4s `power2.inOut`, the front fading out 0.2s;
- reduce: instant swap;
- **no 3D** (D17).

**Rules:**
- Hidden faces use `hidden`, not just `aria-hidden`.
- `data-dir` keeps v1's multi-answer grading ("none helps").
- **One** board-level live region for the "You said … matches" lines (R5), not one per card as in v1.

**Look:** `surface-2` tile (28px radius) on the cinema section. Faces are padded 24–36px with a 0.9rem gap. Contents:
- `no`: 14px/600 `ink-2`;
- title: Title scale;
- verdict text: body, with `strong` at 650;
- key line: above a hairline, its `strong` at Title scale 650, `display:block`;
- caveat: body `ink` with "Caveat:" at 650 (v1 text kept);
- you-line: 14px `ink-2` with `ink` value.

### 3.14 Controls: `.btn`, `.btn--ghost`, `.linkish`, `.pill`, `.seg` (`charts/Segmented.svelte`), `.option`

**Everything is ≥44px tall and wide (D12), uses 16px/500 Inter, and has a fully rounded pill radius.**

| Class | Look | Use |
|---|---|---|
| `.btn` | `ink` fill, `surface` text | primary: "Lock in my guess", "Next round", the hero CTA |
| `.btn--ghost` | transparent, 1px `--axis` | "Play again", "Flip all four", "See your guess" |
| `.linkish` | `--link` underlined text button | "Skip, just show me" |
| `.pill` | `surface`, 1px `--axis`; `aria-pressed=true` → `ink` fill | toggles |
| `.seg` | `surface-2` track, 4px padding, pills without borders | one-row segmented choice (state pills, cohort, measure) |

**`.option`** is a caption choice tile (duel, game, ballot):
- grid of an "A"/"B" tag (14px/600 `ink-2`) and the CaptionQuote md;
- `surface-2`, radius 20px, a 2px transparent border;
- hover: `--axis` border; `aria-pressed=true`: `--c-you` (teal) border;
- after the pick, `aria-disabled="true"`, not `disabled`, so focus stays (R5 G4).

**Disabled:** `surface-2` with `ink-2` text (4.66:1), never opacity.

**`Segmented.svelte {label, options, value (bindable), onchange}`:** `role="group"` + `aria-pressed` buttons. It is the one pattern site-wide (no ARIA tabs), and its labels are v1's.

---

## 4. Shared behaviour

### 4.1 `Fact` and the provenance popover (`scripts/provenance.ts`, a port of v1 `base.js:228-350`)

- **Prose:** `<span class="fact" data-fact="id" tabindex="-1">display</span>`. **It is not a tab stop** (v1 `design.md` §7, W3_G2 I8). The keyboard path is each scene's "Sources for this section" plus the s12 index `<button class="fact">`s, which open the same popover and move focus to `.pop-close` (W3_G3 M-2).
- **Look:** a dotted underline (1.5px, `ink-2`, 0.2em offset), `white-space: nowrap`, `cursor: help`. Hover or open shows a `--link` 14% wash with a `--link` underline.
- **Behaviour, unchanged from v1:**
  - click = pinned popover; keyboard activation (`detail===0`) focuses `.pop-close`;
  - a fine pointer gets a 220ms hover open and a close on leave;
  - Enter/Space on a programmatically focused span opens it;
  - Esc closes and returns focus;
  - an outside click closes it; scrolling closes an unpinned one;
  - at ≤600px it is a bottom sheet.
- **Rows** (I1 M10): big display, label, Value, Source, Where, Branch, Status (post hoc badge), "Used in" (scene links named with v1's labels), and the caveat. Label, caveat, source, locator and branch are **read from the s12 row** `#f-id`. The inline JSON has only `display/value/unit/post_hoc`.
- **Popover look:** `surface`, 1px `--axis`, radius 20, shadow `0 12px 40px rgb(0 0 0/.16)`, width ≤22rem.
  - Big value 28px/650; label 600; the `dl` at 14px in two columns (`dt` `ink-2`); the caveat in `ink`.
  - The close button is 44px with an SVG ×.
  - It is non-modal `role="dialog"` (OV: not a modal, AGENTS §7 clarification).
- **Islands** use `FactSpan.svelte {f:{id,display}}`: identical markup, served by the same delegated listener.

### 4.2 Reader score store (`state/reader.svelte.ts`)

```ts
export type Call = 'helps' | 'none' | 'hurts';
export type AdviceKey = 'short' | 'original' | 'wording' | 'news';
export const reader: { duel: (boolean|null)[]; predictions: Record<AdviceKey, Call|null>; game: (boolean|null)[] } = $state({…});
export function score(key: 'duel'|'game'): { hits: number; answered: number }   // reactive when read
export function setRound(key: 'duel'|'game', i: number, ok: boolean): void        // s00 duel[i], s08 game[i]
export function resetRounds(key: 'duel'|'game'): void                              // "Play the pairs again" / "Play again"
export function setPrediction(k: AdviceKey, v: Call | null): void                  // s02 radios (Astro <script>)
export function attachHotReload(): void                                            // claude.hot snapshot/restore; Base calls it once
```

- Memory only: no `localStorage` (it may throw in the frame).
- It is one `$state` object with mutated fields, and derived values are functions (T2 G1).
- **Writers:** s00 (`duel`), s02 (`predictions`), s08 (`game`). **Readers:** the nav badge, s08, s11.
- Store-dependent markup waits for `onMount` (T2 G4): `ReaderBadge.svelte` shows the pattern.
- `state/story.svelte.ts`: `story = $state({ s04, s06, s09, s10, s07Guess })`. X2 sets the SSR values to the h2 states.

### 4.3 Live regions

- One `<p class="sr-only" aria-live="polite" aria-atomic="true">` per island, present and empty in the SSR HTML.
- `announce(el, text)` clears the region, then sets the text 60 ms later.
- Only button-triggered results are announced. Scroll steps, the nav badge and hover readouts are never announced.

### 4.4 Tooltip (`charts/Tooltip.svelte {x, y, open, pinned}`, children snippet)

- **Placement:** inside `.plot__area` at `(x%, y%)`, offset 14px right; it flips left when x > 60%.
- **Look:** `surface`, 1px `--axis`, radius 14px, shadow `0 8px 28px rgb(0 0 0/.14)`, 13px text.
  - The value leads (`.tip__value`, 15px/650); the label follows (`.tip__label`, `ink-2`).
  - Use line keys (`.sw--line`), not boxes.
  - Always show units and n.
- **Behaviour:** it opens on mouse hover **and** keyboard focus; a tap pins it; Esc or a tap elsewhere closes it.
- **It never gates a value:** the table view holds every value.
- Text goes through Svelte text nodes only (no `{@html}`).
- Values are `data-datum`.

### 4.5 Direct labels instead of legends

AGENTS §9 asks for direct labels for ≤4 series; dataviz asks that identity never rests on colour alone.

- **`Annotation.svelte {x, y, anchor, muted}`:** an HTML label (`.dl`, 13px `ink` with a 3px surface halo) at a % position next to its mark. Use it for "Reaper", "You", "The Model", "The Coin", "median", "Your guess".
- **Lane names** are `yTicks` labels in the Plot gutter (see the s08 reference).
- **Where marks cannot be labelled** (dense dots), the figure head carries a key row `<ul class="key">` of swatch + word (`.sw`, `.sw--dot`, `--ring` Reaper, `--line`, `--dash` coin, `--dotted` post hoc, `--hollow`). It is not a boxed legend.
- **Text never wears a series colour** (T4, G3 I-5): the swatch carries the hue and the word stays `ink`.
- **Label rules:**
  - Label selectively: the focal mark, extremes, reference lines. Never a number on every point.
  - Annotation text is a verbatim story fragment, a fact, or v1 data/label text. **Never a typed number** (I3 M-13).

---

## 5. Chart primitives (Svelte 5 runes; `src/charts/`)

### 5.1 The geometry contract (it fixes I3 I-5 by construction)

- **Plot SVGs carry no `viewBox`.** The plot area has a fixed CSS height (`--plot-h`, px) and 100% width.
  - x and y map to **percent** of the area (`scales.ts pct(domain, {flip, nice})` → [0,100], rounded to 2dp).
  - Marks use `cx="53.8%" cy="40%"`; lines use `x1="…%"`.
  - The SSR markup is therefore exact at every width with no measuring, and nothing scales text.
- **Paths** (`LineSeries`) live in an inner `<svg viewBox="0 0 100 100" preserveAspectRatio="none">` with `vector-effect: non-scaling-stroke`.
- **Beeswarm offsets** are px via CSS `transform: translateY(dy px)` on the circle (SVG attributes do not take `calc()`).
- **All text is HTML:**
  - ticks via `Axis` (`.tick`, 13px `ink-2`, tabular, `data-datum`);
  - labels via `Annotation`, tooltips via `Tooltip`.
  - `svg text` is allowed only for nothing; the 13px base rule is a safety net.
  - `svgtext_probe.js` therefore passes trivially, and the digit lint sees every label.
- **Bars and columns are HTML** (`Columns`, `BarRow`, `VoteBar`): % widths and heights, 4px rounded data end, square at the baseline, 2px surface gaps (artifact guide plus dataviz).

### 5.2 Components

| Component | Props | Renders, and the rules |
|---|---|---|
| `Plot` | `height=240, yGutter=0, label, xTicks[], yTicks[], grid='y'\|'x'\|'both'\|'none', baseline='bottom'\|'left'\|'none', marks (snippet), overlay? (snippet), xTitle?` | A grid of [y gutter \| area] / [· \| x ticks]. The area holds one `<svg class="plot__svg" role="img" aria-label={label}>` (the v1 aria-label text) with `Gridlines` + marks, and one HTML `.plot__layer` for labels and tooltips. |
| `Axis` | `orient, ticks[{v,pos,label}], title?` | HTML ticks. x ticks are centred, with the first and last kept inside. 3–6 ticks. `tickList(scale, n, fmt)`, where `fmt` = `num()` at v1's dp. |
| `Gridlines` | `xTicks, yTicks, grid, baseline` | 1px solid `--grid` hairlines (never dashed); the baseline is 1px `--axis`. |
| `IntervalDot` | `x, lo?, hi?, y, tone, r=5, hollow, posthoc, focused` | A 2px whisker `lo→hi`, plus a dot (r≥4) with a 2px surface ring. `hollow` = surface fill with a 1.5px stroke (not significant / expected / null gap). `posthoc` = dotted whisker. `focused` draws the focus ring as a shape. `tone` is a role key (`you`, `model`, `topical`, `tfidf`, `minilm`, `uniform`, `context`, `ink`). |
| `DotStrip` | `points[{id,x,dy,tone,hollow?,ring?}], yc=50, r=4, label, selected (bindable), onselect, valuetext` | Precomputed positions (`layout.ts beeswarm(xs,{width:640,r,pad,maxDy})` at build time; 636 first, so it never moves). `ring` = the Reaper ring (2px `--c-mark`, r+4) plus an `Annotation` "Reaper". **One focusable hit `<rect role="slider">`** for the whole set: ←/→ in x order, PgUp/PgDn ±10, Home/End; `aria-valuetext` from `valuetext(i)`. The pointer takes the nearest point within 24px (no Delaunay, I3 M-4); a tap selects. |
| `LineSeries` | `pts[[x%,y%]], tone, dashed, posthoc, area` | A 2px line with round joins; `area` = a 10% wash. `dashed` is **only** for the coin. Never connect what v1 did not (I1: no s10 trend line). |
| `Columns` | `cols[{x0,x1,h,cls?}], max=24` | HTML histogram columns, ≤24px wide, `border-radius: 4px 4px 0 0`, 2px gaps; default `bg-context`. |
| `BarRow` | `label, pct, value?, tone='bg-context', posthoc` | A label / 12px track / one value at the end (one number per bar). |
| `VoteBar` | `n1, n2, n3, words=true` | A 100% stacked bar, 12px tall, `bg-vote-1/2/3` (teal ramp, D10), 2px gaps. A key row "not funny n · somewhat n · funny n" (words, never colour alone). `role="img"` with the counts in `aria-label` (v1 `s00.js:106`). |
| `Annotation` | `x, y, anchor, muted, children` | §4.5 |
| `Tooltip` | §4.4 | |
| `Segmented` | §3.14 | |

### 5.3 Colour roles in charts (D10)

**Use Tailwind role utilities with literal class names:** `fill-you stroke-you`, `fill-model`, `fill-tfidf`, `fill-topical`, `bg-covid`, `fill-context`, `bg-vote-1…3`, `fill-tfidf-q1…5`. In HTML/CSS use `var(--c-*)`.

| Role | Token | Mark |
|---|---|---|
| You, MiniLM, uniform / regime U | `--c-you`, `--c-minilm`, `--c-uniform` (teal) | **One teal role per view** (I1 M19) |
| Vote levels | `--vote-1/2/3` (teal ramp; reversed in dark so "funny" is always the most salient) | Always with words |
| TF-IDF | `--c-tfidf` amber; density classes `--tfidf-q1..5` | Nothing else is amber |
| Topical / news | `--c-topical` violet | |
| COVID | `--c-covid` pale violet | Always text-labelled |
| Plain, adaptive, null, context | `--context` grey | Table view required (<3:1) |
| Model | `--c-model` = `ink` | Plus the text label |
| Reaper / selection / winner | `--c-mark` = `ink` | 2px ring plus a text label |
| Coin | `--c-coin` = `ink-2` | `.coin-line`, 1.5px, dash 5/4: **the only dashed mark** |
| Post hoc | no hue | `.ph-stroke` (dotted 1.5/3) plus a "post hoc" badge |
| Diverging `--div-*` | reserved | v1 has no diverging encoding: do not use (I1 M18) |

**`tokenColor(scope, '--c-tfidf')`** (`utils/color.ts`) resolves a `light-dark()` token to `rgb()` in `scope`'s scheme. Use it only for GSAP colour tweens (`litParagraph` does), d3 interpolators or Canvas. Re-resolve on `onThemeChange(cb)` (the `data-theme` mutation and the OS-scheme media query).

### 5.4 Keyboard, focus and hit areas

- Composite charts (s05, s06, s09 tiles, s10) use `DotStrip`'s pattern: one tab stop, arrows inside, and a visible ring drawn as a shape (`.focus-ring`, 2px `--link`). Safari paints no `:focus-visible` on SVG children (W3_G2 I13).
- A `.plot__area:has(.hitlayer:focus-visible)` outline frames the whole plot.
- Hit areas are at least 24px (dataviz, AGENTS); buttons are 44px.
- The strip area has `touch-action: pan-y`: it never traps vertical scroll.
- Horizontal scrollers: `.track-viewport` + `data-lenis-prevent` + `tabindex=0 role=region aria-label`; tiles get `scroll-margin-inline: 1rem` (T3 §2).

---

## 6. Motion hooks per component (T3 `src/motion/`; variants `full` ≥1024 + motion, `compact` <1024 + motion, `reduce`)

| Component | Helper | full | compact | reduce | No JS |
|---|---|---|---|---|---|
| Page header `h1` | none | **never split or hidden** (it is the LCP) | same | same | static |
| `SplitHeadline` without `.fact` (`data-split`) | `maskedLines` | lines rise `yPercent 105`, 1s `expo.out`, stagger 0.08, one-shot revert | same | none | static |
| `SplitHeadline` with a `.fact` | `revealBatch` (`data-reveal` on the header wrap) | rise 32px, 0.9s | same | none | static |
| `Lead`, `Prose`, `Figure`, `.tile`, `CartoonCard` | `revealBatch` (`data-reveal`) | below the fold only: `autoAlpha 0, y 32` → 0.9s, stagger 0.08, `top 88%`, once | same | none | static |
| `Prose lit` | `litParagraph` | `strong` colour `tokenColor(--ink-2)`→`tokenColor(--ink)`, scrub 0.6 | scrub `true` | fully lit (CSS) | fully lit |
| `Caveat`, `Badge`, `.ribbon`, `Sources` | none | **never animated** | | | |
| `CartoonCard` (s01) | `zoomFrame(scene, card.querySelector('[data-zoom-card]'))` | `.paper` from a near-full-bleed scale + `clip-path inset(8% 0)` → scale 1, `inset(0 round 28px)`, scrub 0.6 over 175svh | static card | static | static |
| `StickyScene` + islands | `scrollySteps(sceneEl, onStep)` | ScrollTrigger at the 55% line sets `data-active` and `story.sNN`; the island tweens state (Svelte `Tween`, 450ms `cubicInOut`) | pills only | pills, `Tween` duration 0 (≤150ms fade allowed) | SSR state = the h2 |
| Chart marks on state change | Svelte `Tween`/`Tween.of` (`prefersReducedMotion.current ? 0 : 450`) | 0.4–0.5s `power2.inOut`; >300 marks use a CSS `transform` transition per circle | same | instant | final |
| `Columns`, `VoteBar` reveal | `scrubBuild` (s01 bars) / CSS `clip-path inset(0 100% 0 0)`→`inset(0)` 0.45s (vote bars after a pick) | scrub, or a one-shot | one-shot 1.2s | instant | final |
| `LineSeries` | `DrawSVG` 0→100% (s10 era marks) | scrub | once on enter, 1s | none | drawn |
| Family chips (s07) | `regroup(targets, mutate)` (Flip, 0.5s, stagger ≤0.06) | Flip | Flip | `mutate` only | grouped |
| `.option` pick | CSS: `border-color` 200ms | | | instant | `<details>` |
| "Photo finish" pill (s08) | GSAP: `scale .92→1` + opacity, 0.2s | | | instant | text |
| `Verdict` reveal | GSAP: back `clipPath inset(0 100% 0 0)`→`inset(0)` 0.4s `power2.inOut`, front `autoAlpha` 0 in 0.2s | same | same | instant swap | back shown |
| s05 tally (`Stat countUp`) | `playCountUp(host)` after Lock/Skip | 1.2s `power3.out` on an `aria-hidden` copy; the real span is `.sr-only` meanwhile | same | none | final |
| s09 tile row | native `.track-viewport` snap inside the stage (X3 F2) | native | native | native | native |
| Nav progress | CSS `animation-timeline: scroll(root)` | | | none (no line) | static |

**Rules:**
- Every helper builds inside `scene()` / `gsap.matchMedia`, and every island returns its cleanup from `$effect`.
- Call `requestRefresh()` after hydration or a toggle that changes height.
- Initial hidden states come only from JS, below the fold. **CSS hides nothing.**
- No rotation, skew, bounce, back or elastic easing anywhere. Never animate `opacity` below the AA colour of text.

---

## 7. Visual reference (so builders converge)

Measured on the reference build (`sandbox/X1/shots`), at 1440×900 unless noted. All sizes are tokens.

### 7.1 Page header (cinema, type only)

- **Block:** `data-tone="cinema"`, `#000` (in every viewer mode), `min-height: min(92svh, 60rem)`, content bottom-aligned, padding `clamp(6rem,14vw,10rem)` top and `clamp(4rem,8vw,7rem)` bottom.
- **`h1`:** `--fs-hero` (128px at 1440, 56px at 390), weight 700, lh 1.02, tracking −0.035em, `#F5F5F7`, max 14ch. That gives 2 lines at 1440 and 2 at 390.
- **Dek:** 1.5rem below, Lead scale (28px), weight 500, `ink-2` (`#A1A1A6`), max 34ch.
- **CTA:** 2.5rem below, `.btn` (`ink` fill, so `#F5F5F7` with black text on cinema), 44px, v1 text "Play: which caption did the crowd prefer?" plus a 16px inline SVG down-arrow (1.5px stroke; no ↓ glyph).
- **Nav:** at 1440 it is in cinema tone over the header: translucent black, white title, `ink-2` chapter links, the badge on `#161618`.

### 7.2 A light reading section (s01 in the reference)

- **Body:** `surface` `#FFF` (`#000` when the viewer is dark).
- **Head:** a 5/7 grid (≥900px). The left column holds `CartoonCard lg`: paper `#FFF`, 1px `#C7C7CC`, radius 12, padding 20, the drawing about 420px wide, label 14/600 `ink`, credit 14px `ink-2`. The right column holds the h2 Display (80px at 1440), then 2rem → Lead 28px `ink`, then 1.5rem → body 19px/1.55 `ink`.
- **Facts:** dotted underlines; the inline caption is Newsreader italic in curly quotes at the body size.
- **Lab row:** `--space-block` below, a 5/7 grid.
  - Left: a `.tile` (`#F5F5F7`, radius 28, padding 40) with the kicker "The best caption of all" (15/600 `ink-2`), `cq--lg` (36px), small text 14px and a `.btn`.
  - Right: the `Figure` (§7.4).
- **Close:** the caveat 1.25rem below the figure (body, `ink`, bold "Caveat."); then the bridge `--space-block` below a hairline, 28px/500; then Sources.
- **Measures:** prose never exceeds 42rem; the bridge and caveat are 42rem; wide blocks are 68rem.

### 7.3 A cinema section (s00 / s08)

- **Block:** `#000` with `ink` `#F5F5F7` and `ink-2` `#A1A1A6`; tiles are `#161618`, radius 28, padding 40.
- **Kicker:** 15/600 `ink-2`, 0.9rem above the h2.
- **Options:** `.option` tiles on `#161618` inside the tile, 20px radius, the CaptionQuote md 20px in `#F5F5F7`; the picked option has a 2px `#06ADB2` border.
- **VoteBar:** a 12px bar under the quote, with ramp colours `#018589` / `#40B1B5` / `#98D8DA` (dark order) and a 13px key row.
- **The paper card stays white** next to it, with its credit in `#A1A1A6` beneath.
- Caveat and bridge as in light, in `#F5F5F7`.
- **Below 768px:** the round tile stacks (card, then question, then options).

### 7.4 A chart figure

- **Title:** 17/600 `ink`, with badges inline after it (24px pills).
- **Controls:** one row of pills, 0.9rem below.
- **Plot:** fixed px height (e.g. 200 for a histogram, 168 for s08's three lanes, 120 for a 22-dot strip); 1px `--grid` gridlines; 1px `--axis` baseline; marks at r=5, with a 2px surface ring.
- **Ticks:** HTML, 13px `ink-2`, 0.45rem below the area.
- **Caption:** 14px `ink-2`, ≤42rem, 0.9rem below the ticks.
- **Table toggle:** "Show the numbers as a table", 14px/600 `--link` with a CSS chevron, 44px tall.
- **In cinema**, a figure sits inside a `#161618` tile.
- **Histogram (s01):** `bg-context` columns ≤24px with 2px gaps; the median as a 1.5px `ink` vertical rule plus the label "median {fact}"; the best caption as an `ink` dot on the baseline; ticks "not funny / somewhat / funny" at 1/2/3 on the fixed 1–3 axis (never rescaled for looks; "Zoom in" is v1's explicit toggle).
- **Lanes (s08):** names in a 96px HTML gutter; the Model as an `ink` dot with its CI whisker; the Coin as a dashed `ink-2` vertical line; "You" as a muted direct label until played.
- **Strip (s09):** violet dots with a 2px surface ring; the Reaper ring plus label; the zero rule at 1.5px `--axis`; the caption "Vertical position carries no data." (NEW).

### 7.5 Caption quote

- **lg:** Newsreader italic 36px/1.2 at 1440 (24px at 390), weight 420, tracking −0.01em, the opening “ hanging 0.42em into the margin, `ink`. The tile around it gives 40px of air.
- **md:** 20px/1.3 in option tiles.
- **sm:** inline at 17px.
- The quote marks are always curly and drawn by CSS, so the text node is the exact data string.
- A caption is never Inter, never centred under a drawing, and never set in a slip with a coloured rule (R1 drops v1's slip).

### 7.6 Verdict card (s11)

- **Board:** a 2×2 grid ≥768px (one column below), gap 1.5–2rem, on cinema `#000`.
- **Card:** `#161618`, radius 28, padding 36.
- **Back:** "Verdict 1: keep it short" 14/600 `#A1A1A6` → 0.9rem → verdict text, body 19px, lead clause in `strong` 650 → hairline `#2C2C2E` → the key number "371 of 381" at Title scale 650 with "pools, baseline: …" below in body → "Caveat:" 650 + text in `#F5F5F7` → the match line.
- **Front (JS):** the number, the Title-scale title "Keep it short", the prompt in body, and "You said: no guess yet" in 14px.
- **Reveal:** a left-to-right wipe, 0.4s.
- **Punchline below:** Lead scale `ink`, **not lit**.
- **Tail:** follows the viewer: the limits tile `surface-2`, then the caveat, then the bridge.

---

## 8. Lints and checks this system relies on (B1)

1. **`lint-digits.mjs`:** add `data-datum` to the skip test (one line). Keep `data-nolint` for structural digits only. Typed digits elsewhere fail.
2. **Story lint (new, B1):** for every `text=`/`paras=` string, strip ` || ` and `**`, then compare with story.md reader lines (placeholders kept). This is what makes "every v1 word" checkable (D1).
3. **`svgtext_probe.js`** passes by construction (no SVG text). Keep it in the runner anyway.
4. **Contrast:** every text token pair is from T4 §5. The new combinations:
   - badge `ink` on any surface (≥15:1);
   - `.btn` disabled `ink-2` on `surface-2` (4.66:1);
   - tooltip/popover `ink` on `surface` (≥16:1);
   - `.dl` `ink` with a surface halo.
5. **Sticky probe** and **no sticky at 390:** the CSS in §2 part 7.
6. **The reference build passes** `check.sh` at `390:light`, `1440:light` and `1440:dark` with 0 errors and 0 warnings. `relativize` and `lint-digits` are clean. `index.html` is 108 KB (21 KB gz).

---

## 9. New visible strings introduced by X1 (for `website/COPY_ADDITIONS.md`, D2)

| String | Where | Note |
|---|---|---|
| "Skip to content" | Base | R5 |
| "Chapters" | compact nav summary, before a chapter is current | nav micro-copy |
| "Menu" | compact nav summary | R1 |
| "The contest", "The idea", "The wording", "The world", "Verdicts", "Methods" | nav, and the opener eyebrows (s05/s07/s09) | D3 labels |
| "Show the numbers as a table" | Figure, TableView | R5 G8 |
| "Show the crowd's pick" | DetailsReveal | R5, accepted by I1 |
| "Close" (aria-label) | popover close button | v1 already had it |
| "Your score so far: " (sr-only) | badge | v1 |
| "Vertical position carries no data." | any beeswarm caption | dataviz rule; I1 to confirm (no claim) |
| "{chart title}: table" (aria-label) | Figure table region | derived |

Everything else in the components is v1 text: the badge kinds, the "Sources for this section" line, "Every number on this page", "Caveat.", "See your guess" and the footer.

## 10. Overrides introduced or confirmed by X1 (for `OVERRIDES.md`)

- **Chart geometry.** Plots use % coordinates with no `viewBox`, and bars are HTML. This does not conflict with AGENTS §9 ("D3 computes, Svelte renders") but is recorded because AGENTS examples assume a viewBox.
- **Footnotes = per-scene "Sources for this section"** (v1), with no superscripts. Notes hold no text beyond v1's (I1 I5).
- **Emphasis paragraphs are opt-in.** Body is `ink`, not `ink-2` (I1 I6).
- **Badges use `ink` text**, where AGENTS has secondary text for labels (D1b).
- **The nav uses six chapters and the v1 badge** (D3). It is sticky ≥900px only.
- **Facts are not tab stops in prose** (v1 rule vs AGENTS "everything works with keyboard": the keyboard path is Sources plus the s12 buttons).
- **Count-up only at s05** (D17), and played by interaction, not scroll.

## 11. Open flags

1. **s03 headline scale** (§0.2): X1 recommends Title, X2 chose Display. X2 decides.
2. **s05 rest tone:** X1 says `full` (scope qualifier), X2 said soft. I1 to confirm.
3. **The JPEG glob gotcha** (§3.8): B1 must make sure every one of the 24 drawings is processed, or narrow the glob, so that `dist` holds 0 JPEGs.
4. **`animation-timeline` in the claude.ai frame** is untested. The JS fallback covers it.
5. **The real-frame items** (D15) are unchanged by this work: modules, fonts and fetch are still pending the user's look at the smoke artifact.
