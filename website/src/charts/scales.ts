// Chart geometry contract (X1 §3): no viewBox on plot SVGs. x and y map to PERCENT of the plot area,
// so the SSR markup is correct at every width without measuring, and text stays at its CSS size
// (I3 I-5). Marks: <circle cx="53.8%" cy="40%">, <line x1="..%">. Paths: LineSeries (inner viewBox 0 0 100 100).
import { scaleLinear } from 'd3-scale';
export type Lin = ((v: number) => number) & { ticks: (n?: number) => number[]; domain: () => number[] };
/** Linear scale onto [0, 100] (or [100, 0] for y). Output rounded to 2 dp to keep the HTML small (T2 G7). */
export function pct(domain: [number, number], { flip = false, nice = false } = {}): Lin {
  const s = scaleLinear().domain(domain).range(flip ? [100, 0] : [0, 100]);
  if (nice) s.nice();
  const f = ((v: number) => Math.round(s(v) * 100) / 100) as Lin;
  f.ticks = (n = 5) => s.ticks(n);
  f.domain = () => s.domain();
  return f;
}
export const P = (v: number) => `${v}%`;
/** Tick objects for Axis.svelte. fmt must reproduce v1's formatting (port CW.num via utils/format num()). */
export function tickList(s: Lin, n: number, fmt: (v: number) => string) {
  return s.ticks(n).map((v) => ({ v, pos: s(v), label: fmt(v) }));
}
