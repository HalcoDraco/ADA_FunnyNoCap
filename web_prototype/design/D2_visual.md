# D2 — Visual language

## Three directions

- **A. Ballot slip.** Pale grey-green voting-form paper, perforation rules, rubber-stamp verdicts in green. It is tidy but bureaucratic, and it hides the drawings.
- **B. Blue pencil (recommended).** Cartoonists rough a drawing in non-photo-blue pencil and then ink over it. The page uses that two-layer logic: a flat **cobalt field** is the sketch layer, **black ink** carries the drawings and data, and one **vermilion** mark is the editor's "this one wins" stroke. The idea comes from the subject's craft but borrows from no publication.
- **C. Highlighter.** Graphite grey paper with a fluorescent marker accent. It is lively, but it drifts toward neon and is hard to make work at night.

**B wins.** It is original, it maps cleanly onto ordinal vote colours (pale → blue → red), and it survives dark mode as "the same desk under a lamp".

## Palette

Roles: **dominant** cobalt, **support** non-photo-blue wash, **sharp accent** vermilion. The background is a cool off-white, not cream.

| Token | Light | Dark | Use |
|---|---|---|---|
| paper | `#F4F6F8` | `#15171B` | page |
| surface | `#FFFFFF` | `#1E2127` | chart panels |
| ink | `#16181C` | `#E9ECF1` | text, strokes |
| ink-soft | `#5A616C` | `#A2A9B4` | secondary text, ticks |
| rule | `#D5DAE1` | `#30353D` | gridlines |
| field (dominant) | `#2F5BD3` | `#2443A8` | hero and full-bleed bands |
| on-field | `#F6F8FB` | `#F1F4FA` | text on field (5.5:1) |
| wash (support) | `#D9E4FA` | `#1D2A4D` | section bands, hover |
| accent | `#E0442A` | `#FF6B4E` | winner mark, 636 highlight |
| accent-text | `#B8321C` | `#FF8A72` | accent text that meets AA |
| card | `#FFFFFF` | `#ECEEF0` | drawing paper, which stays light at night |

**Data colours (used the same way in every chart):**

| Series | Light | Dark |
|---|---|---|
| vote: Unfunny | `#C3CAD3` | `#4A515C` |
| vote: Somewhat funny | `#6F8FE0` | `#7C9CF0` |
| vote: Funny | `#E0442A` | `#FF6B4E` |
| topical / news | `#0F8A7B` | `#3CC2AE` |
| plain | `#6B7079` | `#9AA0A9` |
| uniform cohort (22) | `#16181C` solid | `#E9ECF1` solid |
| adaptive cohort (359) | `#A7B0BC` + 45° hatch | `#6B7380` + 45° hatch |

The vote scale is ordinal (faint → blue → red), so a stacked bar reads left to right as "worse → better" without a legend. Adaptive is always **hatched**, never solid, so the "less trustworthy" cohort looks sketchier even in greyscale.

## Type

- **Display: Shantell Sans 700.** It is hand-lettered, marker-like and fully legible. Titles run 32–52px with line-height 1.05 and letter-spacing -0.01em, in sentence case and never tracked caps.
- **Body: Figtree 400/600.** Body text is 17px desktop / 16px phone, line-height 1.55, with a 64ch measure. Use `font-variant-numeric: tabular-nums` in charts.
- **Quoted captions: Newsreader italic 400** (opsz auto). Set them at 19–21px and centred under the drawing, inside plain quotation marks.
- **Chart annotations: Shantell Sans 400** at 14–15px, in ink-soft, with the accent for the 636 callout.

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,400..700;1,400&family=Newsreader:ital,opsz,wght@1,6..72,400..500&family=Shantell+Sans:ital,wght@0,300..800;1,400&display=swap" rel="stylesheet">
```
(URL checked: returns HTTP 200.)

## Drawings: framing

- Each drawing sits on a **paper card**: a white `--card` panel with 14px padding and a 1.5px ink border.
- The card casts a **hard offset shadow** (`4px 4px 0 var(--ink)`, no blur), so it reads as a sheet pinned on the cobalt field.
- **Rotation:** the hero card turns `-0.8deg` and gallery cards alternate ±0.5deg. Cards inside charts and games are never rotated. Under reduced motion the rotation stays, because it is static.
- The caption sits **under the card on the field or paper**, never on the image, in Newsreader italic.
- In dark mode the card stays light, with `filter: brightness(.92)` on the `img` so the drawing does not glare.

## Texture

- **Paper grain** is CSS only: an inline-SVG `feTurbulence` data-URI on `body::before`, fixed and `pointer-events:none`. Use opacity .05 in light and .07 in dark with `mix-blend-mode: multiply` (`screen` in dark).
- **Ink weights:** 1.5px for borders and axis baselines, 1px for gridlines and ticks, 2px for doodles and annotation arrows (`stroke-linecap: round`). The ink is never thicker than 2.5px.

## Doodles (inline SVG, original, no speech bubbles)

- Doodles use a single-stroke line style: `fill:none; stroke:currentColor; stroke-width:2; stroke-linecap:round`.
- Draw them slightly imperfect, with paths that overshoot their corners by 1–2px.
- They sit on a 24px grid for icons and 64–120px for spot illustrations.
- **Vote stamps:** three mouths, with no face outline: a flat line (Unfunny), a small curve (Somewhat), and an open D-shaped grin (Funny). They take the vote colours.
- **Section divider:** a thin **construction girder** (two rails, rivet dots, zig-zag web), a nod to drawing 636. It replaces numbered headings.
- **Spot doodles:**
  - folded newspaper (topical)
  - ruler (length)
  - two overlapping speech-free cards (originality)
  - pencil with eraser (wording)
  - coin (chance)
  - balance scale (uniform vs adaptive)
  - hand-drawn checkmark and cross (verdicts)

## Motion

| Kind | Where | Spec | Reduced motion |
|---|---|---|---|
| **Ink draw-on** | doodles, chart lines, annotation arrows | `stroke-dashoffset` path length → 0 over 700ms `cubic-bezier(.3,.7,.2,1)`, triggered once by IntersectionObserver | path shown complete |
| **Stamp** | verdicts, game result, vote click | scale 1.18→1 and rotate -6°→-2° over 180ms, then a 1px ink-blot ring fades out | opacity 0→1 over 120ms |
| **Reveal** | caption text, bars | `clip-path: inset(0 100% 0 0)` → `inset(0)` over 450ms, left to right like a pen stroke; bars grow from the baseline | instant, no transform |

Nothing loops. Never use parallax.

## Charts

- **Frame:** no box. The panel is a `--surface` sheet with a 1px `--rule` border and radius 4px.
- **Axes:** the x baseline is 1.5px ink and there is no y-axis line. Ticks are 4px. Tick labels use Figtree 12–13px in ink-soft.
- **Gridlines:** horizontal only, 1px `--rule` with `stroke-dasharray: 2 4`.
- **Labels:** direct labels at the line ends replace legends. If a legend is unavoidable, it uses the three vote stamps.
- **Annotations:** Shantell Sans with a hand-drawn quadratic-curve arrow (2px, small open arrowhead). Use at most two per chart.
- **Drawing 636** is always marked with an accent ring (r=7, 2px). Every other point is ink at 60%.
- **Baselines/chance** (50%) is a dashed ink-soft line, labelled "coin flip" in Shantell.
- **Hatch:** an SVG `<pattern>` of 45° lines, 5px apart, 1px.

## Hero layout

The desktop view at 1240×~800 is a full-bleed cobalt field:

```
┌──────────────────────────────── field #2F5BD3 (full bleed) ────────────────────────────────┐
│                                                                                              │
│   What makes a                              ┌──────────────────────────────────┐            │
│   caption win?          (Shantell 52px)     │ ╱ paper card, -0.8°, hard shadow │            │
│                                             │                                  │            │
│   Five pieces of advice for contestants,    │      drawing 636 (≈560×480)      │  ≈ 50% of  │
│   tested on crowd votes. (Figtree 19px)     │                                  │  viewport  │
│                                             └──────────────────────────────────┘            │
│   [ Play: which caption won? → ]            "caption in Newsreader italic, centred"         │
│    ( ‿ )  ( ◡ )  ( D )  vote stamps                                                          │
│                                                                                              │
├────────────────── girder divider ─────────────────────────────────────────────────────────────┤
│ paper #F4F6F8 ...                                                                            │
```

On a 360px phone, the drawing fills about 45% of a 740px-tall screen:

```
┌──────── field (full bleed) ────────┐
│ What makes a                       │
│ caption win?    (Shantell 34px)    │
│                                    │
│ ┌────────────────────────────────┐ │
│ │ drawing 636, card -0.8°        │ │  ≈ 330×290
│ │                                │ │
│ └────────────────────────────────┘ │
│ "caption, Newsreader 18px"         │
│ Short dek, Figtree 16px            │
│ [ Play: which caption won? ]       │
├──── girder ────────────────────────┤
```

The game button is an outline in on-field colour, 1.5px, radius 999px, and fills vermilion on hover/focus. The visible focus ring is 2px, `--accent` with a 2px offset.

## Ready-to-paste tokens

```css
:root{
  color-scheme: light dark;
  --paper:      light-dark(#F4F6F8,#15171B);
  --surface:    light-dark(#FFFFFF,#1E2127);
  --ink:        light-dark(#16181C,#E9ECF1);
  --ink-soft:   light-dark(#5A616C,#A2A9B4);
  --rule:       light-dark(#D5DAE1,#30353D);
  --field:      light-dark(#2F5BD3,#2443A8);
  --on-field:   light-dark(#F6F8FB,#F1F4FA);
  --wash:       light-dark(#D9E4FA,#1D2A4D);
  --accent:     light-dark(#E0442A,#FF6B4E);
  --accent-text:light-dark(#B8321C,#FF8A72);
  --card:       light-dark(#FFFFFF,#ECEEF0);
  /* data */
  --v-unfunny:  light-dark(#C3CAD3,#4A515C);
  --v-somewhat: light-dark(#6F8FE0,#7C9CF0);
  --v-funny:    light-dark(#E0442A,#FF6B4E);
  --c-topical:  light-dark(#0F8A7B,#3CC2AE);
  --c-plain:    light-dark(#6B7079,#9AA0A9);
  --c-uniform:  light-dark(#16181C,#E9ECF1);
  --c-adaptive: light-dark(#A7B0BC,#6B7380);
  /* type */
  --f-display: "Shantell Sans", "Comic Neue", system-ui, sans-serif;
  --f-body:    "Figtree", system-ui, sans-serif;
  --f-caption: "Newsreader", Georgia, serif;
  --t-title: clamp(32px, 2.2rem + 1.6vw, 52px);
  --t-body:  clamp(16px, 15px + .25vw, 17px);
  --lh-title: 1.05;
  /* ink */
  --w-ink: 1.5px; --w-hair: 1px; --w-doodle: 2px;
  --shadow-card: 4px 4px 0 var(--ink);
  --ease-ink: cubic-bezier(.3,.7,.2,1);
  --grain: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .6 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}
:root[data-theme="light"]{color-scheme:light}
:root[data-theme="dark"]{color-scheme:dark}
body{background:var(--paper);color:var(--ink);font:400 var(--t-body)/1.55 var(--f-body)}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:100;
  background:var(--grain);opacity:.05;mix-blend-mode:multiply}
:root[data-theme="dark"] body::before{opacity:.07;mix-blend-mode:screen}
:root[data-theme="dark"] .card img{filter:brightness(.92)}
@media (prefers-reduced-motion: reduce){
  *,*::before,*::after{animation-duration:1ms!important;animation-iteration-count:1!important;transition-duration:1ms!important}
  .draw path{stroke-dashoffset:0!important}
}
```

