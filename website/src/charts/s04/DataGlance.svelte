<script lang="ts">
  // All course captions at a glance (results.ipynb cell 15, project_plots.distributions): three histograms,
  // each up to its 99.5th percentile, as % of ALL course captions. Dashed ink line: median of all course captions;
  // teal tick: median of the 22 even contests (the notebook's text compares the two). Server-rendered only.
  // Labels: the smaller median's label sits left of its line, the larger one's right, so they never cross a line.
  import Plot from '../Plot.svelte';
  import { pct, tickList } from '../scales';
  import { num } from '../../utils/format';

  type H = { edges: number[]; pct: number[]; log: boolean };
  type M = { words: number; rating: number; votes: number };
  let { hist, medians }: { hist: Record<'score' | 'n_words' | 'votes', H>; medians: { all: M; uniform: M } } = $props();

  const PANELS = [
    { key: 'score', med: 'rating', title: 'Average vote', sub: '1 = not funny, 3 = funny', dp: 2 },
    { key: 'n_words', med: 'words', title: 'Words per caption', sub: '', dp: 0 },
    { key: 'votes', med: 'votes', title: 'Votes per caption', sub: 'log scale', dp: 0 },
  ] as const;

  function panel(p: (typeof PANELS)[number]) {
    const h = hist[p.key];
    const t = (v: number) => (h.log ? Math.log10(v) : v);
    const x = pct([t(h.edges[0]), t(h.edges[h.edges.length - 1])]);
    const ymax = Math.max(...h.pct);
    const y = pct([0, ymax], { nice: true });
    const top = y.domain()[1];
    const cols = h.pct.map((v, i) => ({ x0: x(t(h.edges[i])), x1: x(t(h.edges[i + 1])), h: (v / top) * 100 }));
    const xt = h.log
      ? [10, 100, 1000].filter((v) => v >= h.edges[0] && v <= h.edges[h.edges.length - 1]).map((v) => ({ v, pos: x(t(v)), label: num(v) }))
      : tickList(pct([h.edges[0], h.edges[h.edges.length - 1]]), 4, (v) => num(v, p.key === 'score' ? 1 : 0));
    const yt = tickList(pct([0, top], { flip: true }), 3, (v) => `${num(v, 0)}%`);
    const all = medians.all[p.med], even = medians.uniform[p.med];
    return { cols, xt, yt, all, even, xa: x(t(all)), xe: x(t(even)), label: `${p.title}: histogram of all course captions; median ${num(all, p.dp)} across all contests and ${num(even, p.dp)} in the 22 even contests.` };
  }
  const panels = PANELS.map((p) => ({ p, ...panel(p) }));
</script>

<div class="glance">
  {#each panels as g (g.p.key)}
    <div class="glance__panel">
      <p class="ax-y" aria-hidden="true" data-nolint>{g.p.title}{#if g.p.sub}<small>&nbsp;({g.p.sub})</small>{/if}</p>
      <Plot height={150} yGutter={40} label={g.label} xTicks={g.xt} yTicks={g.yt} grid="y">
        {#snippet marks()}
          <line class="gl-med" x1="{g.xa}%" x2="{g.xa}%" y1="0" y2="100%" />
          <line class="gl-even" x1="{g.xe}%" x2="{g.xe}%" y1="0" y2="100%" />
        {/snippet}
        {#snippet overlay()}
          {#each g.cols as c, i (i)}<span class="gl-col" style:left="{c.x0}%" style:width="max(1px, calc({c.x1 - c.x0}% - 1px))" style:height="{c.h}%" aria-hidden="true"></span>{/each}
          <span class="dl gl-lab" class:is-left={g.all <= g.even} style:left="{g.xa}%" style:top="0">all <span data-datum>{num(g.all, g.p.dp)}</span></span>
          <span class="dl gl-lab gl-lab--even" class:is-left={g.even < g.all} style:left="{g.xe}%" style:top="1.35em">even <span data-datum>{num(g.even, g.p.dp)}</span></span>
        {/snippet}
      </Plot>
    </div>
  {/each}
</div>

<style>
  .glance { display: grid; gap: 1.75rem 2rem; }
  @media (min-width: 900px) { .glance { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
  .glance__panel { min-width: 0; }
  .gl-col { position: absolute; bottom: 0; background: var(--context); border-radius: 2px 2px 0 0; }
  .gl-med { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 4 3; }
  .gl-even { stroke: var(--c-uniform); stroke-width: 2.5; }
  .gl-lab { transform: translateX(5px); font-weight: 600; z-index: 1; background: color-mix(in srgb, var(--surface) 80%, transparent); padding: 0 2px; }
  .gl-lab.is-left { transform: translateX(calc(-100% - 5px)); }
  .gl-lab--even { color: var(--ink); border-left: 3px solid var(--c-uniform); }
</style>
