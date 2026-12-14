// Environment probes. No side effects on import; safe to import during SSR.
export const Q = {
  /** full choreography: sticky stages, scrub, horizontal track */
  full: '(prefers-reduced-motion: no-preference) and (min-width: 1024px)',
  /** motion allowed, small screen: one-shot reveals only, no sticky/scrub/track */
  compact: '(prefers-reduced-motion: no-preference) and (max-width: 1023.98px)',
  /** reduced motion: final states, instant (<=150ms fade) step changes */
  reduce: '(prefers-reduced-motion: reduce)',
} as const;
export type Variant = keyof typeof Q;

const hasWindow = () => typeof window !== 'undefined';

export function prefersReduced(): boolean {
  return hasWindow() && !!window.matchMedia?.(Q.reduce).matches;
}

export function currentVariant(): Variant {
  if (!hasWindow()) return 'reduce';
  if (prefersReduced()) return 'reduce';
  return window.matchMedia(Q.full).matches ? 'full' : 'compact';
}

/** true inside any iframe (the claude.ai artifact viewer); cross-origin access throws, which also means framed */
export function isFramed(): boolean {
  if (!hasWindow()) return false;
  try { return window.self !== window.top; } catch { return true; }
}

/** height of the sticky local nav (0 when it is not sticky, i.e. below 900px); CSS twin: --nav-offset */
export function navOffset(): number {
  if (!hasWindow()) return 0;
  const nav = document.querySelector<HTMLElement>('[data-nav]');
  if (!nav) return 0;
  return getComputedStyle(nav).position === 'sticky' ? nav.getBoundingClientRect().height : 0;
}
