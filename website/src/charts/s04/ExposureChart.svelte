<script lang="ts">
  // s04: how evenly votes were shared out. States (story.s04): 0 and 1 = the captions of one contest each,
  // 2 = every contest, appearing with the scroll, 3 = every contest, the even ones lit (SSR / no-JS state).
  // Both pictures stay in the DOM in one grid cell, so the stage has the same height in every state; the one
  // not shown is inert, out of reach for the keyboard and screen readers.
  import { onMount, untrack } from 'svelte';
  import { gsap } from 'gsap';
  import { ScrollTrigger } from 'gsap/ScrollTrigger';
  import Axis from '../Axis.svelte';
  import Tooltip from '../Tooltip.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { story } from '../../state/story.svelte';
  import { scene, scrollySteps, requestRefresh, prefersReduced } from '../../motion';

  type Side = { pts: [votes: number, rating: number][]; sampled: number; n: number; min: number; max: number; median: number; rho: number; file: string };
  type Row = [contest: number, gini: number, rho: number, group: 'even' | 'uneven' | 'random', corrupted: 0 | 1];
  let { even, uneven, audit }: { even: Side; uneven: Side; audit: Row[] } = $props();
  const pct = (x: number) => Math.round(x * 10000) / 100;

  // ---- one contest: both share the axes and the area scale, so the two pictures compare ----
  const vmax = Math.max(...[...even.pts, ...uneven.pts].map((p) => p[0]));
  const LV = [Math.log(40), Math.log(vmax * 1.15)];
  const sx = (rating: number) => pct(0.01 + ((rating - 1) / 0.65) * 0.97);
  const sy = (votes: number) => pct(0.96 - ((Math.log(votes) - LV[0]) / (LV[1] - LV[0])) * 0.9);
  const rad = (votes: number) => Math.max(1.2, 3.2 * Math.sqrt(votes / even.median));
  const n = Math.min(even.pts.length, uneven.pts.length);
  const DOTS = [even, uneven].map((s) => s.pts.slice(0, n).map((p) => ({ x: sx(p[1]), y: sy(p[0]), r: rad(p[0]) })));
  const ratingTicks = [1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6].map((v) => ({ v, pos: sx(v), label: num(v, 1) }));
  const voteTicks = [50, 100, 200, 500, 1000].filter((v) => sy(v) >= 2).map((v) => ({ v, pos: sy(v), label: num(v) }));
  const top = DOTS[1].reduce((a, b) => (b.y < a.y ? b : a)); // the caption shown most in the uneven contest

  // ---- every contest: two panels, one x axis ----
  const N = audit.length;
  const cx = (contest: number) => pct((contest - 503) / (902 - 503));
  const ticksTo = (max: number) => [0, 0.2, 0.4, 0.6, 0.8, 1].filter((v) => v <= max).map((v) => ({ v, pos: pct(1 - v / max), label: num(v, v % 1 ? 1 : 0) }));
  const PANELS = [{ k: 1, max: 0.9 }, { k: 2, max: 1 }].map((p) => ({ ...p, y: (v: number) => pct(1 - v / p.max), ticks: ticksTo(p.max) }));
  const contestTicks = [550, 600, 650, 700, 750, 800, 850].map((v) => ({ v, pos: cx(v), label: String(v) }));
  const idx = (g: Row[3]) => audit.flatMap((r, i) => (r[3] === g ? [i] : []));
  const EVEN = idx('even'), UNEVEN = idx('uneven'), RANDOM = idx('random')[0];
  const REAPER = audit.findIndex((r) => r[0] === 636), EXAMPLE = audit.findIndex((r) => r[0] === Number(uneven.file));
  const band = { x: cx(audit[EVEN[0]][0] - 0.8), w: cx(audit[EVEN[EVEN.length - 1]][0] + 0.8) - cx(audit[EVEN[0]][0] - 0.8) };
  // each label sits at a height (in data units, one per panel) that is free of dots; null = right of the mark
  const LABELS = [
    { i: REAPER, at: [0.11, 0.14] }, { i: EXAMPLE, at: [0.58, 0.42] }, { i: RANDOM, at: [null, 0.2] },
  ];
  const GROUP = { even: 'even contest', uneven: 'uneven contest', random: 'random allocation' } as const;
  const CROSS = 'M-3.5 -3.5 L3.5 3.5 M3.5 -3.5 L-3.5 3.5', DIAMOND = 'M0 -5.5 L5.5 0 L0 5.5 L-5.5 0 Z';

  const st = $derived(story.s04);
  let mounted = $state(false);
  let side: 0 | 1 = $state(0); // the contest in the scatter plot; kept while it fades out
  let dots = $state.raw(DOTS[0]);
  let progress = $state(1); // how far step 2 has scrolled by
  let play: number | null = $state(null); // contests shown so far while the pill's one-shot runs
  const shown = $derived(play ?? (st === 3 ? N : st === 2 ? Math.round(progress * N) : 0));
  const lit = $derived(st === 3 && play === null);

  let sel = $state(REAPER), open = $state(false), hot: 0 | 1 = $state(0); // picked contest, and the panel with the tooltip
  const row = $derived(audit[sel]);
  const picked = $derived(open && sel < shown);
  const corrupted = 'the vote counts in this file are corrupted';
  const valuetext = $derived(`Contest ${row[0]}${sel === REAPER ? ', the Reaper' : ''}, ${GROUP[row[3]]}: Gini index ${num(row[1], 2)}, ρ ${num(row[2], 2)}${row[4] ? `; ${corrupted}` : ''}`);

  let host: HTMLElement, cap: HTMLElement, live: HTMLElement, panels: HTMLElement;
  let glide: gsap.core.Tween | undefined, shot: gsap.core.Tween | undefined;

  const ALL = 'Every contest from the oldest to the newest, in two panels: how unequally votes were shared (Gini index) and how closely votes follow the rating (ρ). The even contests and the one with random allocation sit near zero in both; apart from a few with corrupted vote counts, the uneven contests sit higher in at least one.';
  const describe = (s: number) => s >= 2 ? ALL
    : `${s ? `Contest ${uneven.file}` : 'Contest 636, the Reaper'}: ${[even, uneven][s].sampled} captions by average vote and number of votes. Correlation ρ ${num([even, uneven][s].rho, 2)}: ${s ? 'the captions shown most are the best rated' : 'every caption was shown about equally often'}.`;

  function choose(i: number) {
    story.s04 = (i === 2 ? 3 : i) as 0 | 1 | 3;
    announce(live, describe(i));
    if (i !== 2 || prefersReduced()) return;
    shot?.kill();
    const o = { k: 0 };
    play = 0;
    shot = gsap.to(o, { k: N, duration: 1.2, ease: 'none', onUpdate: () => { play = Math.round(o.k); }, onComplete: () => { play = null; } });
  }

  function showSide(s: 0 | 1, animate: boolean) {
    side = s;
    glide?.kill();
    if (!animate || prefersReduced()) { dots = DOTS[s]; return; }
    const from = dots, to = DOTS[s], o = { k: 0 };
    glide = gsap.to(o, { k: 1, duration: 0.5, ease: 'power2.inOut', onUpdate: () => {
      dots = from.map((a, i) => ({ x: a.x + (to[i].x - a.x) * o.k, y: a.y + (to[i].y - a.y) * o.k, r: a.r + (to[i].r - a.r) * o.k }));
    } });
  }

  let before = 3;
  $effect(() => {
    const s = st;
    untrack(() => {
      if (s !== 3) { shot?.kill(); play = null; }
      if (s < 2) showSide(s as 0 | 1, before < 2);
      before = s;
      const steps = s < 2 ? [s] : [2, 3];
      cap.replaceChildren(...steps.flatMap((k) => Array.from(host.closest('[data-sticky-scene]')?.querySelectorAll(`[data-step="${k}"] .step__card > *`) ?? [], (c) => c.cloneNode(true))));
    });
  });

  onMount(() => {
    mounted = true;
    const sc = host.closest<HTMLElement>('[data-sticky-scene]');
    // a reader who arrives from above starts with the first contest; a deep link keeps the complete picture
    if (host.getBoundingClientRect().top > innerHeight) story.s04 = 0;
    sc?.setAttribute('data-cap', '');
    const offSteps = sc ? scrollySteps(sc, (e) => { story.s04 = e.index as 0 | 1 | 2 | 3; }) : undefined;
    const offScrub = sc ? scene(sc, (v) => {
      if (v !== 'full') return;
      ScrollTrigger.create({ trigger: sc.querySelector('[data-step="2"]'), start: 'top 55%', end: 'bottom 90%',
        onRefresh: (self) => { progress = self.progress; },
        onUpdate: (self) => { progress = self.progress; if (self.isActive) story.s04 = 2; } }); // scrolling takes over from a pill
      return () => { progress = 1; };
    }) : undefined;
    requestRefresh();
    return () => { offSteps?.(); offScrub?.(); glide?.kill(); shot?.kill(); sc?.removeAttribute('data-cap'); };
  });

  function pick(e: PointerEvent | MouseEvent) {
    const boxes = Array.from(panels.querySelectorAll('.plot__area'), (a) => a.getBoundingClientRect());
    hot = e.clientY < (boxes[0].bottom + boxes[1].top) / 2 ? 0 : 1;
    const b = boxes[hot], { k, y } = PANELS[hot];
    let best = Infinity;
    for (let i = 0; i < shown; i++) {
      const dx = b.left + (cx(audit[i][0]) / 100) * b.width - e.clientX;
      const dy = (b.top + (y(audit[i][k] as number) / 100) * b.height - e.clientY) * 0.35; // mostly by contest number
      if (dx * dx + dy * dy < best) { best = dx * dx + dy * dy; sel = i; }
    }
    open = true;
  }
  function key(e: KeyboardEvent) {
    if (e.key === 'Escape') { open = false; return; }
    const to = ({ ArrowRight: sel + 1, ArrowUp: sel + 1, ArrowLeft: sel - 1, ArrowDown: sel - 1, PageUp: sel + 10, PageDown: sel - 10, Home: 0, End: N - 1 } as Record<string, number>)[e.key];
    if (to === undefined) return;
    e.preventDefault();
    sel = Math.max(0, Math.min(shown - 1, to));
    open = true;
  }
</script>

<svelte:window onpointerdown={(e) => { if (open && !panels.contains(e.target as Node)) open = false; }} />

{#snippet mark(i: number, p: (typeof PANELS)[number])}
  {@const r = audit[i]}
  {@const y = p.y(r[p.k] as number)}
  {#if r[3] === 'random' || r[4]}
    <svg class="at" x="{cx(r[0])}%" y="{y}%"><path class="m {r[4] ? 'is-corrupted' : 'is-random'}" class:is-off={i >= shown} d={r[4] ? CROSS : DIAMOND} /></svg>
  {:else}
    <circle class="m is-{r[3]}" class:is-off={i >= shown} cx="{cx(r[0])}%" cy="{y}%" r={r[3] === 'even' ? 3.4 : 2.6} />
  {/if}
{/snippet}

<div class="s04" bind:this={host}>
  <div class="seg js-only" role="group" aria-label="What the chart shows">
    <button type="button" class="pill" aria-pressed={st === 0} onclick={() => choose(0)}>The Reaper: even</button>
    <button type="button" class="pill" aria-pressed={st === 1} onclick={() => choose(1)}><span>Contest <span data-datum>{uneven.file}</span>: uneven</span></button>
    <button type="button" class="pill" aria-pressed={st >= 2} onclick={() => choose(2)}>All contests</button>
  </div>

  <div class="views">
    <!-- one contest -->
    <div class="view one" class:is-on={st < 2} inert={st >= 2}>
      <p class="one__title">{#if side}Contest <span data-datum>{uneven.file}</span>: some captions were shown far more often than others{:else}The Reaper (contest <span data-datum>636</span>): every caption was shown about equally often{/if}</p>
      <p class="ax-y" aria-hidden="true">Times each caption was shown <small>(votes, log scale)</small></p>
      <div class="plot" style:--y-gutter="44px">
        <Axis orient="y" ticks={voteTicks} />
        <div class="plot__area">
          <svg class="plot__svg" role="img" aria-label={describe(side)} focusable="false">
            {#each voteTicks as t (t.v)}<line class="gridline" x1="0" x2="100%" y1="{t.pos}%" y2="{t.pos}%" />{/each}
            <line class="baseline" x1="0" x2="100%" y1="100%" y2="100%" />
            <g class:is-uneven={side === 1}>{#each dots as d, i (i)}<circle class="dot" cx="{d.x}%" cy="{d.y}%" r={d.r} />{/each}</g>
          </svg>
          <div class="plot__layer" aria-hidden="true">
            {#if side}<span class="dl" style:left="{top.x}%" style:top="{top.y}%" style:transform="translate(calc(-100% - {top.r + 8}px), -50%)">shown most, rated high</span>{/if}
          </div>
        </div>
        <Axis orient="x" ticks={ratingTicks} />
      </div>
      <p class="ax-x" aria-hidden="true" data-nolint>Average vote of each caption <small>(1 = not funny, 3 = funny)</small></p>
      {#each [[even, uneven][side]] as s}
        <p class="one__key">
          A random <span data-datum>{s.sampled}</span> of the contest’s <span data-datum>{num(s.n)}</span> captions, which got from <span data-datum>{num(s.min)}</span> to <span data-datum>{num(s.max)}</span> votes each.
          <span class="sizes">Dot area = votes:{#each [100, 1000] as v (v)}<span class="size" class:is-uneven={side === 1}><svg width={2 * rad(v) + 2} height={2 * rad(v) + 2} aria-hidden="true" focusable="false"><circle class="dot" cx={rad(v) + 1} cy={rad(v) + 1} r={rad(v)} /></svg><span data-datum>{num(v)}</span></span>{/each}</span>
        </p>
      {/each}
    </div>

    <!-- every contest -->
    <div class="view all" class:is-on={st >= 2} class:is-lit={lit} inert={st < 2}>
      <ul class="legend-row">
        <li><svg width="12" height="12" aria-hidden="true"><circle class="m is-even" cx="6" cy="6" r="4" /></svg><span><span data-datum>{EVEN.length}</span> even contests</span></li>
        <li><svg width="12" height="12" aria-hidden="true"><circle class="m is-uneven" cx="6" cy="6" r="3.5" /></svg><span><span data-datum>{UNEVEN.length}</span> uneven contests</span></li>
        <li><svg width="12" height="12" viewBox="-6 -6 12 12" aria-hidden="true"><path class="m is-random" d={DIAMOND} /></svg><span>contest <span data-datum>{audit[RANDOM][0]}</span> (random allocation)</span></li>
        <li><svg width="12" height="12" viewBox="-6 -6 12 12" aria-hidden="true"><path class="m is-corrupted" d={CROSS} /></svg>uneven contest with corrupted vote counts</li>
      </ul>
      <!-- svelte-ignore a11y_no_noninteractive_tabindex -->
      <div class="panels" bind:this={panels} role={mounted ? 'slider' : 'img'} tabindex={mounted ? 0 : undefined}
        aria-label={mounted ? 'Every contest, oldest to newest: browse them with the arrow keys' : ALL}
        aria-valuemin={mounted ? audit[0][0] : undefined} aria-valuemax={mounted ? audit[N - 1][0] : undefined}
        aria-valuenow={mounted ? row[0] : undefined} aria-valuetext={mounted ? valuetext : undefined}
        onkeydown={key} onclick={pick} onpointermove={(e) => { if (e.pointerType === 'mouse') pick(e); }}
        onpointerleave={(e) => { if (e.pointerType === 'mouse') open = false; }}
        onfocus={() => { if (panels.matches(':focus-visible')) open = true; }} onblur={() => { open = false; }}>
        {#each PANELS as p, j (j)}
          <p class="ax-y" data-nolint>{#if j}How closely votes follow the rating <small>(ρ; 0 = no link, 1 = a perfect match)</small>{:else}How unequally votes were shared <small>(Gini index; 0 = every caption got the same number)</small>{/if}</p>
          <div class="plot" style:--y-gutter="30px">
            <Axis orient="y" ticks={p.ticks} />
            <div class="plot__area">
              <svg class="plot__svg" aria-hidden="true" focusable="false">
                <rect class="band" x="{band.x}%" width="{band.w}%" y="0" height="100%" />
                {#each p.ticks as t (t.v)}<line class={t.v ? 'gridline' : 'baseline'} x1="0" x2="100%" y1="{t.pos}%" y2="{t.pos}%" />{/each}
                {#if picked}<line class="guide" x1="{cx(row[0])}%" x2="{cx(row[0])}%" y1="0" y2="100%" />{/if}
                {#each LABELS as l (l.i)}{#if l.at[j] !== null}<line class="leader" class:is-off={l.i >= shown} x1="{cx(audit[l.i][0])}%" x2="{cx(audit[l.i][0])}%" y1="{p.y(audit[l.i][p.k] as number)}%" y2="{p.y(l.at[j])}%" />{/if}{/each}
                <g class="uneven">{#each UNEVEN as i (i)}{@render mark(i, p)}{/each}</g>
                {#each EVEN as i (i)}{@render mark(i, p)}{/each}
                {@render mark(RANDOM, p)}
                {#each [REAPER, EXAMPLE] as i (i)}<circle class="m reaper-ring" class:is-off={i >= shown} cx="{cx(audit[i][0])}%" cy="{p.y(audit[i][p.k] as number)}%" r="7" />{/each}
                {#if picked}<circle class="pick" cx="{cx(row[0])}%" cy="{p.y(row[p.k] as number)}%" r="5" />{/if}
              </svg>
              <div class="plot__layer" aria-hidden="true">
                {#if !j}<span class="dl band__label" style:left="{band.x}%"><span data-datum>{EVEN.length}</span> even contests</span>{/if}
                {#each LABELS as l (l.i)}
                  {@const r = audit[l.i]}
                  {@const v = r[p.k] as number}
                  {@const at = l.at[j]}
                  <span class="dl name" class:is-off={l.i >= shown} style:left="{cx(r[0])}%" style:top="{p.y(at ?? v)}%"
                    style:transform={at === null ? 'translate(10px, -50%)' : `translate(-50%, ${at > v ? '-100%' : '0'})`}
                    >{#if l.i === REAPER}the Reaper{:else}<span class="name__word">contest&nbsp;</span><span data-datum>{r[0]}</span>{/if}</span>
                {/each}
              </div>
              <Tooltip x={cx(row[0])} y={p.y(row[p.k] as number)} open={picked && hot === j}>
                <p class="tip__value">Contest <span data-datum>{row[0]}</span>{sel === REAPER ? ', the Reaper' : ''}</p>
                <p class="tip__label">{GROUP[row[3]]}</p>
                <p>Gini index <b data-datum>{num(row[1], 2)}</b></p>
                <p>ρ <b data-datum>{num(row[2], 2)}</b></p>
                {#if row[4]}<p class="tip__label">{corrupted}</p>{/if}
              </Tooltip>
            </div>
            {#if j}<Axis orient="x" ticks={contestTicks} />{/if}
          </div>
        {/each}
      </div>
      <p class="ax-x" aria-hidden="true">Contest number <small>(oldest to newest)</small></p>
    </div>
  </div>

  <!-- outside the scrolly variant the text of the current step goes here, under the chart so that the pills stay next to it -->
  <div class="s04-cap" bind:this={cap}></div>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .s04 { display: grid; gap: 0.75rem; min-width: 0; --panel-h: 170px; }
  .seg { justify-self: start; }
  .views { display: grid; min-width: 0; }
  .view { grid-area: 1 / 1; min-width: 0; display: flex; flex-direction: column; opacity: 0; visibility: hidden; transition: opacity 0.3s, visibility 0.3s; }
  .view.is-on { opacity: 1; visibility: visible; }
  .plot__area, .plot__svg { overflow: visible; }

  /* one contest: the plot takes whatever height the other picture leaves */
  .one .plot { flex: 1; grid-template-rows: minmax(0, 1fr) auto; }
  .one .plot__area { height: auto; }
  .one__title { font: 600 1.0625rem/1.3 var(--ff-display); margin-bottom: 0.6rem; }
  .one__key { margin-top: 0.5rem; font-size: var(--fs-chart); line-height: 1.5; color: var(--ink-2); }
  .dot { fill: color-mix(in oklab, var(--c-uniform) 55%, transparent); stroke: var(--c-uniform); stroke-width: 1; }
  .is-uneven .dot { fill: color-mix(in oklab, var(--c-adaptive) 30%, transparent); stroke: var(--ink-2); }
  .sizes { display: inline-block; white-space: nowrap; }
  .size { display: inline-flex; align-items: center; gap: 0.3rem; margin-left: 0.5rem; vertical-align: middle; }

  /* every contest */
  .legend-row { margin-bottom: 0.6rem; }
  .panels { border-radius: 4px; cursor: crosshair; touch-action: pan-y; }
  .panels:focus-visible { outline: var(--ring-w) solid var(--link); outline-offset: 4px; }
  .panels .plot { --plot-h: var(--panel-h); }
  .panels .ax-y { margin-bottom: 0.6rem; }
  .plot + .ax-y { margin-top: 1.1rem; }
  .at { overflow: visible; }
  .m { transform-box: fill-box; transform-origin: center; transition: opacity 0.25s, transform 0.25s; }
  .m.is-off { transform: scale(0); }
  .is-off { opacity: 0; }
  .m.is-even { fill: var(--c-uniform); }
  .m.is-uneven { fill: color-mix(in oklab, var(--c-adaptive) 30%, transparent); stroke: var(--ink-2); stroke-width: 1; }
  .m.is-corrupted { stroke: var(--ink-2); stroke-width: 1.8; }
  .m.is-random { fill: var(--ink); }
  .uneven { transition: opacity 0.45s; }
  .is-lit .uneven { opacity: 0.6; }
  .band { fill: var(--c-uniform); opacity: 0; transition: opacity 0.45s; }
  .is-lit .band { opacity: 0.16; }
  .band__label { top: 0; opacity: 0; transition: opacity 0.45s; font-weight: 600; }
  .is-lit .band__label { opacity: 1; }
  .leader { stroke: var(--ink); stroke-width: 1; }
  .leader, .name { transition: opacity 0.25s; }
  .guide { stroke: var(--ink-2); stroke-width: 1; }
  .pick { fill: none; stroke: var(--ink); stroke-width: 2; }

  .s04-cap { display: none; gap: 0.9rem; margin-top: 0.5rem; padding: 0.1rem 0 0.1rem 0.8rem; border-left: 3px solid var(--axis); max-width: var(--measure); font-size: var(--fs-body); line-height: 1.5; }
  @media (max-width: 1023.98px), (prefers-reduced-motion: reduce) {
    :global([data-cap]) .s04-cap { display: grid; }
  }
  /* the two panels share what the sticky stage leaves after pills, legend, titles and axis */
  @media (min-width: 1024px) {
    .s04 { padding-top: 0.75rem; --panel-h: clamp(130px, calc((100svh - var(--nav-offset) - 17.5rem) / 2), 300px); }
  }
  @media (max-width: 600px) {
    .seg { display: flex; justify-self: stretch; }
    .seg .pill { flex: 1 1 auto; padding: 0 0.8em; }
  }
  .panels :global(.tip) { max-width: 12rem; }
  /* by plot width, not window width: the plot is also narrow beside the steps when JS is off */
  @container plot (max-width: 440px) {
    .name__word { display: none; }
    .panels :global(.tip) { width: 8.25rem; min-width: 0; }
  }
  @media (prefers-reduced-motion: reduce) {
    .view, .m, .uneven, .band, .band__label, .leader, .name { transition: none; }
  }
</style>
