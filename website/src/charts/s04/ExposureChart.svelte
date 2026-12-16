<script lang="ts">
  // s04 "Can you trust this data?" exposure spotlight (B3). Port of v1 s04.js. X2 card s04; X1 §5.1 geometry
  // (no viewBox, % coordinates, HTML text). States (story.s04): 0 "Even: the Reaper" (contest 636 scatter),
  // 1 "Uneven example" (contest 855 scatter), 2 "All pools" (histogram of per-contest exposure-rating
  // correlation; SSR / no-JS state = the h2's claim).
  // Motion: 0<->1 the 400 dots glide (paired by rating rank, as v1); 1->2 the 855 dots contract into the ringed
  // 855 marker while the bars fade in, 2->1 the reverse (I1 G2 M11: motion between v1 states only).
  // Steps drive the state at >=1024 with motion (scrollySteps); the pills drive it everywhere. Below that (or
  // reduced motion) v1's caption under the pills replaces the step stack once the island runs (W2_G3 I5).
  import { onMount } from 'svelte';
  import { gsap } from 'gsap';
  import Axis from '../Axis.svelte';
  import FactSpan from '../FactSpan.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { story } from '../../state/story.svelte';
  import { scrollySteps, requestRefresh, prefersReduced } from '../../motion';

  type Pt = [number, number]; // votes, mean rating
  type Side = { pts: Pt[]; sampled: number; n: number; min: number; max: number; median: number; rho: number; file: string };
  type H = { cu: number[]; ca: number[]; nU: number; nA: number; r636: number; r855: number; r540: number; c540: number };
  type F = { id: string; display: string };
  let { even, uneven, hist, f }: { even: Side; uneven: Side; hist: H; f: { a2_rho_uniform: F; a2_rho_uneven: F } } = $props();

  // ---- scatter geometry (shared by both contests, one area scale: v1) ----
  const vmax = Math.max(...even.pts.map((p) => p[0]), ...uneven.pts.map((p) => p[0]));
  const lv0 = Math.log(40), lv1 = Math.log(vmax * 1.15);
  const sx = (m: number) => Math.round((1 + ((m - 1) / 0.65) * 97) * 100) / 100;
  const sy = (v: number) => Math.round((96 - ((Math.log(v) - lv0) / (lv1 - lv0)) * 90) * 100) / 100;
  const k = 3.2 / Math.sqrt(even.median);
  const rad = (v: number) => Math.max(1.2, k * Math.sqrt(v));
  const n = Math.min(even.pts.length, uneven.pts.length);
  const PU = even.pts.slice(0, n).map((p) => ({ x: sx(p[1]), y: sy(p[0]), r: rad(p[0]) }));
  const PA = uneven.pts.slice(0, n).map((p) => ({ x: sx(p[1]), y: sy(p[0]), r: rad(p[0]) }));
  const xTicksS = [1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6].map((v) => ({ v, pos: sx(v), label: num(v, 1) }));
  const yTicksS = [50, 100, 200, 500, 1000].filter((v) => sy(v) >= 2).map((v) => ({ v, pos: sy(v), label: num(v) }));
  const iBest = uneven.pts.slice(0, n).reduce((b, p, i, a) => (p[0] > a[b][0] ? i : b), 0); // shown most
  const yMaxU = sy(even.max);

  // ---- histogram geometry (20 bins of 0.05) ----
  const NB = 20, BW = 0.05;
  const bin = (v: number) => Math.max(0, Math.min(NB - 1, Math.floor(v / BW + 1e-9)));
  const cmax = Math.max(...hist.cu.map((c, i) => c + hist.ca[i]));
  const hy = (c: number) => Math.round((100 - (c / cmax) * 84) * 100) / 100; // top 16% kept for labels
  const hx = (v: number) => Math.round(v * 10000) / 100;
  const xTicksH = [0, 0.25, 0.5, 0.75, 1].map((v) => ({ v, pos: hx(v), label: num(v, v % 0.5 ? 2 : v ? 1 : 0) }));
  const b636 = bin(hist.r636), b855 = bin(hist.r855);
  const ring636 = { x: hx(hist.r636), y: hy(hist.cu[b636]) };
  const m855 = { x: hx((b855 + 0.5) * BW), y: Math.round(((hy(hist.cu[b855]) + hy(hist.cu[b855] + hist.ca[b855])) / 2) * 100) / 100 };
  const iA = hist.ca.reduce((b, c, i, a) => (c > a[b] ? i : b), 0);

  const ROLE_LABELS = ['Even: the Reaper', 'Uneven example', 'All contests'];
  let mounted = $state(false);
  let st: 0 | 1 | 2 = $state(2);
  // dot positions (current layout); SSR state 2 starts with the 855 layout collapsed into its marker
  let pos: { x: number; y: number; r: number }[] = $state.raw(PA.map(() => ({ x: m855.x, y: m855.y, r: 0.5 })));
  let layout: 0 | 1 | 'c' = $state('c');
  let host: HTMLElement, live: HTMLElement, cap: HTMLElement;
  let tw: gsap.core.Tween | null = null;

  const scene = () => host?.closest<HTMLElement>('[data-sticky-scene]') ?? null;

  function svgLabel(s: number) {
    if (s === 2) return `Histogram of the exposure–rating correlation in every contest. The ${hist.nU} even contests all sit near zero; most of the ${hist.nA} uneven contests sit near one. Contest ${hist.c540} is drawn apart as a separate replication case.`;
    const src = s ? uneven : even;
    return `${s ? `Contest ${uneven.file}, uneven exposure` : 'Contest 636, even exposure'}: ${src.sampled} captions placed by mean rating, dot area by votes. Correlation between votes and rating in this contest: ${num(src.rho, 2)}${s ? '. The most-shown captions are the best-rated ones.' : '. All captions got about the same number of votes.'}`;
  }

  function moveDots(to: { x: number; y: number; r: number }[], dur: number) {
    tw?.kill();
    const from = pos.slice();
    if (dur <= 0 || prefersReduced()) { pos = to; return; }
    const o = { k: 0 };
    tw = gsap.to(o, { k: 1, duration: dur, ease: 'power2.inOut',
      onUpdate: () => { pos = from.map((a, i) => ({ x: a.x + (to[i].x - a.x) * o.k, y: a.y + (to[i].y - a.y) * o.k, r: a.r + (to[i].r - a.r) * o.k })); } });
  }

  function apply(s: 0 | 1 | 2, animate: boolean) {
    const dur = animate ? 0.5 : 0;
    if (s === 2) {
      // only the 855 dots collapse into the 855 marker; the Reaper's dots just fade
      if (layout === 1) moveDots(PA.map(() => ({ x: m855.x, y: m855.y, r: 0.5 })), dur);
      layout = layout === 1 || layout === 'c' ? 'c' : layout;
    } else {
      const to = s ? PA : PU;
      if (layout === 'c' && s === 0) pos = PU; // jump while invisible
      moveDots(to, layout === 'c' && s === 0 ? 0 : dur);
      layout = s;
    }
    st = s;
    if (cap) fillCap(s);
  }

  function fillCap(s: number) {
    const card = scene()?.querySelector(`[data-step="${s}"] .step__card`);
    cap.replaceChildren(...(card ? Array.from(card.childNodes).map((c) => c.cloneNode(true)) : []));
  }

  function choose(s: 0 | 1 | 2) {
    story.s04 = s;
    announce(live, svgLabel(s));
  }

  onMount(() => {
    mounted = true;
    const sc = scene();
    // reader arrives from above: start at state 0 ("Compare the two below"); deep link: keep the h2 state
    if (host.getBoundingClientRect().top > innerHeight && story.s04 === 2) story.s04 = 0;
    apply(story.s04, false);
    sc?.setAttribute('data-cap', '');
    const off = sc ? scrollySteps(sc, (e) => { story.s04 = e.index as 0 | 1 | 2; }) : () => {};
    requestRefresh();
    return () => { off(); tw?.kill(); sc?.removeAttribute('data-cap'); };
  });

  $effect(() => {
    const s = story.s04;
    if (mounted && s !== st) apply(s, true);
  });
</script>

<div class="s04" bind:this={host}>
  <div class="seg js-only" role="group" aria-label="What the chart shows">
    {#each ROLE_LABELS as l, i (l)}
      <button type="button" class="pill" aria-pressed={st === i} onclick={() => choose(i as 0 | 1 | 2)}>{l}</button>
    {/each}
  </div>
  <p class="s04-cap" bind:this={cap}></p>
  <p class="s04-head">Typical correlation between exposure and rating: <span class="badge">even&nbsp;<FactSpan f={f.a2_rho_uniform} /></span> <span class="badge s04-b-a">uneven&nbsp;<FactSpan f={f.a2_rho_uneven} /></span></p>

  <p class="s04-ytitle ax-y" aria-hidden="true">{#if st !== 2}Times each caption was shown <small>(votes, log scale)</small>{:else}Number of contests <small>(solid: even exposure, hatched: uneven)</small>{/if}</p>
  <div class="plot s04-plot" style:--y-gutter="44px">
    {#if st !== 2}<Axis orient="y" ticks={yTicksS} />{:else}<div class="plot__y"></div>{/if}
    <div class="plot__area">
      <!-- state 2: the histogram (HTML bars: solid even, hatched uneven) -->
      <div class="s04-bars" class:is-on={st === 2} aria-hidden="true">
        {#each hist.cu as c, i (i)}
          {#if c}<span class="s04-bar is-u" style:left="{hx(i * BW)}%" style:top="{hy(c)}%" style:bottom="0"></span>{/if}
          {#if hist.ca[i]}<span class="s04-bar is-a" style:left="{hx(i * BW)}%" style:top="{hy(c + hist.ca[i])}%" style:height="calc({hy(c) - hy(c + hist.ca[i])}% - 2px)"></span>{/if}
        {/each}
      </div>
      <svg class="plot__svg" role="img" aria-label={svgLabel(st)} focusable="false">
        {#if st !== 2}{#each yTicksS as t (t.v)}<line class="gridline" x1="0" x2="100%" y1="{t.pos}%" y2="{t.pos}%" />{/each}{/if}
        <line class="baseline" x1="0" x2="100%" y1="100%" y2="100%" />
        <g class="s04-dots" class:is-off={st === 2} class:is-a={layout === 1 || layout === 'c'} aria-hidden="true">
          {#each pos as p, i (i)}<circle class="s04-dot" cx="{p.x}%" cy="{p.y}%" r={p.r} />{/each}
        </g>
        <g class="s04-marks" class:is-on={st === 2} aria-hidden="true">
          <circle class="reaper-ring" cx="{ring636.x}%" cy="{ring636.y}%" r="7" style:transform="translateY(-4px)" />
          <circle class="s04-855" cx="{m855.x}%" cy="{m855.y}%" r="5" />
        </g>
      </svg>
      <div class="plot__layer" aria-hidden="true">
        {#if st === 0}
          <span class="dl s04-title">Contest 636, the Reaper: even exposure</span>
          <span class="dl" style:left="{sx(1.35)}%" style:top="max(1.6rem, calc({yMaxU}% - 1.4rem))" style:transform="translateX(-50%)"><span class="s04-wide">every caption shown about equally often</span><span class="s04-narrow">all shown about equally</span></span>
        {:else if st === 1}
          <span class="dl s04-title">Contest <span data-datum>{uneven.file}</span>: uneven exposure</span>
          <span class="dl" style:left="{PA[iBest].x}%" style:top="{PA[iBest].y}%" style:transform="translate(calc(-100% - {PA[iBest].r + 8}px), -50%)">shown most, rated high</span>
        {:else}
          <span class="dl" style:left="{ring636.x}%" style:top="{ring636.y}%" style:transform="translate(14px, -1.9rem)"><span data-datum>{hist.nU}</span> even contests</span>
          <span class="dl s04-reaper" style:left="{ring636.x}%" style:top="{ring636.y}%" style:transform="translate(14px, -0.55rem)">Reaper</span>
          <span class="dl" style:left="{hx((iA + 1) * BW)}%" style:top="{hy(hist.cu[iA] + hist.ca[iA])}%" style:transform="translate(-100%, -1.6rem)"><span data-datum>{hist.nA}</span> uneven (hatched)</span>
        {/if}
      </div>
    </div>
    <Axis orient="x" ticks={st === 2 ? xTicksH : xTicksS} />
  </div>
  <p class="s04-xtitle ax-x" aria-hidden="true" data-nolint>{#if st === 2}How strongly exposure goes with rating in each contest <small>(correlation; 0 = no link)</small>{:else}Average vote of each caption <small>(1 = not funny, 3 = funny)</small>{/if}</p>
  <p class="s04-540" aria-hidden="true">{#if st === 2}<span class="s04-540__mark" style:left="calc(44px + (100% - 44px) * {hist.r540})"></span><span class="s04-540__lab" style:left="calc(44px + (100% - 44px) * {hist.r540})">contest <span data-datum>{hist.c540}</span> (random allocation): a separate replication case</span>{/if}</p>
  <p class="s04-key">
    {#if st === 2}
      Each bar counts contests. Solid: even exposure. Hatched: uneven exposure, analysed separately. Correlation <span data-nolint>0</span> means exposure tells you nothing about the rating.
    {:else}
      {@const src = st ? uneven : even}
      A random sample of <span data-datum>{src.sampled}</span> of <span data-datum>{num(src.n)}</span> captions. Height and dot area = times shown; in the whole contest, from <span data-datum>{num(src.min)}</span> to <span data-datum>{num(src.max)}</span> votes per caption.
      {#each [100, 1000] as v (v)}<span class="s04-lg"><svg width={2 * rad(1000) + 4} height={2 * rad(1000) + 4} aria-hidden="true" focusable="false"><circle class="s04-dot" class:is-a={st === 1} cx={rad(1000) + 2} cy={rad(1000) + 2} r={rad(v)} /></svg> <span data-datum>{num(v)}</span> votes</span>{/each}
    {/if}
  </p>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .s04 { display: grid; gap: 0.7rem; min-width: 0; }
  .s04-cap { display: none; font-size: var(--fs-body); line-height: 1.5; border-left: 3px solid var(--axis); padding: 0.1rem 0 0.1rem 0.8rem; max-width: var(--measure); }
  .s04-head { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem; font-size: var(--fs-small); color: var(--ink-2); }
  .s04-head .badge :global(.fact) { text-decoration-color: currentColor; }
  .s04-plot { --plot-h: var(--plot-h-main); }
  @media (min-width: 1024px) { .s04-plot { --plot-h: clamp(300px, calc(100svh - var(--nav-offset) - 26rem), var(--plot-h-main)); } }
  .s04-plot .plot__area { overflow: visible; }

  .s04-dot { fill: color-mix(in oklab, var(--c-uniform) 55%, transparent); stroke: var(--c-uniform); stroke-width: 1; }
  .s04-dots.is-a .s04-dot, .s04-dot.is-a { fill: color-mix(in oklab, var(--c-adaptive) 30%, transparent); stroke: var(--ink-2); stroke-opacity: 0.9; }
  .s04-dots { transition: opacity 0.3s 0.4s; }
  .s04-dots.is-off { opacity: 0; }
  .s04-bars, .s04-marks { opacity: 0; transition: opacity 0.35s 0.25s; }
  .s04-bars.is-on, .s04-marks.is-on { opacity: 1; }
  .s04-bars { position: absolute; inset: 0; }
  .s04-bar { position: absolute; width: calc(5% - 2px); margin-left: 1px; }
  .s04-bar.is-u { background: var(--c-uniform); border-radius: 0; }
  .s04-bar.is-a { border-radius: 4px 4px 0 0; border: 1px solid var(--ink-2);
    background: repeating-linear-gradient(45deg, var(--ink-2) 0 1px, color-mix(in oklab, var(--c-adaptive) 35%, var(--surface)) 1px 5px); }
  .s04-855 { fill: none; stroke: var(--c-mark); stroke-width: 2; }
  .s04-title { left: 0; top: 0; font-weight: 600; }
  .s04-reaper { font-weight: 600; }
  .s04-xtitle { position: relative; margin-left: 44px; }
  .s04-ytitle { min-height: 1.25rem; line-height: 1.25rem; margin-bottom: 0.25rem; } /* fixed: same plot offset in every state (I3 G3 I-1) */
  .s04-540 { position: relative; height: 1.6rem; font-size: var(--fs-chart); }
  .s04-540__mark { position: absolute; top: 0.3rem; width: 10px; height: 10px; margin-left: -5px; border-radius: 50%; box-shadow: inset 0 0 0 1.5px var(--ink); }
  .s04-540__lab { position: absolute; top: 0; margin-left: 12px; white-space: nowrap; color: var(--ink); }
  .s04-key { font-size: var(--fs-small); line-height: 1.5; color: var(--ink-2); min-height: 3em; }
  /* I3 G3 I-1: every state has the same stage height (no layout shift while the stage is sticky) */
  @media (min-width: 1024px) {
    .s04-head { min-height: 3.4rem; align-content: flex-start; }
    .s04-key { min-height: 4.6em; }
  }
  .s04-lg { display: inline-flex; align-items: center; gap: 0.3rem; margin-right: 0.9rem; white-space: nowrap; vertical-align: middle; }
  .s04-lg svg { overflow: visible; }
  .s04-narrow { display: none; }
  @media (max-width: 600px) {
    .s04-wide { display: none; }
    .s04-narrow { display: inline; }
    .s04 .seg { display: flex; }
    .s04 .seg .pill { flex: 1 1 auto; padding: 0 0.8em; }
    .s04-540__lab { white-space: normal; max-width: 60vw; }
  }
  /* not the full scrolly variant: v1's caption under the pills replaces the step stack (set by the island) */
  @media (max-width: 1023.98px), (prefers-reduced-motion: reduce) {
    :global([data-cap]) .s04-cap { display: block; }
  }
</style>
