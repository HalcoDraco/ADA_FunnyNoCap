# AGENTS.md: "What makes a caption win?" data story website

This folder holds the P3 data story of team ThatsFunnyNoCap (EPFL ADA 2026). Coding agents build
it section by section from the user's instructions. This file sets the stack, the visual language
and the quality bar. If an instruction from the user conflicts with this file, follow the user and
say which rule you overrode.

## 1. Mission

Build a static, premium, scroll-driven story that retells the executed `../results.ipynb` for a general
audience. It covers one cartoon and thousands of captions, and what crowd ratings say about **the idea**,
**its wording** and **the outside world**.

- **Visual bar:** Apple product pages. Huge confident type, generous space, one idea per screen,
  objects that move with the scroll, and clean interactive charts instead of static figures.
- **Content bar:** every number is correct and traceable, and every essential caveat survives.
- **Deadline:** P3 is due **Fri 18 Dec 2026**. A complete, correct story beats an unfinished
  spectacular one. Build the whole story statically first, then add motion (§11).
- **Team:** several teammates may build it, on different machines and with different agents. Nothing
  may depend on one machine (§11).

## 2. Non-negotiables

1. **No hand-typed statistics.** Counts, rates, correlations, intervals, percentages and sample dates come
   from exported data (`src/data/`). A missing fact must fail the build, never render as `undefined`.
2. **Claims stay inside the notebook's conclusions** (§6).
3. **Stay in `website/`.** Read anything in the repo. Ask before modifying anything outside this folder:
   analysis code, notebook, existing data, root README/CLAUDE.md/.gitignore, or `.github/`. Creating
   the ignored root `.venv` and downloading missing data (§5) are fine.
4. **Never commit, push, merge, rebase or switch branches;** the user does that. **Deploy nothing**
   (no workflows, Pages settings or publishing) until the user says so; finish everything locally first.
5. **Ship no raw material.** Nothing from `data/raw/`, `data/interim/` or `.local/`. No vectors or
   embeddings, no model weights, no raw vote tables. Only small derived exports and the 22 study drawings.
6. **The site works without JavaScript and with `prefers-reduced-motion: reduce`.** All text and
   server-rendered charts must be present, with nothing hidden behind animations.
7. **Approved stack only** (§3). Ask before adding any other dependency.
8. **Never name a folder `lib`, `build`, `parts`, `var`, `downloads`, `eggs` or `wheels`**, at any
   depth. The root `.gitignore` ignores these names everywhere, so their files would silently never
   reach Git or CI. Use `src/utils/`, `src/motion/` and `src/charts/` instead.
9. **No external runtime requests.** Self-host fonts and assets. No CDNs, analytics, cookies,
   trackers or embeds.
10. **No borrowed branding.** Take Apple's design principles, not its logo, SF Pro, product imagery or
    copy. Reference *The New Yorker* only factually: no logo, Irvin/Caslon-as-brand or masthead
    look. The site must never look like an official page of either.

## 3. Stack (decided, so do not swap tools)

| Layer | Choice | Why (and what was rejected) |
|---|---|---|
| Framework | **Astro 7**, static output | Content-first, zero JS by default, islands, image pipeline, official GitHub Pages action. Rejected: SvelteKit (hydrates the whole page; app features unneeded), Next.js/React (heavy, app-oriented), Jekyll (the course default, but no components or bundling for interactive charts), Quarto closeread (fast, but limited art direction). |
| Interactive islands | **Svelte 5** (runes) via `@astrojs/svelte` | Compiled with a tiny runtime. Svelte templates plus D3 math are the data-journalism standard, with built-in `Tween`/`Spring`. Rejected: React (bigger runtime, D3/ref friction), Vue. |
| Scroll choreography | **GSAP 3.15**: ScrollTrigger, SplitText, Flip, DrawSVGPlugin | Best scrub/pin/batch/matchMedia/cleanup tooling. Every plugin has been free since 3.13 under GSAP's Standard "no charge" license. Rejected: Motion (great for UI, weaker for long scrubbed timelines), AOS/ScrollMagic/Locomotive (dated), Scrollama (ScrollTrigger covers it). |
| Smooth scroll | **Lenis 1.3** | Smooths native scroll, so `position: sticky`, anchors and accessibility keep working. Respects reduced motion and has an official GSAP sync. Rejected: GSAP ScrollSmoother (its transform wrapper breaks `sticky`). |
| Charts | **D3 7 modules** for math + **Svelte** for rendering | Full control of the look and transitions. Rejected: Chart.js, ECharts, Plotly, Vega and Observable Plot (generic look, heavy, hard to choreograph). |
| Styling | **Tailwind CSS 4** (`@tailwindcss/vite`), tokens in `@theme`; scoped `<style>` for complex component CSS | One token source, fluent for agents, tiny output. |
| Language | **TypeScript 6**, strict | **Not TypeScript 7**: the peer ranges of `@astrojs/check` and `@astrojs/svelte` stop at 6. |
| Fonts | Fontsource, self-hosted: **Inter Variable** (optical sizes) + **Newsreader Variable** italic | SF Pro cannot be licensed for the web, and Inter's optical sizes give display-grade headlines. Newsreader is for caption quotes only (§7). |
| Data | Python export script, producing JSON (§5) | Reuses the analysis modules, so numbers stay traceable. |
| Hosting target | Static files for GitHub Pages | The course asks for a story URL. Deployment waits for the user (§2). |

**Runtime:** Node ≥ 22.23.4 (Astro 7's engine range) with npm. Pin it for every machine with
`.nvmrc` and the `engines` field of `package.json`. If a machine lacks a suitable Node, install one,
preferably with a user-level version manager such as nvm or fnm. Commit `package-lock.json` and
install with `npm ci` on a fresh clone.

**Approved packages:**
- **Runtime:** `astro`, `@astrojs/svelte`, `svelte`, `gsap`, `lenis`, `tailwindcss`, `@tailwindcss/vite`,
  `@fontsource-variable/inter`, `@fontsource-variable/newsreader`.
- **D3 modules as needed:** `d3-array`, `d3-scale`, `d3-shape`, `d3-format`, `d3-interpolate`,
  `d3-hierarchy`, `d3-force`, `d3-delaunay`, `d3-time`, `d3-time-format`.
- **Dev:** `typescript@^6`, `@astrojs/check`, matching `@types/d3-*`, Prettier with
  `prettier-plugin-astro` and `prettier-plugin-svelte`, and `@playwright/test` with its Chromium
  (`npx playwright install chromium`).
- **Ask first:** `@astrojs/mdx` (long-form methods page) and `regl` (WebGL).
- **Never:** React or Vue, other animation or chart libraries, jQuery, Bootstrap, icon fonts, math
  typesetting libraries.

**CSS scroll-driven animations** (`animation-timeline: view()/scroll()`) have been Baseline since
Firefox 159 (Oct 2026).
- Use them only for small decorative effects, such as the reading-progress line or simple reveals.
- Wrap them in `@supports (animation-timeline: view())` and
  `@media (prefers-reduced-motion: no-preference)`.
- Never drive the same element with both a CSS timeline and GSAP.
- Firefox needs a non-zero `animation-duration`, and `animation-timeline` must come after any
  `animation` shorthand.

## 4. Layout and configuration

```
website/
├── AGENTS.md · CLAUDE.md · README.md (fresh-machine setup, export, run, build)
├── astro.config.mjs · package.json · package-lock.json · tsconfig.json · .nvmrc · .gitignore
├── scripts/export_data.py        # the only bridge from the analysis to the site
├── public/data/                  # larger JSON, fetched lazily at runtime
└── src/
    ├── pages/                    # index.astro = the story; optional methods.astro
    ├── layouts/Base.astro        # head, fonts, local nav, footer, motion bootstrap
    ├── sections/                 # one .astro per story section, in reading order
    ├── components/               # Astro UI: Section, StickyScene, Step, Stat, CaptionQuote, Fact, Footnote, Figure…
    ├── charts/                   # Svelte chart islands + shared axis, tooltip, legend and table pieces
    ├── motion/                   # GSAP/Lenis setup and scene helpers (no side effects on import)
    ├── data/                     # small generated JSON imported at build time
    ├── assets/cartoons/          # study drawings, optimized by astro:assets
    ├── styles/global.css         # Tailwind import, tokens, base styles
    └── utils/                    # formatting, facts accessor, base-URL helper
```

- **Scaffolding.** Scaffold from the official minimal template and keep AGENTS.md and CLAUDE.md. If
  the CLI refuses a non-empty folder, scaffold into a temporary folder and move the files in. Add
  integrations with `npx astro add svelte` and `npx astro add tailwind`.
- **`website/.gitignore`** must list `node_modules/`, `.astro/`, `dist/`, `.env*`, `test-results/`
  and `playwright-report/`; screenshots go in one of those. The root file does not ignore
  `node_modules/` or `.astro/`.
- **`astro.config.mjs`:**
  - Static output.
  - **`compressHTML: true`.** Astro 7 strips whitespace with JSX rules, which silently glues
    `</strong>` to the next word across a line break.
  - `site` and `base` read from `SITE_URL` and `BASE_PATH` (default `/`), so the same build works under
    any URL path.
- **Base path.** Every internal link, `fetch()` URL and `public/` asset goes through a `url()` helper
  built on `import.meta.env.BASE_URL`. Never hard-code a leading `/`.
- **Astro 7 strictness.** Unclosed tags are errors, and block elements inside `<p>` misrender.
  `src/fetch.ts` is a reserved file name (advanced routing), so do not create it.

## 5. Data pipeline

Front-end work needs only Node: the exports below are committed. The Python step is needed only to
create or refresh them.

`scripts/export_data.py` runs from the repository root in the analysis environment:
`python website/scripts/export_data.py`. It mirrors the notebook's call order through `src/` modules
(`src.models.project_analysis` and friends), loads saved features with
`BUILD_MISSING_FEATURES = False`, and reuses caches. It writes:

- **`src/data/facts.json`:** every number the copy uses, keyed by name, as raw values with interval,
  `n`, unit and source. Example: `{"density_positive_minilm": {"value": 22, "of": 22, "source":
  "results.ipynb · 1 · The idea"}}`. Formatting happens in `src/utils/format.ts`, not in Python.
- **`src/data/<chart>.json`:** small series per chart, such as bins, deciles, per-drawing statistics,
  coefficients with intervals, accuracies and weekly topic shares.
- **`public/data/cartoon-<id>.json`:** lazy per-drawing caption sets for explorers. Include only the
  fields a view needs, such as text, z, votes, SE and family ids per cut.
- **`src/assets/cartoons/<id>.jpg`:** the 22 study drawings from `data/interim/gpu_bundle/images/`,
  resized if needed but otherwise unmodified.
- **`src/data/manifest.json`:** git commit, notebook SHA-256 from `../reports/execution_summary.json`
  and row counts. Put no timestamps anywhere else.

Rules for the export:

- **Determinism.** Fixed seeds, sorted keys, stable ordering, floats at 4 significant digits, so that
  re-runs produce identical, reviewable diffs. The user commits the exports, so builds never need the
  data or Python.
- **Cross-checks.** Assert headline facts against the notebook and `reports/execution_summary.json`
  (137,879 captions, 22 drawings, 26,690,143 ratings) and fail loudly on any mismatch.
- **Statistics stay in Python, using the existing modules.** Never re-implement them in TypeScript. If
  a view needs a number the notebook does not compute, propose the computation to the user first,
  then mark it `"new": true` in `facts.json`.
- **Budgets.** `src/data/` stays under 300 KB in total. Each lazy file stays under 250 KB gzipped, and
  `public/data/` under 5 MB. Ship caption texts only for the drawings and samples a view needs.
- **2D maps of captions.** If a 2D map is wanted, compute the layout in the export from the saved
  MiniLM vectors, outcome-blind, with a fixed seed and recorded parameters. Only the coordinates ship.
  Label it as an approximate layout whose distances between far groups mean nothing.
- **Environment.** If no analysis environment exists, create one and install what it needs without
  asking. Follow `../docs/reproduction.md`: a dedicated `.venv` at the repository root with
  Python 3.12 and `pip_requirements.txt`. If the machine lacks Python 3.12, download it (for example
  `uv venv --python 3.12 .venv`). Leave other existing environments untouched.
- **Data.** `data/raw/` and `data/interim/` are not in Git.
  - Fetch public sources with the repository's scripts (`src/scripts/download_v3_sources.py`);
    Wikipedia series download on first use.
  - Two sources cannot be downloaded: the course ZIP (unpacked with
    `src/scripts/prepare_course_data.py`) and the team's private archives (the data companion and
    `gpu_bundle.zip` with the frozen model features). Ask the user where they are.
- **Frozen model features.** Load the saved MiniLM, CLIP and SmolLM2 results, and keep
  `BUILD_MISSING_FEATURES = False` unless the user asks for a rebuild. Recomputing needs an NVIDIA GPU
  and changes the frozen measurements behind the notebook.
- **Unfinished results** (Chapter 3 in particular) are still in progress. Build against the current
  export, and re-export when the user says the results changed.

## 6. Scientific integrity

The source of truth is the executed `../results.ipynb` together with `../reports/execution_summary.json`.
If the root CLAUDE.md or README disagrees with the notebook, the notebook wins; point out the
difference. The values below are orientation from the P2 notebook. Copy must use `facts.json`.

- **What "win" means here:** a higher mean crowd rating than other captions of the **same drawing**,
  measured as z within the drawing. It is not the magazine's finalists or winner. Never compare raw
  ratings across drawings.
- **The sample:**
  - 22 drawings from about Oct 2018 to Apr 2019, with approximately even rating exposure within each
    contest.
  - Do not claim random assignment; the upstream label still says KLUCB.
  - Results describe this window only.
- **Counts, not people:** ratings are aggregated counts (1 not funny, 2 somewhat funny, 3 funny). Count
  captions and ratings, never people or voters, and make no demographic claims.
- **Associations, not recipes:** "captions that … tend to be rated higher", never "do X to win" or
  "X makes a caption funnier".
- **Chapter 1, the idea:**
  - Closeness to other captions goes with higher ratings in 22/22 drawings, for MiniLM and TF-IDF.
  - TF-IDF is at least as strong, so make no claim of a neural advantage.
  - It is not only an isolation penalty, and it survives 5/10/20 neighbours and length adjustment.
  - CLIP image fit measures scene alignment, not humour, and its association with ratings is weak.
- **Families:**
  - They are provisional, outcome-blind groups of closely related phrasings, not verified jokes.
  - Captions left alone are not verified unique ideas.
  - Say whether human validation has happened, as the notebook reports it.
  - ICC depends on the grouping and is not "how much the idea causes".
  - Never reuse the historical "67% idea / 33% wording" split.
- **Chapter 2, the wording:**
  - Within-family features explain very little (R² ≈ 0.02).
  - Caption surprise and exclamation marks go with lower ratings, and the evidence weakens at the
    strictest grouping.
  - All-capitals rests on about 20 captions, so it supports no writing rule.
  - Pair prediction is near chance (about 53% against 50%), and the language-model gain is uncertain:
    its interval includes zero.
  - "Clearer pairs" are an easier subset. Never write "AI predicts humour".
- **Chapter 3, the outside world:**
  - Topical references are rare (about 2.6%) and detected with a word lexicon.
  - Ratings show no consistent difference.
  - At comparable ratings, votes are slightly more divided (about 1.4 percentage points, 22/22). This
    is descriptive and carries its label-validation and same-votes caveats.
  - Make no claims about political groups.
- **Uncertainty is shown wherever the notebook has it**, as interval bars or bands, called
  "approximate 95% interval" in tooltips and captions.
- **Examples follow a stated rule.** Captions, drawings and pairs are chosen outcome-blind or by an
  explicit rule, as in the notebook (rating or image-fit percentiles among captions of 4–18 words;
  drawing 635 was chosen before inspecting ratings). If a "top caption" is shown, say that it was
  selected for its rating.
- **Caveats stay short and visible**, as one plain sentence near the claim or a footnote, never in a
  tooltip only. Jargon (Spearman, ICC, Holm, fixed effects) goes to footnotes and methods; the story
  says "correlation", "families", "a fair comparison".
- **Credits:**
  - NextML dataset (Zhang et al., 2024), Hessel et al. (2023) scene descriptions, Wikipedia/Wikimedia
    data (Chapter 3).
  - Each drawing is credited by its magazine contest number (`official`, not the file id), plus the
    artist when the metadata provides one.
  - Team and contributions come from the root README. No personal emails, photos or links unless the
    user supplies them.

## 7. Design language

**Principles**

- **One idea per screen:** headline, then evidence, then caveat.
  - Headlines are 2–7 words and end with a period.
  - Leads are at most two sentences.
  - Follow the root rule: examples first, questions before methods, interpretation after the visual.
- **Narrative spine:** follow drawing **636** through the story, and zoom out to all 22 drawings after
  each single-drawing example. Use another drawing only where the notebook does (e.g. 635 for image fit).
- **Restraint:**
  - One accent per view, and grey for context.
  - At most one hero moment per chapter.
  - No emojis, stock photos, decorative illustrations, auto-advancing carousels, modals or banners.
  - The cartoons and the charts are the imagery.
- **A caption always looks like a caption.** Contest entries appear in Newsreader italic inside
  quotation marks. Everything else is set in Inter.
- **Cartoons sit on white "paper" cards** with a hairline border, even in dark sections. Never invert,
  tint or recolour them, and put a credit line beneath each one.
- **Light/dark rhythm.**
  - Dark sections (`data-theme="dark"`) are for cinematic moments: hero, chapter openers, the game.
  - Light sections are for reading and charts.
  - Set `color-scheme` per section.
- **Surfaces and controls:**
  - Tiles: radius 28px, `surface-2`, no heavy shadows.
  - Controls: pills about 44px tall.
  - Icons: inline SVG with a 1.5px stroke, only where they carry meaning.
- **Local nav:**
  - Sticky, 52–64px tall, translucent surface with `backdrop-filter: saturate(180%) blur(20px)` and a
    hairline bottom edge.
  - Title on the left; chapters on the right (The contest · The idea · The wording · The world ·
    Methods); a thin reading-progress line.
  - On mobile it collapses to the current chapter plus a menu.
- **Apple-style emphasis paragraphs:** body text in `ink-2` with key phrases in `ink`. The phrases may
  light up with the scroll.
- **Footnotes:** superscript numbers link to the notes at the end of each chapter, which hold method
  details, selection rules and caveats.

**Colour tokens.** Implement once in `src/styles/global.css` as CSS variables scoped by
`data-theme`, and expose them to Tailwind through `@theme inline` so they resolve per section.
Components use role names, never raw hex.

| Role | Light | Dark |
|---|---|---|
| `surface` | `#FFFFFF` | `#000000` |
| `surface-2` (tiles, alternate sections) | `#F5F5F7` | `#161618` |
| `ink` | `#1D1D1F` | `#F5F5F7` |
| `ink-2` (secondary text, axis labels) | `#6E6E73` | `#A1A1A6` |
| `link` (text accent) | `#0E6E71` | `#40B1B5` |
| `grid` (hairline) | `#E8E8ED` | `#2C2C2E` |
| `axis` (baseline) | `#C7C7CC` | `#48484A` |
| `context` (grey marks) | `#AEAEB2` | `#636366` |
| `series-1` teal: the focus or primary measure | `#028F93` | `#06ADB2` |
| `series-2` amber: the comparison; TF-IDF everywhere | `#C77B2D` | `#D78A3F` |
| `series-3` violet: a third series | `#6A4D9F` | `#8A6DC3` |
| Diverging: negative / midpoint / positive | `#286CAB` / `#E5E5EA` / `#BE563D` | `#5B9DDF` / `#3A3A3C` / `#E37F65` |

**Sequential teal ramp** (light to dark):
`#DCF4F4 #BCE8E9 #98D8DA #6DC5C8 #40B1B5 #0F9CA0 #018589 #0E6E71 #05585B #034648 #053839`.
For ordered categories (rating levels, deciles), start no lighter than `#6DC5C8` on light surfaces, and
run the ramp the other way on dark ones.

**How the palette was validated.**
- The series colours are the notebook's teal, amber and lilac, re-stepped to pass the team's dataviz
  checks in both modes, on both surfaces of each mode, for **all pairs**. The checks are: lightness band,
  chroma ≥ 0.10, colour-blind ΔE ≥ 8, normal-vision ΔE ≥ 15, and ≥ 3:1 contrast.
- `context` is light enough to stay distinct from teal for protanopes. Its contrast is below 3:1, so
  every chart needs a table view.
- Text and secondary text pass WCAG AA.

**Colour rules.**
- Do not add chart colours. If a fourth series seems necessary, facet or fold into "Other".
- Text uses `ink`/`ink-2`, never a series colour; links are the only exception.
- The same entity keeps the same colour across the site. TF-IDF is always amber, even though the
  notebook's prediction figure was inconsistent.

**Typography**

- **Inter.** `--font-sans: "Inter Variable", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`.
  Import `@fontsource-variable/inter/opsz.css` and set `font-optical-sizing: auto`.
- **Newsreader.** `--font-serif: "Newsreader Variable", Georgia, serif`, from
  `@fontsource-variable/newsreader/opsz-italic.css`. Use it for caption quotes only.
- **Fluid scale** (size / line height / tracking / weight):

  | Style | Size | Line height | Tracking | Weight |
  |---|---|---|---|---|
  | Hero | `clamp(3.5rem, 2rem + 6vw, 8rem)` | 1.02 | −0.035em | 700 |
  | Display | `clamp(2.5rem, 1.6rem + 3.6vw, 5rem)` | 1.05 | −0.03em | 650 |
  | Title | `clamp(1.75rem, 1.3rem + 1.6vw, 2.5rem)` | 1.15 | −0.02em | 600 |
  | Lead | `clamp(1.25rem, 1.1rem + 0.6vw, 1.75rem)` | 1.35 | default | 500 |
  | Body | 17–19px | 1.55 | default | default |
  | Small | 14px | default | default | default |
  | Chart text | at least 12px | default | default | default |

- **Big numbers** use weight 600–700 with proportional figures. Use `tabular-nums` only in tables and
  axes.
- **Measure:** prose stays within about 42rem (60–70 characters), wide content within 68rem, media
  within 90rem. Use `text-wrap: balance` on headings and `pretty` on paragraphs.
- **Spacing:** section padding `clamp(6rem, 12vw, 12rem)` top and bottom, grid gaps 1.5–2rem,
  1px hairlines, a 12-column grid. Nothing touches.

## 8. Motion system

Motion explains structure, sequence or change, and nothing moves just to move. Give each section one
primary motion idea.

**Setup.** `src/motion/` owns plugin registration, the Lenis singleton and the helpers. Start it once
from a `<script>` in `Base.astro`:

```ts
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { Flip } from "gsap/Flip";
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";
import Lenis from "lenis";
import "lenis/dist/lenis.css";

gsap.registerPlugin(ScrollTrigger, SplitText, Flip, DrawSVGPlugin);
ScrollTrigger.config({ ignoreMobileResize: true });
const lenis = new Lenis({ lerp: 0.1, anchors: true }); // respects reduced motion by default
lenis.on("scroll", ScrollTrigger.update);
gsap.ticker.add((time) => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);
document.fonts.ready.then(() => ScrollTrigger.refresh());
```

**Rules**

- **Prefer sticky over pinning.** A scene is a tall section (`min-height: 200–300svh`) holding a
  `position: sticky; top: 0; height: 100svh` stage. ScrollTrigger only reads its progress
  (`start: "top top"`, `end: "bottom bottom"`, `scrub: 0.6`). Sticky adds no pin-spacers, so islands
  that hydrate late cannot shift other triggers. Use `pin: true` only where sticky cannot work.
- **Scrollytelling.** Text steps (`[data-step]`) scroll over a sticky graphic. ScrollTrigger's
  `onToggle` sets the active step, and the chart animates between states.
- **Cross-island state** (active step, selected drawing) lives in a shared `.svelte.ts` module, since
  separate islands share no Svelte context.
- **Cleanup.** Every component that creates tweens or triggers wraps them in `gsap.context()` or
  `gsap.matchMedia()`, scoped to its root, and reverts them on destroy (the `$effect` cleanup).
- **Variants.** Use `gsap.matchMedia()` with `(prefers-reduced-motion: no-preference)` and
  `(min-width: 1024px)`.
  - Desktop gets full choreography.
  - Below 1024px: shorter scenes, no horizontal pins (use native scroll-snap), fewer layers.
- **No layout shift.** Server-rendered and hydrated islands have identical dimensions; reserve space
  with `aspect-ratio`. After any late layout change, call the debounced refresh helper.
- **Cheap properties only.** Animate `transform`, `opacity` and `clip-path`, plus SVG attributes for at
  most a few hundred marks. Never animate layout properties or large `filter: blur()`. Set
  `will-change` only while animating.
- **Initial hidden states come from JS** (`gsap.set` or `gsap.from` at init), never from CSS, so
  content stays visible if JS fails. Never hide above-the-fold or LCP content.
- **SSR safety.** Code imported by Svelte components also runs in Node during SSR. Keep `window`,
  `document` and Lenis out of module top levels, and start motion in `onMount` or `$effect`.
- **Lenis.**
  - Set the anchor offset to the nav height.
  - Put `data-lenis-prevent` on inner scroll areas such as tables and explorers.
  - Never combine Lenis with ScrollSmoother or `ScrollTrigger.normalizeScroll()`.
- **SplitText.**
  - Plain text only; `aria: "auto"` hides nested links and emphasis from screen readers.
  - Use `autoSplit: true`, create tweens inside `onSplit` and return them.
  - Wait for fonts, and revert one-shot splits after they play.

**Motion tokens**

- **Durations:** 0.2s for hover; 0.4–0.5s for chart state changes; 0.8–1.0s for reveals; 1.2–1.6s for
  the hero.
- **Easing:**
  - Reveals use `power3.out` or `expo.out`; state changes use `power2.inOut`.
  - Scrubbed timelines use `ease: "none"` with `scrub: 0.5–1`.
  - No bounce, elastic or back easing on data.
- **Distances:**
  - Reveals rise 24–40px.
  - Parallax moves at most 15% of the element's height.
  - Media scales from at least 0.92.
  - Never rotate or skew text.
- **Staggers:** 0.06–0.1s for lines and words; at most 0.8s in total for a set of marks.
- **Scene lengths:** 150–300svh. Sticky scrolling covers at most about 40% of the page.

**Vocabulary.** Use these patterns, and invent new ones only when the user asks.

| Pattern | Use for | Build with |
|---|---|---|
| Rise-in reveal | paragraphs, tiles, figures | `ScrollTrigger.batch` on `[data-reveal]` |
| Masked line reveal | section headlines | SplitText `lines` + `mask` |
| Lit paragraph | grey copy whose key phrases light up | scrubbed colour/opacity on `<strong>` |
| Scrubbed build | bars rise, lines draw, dots appear in step with the scroll | sticky scene + scrubbed timeline; DrawSVG for strokes |
| Scrollytelling | text steps change a chart's state | sticky graphic + `[data-step]` + Svelte `Tween` |
| Zoom and frame | hero cartoon going from full-bleed to card, or into a detail | scrubbed `scale` + `clip-path: inset()` |
| Depth parallax | caption cards floating around a drawing | `yPercent` at 2–3 depths |
| Regroup | captions clustering into families, or re-sorting by rating | GSAP Flip |
| Count-up | headline numbers | tween on enter; the final value is already in the HTML |
| Horizontal track | the 22 drawings, the highlight cards | desktop: sticky stage + `translateX` by progress; mobile: scroll-snap |
| Ticker | an endless strip of real captions | CSS transform loop that pauses on hover/focus |

**Reduced motion.**
- No smoothing (Lenis handles this itself), no scrubbing, parallax, pins or tickers.
- Reveals and counters show their final state.
- Step changes switch instantly (a fade of at most 150ms).
- Test this mode for every section.

## 9. Charts and interaction

- **Figure anatomy.** Every chart is a `<figure>` with:
  - a short title that says what it shows, not the conclusion;
  - the plot;
  - a one-line caption on selection or uncertainty;
  - a table view, either a toggle or a visually hidden `<table>`.
- **Svelte 5 runes only:** `$props`, `$state`, `$derived`, `$effect`, `onclick`, snippets with
  `{@render}`, and `Tween`/`Spring` from `svelte/motion`. Never Svelte 4 syntax (`export let`, `$:`,
  `on:click`, `<slot>`, `createEventDispatcher`). D3 computes scales, shapes, layouts and formats;
  Svelte renders.
- **Renderer:**
  - SVG up to about 2,000 marks.
  - Above that, Canvas 2D with `d3-delaunay` hit-testing and an SVG overlay for axes and labels.
  - WebGL only after Canvas is measured too slow, and ask first.
- **Hydration:**
  - Charts server-render their default (final) state, so the page is complete without JS.
  - Hydrate with `client:visible={{ rootMargin: "200px" }}`.
  - Use `client:load` only above the fold.
  - Use `client:only` only for Canvas, with a reserved box and a static poster.
- **Data size:** island props stay under about 20 KB; larger data is fetched from `public/data/` after
  hydration.
- **Marks:**
  - 2px lines; markers of at least 8px; thin bars with 4px rounded data ends anchored to the baseline.
  - A 2px surface gap between adjacent fills, and a 2px surface ring on overlapping dots.
  - Hairline grid, recessive axes, 3–6 ticks.
  - Direct labels instead of legends for up to 4 series, and labels are selective: never a number on
    every point.
  - Never dual axes, 3D, rainbow scales, or pies with more than 3 slices.
- **Focus + context:** the story's subject is `series-1`, and everything else is `context` grey.
- **Uncertainty:** draw intervals wherever they exist. Never drop them for looks.
- **Interaction:**
  - Every chart has hover and focus tooltips showing values with units and `n`.
  - Hit targets are at least 24px.
  - Controls (segmented pills, drawing picker, sliders) sit in one row above the chart.
  - **The default state tells the story without any interaction.**
  - Everything works with keyboard and touch.
- **Number formats:** `Intl.NumberFormat("en-US")`; signed z (`+0.21`); correlations to 2 decimals;
  percentages to 1 decimal; `n = 2,930`.

**Default treatments for the notebook figures** (the user's instructions override these):

| Figure | Web treatment |
|---|---|
| 00 data map | Diagram whose connectors draw with the scroll |
| 01 one cartoon | Hero: drawing 636 on a paper card; three real captions arrive as cards with vote-composition bars |
| 02 exposure | 384 source files as dots; the 635–659 window lights up and zooms in |
| 03 distributions | Histograms rise with the scroll; the median marker slides in |
| 04 relationships | Decile curves draw in; toggle between length and number of ratings |
| 05 similarity | Random versus nearest-neighbour distributions; the anchor line slides to the main cut |
| 06 density | Decile curve, then 22 drawing dots lighting up to "22/22"; hovering a dot shows its drawing |
| 07 image fit | Drawing 635's histogram; drag along it to read captions at each image-fit level |
| 08 grouping | Broader/main/stricter switch regrouping caption chips with Flip; ICC against the shuffled baseline |
| 09 wording | Coefficient dots with intervals; toggle the grouping or weighting; rows that pass the adjustment are highlighted |
| 10 prediction | "Which caption did the crowd prefer?" game on real within-family pairs, sampled by a stated rule. Reveal both ratings with SE, then compare the reader with the model and with chance, honestly |
| 11 world topics | Horizontal 22-week timeline of topical shares against attention, with annotated news events |
| 12 world scores | Two steps: no rating difference, then more divided votes at the same rating |

**Default outline** (the user's instructions override this):
1. **Hero:** the question.
2. **Highlights:** 4–5 finding cards that link to the chapters.
3. **The contest:** how ratings work and what "win" means.
4. **The sample:** why these 22 drawings.
5. **The idea.**
6. **The wording.**
7. **The outside world.**
8. **What travels:** conclusions and limits.
9. **Methods, data and team:** notebook and repo links, credits, contributions, references.

## 10. Accessibility and performance

- **WCAG 2.2 AA:**
  - Text contrast of at least 4.5:1 (the tokens comply), visible focus rings, a skip link.
  - One `h1` with a logical heading order, and `lang="en"`.
  - Alt text for each drawing, based on its human scene description.
  - A text alternative for every chart, and nothing conveyed by colour alone.
  - Touch targets of at least 24px.
- **Budgets:**
  - On a mid-range phone: LCP under 2.5s, CLS under 0.05, INP under 200ms.
  - Initial JS at most 150 KB gzipped; lazy chunks come on top.
  - Hero image at most 200 KB.
- **Assets:**
  - Two font families, Latin subset; preload the Inter file.
  - Images through `astro:assets` `<Picture>` (AVIF/WebP) with explicit width and height, lazy
    everywhere except the hero.
- **Lighthouse targets (mobile):** Performance ≥ 85, Accessibility ≥ 95, Best Practices ≥ 95.
- **Browsers:** the last two versions of Chrome, Edge, Firefox and Safari (macOS and iOS).

## 11. Workflow and definition of done

**Build order.** Each step must leave the site buildable.
1. Scaffold, tokens, base layout, nav and footer.
2. Export script and facts; every section with its final copy and static (server-rendered) charts.
3. Interaction: tooltips, controls, explorers, the game.
4. Motion: reveals, then scenes, then signature moments.
5. Polish: responsive layout, reduced motion, performance, accessibility, a copy review against §6.

**Commands**, run in `website/`: `npm run dev`, `npm run check` (`astro check`), `npm run build`,
`npm run preview`. Run the export from the repository root. Start dev and preview servers in the
background, and stop the ones you started.

**Visual check.** Take Playwright screenshots with its Chromium (run
`npx playwright install chromium` if it is missing).
- Widths 390×844, 834×1194 and 1440×900.
- Both normal motion and `reducedMotion: "reduce"`.
- Scroll through every scene and **look at the screenshots** before calling a section done.

**A section is done when:**
- its copy uses facts only and its claims match §6;
- it renders at all three widths without overflow or overlap;
- it works with JS off and with reduced motion, and keyboard and screen-reader basics pass;
- `npm run check` and `npm run build` pass, and the browser console shows no errors;
- it stays within the budgets.

**When reporting back:** say what changed, list any new numbers or analysis choices for the user to
review, and say what you skipped.

**Several teammates and machines.**
- Assume a fresh machine. Install anything missing instead of working around it: Node, npm
  packages, Playwright's Chromium, Python 3.12 and the analysis environment. Use no
  machine-specific paths.
- Keep the fresh-machine steps in `website/README.md` current: Node from `.nvmrc`, `npm ci`, and,
  for exports only, the Python environment and data.
- One file per section and per chart lets teammates work in parallel. Shared tokens, motion helpers
  and chart primitives affect everyone, so change them deliberately and say so.
- Preserve other people's work. Do not reformat or rewrite files outside your task; the committed
  Prettier configuration is the single formatting standard.
