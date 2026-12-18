// Headless Chrome runner over the DevTools Protocol (node >= 22 global WebSocket, no npm).
//
// Usage: node run_chrome.mjs URL OUT_DIR
// Env:
//   CHROME      Chrome binary (default: /Applications/Google Chrome 2.app/.../Google Chrome)
//   PROF_ROOT   parent dir for the throw-away user-data-dir (a unique subdir is made and deleted)
//   RUNS        space-separated run specs  width:theme[:flag...]
//               theme = light | dark          (sets <html data-theme> AND prefers-color-scheme)
//                     | none-light | none-dark (no data-theme, only the OS preference)
//               The page is light only (OV-59a): it ignores both, so a dark run must look like a light one.
//               flags = rm      prefers-reduced-motion: reduce
//                       nostore localStorage/sessionStorage/indexedDB throw (sandbox-like)
//                       top     only the first screenshot tile
//                       notiles no screenshots (errors only)
//               default: "360:light 1240:light 360:none-dark:rm:nostore:top"
//   VH          viewport height override (default 780 for width < 600, else 900)
//   DPR         device pixel ratio (default 1)
//   MAX_TILES   max viewport-sized screenshot tiles per run (default 40)
//   FOCUS       CSS selector; if set, take one shot per matching element (scrolled to top)
//               instead of whole-page tiles, e.g. FOCUS='#scene-5, #scene-6'
//   FULL=1      also save one full-page PNG (captureBeyondViewport; distorts vh units)
//   DUMP_DOM=1  save the final DOM (after scripts ran) as OUT_DIR/<run>.dom.html
//   SETTLE_MS   wait after load before checks (default 1200)
//   CLICKS      if set, click every visible <button> in <main> once and report errors (W3 T-4)
//   TIMEOUT_S   watchdog for the whole runner (default 300); Chrome is killed when it fires
//
// Exit 1 if any run has a console error, uncaught exception, failed / 4xx-5xx resource,
// CSP violation, request to a non-allowed host, or a JS dialog / print attempt.

import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const [URL_, OUT] = process.argv.slice(2);
if (!URL_ || !OUT) { console.error('usage: node run_chrome.mjs URL OUT_DIR'); process.exit(2); }
const CHROME = process.env.CHROME || '/Applications/Google Chrome 2.app/Contents/MacOS/Google Chrome';
const PROF_ROOT = process.env.PROF_ROOT || path.join(OUT, '.chrome-prof');
const RUNS = (process.env.RUNS || '360:light 1240:light 360:none-dark:rm:nostore:top').trim().split(/\s+/);
const DPR = +(process.env.DPR || 1);
const MAX_TILES = +(process.env.MAX_TILES || 40);
const SETTLE = +(process.env.SETTLE_MS || 1200);
const ALLOWED = [['cdnjs.cloudflare.com', '/'], ['cdn.jsdelivr.net', '/npm/'], ['fonts.googleapis.com', '/'],
  ['fonts.gstatic.com', '/'], ['unpkg.com', '/']];
const sleep = ms => new Promise(r => setTimeout(r, ms));
const pageOrigin = new URL(URL_).origin;

fs.mkdirSync(OUT, { recursive: true });
fs.mkdirSync(PROF_ROOT, { recursive: true });
const prof = fs.mkdtempSync(path.join(PROF_ROOT, 't3check-'));

// ---------- launch Chrome ----------
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`,
  '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync',
  '--disable-component-update', '--disable-background-networking', '--hide-scrollbars',
  '--mute-audio', '--force-color-profile=srgb', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let chromeErr = '';
chrome.stderr.on('data', d => { chromeErr = (chromeErr + d).slice(-4000); });
let cleaned = false;
function cleanup() {
  if (cleaned) return; cleaned = true;
  try { chrome.kill('SIGTERM'); } catch {}
  setTimeout(() => { try { chrome.kill('SIGKILL'); } catch {} }, 1500).unref();
}
for (const sig of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(sig, () => { cleanup(); process.exit(130); });
process.on('exit', () => { cleanup(); try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} });

async function devtoolsUrl() {
  const f = path.join(prof, 'DevToolsActivePort');
  for (let i = 0; i < 150; i++) {
    if (fs.existsSync(f)) {
      const [port, p] = fs.readFileSync(f, 'utf8').trim().split('\n');
      if (port && p) return `ws://127.0.0.1:${port}${p}`;
    }
    if (chrome.exitCode !== null) break;
    await sleep(100);
  }
  throw new Error('Chrome did not start:\n' + chromeErr);
}

// ---------- minimal CDP client ----------
class CDP {
  constructor(url) { this.ws = new WebSocket(url); this.id = 0; this.pending = new Map(); this.listeners = new Set(); }
  open() {
    return new Promise((res, rej) => {
      this.ws.onopen = res; this.ws.onerror = e => rej(new Error('websocket error'));
      this.ws.onmessage = e => {
        const m = JSON.parse(e.data);
        if (m.id) {
          const p = this.pending.get(m.id); if (!p) return; this.pending.delete(m.id);
          m.error ? p.rej(new Error(`${p.method}: ${m.error.message}`)) : p.res(m.result);
        } else for (const l of this.listeners) l(m);
      };
    });
  }
  send(method, params = {}, sessionId) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
    return new Promise((res, rej) => this.pending.set(id, { res, rej, method }));
  }
  on(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); }
}

function hostAllowed(u) {
  try {
    const x = new URL(u);
    if (['data:', 'blob:', 'about:', 'chrome:', 'chrome-extension:'].includes(x.protocol)) return true;
    if (x.origin === pageOrigin) return true;
    return ALLOWED.some(([h, p]) => x.hostname === h && x.pathname.startsWith(p));
  } catch { return true; }
}
const short = u => (u && u.startsWith(pageOrigin) ? u.slice(pageOrigin.length) : u || '');

// Injected before any page script.
function prelude({ theme, nostore }) {
  return `(() => {
  const T = ${JSON.stringify(theme)};
  const setT = () => { const d = document.documentElement; if (!d) return false; if (T) d.setAttribute('data-theme', T); return true; };
  if (!setT()) new MutationObserver((m, o) => { if (setT()) o.disconnect(); }).observe(document, { childList: true });
  for (const f of ['alert', 'confirm', 'prompt', 'print'])
    window[f] = function () { console.error('[check] BLOCKED window.' + f + '() was called (ignored in the artifact frame)'); return f === 'confirm' ? false : null; };
  ${nostore ? `for (const k of ['localStorage', 'sessionStorage', 'indexedDB'])
    try { Object.defineProperty(window, k, { configurable: true, get() { throw new DOMException('[check] ' + k + ' denied (sandbox emulation)', 'SecurityError'); } }); } catch (e) {}` : ''}
})();`;
}

const evalJS = async (s, expr) => {
  const r = await s('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error('evaluate failed: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result.value;
};

const SCROLL_THROUGH = `(async () => {
  const el = document.scrollingElement || document.documentElement; let last = -1;
  for (let i = 0; i < 400; i++) {
    window.scrollTo({ top: el.scrollTop + innerHeight * 0.7, behavior: 'instant' });
    await new Promise(r => setTimeout(r, 90));
    if (el.scrollTop === last) break; last = el.scrollTop;
  }
  window.scrollTo({ top: 0, behavior: 'instant' }); await new Promise(r => setTimeout(r, 400));
  return el.scrollHeight;
})()`;

const LAYOUT_PROBE = `(() => {
  const de = document.documentElement, W = de.clientWidth;
  const d = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\\s+/).slice(0, 2).join('.') : '');
  const bad = [];
  for (const el of document.body ? document.body.querySelectorAll('*') : []) {
    const r = el.getBoundingClientRect();
    if (el instanceof SVGElement && el.tagName.toLowerCase() !== 'svg') continue; // judge the <svg> box, not its marks
    if (r.width < 3 || r.height < 1 || (r.right <= W + 1 && r.left >= -1)) continue;
    const cs = getComputedStyle(el); if (cs.position === 'fixed' || cs.visibility === 'hidden') continue;
    let p = el.parentElement, clipped = false;
    while (p && p !== document.body) { if (/(auto|scroll|hidden|clip)/.test(getComputedStyle(p).overflowX)) { clipped = true; break; } p = p.parentElement; }
    if (clipped) continue;
    if (el.parentElement && bad.some(b => b.el.contains(el))) continue;
    bad.push({ el, s: d(el) + ' [' + Math.round(r.left) + '..' + Math.round(r.right) + 'px]' });
  }
  const broken = [...document.images].filter(i => i.complete && i.naturalWidth === 0 && (i.currentSrc || i.src)).map(i => i.currentSrc || i.src);
  const small = new Set();
  for (const el of document.body ? document.body.querySelectorAll('p,li,span,a,td,th,label,figcaption,small,button,text,tspan') : []) {
    if (!el.textContent.trim()) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize); if (fs && fs < 13) small.add(d(el) + ' ' + fs + 'px');
    if (small.size > 6) break;
  }
  // T5: text that stays invisible after a full scroll (opacity 0 / visibility hidden / clipped away)
  const hidden = [];
  const main = document.querySelector('main') || document.body;
  for (const el of main ? main.querySelectorAll('h1,h2,h3,p,li,figcaption,blockquote,td,button,svg') : []) {
    if (!el.textContent.trim() || el.closest('[hidden],[aria-hidden=true],details:not([open]),.sr-only,[inert]')) continue;
    let e = el, why = '';
    while (e && e !== document.body) { const c = getComputedStyle(e);
      if (+c.opacity < 0.05) { why = 'opacity ' + c.opacity; break; }
      if (c.visibility === 'hidden') { why = 'visibility hidden'; break; }
      if (c.clipPath && c.clipPath !== 'none' && c.clipPath.includes('100%')) { why = 'clip-path ' + c.clipPath; break; }
      e = e.parentElement; }
    if (why) { hidden.push(d(el) + ' (' + why + ' on ' + d(e) + ')'); if (hidden.length > 7) break; }
  }
  const nText = (main ? main.innerText : '').length;
  const nFacts = document.querySelectorAll('[data-fact]').length, nSvg = document.querySelectorAll('main svg').length, nImg = document.images.length;
  return { hidden, nText, nFacts, nSvg, nImg, W, scrollWidth: de.scrollWidth, height: de.scrollHeight, overflow: bad.slice(0, 8).map(b => b.s), nOverflow: bad.length,
           broken, small: [...small], theme: de.getAttribute('data-theme'),
           scheme: matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light',
           reduced: matchMedia('(prefers-reduced-motion: reduce)').matches,
           bg: getComputedStyle(document.body || de).backgroundColor, title: document.title };
})()`;

async function runOne(b, spec) {
  const [w, theme = 'light', ...flags] = spec.split(':');
  const [wPart, hPart] = w.split('x');                      // T5: "390x844" sets width AND height
  const width = +wPart, rm = flags.includes('rm'), nostore = flags.includes('nostore'), nojs = flags.includes('nojs');
  const height = +(hPart || process.env.VH || (width < 600 ? 780 : 900));
  const attrTheme = theme.startsWith('none') ? null : theme;
  const scheme = theme.endsWith('dark') ? 'dark' : 'light';
  const tag = `w${width}_${theme}${flags.filter(f => ['rm', 'nostore', 'nojs'].includes(f)).map(f => '_' + f).join('')}`;
  const R = { run: tag, errors: [], warnings: [], requests: 0, shots: [] };

  const { targetId } = await b.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await b.send('Target.attachToTarget', { targetId, flatten: true });
  const s = (m, p) => b.send(m, p, sessionId);
  const inflight = new Map(); let lastNet = Date.now(); let loaded = false;
  const reqs = new Map();
  const off = b.on(m => {
    if (m.sessionId !== sessionId) return;
    const p = m.params || {};
    switch (m.method) {
      case 'Runtime.consoleAPICalled': {
        const text = (p.args || []).map(a => a.value ?? a.description ?? a.unserializableValue ?? a.type).join(' ');
        const fr = p.stackTrace?.callFrames?.[0]; const at = fr ? ` (${short(fr.url)}:${fr.lineNumber + 1})` : '';
        if (p.type === 'error' || p.type === 'assert') R.errors.push(`console.${p.type}: ${text}${at}`);
        else if (p.type === 'warning') R.warnings.push(`console.warn: ${text}${at}`);
        break;
      }
      case 'Runtime.exceptionThrown': {
        const d = p.exceptionDetails;
        R.errors.push(`uncaught: ${d.exception?.description?.split('\n').slice(0, 3).join(' | ') || d.text} (${short(d.url)}:${d.lineNumber + 1}:${d.columnNumber + 1})`);
        break;
      }
      case 'Log.entryAdded': {
        const e = p.entry;
        if (e.source === 'network' && /Failed to load resource/.test(e.text)) break; // reported via Network.*
        const line = `${e.source}: ${e.text}${e.url ? ' (' + short(e.url) + (e.lineNumber != null ? ':' + (e.lineNumber + 1) : '') + ')' : ''}`;
        if (e.level === 'error') R.errors.push(line); else if (e.level === 'warning') R.warnings.push(line);
        break;
      }
      case 'Network.requestWillBeSent':
        R.requests++; inflight.set(p.requestId, p.request.url); reqs.set(p.requestId, p.request.url); lastNet = Date.now();
        if (!hostAllowed(p.request.url)) R.errors.push(`request to non-allowed host: ${p.request.url}`);
        break;
      case 'Network.responseReceived':
        if (p.response.status >= 400 && !/\/favicon\.ico$/.test(p.response.url)) R.errors.push(`HTTP ${p.response.status}: ${short(p.response.url)}`);
        break;
      case 'Network.loadingFinished':
        inflight.delete(p.requestId); lastNet = Date.now(); break;
      case 'Network.loadingFailed': {
        inflight.delete(p.requestId); lastNet = Date.now();
        const u = short(reqs.get(p.requestId));
        const why = p.blockedReason ? `blocked (${p.blockedReason})` : p.errorText;
        if (p.canceled || p.errorText === 'net::ERR_ABORTED') R.warnings.push(`load aborted: ${u}`);
        else R.errors.push(`failed load: ${u} -> ${why}`);
        break;
      }
      case 'Page.loadEventFired': loaded = true; break;
      case 'Page.javascriptDialogOpening':
        R.errors.push(`JS dialog opened: ${p.type} "${p.message}"`);
        s('Page.handleJavaScriptDialog', { accept: false }).catch(() => {});
        break;
    }
  });

  try {
    await Promise.all(['Page.enable', 'Runtime.enable', 'Log.enable', 'Network.enable'].map(x => s(x)));
    await s('Network.setCacheDisabled', { cacheDisabled: true });
    await s('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: DPR, mobile: width < 600 });
    if (width < 600) await s('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
    await s('Emulation.setEmulatedMedia', { media: 'screen', features: [
      { name: 'prefers-color-scheme', value: scheme },
      { name: 'prefers-reduced-motion', value: rm ? 'reduce' : 'no-preference' }] });
    await s('Page.addScriptToEvaluateOnNewDocument', { source: prelude({ theme: attrTheme, nostore }) });
    if (nojs) await s('Emulation.setScriptExecutionDisabled', { value: true });   // T5: page scripts off
    const nav = await s('Page.navigate', { url: URL_ });
    if (nav.errorText) throw new Error('navigation failed: ' + nav.errorText);
    const t0 = Date.now();
    while (!loaded && Date.now() - t0 < 20000) await sleep(50);
    if (!loaded) R.errors.push('load event did not fire within 20 s');
    while ((inflight.size || Date.now() - lastNet < 500) && Date.now() - t0 < 25000) await sleep(100);
    await sleep(SETTLE);
    // T5: with JS off, promises/timers in the page never run, so scroll from node with sync evaluates
    const syncScroll = async y => { await evalJS(s, `window.scrollTo(0, ${y}); 0`); await sleep(120); return evalJS(s, 'Math.round(scrollY)'); };
    if (nojs) { let last = -1; for (let i = 0; i < 400; i++) { const y = await syncScroll((i + 1) * Math.round(height * 0.7)); if (y === last) break; last = y; } await syncScroll(0); }
    else await evalJS(s, SCROLL_THROUGH);            // trigger IntersectionObserver / lazy content
    while (inflight.size && Date.now() - t0 < 30000) await sleep(100);
    await sleep(300);
    const L = await evalJS(s, LAYOUT_PROBE);
    R.layout = L;
    if (process.env.POST_EVAL) R.warnings.push('POST_EVAL: ' + JSON.stringify(await evalJS(s, process.env.POST_EVAL)));   // I3 probe hook
    if (L.scrollWidth > L.W) R.errors.push(`horizontal scroll: page is ${L.scrollWidth}px wide in a ${L.W}px viewport`);
    if (L.nOverflow) R.warnings.push(`${L.nOverflow} element(s) stick out past the ${L.W}px viewport (maybe hidden by overflow-x:clip on body): ${L.overflow.join(', ')}`);
    for (const u of L.broken) R.errors.push(`broken <img>: ${short(u)}`);
    // W3 T-2: the page must not hardcode data-theme; the probe must see exactly what was requested
    if (nojs) R.warnings.push(`nojs: ${L.nText} chars of text in <main>, ${L.nFacts} fact span(s), ${L.nSvg} svg, ${L.nImg} img`);
    for (const h of L.hidden) (nojs || rm ? R.errors : R.warnings).push(`text hidden at rest (${nojs ? 'JS off' : rm ? 'reduced motion' : 'after scroll'}): ${h}`);
    if (!nojs && (L.theme || null) !== attrTheme) R.errors.push(`data-theme is ${JSON.stringify(L.theme)} but the run asked for ${JSON.stringify(attrTheme)} (do not hardcode data-theme)`);
    // W3 T-4: CLICKS=1 clicks every visible, enabled <button> once (DOM order) and collects errors
    if (process.env.CLICKS && !nojs) {
      const n = await evalJS(s, `(async () => { const sl = ms => new Promise(r => setTimeout(r, ms)); let n = 0;
        for (const b of [...document.querySelectorAll('main button, main [role=button]')]) {
          const r = b.getBoundingClientRect(); if (!r.width || !r.height || b.disabled) continue;
          try { if (typeof b.click === 'function') b.click(); else b.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); n++; } catch (e) { console.error('[check] click failed', e); }
          await sl(60); }
        await sl(300); document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); window.scrollTo(0, 0); await sl(300); return n; })()`);
      R.warnings.push(`CLICKS: clicked ${n} button(s)`);
    }
    if (L.small.length) R.warnings.push(`text under 13px: ${L.small.join(', ')}`);

    // ---------- screenshots ----------
    for (const f of fs.readdirSync(OUT)) if (f.startsWith(tag + '_') && f.endsWith('.png')) fs.rmSync(path.join(OUT, f));
    const shot = async (name, params = {}) => {
      const { data } = await s('Page.captureScreenshot', { format: 'png', ...params });
      const f = path.join(OUT, `${tag}_${name}.png`); fs.writeFileSync(f, Buffer.from(data, 'base64')); R.shots.push(path.basename(f));
    };
    if (!flags.includes('notiles')) {
      if (process.env.FOCUS && !nojs) {
        const n = await evalJS(s, `document.querySelectorAll(${JSON.stringify(process.env.FOCUS)}).length`);
        if (!n) R.warnings.push(`FOCUS selector matched nothing: ${process.env.FOCUS}`);
        for (let i = 0; i < Math.min(n, MAX_TILES); i++) {
          const id = await evalJS(s, `(async()=>{const e=document.querySelectorAll(${JSON.stringify(process.env.FOCUS)})[${i}];
            e.scrollIntoView({block:'start',behavior:'instant'}); await new Promise(r=>setTimeout(r,450)); return (e.id||e.tagName.toLowerCase()+${i}).replace(/[^\\w-]/g,'_')})()`);
          await shot(`focus_${id}`);
        }
      } else {
        const max = flags.includes('top') ? 1 : MAX_TILES; let prev = -1;
        for (let i = 0; i < max; i++) {
          const y = nojs ? await syncScroll(i * height) : await evalJS(s, `(async()=>{window.scrollTo({top:${i}*innerHeight,behavior:'instant'}); await new Promise(r=>setTimeout(r,350)); return Math.round(scrollY)})()`);
          if (y === prev) break; prev = y;
          await shot(`${String(i).padStart(2, '0')}_y${y}`);
        }
        if (!flags.includes('top') && max === MAX_TILES) {
          const more = await evalJS(s, `scrollY + innerHeight < document.documentElement.scrollHeight - 2`);
          if (more) R.warnings.push(`stopped after MAX_TILES=${MAX_TILES} tiles; page continues`);
        }
      }
      if (process.env.FULL) {
        await evalJS(s, `window.scrollTo({top:0,behavior:'instant'})`);
        const h = Math.min(L.height, 16000);
        await shot('full', { captureBeyondViewport: true, clip: { x: 0, y: 0, width, height: h, scale: 1 } });
      }
    }
    if (process.env.DUMP_DOM) {
      const html = await evalJS(s, `'<!DOCTYPE html>\\n' + document.documentElement.outerHTML`);
      fs.writeFileSync(path.join(OUT, `${tag}.dom.html`), html);
    }
  } catch (e) {
    R.errors.push('runner: ' + e.message);
  } finally {
    off();
    await b.send('Target.closeTarget', { targetId }).catch(() => {});
  }
  R.errors = [...new Set(R.errors)]; R.warnings = [...new Set(R.warnings)];
  return R;
}

let exitCode = 0;
const WATCHDOG = +(process.env.TIMEOUT_S || 300);
setTimeout(() => { console.error(`  runner: watchdog ${WATCHDOG}s expired, killing Chrome`); cleanup(); process.exit(2); }, WATCHDOG * 1000).unref();
try {
  const b = new CDP(await devtoolsUrl());
  await b.open();
  const all = []; const seen = new Set();
  for (const spec of RUNS) {
    const R = await runOne(b, spec);
    all.push(R);
    const L = R.layout || {};
    console.log(`  run ${R.run}: ${R.errors.length} error(s), ${R.warnings.length} warning(s), ${R.requests} requests, ` +
      `height ${L.height}px, data-theme=${L.theme}, scheme=${L.scheme}, reduced-motion=${L.reduced}, body bg ${L.bg}, ${R.shots.length} shot(s)`);
    // print each distinct message once across runs; later runs only list what is new
    const newE = R.errors.filter(e => !seen.has(e)), newW = R.warnings.filter(w => !seen.has(w));
    if (all.length > 1 && (R.errors.length + R.warnings.length) > (newE.length + newW.length))
      console.log(`    (${R.errors.length - newE.length + R.warnings.length - newW.length} message(s) same as an earlier run)`);
    for (const e of newE) { seen.add(e); console.log('    ERROR ' + e); }
    for (const w of newW) { seen.add(w); console.log('    warn  ' + w); }
    if (R.errors.length) exitCode = 1;
  }
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(all, null, 2));
  await b.send('Browser.close').catch(() => {});
} catch (e) {
  console.error('  runner failed: ' + e.message);
  exitCode = 2;
}
cleanup();
await sleep(300);
process.exit(exitCode);
