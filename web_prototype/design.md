# design.md: final build spec (synthesis of D1, D2, D3, T1, T2, T3)

This is the binding spec for builders B1–B5. Where it conflicts with a D/T file, this file wins.

- Script and numbers: `story.md` and `facts.json`, both by A10.
- Visual tokens: `design/D2_visual.md`. Take them verbatim.
- Components: `design/D3_components.md`, as amended below.
- Rules: `design/T1_skills.md` (checklist), `design/T2_libraries.md` and `design/snippets/` (reuse), `design/T3_testing.md` (run before each hand-off).

## 1. Concept
- **Title:** "What makes a caption win?"
- **Dek:** exactly the subtitle in `story.md`: "Four pieces of advice every caption contestant hears, tested on the crowd's own votes." (No numbers in the dek; D2's "Five pieces of advice" is superseded.)
- **Reader:** a contestant.
- **Running device:** drawing 636 (the Grim Reaper on a construction beam). Every finding is shown first on 636 and then zooms out to all pools, with the 636 dot always ringed in the accent colour.
- **Game:** the page opens with the caption duel and closes with the game against the Model and the Coin.
- **Five characters, each with one fixed colour in prose and charts:**
  - You: accent;
  - the Crowd: the vote colours;
  - the Model: ink;
  - the Coin: ink-soft, dashed;
  - 636, the Reaper: accent ring.
- **Visual direction: "Blue pencil"** (D2-B).
  - Cobalt field `#2F5BD3`, ink, and a vermilion accent `#E0442A`.
  - Paper is the cool off-white `#F4F6F8`; no cream.
  - Fonts: Shantell Sans for display, Figtree for body. **Captions are NOT set as centred serif italics under the drawing** (that would imitate the magazine look; W2). Instead each caption is a **"caption slip"**: a small white entry card, left-aligned, Figtree 500 at 18–20px, with a thin cobalt left rule and the three vote stamps or vote bars beneath. Newsreader is dropped.
  - Drawings sit on white paper cards with a 1.5px ink border, a hard 4px shadow and −0.8° rotation.
  - Sections are separated by a girder divider, never by numbers.

## 2. Binding rules (from T1 and the artifact guide)
1. **Everything is readable at load.** Scroll and animation only enhance. No content is hidden until scrolled, and every state is reachable with buttons.
2. **No theme switch.** Honour `data-theme` on `:root` (light, dark or absent) through `light-dark()` plus the D2 overrides.
3. **Allowed hosts.** Fonts come from `fonts.googleapis.com` and `fonts.gstatic.com` only. Libraries come only from cdnjs or jsdelivr, pinned. **Default: no library.** d3 7.9.0 from cdnjs is allowed only if a scene truly needs it (B3 may need it for the beeswarm; ask B1). No scrollama, GSAP or roughViz.
4. **Scrolly.** Use `design/snippets/scrolly.js` (IntersectionObserver with `root: document`, which works in a cross-origin iframe). Nothing is sticky at ≤600px.
5. **Script safety.**
   - All JS goes last in `<body>`, each scene wrapped in its own `{ }` block with try/catch, so one scene's error cannot blank the others.
   - Declare before use; name every observer.
   - Write data values as text (`textContent`), never as markup.
6. **Layout and access.**
   - 44px targets, 16px inputs, visible focus (2px accent, 2px offset).
   - Under `prefers-reduced-motion` every state change is instant.
   - Nothing widens a 360px screen: `min-width:0` and `minmax(0,1fr)`.
   - Every chart has an `aria-label` plus a visually hidden table or sentence.
7. **Banned.** No alert, confirm, prompt or print, no downloads, no `window.open`, no external fetch, no localStorage dependency (memory only).
8. **Meta tags.** `<title>What makes a caption win?</title>`, then `<meta name="claude:search" content="…">`, 2–4 plain sentences under 600 characters.
9. **No New Yorker branding imitation.** Name the contest only as a fact: once in the scene 0 intro (coordinator decision 4, as in story.md) and in the data credits (scene 12). No fonts, masthead, logo or caption look of the magazine. *(Amended 14 Dec, B1 final pass.)*

## 3. Numbers: never typed by hand
- Builders write scene HTML with `{{fact_id}}` placeholders, exactly as in `story.md`.
- `site/build.py` (B1) replaces each placeholder with `facts.json[id].display` wrapped in `<span class="fact" data-fact="id">`.
  - Unknown id → the build FAILS.
  - The numbers are therefore in the static HTML (no JS needed), with provenance attached.
- JS that needs numbers reads them from the data JSON files, or from a `facts.min.json` that `build.py` emits with only the ids used.
- Clicking or focusing a `.fact` opens a small provenance popover (scene 12 component), showing label, source file, locator, branch and post hoc. The popover is built by B1 as a global feature.
- Chart axes and labels computed from the data JSON are fine. Literal numbers in prose, captions or labels are NOT.

## 4. File layout (under `W/site/`)
```
site/build.py                → assembles dist/
site/src/base.html           (B1: head, tokens CSS, nav, popover, footer, global JS helpers)
site/src/base.css, base.js   (B1)
site/src/scenes/s00.html, s00.css, s00.js … s12.*   (one owner each, see section 5)
site/dist/index.html         (built: base + scenes inlined, CSS and JS inlined, ordered)
site/dist/data/*.json        (copied from W/assets/data: only the files used)
site/dist/img/*.jpg          (copied from W/assets/img: only the files used)
site/NOTES.md                (shared log: decisions, requests between builders, review notes)
```
- **Global helpers in `base.js`, exposed as `window.CW`:**
  - `CW.data(name)` returns a promise with the parsed JSON from `data/<name>.json`, cached;
  - `CW.fact(id)`;
  - `CW.reader`, the shared reader-score state;
  - `CW.onVisible(el, fn)`;
  - `CW.reduced`, a boolean;
  - `CW.announce(el, text)`;
  - `CW.svg(tag, attrs)`.

  Scenes use only these helpers plus their own code.
- **Data must be inline for the artifact frame.** `fetch()` of the artifact's own relative files is allowed, so data stays in `data/*.json`. If any problem appears in testing, `build.py --inline` embeds the JSON as `<script type="application/json" id="d-name">` instead.
- **Total weight:**
  - images ≤ 1.2 MB;
  - data ≤ 700 KB, so trim `similarity_636`, `ext_timeline`, `length_by_pool` and `rho_by_pool` to the fields used;
  - HTML ≤ 250 KB. *(Amended 14 Dec, G3: accepted at about 420 KB, 98 KB gzipped, after CSS/JS minification. The rest is the scene code and the no-JS provenance index in scene 12, which we keep; the artifact cap is 16 MiB.)*

## 5. Scenes, owners and amended components

| Scene | Owner | Component (D3) | Amendments |
|---|---|---|---|
| Nav, hero frame, popover, reader badge, footer | B1 | base | Sticky top nav: one row of section links, scrollable on phone. The reader badge reads "Your calls x/4 · Game x/7". |
| 0 Duel | B2 | Caption duel | Four rounds from `game_pairs.hook_pairs`, with drawing thumbnails. |
| 1 Hero 636 | B2 | Hero + histogram | Drop the "caption rain". Show the 636 card large (35–55% of the first screen), the vote histogram, and a "Draw a random caption" button that pins a filtered caption from `similarity_636`. It needs a profanity and gibberish filter: a wordlist plus a rule of at least 3 letters per word on average. |
| 2 Four questions | B2 | Prediction cards | As D3. |
| 3 Mini contest | B2 | Mini contest | As D3. |
| 4 Trust the data | B3 | Spotlight | As D3. The 381 strip of exposure ρ is optional if the field is missing. |
| 5 Keep it short | B3 | 381-dot strip with guess-first | As D3. |
| 6 Be original | B3 | Similarity cloud → beeswarm | **SVG, not canvas** (600 points is fine). Keep the twist: the gain comes from avoiding isolation and garble, and the top captions sit mid-density. The image-fit aside uses the 635 card. Mark TF-IDF per-pool values "website recomputation". |
| 7 Wording | B4 | Families + "!" duel + coefficient dots + R² sliver | As D3. |
| 8 Game vs model | B4 | Game + scoreboard | 7 pairs, plus a "photo finish" stamp. You x/7 with an interval, Model 53.8%, Coin 50%. |
| 9 News | B5 | 22-contest timeline + split meter + Magnify + stamps | Stamp values come ONLY from `ch3_checks.json` and facts. Attention ρ goes in the text, with its "fragile" caveat. |
| 10 Extension | B5 | Timeline 2016–2024 + COVID toggle (post hoc) + finalist ink dots | A ribbon reads "Extension · 2016–2024 · different voting regimes". Contests with a null gap are drawn hollow. |
| 11 Verdicts | B5 | Verdict board | Four flip cards plus You vs Model vs Coin. The text comes from `story.md`. |
| 12 Sources and team | B1 | Methods accordion, data credits, team, AI disclosure verbatim, facts table (no-JS) | — |

## 5b. Content safety
- Caption text shown at random must come only from allowlisted entries (`similarity_636_safe.json`, `allowlisted: true`). Never display raw caption text from other files except the hand-picked captions already quoted in story.md or game/family/wording JSONs.

## 6. Collaboration protocol
- Each builder owns only its own `s*.{html,css,js}`. Only B1 edits `base.*` and `build.py`. Requests to B1 go via SendMessage plus a line in `site/NOTES.md`.
- CSS is scene-scoped: every rule starts with `#sNN`. Global tokens live in `base.css` only.
- Before hand-off, each builder runs `python site/build.py` and then `bash design/test/check.sh site/dist index.html design/test/shots/<builder>`. It reviews its screenshots (Read the PNGs) at 360 and 1240, light and dark.
- **Peer review rotation:** B2→B3, B3→B4, B4→B5, B5→B2. Each reviews the other's scene in screenshots and writes notes in NOTES.md; B1 reviews the whole page.
- **Gate G3:** validators W1–W3 review the build. Blocking issues are fixed and the build is re-run until it is clean.

## 7. Binding amendments from validation (G1/G2)
- **All BLOCKING and IMPORTANT items in `validation/W3_G2.md` and `validation/W2_G1.md` are binding**, including:
  - one `<script>` per scene, each checked with `node --check` in `build.py`;
  - no external library, by default: use the 20-line beeswarm;
  - the `--card-ink` and `--card-shadow` tokens for dark mode, plus the hero contrast tokens;
  - map image paths to `img/uniform/<id>.jpg`;
  - "plain" is light grey, for colour-blind safety; dashes are used for the coin line only;
  - nothing is sticky at ≤600px, and inactive steps are not faded below 4.5:1;
  - each `.fact` is a focusable button only inside the provenance index (scene 12); in prose it is a `<span>` with a hover/long-press popover, so there are not 138 tab stops;
    *(G3 note: W2 M6 asked for focusable prose facts; kept as `tabindex="-1"` by this rule. Keyboard path: each scene's "Sources for this section" list, and the scene-12 index buttons, which open the same popover and move focus into it.)*
  - the `build.py` rules: `{{id|raw}}` in attributes, escaping, checking JS-used ids, inlining `facts.min.json`, and a lint for hand-typed digits in prose.
- **The trimmed data and fonts from W3_G2 apply.** B1 writes `site/tools/trim_data.py`, which produces `dist/data/*.json` with only the fields used.
- **The fact source of truth is `W/facts.json`, and the script is `W/story.md`.** Where A10's pending text fixes land, take the newest version.
