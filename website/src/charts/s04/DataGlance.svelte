<script lang="ts">
  // All captions at a glance (results.ipynb cell 15): three density histograms, grey = all contests,
  // teal step line = the 22 even contests. Densities, so the two groups compare despite their different sizes.
  import { onMount } from 'svelte';
  import { gsap } from 'gsap';
  import Plot from '../Plot.svelte';
  import Tooltip from '../Tooltip.svelte';
  import { pct, tickList } from '../scales';
  import { num } from '../../utils/format';
  import { scene } from '../../motion';

  type H = { edges: number[]; all: number[]; even: number[]; log: boolean };
  type M = { words: number; rating: number; votes: number };
  let { hist, medians, counts }: {
    hist: Record<'score' | 'n_words' | 'votes', H>; medians: { all: M; uniform: M }; counts: { all: number; even: number };
  } = $props();

  const PANELS = [
    { key: 'score', med: 'rating', per: 'per point of rating', title: 'Average vote', sub: '(1\u00a0=\u00a0not\u00a0funny, 3\u00a0=\u00a0funny)', dp: 2, tickDp: 1, ticks: [1, 1.2, 1.4, 1.6] },
    { key: 'n_words', med: 'words', per: 'per word', title: 'Words per caption', sub: '', dp: 0, tickDp: 0, ticks: [1, 10, 20, 30] },
    { key: 'votes', med: 'votes', per: 'per factor of ten in votes', title: 'Votes per caption', sub: '(log scale)', dp: 0, tickDp: 0, ticks: [1, 10, 100, 1000] },
  ] as const;
  type Key = (typeof PANELS)[number]['key'];

  const GUTTER = 40;
  const HEAD = 1.28; // free band above the peaks: room for two rows of median labels

  /** The bin in words; the numbers stay separate so each can sit in its own span. */
  function range(key: Key, lo: number, hi: number): { pre?: string; a: string; b?: string; unit: string } {
    if (key === 'score') return { a: num(lo, 2), b: num(hi, 2), unit: '' };
    // words and votes are whole numbers: name the ones the bin holds
    const unit = key === 'votes' ? 'vote' : 'word';
    const a = Math.ceil(lo), b = Math.ceil(hi) - 1;
    if (a > b) return { pre: 'between', a: num(b), b: num(a), unit: `${unit}s` }; // a narrow log bin can hold none
    return a === b ? { a: num(a), unit: a === 1 ? unit : `${unit}s` } : { a: num(a), b: num(b), unit: `${unit}s` };
  }
  const share = (v: number) => (v > 0 && v < 0.0005 ? '<0.1%' : `${num(v * 100, 1)}%`);

  function build(p: (typeof PANELS)[number]) {
    const h = hist[p.key], n = h.all.length;
    const t = (v: number) => (h.log ? Math.log10(v) : v);
    // bins are equally wide; the exported edges are rounded, which would shift a share by up to 3%
    const lo = t(h.edges[0]), w = (t(h.edges[n]) - lo) / n;
    const e = h.edges.map((_, i) => lo + i * w);
    const x = pct([e[0], e[n]]);
    const peak = Math.max(...h.all, ...h.even);
    const y = pct([0, peak * HEAD], { flip: true });
    const steps = (d: number[]) => {
      // from the first to the last filled bin, so an empty range leaves no line on the baseline
      const i0 = d.findIndex((v) => v > 0), i1 = d.findLastIndex((v) => v > 0);
      return `M${x(e[i0])} 100` + d.slice(i0, i1 + 1).map((v, k) => `V${y(v)}H${x(e[i0 + k + 1])}`).join('') + 'V100';
    };
    const bins = h.all.map((v, i) => {
      const r = range(p.key, h.edges[i], h.edges[i + 1]);
      const all = share(v * w), even = share(h.even[i] * w);
      const words = `${r.pre ? `${r.pre} ` : ''}${r.a}${r.b ? ` ${r.pre ? 'and' : 'to'} ${r.b}` : ''}${r.unit ? ` ${r.unit}` : ''}`;
      return { x0: x(e[i]), x1: x(e[i + 1]), r, all, even, text: `${words}: ${all} of all captions, ${even} of the even contests’ captions` };
    });
    // three or four ticks below the peak: the label band above stays free of gridlines
    const yTicks = [2, 3, 4, 5].map((c) => tickList(y, c, (v) => num(v, peak < 1 ? 2 : 0)).filter((k) => k.v <= peak)).find((l) => l.length > 2) ?? [];
    const xTicks = p.ticks.filter((v) => v >= h.edges[0] && v <= h.edges[n]).map((v) => ({ v, pos: x(t(v)), label: num(v, p.tickDp) }));

    // Labels are flags that all point to the roomier side. The line at the back of the flags is the tall one,
    // so its label passes over the top of the other line.
    const all = medians.all[p.med], even = medians.uniform[p.med];
    const lines = [{ v: all, even: false }, ...(even === all ? [] : [{ v: even, even: true }])].map((m) => ({ ...m, pos: x(t(m.v)), label: num(m.v, p.dp) }));
    const left = lines.reduce((s, m) => s + m.pos, 0) / lines.length > 50;
    lines.sort((a, b) => (left ? b.pos - a.pos : a.pos - b.pos));
    const start = bins.findIndex((b) => b.x1 > x(t(all)));
    return { p, bins, xTicks, yTicks, area: steps(h.all), line: steps(h.even), lines, left, start,
      label: `${p.title}: density histogram. Median ${num(all, p.dp)} in all contests and ${num(even, p.dp)} in the 22 even contests.` };
  }
  const panels = PANELS.map(build);

  let host: HTMLElement;
  let mounted = $state(false);
  let sel = $state(panels.map((g) => g.start)); // last visited bin of each panel
  let open: number | null = $state(null); // panel with the tooltip

  function show(k: number, i: number) {
    sel[k] = Math.max(0, Math.min(panels[k].bins.length - 1, i));
    open = k;
  }
  function point(k: number, e: PointerEvent | MouseEvent) {
    const b = (e.currentTarget as HTMLElement).getBoundingClientRect();
    const at = ((e.clientX - b.left) / b.width) * 100;
    const i = panels[k].bins.findIndex((c) => at < c.x1);
    show(k, i < 0 ? panels[k].bins.length - 1 : i);
  }
  function key(k: number, e: KeyboardEvent) {
    if (e.key === 'Escape') { open = null; return; }
    const to = ({ ArrowRight: sel[k] + 1, ArrowUp: sel[k] + 1, ArrowLeft: sel[k] - 1, ArrowDown: sel[k] - 1,
      PageUp: sel[k] + 5, PageDown: sel[k] - 5, Home: 0, End: Infinity } as Record<string, number>)[e.key];
    if (to === undefined) return;
    e.preventDefault();
    show(k, to);
  }

  onMount(() => {
    mounted = true;
    const played = new Set<Element>();
    return scene(host, (v) => {
      if (v === 'reduce') return;
      for (const el of host.querySelectorAll<HTMLElement>('.glance__panel')) {
        if (played.has(el) || el.getBoundingClientRect().top < innerHeight) continue; // never hide what the reader already sees
        const bars = el.querySelector('.gl-all'), rest = el.querySelectorAll('.gl-even, .gl-med, .gl-lab');
        gsap.set(bars, { scaleY: 0, svgOrigin: '0 100' });
        gsap.set(rest, { opacity: 0 });
        gsap.timeline({ scrollTrigger: { trigger: el, start: 'top 75%', once: true }, onStart: () => void played.add(el) })
          .to(bars, { scaleY: 1, duration: 0.5, ease: 'power3.out' })
          .to(rest, { opacity: 1, duration: 0.35, ease: 'none', clearProps: 'opacity' });
      }
    });
  });
</script>

<svelte:window onpointerdown={(e) => { if (!(e.target as Element).closest?.('.gl-hit')) open = null; }} />

<div class="glance" bind:this={host} style:--gl-gutter="{GUTTER}px">
  <ul class="legend-row glance__legend">
    <li><span class="sw gl-k-all"></span><span>all contests (<span data-datum>{num(counts.all)}</span> captions)</span></li>
    <li><span class="sw sw--line gl-k-even"></span><span><span data-datum>22</span> even contests (<span data-datum>{num(counts.even)}</span> captions)</span></li>
    <li><span class="gl-k-med"></span>median</li>
  </ul>
  {#each panels as g, k (g.p.key)}
    {@const b = g.bins[sel[k]]}
    <div class="glance__panel">
      <p class="ax-y" aria-hidden="true">Density <small>(share of captions {g.p.per})</small></p>
      <Plot height={210} yGutter={GUTTER} label={g.label} xTicks={g.xTicks} yTicks={g.yTicks} grid="y">
        {#snippet marks()}
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%" overflow="visible">
            <path class="gl-all" d={g.area} />
            {#if open === k}<rect class="gl-band" x={b.x0} width={b.x1 - b.x0} y="0" height="100" />{/if}
            <path class="series-line gl-even" d={g.line} />
          </svg>
          {#each g.lines as m, row (m.even)}
            <line class="gl-med" class:is-even={m.even} x1="{m.pos}%" x2="{m.pos}%" y1={row * 19} y2="100%" />
          {/each}
        {/snippet}
        {#snippet overlay()}
          {#each g.lines as m, row (m.even)}
            <span class="dl gl-lab" class:is-even={m.even} class:is-left={g.left} style:left="{m.pos}%" style:top="{row * 19}px" aria-hidden="true">median <span data-datum>{m.label}</span></span>
          {/each}
          <div class="hitlayer gl-hit" role={mounted ? 'slider' : undefined} tabindex={mounted ? 0 : undefined}
            aria-label={mounted ? `${g.p.title}: browse the bars with the arrow keys` : undefined}
            aria-valuemin={mounted ? 1 : undefined} aria-valuemax={mounted ? g.bins.length : undefined}
            aria-valuenow={mounted ? sel[k] + 1 : undefined} aria-valuetext={mounted ? b.text : undefined}
            onkeydown={(e) => key(k, e)}
            onfocus={(e) => { if (e.currentTarget.matches(':focus-visible')) show(k, sel[k]); }}
            onblur={() => { if (open === k) open = null; }}
            onclick={(e) => point(k, e)}
            onpointermove={(e) => { if (e.pointerType === 'mouse') point(k, e); }}
            onpointerleave={(e) => { if (e.pointerType === 'mouse' && open === k) open = null; }}></div>
          <div class="gl-tip" style:--tx="{-(b.x0 + b.x1) / 2}%" aria-hidden="true">
            <Tooltip x={(b.x0 + b.x1) / 2} y={0} open={open === k}>
              <b>{#if b.r.pre}{b.r.pre}{' '}{/if}<span data-datum>{b.r.a}</span>{#if b.r.b}{' '}{b.r.pre ? 'and' : 'to'}{' '}<span data-datum>{b.r.b}</span>{/if}{' '}{b.r.unit}</b>
              <span class="gl-tip__row"><span class="sw gl-k-all"></span><span><b data-datum>{b.all}</b> of all captions</span></span>
              <span class="gl-tip__row"><span class="sw sw--line gl-k-even"></span><span><b data-datum>{b.even}</b> of the even contests’ captions</span></span>
            </Tooltip>
          </div>
        {/snippet}
      </Plot>
      <p class="ax-x" aria-hidden="true" data-nolint>{g.p.title}{#if g.p.sub}{' '}<small>{g.p.sub}</small>{/if}</p>
    </div>
  {/each}
</div>

<style>
  .glance { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.75rem; }
  .glance__panel { min-width: 0; }
  .glance__panel .ax-x { margin-left: var(--gl-gutter); }
  @media (min-width: 900px) {
    .glance { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 1.75rem; }
    .glance__legend { grid-column: 1 / -1; margin-bottom: 1.25rem; }
    /* shared rows: a title on two lines in one panel must not push its plot below the others */
    .glance__panel { display: grid; grid-row: span 3; grid-template-rows: subgrid; }
    .glance__panel .ax-y { align-self: end; }
  }
  /* four short labels fit in every panel, so the phone rule that drops every other one is not needed */
  .glance :global(.plot__x .tick--alt) { visibility: visible; }

  .gl-all { fill: var(--context); }
  .gl-even { stroke: var(--c-uniform); stroke-linejoin: miter; stroke-linecap: butt; }
  .gl-band { fill: var(--ink); opacity: 0.14; }
  .gl-med { stroke: var(--ink); stroke-width: 1.25; }
  .gl-med.is-even { stroke: var(--c-uniform); }
  .gl-lab { transform: translateX(5px); line-height: 1; font-weight: 600; white-space: nowrap; }
  .gl-lab.is-left { transform: translateX(calc(-100% - 5px)); }
  .gl-lab.is-even { color: color-mix(in oklab, var(--c-uniform) 70%, var(--ink)); } /* pure teal is too light for small text */

  .gl-hit { position: absolute; inset: 0; pointer-events: auto; cursor: crosshair; }
  /* above the plot and shifted by its own position: it hides no bar and never leaves the panel */
  .gl-tip :global(.tip) { transform: translate(var(--tx), calc(-100% - 6px)) !important; width: max-content; max-width: max(16rem, 100%); }
  .gl-tip__row { display: flex; align-items: center; gap: 0.4rem; }
  .gl-tip__row .sw { width: 12px; }

  .gl-k-all { color: var(--context); }
  .gl-k-even { color: var(--c-uniform); }
  .gl-k-med { width: 1.5px; height: 14px; background: var(--ink); }
</style>
