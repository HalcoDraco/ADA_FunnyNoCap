<script lang="ts">
  // Ten within-pool rank groups (results.ipynb cell 17, project_plots.relationships): mean z per group across pools, with
  // a band across pools. Even contests in teal, uneven ones in grey with hollow dots; side by side, never pooled.
  import { onMount } from 'svelte';
  import { gsap } from 'gsap';
  import Plot from './Plot.svelte';
  import Tooltip from './Tooltip.svelte';
  import { pct, tickList } from './scales';
  import { num } from '../utils/format';
  import { scene } from '../motion';

  type Series = { key: 'uniform' | 'uneven'; name: string; pools: number; mean: number[]; q25: number[]; q75: number[] };
  let { series, label, yDomain = [-1.5, 2.5], height = 300, ends, band }:
    { series: Series[]; label: string; yDomain?: [number, number]; height?: number; ends: [string, string]; band: string } = $props();

  const GROUPS = 10, last = GROUPS - 1;
  const uid = $props.id();
  const x = pct([0.7, 10.3]);
  const y = pct(yDomain, { flip: true });
  const yTicks = tickList(y, 5, (v) => (v ? num(v, 1, { sign: true }) : '0'));
  const xTicks = Array.from({ length: GROUPS }, (_, i) => ({ v: i + 1, pos: x(i + 1), label: String(i + 1) }));
  const COLOR = { uniform: 'var(--c-uniform)', uneven: 'var(--context)' } as const;
  const path = (vals: number[]) => vals.map((v, i) => `${i ? 'L' : 'M'}${x(i + 1)},${y(v)}`).join('');
  const area = (s: Series) => `${path(s.q75)}${[...s.q25].reverse().map((v, i) => `L${x(GROUPS - i)},${y(v)}`).join('')}Z`;
  const sd = (v: number) => num(v, 2, { sign: true });
  const endWord = (i: number) => (i === 0 ? ends[0] : i === last ? ends[1] : '');
  const drawn = [...series].reverse(); // the first series is the focus: paint it on top

  // Two-line labels need LAB px each; the last points can be closer than that, so spread the labels around their middle.
  const LAB = 40;
  const px = (v: number) => (y(v) / 100) * height;
  const byEnd = [...series].sort((a, b) => b.mean[last] - a.mean[last]);
  const mid = byEnd.reduce((t, s) => t + px(s.mean[last]), 0) / byEnd.length;
  const crowded = byEnd.some((s, i) => i > 0 && px(s.mean[last]) - px(byEnd[i - 1].mean[last]) < LAB);
  const labels = byEnd.map((s, i) => {
    const at = px(s.mean[last]);
    return { s, at, to: crowded ? mid + (i - (byEnd.length - 1) / 2) * LAB : at };
  });

  // The tooltip keeps one height, in the larger band-free strip, so it does not cover the curves it describes.
  const yTop = y(Math.max(...series.flatMap((s) => s.q75))), yLow = y(Math.min(...series.flatMap((s) => s.q25)));
  const tipY = yTop > 100 - yLow ? yTop / 2 : (100 + yLow) / 2;

  let host: HTMLElement;
  let mounted = $state(false);
  let sel = $state(last);
  let open = $state(false);
  let reveal = $state(100); // % of the width uncovered
  const valuetext = $derived(
    `Group ${sel + 1}${endWord(sel) ? ` (${endWord(sel)})` : ''}: ` +
      series.map((s) => `${s.pools} ${s.name}, mean ${sd(s.mean[sel])} SD, ${band} ${sd(s.q25[sel])} to ${sd(s.q75[sel])} SD`).join('; '),
  );

  onMount(() => {
    mounted = true;
    let played = false;
    return scene(host, (v) => {
      if (v === 'reduce' || played || host.getBoundingClientRect().top < innerHeight) return;
      const o = { w: 0 };
      const labs = gsap.utils.toArray<HTMLElement>('[data-end]', host);
      reveal = 0;
      gsap.set(labs, { opacity: 0 });
      gsap.timeline({ scrollTrigger: { trigger: host, start: 'top 72%', once: true }, onStart: () => { played = true; } })
        .to(o, { w: 100, duration: 0.9, ease: 'power1.inOut', onUpdate: () => { reveal = o.w; } })
        .to(labs, { opacity: 1, duration: 0.3, stagger: 0.1, ease: 'power1.out' });
      return () => { reveal = 100; };
    });
  });

  function pick(e: PointerEvent | MouseEvent) {
    const b = (e.currentTarget as HTMLElement).getBoundingClientRect();
    const g = 0.7 + ((e.clientX - b.left) / b.width) * 9.6;
    sel = Math.max(0, Math.min(last, Math.round(g) - 1));
    open = true;
  }
  function key(e: KeyboardEvent) {
    const k = e.key;
    if (k === 'Escape') { open = false; return; }
    let i = sel;
    if (k === 'ArrowRight' || k === 'ArrowUp') i++;
    else if (k === 'ArrowLeft' || k === 'ArrowDown') i--;
    else if (k === 'Home') i = 0;
    else if (k === 'End') i = last;
    else return;
    e.preventDefault();
    sel = Math.max(0, Math.min(last, i));
    open = true;
  }
</script>

<!-- a tap elsewhere closes the tooltip: touch browsers do not always blur -->
<svelte:window onpointerdown={(e) => { if (open && !host.contains(e.target as Node)) open = false; }} />

<div class="rc" class:is-multi={series.length > 1} bind:this={host}>
  <ul class="legend-row rc-legend" aria-hidden="true">
    {#each series as s (s.key)}
      <li style:--c={COLOR[s.key]}>
        <svg width="26" height="12"><line class="rc-line" x1="1" x2="25" y1="6" y2="6" /><circle class="rc-dot" class:is-hollow={s.key === 'uneven'} cx="13" cy="6" r="3.5" /></svg>
        <span>{series.length === 1 ? 'mean of ' : ''}<span data-datum>{s.pools}</span> {s.name}<span class="rc-legval">&nbsp;({ends[1]}: <b data-datum>{sd(s.mean[last])}</b> SD)</span></span>
      </li>
    {/each}
    <li><span class="rc-bandsw">{#each series as s (s.key)}<i style:--c={COLOR[s.key]}></i>{/each}</span>{band}</li>
  </ul>
  <div class="rc-frame">
    <Plot {height} yGutter={44} {label} {xTicks} {yTicks} grid="y">
      {#snippet marks()}
        <defs><clipPath id="{uid}-clip"><rect x="0" y="-5%" width="{reveal}%" height="110%" /></clipPath></defs>
        <line class="rc-zero" x1="0" x2="100%" y1="{y(0)}%" y2="{y(0)}%" />
        {#if open}<line class="rc-guide" x1="{x(sel + 1)}%" x2="{x(sel + 1)}%" y1="0" y2="100%" />{/if}
        <g clip-path={reveal < 100 ? `url(#${uid}-clip)` : undefined}>
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%" aria-hidden="true" style="overflow:visible">
            {#each drawn as s (s.key)}<path d={area(s)} class="rc-band" style:--c={COLOR[s.key]} />{/each}
            {#each drawn as s (s.key)}<path d={path(s.mean)} class="series-line rc-line" style:--c={COLOR[s.key]} />{/each}
          </svg>
          {#each drawn as s (s.key)}<g style:--c={COLOR[s.key]}>
            {#each s.mean as v, i (i)}<circle cx="{x(i + 1)}%" cy="{y(v)}%" r={open && i === sel ? 5 : 3.5} class="rc-dot" class:is-hollow={s.key === 'uneven'} />{/each}
          </g>{/each}
        </g>
      {/snippet}
      {#snippet overlay()}
        {#each ends as w, i (i)}<span class="dl dl--muted rc-word" style:left="{x(i ? GROUPS : 1)}%" aria-hidden="true">{w}</span>{/each}
        <div class="rc-ends" aria-hidden="true">
          {#each labels as l (l.s.key)}
            <!-- leader: only where the label had to leave the level of its point -->
            {#if Math.abs(l.to - l.at) > 4}
              <svg class="rc-leader" data-end viewBox="0 0 100 {height}" preserveAspectRatio="none" style:left="calc({x(GROUPS)}% + 7px)" style:--c={COLOR[l.s.key]}>
                <path d="M0,{l.at}L100,{l.to}" />
              </svg>
            {/if}
            <span class="dl rc-lab" data-end style:top="{l.to}px"><span data-datum>{l.s.pools}</span> {l.s.name}<br /><b><span data-datum>{sd(l.s.mean[last])}</span> SD</b></span>
          {/each}
        </div>
        {#if mounted}
          <div class="rc-hit" role="slider" tabindex="0" aria-label="Browse the groups one by one with the arrow keys"
            aria-valuemin={1} aria-valuemax={GROUPS} aria-valuenow={sel + 1} aria-valuetext={valuetext}
            onkeydown={key} onclick={pick}
            onpointermove={(e) => { if (e.pointerType === 'mouse') pick(e); }}
            onpointerleave={(e) => { if (e.pointerType === 'mouse') open = false; }}
            onfocus={() => { open = true; }} onblur={() => { open = false; }}></div>
        {/if}
        <div class="rc-tip" class:is-flip={sel >= GROUPS / 2} aria-hidden="true">
          <Tooltip x={x(sel + 1)} y={tipY} {open}>
            <p class="rc-tip__h">Group <span data-datum>{sel + 1}</span>{endWord(sel) ? ` (${endWord(sel)})` : ''}</p>
            {#each series as s (s.key)}
              <p class="rc-tip__r" style:--c={COLOR[s.key]}>
                {#if series.length > 1}<span class="rc-tip__n"><i></i><span><span data-datum>{s.pools}</span> {s.name}</span></span>{/if}
                <span class="rc-tip__v"><b><span data-datum>{sd(s.mean[sel])}</span> SD</b> (<span data-datum>{sd(s.q25[sel])}</span> to <span data-datum>{sd(s.q75[sel])}</span>)</span>
              </p>
            {/each}
            <p class="tip__label">in brackets: {band}</p>
          </Tooltip>
        </div>
      {/snippet}
    </Plot>
  </div>
</div>

<style>
  .rc { container: rc / inline-size; min-width: 0; }
  .rc-legend { margin-bottom: 1.1rem; }
  .rc-legend svg { flex: none; overflow: visible; }
  .rc-legval { display: none; }
  .rc-legval b { color: var(--ink); font-weight: 600; }
  .rc-bandsw { display: inline-flex; flex: none; width: 26px; height: 12px; }
  .rc-bandsw i { flex: 1; background: color-mix(in srgb, var(--c) 30%, transparent); }

  .rc-frame { padding-right: 8.75rem; }   /* 14px gap + the longest series name */
  .rc-frame :global(.plot__x) { height: 2.6rem; }           /* second line: the end words */
  .rc-frame :global(.plot__x .tick--alt) { visibility: visible; }  /* ten short ticks fit on every phone */
  .rc-word { top: calc(100% + 1.45rem); transform: translateX(-50%); }

  .rc-zero { stroke: var(--ink-2); stroke-width: 1; shape-rendering: crispEdges; }
  .rc-guide { stroke: var(--ink-2); stroke-width: 1; }
  .rc-line { stroke: var(--c); stroke-width: 2; }
  .rc-band { fill: var(--c); fill-opacity: 0.18; }
  .rc-dot { fill: var(--c); stroke: var(--surface); stroke-width: 1.5; }
  .rc-dot.is-hollow { fill: var(--surface); stroke: var(--c); stroke-width: 2; }

  .rc-ends { position: absolute; inset: 0; }
  .rc-lab { left: calc(100% + 14px); transform: translateY(-50%); line-height: 1.3; }
  .rc-lab b { font-weight: 650; font-variant-numeric: tabular-nums; }
  .rc-leader { position: absolute; top: 0; width: calc(3.2% + 3px); height: 100%; overflow: visible; }
  .rc-leader path { fill: none; stroke: var(--c); stroke-width: 1.25; vector-effect: non-scaling-stroke; }

  .rc-hit { position: absolute; inset: 0; pointer-events: auto; cursor: crosshair; border-radius: 4px; }
  .rc-hit:focus-visible { outline: var(--ring-w) solid var(--link); outline-offset: 4px; }

  .rc-tip :global(.tip) { width: max-content; max-width: 24rem; }
  .rc-tip p { margin: 0; white-space: nowrap; }
  .rc-tip__h { font-weight: 650; }
  .rc-tip__r { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0 0.6rem; font-variant-numeric: tabular-nums; }
  .rc-tip__r b { font-weight: 650; }
  .rc-tip__n { display: inline-flex; align-items: center; gap: 0.35rem; }
  .rc-tip__n i { width: 12px; height: 3px; border-radius: 2px; background: var(--c); }

  @container rc (max-width: 519.98px) {
    .rc-frame { padding-right: 1rem; }
    .rc-ends { display: none; }
    .rc-legval { display: inline; }
  }
  /* the two-series tooltip is wide: turn it at the middle group, so it stays clear of the end labels */
  @container rc (min-width: 720.02px) {
    .is-multi .is-flip :global(.tip) { transform: translate(calc(-100% - 14px), -50%) !important; }
  }
  /* no room beside the group: the tooltip becomes a strip above the plot */
  @container rc (max-width: 460px) {
    .rc-tip :global(.tip) { left: -44px !important; right: -1rem; top: -0.4rem !important; width: auto; max-width: none; transform: translateY(-100%) !important; }
  }
  @container rc (max-width: 720px) {
    .is-multi .rc-tip :global(.tip) { left: -44px !important; top: -0.4rem !important; max-width: none; transform: translateY(-100%) !important; }
  }
</style>
