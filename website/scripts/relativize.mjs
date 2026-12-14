// Post-build: make every reference to our own files relative, so dist/ works from any path
// (claude.ai artifact iframe, GitHub Pages sub-path, file server). Single page at dist/index.html.
// Usage: node scripts/relativize.mjs [dist]          (run only when BASE_PATH is "/")
// Fails (exit 1) on: leftover root-absolute refs, refs to missing files, paths starting with "_" or ".".
import fs from 'node:fs';
import path from 'node:path';

const dist = path.resolve(process.argv[2] || 'dist');
if ((process.env.BASE_PATH || '/') !== '/') { console.log('relativize: BASE_PATH set, skipped'); process.exit(0); }
// every top-level folder of dist/ (assets/ from Astro, data/ etc. from public/)
const ROOTS = fs.readdirSync(dist, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name);
const R = ROOTS.join('|');
// "/assets/" not preceded by a word char, dot, slash or dash: matches after " ' ` ( = , space, &quot;
const ABS = new RegExp(`(?<![\\w./-])/(${R})/`, 'g');
const files = fs.readdirSync(dist, { recursive: true }).map(String)
  .filter((f) => fs.statSync(path.join(dist, f)).isFile());
const errors = [];
let changed = 0;

for (const f of files) {
  const p = path.join(dist, f);
  const ext = path.extname(f);
  if (!['.html', '.css', '.js'].includes(ext)) continue;
  const s = fs.readFileSync(p, 'utf8');
  let o = s;
  if (ext === '.css') {
    // url(/assets/x) -> url(<relative from this css file>/x)
    const dir = path.dirname(f);
    o = o.replace(new RegExp(`url\\((["']?)/((?:${R})/[^)"']+)\\1\\)`, 'g'), (_, q, target) => {
      let rel = path.relative(dir, target).split(path.sep).join('/');
      if (!rel.startsWith('.')) rel = './' + rel;
      return `url(${q}${rel}${q})`;
    });
  } else if (ext === '.html') {
    if (path.dirname(f) !== '.') errors.push(`${f}: only a single root page is supported`);
    o = o.replace(ABS, './$1/'); // attributes, every srcset candidate, island props (&quot;), inline <style> url()
  } else {
    // JS: string literals used as document-relative URLs (image imports inside islands, etc.)
    o = o.replace(new RegExp(`([\`"'])/(${R})/`, 'g'), '$1./$2/');
  }
  if (o !== s) { fs.writeFileSync(p, o); changed++; }
}

// ---- verification
const exists = (rel) => fs.existsSync(path.join(dist, rel.split(/[?#]/)[0]));
for (const f of files) {
  const segs = f.split(path.sep);
  if (segs.some((x) => x.startsWith('_') || x.startsWith('.'))) errors.push(`${f}: path segment starts with "_" or "."`);
  const ext = path.extname(f);
  if (!['.html', '.css', '.js'].includes(ext)) continue;
  const s = fs.readFileSync(path.join(dist, f), 'utf8');
  for (const m of s.matchAll(ABS)) errors.push(`${f}: absolute /${m[1]}/ left near "${s.slice(m.index - 20, m.index + 40)}"`);
  const dir = path.dirname(f);
  if (ext === '.html') {
    for (const m of s.matchAll(new RegExp(`\\./((?:${R})/[^"'\\s,)&]+)`, 'g')))
      if (!exists(m[1])) errors.push(`${f}: missing ${m[1]}`);
  } else if (ext === '.css') {
    for (const m of s.matchAll(/url\((["']?)(\.[^)"']+)\1\)/g))
      if (!exists(path.join(dir, m[2]))) errors.push(`${f}: missing ${m[2]}`);
  } else {
    for (const m of s.matchAll(/(?:from|import\()\s*["'`](\.\.?\/[^"'`]+)["'`]/g))
      if (!exists(path.join(dir, m[1]))) errors.push(`${f}: missing import ${m[1]}`);
  }
}
if (errors.length) { console.error('relativize FAILED:\n  ' + errors.join('\n  ')); process.exit(1); }
console.log(`relativize: rewrote ${changed} file(s), checked ${files.length}`);
