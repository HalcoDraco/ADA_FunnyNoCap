# T3: Local test workflow (no installs)

This workflow uses only tools already on the machine: node v26 (`/opt/homebrew/bin/node`), the `ada` Python (stdlib only), and Google Chrome at `/Applications/Google Chrome 2.app`. W means `/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact`.

## 1. Quick start

```bash
cd /Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact/design/test
bash check.sh                                     # checks W/site/index.html, writes shots/
bash check.sh ../../site index.html shots/me-b2   # explicit form; use your OWN out dir when agents run in parallel
STATIC_ONLY=1 bash check.sh                       # about 1 s: syntax, hosts and forbidden calls only
RUNS="360:dark:top" NO_STATIC=1 bash check.sh     # one quick render
FOCUS='#scene-9' RUNS="360:light 1240:dark" bash check.sh   # shoot one scene only
```

- Exit code 0 means PASS. 1 means at least one FAIL or ERROR. Warnings never fail the check.
- The default 5 runs on the dummy page take about 20 s.
- Look at a render with the Read tool. It opens PNGs, for example `Read W/design/test/shots/w360_dark_00_y0.png`. Read every tile of a scene you changed, in both themes, before you call it done. `report.json` in the out dir holds every message, the layout probe and the shot names per run.

Files in `W/design/test/`:

| file | role |
|---|---|
| `check.sh` | Driver. Runs the static checks, starts the server on a free port, runs Chrome, and kills the server on exit. |
| `static_check.py` | Source-level checks (S1 to S4 below). |
| `serve.py` | Stdlib static server on 127.0.0.1. It sends a CSP header like the artifact's. |
| `run_chrome.mjs` | Headless Chrome driven over the DevTools Protocol. It uses node's built-in WebSocket and no npm packages. It handles runtime errors, network, layout and screenshots. |
| `dummy/index.html`, `dummy/bad.html` | Self-test pages. `index` must PASS. `bad` must FAIL on about 20 planted faults. |
| `shots/` | Default output: PNG tiles and `report.json`. Old PNGs for a run name are deleted on each run. |

## 2. What each check does

### Static checks (`static_check.py`, step a, e, f)

- **S1 syntax.**
  - Inline `<script>` blocks are extracted to the scratchpad and run through `node --check`. Classic scripts are checked as `.js`, `type=module` as `.mjs`.
  - Inline `on*=""` handler attributes are wrapped in a function and checked the same way.
  - Every local `*.js`/`*.mjs` under the site dir is checked. Every `*.json` is parsed. Inline JSON, ld+json and importmap blocks are parsed too.
  - Error lines are relative to the script. HTML line = script start line + N - 1, and the message prints the start line.
- **S2 hosts (FAIL).**
  - Covers every `<script src>`, `<link rel=stylesheet|preload|modulepreload|icon>`, CSS `@import` and remote CSS `url()`.
  - Each must be on the allow list: `cdnjs.cloudflare.com`, `cdn.jsdelivr.net/npm/`, `fonts.googleapis.com`, `fonts.gstatic.com` or `unpkg.com`.
  - `unpkg.com` passes with a WARN, because BRIEF.md names only cdnjs and jsdelivr.
  - It also WARNs on CDN URLs not pinned to an exact `x.y.z`, and on remote `<img>`, `<video>` or `<iframe>` sources (the artifact blocks remote media).
- **S3 forbidden calls (FAIL).**
  - Looks for `alert(`, `confirm(`, `prompt(`, `print()`, and `window.` / `self.` / `globalThis.` / `top.` / `parent.` followed by `alert|confirm|prompt|print(`.
  - Comments and string contents are stripped first, so prose such as "please confirm (...)" is not flagged.
- **S4 warnings.**
  - `<a download>`, `.download=`, `window.open`, clipboard reads, geolocation and service workers.
  - Web storage use with no `try` anywhere in the chunk.
  - `fetch`/XHR to an absolute URL, and absolute URLs in scripts to non-allowed hosts.
  - A missing `<meta viewport>`, `<title>` or `<meta name="claude:search">`.
  - These FAIL rather than WARN: a file not starting with `<!DOCTYPE html>`, a file over 16 MiB, and AVIF/HEIC/M4A files.

### Server (`serve.py`, step b)

- Serves the site dir over `http://127.0.0.1:<free port>/`, so `fetch('data/x.json')` works. It does not work over `file://`.
- It sends `Cache-Control: no-store` and a Content-Security-Policy that approximates the artifact frame:
  - `script-src`: self, inline, cdnjs, jsdelivr/npm, unpkg.
  - `style-src`: adds fonts.googleapis.
  - `font-src`: fonts.gstatic and the CDNs.
  - `img-src`: self, data: and blob: only.
  - `connect-src`: self only.
- With the CSP on, a disallowed library, a remote image or an external `fetch` fails locally the way it fails in claude.ai. Chrome logs the violation and the runner reports it. Set `NO_CSP=1` to switch it off.
- Manual use, for example to look in Safari: `python -I serve.py ../../site 8000`, then `open -a Safari http://127.0.0.1:8000/`. Stop it with Ctrl-C.

### Browser runs (`run_chrome.mjs`, steps c and d)

The runner launches one headless Chrome with a throw-away profile at `scratchpad/chrome-prof/t3check-XXXX`, which it deletes afterwards. For each run spec it opens a fresh tab and does the following.

1. **Emulation.**
   - Viewport: width × 780 (phone, `mobile:true` and touch) or width × 900 (desktop).
   - `prefers-color-scheme` and `prefers-reduced-motion`, set through `Emulation.setEmulatedMedia`.
   - A script injected before any page script:
     - sets `<html data-theme=light|dark>`, as the claude.ai viewer does;
     - replaces `alert/confirm/prompt/print` with a `console.error("[check] BLOCKED ...")`, which counts as an ERROR and keeps headless from hanging;
     - with the `nostore` flag, makes `localStorage`, `sessionStorage` and `indexedDB` throw `SecurityError`.
2. **Load.** Waits for the load event and for the network to stay idle for 0.5 s, then for `SETTLE_MS`. It then scrolls the page top to bottom in 0.7-screen steps, which fires IntersectionObserver and scrollytelling steps, and returns to the top.
3. **ERRORs (fail):**
   - `console.error` and `console.assert`;
   - uncaught exceptions, with url:line:col;
   - browser log errors such as CSP violations and the Fetch API refusing to connect;
   - HTTP status ≥ 400 (except `/favicon.ico`);
   - failed loads, including those blocked by CSP;
   - any request to a host that is not same-origin and not on the allow list, which also catches scripts injected at runtime;
   - JS dialogs;
   - horizontal scroll (`scrollWidth > clientWidth`);
   - broken `<img>`.
4. **warns:**
   - `console.warn` and aborted loads;
   - elements sticking out past the viewport but not clipped by a scrolling or clipping ancestor. `overflow-x:clip` on `body` hides these from the scroll check, so they are listed here. SVG marks are judged by their `<svg>` box.
   - text under 12 px.
5. **Screenshots.**
   - Viewport-sized tiles: scroll to `i × innerHeight`, wait 350 ms, capture. Files are named `w360_dark_03_y2340.png`, meaning run, tile index and scrollY.
   - Sticky and fixed elements appear as a reader would see them.
   - `FOCUS='css selector'` takes one shot per matching element, scrolled to the top.
   - `FULL=1` adds one full-page PNG.
6. Each distinct message is printed once across runs. Later runs only say "(N message(s) same as an earlier run)". Everything is in `report.json`.

Default `RUNS="360:light 360:dark 1240:light 1240:dark 360:none-dark:rm:nostore:top"`.

- Run spec format: `width:theme[:flags]`.
- Themes:
  - `light`/`dark` set the attribute and the OS preference;
  - `none-light`/`none-dark` set no `data-theme`, only the OS preference. The viewer may set nothing, so all three must read well.
- Flags:
  - `rm`: reduced motion;
  - `nostore`: storage throws;
  - `top`: first tile only;
  - `notiles`: no screenshots.

Other env vars:

| variable | effect |
|---|---|
| `VH` | viewport height |
| `DPR` | pixel ratio. `DPR=2` gives sharper phone shots. |
| `MAX_TILES` | default 40 |
| `SETTLE_MS` | default 1200 |
| `DUMP_DOM=1` | writes `<run>.dom.html`, the DOM after scripts ran |
| `TIMEOUT_S` | watchdog, default 300 s. When it fires, Chrome is killed. |
| `CHROME`, `NODE`, `PY` | binary paths |

## 3. Verified on the dummy pages (14 Dec)

- **`dummy/index.html` PASSES all 5 runs.** It uses:
  - Google Font;
  - d3 7.9.0 from jsdelivr (`d3.version` shows 7.9.0);
  - `fetch('data.json')`;
  - an SVG image;
  - IO reveals;
  - `light-dark()` theme. Body bg is white for light and `rgb(16,25,30)` for dark and for none-dark.
  - The probe confirms `reduced-motion=true` and `data-theme=null` in the last run.
- **`dummy/bad.html` FAILS as it should.**
  - Static FAILs: code.jquery.com host, `alert(`, `confirm(`, `let x = ;` syntax error, broken `onclick`.
  - Static WARNs: unpinned katex URL, remote img, external fetch, missing claude:search.
  - Runtime ERRORs: three CSP blocks (script, img, connect), 404s for jpg/json/module, `console.error`, two uncaught errors, the BLOCKED confirm, a 908 px-wide page at 360, two broken images.
  - The comment `// alert("...")` and the prose string "please confirm (...)" were correctly NOT flagged.
- **Smoke test.** A read-only run on `design/snippets/demo.html` found 0 errors. It warned once for 11 px SVG axis text.

## 4. Manual one-liners (investigated; the scripts above are preferred)

```bash
C="/Applications/Google Chrome 2.app/Contents/MacOS/Google Chrome"
P=/private/tmp/claude-501/-Users-zhiqian-Desktop-Master-Class-ADA-Project/e1d8557d-0a9f-4f77-83ef-a009d55ad048/scratchpad/chrome-prof/manual
"$C" --headless=new --user-data-dir=$P --hide-scrollbars --window-size=360,2000 --screenshot=/path/out.png http://127.0.0.1:PORT/
"$C" --headless=new --user-data-dir=$P --force-dark-mode --window-size=1240,2000 --screenshot=/path/dark.png http://127.0.0.1:PORT/
"$C" --headless=new --user-data-dir=$P --virtual-time-budget=3000 --dump-dom http://127.0.0.1:PORT/ > dom.html
"$C" --headless=new --user-data-dir=$P --enable-logging=stderr --v=0 --virtual-time-budget=3000 --dump-dom URL 2>&1 >/dev/null | grep CONSOLE
```

- All four work.
  - `--force-dark-mode` does switch `prefers-color-scheme` to dark: the body bg was dark.
  - `--dump-dom` with `--virtual-time-budget` shows the DOM after fetch and scripts ran.
  - `--enable-logging=stderr --v=0` prints console messages, CSP violations and uncaught errors as `INFO:CONSOLE` lines.
- The CLI has limits:
  - It cannot set `data-theme` or reduced motion.
  - Its screenshot is one window-sized image that does not run IntersectionObserver steps.
  - **It hangs forever when the page calls `confirm()` or `alert()`.** This happened with `bad.html`, and that Chrome had to be killed. The CDP runner avoids this because it overrides the dialogs.

## 5. Limitations (read before trusting a PASS)

- **The local frame only approximates the claude.ai frame.**
  - The real frame is sandboxed and may have a different origin.
  - The CSP here is the team's strict list. The real CSP also allows `code.jquery.com`, `cdn.plot.ly`, `cdn.tailwindcss.com` and jsdelivr `/pyodide/` and `/gh/python-visualization/`. We fail those on purpose, per BRIEF.
  - `'unsafe-eval'` is allowed here. It is not known whether claude.ai allows it.
  - Downloads, clipboard and `window.open` are only static WARNs, not emulated.
  - Final proof is a private publish and a look in claude.ai.
- **Only Chrome (Blink) is tested.**
  - Safari/WebKit differences are not caught: `light-dark()` needs Safari 17.5+, and `overflow-x:clip`, `color-mix()` and scroll-snap quirks may differ.
  - Safari cannot be driven headless without enabling Remote Automation, which needs the user. Use `serve.py` and `open -a Safari URL` for a manual look.
- **The static greps are heuristics.**
  - Indirect calls (`window['alert']`, `const a = alert; a()`) are missed by S3. They are still caught at runtime by the override, but only if that code path runs during load or scroll.
  - Code paths that need a click (game buttons, toggles) are not exercised. Test them by hand, or call them through `FOCUS` plus a temporary test hook in your own copy.
  - String stripping is crude. Regex literals containing quotes can confuse it and cause a false FAIL or a miss. Check by hand when a FAIL looks wrong.
- **Screenshots.**
  - Tiles are taken 350 ms after scrolling. CSS transitions longer than that may be caught mid-way. Use a run with `rm` to get settled frames, which also tests that reduced motion really disables the animation.
  - Canvas and WebGL render in headless, but GPU effects may differ.
  - `FULL=1` resizes the viewport to the page height, so `vh`/`svh` sections look stretched. Trust the tiles.
- **Layout probe.** The overflow, broken-image and small-text checks run once, at the top after the full scroll, at each width. They miss problems that appear only mid-interaction.
- **Network.** CDN and Google Fonts loads need internet. Offline, they show up as failed loads, which are real ERRORs locally but false alarms for the page.
- **Shared machine.**
  - Give each agent its own OUT dir. Two agents writing the same `shots/` will overwrite each other's tiles.
  - Each run uses its own Chrome profile and a free port, so parallel runs do not collide otherwise.
  - The laptop has 8 GB. Do not run more than 2 checks at once.
- **Cleanup.** Chrome and the server are killed on normal exit, on Ctrl-C and by the watchdog. If a run is killed with SIGKILL, remove the leftovers with `pkill -f 'chrome-prof/t3check-'` and `pkill -f 'test/serve.py'`. That matches only processes this workflow started, not the user's own Chrome.
