<script lang="ts">
  // s05 "Keep it short": slider guess, then 381 pools fall into place (D17, The idea's hero moment).
  // Port of v1 s05.js (B3). Geometry contract X1 §5.1: no viewBox, % coordinates, all text in HTML.
  //  - SSR / no-JS: the REVEALED strip (dots at longest_z), the counter on the h2 fact, the tally with the
  //    crowd bar, no guess mark, the readout on the Reaper (the state the h2 claims).
  //  - JS, figure still below the viewport on hydration: dots on the zero line, counter "?", slider live.
  //    Figure already on screen (deep link): stays revealed, treated as skipped.
  //  - Lock / Skip: the 381 dots fall in contest order (0.42s each, starts spread over 0.8s, the Reaper last),
  //    the counter and the crowd bar follow the landed dots (v1 logic; the page's only count-up, D17),
  //    then the Reaper ring draws itself. Axis never rescales; the reader's guess stays drawn.
  //  - Reduced motion: final state at once.
  import { onMount, tick, type Snippet } from 'svelte';
  import { gsap } from 'gsap';
  import FactSpan from '../FactSpan.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { prefersReduced, requestRefresh, scrollToTarget, navOffset } from '../../motion';

  type Pool = [number, 0 | 1, number, number, number]; // image_id, even exposure, longest_z, shortest_z, n_captions
  type Thumb = { src: string; srcset?: string; width: number; height: number; alt: string; official: number };
  type F = { id: string; display: string };
  let { pools, thumbs, excluded, f, children }:
    { pools: Pool[]; thumbs: Record<string, Thumb>; excluded: number; f: { a2_longest_below_avg: F; a2_course_pools: F }; children?: Snippet } = $props();

  const N = pools.length;
  const i636 = Math.max(0, pools.findIndex((p) => p[0] === 636));
  const uIdx = pools.map((p, i) => (p[1] ? i : -1)).filter((i) => i >= 0);
  const COL = { longest_z: 2, shortest_z: 3 } as const;
  type Field = keyof typeof COL;
  const Z0 = -0.6, Z1 = 0.45; // fixed y domain (v1): the axis never rescales
  const yp = (z: number) => Math.round(((Z1 - z) / (Z1 - Z0)) * 10000) / 100;
  const xp = (i: number) => Math.round((0.8 + (i / (N - 1)) * 98.4) * 100) / 100;
  const tp = (v: number) => Math.round((v / N) * 10000) / 100; // tally x in %
  const contest = (id: number) => thumbs[id]?.official ?? id; // G2-I4: official number, never the offset file id
  const below = (fl: Field) => pools.reduce((n, p) => n + (p[COL[fl]] < 0 ? 1 : 0), 0);
  const TOT = { longest_z: below('longest_z'), shortest_z: below('shortest_z') };
  const yTicks = [0.25, 0, -0.25, -0.5];

  let field: Field = $state('longest_z');
  let revealed = $state(true);
  let cur: number[] = $state.raw(pools.map((p) => p[2]));
  let guess: number | null = $state(null);
  let draft = $state(Math.round(N / 2));
  let skipped = $state(false);
  let mounted = $state(false);
  let dropping = $state(false);
  let landed = $state(0);
  let ringOn = $state(true);
  let sel = $state(i636);

  let host: HTMLElement, area: HTMLElement, live: HTMLElement, scoreEl: HTMLElement, stripEl: HTMLElement;
  let tw: gsap.core.Tween | null = null;

  const crowd = $derived(dropping ? landed : TOT[field]);
  const gv = $derived(guess != null ? guess : !revealed ? draft : null); // the "you" mark
  const p = $derived(pools[sel]);
  const valuetext = $derived(
    `Contest ${contest(p[0])}, ${p[1] ? 'even' : 'uneven'} exposure${p[0] === 636 ? ' (the Reaper)' : ''}: longest tenth ${num(p[2], 2, { sign: true })} SD, shortest tenth ${num(p[3], 2, { sign: true })} SD, ${num(p[4])} captions.`,
  );

  onMount(() => {
    mounted = true;
    const r = host.getBoundingClientRect();
    if (r.top > innerHeight) {
      // the reader has not seen the strip yet: set the pre-guess state (JS only, T2 §0)
      revealed = false;
      cur = pools.map(() => 0);
      ringOn = false;
    } else {
      skipped = true; // deep link: keep it revealed, as if skipped
    }
    requestRefresh();
    return () => tw?.kill();
  });

  function msgFor(fl: Field) {
    return `${fl === 'longest_z' ? 'Longest' : 'Shortest'} tenth: below its contest’s average in ${TOT[fl]} of ${N} contests.` +
      (guess != null && fl === 'longest_z' ? ` Your guess was ${guess}.` : '');
  }

  /** drop (stagger) or glide every dot to field fl */
  function moveTo(fl: Field, stagger: boolean) {
    tw?.kill();
    const from = cur.slice(), to = pools.map((q) => q[COL[fl]]);
    const finish = () => { cur = to; dropping = false; ringOn = true; tw = null; announce(live, msgFor(fl)); };
    if (prefersReduced()) { finish(); return; }
    if (stagger) {
      const each = 0.42, spread = 0.8;
      // contest order; the Reaper is held to the end (X2 s05)
      const start = pools.map((_, i) => (i === i636 ? spread : (spread * (i < i636 ? i : i - 1)) / (N - 2)));
      const o = { t: 0 };
      dropping = true; ringOn = false; landed = 0;
      tw = gsap.to(o, {
        t: each + spread, duration: each + spread, ease: 'none',
        onUpdate: () => {
          let n = 0;
          cur = from.map((z0, i) => {
            const k = Math.min(1, Math.max(0, (o.t - start[i]) / each));
            if (k >= 1 && to[i] < 0) n++;
            return z0 + (to[i] - z0) * (1 - Math.pow(1 - k, 3)); // power3.out
          });
          landed = n;
        },
        onComplete: finish,
      });
    } else {
      const o = { k: 0 };
      tw = gsap.to(o, {
        k: 1, duration: 0.45, ease: 'power2.inOut',
        onUpdate: () => { cur = from.map((z0, i) => z0 + (to[i] - z0) * o.k); },
        onComplete: finish,
      });
    }
  }

  /** I2 G3 I-4: before the drop, bring the counter, tally and strip on screen (strip first if all do not fit). */
  function frameStage(): Promise<void> {
    if (!scoreEl || !stripEl) return Promise.resolve();
    const nav = navOffset(), top = scoreEl.getBoundingClientRect().top + scrollY, bottom = stripEl.getBoundingClientRect().bottom + scrollY;
    const yA = top - nav - 12, yB = bottom + 16 - innerHeight;
    const y = Math.max(0, bottom - yA <= innerHeight ? yA : yB);
    const visible = scrollY <= top - nav && scrollY + innerHeight >= bottom;
    if (visible || Math.abs(scrollY - y) < 4) return Promise.resolve();
    scrollToTarget(y);
    if (prefersReduced()) return Promise.resolve();
    return new Promise((res) => {
      const t0 = performance.now();
      const wait = () => {
        const r = stripEl.getBoundingClientRect(), seen = Math.min(r.bottom, innerHeight) - Math.max(r.top, 0);
        if ((Math.abs(scrollY - y) < 3 && seen >= 0.6 * r.height) || performance.now() - t0 > 1200) res();
        else requestAnimationFrame(wait);
      };
      requestAnimationFrame(wait);
    });
  }

  async function reveal(viaSkip: boolean) {
    if (!revealed) {
      dropping = true; landed = 0; ringOn = false; // counter "0" while the stage scrolls in
      revealed = true;
      if (viaSkip) {
        skipped = true;
        await tick();
        area?.focus({ preventScroll: true }); // the Skip button goes away: focus the strip (R5)
      }
      await frameStage();
    }
    moveTo(field, true);
  }
  function lock() { if (revealed) return; guess = draft; reveal(false); }
  /** back to the question: clear the guess, park the dots, keep the slider where it was */
  async function again() {
    tw?.kill(); tw = null;
    guess = null; skipped = false; dropping = false; landed = 0;
    field = 'longest_z'; revealed = false; ringOn = false;
    cur = pools.map(() => 0);
    await tick();
    host.querySelector<HTMLInputElement>('#s05-range')?.focus();
    announce(live, 'Guess again: move the slider, then lock in.');
  }
  function setField(fl: Field) {
    if (fl === field && revealed) return;
    field = fl;
    if (!revealed) { reveal(false); return; } // v1: a toggle before the reveal reveals
    moveTo(fl, false);
  }

  function showPool(i: number, say: boolean) {
    sel = Math.max(0, Math.min(N - 1, i));
    if (say) announce(live, revealed ? valuetext : `Contest ${contest(pools[sel][0])}.`);
  }
  function nearest(e: PointerEvent | MouseEvent) {
    const b = area.getBoundingClientRect(), px = e.clientX - b.left, py = e.clientY - b.top;
    let best = 0, bd = Infinity;
    for (let i = 0; i < N; i++) {
      const dx = (xp(i) / 100) * b.width - px, dy = ((yp(cur[i]) / 100) * b.height - py) * 0.35, d = dx * dx + dy * dy;
      if (d < bd) { bd = d; best = i; }
    }
    return best;
  }
  function key(e: KeyboardEvent) {
    let i = sel;
    const k = e.key;
    if (k === 'ArrowRight' || k === 'ArrowUp') i++;
    else if (k === 'ArrowLeft' || k === 'ArrowDown') i--;
    else if (k === 'PageUp') i += 10;
    else if (k === 'PageDown') i -= 10;
    else if (k === 'Home') i = 0;
    else if (k === 'End') i = N - 1;
    else if (k === 'r' || k === 'R') i = i636;
    else return;
    e.preventDefault();
    showPool(i, true);
  }
  const uX0 = xp(uIdx[0] ?? 0), uX1 = xp(uIdx[uIdx.length - 1] ?? 0);
  const uTop = $derived(Math.max(0, ...uIdx.map((i) => cur[i]))); // the bracket sits just above the even-contest cluster
</script>

<div class="s05" bind:this={host}>
  <div class="s05-head">
  <!-- guess: the question is the section's verbatim story.md <label for="s05-range"> (children) -->
  <div class="s05-guess js-only">
    {@render children?.()}
    <div class="s05-guess__row">
      <input type="range" id="s05-range" class="s05-range" min="0" max={N} step="1" bind:value={draft}
        disabled={!mounted || revealed} data-datum aria-valuetext="{draft} of {N} contests{guess != null ? ' (your guess)' : ''}" />
      <output class="s05-out" for="s05-range" aria-hidden="true"><span data-datum>{!mounted ? '?' : guess != null ? guess : revealed ? '–' : draft}</span></output>
    </div>
    <div class="s05-guess__btns">
      <button class="btn" type="button" onclick={lock} aria-disabled={!mounted || revealed}>Lock in my guess</button>
      {#if !revealed}
        <button class="linkish" type="button" onclick={() => reveal(true)} aria-disabled={!mounted}>Skip, just show me</button>
      {:else if mounted && !dropping}
        <button class="linkish" type="button" onclick={again}>Guess again</button>
      {/if}
    </div>
  </div>

  <div class="s05-score" bind:this={scoreEl}>
  <div class="s05-top">
    <p class="s05-counter" aria-hidden="true">
      <b class="s05-big">{#if !revealed}?{:else if dropping}<span data-datum>{landed}</span>{:else if field === 'longest_z'}<FactSpan f={f.a2_longest_below_avg} />{:else}<span data-datum>{TOT.shortest_z}</span>{/if}<small>of <span data-datum>{N}</span></small></b>
      <span class="s05-counter__txt">{field === 'longest_z' ? 'contests where the longest tenth' : 'contests where the shortest tenth'} scores below its contest’s average</span>
    </p>
    <div class="seg js-only" role="group" aria-label="Which length group">
      <button type="button" class="pill" aria-pressed={field === 'longest_z'} onclick={() => setField('longest_z')}>Longest tenth</button>
      <button type="button" class="pill" aria-pressed={field === 'shortest_z'} onclick={() => setField('shortest_z')}>Shortest tenth</button>
    </div>
  </div>
    <!-- tally: your guess, the coin, the crowd (one fixed 0..N axis) -->
    <div class="s05-tally" aria-hidden="true">
      <div class="s05-track"></div>
      {#if revealed}<div class="s05-bar" style:width="{tp(crowd)}%"></div>{/if}
      <svg class="s05-coin" style:left="{tp(N / 2)}%" width="2" height="40" focusable="false"><line class="coin-line" x1="1" x2="1" y1="0" y2="40" /></svg>
      <span class="dl dl--muted s05-coinlab" style:left="{tp(N / 2)}%">coin flip: about half</span>
      {#if gv != null}
        <svg class="s05-you" style:left="{tp(gv)}%" width="14" height="12" focusable="false"><path d="M0 0 L14 0 L7 12 Z" /></svg>
        <span class="dl s05-youlab" class:is-end={gv > N * 0.8} class:is-start={gv < N * 0.2} style:left="{tp(gv)}%">you: <span data-datum>{gv}</span></span>
      {/if}
      {#if revealed && crowd >= N * 0.3}<span class="dl s05-crowdlab" style:left="{tp(crowd)}%">the crowd: <span data-datum>{crowd}</span></span>{/if}
      <span class="dl dl--muted s05-t0" data-nolint>0</span>
      {#if gv == null || gv < N * 0.85}<span class="dl dl--muted s05-tN"><span data-datum>{N}</span></span>{/if}
    </div>
  </div>
  </div>

  <!-- the strip -->
  <div class="s05-strip" bind:this={stripEl}>
    <p class="ax-y s05-ytitle" aria-hidden="true">{field === 'longest_z' ? 'Longest' : 'Shortest'} tenth of captions against its contest’s average <small>(SD; below the line = rated lower)</small></p>
    <ul class="legend-row s05-legend" aria-hidden="true">
      <li><svg width="10" height="10"><circle class="s05-dot is-u" cx="5" cy="5" r="4" /></svg>even-exposure contest</li>
      <li><svg width="10" height="10"><circle class="s05-dot is-a" cx="5" cy="5" r="3.5" /></svg>uneven-exposure contest</li>
    </ul>
    <div class="plot s05-plot" style:--y-gutter="var(--s05-gutter)">
      <div class="plot__y" aria-hidden="true">
        {#each yTicks as t (t)}
          <span class="tick" class:s05-avg={t === 0} style:top="{yp(t)}%">{#if t === 0}<span class="s05-wide">average</span><span class="s05-narrow">avg</span>{:else}<span data-datum>{num(t, 2, { sign: true })}</span>{/if}</span>
        {/each}
      </div>
      <div class="plot__area s05-area" bind:this={area}
        role={mounted ? 'slider' : undefined} tabindex={mounted ? 0 : undefined}
        aria-label={mounted ? 'Browse the contests one by one with the arrow keys' : undefined}
        aria-valuemin={mounted ? 1 : undefined} aria-valuemax={mounted ? N : undefined} aria-valuenow={mounted ? sel + 1 : undefined}
        aria-valuetext={mounted ? valuetext : undefined}
        onkeydown={key}
        onpointermove={(e) => { if (e.pointerType === 'mouse') showPool(nearest(e), false); }}
        onclick={(e) => showPool(nearest(e), false)}>
        <svg class="plot__svg" aria-hidden="true" focusable="false">
          <rect class="s05-below" x="0" width="100%" y="{yp(0)}%" height="{100 - yp(0)}%" />
          {#each yTicks as t (t)}{#if t !== 0}<line class="gridline" x1="0" x2="100%" y1="{yp(t)}%" y2="{yp(t)}%" />{/if}{/each}
          <line class="s05-zero" x1="0" x2="100%" y1="{yp(0)}%" y2="{yp(0)}%" />
          <g class:is-pre={!revealed}>
            {#each pools as q, i (q[0])}{#if !q[1]}<circle class="s05-dot is-a" cx="{xp(i)}%" cy="{yp(cur[i])}%" r="2.6" />{/if}{/each}
            {#each pools as q, i (q[0])}{#if q[1]}<circle class="s05-dot is-u" cx="{xp(i)}%" cy="{yp(cur[i])}%" r="3.2" />{/if}{/each}
          </g>
          <circle class="reaper-ring s05-ring" class:is-off={!ringOn} pathLength="1" cx="{xp(i636)}%" cy="{yp(cur[i636])}%" r="7" />
          {#if sel !== i636}<circle class="focus-ring" cx="{xp(sel)}%" cy="{yp(cur[sel])}%" r="6" />{/if}
        </svg>
        <div class="plot__layer" aria-hidden="true">
          <span class="dl s05-reaper" class:is-off={!ringOn} style:left="{xp(i636)}%" style:top="{yp(cur[i636])}%">Reaper</span>
          <span class="dl dl--muted s05-belowlab">below average</span>
          {#if revealed}<div class="s05-bracket" style:left="{uX0}%" style:width="{uX1 - uX0}%" style:top="calc({yp(uTop)}% - 1.1rem)">
            <span class="s05-bracket__lab">filled: <span data-datum>{uIdx.length}</span> even contests</span>
          </div>{/if}
          {#if !revealed}<span class="dl s05-pre">Lock in a guess (or skip) to drop the dots.</span>{/if}
        </div>
      </div>
    </div>
    <p class="ax-x s05-axisnote" aria-hidden="true">Contests, one dot each, in contest order →</p>
  </div>

  <!-- readout -->
  <div class="s05-readout">
    <!-- fixed slot (sized for the tallest drawing), so the page never jumps between contests with and without a drawing -->
    <div class="s05-thumbslot">
      {#if thumbs[p[0]]}
        {@const t = thumbs[p[0]]}
        <div class="paper s05-thumb"><img src={t.src} srcset={t.srcset} sizes="384px" width={t.width} height={t.height} alt={t.alt} loading="lazy" decoding="async" /></div>
      {/if}
    </div>
    <div class="s05-readout__txt">
      <p><b>Contest <span data-datum>{contest(p[0])}</span>{p[0] === 636 ? ', the Reaper' : ''}</b>, {p[1] ? 'even exposure' : 'uneven exposure'}, <span data-datum>{num(p[4])}</span> captions</p>
      {#if revealed}
        <p>Longest tenth: <span data-datum>{num(p[2], 2, { sign: true })}</span> SD. Shortest tenth: <span data-datum>{num(p[3], 2, { sign: true })}</span> SD.</p>
      {:else}
        <p>Lock in a guess (or skip) to drop the dots.</p>
      {/if}
      <p class="s05-key">Hover, tap or use the arrow keys on the strip to visit any contest. Contest <span data-datum>{excluded}</span> is not counted (random allocation, a separate replication case). Coin flip: if length told nothing, about half of the contests would fall below average.</p>
    </div>
  </div>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .s05 g.is-pre { visibility: hidden; } /* before the guess the dots are not shown at all (no flat line) */
  .s05 { display: grid; gap: 1.25rem; --s05-gutter: 64px; }
  .s05-head { display: grid; gap: 1.25rem 2.5rem; align-items: start; }
  .s05-score { display: grid; gap: 0.75rem; min-width: 0; }
  @media (min-width: 900px) { .s05-head { grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); } }
  .s05-guess { display: grid; gap: 0.75rem; padding: clamp(1rem, 2.5vw, 1.75rem); border-radius: var(--r-tile); background: var(--surface-2); }
  .s05-guess__row { display: flex; align-items: center; gap: 1rem; }
  .s05-range { flex: 1 1 auto; min-height: 44px; margin: 0; accent-color: var(--c-you); cursor: pointer; }
  .s05-range:disabled { cursor: default; }
  .s05-out { flex: none; min-width: 3.2ch; text-align: right; font-size: 2rem; line-height: 1; font-weight: 650; font-variant-numeric: tabular-nums; }
  .s05-guess__btns { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 1.25rem; }

  .s05-top { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 1rem 2rem; }
  .s05-counter { display: grid; gap: 0.35rem; max-width: 34rem; }
  .s05-big { font-size: var(--fs-display); line-height: 1; letter-spacing: -0.03em; font-weight: 650; font-variant-numeric: proportional-nums; }
  .s05-big small { margin-left: 0.25em; font-size: 0.42em; font-weight: 500; letter-spacing: 0; color: var(--ink-2); }
  .s05-big :global(.fact) { text-decoration-thickness: 2px; text-underline-offset: 0.12em; }
  .s05-counter__txt { font-size: var(--fs-small); color: var(--ink-2); }

  .s05-strip { position: relative; }
  .s05-bracket { position: absolute; height: 0.55rem; border: 1.5px solid var(--ink-2); border-bottom: 0; }
  .s05-pre { left: 50%; top: 22%; transform: translateX(-50%); font-size: var(--fs-small); font-weight: 600; }
  .s05-bracket__lab { position: absolute; left: 50%; bottom: calc(100% + 0.2rem); transform: translateX(-50%);
                      font-size: var(--fs-chart); color: var(--ink); white-space: nowrap; }
  .s05-plot { --plot-h: var(--plot-h-main); }
  @media (min-width: 1024px) { .s05-plot { --plot-h: clamp(320px, calc(100svh - var(--nav-offset) - 30rem), var(--plot-h-main)); } }
  .s05-area { cursor: crosshair; border-radius: 4px; }
  .s05-area:focus-visible { outline: var(--ring-w) solid var(--link); outline-offset: 4px; }
  .s05-avg { color: var(--ink); }
  .s05-below { fill: var(--surface-2); }
  .s05-zero { stroke: var(--ink); stroke-width: 1.5; }
  .s05-dot { stroke-width: 1; }
  .s05-dot.is-u { fill: var(--c-uniform); stroke: var(--surface); stroke-width: 0.6; r: 3.2px; }
  .s05-dot.is-a { fill: none; stroke: var(--ink-2); stroke-width: 1.1; r: 2.6px; }
  .s05-ring { stroke-dasharray: 1; stroke-dashoffset: 0; transition: stroke-dashoffset 0.3s ease-out; }
  .s05-ring.is-off { stroke-dashoffset: 1; transition: none; }
  .s05-reaper { transform: translate(10px, 8px); font-weight: 600; transition: opacity 0.3s 0.15s; }
  .s05-reaper.is-off { opacity: 0; transition: none; }
  .s05-belowlab { right: 0.25rem; bottom: 0.4rem; }
  .s05-axisnote { margin-left: var(--s05-gutter); }
  .s05-legend { margin: 0 0 0.6rem; }
  .s05-legend svg { overflow: visible; }

  .s05-tally { position: relative; height: 88px; margin-top: 0.25rem; }
  .s05-track, .s05-bar { position: absolute; left: 0; top: 34px; height: 14px; }
  .s05-track { right: 0; background: var(--grid); border-radius: 4px; }
  .s05-bar { background: var(--ink); border-radius: 0 4px 4px 0; }
  .s05-coin { position: absolute; top: 21px; transform: translateX(-1px); overflow: visible; }
  .s05-coinlab { top: 66px; transform: translateX(-50%); }
  .s05-you { position: absolute; top: 19px; transform: translateX(-7px); overflow: visible; }
  .s05-you path { fill: var(--c-you); }
  .s05-youlab { top: 0; transform: translateX(-50%); font-weight: 600; }
  .s05-youlab.is-end { transform: translateX(calc(-100% + 8px)); }
  .s05-youlab.is-start { transform: translateX(-8px); }
  .s05-crowdlab { top: 52px; transform: translateX(-100%); font-weight: 600; }
  .s05-t0 { left: 0; top: 52px; }
  .s05-tN { right: 0; top: 14px; }

  .s05-readout { display: flex; gap: 1rem; align-items: flex-start; min-height: 6rem; font-size: 0.9375rem; line-height: 1.45; }
  .s05-readout__txt { display: grid; gap: 0.25rem; max-width: var(--measure); }
  .s05-thumbslot { flex: none; width: 384px; aspect-ratio: 384 / 412; }
  .s05-thumb { width: 100%; padding: 0.5rem; border-radius: 12px; }
  .s05-key { font-size: var(--fs-small); color: var(--ink-2); }

  .s05-narrow { display: none; }
  @media (max-width: 600px) {
    .s05 { --s05-gutter: 40px; }
    .s05-wide { display: none; }
    .s05-narrow { display: inline; }
    .s05-dot.is-u { r: 2.4px; }
    .s05-dot.is-a { r: 1.9px; }
    .s05-readout { flex-direction: column; }
    .s05-thumbslot { width: min(304px, 100%); order: 1; }  /* text first on phones, so the numbers stay next to the strip */
    .s05-top .seg { width: 100%; }
    .s05-top .seg .pill { flex: 1 1 auto; }
  }
  @media (prefers-reduced-motion: reduce) {
    .s05-ring, .s05-reaper { transition: none; }
  }
</style>
