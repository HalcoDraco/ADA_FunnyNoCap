// Shared reader state across islands and Astro <script>s (AGENTS §8 "Cross-island state"; D5/D20 path;
// X1 §4.2 API; T2 store pattern). Port of v1 CW.reader (base.js:193-225). Owner: B1.
// Rules:
//  - ONE $state object; mutate its fields, never reassign `reader` (Svelte compile error from outside).
//  - Derived values are functions (Svelte forbids exporting a module-level $derived); reactive when read in a
//    template, $derived or $effect.
//  - SSR: evaluated once in Node and shared by every render. Never mutate at component top level; only in
//    handlers, onMount or $effect. Store-dependent markup waits for onMount (ReaderBadge.svelte shows how).
//  - Memory only: no localStorage (it may throw in the artifact frame). claude.hot keeps it across live reloads.
// Writers: s00 (duel), s02 (predictions), s08 (game). Readers: nav badge, s08, s11.

export type Call = 'helps' | 'none' | 'hurts';
export type AdviceKey = 'short' | 'original' | 'wording' | 'news';
export interface Reader {
  /** s00: true/false per hook round (index = round) */
  duel: (boolean | null)[];
  /** s02 cards, read by s11 */
  predictions: Record<AdviceKey, Call | null>;
  /** s08: true/false per vs-model round */
  game: (boolean | null)[];
}

export const reader: Reader = $state({
  duel: [],
  predictions: { short: null, original: null, wording: null, news: null },
  game: [],
});

const hits = (a: (boolean | null)[]) => a.filter((x) => x === true).length;
const answered = (a: (boolean | null)[]) => a.filter((x) => x === true || x === false).length;

/** {hits, answered} for the duel or the game. Reactive when read in a template, $derived or $effect. */
export function score(key: 'duel' | 'game'): { hits: number; answered: number } {
  const a = reader[key];
  return { hits: hits(a), answered: answered(a) };
}
export function setRound(key: 'duel' | 'game', i: number, ok: boolean): void {
  reader[key][i] = ok;
}
/** "Play the pairs again" / "Play again". */
export function resetRounds(key: 'duel' | 'game'): void {
  reader[key] = [];
}
export function setPrediction(k: AdviceKey, v: Call | null): void {
  reader.predictions[k] = v;
}
/** Number of s02 predictions made (0-4). */
export function predictionsMade(): number {
  return Object.values(reader.predictions).filter((v) => v !== null).length;
}

/** claude.ai hot-reload snapshot (v1 W3 M9). Base calls it once. Never throws. */
let hotAttached = false;
export function attachHotReload(): void {
  if (hotAttached || typeof window === 'undefined') return;
  hotAttached = true;
  try {
    const hot = (window as unknown as { claude?: { hot?: { snapshot?: (f: () => unknown) => void; data?: Partial<Reader> } } })
      .claude?.hot;
    if (hot && typeof hot.snapshot === 'function') hot.snapshot(() => $state.snapshot(reader));
    const s = hot?.data;
    if (s?.duel && s?.game) {
      reader.duel = s.duel.slice();
      reader.game = s.game.slice();
      for (const k of Object.keys(reader.predictions) as AdviceKey[]) reader.predictions[k] = s.predictions?.[k] ?? null;
    }
  } catch {
    /* optional */
  }
}
