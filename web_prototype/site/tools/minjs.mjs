// minjs.mjs — conservative whitespace/comment minifier for the inlined scene scripts (owner: B1).
// No installs: uses the acorn tokenizer that ships inside node (needs --expose-internals).
//   node --expose-internals site/tools/minjs.mjs IN.js OUT.js
// Every token is copied byte-for-byte from the source; only the gaps between tokens change:
//   - gaps that held no newline become nothing, or one space where two tokens would fuse;
//   - gaps that held a newline stay a newline unless ASI cannot apply (after { ( [ , ; or before ) ] } , ; .).
// The result is re-tokenized and must give the identical token sequence, else exit 1 (build keeps the original).
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const acorn = require('internal/deps/acorn/acorn/dist/acorn');

const [, , inF, outF] = process.argv;
const src = fs.readFileSync(inF, 'utf8');
const opts = { ecmaVersion: 'latest', sourceType: 'script', allowReturnOutsideFunction: true };
const toks = t => [...acorn.tokenizer(t, opts)].map(k => ({ l: k.type.label, s: k.start, e: k.end, raw: t.slice(k.start, k.end) }));

const T = toks(src);
const WORD = /[A-Za-z0-9_$\\\u0080-￿]/;
const AFTER_SAFE = new Set(['{', '(', '[', ',', ';']);
const BEFORE_SAFE = new Set(['}', ')', ']', ',', ';', '.']);
let out = '';
for (let i = 0; i < T.length; i++) {
  const t = T[i];
  if (i > 0) {
    const p = T[i - 1];
    const gap = src.slice(p.e, t.s);
    if (gap.length) {
      const a = p.raw[p.raw.length - 1], b = t.raw[0];
      if ((/[\n\r]/.test(gap) || gap.includes(String.fromCharCode(0x2028)) || gap.includes(String.fromCharCode(0x2029))) && !AFTER_SAFE.has(p.l) && !BEFORE_SAFE.has(t.l)) out += '\n';
      else if ((WORD.test(a) && WORD.test(b)) || (a === '+' && b === '+') || (a === '-' && b === '-') ||
               (a === '/' && (b === '/' || b === '*')) || (p.l === 'num' && b === '.') || (a === '<' && b === '!')) out += ' ';
    }
  }
  out += t.raw;
}
out += '\n';
const A = T.map(k => k.l + '\u0000' + k.raw), B = toks(out).map(k => k.l + '\u0000' + k.raw);
if (A.length !== B.length || A.some((x, i) => x !== B[i])) {
  console.error('minjs: token mismatch, keeping original: ' + inF);
  process.exit(1);
}
fs.writeFileSync(outF, out);
