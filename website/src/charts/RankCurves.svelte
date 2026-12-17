<script lang="ts">
  // Ten within-pool rank groups (results.ipynb cell 17, project_plots.relationships): mean z per group across pools,
  // with the 25th-75th percentile band across pools. Even contests in teal (focus), uneven pools in grey (context);
  // the two groups are drawn side by side, never pooled. Server-rendered only (no client directive): no JS needed.
  import Plot from './Plot.svelte';
  import { pct, tickList } from './scales';
  import { num } from '../utils/format';

  type Series = { key: 'uniform' | 'uneven'; name: string; pools: number; mean: number[]; q25: number[]; q75: number[] };
  let { series, label, yDomain = [-1.5, 2.5], height = 300 }:
    { series: Series[]; label: string; yDomain?: [number, number]; height?: number } = $props();

  const x = pct([0.5, 10.5]);
  const y = pct(yDomain, { flip: true });
  const yTicks = tickList(y, 5, (v) => (v ? num(v, 1, { sign: true }) : '0'));
  const xTicks = [1, 5, 10].map((g) => ({ v: g, pos: x(g), label: String(g) }));
  const TONE = { uniform: { line: 'stroke-uniform', band: 'fill-uniform', dot: 'fill-uniform' }, uneven: { line: 'stroke-context', band: 'fill-context', dot: 'fill-context' } } as const;
  const path = (vals: number[]) => vals.map((v, i) => `${i ? 'L' : 'M'}${x(i + 1)},${y(v)}`).join('');
  const band = (s: Series) => `${path(s.q75)}${[...s.q25].reverse().map((v, i) => `L${x(10 - i)},${y(v)}`).join('')}Z`;
  // direct label at the right end; the lower line's label (or a lone line's) goes under it so labels never collide
  const order = $derived([...series].sort((a, b) => b.mean[9] - a.mean[9]).map((s) => s.key));
</script>

<Plot {height} yGutter={44} {label} {xTicks} {yTicks} grid="y">
  {#snippet marks()}
    <line class="rc-zero" x1="0" x2="100%" y1="{y(0)}%" y2="{y(0)}%" />
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%" aria-hidden="true" style="overflow:visible">
      {#each series as s (s.key)}<path d={band(s)} class={TONE[s.key].band} style="opacity:.16" />{/each}
      {#each series as s (s.key)}<path d={path(s.mean)} class="series-line {TONE[s.key].line}" class:rc-dash={s.key === 'uneven'} />{/each}
    </svg>
    {#each series as s (s.key)}{#each s.mean as v, i (i)}<circle cx="{x(i + 1)}%" cy="{y(v)}%" r="3.5" class="rc-dot {TONE[s.key].dot}" />{/each}{/each}
  {/snippet}
  {#snippet overlay()}
    {#each series as s (s.key)}
      <span class="dl rc-lab" class:is-below={series.length === 1 || order[1] === s.key} style:left="{x(10)}%" style:top="{y(s.mean[9])}%"
        ><span data-datum>{s.pools}</span> {s.name}: <span data-datum>{num(s.mean[9], 2, { sign: true })}</span> SD</span>
    {/each}
  {/snippet}
</Plot>

<style>
  .rc-zero { stroke: var(--axis); stroke-width: 1; }
  :global(.rc-dash) { stroke-dasharray: 5 4; }
  .rc-dot { stroke: var(--surface); stroke-width: 2; }
  .rc-lab { transform: translate(calc(-100% + 2px), calc(-100% - 8px)); font-weight: 600; }
  .rc-lab.is-below { transform: translate(calc(-100% + 2px), 10px); }
</style>
