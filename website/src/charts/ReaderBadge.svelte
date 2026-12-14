<script lang="ts">
  // v1 nav badge, verbatim format: "Duel –/4, Game –/7" (base.html). Not a live region (R5 G3).
  // The totals are facts (a6_game_hook_pairs, a6_game_vs_pairs) passed as {id, display}.
  import { onMount } from 'svelte';
  import { score } from '../state/reader.svelte';
  let { duel, game }: { duel: { id: string; display: string }; game: { id: string; display: string } } = $props();
  let ready = $state(false);                       // T2 G4: first client render = SSR render
  onMount(() => { ready = true; });
  const d = $derived(ready ? score('duel') : { hits: 0, answered: 0 });
  const g = $derived(ready ? score('game') : { hits: 0, answered: 0 });
</script>
<p class="nav__badge" data-nolint><span class="sr-only">Your score so far:</span> Duel <span data-badge="duel">{d.answered ? d.hits : '–'}</span>/{duel.display}, Game <span data-badge="game">{g.answered ? g.hits : '–'}</span>/{game.display}</p>
