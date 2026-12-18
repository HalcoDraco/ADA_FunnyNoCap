<script lang="ts">
  // Random pairs vs nearest neighbours (results.ipynb cell 32, project_plots.similarity, MiniLM panel), the same
  // bins and "% of pairs" scale, with the three outcome-blind family cut-offs of cell 35 (main one solid).
  // Data: website/scripts/ch1_export.py.
  import { onMount } from 'svelte';
  import { gsap } from 'gsap';
  import Plot from '../Plot.svelte';
  import Tooltip from '../Tooltip.svelte';
  import { pct, tickList } from '../scales';
  import { num } from '../../utils/format';
  import { scene } from '../../motion';

  type Side = { edges: number[]; random: number[]; nearest: number[]; random_median: number; nearest_median: number };
  let { d, cuts, label }: { d: Side; cuts: Record<'Broad' | 'Primary' | 'Strict', number>; label: string } = $props();

  const N = d.random.length;
  const x = pct([d.edges[0], d.edges[N]]);
  const y = pct([0, Math.max(...d.random, ...d.nearest)], { nice: true, flip: true });
  const xTicks = tickList(pct([0, 1]), 5, (v) => num(v, 1)).map((t) => ({ ...t, pos: x(t.v) }));
  const yTicks = tickList(y, 4, (v) => `${num(v, 0)}%`);
  // Step outline over the non-empty bins only, so that no stroke runs along the baseline
  const outline = (vals: number[]) => {
    const a = vals.findIndex((v) => v > 0), b = vals.findLastIndex((v) => v > 0);
    return `M${x(d.edges[a])},100` + vals.slice(a, b + 1).map((v, i) => `V${y(v)}H${x(d.edges[a + i + 1])}`).join('') + 'V100';
  };
  const DISTS = [{ key: 'random', path: outline(d.random) }, { key: 'near', path: outline(d.nearest) }] as const;

  // Staircase above the plot: each label sits left of its own line, and each line stops at its label, so nothing crosses.
  const ROW = 20;
  const CUTS = ([
    { key: 'Broad', name: 'broader', main: false },
    { key: 'Primary', name: 'main cut-off', main: true },
    { key: 'Strict', name: 'stricter', main: false },
  ] as const).map((c, i) => ({ ...c, pos: x(cuts[c.key]), up: (i + 1) * ROW }));

  const share = (v: number) => (v === 0 ? '0%' : v < 0.05 ? 'under 0.1%' : `${num(v, 1)}%`);
  const edge = (i: number) => num(d.edges[i], 3);

  let host: HTMLElement;
  let mounted = $state(false);
  let open = $state(false);
  let sel = $state(d.nearest.indexOf(Math.max(...d.nearest)));
  const valuetext = $derived(`Similarity ${edge(sel)} to ${edge(sel + 1)}: ${share(d.random[sel])} of random pairs, ${share(d.nearest[sel])} of closest neighbours`);

  onMount(() => {
    mounted = true;
    let played = false;
    return scene(host, (v) => {
      if (v === 'reduce' || played || host.getBoundingClientRect().top < innerHeight) return;
      const all = (s: string) => gsap.utils.toArray<HTMLElement>(s, host);
      const [random, near] = all('[data-dist]'), lines = all('[data-cut]'), labs = all('[data-cutlab]');
      gsap.set([random, near], { scaleY: 0.001, svgOrigin: '0 100', autoAlpha: 0 });
      gsap.set(lines, { clipPath: 'inset(0px -4px 100% -4px)' });
      gsap.set(labs, { opacity: 0 });
      const rise = { scaleY: 1, duration: 0.5, ease: 'power3.out' };
      gsap.timeline({ scrollTrigger: { trigger: host, start: 'top 70%', once: true }, onStart: () => { played = true; } })
        .set(random, { autoAlpha: 1 }, 0).to(random, rise, 0)
        .set(near, { autoAlpha: 1 }, 0.4).to(near, rise, 0.4)
        .to(lines, { clipPath: 'inset(0px -4px 0% -4px)', duration: 0.35, stagger: 0.12, ease: 'power2.inOut' }, 0.85)
        .to(labs, { opacity: 1, duration: 0.25, stagger: 0.12, ease: 'power1.out' }, 1.1);
    });
  });

  function pick(e: PointerEvent | MouseEvent) {
    const b = (e.currentTarget as HTMLElement).getBoundingClientRect();
    sel = Math.max(0, Math.min(N - 1, Math.floor(((e.clientX - b.left) / b.width) * N)));
    open = true;
  }
  function key(e: KeyboardEvent) {
    const k = e.key;
    if (k === 'Escape') { open = false; return; }
    let i = sel;
    if (k === 'ArrowRight' || k === 'ArrowUp') i++;
    else if (k === 'ArrowLeft' || k === 'ArrowDown') i--;
    else if (k === 'PageUp') i += 5;
    else if (k === 'PageDown') i -= 5;
    else if (k === 'Home') i = 0;
    else if (k === 'End') i = N - 1;
    else return;
    e.preventDefault();
    sel = Math.max(0, Math.min(N - 1, i));
    open = true;
  }
</script>

<!-- a tap elsewhere closes the tooltip: touch browsers do not always blur -->
<svelte:window onpointerdown={(e) => { if (open && !host.contains(e.target as Node)) open = false; }} />

<div class="nh" bind:this={host}>
  <ul class="legend-row nh-legend" aria-hidden="true">
    <li><i class="nh-sw nh-sw--random"></i><span>two random captions (median <b data-datum>{num(d.random_median, 2)}</b>)</span></li>
    <li><i class="nh-sw nh-sw--near"></i><span>a caption and its closest neighbour (median <b data-datum>{num(d.nearest_median, 2)}</b>)</span></li>
    <li><span class="nh-cutsw"><i></i><i class="is-main"></i><i></i></span>family cut-offs</li>
  </ul>
  <div class="nh-frame" style:padding-top="{CUTS.length * ROW + 4}px">
    <Plot height={260} yGutter={44} {label} {xTicks} {yTicks} grid="y">
      {#snippet marks()}
        {#if open}<rect class="nh-bin" x="{x(d.edges[sel])}%" width="{100 / N}%" y="0" height="100%" />{/if}
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%" aria-hidden="true" style="overflow:visible">
          {#each DISTS as s (s.key)}<path data-dist d={s.path} class="nh-{s.key}" />{/each}
        </svg>
      {/snippet}
      {#snippet overlay()}
        {#each CUTS as c (c.key)}
          <i class="nh-cut" class:is-main={c.main} data-cut style:left="{c.pos}%" style:top="{-c.up}px" aria-hidden="true"></i>
          <span class="dl nh-cutlab" class:is-main={c.main} data-cutlab style:left="{c.pos}%" style:top="{-c.up}px" aria-hidden="true">{c.name} <span data-datum>{num(cuts[c.key], 3)}</span></span>
        {/each}
        {#if mounted}
          <div class="nh-hit" role="slider" tabindex="0" aria-label="Browse the similarity ranges one by one with the arrow keys"
            aria-valuemin={1} aria-valuemax={N} aria-valuenow={sel + 1} aria-valuetext={valuetext}
            onkeydown={key} onclick={pick}
            onpointermove={(e) => { if (e.pointerType === 'mouse') pick(e); }}
            onpointerleave={(e) => { if (e.pointerType === 'mouse') open = false; }}
            onfocus={() => { open = true; }} onblur={() => { open = false; }}></div>
        {/if}
        <div class="nh-tip" aria-hidden="true">
          <Tooltip x={(x(d.edges[sel]) + x(d.edges[sel + 1])) / 2} y={30} {open}>
            <p class="nh-tip__h">Similarity <span data-datum>{edge(sel)}</span> to <span data-datum>{edge(sel + 1)}</span></p>
            <p><span><i class="nh-sw nh-sw--random"></i>random pairs</span><b data-datum>{share(d.random[sel])}</b></p>
            <p><span><i class="nh-sw nh-sw--near"></i>closest neighbours</span><b data-datum>{share(d.nearest[sel])}</b></p>
          </Tooltip>
        </div>
      {/snippet}
    </Plot>
  </div>
</div>

<style>
  .nh { container: nh / inline-size; min-width: 0; }
  .nh-legend { margin-bottom: 0.6rem; }
  .nh-frame :global(.plot__x .tick--alt) { visibility: visible; }  /* these few short ticks fit on every phone */
  .nh b { font-weight: 600; color: var(--ink); font-variant-numeric: tabular-nums; }
  .nh-random, .nh-near { vector-effect: non-scaling-stroke; stroke-linejoin: round; }
  .nh-random { fill: var(--context); fill-opacity: 0.35; stroke: var(--context); stroke-width: 1.5; }
  .nh-near { fill: var(--ink); fill-opacity: 0.14; stroke: var(--ink); stroke-width: 2; }
  .nh-bin { fill: var(--ink); fill-opacity: 0.1; }

  .nh-sw { flex: none; display: inline-block; width: 14px; height: 12px; border-radius: 2px; }
  .nh-sw--random { background: color-mix(in srgb, var(--context) 35%, transparent); border: 1.5px solid var(--context); }
  .nh-sw--near { background: color-mix(in srgb, var(--ink) 14%, transparent); border: 2px solid var(--ink); }
  .nh-cutsw { display: inline-flex; gap: 4px; height: 14px; }
  .nh-cutsw i, .nh-cut { border-left: 2px dotted var(--ink-2); }
  .nh-cutsw .is-main, .nh-cut.is-main { border-left: 2px solid var(--ink); }

  .nh-cut { position: absolute; bottom: 0; transform: translateX(-1px); }
  .nh-cutlab { transform: translateX(calc(-100% - 7px)); color: var(--ink-2); }
  .nh-cutlab.is-main { color: var(--ink); font-weight: 650; }

  .nh-hit { position: absolute; inset: 0; pointer-events: auto; cursor: crosshair; border-radius: 4px; }
  .nh-hit:focus-visible { outline: var(--ring-w) solid var(--link); outline-offset: 4px; }
  .nh-tip :global(.tip) { width: max-content; }
  .nh-tip p { display: flex; justify-content: space-between; gap: 1rem; margin: 0; white-space: nowrap; }
  .nh-tip p > span:first-child:has(i) { display: inline-flex; align-items: center; gap: 0.4rem; }
  .nh-tip .nh-tip__h { display: block; font-weight: 650; font-variant-numeric: tabular-nums; }

  /* no room beside the bin: the tooltip becomes a strip above the plot */
  @container nh (max-width: 560px) {
    .nh-tip :global(.tip) { left: -44px !important; right: 0; top: -4.1rem !important; width: auto; max-width: none; transform: translateY(-100%) !important; }
  }
</style>
