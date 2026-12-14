// I3 G3: LCP / CLS / long tasks under throttling (4x CPU, 1.6 Mbps down, 750 kbps up, 150 ms RTT). usage: node perf.mjs URL W H
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
const [URL_, W = '390', H = '844'] = process.argv.slice(2);
const CHROME = '/Applications/Google Chrome 2.app/Contents/MacOS/Google Chrome';
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'i3perf-'));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--no-first-run', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
process.on('exit', () => { try { chrome.kill('SIGKILL'); } catch {} try { fs.rmSync(prof, { recursive: true, force: true }); } catch {} });
setTimeout(() => { console.error('watchdog'); process.exit(3); }, 180000).unref();
let ws; for (let i = 0; i < 100; i++) { const f = path.join(prof, 'DevToolsActivePort'); if (fs.existsSync(f)) { const [p, q] = fs.readFileSync(f, 'utf8').trim().split('\n'); if (q) { ws = `ws://127.0.0.1:${p}${q}`; break; } } await sleep(100); }
const sock = new WebSocket(ws); await new Promise((r) => (sock.onopen = r));
let id = 0; const pend = new Map(); const lis = new Set();
sock.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { const p = pend.get(m.id); pend.delete(m.id); m.error ? p.rej(new Error(p.m + ': ' + m.error.message)) : p.res(m.result); } else lis.forEach((l) => l(m)); };
const send = (m, params = {}, sessionId) => { const i = ++id; const _m = m; sock.send(JSON.stringify({ id: i, method: m, params, ...(sessionId ? { sessionId } : {}) })); return new Promise((res, rej) => pend.set(i, { res, rej, m: _m + JSON.stringify(params).slice(0,80) })); };
const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId: s } = await send('Target.attachToTarget', { targetId, flatten: true });
let bytes = 0; const urls = new Map(); const done=[]; lis.add((m) => { if (m.sessionId !== s) return; if (m.method === 'Network.requestWillBeSent') urls.set(m.params.requestId, m.params.request.url.split('/').pop().slice(0,40)); if (m.method === 'Network.loadingFinished') { bytes += m.params.encodedDataLength; done.push([urls.get(m.params.requestId), Math.round(m.params.encodedDataLength/1024)]); } });
for (const c of ['Page.enable', 'Network.enable', 'Runtime.enable']) await send(c, {}, s);
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: 2, mobile: +W < 600 }, s);
await send('Emulation.setCPUThrottlingRate', { rate: 4 }, s);
try { await send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 750e3 / 8 }, s); } catch (e) { try { await send('Network.emulateNetworkConditionsByRule', { offline: false, matchedNetworkConditions: [{ urlPattern: '', latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 750e3 / 8 }] }, s); console.error('net: ByRule'); } catch (e2) { console.error('net throttle failed', String(e), String(e2)); } }
await send('Page.addScriptToEvaluateOnNewDocument', { source: `window.__lcp=0;window.__lcpEl='';window.__cls=0;window.__lt=[];
 new PerformanceObserver(l=>{for(const e of l.getEntries()){window.__lcp=e.startTime;window.__lcpEl=(e.element&&(e.element.tagName+'.'+(e.element.className||'')).slice(0,40))||e.url}}).observe({type:'largest-contentful-paint',buffered:true});
 window.__ls=[];new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput){window.__cls+=e.value;if(e.value>0.005)window.__ls.push({v:+e.value.toFixed(3),y:Math.round(scrollY),src:(e.sources||[]).slice(0,3).map(x=>x.node?((x.node.closest&&x.node.closest('section')?.id||'')+' '+x.node.nodeName+'.'+((x.node.className&&x.node.className.baseVal!==undefined?x.node.className.baseVal:x.node.className)||'')).slice(0,50):'?')})}}).observe({type:'layout-shift',buffered:true});
 new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lt.push(Math.round(e.duration))}).observe({type:'longtask',buffered:true});` }, s);
const t0 = Date.now();
await send('Page.navigate', { url: URL_ }, s);
await sleep(15000);
const ev = async (x) => (await send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }, s)).result.value;
const atLoad = await ev(`({lcp:Math.round(__lcp),lcpEl:__lcpEl,cls:+__cls.toFixed(3),fcp:Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime||0),dcl:Math.round(performance.timing.domContentLoadedEventEnd-performance.timing.navigationStart),load:Math.round(performance.timing.loadEventEnd-performance.timing.navigationStart),longTasks:__lt.length,maxLT:Math.max(0,...__lt)})`);
const loadBytes = bytes; const loadList = done.slice().sort((a,b)=>b[1]-a[1]).slice(0,14);
await ev(`(async()=>{const s=ms=>new Promise(r=>setTimeout(r,ms));for(let y=0;y<document.documentElement.scrollHeight;y+=innerHeight*0.8){scrollTo(0,y);await s(250)}return 1})()`);
await sleep(3000);
const after = await ev(`({cls:+__cls.toFixed(3),longTasks:__lt.length,maxLT:Math.max(0,...__lt),shifts:__ls.slice(0,12)})`);
console.log(JSON.stringify({ W, atLoad, kbAtLoad: Math.round(loadBytes / 1024), loadList, afterScroll: after, kbTotal: Math.round(bytes / 1024) }, null, 0));
process.exit(0);
