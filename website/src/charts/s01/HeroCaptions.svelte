<script lang="ts">
  // s01 lab row (X2 card s01, v1 s01.js): "Draw a random caption" column + histogram of the 2,930 caption
  // averages on the full 1–3 scale, with v1's "Zoom in" toggle. Owner B2.
  //  - Draws come only from the 60 allowlisted captions (v1 design §5b); Math.random only in the handler.
  //  - `below` (how many of the 600 sampled captions rate lower) is precomputed at build time with v1's
  //    comparison on the shipped 3-dp mean_rating (I1 M5), so the 600 means never ship.
  //  - SSR = v1's default: full scale, best pin, best-caption slip, median marker, annotation.
  //  - All text is HTML (X1 §5.1); numbers are data-datum leaves or FactSpans.
  import { Tween, prefersReducedMotion } from 'svelte/motion';
  import { cubicInOut } from 'svelte/easing';
  import { fade } from 'svelte/transition';
  import Plot from '../Plot.svelte';
  import CaptionQuote from '../CaptionQuote.svelte';
  import FactSpan from '../FactSpan.svelte';
  import Tooltip from '../Tooltip.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';

  type F = { id: string; display: string };
  interface Props {
    edges: number[];
    counts: number[];
    /** the same captions in bins of 0.01 (five make one bin of `edges`), shown after zooming */
    fine: { edges: number[]; counts: number[] };
    median: number;
    best: { text: string; mean: number };
    maxMean: number;
    /** [text, mean_rating (3 dp), votes, below] for the 60 allowlisted captions */
    bag: [string, number, number, number][];
    nSample: number;
    nCaptions: number;
    facts: Record<'a2_c636_captions' | 'a2_c636_median_mean' | 'a2_c636_best_mean', F>;
  }
  let { edges, counts, fine, median, best, maxMean, bag, nSample, nCaptions, facts }: Props = $props();

  const FULL = 3, ZOOM = 1.75;
  let zoomed = $state(false);
  let toggled = false;                                   // no fade on hydration: the server already drew the bars
  const hi = new Tween(FULL, { duration: () => (prefersReducedMotion.current ? 0 : 450), easing: cubicInOut });
  let w = $state(0);
  const narrow = $derived(w > 0 && w < 520);

  // ---- draw ----
  type Drawn = { text: string; mean: number; votes: number; below: number; n: number };
  let cur: Drawn | null = $state(null);
  let pool: number[] = [];
  let nDraws = 0;
  let live: HTMLElement | undefined = $state();
  function draw() {
    if (!bag.length) return;
    if (!pool.length) {
      pool = bag.map((_, i) => i);
      for (let i = pool.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [pool[i], pool[j]] = [pool[j], pool[i]];
      }
    }
    const [text, mean, votes, below] = bag[pool.pop()!];
    cur = { text, mean, votes, below, n: ++nDraws };
    announce(live, `Drawn at random: ${text}. Average ${num(mean, 2)} from ${num(votes)} votes: higher than ${num(below)} of the ${num(nSample)} sampled captions.`);
  }
  function toggleZoom() {
    zoomed = !zoomed;
    toggled = true;
    hi.target = zoomed ? ZOOM : FULL;
  }

  // ---- geometry (percent of the plot area) ----
  const x = (v: number) => Math.round(((v - 1) / (hi.current - 1)) * 10000) / 100;
  const isZoom = $derived(hi.current < 2);
  const bins = $derived(isZoom ? fine : { edges, counts });
  const yStep = $derived(isZoom ? 50 : 200);
  const yMax = $derived(Math.ceil(Math.max(...bins.counts) / yStep) * yStep);
  const TOP = 84;                                        // bars use the lower 84%; labels live above
  const yH = (c: number) => (c / yMax) * TOP;            // bar height in %
  const grid = $derived(Array.from({ length: yMax / yStep }, (_, i) => (i + 1) * yStep));
  const yTicks = $derived(grid.map((g) => ({ v: g, pos: 100 - yH(g), label: num(g) })));

  const pin = $derived(cur ? { v: cur.mean, label: 'this one', kind: 'drawn', key: cur.n } : { v: best.mean, label: 'best', kind: 'best', key: 0 });
  const pinBin = $derived(cur ? bins.counts.findIndex((_, i) => cur!.mean >= bins.edges[i] && cur!.mean < bins.edges[i + 1]) : -1);

  const cols = $derived(
    bins.counts.map((c, i) => {
      const a = bins.edges[i], b = bins.edges[i + 1];
      if (!c || a >= hi.current) return null;
      const x0 = x(a), x1 = Math.min(x(b), 100);
      return { i, c, x0, x1, h: yH(c) };
    }).filter((d) => d !== null),
  );

  const xTicks = $derived.by(() => {
    const step = isZoom ? 0.1 : 0.5;
    const out: { v: number; pos: number; label: string }[] = [];
    for (let t = 1; t <= hi.current + 1e-9; t += step) {
      const v = Math.round(t * 10) / 10;
      out.push({ v, pos: x(v), label: isZoom ? v.toFixed(1) : String(v) });
    }
    return out;
  });
  const words = $derived(
    [
      { v: 1, label: 'not funny', cls: 'text-vote-1' },
      { v: 2, label: narrow ? 'somewhat' : 'somewhat funny', cls: 'text-vote-2' },
      { v: 3, label: 'funny', cls: 'text-vote-3' },
    ].filter((d) => d.v <= hi.current + 1e-9),
  );

  // ---- hover tooltip (mouse); every value is also in the table view ----
  let area: HTMLElement | undefined = $state();
  let tip: { i: number } | null = $state(null);
  function onMove(e: PointerEvent) {
    if (e.pointerType !== 'mouse' || !area) return;
    const r = area.getBoundingClientRect();
    const v = 1 + ((e.clientX - r.left) / r.width) * (hi.current - 1);
    const i = bins.counts.findIndex((c, k) => c > 0 && v >= bins.edges[k] && v < bins.edges[k + 1]);
    tip = i >= 0 ? { i } : null;
  }
  const binLabel = (i: number) => `${num(bins.edges[i], 2)}–${num(bins.edges[i + 1], 2)}`;
  // the table lists the wide bins in both views, so its labels must not follow the zoom
  const tableLabel = (i: number) => `${num(edges[i], 2)}–${num(edges[i + 1], 2)}`;
</script>

<div class="lab" bind:clientWidth={w}>
  <div class="drawcol">
    <button type="button" class="btn js-only" aria-controls="s01-slip" onclick={draw}>
      {cur ? 'Draw another' : 'Draw a random caption'}
    </button>
    <div class="tile slip" id="s01-slip">
      {#if cur}
        {#key cur.n}
          <div class="slip__in">
            <p class="kicker">Drawn at random</p>
            <CaptionQuote text={cur.text} size="lg" />
            <p class="small slip__meta">
              Average <span data-datum>{num(cur.mean, 2)}</span> from <span data-datum>{num(cur.votes)}</span> votes: higher than
              <span data-datum>{num(cur.below)}</span> of the <span data-datum>{num(nSample)}</span> sampled captions.
            </p>
          </div>
        {/key}
      {:else}
        <p class="kicker">The best caption of all</p>
        <CaptionQuote text={best.text} size="lg" />
        <p class="small slip__meta">
          Average <FactSpan f={facts.a2_c636_best_mean} />: the top of all <FactSpan f={facts.a2_c636_captions} />, and still nearer 'not funny' than 'funny'.
        </p>
      {/if}
    </div>
    <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
    <p class="note js-only">
      Each draw is one of <span data-datum>{num(bag.length)}</span> screened captions from a random sample of
      <span data-datum>{num(nSample)}</span> (of all <span data-datum>{num(nCaptions)}</span>); unscreened text is never shown.
    </p>
    <p class="note nojs-only">Draws come only from screened captions in a random sample of this drawing's captions.</p>
  </div>

  <figure class="fig" aria-labelledby="s01-fig-t">
    <div class="fig__head">
      <p class="fig__title" id="s01-fig-t">
        How the <FactSpan f={facts.a2_c636_captions} /> captions rated: average vote, from 'not funny' to 'funny'
      </p>
    </div>
    <div class="fig__controls controls js-only">
      <button type="button" class="pill" aria-pressed={zoomed} onclick={toggleZoom}>{zoomed ? 'Show the full scale' : 'Zoom in'}</button>
    </div>
    <p class="ax-y" aria-hidden="true">Number of captions <small>(per <span data-datum>{isZoom ? '0.01' : '0.05'}</span> points of rating)</small></p>
    <div class="fig__plot" bind:this={area} onpointermove={onMove} onpointerleave={() => (tip = null)} role="presentation">
      <Plot height={300} label="Histogram of the average rating of every caption for this drawing. All captions sit at the 'not funny' end of the scale." {xTicks} {yTicks} grid="y" baseline="bottom">
        {#snippet marks()}
          <line class="med" x1="{x(median)}%" x2="{x(median)}%" y1="100%" y2="4%" />
          {#if !isZoom && maxMean < 2}
            <line class="anno-line" x1="{x(2)}%" x2="{x(2)}%" y1="47%" y2="95%" />
          {/if}
          {#key pin.key}
            <g class="pin" class:pin--drawn={pin.kind === 'drawn'}>
              <line x1="{x(pin.v)}%" x2="{x(pin.v)}%" y1="100%" y2="14%" />
              <circle cx="{x(pin.v)}%" cy="14%" r="6" />
            </g>
          {/key}
        {/snippet}
        {#snippet overlay()}
          {#key isZoom}
            <div class="cols" in:fade={{ duration: toggled && !prefersReducedMotion.current ? 250 : 0 }}>
              {#each cols as c (c.i)}
                <span class="col" class:bg-you={c.i === pinBin} class:bg-context={c.i !== pinBin}
                  style:left="calc({c.x0}% + 1px)" style:width="max(1px, calc({c.x1 - c.x0}% - 2px))" style:height="{c.h}%"></span>
              {/each}
            </div>
          {/key}
          {#each yTicks as t, i (t.v)}
            <span class="ylab" style:top="{t.pos}%"><span data-datum>{num(t.v)}</span></span>
          {/each}
          <span class="dl medlab" style:left="{x(median)}%" style:top="4%">median <span data-datum>{num(median, 2)}</span></span>
          {#key pin.key}
            <span class="dl pinlab" class:pinlab--left={x(pin.v) > 62} style:left="{x(pin.v)}%" style:top="14%">{pin.label} <span data-datum>{num(pin.v, 2)}</span></span>
          {/key}
          {#if !isZoom && maxMean < 2}
            <span class="anno" style:left="{x(2)}%" style:top="30%">Not one caption<br />averages 'somewhat funny'</span>
            <span class="anno-head" style:left="{x(2)}%" style:top="95%"></span>
          {/if}
          {#if tip}
            <Tooltip x={(cols.find((c) => c.i === tip!.i)?.x0 ?? 0)} y={60} open>
              <div class="tip__value"><span data-datum>{num(bins.counts[tip.i])}</span> captions</div>
              <div class="tip__label">average <span data-datum>{binLabel(tip.i)}</span></div>
            </Tooltip>
          {/if}
        {/snippet}
      </Plot>
      <div class="words" aria-hidden="true">
        {#each words as d (d.v)}
          <span class="word" class:word--start={d.v === 1} class:word--end={Math.abs(d.v - hi.current) < 1e-6} style:left="{x(d.v)}%">{d.label}</span>
        {/each}
        {#if isZoom}
          <span class="word word--end" style:left="100%">{narrow ? 'somewhat funny' : "'somewhat funny' is at 2"} →</span>
        {/if}
      </div>
    </div>
    <p class="ax-x" aria-hidden="true">Average vote of each caption</p>
    <figcaption class="fig__caption">
      Not one caption averages as high as 'somewhat funny'. The median caption scores <FactSpan f={facts.a2_c636_median_mean} />; the best, <FactSpan f={facts.a2_c636_best_mean} />.
    </figcaption>
    <div class="sr-only" role="region" aria-label="How the captions rated: table">
        <table class="data-table">
          <thead><tr><th scope="col">Average rating (bin)</th><th scope="col" class="num">Captions</th></tr></thead>
          <tbody>
            {#each counts as c, i (i)}<tr><td>{tableLabel(i)}</td><td class="num">{num(c)}</td></tr>{/each}
          </tbody>
          <tfoot>
            <tr><th scope="row">median</th><td class="num">{num(median, 2)}</td></tr>
            <tr><th scope="row">best</th><td class="num">{num(best.mean, 2)}</td></tr>
          </tfoot>
        </table>
    </div>
  </figure>
</div>

<style>
  .lab { display: grid; gap: var(--gap); align-items: start; }
  @media (min-width: 1024px) { .lab { grid-template-columns: minmax(0, 4fr) minmax(0, 8fr); } }
  .drawcol { display: grid; gap: 1rem; align-content: start; justify-items: start; }
  .slip { width: 100%; display: grid; gap: 0.75rem; }
  .slip__in { display: grid; gap: 0.75rem; animation: slip-in 0.45s var(--ease-state) both; }
  .slip .kicker { margin: 0; }
  .slip__meta { color: var(--ink); }
  @keyframes slip-in { from { clip-path: inset(0 100% 0 -2rem); } to { clip-path: inset(0 0 0 -2rem); } }  /* -2rem: keep the hanging quote */

  .cols { position: absolute; inset: 0; }
  .col { position: absolute; bottom: 0; border-radius: 3px 3px 0 0; transition: background-color var(--dur-hover); }
  .ylab { position: absolute; left: 0; transform: translateY(calc(-100% - 3px)); font-size: var(--fs-chart); line-height: 1;
    color: var(--ink-2); white-space: nowrap; font-variant-numeric: tabular-nums;
    text-shadow: 0 0 3px var(--surface), 0 0 3px var(--surface); }
  .med { stroke: var(--ink-2); stroke-width: 1.5; }
  .medlab { transform: translate(6px, -50%); color: var(--ink-2); }
  .pin line { stroke: var(--c-mark); stroke-width: 1.5; }
  .pin circle { fill: var(--c-mark); stroke: var(--surface); stroke-width: 2; paint-order: stroke; }
  .pin--drawn line { stroke: var(--c-you); }
  .pin--drawn circle { fill: var(--c-you); }
  .pinlab { transform: translate(12px, -50%); font-weight: 600; }
  .pinlab--left { transform: translate(calc(-100% - 12px), -50%); }
  .pin, .pinlab { animation: pin-in 0.3s var(--ease-reveal) both; }
  @keyframes pin-in { from { opacity: 0; } }
  .anno { position: absolute; transform: translate(-50%, -50%); text-align: center; font-size: var(--fs-small); line-height: 1.3;
    color: var(--ink); white-space: nowrap; }
  .anno-line { stroke: var(--ink-2); stroke-width: 1.5; }
  .anno-head { position: absolute; width: 9px; height: 9px; border-right: 1.5px solid var(--ink-2); border-bottom: 1.5px solid var(--ink-2);
    transform: translate(-50%, -85%) rotate(45deg); }

  .words { position: relative; height: 1.6rem; margin-top: 0.15rem; }
  .word { position: absolute; top: 0; transform: translateX(-50%); display: inline-flex; align-items: center; gap: 0.4rem;
    font-size: var(--fs-chart); color: var(--ink); white-space: nowrap; }
  .word--start { transform: none; }
  .word--end { transform: translateX(-100%); }
  .word .sw { width: 10px; height: 10px; }
  @media (prefers-reduced-motion: reduce) {
    .pin, .pinlab, .slip__in { animation: none; }
  }
</style>
