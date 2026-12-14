// Post-build lint: no hand-typed digits in visible prose of dist/index.html.
// Port of V1 site/build.py lint_digits (LINT_ALLOW, LINT_ATTRS, data-nolint) to the built page.
// Numbers must come from <Fact> (span[data-fact]) or sit inside svg / table / [data-nolint].
// Attribute values may contain fact displays only when the element lists them: data-facts="id1 id2".
// B1 additions: D2a (only the ids in src/data/fact_index.json may be rendered), block-in-<p> check,
// doubled quotes around .caption-quote (I2 M-9), gluing guard (warn), s12 index cross-check (T1 §5).
// Usage: node scripts/lint-digits.mjs [dist] [--warn]
import fs from 'node:fs';
import path from 'node:path';

const dist = path.resolve(process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : 'dist');
const WARN = process.argv.includes('--warn');
const facts = JSON.parse(fs.readFileSync(new URL('../src/data/facts.json', import.meta.url), 'utf8'));
const USED = new Set(JSON.parse(fs.readFileSync(new URL('../src/data/fact_index.json', import.meta.url), 'utf8')).map((r) => r.id));
const html = fs.readFileSync(path.join(dist, 'index.html'), 'utf8');

const LINT_ALLOW = [
  /et al\.?\s*\(\d{4}\)/g, // citations: Hessel et al. (2023)
  /\bSmolLM2\b/g,
  /\bMiniLM(-L\d+)?\b/g,
  /\b[Ss]\d\d\b/g, // scene ids in prose notes
  /&#x?[0-9a-fA-F]+;/g, // numeric entities
];
const LINT_ATTRS = ['alt', 'aria-label', 'title', 'aria-description', 'placeholder', 'aria-valuetext'];
const SKIP_TAGS = new Set(['script', 'style', 'svg', 'table', 'template', 'noscript']);
const VOID = new Set(['area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr']);
const allow = (s) => LINT_ALLOW.reduce((t, re) => t.replace(re, ' '), s);
const unescape = (s) => s.replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const attrsOf = (tag) => Object.fromEntries([...tag.matchAll(/([\w:-]+)(?:\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+)))?/g)].slice(1)
  .map((m) => [m[1].toLowerCase(), m[3] ?? m[4] ?? m[5] ?? '']));

const body = html.slice(html.search(/<body\b/i));
const hits = [];
const stack = []; // {name, skip}
let text = '';
const flush = () => {
  const t = allow(unescape(text));
  for (const line of t.split('\n')) if (/\d/.test(line)) hits.push(`text: ${line.trim().slice(0, 90)}`);
  text = '';
};
const skipping = () => stack.some((e) => e.skip);
for (const m of body.matchAll(/<!--[\s\S]*?-->|<(\/?)([a-zA-Z][\w-]*)([^>]*)>|([^<]+)/g)) {
  if (m[0].startsWith('<!--')) continue;
  if (m[4] !== undefined) { if (!skipping()) text += m[4]; continue; }
  const [, close, rawName, rest] = m;
  const name = rawName.toLowerCase();
  if (close) {
    while (stack.length) { const e = stack.pop(); if (e.name === name) break; }
    text += '\n';
    continue;
  }
  const a = attrsOf(`<${name}${rest}>`);
  const isFact = 'data-fact' in a;
  if (isFact && !facts[a['data-fact']]) hits.push(`unknown data-fact="${a['data-fact']}"`);
  else if (isFact && !USED.has(a['data-fact'])) hits.push(`data-fact="${a['data-fact']}" is not one of the ids v1 renders (D2a)`);
  // data-datum (X1 §0.3.1): a number from export JSON or computed from it at v1's decimals (ticks, vote
  // counts, credits, tooltip values). data-nolint: structural UI digits only. Facts go through <Fact>.
  const skip = SKIP_TAGS.has(name) || 'data-nolint' in a || 'data-datum' in a || isFact;
  if (!skip && !skipping()) {
    const allowed = (a['data-facts'] || '').split(/\s+/).filter(Boolean).map((id) => {
      if (!facts[id]?.display) hits.push(`data-facts lists unknown or display-less id "${id}"`);
      else if (!USED.has(id)) hits.push(`data-facts lists "${id}", not one of the ids v1 renders (D2a)`);
      return facts[id]?.display || '';
    });
    for (const k of LINT_ATTRS) {
      if (!(k in a)) continue;
      let v = unescape(a[k]);
      for (const d of allowed) if (d) v = v.split(d).join(' ');
      v = allow(v);
      if (/\d/.test(v)) hits.push(`${name}[${k}="${v.trim().slice(0, 70)}"]`);
    }
  }
  text += '\n';
  if (!VOID.has(name) && !rest.trim().endsWith('/')) stack.push({ name, skip });
}
flush();

// ---- structure checks (errors)
const BLOCK_IN_P = /<p\b[^>]*>(?:(?!<\/p>)[\s\S])*?<(div|figure|section|ul|ol|table|h[1-6]|details|blockquote|form|fieldset)\b/g;
for (const m of body.matchAll(BLOCK_IN_P))
  hits.push(`block element <${m[1]}> inside <p> (the browser splits the paragraph): "${m[0].slice(0, 80)}"`);
for (const m of body.matchAll(/class="[^"]*\bcaption-quote\b[^"]*"[^>]*>\s*(&quot;|&#39;|["'\u201c\u201d\u2018\u2019])/g))
  hits.push(`.caption-quote starts with a literal quote (CSS already adds curly quotes): "${m[0].slice(0, 80)}"`);
// D25 I-2: data-datum only on the element that holds the number: a leaf (no child elements) that is not a
// block or container element. Comments are ignored (Svelte SSR inserts <!----> markers).
const BLOCKS = new Set(['p', 'div', 'section', 'article', 'aside', 'header', 'footer', 'main', 'nav', 'ul', 'ol', 'li',
  'dl', 'figure', 'figcaption', 'table', 'tbody', 'thead', 'tr', 'details', 'summary', 'blockquote', 'form', 'fieldset',
  'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'svg', 'g']);
const noComments = body.replace(/<!--[\s\S]*?-->/g, '');
for (const m of noComments.matchAll(/<([a-zA-Z][\w-]*)\b([^>]*?\sdata-datum(?:[\s=/][^>]*)?)>/g)) {
  const tag = m[1].toLowerCase();
  if (BLOCKS.has(tag)) { hits.push(`data-datum on a <${tag}> (block/container): put it on the element that holds the number (D25)`); continue; }
  if (VOID.has(tag)) continue;
  const next = noComments.slice(m.index + m[0].length).match(/<(\/?)([a-zA-Z][\w-]*)/);
  if (next && !(next[1] === '/' && next[2].toLowerCase() === tag))
    hits.push(`data-datum on <${tag}> that contains <${next[2]}>: only leaf elements may carry it (D25): "${m[0].slice(0, 70)}"`);
}
// ---- warnings only
const warns = [];
for (const m of body.matchAll(/(\u201c"|"\u201d)/g)) warns.push(`doubled quote marks near "${body.slice(m.index - 30, m.index + 30)}"`);
// empty elements (swatches, icons: `<span class=sw></span>Label`) are not glued words, so require text before the close tag
for (const m of body.matchAll(/[^>\s]<\/(strong|em|b|i|a|span)>[A-Za-z0-9]/g))
  warns.push(`possible glued word after </${m[1]}>: "${body.slice(Math.max(0, m.index - 30), m.index + 20)}"`);
// ---- s12 index cross-check: every data-fact on the page has a row id="f-<id>" in #s12-index
const used = new Set([...body.matchAll(/data-fact="([\w]+)"/g)].map((m) => m[1]));
const idxStart = body.search(/id="s12-index"/);
if (idxStart < 0) warns.push(`no #s12-index on the page yet: index cross-check skipped (${used.size} fact ids used)`);
else {
  const rows = new Set([...body.slice(idxStart).matchAll(/id="f-([\w]+)"/g)].map((m) => m[1]));
  for (const id of used) if (!rows.has(id)) hits.push(`data-fact="${id}" is used but has no row id="f-${id}" in #s12-index`);
}
for (const w of warns) console.warn(`lint-digits: warning: ${w}`);

for (const h of hits) console[WARN ? 'warn' : 'error'](`lint-digits: hand-typed digit: ${h}`);
if (hits.length && !WARN) {
  console.error(`lint-digits FAILED: ${hits.length} hit(s). Use <Fact id>, data-facts on the element, or data-nolint for non-data numbers.`);
  process.exit(1);
}
console.log(`lint-digits: ${hits.length ? hits.length + ' warning(s)' : 'clean'}`);
