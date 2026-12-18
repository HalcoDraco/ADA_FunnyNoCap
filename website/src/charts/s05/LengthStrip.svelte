<script lang="ts">
  // s05 "Keep it short": guess first, then 381 contests fall into place. All text is HTML, marks sit at % coordinates.
  //  - SSR / no-JS: the revealed picture without a guess.
  //  - JS, figure still below the viewport: question state. Already on screen (deep link): stays revealed,
  //    so nothing the reader has seen disappears.
  //  - Both states share one grid cell: the panel never changes height, so the strip never moves.
  import { onMount, tick, type Snippet } from 'svelte';
  import { gsap } from 'gsap';
  import FactSpan from '../FactSpan.svelte';
  import CaptionQuote from '../CaptionQuote.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { prefersReduced, requestRefresh, scrollToTarget, navOffset } from '../../motion';

  type Pool = [number, 0 | 1, number, number, number]; // image_id, even, longest_z, shortest_z (unused here), n_captions
  type Thumb = { src: string; srcset?: string; width: number; height: number; alt: string; official: number; long: { text: string; words: number; mean: number } };
  type F = { id: string; display: string };
  let { pools, thumbs, excluded, f, children }:
    { pools: Pool[]; thumbs: Record<string, Thumb>; excluded: number; f: { a2_longest_below_avg: F; a2_course_pools: F }; children?: Snippet } = $props();

  const N = pools.length;
  const i636 = Math.max(0, pools.findIndex((p) => p[0] === 636));
  const Z0 = -0.6, Z1 = 0.3; // fixed y domain: the axis never rescales
  const yp = (z: number) => Math.round(((Z1 - z) / (Z1 - Z0)) * 10000) / 100;
  const xp = (i: number) => Math.round((0.8 + (i / (N - 1)) * 98.4) * 100) / 100;
  const tp = (v: number) => Math.round((v / N) * 10000) / 100; // tally x in %
  const contest = (id: number) => thumbs[id]?.official ?? id; // the official number, never the file id
  const target = pools.map((p) => p[2]);
  const parked = pools.map(() => 0);
  const TOTAL = target.filter((z) => z < 0).length;
  const yTicks = [0.25, 0, -0.25, -0.5];
  const xTicks = [550, 600, 650, 700, 750, 800, 850]
    .map((c) => ({ c, i: pools.findIndex((p) => contest(p[0]) === c) })).filter((t) => t.i >= 0);

  let revealed = $state(true);
  let dropping = $state(false);
  let cur: number[] = $state.raw(target);
  let landed = $state(0);
  let draft = $state(Math.round(N / 2));
  let guess: number | null = $state(null);
  let mounted = $state(false);
  let sel = $state(i636);

  let host: HTMLElement, panel: HTMLElement, result: HTMLElement, range: HTMLInputElement, strip: HTMLElement, area: HTMLElement, live: HTMLElement;
  let tw: gsap.core.Tween | null = null;

  const settled = $derived(revealed && !dropping);
  const count = $derived(dropping ? landed : TOTAL);
  const off = $derived(guess == null ? 0 : guess - TOTAL);
  const p = $derived(pools[sel]);
  const t = $derived(thumbs[p[0]]);
  const browsable = $derived(mounted && revealed);
  const valuetext = $derived(
    `Contest ${contest(p[0])}${p[0] === 636 ? ', the Reaper' : ''}, ${p[1] ? 'even' : 'uneven'}, ${num(p[4])} captions. Longest tenth: ${num(p[2], 2, { sign: true })} SD against the contest’s average.`,
  );

  onMount(() => {
    mounted = true;
    if (host.getBoundingClientRect().top > innerHeight) { revealed = false; cur = parked; }
    requestRefresh();
    return () => tw?.kill();
  });

  function finish() {
    tw = null; cur = target; dropping = false;
    const diff = guess == null ? '' : ` Your guess: ${guess}, ${off === 0 ? 'exactly right' : `${Math.abs(off)} too ${off < 0 ? 'low' : 'high'}`}.`;
    announce(live, `${TOTAL} of ${N} contests where the longest tenth scores below its contest’s average.${diff}`);
  }

  /** the dots fall in contest order; the Reaper lands last, so the eye ends on the drawing the story knows */
  function drop() {
    if (prefersReduced()) { finish(); return; }
    const each = 0.42, spread = 0.8;
    const start = pools.map((_, i) => (i === i636 ? spread : (spread * i) / N));
    const o = { t: 0 };
    tw = gsap.to(o, {
      t: each + spread, duration: each + spread, ease: 'none',
      onUpdate: () => {
        let n = 0;
        cur = target.map((z, i) => {
          const k = Math.min(1, Math.max(0, (o.t - start[i]) / each));
          if (k >= 1 && z < 0) n++;
          return z * (1 - Math.pow(1 - k, 3));
        });
        landed = n;
      },
      onComplete: finish,
    });
  }

  /** before the drop, bring the result and the strip on screen (the strip wins if both do not fit) */
  function frameStage(): Promise<void> {
    const nav = navOffset(), top = panel.getBoundingClientRect().top + scrollY, bottom = strip.getBoundingClientRect().bottom + scrollY;
    const yA = top - nav - 12, yB = bottom + 16 - innerHeight;
    const y = Math.max(0, bottom - yA <= innerHeight ? yA : yB);
    const visible = scrollY <= top - nav && scrollY + innerHeight >= bottom;
    if (visible || Math.abs(scrollY - y) < 4) return Promise.resolve();
    scrollToTarget(y);
    if (prefersReduced()) return Promise.resolve();
    return new Promise((res) => {
      const t0 = performance.now();
      const wait = () => {
        if (Math.abs(scrollY - y) < 3 || performance.now() - t0 > 1200) res();
        else requestAnimationFrame(wait);
      };
      requestAnimationFrame(wait);
    });
  }

  async function reveal(g: number | null) {
    if (revealed) return;
    guess = g; landed = 0; dropping = true; revealed = true;
    await tick();
    result.focus({ preventScroll: true }); // the pressed button is gone: next Tab is "Guess again", then the strip
    await frameStage();
    drop();
  }
  async function again() {
    guess = null; revealed = false; cur = parked; sel = i636;
    await tick();
    range.focus();
    announce(live, 'Guess again: move the slider, then lock in your guess.');
  }

  const show = (i: number) => { if (revealed) sel = Math.max(0, Math.min(N - 1, i)); };
  function nearest(e: MouseEvent) {
    const b = area.getBoundingClientRect(), px = e.clientX - b.left, py = e.clientY - b.top;
    let best = 0, bd = Infinity;
    for (let i = 0; i < N; i++) {
      const dx = (xp(i) / 100) * b.width - px, dy = ((yp(cur[i]) / 100) * b.height - py) * 0.35, d = dx * dx + dy * dy;
      if (d < bd) { bd = d; best = i; }
    }
    return best;
  }
  function key(e: KeyboardEvent) {
    if (e.metaKey || e.ctrlKey || e.altKey) return; // Ctrl+R must still reload the page
    const to: Record<string, number> = {
      ArrowRight: sel + 1, ArrowUp: sel + 1, ArrowLeft: sel - 1, ArrowDown: sel - 1,
      PageUp: sel + 10, PageDown: sel - 10, Home: 0, End: N - 1, r: i636, R: i636,
    };
    if (!(e.key in to)) return;
    e.preventDefault();
    show(to[e.key]);
  }
</script>

<div class="s05" bind:this={host}>
  <div class="s05-panel" bind:this={panel}>
    <div class="s05-pane s05-ask js-only" class:is-off={revealed} inert={revealed}>
      {@render children?.()}
      <div class="s05-slide">
        <p class="s05-now" aria-hidden="true"><b><span data-datum>{draft}</span></b> of <span data-datum>{N}</span> contests</p>
        <div>
          <input type="range" id="s05-range" class="s05-range" min="0" max={N} step="1" bind:value={draft} bind:this={range}
            disabled={revealed} data-datum aria-valuetext="{draft} of {N} contests" />
          <p class="s05-ends" aria-hidden="true"><span><span data-datum>0</span> (none)</span><span><span data-datum>{N}</span> (all)</span></p>
        </div>
        <div class="s05-btns">
          <button class="btn" type="button" onclick={() => reveal(draft)}>Lock in my guess</button>
          <button class="linkish" type="button" onclick={() => reveal(null)}>Skip, just show me</button>
        </div>
      </div>
    </div>

    <div class="s05-pane s05-result" class:is-off={!revealed} inert={!revealed} role="group" aria-label="Result" tabindex="-1" bind:this={result}>
      <p class="s05-counter">
        <b class="s05-big">{#if settled}<FactSpan f={f.a2_longest_below_avg} />{:else}<span data-datum>{count}</span>{/if} <small>of <span data-datum>{N}</span></small></b>
        <span class="s05-counter__txt">contests where the longest tenth scores below its contest’s average</span>
      </p>
      <div class="s05-compare">
        <div class="s05-verdict js-only" class:is-off={!settled} inert={!settled}>
          {#if guess != null}
            <p><b class="s05-yours">Your guess: <span data-datum>{guess}</span></b>
              <span>{#if off === 0}exactly right{:else}<span data-datum>{Math.abs(off)}</span> too {off < 0 ? 'low' : 'high'}{/if}</span></p>
          {/if}
          <button class="btn btn--ghost" type="button" onclick={again}>Guess again</button>
        </div>
        <!-- guess above the bar, result inside it, axis below it: the labels cannot meet -->
        <div class="s05-tally" aria-hidden="true">
          <div class="s05-track"><div class="s05-bar" style:width="{tp(count)}%">{#if settled}<span>result: <span data-datum>{TOTAL}</span></span>{/if}</div></div>
          <svg class="s05-coin" width="2" height="36" focusable="false"><line class="coin-line" x1="1" x2="1" y1="0" y2="36" /></svg>
          <span class="dl dl--muted s05-coinlab">coin flip: about half</span>
          {#if guess != null}
            <svg class="s05-you" style:left="{tp(guess)}%" width="14" height="10" focusable="false"><path d="M0 0 L14 0 L7 10 Z" /></svg>
            <span class="dl s05-youlab" style:left="{tp(guess)}%" style:transform="translateX(-{tp(guess)}%)">you: <span data-datum>{guess}</span></span>
          {/if}
          <span class="dl dl--muted s05-t0"><span data-datum>0</span></span>
          <span class="dl dl--muted s05-tN"><span data-datum>{N}</span></span>
        </div>
      </div>
    </div>
  </div>

  <div bind:this={strip}>
    <p class="ax-y" aria-hidden="true">Average rating of the longest tenth <small>(SD against the contest’s average; below the line = rated lower)</small></p>
    <ul class="legend-row s05-legend" aria-hidden="true">
      <li><svg width="10" height="10"><circle class="s05-dot is-u" cx="5" cy="5" r="4" /></svg>even contest</li>
      <li><svg width="10" height="10"><circle class="s05-dot is-a" cx="5" cy="5" r="3.5" /></svg>uneven contest</li>
      <li><svg width="16" height="16"><circle class="reaper-ring" cx="8" cy="8" r="7" /></svg>the Reaper</li>
    </ul>
    <div class="plot s05-plot" style:--y-gutter="var(--s05-gutter)">
      <div class="plot__y" aria-hidden="true">
        {#each yTicks as z (z)}
          <span class="tick" class:s05-avg={z === 0} style:top="{yp(z)}%">{#if z === 0}<span class="s05-wide">average</span><span class="s05-narrow">avg</span>{:else}<span data-datum>{num(z, 2, { sign: true })}</span>{/if}</span>
        {/each}
      </div>
      <!-- svelte-ignore a11y_no_noninteractive_tabindex (a slider only while there are dots to visit) -->
      <div class="plot__area s05-area" class:is-live={browsable} bind:this={area}
        role={browsable ? 'slider' : undefined} tabindex={browsable ? 0 : undefined}
        aria-label={browsable ? 'Browse the contests one by one with the arrow keys' : undefined}
        aria-valuemin={browsable ? 1 : undefined} aria-valuemax={browsable ? N : undefined} aria-valuenow={browsable ? sel + 1 : undefined}
        aria-valuetext={browsable ? valuetext : undefined}
        onkeydown={key}
        onpointermove={(e) => { if (e.pointerType === 'mouse') show(nearest(e)); }}
        onclick={(e) => show(nearest(e))}>
        <svg class="plot__svg" aria-hidden="true" focusable="false">
          <rect class="s05-below" x="0" width="100%" y="{yp(0)}%" height="{100 - yp(0)}%" />
          {#each yTicks as z (z)}{#if z !== 0}<line class="gridline" x1="0" x2="100%" y1="{yp(z)}%" y2="{yp(z)}%" />{/if}{/each}
          <line class="s05-zero" x1="0" x2="100%" y1="{yp(0)}%" y2="{yp(0)}%" />
          <g class:is-off={!revealed}>
            {#each pools as q, i (q[0])}{#if !q[1]}<circle class="s05-dot is-a" cx="{xp(i)}%" cy="{yp(cur[i])}%" r="2.6" />{/if}{/each}
            {#each pools as q, i (q[0])}{#if q[1]}<circle class="s05-dot is-u" cx="{xp(i)}%" cy="{yp(cur[i])}%" r="3.2" />{/if}{/each}
          </g>
          <circle class="reaper-ring s05-ring" class:is-undrawn={!settled} pathLength="1" cx="{xp(i636)}%" cy="{yp(cur[i636])}%" r="7" />
          {#if settled && sel !== i636}<circle class="focus-ring" cx="{xp(sel)}%" cy="{yp(cur[sel])}%" r="6" />{/if}
        </svg>
        <div class="plot__layer" aria-hidden="true">
          <span class="dl dl--muted s05-belowlab">below average</span>
          {#if !revealed}<span class="dl s05-pre">The dots drop in after your guess.</span>{/if}
        </div>
      </div>
      <div class="plot__x" aria-hidden="true">
        {#each xTicks as { c, i } (c)}<span class="tick" style:left="{xp(i)}%"><span data-datum>{c}</span></span>{/each}
      </div>
    </div>
    <p class="ax-x s05-xtitle" aria-hidden="true">Contest number <small>(oldest to newest)</small></p>
  </div>

  <!-- fixed slots for the drawing and the caption: the page keeps its height from contest to contest -->
  <div class="s05-readout" class:is-plain={!t}>
    <div class="s05-facts">
      <p class="s05-id"><b>Contest <span data-datum>{contest(p[0])}</span>{p[0] === 636 ? ', the Reaper' : ''}</b> <span>{p[1] ? 'even' : 'uneven'}, <span data-datum>{num(p[4])}</span> captions</span></p>
      <p>{#if revealed}Longest tenth: <b><span data-datum>{num(p[2], 2, { sign: true })}</span> SD</b> against the contest’s average{:else}Lock in your guess to see how its longest tenth did.{/if}</p>
    </div>
    <div class="s05-slot">
      {#if t}
        <div class="paper s05-thumb"><img src={t.src} srcset={t.srcset} sizes="360px" width={t.width} height={t.height} alt={t.alt} loading="lazy" decoding="async" /></div>
      {:else}
        <div class="s05-none"><p>We show drawings for the <span data-datum>{Object.keys(thumbs).length}</span> even contests only.</p></div>
      {/if}
    </div>
    {#if t}
      <div class="s05-long">
        <p>A typical long caption here (<span data-datum>{t.long.words}</span> words, average <span data-datum>{num(t.long.mean, 2)}</span>):</p>
        <CaptionQuote text={t.long.text} />
      </div>
    {/if}
    <p class="s05-key" class:is-off={!revealed} inert={!revealed}><span class="js-only">Hover, tap or use the arrow keys to visit any contest.</span> Contest <span data-datum>{excluded}</span> (random allocation) is not counted. If length told nothing, about half of the contests would fall below average.</p>
  </div>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .s05 { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.5rem; --s05-gutter: 64px; }
  .s05 .is-off { visibility: hidden; }

  .s05-panel { display: grid; grid-template-columns: minmax(0, 1fr); padding: clamp(1rem, 2.5vw, 1.75rem); border-radius: var(--r-tile); background: var(--surface-2); }
  .s05-pane { grid-area: 1 / 1; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.5rem 3rem; align-items: center; align-content: center; }
  .s05-result:focus { outline: none; } /* focus only marks the place for the next Tab */
  @media (min-width: 900px) { .s05-pane { grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); } }

  .s05-slide { display: grid; gap: 0.5rem; }
  .s05-now { color: var(--ink-2); }
  .s05-now b { font-size: 3rem; line-height: 1; font-weight: 650; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; color: var(--c-you); }
  .s05-range { display: block; width: 100%; height: 44px; margin: 0; accent-color: var(--c-you); cursor: pointer; }
  .s05-ends { display: flex; justify-content: space-between; font-size: var(--fs-chart); color: var(--ink-2); }
  .s05-btns { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 1.25rem; margin-top: 0.5rem; }

  .s05-counter { display: grid; gap: 0.5rem; }
  .s05-big { font-size: var(--fs-display); line-height: 1; letter-spacing: -0.03em; font-weight: 650; font-variant-numeric: proportional-nums; }
  .s05-big small { font-size: 0.42em; font-weight: 500; letter-spacing: 0; color: var(--ink-2); }
  .s05-big :global(.fact) { text-decoration-thickness: 2px; text-underline-offset: 0.12em; }
  .s05-counter__txt { max-width: 26rem; color: var(--ink-2); }
  .s05-compare { display: grid; gap: 0.75rem; }
  .s05-verdict { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
  .s05-verdict p { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 0.75rem; }
  .s05-verdict .btn { flex: none; }
  .s05-yours { font-size: 1.25rem; color: var(--c-you); }

  .s05-tally { position: relative; height: 80px; }
  .s05-track { position: absolute; inset: 30px 0 auto; height: 26px; background: var(--grid); border-radius: 4px; }
  .s05-bar { display: flex; align-items: center; justify-content: flex-end; height: 100%; padding-right: 0.5rem; box-sizing: border-box;
             background: var(--ink); border-radius: 4px; color: var(--surface); font-size: var(--fs-chart); font-weight: 600; white-space: nowrap; }
  .s05-coin { position: absolute; left: 50%; top: 26px; transform: translateX(-1px); }
  .s05-coin line { stroke: var(--context); stroke-width: 2; } /* has to read on the ink bar too */
  .s05-coinlab { left: 50%; top: 63px; transform: translateX(-50%); }
  .s05-you { position: absolute; top: 19px; transform: translateX(-7px); overflow: visible; }
  .s05-you path { fill: var(--c-you); }
  .s05-youlab { top: 0; font-weight: 600; color: var(--c-you); }
  .s05-t0 { left: 0; top: 63px; }
  .s05-tN { right: 0; top: 63px; }

  .s05-legend { margin-bottom: 0.6rem; }
  .s05-legend circle.s05-dot { r: 4px; }
  .s05-plot { --plot-h: var(--plot-h-main); }
  @media (min-width: 1024px) { .s05-plot { --plot-h: clamp(320px, calc(100svh - var(--nav-offset) - 27rem), var(--plot-h-main)); } }
  .s05-area { border-radius: 4px; }
  .s05-area.is-live { cursor: crosshair; }
  .s05-area:focus-visible { outline: var(--ring-w) solid var(--link); outline-offset: 4px; }
  .s05-avg { color: var(--ink); }
  .s05-below { fill: var(--surface-2); }
  .s05-zero { stroke: var(--ink); stroke-width: 1.5; }
  .s05-dot.is-u { fill: var(--c-uniform); stroke: var(--surface); stroke-width: 0.6; r: 3.2px; }
  .s05-dot.is-a { fill: none; stroke: var(--ink-2); stroke-width: 1.1; r: 2.6px; }
  .s05-ring { stroke-dasharray: 1; stroke-dashoffset: 0; transition: stroke-dashoffset 0.3s ease-out; }
  .s05-ring.is-undrawn { stroke-dashoffset: 1; visibility: hidden; transition: none; }
  .s05-belowlab { left: 0.5rem; bottom: 0.4rem; }
  .s05-pre { left: 50%; top: 12%; transform: translateX(-50%); font-size: var(--fs-small); font-weight: 600; }
  .s05-xtitle { margin-left: var(--s05-gutter); }
  .s05-narrow { display: none; }

  .s05-readout { display: grid; grid-template: 'draw facts' auto 'draw long' 1fr 'draw key' auto / 360px minmax(0, 1fr); gap: 1rem 2rem; line-height: 1.45; }
  .s05-facts { grid-area: facts; display: grid; gap: 0.15rem; }
  .s05-id { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 0.75rem; }
  .s05-id b { font-size: 1.25rem; }
  .s05-id span { font-variant-numeric: tabular-nums; }
  .s05-slot { grid-area: draw; aspect-ratio: 4 / 3; }
  .s05-thumb { height: 100%; padding: 0.75rem; }
  .s05-thumb img { height: 100%; object-fit: contain; }
  .s05-none { display: flex; align-items: center; justify-content: center; height: 100%; padding: 1rem; border: var(--hairline) solid var(--grid); border-radius: var(--r-card);
              text-align: center; font-size: var(--fs-small); color: var(--ink-2); }
  .s05-long { grid-area: long; max-width: var(--measure); }
  .s05-long p { margin-bottom: 0.35rem; color: var(--ink-2); }
  .s05-key { grid-area: key; max-width: var(--measure); font-size: var(--fs-small); color: var(--ink-2); }

  @media (max-width: 1000px) {
    .s05-readout { grid-template: 'draw facts' auto 'draw long' minmax(10.5rem, 1fr) 'draw key' auto / 280px minmax(0, 1fr); }
    .s05-id { flex-direction: column; }
  }
  @media (max-width: 700px) {
    .s05 { --s05-gutter: 48px; }
    .s05-wide { display: none; }
    .s05-narrow { display: inline; }
    .s05-dot.is-u { r: 2.4px; }
    .s05-dot.is-a { r: 1.9px; }
    /* facts first, next to the strip; without a drawing a one-line note replaces it (the strip above never moves) */
    .s05-readout { grid-template: 'facts' auto 'draw' auto 'long' auto 'key' auto / minmax(0, 1fr); }
    .is-plain .s05-slot { aspect-ratio: auto; }
    .s05-none { justify-content: flex-start; padding: 0.6rem 0.9rem; text-align: left; }
  }
  @media (prefers-reduced-motion: reduce) {
    /* global.css gives everything a 0.01 ms transition; on visibility it would make the new pane refuse focus */
    .s05-ring, .s05-pane, .s05-pane :global(*) { transition-property: none !important; }
  }
</style>
