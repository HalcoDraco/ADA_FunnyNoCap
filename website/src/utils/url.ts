/**
 * Resolve a public/ path (e.g. 'data/similarity_636.json') for runtime use (AGENTS §4, OV-16).
 * Artifact build (BASE_URL '/'): relative to document.baseURI, so it works from any sub-path.
 * Pages build (BASE_URL '/repo/'): prefixed with the base. Never hard-code a leading '/'.
 */
export function url(path: string): string {
  const p = path.replace(/^\/+/, '');
  const base = import.meta.env.BASE_URL; // '/' or '/repo/'
  if (base === '/') return typeof document !== 'undefined' ? new URL(p, document.baseURI).href : `./${p}`;
  return base.replace(/\/?$/, '/') + p;
}
