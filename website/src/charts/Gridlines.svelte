<script lang="ts">
  type Tick = { v: number; pos: number };
  let { xTicks = [], yTicks = [], grid = 'y', baseline = 'bottom' }:
    { xTicks?: Tick[]; yTicks?: Tick[]; grid?: 'x' | 'y' | 'both' | 'none'; baseline?: 'bottom' | 'left' | 'none' } = $props();
</script>
<g aria-hidden="true">
  {#if grid === 'y' || grid === 'both'}{#each yTicks as t (t.v)}<line class="gridline" x1="0" x2="100%" y1="{t.pos}%" y2="{t.pos}%" />{/each}{/if}
  {#if grid === 'x' || grid === 'both'}{#each xTicks as t (t.v)}<line class="gridline" y1="0" y2="100%" x1="{t.pos}%" x2="{t.pos}%" />{/each}{/if}
  {#if baseline === 'bottom'}<line class="baseline" x1="0" x2="100%" y1="100%" y2="100%" />{/if}
  {#if baseline === 'left'}<line class="baseline" x1="0" x2="0" y1="0" y2="100%" />{/if}
</g>
