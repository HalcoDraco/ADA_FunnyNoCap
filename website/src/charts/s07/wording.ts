// s07 helpers (owner B4). Pure functions, safe in SSR and in the browser. Ports of v1 s07.js.

/** v1 mulberry32 (s07.js rng): deterministic "loose" layout; s08 uses the same generator for its coin players. */
export function mulberry32(seed: number): () => number {
  return function () {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** v1 seRating (s07.js:17): standard error of a caption's mean rating from its 1/2/3 vote counts. */
export function seRating(counts: [number, number, number], votes: number, mean: number): number {
  const v = counts[0] * (1 - mean) ** 2 + counts[1] * (2 - mean) ** 2 + counts[2] * (3 - mean) ** 2;
  return Math.sqrt(v / Math.max(1, votes - 1) / votes);
}

export interface Member {
  caption: string;
  mean: number;
  votes: number;
  counts: [number, number, number];
}
export interface Family {
  title: string;
  drawing: number;
  cohort: 'even' | 'uneven';
  members: Member[];
}
