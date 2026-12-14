// s08 statistics helpers (owner B4), ported verbatim from v1 s08.js:23-55. Also used by s11's ScoreRace.
/** P(X <= k) for X ~ Binomial(n, p). */
export function binomCdf(k: number, n: number, p: number): number {
  if (k < 0) return 0;
  if (k >= n) return 1;
  let s = 0, c = 1;
  for (let i = 0; i <= k; i++) {
    if (i > 0) c = (c * (n - i + 1)) / i;
    s += c * Math.pow(p, i) * Math.pow(1 - p, n - i);
  }
  return s;
}
/** Exact (Clopper-Pearson) interval for k hits in n, by bisection (v1 cpInterval). Fractions in [0, 1]. */
export function cpInterval(k: number, n: number, alpha = 0.05): [number, number] {
  let lower = 0;
  if (k > 0) {
    let lo = 0, hi = 1;
    for (let a = 0; a < 60; a++) { const m = (lo + hi) / 2; if (1 - binomCdf(k - 1, n, m) < alpha / 2) lo = m; else hi = m; }
    lower = (lo + hi) / 2;
  }
  let upper = 1;
  if (k < n) {
    let lo2 = 0, hi2 = 1;
    for (let b = 0; b < 60; b++) { const m2 = (lo2 + hi2) / 2; if (binomCdf(k, n, m2) > alpha / 2) lo2 = m2; else hi2 = m2; }
    upper = (lo2 + hi2) / 2;
  }
  return [lower, upper];
}
/** Probability that a coin does at least this well: P(X >= k | n, 0.5) (v1 tailAtLeast). */
export const tailAtLeast = (k: number, n: number): number => 1 - binomCdf(k - 1, n, 0.5);
