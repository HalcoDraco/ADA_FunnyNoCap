// s11 (owner B5): run a callback whenever the reader store changes, from a plain Astro <script>.
// The store is Svelte $state, so a rune effect root is the subscription (v1 CW.onReader). s11 never writes it.
import { reader, score, type AdviceKey, type Call } from '../../state/reader.svelte';

export type Preds = Record<AdviceKey, Call | null>;
export function watchReader(cb: (p: Preds, game: { hits: number; answered: number }) => void): () => void {
  return $effect.root(() => {
    $effect(() => {
      const p = { ...reader.predictions } as Preds;
      const g = score('game');
      cb(p, g);
    });
  });
}
