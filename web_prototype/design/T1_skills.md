# T1: skills and guidance for building the page

## Sources used (exact paths)
- **dataviz** (bundled skill, loaded via Skill tool): `/private/tmp/claude-501/bundled-skills/2.1.341/e9313b0f8831497ac67e9100d552ddbf/dataviz/` with `references/{choosing-a-form,color-formula,marks-and-anatomy,interaction,components,anti-patterns,palette}.md` and `scripts/validate_palette.{js,py}`. SKILL.md is served by the Skill tool and is not on disk. The validator runs: `node scripts/validate_palette.js "#hex,..." --mode light|dark [--surface #hex] [--pairs all] [--ordinal]`.
- **frontend-design**: `/Users/zhiqian/.claude/plugins/marketplaces/claude-plugins-official/plugins/frontend-design/skills/frontend-design/SKILL.md`
- **artifacts guide** (`mcp__claude-artifacts__guide`): topics `pages`, `design`, `editorial`, `diagrams`. All four were called and are binding.
- Not relevant: artifact-emulator (cloud sessions only), playground, and the Vercel, docs and office skills.

## Chart rules from dataviz, mapped to our charts
General rules:
- Pick the form first and colour last.
- Use **emphasis** (one accent hue, everything else grey) when one item is the story. This fits 636 against all pools, and "22 evenly exposed vs 359 adaptive".
- Marks:
  - lines 2px;
  - dots at least 8px (r ≥ 4), with a **2px ring in the surface colour**;
  - bars at most 24px thick, with a 4px rounded data end and a square baseline;
  - gridlines are 1px solid hairlines, never dashed;
  - area fill at about 10% opacity;
  - never draw a border around a mark.
- Label only the extreme, the 636 point or the endpoint, never every point.
- Text uses text inks, **never the series colour**.
- Single series: no legend. Two or more series: legend plus direct labels.
- One y-axis only; **no dual axis** (e.g. exposure and rating go in two panels).
- Every chart has a **table view or `<details>` twin**. Tooltips enhance and never gate.
- Hover and focus show the same content. Insert labels with `textContent`.
- Hit area at least **24px** per dot. Dense strips use a nearest-point or Voronoi layer.
- Plot only data from files. Anything simulated must be labelled "simulated" in the figure.

Per chart:
- **Dot strips and distributions** (caption scores per pool, neighbour density):
  - grey dots with the focus caption or pool in the accent;
  - ≤ 3 categorical hues (the all-pairs cap for dot and scatter forms);
  - jitter only if stated.
  - For a histogram, use one sequential hue, light to dark.
- **Forest plots** (Ch3 effects, TF-IDF vs MiniLM, families):
  - point = marker ≥ 8px with a surface ring; CI = 2px line;
  - zero line = baseline/axis grey, solid;
  - for sign, use the **diverging blue↔red pair with a grey midpoint**, or simply emphasis;
  - one axis, with the row label at the left.
  - Mark post-hoc rows with text, not colour alone.
- **Timelines** (2016–2024 extension, contest numbers):
  - use HTML rows with % widths, or an SVG line with a crosshair snapping to the nearest x;
  - the tooltip lists all series at that x;
  - shade the core window (22 contests) as a 10% wash and label it "extension" in text.
- **Scoreboards** (verdicts, game vs model vs chance):
  - **stat tiles / KPI row**, or a **meter** (fill plus same-ramp lighter track), not a one-bar chart or a 2-slice pie;
  - hero figure ≥ 48px in the body sans, proportional figures;
  - `tabular-nums` only in aligned columns;
  - 371/381 is a meter or a tall segmented bar.
- **Verdict status:** if a verdict colour *means* good/bad, use status tokens and always add an **icon + word**. Never reuse status colours for series.

Default palette (`palette.md`):
- Categorical order, light: `#257de0, #f47230, #00b894, #f2a600, …`
- Categorical order, dark: `#338ced, #e76624, #00a888, #d28e05, …`
- Sequential: the blue ramp.
- Diverging: blue↔red with a grey midpoint (`#efefef` / `#383838`).
- Chart chrome: grid `#e7e7e7` / `#303030`, axis `#c2c2c2` / `#474747`, secondary ink `#666` / `#9c9c9c`.
- Validator check: the first 3 slots pass all-pairs. Light orange and aqua score **WARN** for contrast below 3:1, so those need visible labels or the table view.
- If we use our own hues, run the validator in both modes against our real surfaces. Fix any FAIL; any WARN needs labels.

## Binding rules from the artifacts guide (design, editorial, diagrams)
- **Picture first.** One picture from the subject fills 35–55% of the first screen; cartoon 636 is the obvious choice. For data, the finding is the title, with the key figures and the chart that tells the story, "as in a great newspaper".
- **Colour.** The subject's own colours, in flat full-bleed fields that carry through to the last section: one dominant, one support, one sharp accent. Text is plainly dark on light or light on dark. The dark theme is the same idea at night.
- **Type.**
  - Any Google Font with fallbacks.
  - Titles 32–52px, line-height 1.05, one colour.
  - Body 16–17px, lines under 70 characters, nothing below 13px, sentence-case labels.
- **Layout.**
  - Content up to 1240px, gutters of 16px or more.
  - Must work at 360/400px and in a ~700px chat pane, with **no sideways page scroll**.
  - Grid tracks use `minmax(0,1fr)`.
  - Every table or wide diagram goes in an `overflow-x:auto` wrapper; tables on phones use `.stack`.
- **Everything readable is there at load, with nothing waiting for a scroll to reveal it.** Scrollytelling must not hide content until it is scrolled into view. Animate an enhancement only.
- **Leave out:**
  - a theme switch (the viewer owns the theme);
  - tracked caps and monospace eyebrows, and 01/02/03 numbering (unless it is a real sequence; our scenes are one);
  - a coloured word in the headline, accent bars on cards;
  - cream + serif + rust, navy/black + amber/neon, purple gradients, Bricolage Grotesque, emoji icons, slogans.
- frontend-design adds more to avoid: identical rounded "SaaS cards" with soft shadows, terracotta `#D97757`, broadsheet hairline pastiche, and "A · B · C" meta strings.
- Editorial: put boldness in one place and keep the rest quiet. Use one orchestrated motion moment, not a fade-in on every section.
- Game state: register `window.claude?.hot?.snapshot(()=>state)` and boot via `window.claude?.hot?.ready ? window.claude.hot.ready(start) : start(window.claude?.hot?.data??{})`.
- Diagrams (scene 3, "how the contest works"):
  - inline SVG with `viewBox`, `currentColor` and labelled arrows;
  - `<figure>` + `<figcaption>`, and `role="img"` + `aria-label` on the SVG;
  - no `<script>`/`<style>` inside the SVG; text 11–13px; no Mermaid.
- Write little code: data in arrays rendered with `map().join('')`, and flat CSS.

## Builder checklist (must pass)
1. **Loading rules (CSP).**
   - Scripts load only from: inline, cdnjs.cloudflare.com (preferred), cdn.jsdelivr.net/npm/, unpkg.com, cdn.tailwindcss.com, code.jquery.com, cdn.plot.ly (plus jsdelivr pyodide / gh python-visualization).
   - Stylesheets load only from: fonts.googleapis.com, cdnjs, jsdelivr/npm, unpkg.
   - Fonts load only from fonts.gstatic.com (and cdnjs/jsdelivr/unpkg).
   - **No fetch, XHR or WebSocket to other hosts.** A blocked load fails silently.
   - Use UMD builds pinned to an exact version at least 2 weeks old, placed before the script that uses them. Put the first words of the page ahead of library scripts.
2. **Images.**
   - Use JPEG, PNG, GIF or WebP only (never AVIF or HEIC).
   - Remote images are blocked. Use the artifact's own files by relative path (publish with `publish_files`), or `data:` URIs. Several hundred data: URIs in one file blocks outside sharing.
   - Any dataset over ~100 KB goes in a sidecar .json or .csv file, loaded with `fetch()`.
   - `img{max-width:100%}`.
3. **Theme.**
   - The root carries `data-theme="light"`, `"dark"` or nothing; all three must read well.
   - Use `:root{color-scheme:light dark;--bg:light-dark(a,b)}` plus `:root[data-theme=light]{color-scheme:light}` and `:root[data-theme=dark]{color-scheme:dark}`.
   - Set an explicit body background.
   - SVG may use `var()` in fill/stroke. Canvas needs a colour resolved with `getComputedStyle`.
4. **Head.**
   - `<!DOCTYPE html>`, then `<meta name="viewport" content="width=device-width,initial-scale=1">`.
   - `<title>`: 2–4 words, sentence case.
   - **Immediately after the title**, `<meta name="claude:search" content="…">`: 2–4 plain sentences, under 600 characters, saying what the page is, what the reader does and how it looks, plus other names for it. Name no person.
   - Every later HTML edit re-checks this tag as its last edit.
5. **Scripts and error safety.**
   - Put the script **last in `<body>`** and wrap it in `{ }`. Bind events there and declare before use.
   - Name every observer. Write `-(x**2)`.
   - Keep fixed text in the HTML, so that one error does not blank every graphic.
   - Loaded values are text: use `textContent`, or escape `& < > " '`.
   - Give controls stable ids.
6. **Touch targets.** Controls need **44px** targets, 16px inputs and a visible focus ring. Chart dots need a hit area of at least 24px.
7. **Motion.** All motion goes behind `@media (prefers-reduced-motion: no-preference)` or is switched off under `reduce`. Never animate filtered or blended elements.
8. **No `alert`, `confirm`, `prompt`, `print`, downloads or `window.open`.**
   - Build dialogs into the page.
   - Use plain `<a href>` for outside links.
   - Clipboard only from a click, with try/catch.
   - Forms call `preventDefault()`.
   - `localStorage` only inside try/catch, and only for small conveniences.
9. **SVG charts.** Draw at `clientWidth`: `const ro=new ResizeObserver(draw);ro.observe(svg)`. Redraw on resize and put each label in clear space. Simple bars and timelines may instead be HTML rows with a % width.
10. **Sideways content** (carousel, gallery or slider, e.g. the 22-cartoon strip):
    - a native scroller with `overflow-x:auto; scroll-snap-type:x mandatory`;
    - one snap child per item;
    - `min-width:0` on every flex/grid child that holds it;
    - Previous/Next buttons **and** left/right arrow keys that call `scrollIntoView` or `scrollTo`.
11. **Hash routing.** Only plain `#name` hashes such as `#ch3-news`. Avoid reserved names (settings, sidebar, comment-*, etc.).
12. **Page width.** `*{box-sizing:border-box;min-width:0}`, `body{margin:0;overflow-x:clip}`, and nothing may widen a 360px screen.
