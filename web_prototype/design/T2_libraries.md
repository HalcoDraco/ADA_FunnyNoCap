# T2: library choice and tested snippets

Checked on 2026-12-14. Every URL returned `HTTP/2 200` to `curl -sI`. Each file was then downloaded and measured; "gz" is `gzip -9`, close to what goes over the wire. The SRI hashes are sha384 values computed from the downloaded bytes. Publish dates come from the npm registry (`registry.npmjs.org/<pkg>`, `time[version]`).

## Decision

**Vanilla JS + IntersectionObserver + inline SVG + CSS transitions / Web Animations API.**
- **Add d3 (one file)** when the first scene needs more than linear bars: time scales, `d3.bin`, line/area curves, or a beeswarm (`forceSimulation`).
- **rough.js is optional (9 KB gz)**, for hand-drawn ink marks such as circles and underlines around captions. `ink.js` has a no-library fallback.
- **Skip** scrollama, GSAP and roughViz.

## Libraries

| Library | Pinned URL | Published | Raw / gz | Use for | Verdict |
|---|---|---|---|---|---|
| d3 7.9.0 | `https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js` | 2024-03-12 | 280 KB / 92 KB | scales, ticks, `d3.format`, `d3.bin`, line/area shapes, force layout for beeswarms. Not for DOM or animation. | **Use if needed** (most likely: Ch3 2016–2024 timeline, histograms, beeswarm) |
| d3 7.9.2 (alt.) | `https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.2/d3.min.js` | 2026-11-03 (41 days) | 281 KB / 93 KB | same | Allowed. We prefer 7.9.0, which has 2.5 years of use; the API is the same |
| roughjs 4.6.6 | `https://cdn.jsdelivr.net/npm/roughjs@4.6.6/bundled/rough.js` | 2023-11-20 | 28 KB / 9 KB | hand-drawn SVG shapes (`rough.svg(svg).ellipse/line/path`) with a fixed `seed` | **Optional, use** if the design goes "ink". Not on cdnjs (API 404), so jsdelivr. Use `bundled/rough.js`, **not** `rough.min.js`: jsdelivr generates that file on the fly and its header warns against SRI |
| scrollama 3.2.0 | `https://cdnjs.cloudflare.com/ajax/libs/scrollama/3.2.0/scrollama.min.js` (also jsdelivr `scrollama@3.2.0/build/scrollama.min.js`) | 2022-06-17 | 4.8 KB / 2 KB | step triggers | **Skip.** `scrolly.js` (~80 lines) does the same job. Scrollama defaults to `root: null`, which breaks in a cross-origin iframe (see below). It has a `root` option, but we did not test it with `document` |
| GSAP 3.15.1 | `https://cdnjs.cloudflare.com/ajax/libs/gsap/3.15.1/gsap.min.js` (+ `ScrollTrigger.min.js`, 18 KB gz) | 2026-11-04 | 73 KB / 28 KB | timelines | **Skip.** CSS transitions and WAAPI cover draw-on, grow and fade. GSAP has its own licence ("Subject to the terms at gsap.com/standard-license"), which adds one more thing to check |
| rough-viz 2.0.5 | `https://cdn.jsdelivr.net/npm/rough-viz@2.0.5/dist/roughviz.umd.js` | 2023-11-23 | 349 KB / 178 KB | ready-made hand-drawn bar/pie/scatter | **Skip.** It is twice the size of d3 because it bundles its own d3. It has fixed chart types, tooltips we cannot restyle, no reveal/step control, and no light/dark through CSS variables. rough.js + our SVG gives the same look. (`dist/roughviz.min.js` returns 404.) |

### Script tags (SRI tested in headless Chrome: both libraries load with `integrity` + `crossorigin`; both CDNs send `access-control-allow-origin: *`)

```html
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"
  integrity="sha384-CjloA8y00+1SDAUkjs099PVfnY2KmDC2BZnws9kh8D/lX1s46w6EPhpXdqMfjK6i"
  crossorigin="anonymous"></script>
<script defer src="https://cdn.jsdelivr.net/npm/roughjs@4.6.6/bundled/rough.js"
  integrity="sha384-1NLkwxMO2sOqcq7rQkFBhIAUJtbt8ziLxhVKVgKfFGMEU8pF+GEq5LVogviveup6"
  crossorigin="anonymous"></script>
```

Other SRI values, in case someone overrides the decision:
- d3 7.9.2: `sha384-LxfWGZyh6PaLjBRPf7NWiEYs9Mn0UQ6ZmqbLLZhxlOBBNWF2a2K0Pfc5efkrNnhQ`
- scrollama 3.2.0: `sha384-trt5UkaI73mRdcngswspDe4cRMaS9HcWgFr+IgtdUGBbsS4/9FF7MDIX7xl+O9zI`
- gsap 3.15.1: `sha384-3vCAhD+a3BOliP3QqjQINn6ZWiZxoqu0WFxX5ZQZgqekDZuSb1mJBrrLMmu94H8f`

All of these are UMD or IIFE builds that set globals (`d3`, `rough`, `scrollama`, `gsap`). None needs an ES-module import. Use `defer` on every script and our own files run in order after the libraries.

## The iframe issue (applies to every scrollytelling approach)

- An artifact runs inside an iframe, which is probably cross-origin.
- For an IntersectionObserver with the implicit root (`null`), the spec ignores `rootMargin` when the target is in a cross-origin iframe. So the usual "trigger line at 50%" (`rootMargin: '-50% 0px -50% 0px'`) silently stops working.
- **We tested this** in headless Chrome 158, with the page on `localhost:8731` holding an iframe from `127.0.0.1:8732`:
  - With `root: null`, step 1 stays inactive after its top crosses the line, because no viewport edge is crossed.
  - With `root: document`, every step switches correctly.
- `scrolly.js` therefore uses `root: document`. If the browser rejects that, it falls back to a rAF-throttled scroll listener. The active step is always chosen by geometry.
- Also: `position: sticky` stops working if any ancestor has `overflow: hidden/auto`.

## Snippets (`W/design/snippets/`)

| File | API | What it does |
|---|---|---|
| `scrolly.js` | `Scrolly.create({steps, offset, onStep, onProgress?, root?})` → `{index, refresh, destroy}` | Sticky-graphic steps. `onStep({index, element, direction})`. Adds `.is-active` to the current step and starts in state 0 without any scroll |
| `chart.js` | `BarChart.mount(container, [{label, value}], {title, desc, format, highlight, max, animate})` → `{update(data, {highlight, animate}), destroy}` | SVG drawn at `clientWidth`, redrawn by a ResizeObserver only when the width changes (rAF-coalesced, so it cannot loop). Below 480 px, labels go above the bars. Bars grow in with WAAPI, skipped under reduced motion. Includes `<title>/<desc>` and a screen-reader `<table>` with the numbers. Colours are CSS variables, so `data-theme` needs no JS |
| `ink.js` | `Ink.onView(el)`, `Ink.drawOn(el, {duration, stagger, delay})` → Promise, `Ink.circle(svg, cx, cy, d, {seed})` | Draw-on via `stroke-dasharray` / `stroke-dashoffset` with WAAPI. The dasharray is removed afterwards, so resizing is safe. Under `prefers-reduced-motion` strokes appear at once (`[data-ink=pending]` CSS is also overridden). `circle` uses rough.js if loaded, else a seeded wobbly path |
| `reveal.js` | `Reveal.announce(msg)`, `Reveal.show(el)` → Promise, `Reveal.choiceGame(root, rounds)` | One polite `aria-live` region, created at load. It is cleared and then set a tick later, so a repeated message is read again. The A/B game uses `aria-pressed` and `aria-disabled` (not `disabled`, which would drop keyboard focus) and shows the winner. Focus is not moved |
| `snippets.css` | n/a | Theme variables (placeholder colours), `.sr-only`, sticky layout (mobile first, side by side at ≥ 900 px, `svh` units), chart, ink, reveal, and a global reduced-motion override |
| `demo.html` | open it, or add `#selftest` | Wires all four together. Uses **placeholder data only**, with no project numbers |

### Tests run

- `node --check` passes on all four `.js` files and on the inline script of `demo.html`.
- The `demo.html#selftest` run was driven through the Chrome DevTools Protocol (headless Chrome 158). It passed in 5 setups:
  - 1000×800
  - 360×740 (mobile emulation)
  - 1000×800 with `prefers-reduced-motion: reduce`
  - cross-origin iframe with the default root
  - cross-origin iframe with `root=null`, which failed on purpose as the control case
- What it checked:
  - **Scroll steps:** the step order is 0, 1 (down), 2 (down), then back to 0 (up).
  - **Chart width:** the SVG width equals `clientWidth`. After the box was set to 360 px, the chart redrew at 360 with the narrow label layout, and the screen-reader table has 4 rows.
  - **Ink:** dasharray `354, 354` during the draw and cleared after. Under reduced motion it is never set.
  - **Reveal and game:** the reveal ends at opacity 1, and the live region holds the result sentence. A second click on the same round is ignored, and "Next" appears.
- **With the CDN libraries:** d3 7.9.0 loaded with SRI, and `scaleLinear([0,37]).nice().ticks(5)` = `[0,10,20,30,40]`.
- **rough.js:** `Ink.circle` gives the same `seed`, so the same path. Its `stroke="currentColor"` follows CSS `color`, and `drawOn` resolves at the set duration. The no-library fallback circle is stable and resolves too.
- **Not tested:**
  - Safari and Firefox
  - real screen readers (the aria-live pattern follows the standard practice, but nobody listened to it)
  - the actual claude.ai artifact iframe
