// D20 / I2 I-4: fail if any source file would be silently ignored by git (the root .gitignore bans
// lib/, build/, dist/, parts/, var/, env/, *.log, *.manifest … at any depth, T1 §7.7).
// Runs `git check-ignore --no-index` on every file under src/, scripts/, public/ and the top-level config files.
// Usage: node scripts/lint-paths.mjs        (part of `npm run check`)
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const TOP = ['astro.config.mjs', 'package.json', 'package-lock.json', 'tsconfig.json', 'svelte.config.js', '.nvmrc',
  '.gitignore', '.prettierrc.json', '.prettierignore', 'README.md', 'NOTES.md', 'OVERRIDES.md', 'COPY_ADDITIONS.md'];
const files = TOP.filter((f) => fs.existsSync(path.join(root, f)));
for (const dir of ['src', 'scripts', 'public'])
  if (fs.existsSync(path.join(root, dir)))
    for (const f of fs.readdirSync(path.join(root, dir), { recursive: true }).map(String))
      if (fs.statSync(path.join(root, dir, f)).isFile() && !f.split(path.sep).includes('.DS_Store')) files.push(path.join(dir, f));

let out = '';
try {
  out = execFileSync('git', ['check-ignore', '--no-index', '-v', '--stdin'], { cwd: root, input: files.join('\n'), encoding: 'utf8' });
} catch (e) {
  if (e.status === 1) out = ''; // exit 1 = nothing ignored
  else { console.warn(`lint-paths: git not available (${e.message.split('\n')[0]}); skipped`); process.exit(0); }
}
const bad = out.trim().split('\n').filter(Boolean);
if (bad.length) {
  console.error('lint-paths FAILED: these files match a .gitignore rule and would never reach git:\n  ' + bad.join('\n  '));
  console.error('Rename the folder or file (never lib/, build/, dist/, parts/, var/, env/ …; see AGENTS §2.8).');
  process.exit(1);
}
console.log(`lint-paths: ${files.length} files, none ignored by git`);
