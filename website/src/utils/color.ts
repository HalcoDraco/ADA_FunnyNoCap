// tokenColor(): resolve a light-dark() token to rgb() in the colour scheme of `scope` (T4 §2).
// Needed only for Canvas, GSAP colour tweens and d3 interpolators. SVG/HTML use classes or var().
export function tokenColor(scope: Element, name: string): string {
  const p = document.createElement('span');
  p.style.color = `var(${name})`; p.style.display = 'none';
  scope.appendChild(p); const c = getComputedStyle(p).color; p.remove(); return c;
}
/** Calls cb when the viewer theme or the OS scheme changes. Returns an unsubscribe function. */
export function onThemeChange(cb: () => void): () => void {
  const mo = new MutationObserver(cb);
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  const mq = matchMedia('(prefers-color-scheme: dark)');
  mq.addEventListener?.('change', cb);
  return () => { mo.disconnect(); mq.removeEventListener?.('change', cb); };
}
