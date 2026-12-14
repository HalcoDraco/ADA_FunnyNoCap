// I3: JS budget for a built, relativized single-page dist/ (stdlib only).
// Usage: node js_budget.mjs DIST [--max-initial-kb 150] [--max-total-kb 250]
// "initial" = inline <script>s + every <script type=module src> + client:load/idle islands
//             (component-url + renderer-url), each with its STATIC import graph (import ... from / import "x").
// Dynamic import() targets and client:near/visible islands are "deferred". gzip -9 sizes, KB = 1024 B.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

const dist = path.resolve(process.argv[2] || 'dist');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? +process.argv[i + 1] : d; };
const MAX_INIT = arg('--max-initial-kb', 150), MAX_TOTAL = arg('--max-total-kb', 250);
const html = fs.readFileSync(path.join(dist, 'index.html'), 'utf8');
const gz = (buf) => zlib.gzipSync(buf, { level: 9 }).length;
const rel = (u) => path.normalize(u.replace(/^\.\//, ''));

const staticDeps = (file, seen) => {
  if (seen.has(file)) return; seen.add(file);
  const s = fs.readFileSync(path.join(dist, file), 'utf8');
  // static: import{a}from"./x.js" | import"./x.js" | export{a}from"./x.js"  (not import("./x.js"))
  for (const m of s.matchAll(/(?:\bfrom\s*|\bimport\s*)["'](\.\.?\/[^"']+\.js)["']/g))
    staticDeps(path.normalize(path.join(path.dirname(file), m[1])), seen);
};

const initial = new Set(), near = new Set();
let inlineBytes = 0;
for (const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)) {
  const [, attrs, body] = m;
  const src = /\bsrc="([^"]+)"/.exec(attrs)?.[1];
  if (src) staticDeps(rel(src), initial);
  else if (!/type="application\/(ld\+)?json"/.test(attrs)) inlineBytes += gz(Buffer.from(body));
}
const islands = [...html.matchAll(/<astro-island\b([^>]*)>/g)].map((m) => m[1]);
const byDirective = {};
for (const a of islands) {
  const client = /\bclient="([^"]+)"/.exec(a)?.[1] || '?';
  byDirective[client] = (byDirective[client] || 0) + 1;
  const urls = ['component-url', 'renderer-url'].map((k) => new RegExp(`${k}="([^"]+)"`).exec(a)?.[1]).filter(Boolean);
  const target = client === 'load' || client === 'idle' ? initial : near;
  for (const u of urls) staticDeps(rel(u), target);
}
const all = fs.readdirSync(path.join(dist, 'assets')).filter((f) => f.endsWith('.js')).map((f) => path.join('assets', f));
const sum = (set) => [...set].reduce((t, f) => t + gz(fs.readFileSync(path.join(dist, f))), 0);
const kb = (b) => (b / 1024).toFixed(1);
const init = sum(initial) + inlineBytes;
const nearOnly = new Set([...near].filter((f) => !initial.has(f)));
const total = sum(new Set(all)) + inlineBytes;
console.log(`islands: ${JSON.stringify(byDirective)}`);
console.log(`initial JS: ${kb(init)} KB gz (inline ${kb(inlineBytes)}; ${initial.size} files: ${[...initial].map((f) => path.basename(f)).join(', ')})`);
console.log(`client:near/visible extra (static graphs): ${kb(sum(nearOnly))} KB gz in ${nearOnly.size} files`);
console.log(`all JS files + inline: ${kb(total)} KB gz (${all.length} files)`);
let rc = 0;
if (init / 1024 > MAX_INIT) { console.log(`FAIL initial JS > ${MAX_INIT} KB gz`); rc = 1; }
if (total / 1024 > MAX_TOTAL) { console.log(`FAIL total JS > ${MAX_TOTAL} KB gz`); rc = 1; }
console.log(rc ? '== js_budget FAIL' : '== js_budget PASS');
process.exit(rc);
