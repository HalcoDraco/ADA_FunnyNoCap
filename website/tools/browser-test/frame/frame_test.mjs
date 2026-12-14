// T3 iframe motion test: site on 127.0.0.1:A (artifact-like CSP), parent on localhost:B (cross-site),
// headless Chrome over CDP with auto-attached OOPIF sessions. Real wheel/key/mouse input via Input.*.
// usage: node frame_test.mjs SITE_PORT PARENT_PORT OUT.json
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
const [A, B, OUT] = process.argv.slice(2);
const CHROME = process.env.CHROME || '/Applications/Google Chrome 2.app/Contents/MacOS/Google Chrome';
const prof = fs.mkdtempSync(path.join(os.tmpdir(), "t3-prof-"));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--no-first-run',
  '--disable-extensions', '--hide-scrollbars', '--site-per-process', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
process.on('exit', () => { try { chrome.kill('SIGKILL'); } catch {} try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} });
setTimeout(() => { console.error('watchdog'); process.exit(3); }, 240000).unref();

let ws; for (let i = 0; i < 100; i++) { const f = path.join(prof, 'DevToolsActivePort'); if (fs.existsSync(f)) { const [p, q] = fs.readFileSync(f, 'utf8').trim().split('\n'); if (q) { ws = `ws://127.0.0.1:${p}${q}`; break; } } await sleep(100); }
const sock = new WebSocket(ws); await new Promise((r) => (sock.onopen = r));
let id = 0; const pend = new Map(); const lis = new Set();
sock.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { const p = pend.get(m.id); pend.delete(m.id); m.error ? p.rej(new Error(p.m + ': ' + m.error.message)) : p.res(m.result); } else lis.forEach((l) => l(m)); };
const send = (m, params = {}, sessionId) => { const i = ++id; sock.send(JSON.stringify({ id: i, method: m, params, ...(sessionId ? { sessionId } : {}) })); return new Promise((res, rej) => pend.set(i, { res, rej, m })); };

async function run(name, { width, height, framed = true, sandbox = 'allow-scripts allow-same-origin', query = '', rm = false }) {
  const R = { name, width, height, framed, sandbox, query, rm, errors: [], checks: {}, samples: [] };
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId: top } = await send('Target.attachToTarget', { targetId, flatten: true });
  let child = null;
  const off = (m) => {
    if (m.method === 'Target.attachedToTarget' && m.sessionId === top && m.params.targetInfo.type === 'iframe') {
      child = m.params.sessionId;
      for (const c of ['Runtime.enable', 'Log.enable']) send(c, {}, child).catch(() => {});
      if (rm) send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] }, child).catch(() => {});
      send('Runtime.runIfWaitingForDebugger', {}, child).catch(() => {});
    }
    if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) R.errors.push(m.params.type + ': ' + m.params.args.map((a) => a.value ?? a.description).join(' '));
    if (m.method === 'Runtime.exceptionThrown') R.errors.push('uncaught: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).split('\n')[0]);
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') R.errors.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
  };
  lis.add(off);
  for (const c of ['Runtime.enable', 'Page.enable', 'Log.enable']) await send(c, {}, top);
  await send('Target.setAutoAttach', { autoAttach: true, waitForDebuggerOnStart: true, flatten: true }, top);
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false }, top);
  if (rm) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] }, top);
  const site = `http://127.0.0.1:${A}/index.html${query}`;
  const url = framed ? `http://localhost:${B}/parent.html?src=${encodeURIComponent(site)}&sandbox=${encodeURIComponent(sandbox)}` : site;
  await send('Page.navigate', { url }, top);
  await sleep(+(process.env.SETTLE_MS || 3000));
  const S = framed ? child : top;
  if (!S) { R.errors.push('no iframe session'); lis.delete(off); return R; }
  const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }, S); return r.exceptionDetails ? { err: r.exceptionDetails.exception?.description || r.exceptionDetails.text } : r.result.value; };
  const off0 = framed ? 80 : 0; // iframe top offset in the parent
  const probe = () => ev('typeof __probe === "function" ? __probe() : {noProbe: true, ready: document.readyState, scripts: document.scripts.length, htmlClass: document.documentElement.className, boot: document.documentElement.dataset.boot, smooth: document.documentElement.dataset.smooth, bodyFont: getComputedStyle(document.body).fontFamily.slice(0, 20)}');
  R.checks.initial = await probe();
  if (R.checks.initial.noProbe) { lis.delete(off); await send('Target.closeTarget', { targetId }); return R; }
  const pos = (sel) => ev(`(() => { const r = document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
  const wheel = async (n, dy = 100) => { for (let i = 0; i < n; i++) { await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: width / 2, y: off0 + 300, deltaX: 0, deltaY: dy }, top); await sleep(16); } };
  const click = async (sel) => { const p = await pos(sel); await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: p.x, y: p.y + off0, button: 'left', clickCount: 1 }, top); await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: p.x, y: p.y + off0, button: 'left', clickCount: 1 }, top); };
  const key = async (k, code, vk) => { for (const type of ['rawKeyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: vk }, top); };

  // 1. wheel through the whole page, sampling every 6 notches
  let last = -1, stuck = 0;
  for (let k = 0; k < 220 && stuck < 3; k++) {
    await wheel(3); await sleep(220);
    const p = await probe(); R.samples.push(p);
    stuck = p.y === last ? stuck + 1 : 0; last = p.y;
  }
  R.checks.endOfWheel = R.samples.at(-1);
  R.checks.log = await ev('__t3');
  // sticky analysis: while y inside a tall scene, the stage top stays at nav height
  const geo = await ev(`(() => { const g = (s) => { const e = document.querySelector(s); const r = e.getBoundingClientRect(); return { top: Math.round(r.top + scrollY), h: Math.round(r.height) }; };
    return { s01: g('#s01'), s04: g('#s04'), s09: g('#s09'), navH: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--nav-h')) || 0 }; })()`);
  R.checks.geo = geo;
  const inside = (y, s) => y > s.top + 5 && y < s.top + s.h - (height - off0) - 5;
  const tally = (key, scene) => { const xs = R.samples.filter((p) => inside(p.y, geo[scene])).map((p) => p[key]); return { n: xs.length, values: [...new Set(xs)].slice(0, 6) }; };
  R.checks.sticky = { s01: tally('s01Stage', 's01'), s04: tally('s04Stage', 's04'), s09: tally('s09Stage', 's09') };
  R.checks.zoomWidths = [...new Set(R.samples.filter((p) => inside(p.y, geo.s01)).map((p) => p.cardScale))].slice(0, 8);
  R.checks.trackX = [...new Set(R.samples.filter((p) => inside(p.y, geo.s09)).map((p) => p.trackX))].slice(0, 10);
  R.checks.wheelReachedBottom = R.checks.endOfWheel.y + R.checks.endOfWheel.ih >= R.checks.endOfWheel.sh - 2;

  // 2. anchors via a real click on the nav link (top of page first)
  await ev('scrollTo(0, 0), __motion.lenis()?.scrollTo(0, { immediate: true }), 0'); await sleep(400);
  await click('a[href="#s04"]'); await sleep(2500);
  R.checks.anchorS04 = await ev(`({ y: Math.round(scrollY), want: Math.round(document.querySelector('#s04').getBoundingClientRect().top + scrollY - (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0)), focus: document.activeElement?.id, hash: location.hash })`);
  await ev('scrollTo(0, 0), __motion.lenis()?.scrollTo(0, { immediate: true }), 0'); await sleep(400);
  await click('#nav-s12'); await sleep(2500);
  R.checks.anchorDetails = await ev(`({ open: document.querySelector('#s12-index').open, top: Math.round(document.querySelector('#s12-index').getBoundingClientRect().top), focus: document.activeElement?.id })`);

  // 3. keyboard: Home, then PageDown x3 (focus is inside the frame after the click)
  for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x: 3, y: off0 + 200, button: 'left', clickCount: 1 }, top);
  await key('Home', 'Home', 36); await sleep(1200);
  const y0 = await ev('Math.round(scrollY)');
  await key('PageDown', 'PageDown', 34); await sleep(900); await key('PageDown', 'PageDown', 34); await sleep(900);
  R.checks.keyboard = { home: y0, afterPageDown2: await ev('Math.round(scrollY)') };
  await key('End', 'End', 35); await sleep(1500);
  R.checks.keyboardEnd = await ev('({ y: Math.round(scrollY), max: document.documentElement.scrollHeight - innerHeight })');

  // 4. focus a far tile in the track (keyboard tab simulation)
  await ev('scrollTo(0, 0), __motion.lenis()?.scrollTo(0, { immediate: true }), 0'); await sleep(300);
  await ev('document.querySelector(\'[data-tile="19"]\').focus(), 0'); await sleep(300); await key('Tab', 'Tab', 9); await sleep(900);
  R.checks.focusTile20 = await ev(`(() => { const r = document.querySelector('[data-tile="20"]').getBoundingClientRect(); return { left: Math.round(r.left), right: Math.round(r.right), top: Math.round(r.top), vw: innerWidth, vh: innerHeight }; })()`);

  // 5. Flip regroup and count-up final text
  await ev("document.querySelector('#regroup').scrollIntoView(), document.querySelector('#regroup').click(), 0"); await sleep(1200);
  R.checks.flip = await ev(`({ grouped: document.querySelector('#chips').classList.contains('grouped'), done: __t3.some((e) => e.ev === 'flip-done'), count: document.querySelector('#count1').textContent })`);
  R.checks.final = await probe();
  lis.delete(off); await send('Target.closeTarget', { targetId });
  return R;
}

const runs = [
  ['top-1440', { width: 1440, height: 900, framed: false }],
  ['frame-1440-lenis', { width: 1440, height: 900 }],
  ['frame-1440-native', { width: 1440, height: 900, query: '?smooth=off' }],
  ['frame-390', { width: 390, height: 844 }],
  ['frame-1440-rm', { width: 1440, height: 900, rm: true }],
  ['frame-1440-opaque', { width: 1440, height: 900, sandbox: 'allow-scripts' }],
];
const only = process.env.ONLY?.split(',');
const out = [];
for (const [n, o] of runs) { if (only && !only.includes(n)) continue; try { out.push(await run(n, o)); } catch (e) { out.push({ name: n, fatal: String(e) }); } console.error('done', n); }
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
process.exit(0);
