<script lang="ts">
  // One tooltip per island, inside .plot__area. Values lead, labels follow; units and n always.
  // Opens on hover (mouse) AND keyboard focus; tap pins; Esc or tap elsewhere closes. Never the only path
  // to a value (table view). Text via Svelte text nodes only (never {@html}).
  import type { Snippet } from 'svelte';
  let { x, y, open = false, pinned = false, children }: { x: number; y: number; open?: boolean; pinned?: boolean; children: Snippet } = $props();
  const flip = $derived(x > 60);
</script>
{#if open}
  <div class="tip" data-pinned={pinned || undefined} style:left="{x}%" style:top="{y}%"
    style:transform={flip ? 'translate(calc(-100% - 14px), -50%)' : 'translate(14px, -50%)'}>
    {@render children()}
  </div>
{/if}
