// Print the publish_files list for the claude.ai artifact and enforce the artifact limits.
// Usage: node scripts/package-artifact.mjs [dist] > artifact-files.json
import fs from 'node:fs';
import path from 'node:path';

const dist = path.resolve(process.argv[2] || 'dist');
const EXCLUDE = [/^favicon\./, /\.map$/, /(^|\/)\.DS_Store$/, /^MANIFEST\.txt$/];
const MAX_FILES = 256, MAX_BYTES = 16 * 1024 * 1024;
const errors = [];
const files = fs.readdirSync(dist, { recursive: true }).map((f) => String(f).split(path.sep).join('/'))
  .filter((f) => fs.statSync(path.join(dist, f)).isFile() && !EXCLUDE.some((re) => re.test(f)))
  .sort((a, b) => (a === 'index.html' ? -1 : b === 'index.html' ? 1 : a.localeCompare(b)));
let total = 0;
const byExt = {};
for (const f of files) {
  const size = fs.statSync(path.join(dist, f)).size;
  total += size;
  const ext = path.extname(f).slice(1);
  byExt[ext] = (byExt[ext] || 0) + 1;
  if (size > MAX_BYTES) errors.push(`${f}: ${size} bytes > 16 MiB`);
  if (f.split('/').some((s) => s.startsWith('_') || s.startsWith('.'))) errors.push(`${f}: segment starts with _ or .`);
  if (/\.avif$/i.test(f)) errors.push(`${f}: AVIF is not allowed`);
  if (/\.(jpe?g|png)$/i.test(f)) errors.push(`${f}: JPEG/PNG not allowed (D6/D25: WebP only; an unprocessed image import?)`);
  if (!/^[\w./-]+$/.test(f)) errors.push(`${f}: unusual characters in path`);
}
if (!files.includes('index.html')) errors.push('index.html missing');
if (files.length > MAX_FILES) errors.push(`${files.length} files > ${MAX_FILES}`);
const html = fs.readFileSync(path.join(dist, 'index.html'), 'utf8');
if (!/<title>[^<]*<\/title><meta name="claude:search"/.test(html)) errors.push('claude:search meta must follow <title> directly');
if (errors.length) { console.error('package FAILED:\n  ' + errors.join('\n  ')); process.exit(1); }
console.error(`package: ${files.length} files, ${(total / 1024).toFixed(0)} KiB; ${JSON.stringify(byExt)}`);
console.log(JSON.stringify(files.map((f) => ({ as: f, path: path.join(dist, f) })), null, 1));
