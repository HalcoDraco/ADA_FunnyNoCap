// SERVER ONLY (frontmatter): read a lazy export from public/data at build time, to SSR a chart's default
// state and slice island props (X2 §0.1 readExport). Islands load the same file lazily with utils/data.ts
// loadData(). Never pass a whole file as an island prop (AGENTS §9, ~20 KB per island).
// A build-time glob (not node:fs): no Node typings needed and no path resolution relative to bundled chunks.
// The JSON is bundled into the server build only; it never reaches client JS.
import type { LazyName } from './data';

const FILES = import.meta.glob('../../public/data/*.json', { eager: true, import: 'default' });

export function readExport<T = any>(name: LazyName): T {
  const d = FILES[`../../public/data/${name}.json`];
  if (d === undefined) throw new Error(`[exports] no public/data/${name}.json (run the export)`);
  return d as T;
}
