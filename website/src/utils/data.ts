// utils/data.ts loadData(name) (X1 name map): the one way to read lazy data (D15a, I3 I-6): inline JSON first, then fetch().
// Build-time (frontmatter) reads of the same files: utils/exports.ts readExport(name).
//   <script type="application/json" id="data-NAME">…</script>  (single-file fallback build)
//   otherwise fetch(url('data/NAME.json'))                      (public/data/NAME.json)
// Client-only: call it from onMount / $effect / an Astro <script>, never during SSR.
import { url } from './url';

/** Lazy files shipped in public/data/ (D13). */
export type LazyName = 'similarity_636' | 'ext_timeline' | 'length_by_pool';

const cache = new Map<string, Promise<unknown>>();

export function loadData<T = unknown>(name: LazyName): Promise<T> {
  const hit = cache.get(name);
  if (hit) return hit as Promise<T>;
  const inline = typeof document !== 'undefined' ? document.getElementById(`data-${name}`) : null;
  const p = (
    inline
      ? Promise.resolve().then(() => JSON.parse(inline.textContent || 'null'))
      : fetch(url(`data/${name}.json`)).then((r) => {
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          return r.json();
        })
  ).catch((e: unknown) => {
    cache.delete(name); // allow a retry
    console.error(`[loadData] ${name}: ${e instanceof Error ? e.message : String(e)}`);
    throw e;
  });
  cache.set(name, p);
  return p as Promise<T>;
}
