<script lang="ts">
  // Plot frame: [y gutter | area] / [ . | x ticks]. Area holds one <svg> (no viewBox) for gridlines and marks,
  // and one HTML overlay for direct labels/annotations/tooltip. All text is HTML (13px floor, linted).
  import type { Snippet } from 'svelte';
  import Axis from './Axis.svelte';
  import Gridlines from './Gridlines.svelte';
  type Tick = { v: number; pos: number; label: string };
  interface Props {
    height?: number; yGutter?: number; label: string;            // label = role="img" name (v1 aria-label text)
    xTicks?: Tick[]; yTicks?: Tick[]; grid?: 'x' | 'y' | 'both' | 'none'; baseline?: 'bottom' | 'left' | 'none';
    marks: Snippet; overlay?: Snippet; xTitle?: string;
  }
  let { height = 240, yGutter = 0, label, xTicks = [], yTicks = [], grid = 'y', baseline = 'bottom', marks, overlay, xTitle }: Props = $props();
</script>

<div class="plot" style:--plot-h="{height}px" style:--y-gutter="{yGutter}px">
  {#if yGutter}<Axis orient="y" ticks={yTicks} />{/if}
  <div class="plot__area">
    <svg class="plot__svg" role="img" aria-label={label} focusable="false">
      <Gridlines {xTicks} {yTicks} {grid} {baseline} />
      {@render marks()}
    </svg>
    {#if overlay}<div class="plot__layer">{@render overlay()}</div>{/if}
  </div>
  {#if xTicks.length}<Axis orient="x" ticks={xTicks} title={xTitle} />{/if}
</div>
