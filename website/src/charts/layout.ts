// Deterministic layouts, run at BUILD time (Astro frontmatter) or in SSR: never Math.random (T2 G11).
/** v1's 20-line beeswarm (s06.js:309), generalised: x in % of a nominal width, dy in px from the band centre.
 *  Order = input order (put 636 first so it never moves). Vertical position carries no data: say so in the caption. */
export function beeswarm(xs: number[], { width = 640, r = 4, pad = 1, maxDy = 60 } = {}): { x: number; dy: number }[] {
  const d = 2 * r + pad, placed: { px: number; dy: number }[] = [], out: { x: number; dy: number }[] = [];
  for (const x of xs) {
    const px = (x / 100) * width;
    let dy = 0;
    for (let k = 0; k < 400; k++) {
      dy = k === 0 ? 0 : (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (d / 2);
      if (!placed.some((p) => (p.px - px) ** 2 + (p.dy - dy) ** 2 < d * d)) break;
    }
    dy = Math.max(-maxDy, Math.min(maxDy, dy));
    placed.push({ px, dy }); out.push({ x, dy });
  }
  return out;
}
/** Seeded RNG (v1 rng(636)) for jitter and the simulated coin players. */
export function rng(seed = 636) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
