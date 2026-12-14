<script lang="ts">
  // HTML columns (histograms): thin, 4px rounded data end, square at the baseline, 2px surface gap.
  // Heights in % of the plot area; colours by ROLE class (bg-*). Use inside Plot's overlay snippet.
  type Col = { x0: number; x1: number; h: number; cls?: string };
  let { cols, max = 24 }: { cols: Col[]; max?: number } = $props();
</script>
{#each cols as c, i (i)}
  <span class="col {c.cls ?? 'bg-context'}" style:left="calc({c.x0}% + 1px)" style:width="calc({c.x1 - c.x0}% - 2px)"
    style:max-width="{max}px" style:height="{c.h}%" aria-hidden="true"></span>
{/each}
<style>
  .col { position: absolute; bottom: 0; border-radius: 4px 4px 0 0; min-height: 0; }
</style>
