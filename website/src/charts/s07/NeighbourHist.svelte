<script lang="ts">
  // Random pairs vs nearest neighbours (results.ipynb cell 32, project_plots.similarity, MiniLM panel), the same
  // bins and "% of pairs" scale, with the three outcome-blind family cut-offs of cell 35 (main one solid).
  // Data: website/scripts/ch1_export.py. Server-rendered only (no client directive): no JS needed.
  import Plot from '../Plot.svelte';
  import { pct, tickList } from '../scales';
  import { num } from '../../utils/format';

  type Side = { edges: number[]; random: number[]; nearest: number[]; random_median: number; nearest_median: number };
  let { d, cuts, label }: { d: Side; cuts: Record<'Broad' | 'Primary' | 'Strict', number>; label: string } = $props();

  const x = pct([d.edges[0], d.edges[d.edges.length - 1]]);
  const y = pct([0, Math.max(...d.random, ...d.nearest)], { nice: true, flip: true });
  const xTicks = tickList(pct([0, 1]), 5, (v) => num(v, 1)).map((t) => ({ ...t, pos: x(t.v) }));
  const yTicks = tickList(y, 4, (v) => `${num(v, 0)}%`);
  // step outline closed to the baseline, in the 0-100 viewBox
  const step = (vals: number[]) =>
    `M${x(d.edges[0])},100` + vals.map((v, i) => `L${x(d.edges[i])},${y(v)}L${x(d.edges[i + 1])},${y(v)}`).join('') + `L${x(d.edges[vals.length])},100Z`;
  const CUTS = [
    { key: 'Broad', name: 'broader', main: false },
    { key: 'Primary', name: 'main cut-off', main: true },
    { key: 'Strict', name: 'stricter', main: false },
  ] as const;
</script>

<p class="nh-key">
  <span><i class="nh-sw nh-sw--random"></i>Two random captions <small>(median <span data-datum>{num(d.random_median, 2)}</span>)</small></span>
  <span><i class="nh-sw nh-sw--near"></i>A caption and its closest neighbour <small>(median <span data-datum>{num(d.nearest_median, 2)}</span>)</small></span>
</p>
<Plot height={260} yGutter={44} {label} {xTicks} {yTicks} grid="y">
  {#snippet marks()}
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%" aria-hidden="true" style="overflow:visible">
      <path d={step(d.random)} class="nh-random" />
      <path d={step(d.nearest)} class="nh-near" />
    </svg>
    {#each CUTS as c (c.key)}
      <line class="nh-cut" class:is-main={c.main} x1="{x(cuts[c.key])}%" x2="{x(cuts[c.key])}%" y1="0" y2="100%" />
    {/each}
  {/snippet}
  {#snippet overlay()}
    <span class="dl nh-cutlab" style:left="{x(cuts.Primary)}%">Family cut-off <span data-datum>{num(cuts.Primary, 3)}</span></span>
  {/snippet}
</Plot>

<style>
  .nh-random { fill: var(--context); fill-opacity: 0.35; stroke: var(--context); stroke-width: 1.5; vector-effect: non-scaling-stroke; }
  .nh-near { fill: var(--series-1); fill-opacity: 0.22; stroke: var(--series-1); stroke-width: 2; vector-effect: non-scaling-stroke; }
  .nh-cut { stroke: var(--ink-2); stroke-width: 1; stroke-dasharray: 2 3; }
  .nh-cut.is-main { stroke: var(--ink); stroke-width: 2; stroke-dasharray: none; }
  .nh-key { display: flex; flex-wrap: wrap; gap: 0.25rem 1.25rem; margin: 0 0 0.75rem; font-size: var(--fs-small); font-weight: 600; color: var(--ink); }
  .nh-key small { font-weight: 500; color: var(--ink-2); font-size: inherit; }
  .nh-sw { display: inline-block; width: 0.9em; height: 0.9em; margin-right: 0.4em; vertical-align: -0.1em; border-radius: 3px; }
  .nh-sw--random { background: color-mix(in srgb, var(--context) 35%, transparent); border: 1.5px solid var(--context); }
  .nh-sw--near { background: color-mix(in srgb, var(--series-1) 22%, transparent); border: 2px solid var(--series-1); }
  .nh-cutlab { top: 0; transform: translate(calc(-100% - 6px), 0); font-weight: 600; white-space: nowrap; background: color-mix(in srgb, var(--surface) 80%, transparent); padding: 0 2px; }
</style>
