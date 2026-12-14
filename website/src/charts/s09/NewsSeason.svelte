<script lang="ts">
  // s09 NewsSeason (owner B5; X3 §3.2 A–C). Port of v1 s09.js: 22 week tiles + "All 22" -> vote mix |
  // Magnify (pp difference with CI) | Points vs split strips. Driven by the tiles, the mode pills, the step
  // buttons [data-go] and, at `full`, by scrollySteps on the sticky scene (v1 applyStep, s09.js:194).
  // D17 chapter hero: mix -> magnify is ONE triggered GSAP sequence (never scrubbed) that ends exactly on
  // v1's pp-difference view with its CI (D18). SSR = that end view (the state the h2 claims).
  import { onMount, tick } from 'svelte';
  import { gsap } from 'gsap';
  import { Flip } from 'gsap/Flip';
  import Segmented from '../Segmented.svelte';
  import FactSpan from '../FactSpan.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { scrollySteps, requestRefresh, prefersReduced, currentVariant } from '../../motion';
  import { story } from '../../state/story.svelte';
  import { weekLabel, REAPER, type Week, type Pooled, type Mix } from './weeks';

  type Mode = 'mix' | 'magnify' | 'strips';
  type F = { id: string; display: string };
  let { weeks, pooled, facts, years }: { weeks: Week[]; pooled: Pooled; facts: { above: F; gapAbove: F }; years: string } = $props();

  // ---- state (SSR: pooled Magnify, "All 22" pressed)
  let mode: Mode = $state('magnify');
  let sel = $state(-1);
  let hydrated = $state(false);
  let root: HTMLDivElement;
  let row: HTMLDivElement;
  let chartEl: HTMLDivElement;
  let live: HTMLParagraphElement;
  let stepcap: HTMLDivElement;
  let refRow = $state(false); // mix: the plain bar has become the reference (transition phase 1)
  let running: gsap.core.Timeline | null = null;

  const reaperIdx = weeks.findIndex((w) => w.contest === REAPER);
  const VOTES = [
    { k: 'nf', name: 'Not funny', cls: 'v1' },
    { k: 'sf', name: 'Somewhat funny', cls: 'v2' },
    { k: 'f', name: 'Funny', cls: 'v3' },
  ] as const;
  // v1 CAPS (s09.js:66), verbatim
  const CAPS: Record<Mode, string> = {
    mix: 'Vote shares of news captions and of plain captions with the same average rating, on the same drawing.',
    magnify: 'The same numbers as differences: news minus plain, in percentage points. Extremes are not funny plus funny.',
    strips: 'One dot per contest. Top: the rating gap, news minus plain. Bottom: the split, extra extreme votes at equal rating.',
  };
  const MODES = [
    { value: 'mix', label: 'Vote mix' },
    { value: 'magnify', label: 'Magnify' },
    { value: 'strips', label: 'Points vs split' },
  ];
  const pct = (x: number, dp = 1) => num(x * 100, dp, { unit: '%' });
  const pp = (x: number) => num(x, 1, { sign: true, unit: ' pp' });
  const maxShare = Math.max(...weeks.map((w) => w.share));

  // ---- current numbers (v1 current())
  const cur = $derived(
    sel < 0
      ? { t: pooled.t, p: pooled.p, gap: pooled.gap, ci: pooled.ci as [number, number] | null, n: null as number | null }
      : { t: weeks[sel].t, p: weeks[sel].p, gap: weeks[sel].gap, ci: null, n: weeks[sel].n },
  );
  const title = $derived.by(() => {
    if (sel < 0) return `All ${weeks.length} contests, pooled`;
    const w = weeks[sel];
    return `${w.contest === REAPER ? 'The Reaper, contest ' : 'Contest '}${w.contest}, week of ${weekLabel(w.start, w.end, true)}, ${w.n} news captions`;
  });
  const recompute = $derived(sel >= 0 || mode === 'strips'); // W1_G3 I3

  // ---- Magnify geometry (v1 drawMagnify, s09.js:287)
  const mag = $derived.by(() => {
    const rows = VOTES.map((v) => ({ k: v.k as string, name: v.name as string, cls: v.cls as string, d: 100 * (cur.t[v.k as keyof Mix] - cur.p[v.k as keyof Mix]), total: false }));
    rows.push({ k: 'both', name: 'Both extremes', cls: 'both', d: rows[0].d + rows[2].d, total: true });
    let m = 0;
    for (const r of rows) m = Math.max(m, Math.abs(r.d));
    if (cur.ci) m = Math.max(m, Math.abs(cur.ci[1]));
    m = Math.max(2, Math.ceil(m * 1.3)); // headroom so value labels fit
    const x = (v: number) => 50 + (50 * v) / m;
    const ticks: number[] = [];
    for (let t = -m; t <= m; t++) ticks.push(t);
    return { rows, m, x, ticks };
  });

  // ---- Strips (v1 drawStrips): deterministic swarm on the measured width
  let stripW = $state(640);
  type Dot = { i: number; x: number; dy: number };
  function swarm(vals: number[], m: number, w: number, r: number): Dot[] {
    const placed: Dot[] = [];
    const order = vals.map((_, i) => i).sort((a, b) => vals[a] - vals[b]);
    for (const i of order) {
      const xp = (100 * (vals[i] + m)) / (2 * m);
      const cx = (xp / 100) * w;
      let dy = 0, k = 0;
      for (;;) {
        const ok = placed.every((p) => !(Math.abs((p.x / 100) * w - cx) < 2 * r + 1 && Math.abs(p.dy - dy) < 2 * r + 1));
        if (ok) break;
        k++;
        dy = -k * (2 * r + 1) * 0.92; // stack upwards, never into the axis labels
        if (k > 5) break;
      }
      placed.push({ i, x: xp, dy });
    }
    return placed;
  }
  const strips = $derived.by(() => {
    const r = stripW < 420 ? 5 : 6;
    const specs = [
      { key: 'gapSd' as const, title: 'Points: rating gap, news minus plain (SD)', fact: facts.above, word: 'ahead in', unit: ' SD', dp: 2 },
      { key: 'gap' as const, title: 'Split: extra extreme votes at equal rating (pp)', fact: facts.gapAbove, word: 'right of zero in', unit: ' pp', dp: 1 },
    ];
    return specs.map((sp) => {
      const vals = weeks.map((w) => w[sp.key]);
      let m = Math.max(...vals.map(Math.abs));
      const step = m > 1.5 ? 1 : 0.5;
      m = Math.ceil(m / step) * step;
      const ticks: number[] = [];
      for (let t = -m; t <= m + 1e-9; t += step) ticks.push(Math.round(t * 10) / 10);
      const X = (v: number) => (100 * (v + m)) / (2 * m);
      return { ...sp, vals, m, step, ticks, X, r, dots: swarm(vals, m, stripW, r) };
    });
  });
  let hover: { s: number; i: number } | null = $state(null);
  function nearest(e: PointerEvent, s: number) {
    const el = e.currentTarget as HTMLElement;
    const b = el.getBoundingClientRect();
    const sp = strips[s];
    let best = -1, bd = 24;
    for (const d of sp.dots) {
      const dx = (d.x / 100) * b.width - (e.clientX - b.left);
      const dy = b.height * 0.7 + d.dy - (e.clientY - b.top);
      const dist = Math.hypot(dx, dy);
      if (dist < bd) { bd = dist; best = d.i; }
    }
    return best;
  }

  // ---- selection, modes, steps
  function scrollTileIntoView(i: number) {
    const t = row?.children[i + 1] as HTMLElement | undefined;
    if (!t) return;
    const l = t.offsetLeft - row.offsetLeft, w = t.offsetWidth;
    if (l < row.scrollLeft || l + w > row.scrollLeft + row.clientWidth) {
      const to = Math.max(0, l - (row.clientWidth - w) / 2);
      row.scrollTo?.({ left: to, behavior: prefersReduced() ? 'auto' : 'smooth' });
    }
  }
  function select(i: number, user: boolean, focus = false) {
    sel = i;
    scrollTileIntoView(i);
    if (focus) (row.children[i + 1] as HTMLElement | undefined)?.focus();
    if (user) {
      if (i < 0) announce(live, 'All contests pooled: news captions get ' + pp(pooled.gap) + ' more extreme votes.');
      else announce(live, 'Contest ' + weeks[i].contest + ': news captions get ' + pp(weeks[i].gap) + ' more extreme votes, from ' + weeks[i].n + ' news captions.');
    }
  }
  function tileKey(e: KeyboardEvent) {
    const tiles = Array.from(row.children) as HTMLElement[];
    const c = tiles.indexOf(document.activeElement as HTMLElement);
    if (c < 0) return;
    const k = e.key;
    let nx = k === 'ArrowRight' ? c + 1 : k === 'ArrowLeft' ? c - 1 : k === 'Home' ? 0 : k === 'End' ? tiles.length - 1 : -2;
    if (nx === -2) return;
    e.preventDefault();
    nx = Math.max(0, Math.min(tiles.length - 1, nx));
    select(nx - 1, true, true);
  }

  function finish() {
    if (running) { running.progress(1).kill(); running = null; }
  }
  /** mix -> magnify: the chapter hero (X3 §3.2 B table). 1.2 s, triggered. */
  async function playMagnify() {
    // 0-0.3 s: the plain bar collapses to a hairline at its own place and becomes the reference
    refRow = true;
    const plain = chartEl.querySelector('.mix__row--plain .mix__bar');
    const tl = gsap.timeline();
    running = tl;
    if (plain) tl.to(plain, { scaleY: 0.15, duration: 0.3, ease: 'power2.inOut' });
    await tl.then();
    if (running !== tl) return;
    // 0.3-0.8 s: the three news segments detach, move into three rows and re-anchor at zero (Flip on HTML divs)
    const state = Flip.getState(chartEl.querySelectorAll('.mix [data-flip-id]'));
    mode = 'magnify';
    refRow = false;
    await tick();
    const t2 = gsap.timeline({ onComplete: () => { if (running === t2) running = null; } });
    running = t2;
    t2.add(Flip.from(state, { targets: chartEl.querySelectorAll('.mag [data-flip-id]'), scale: true, duration: 0.5, ease: 'power2.inOut' }), 0);
    t2.from(chartEl.querySelectorAll('.mag__axis, .mag__grid'), { opacity: 0, duration: 0.5, ease: 'power2.inOut' }, 0);
    t2.from(chartEl.querySelectorAll('.mag__row:not(.mag__row--total) .mag__v'), { autoAlpha: 0, duration: 0.2 }, 0.4);
    // 0.8-1.0 s: "Both extremes" rises in
    t2.from(chartEl.querySelector('.mag__row--total'), { y: 24, autoAlpha: 0, duration: 0.2, ease: 'power3.out' }, 0.5);
    // 1.0-1.2 s: the CI whisker draws from the mean outward
    const ci = chartEl.querySelector<HTMLElement>('.mag__ci');
    if (ci) t2.from(ci, { scaleX: 0, transformOrigin: `${ci.dataset.origin}% 50%`, duration: 0.2, ease: 'power2.out' }, 0.7);
  }
  /** magnify -> mix (scroll back): the reverse Flip. */
  async function playUnmagnify() {
    const state = Flip.getState(chartEl.querySelectorAll('.mag [data-flip-id]'));
    mode = 'mix';
    await tick();
    const t = gsap.timeline({ onComplete: () => { if (running === t) running = null; } });
    running = t;
    t.add(Flip.from(state, { targets: chartEl.querySelectorAll('.mix [data-flip-id]'), scale: true, duration: 0.45, ease: 'power2.inOut' }), 0);
    const plain = chartEl.querySelector('.mix__row--plain .mix__bar');
    if (plain) t.from(plain, { scaleY: 0.15, duration: 0.3, ease: 'power2.inOut' }, 0.3);
  }
  async function goMode(next: Mode, animate: boolean) {
    finish();
    refRow = false;
    if (next === mode) return;
    if (!animate || !hydrated || prefersReduced()) { mode = next; return; }
    if (mode === 'mix' && next === 'magnify') return playMagnify();
    if (mode === 'magnify' && next === 'mix') return playUnmagnify();
    mode = next;
    await tick();
    const t = gsap.timeline({ onComplete: () => { if (running === t) running = null; } });
    running = t;
    t.from(chartEl.children, { autoAlpha: 0, y: 12, duration: 0.45, ease: 'power2.out' });
  }
  function applyStep(i: number, animate: boolean) {
    if (i === 0) { select(-1, false); goMode('mix', animate); }
    else if (i === 1) { select(-1, false); goMode('magnify', animate); }
    else if (i === 2) { select(reaperIdx, false); goMode('magnify', animate); }
    else { select(reaperIdx, false); goMode('strips', animate); }
  }

  // phone step caption (W2_G3 I5): the active step's text under the pills
  const capIndex = $derived(mode === 'strips' ? 3 : sel >= 0 ? 2 : mode === 'magnify' ? 1 : 0);
  $effect(() => {
    const i = capIndex;
    if (!stepcap || !hydrated) return;
    const src = root.closest('[data-sticky-scene]')?.querySelectorAll('[data-step] .step__card')[i];
    stepcap.replaceChildren(...(src ? Array.from(src.children).map((c) => c.cloneNode(true)) : []));
  });
  $effect(() => {
    story.s09.mode = mode;
    story.s09.sel = sel;
  });

  onMount(() => {
    gsap.registerPlugin(Flip);
    hydrated = true;
    const sc = root.closest<HTMLElement>('[data-sticky-scene]');
    // below the viewport at hydration: start on step 0 (the vote mix), so the reader sees Magnify happen
    if (root.getBoundingClientRect().top > innerHeight * 0.5) applyStep(0, false);
    const offSteps = sc ? scrollySteps(sc, (e) => applyStep(e.index, !e.instant)) : () => {};
    const gos = Array.from(sc?.querySelectorAll<HTMLButtonElement>('[data-go]') ?? []);
    const onGo = (e: Event) => {
      const b = e.currentTarget as HTMLButtonElement;
      applyStep(Number(b.dataset.go), true);
      if (currentVariant() !== 'full') root.scrollIntoView({ behavior: prefersReduced() ? 'auto' : 'smooth', block: 'start' });
      announce(live, (b.textContent || '').trim() + ': chart updated.');
    };
    gos.forEach((b) => b.addEventListener('click', onGo));
    // the step caption holds clones of the step buttons: one delegated listener
    const onCap = (e: Event) => {
      const b = (e.target as HTMLElement).closest<HTMLButtonElement>('[data-go]');
      if (b && stepcap.contains(b)) onGo({ currentTarget: b } as unknown as Event);
    };
    stepcap.addEventListener('click', onCap);
    requestRefresh();
    return () => {
      finish();
      offSteps();
      gos.forEach((b) => b.removeEventListener('click', onGo));
      stepcap.removeEventListener('click', onCap);
    };
  });
</script>

<div class="ns" bind:this={root} data-mode={mode}>
  <!-- tile row: a native horizontal scroller at every width (D9b, OV-45) -->
  <div class="ns-tiles">
    <div class="ns-tiles__head">
      <p class="ns-tiles__title" id="s09-tiles-title">The season, week by week. <span class="js-only">Tap a contest.</span></p>
      <div class="ns-tiles__nav js-only">
        <button class="ns-arrow" type="button" aria-label="Previous contest" onclick={() => select(Math.max(-1, sel - 1), true)}>
          <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M11 3.5 5.5 9l5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /></svg>
        </button>
        <button class="ns-arrow" type="button" aria-label="Next contest" onclick={() => select(Math.min(weeks.length - 1, sel + 1), true)}>
          <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M7 3.5 12.5 9 7 14.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /></svg>
        </button>
      </div>
    </div>
    <div class="ns-tiles__row" bind:this={row} role="group" aria-labelledby="s09-tiles-title" data-lenis-prevent onkeydown={tileKey}>
      <button type="button" class="ns-tile ns-tile--all" aria-pressed={sel === -1} tabindex={sel === -1 ? 0 : -1} onclick={() => select(-1, true)}>
        <span class="ns-tile__big" data-datum>All {weeks.length}</span>
        <span class="ns-tile__wk">contests, pooled</span>
        <span class="ns-tile__topics" data-datum>{years}</span>
      </button>
      {#each weeks as w, i (w.contest)}
        <button
          type="button"
          class="ns-tile"
          class:ns-tile--reaper={w.contest === REAPER}
          aria-pressed={sel === i}
          tabindex={sel === i ? 0 : -1}
          onclick={() => select(i, true)}
        >
          <span class="ns-tile__vis" aria-hidden="true">
            <span class="ns-tile__paper"><img src={w.src} alt="" width="96" height="72" loading="lazy" decoding="async" /></span>
            <span class="ns-tile__no" data-datum>{w.contest === REAPER ? 'Reaper' : 'No. ' + w.contest}</span>
            <span class="ns-tile__wk" data-datum>{(w.unsure ? '≈ ' : '') + weekLabel(w.start, w.end)}</span>
            <span class="ns-tile__topics">{w.topics.join(', ')}</span>
            <span class="ns-tile__share"><span class="ns-tile__bar"><i style:width="{Math.max(4, (100 * w.share) / maxShare)}%"></i></span><span data-datum>{pct(w.share)} news</span></span>
          </span>
          <span class="sr-only" data-datum>{`Contest ${w.contest}${w.contest === REAPER ? ', the Reaper' : ''}, week of ${weekLabel(w.start, w.end, true)}. Top topics: ${w.topics.join(', ')}. ${pct(w.share)} of captions name the news.`}</span>
        </button>
      {/each}
    </div>
    <p class="ns-tiles__note">≈ submission dates uncertain by a day or more (timing only; votes unaffected).</p>
  </div>

  <div class="ns-bar">
  <div class="ns-stepcap" data-stepcap bind:this={stepcap}></div>
  <div class="ns-modes js-only">
    <Segmented label="Chart view" options={MODES} value={mode} onchange={(v) => { goMode(v as Mode, true); announce(live, MODES.find((o) => o.value === v)!.label + ': chart updated.'); }} />
  </div>
  </div>

  <div class="ns-panel">
    <div class="ns-panel__head">
      <p class="ns-panel__title"><span data-datum>{title}</span></p>
      {#if recompute}<span class="badge">website recomputation</span>{/if}
    </div>
    <div class="ns-chart" bind:this={chartEl}>
      {#if mode === 'mix'}
        <div class="mix">
          {#each [{ lab: 'News captions', v: cur.t, news: true }, { lab: 'Plain captions, same rating', v: cur.p, news: false }] as r (r.lab)}
            <div class="mix__row" class:mix__row--plain={!r.news} class:is-ref={!r.news && refRow}>
              <p class="mix__lab">{r.lab}</p>
              <div class="mix__bar" aria-hidden="true">
                {#each VOTES as v (v.k)}
                  <span class="seg seg--{v.cls}" style:flex-grow={r.v[v.k]} data-flip-id={r.news ? 'seg-' + v.k : undefined}></span>
                {/each}
              </div>
              <p class="mix__vals">
                {#each VOTES as v (v.k)}<span class="mix__val"><span class="sw sw--{v.cls}"></span><span data-datum>{v.name} {pct(r.v[v.k])}</span></span>{/each}
              </p>
            </div>
          {/each}
          <p class="note">At this scale the two bars look the same. Press Magnify.</p>
        </div>
      {:else if mode === 'magnify'}
        <div class="mag">
          {#each mag.rows as r (r.k)}
            {@const lo = Math.min(0, r.d)}
            {@const hi = Math.max(0, r.d)}
            {@const end = r.total && cur.ci ? Math.max(r.d, cur.ci[1]) : r.d}
            {@const at = r.d >= 0 ? mag.x(end) : mag.x(0)}
            <div class="mag__row" class:mag__row--total={r.total}>
              <p class="mag__lab" aria-hidden="true"><span class="sw sw--{r.cls}"></span><span>{r.name}</span></p>
              <span class="sr-only" data-datum>{r.name + ': ' + pp(r.d) + ' for news captions'}</span>
              <div class="mag__track" aria-hidden="true"><div class="mag__plot">
                {#each mag.ticks as g (g)}<i class="mag__grid" class:mag__grid--zero={g === 0} style:left="{mag.x(g)}%"></i>{/each}
                <span class="mag__bar mag__bar--{r.cls}" data-flip-id={r.total ? undefined : 'seg-' + r.k} style:left="{mag.x(lo)}%" style:width="{mag.x(hi) - mag.x(lo)}%"></span>
                {#if r.total && cur.ci}
                  <span class="mag__ci" title="likely range" data-origin={(100 * (mag.x(r.d) - mag.x(cur.ci[0]))) / (mag.x(cur.ci[1]) - mag.x(cur.ci[0]))}
                    style:left="{mag.x(cur.ci[0])}%" style:width="{mag.x(cur.ci[1]) - mag.x(cur.ci[0])}%"></span>
                {/if}
                <span class="mag__v" data-datum style:left="calc({at}% + 6px)">{pp(r.d)}</span>
              </div></div>
            </div>
          {/each}
          <div class="mag__axis" aria-hidden="true">
            {#each mag.ticks as t (t)}<span class="mag__tick" class:mag__tick--zero={t === 0} style:left="{mag.x(t)}%" data-datum>{t === 0 ? '0' : num(t, 0, { sign: true })}</span>{/each}
          </div>
          <p class="note">Percentage points, news minus plain.{cur.ci ? ' Whisker: likely range of the extremes gap.' : ''} Fewer lukewarm votes, more of both extremes.</p>
        </div>
      {:else}
        <div class="strips" bind:clientWidth={stripW}>
          {#each strips as sp, si (sp.key)}
            <div class="strip">
              <div class="strip__head">
                <p class="strip__title">{sp.title}</p>
                <p class="strip__count">{sp.word} <FactSpan f={sp.fact} /></p>
              </div>
              <div class="strip__area" role="img" aria-label={si === 0 ? 'Rating gap: dots on both sides of zero.' : 'Split: every dot right of zero.'}
                onpointermove={(e) => { const i = nearest(e, si); hover = i >= 0 ? { s: si, i } : null; }}
                onpointerleave={() => (hover = null)}
                onclick={(e) => { const i = nearest(e as unknown as PointerEvent, si); if (i >= 0) select(i, true); }}>
                <svg class="strip__svg" aria-hidden="true">
                  <line class="baseline" x1="0%" x2="100%" y1="88%" y2="88%" />
                  {#each sp.ticks as t (t)}
                    <line class={Math.abs(t) < 1e-9 ? 'zero' : 'gridline'} x1="{sp.X(t)}%" x2="{sp.X(t)}%" y1="20%" y2="92%" />
                  {/each}
                  {#each sp.dots as d (d.i)}
                    <circle class="dot strip__dot" class:is-sel={d.i === sel} cx="{d.x}%" cy="70%" r={sp.r} style:transform="translateY({d.dy}px)" />
                    {#if weeks[d.i].contest === REAPER}<circle class="reaper-ring" cx="{d.x}%" cy="70%" r={sp.r + 3.5} style:transform="translateY({d.dy}px)" />{/if}
                    {#if d.i === sel && weeks[d.i].contest !== REAPER}<circle class="strip__selring" cx="{d.x}%" cy="70%" r={sp.r + 7} style:transform="translateY({d.dy}px)" />{/if}
                  {/each}
                </svg>
                {#if hover && hover.s === si}
                  {@const d = sp.dots.find((o) => o.i === hover!.i)!}
                  <div class="tip" style:left="{d.x}%" style:top="10%" style:transform={d.x > 60 ? 'translate(calc(-100% - 14px), -50%)' : 'translate(14px, -50%)'}>
                    <span class="tip__value" data-datum>Contest {weeks[d.i].contest}: {num(sp.vals[d.i], sp.dp, { sign: true, unit: sp.unit })}</span>
                  </div>
                {/if}
              </div>
              <div class="strip__x" aria-hidden="true">
                {#each sp.ticks as t (t)}<span class="tick" style:left="{sp.X(t)}%" data-datum>{Math.abs(t) < 1e-9 ? '0' : num(t, sp.step < 1 ? 1 : 0, { sign: true })}</span>{/each}
              </div>
            </div>
          {/each}
          <p class="strip__hints note"><span>← plain ahead</span>
          <span class="strip__legend">
            <span class="sw sw--ring"></span> the Reaper{#if sel >= 0 && weeks[sel].contest !== REAPER}<span class="sw sw--sel"></span> <span data-datum>contest {weeks[sel].contest}</span>{/if}</span>
          <span>news ahead →</span></p>
        </div>
      {/if}
    </div>
    <p class="fig__caption ns-cap">{CAPS[mode]}</p>
  </div>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .ns { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.9rem; min-width: 0; }
  .ns > *, .ns-tiles, .ns-panel { min-width: 0; }
  /* tiles */
  .ns-tiles__head { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
  .ns-tiles__title { font-size: var(--fs-small); font-weight: 600; color: var(--ink); }
  .ns-tiles__nav { display: flex; gap: 0.5rem; }
  .ns-arrow {
    width: var(--target); height: var(--target); display: grid; place-items: center; border-radius: 9999px;
    border: var(--hairline) solid var(--axis); background: var(--surface); color: var(--ink); cursor: pointer;
  }
  .ns-arrow:hover { border-color: var(--ink-2); }
  .ns-tiles__row {
    display: flex; gap: 0.6rem; overflow-x: auto; scroll-snap-type: x proximity; overscroll-behavior-x: contain;
    padding: 4px 2px 10px; scrollbar-width: thin;
  }
  .ns-tile__vis { display: grid; gap: 0.2rem; align-content: start; }
  .ns-tile {
    position: relative; flex: 0 0 8.4rem; scroll-snap-align: start; scroll-margin-inline: 1rem; display: grid; gap: 0.2rem; align-content: start;
    text-align: left; padding: 0.55rem; border-radius: 16px; cursor: pointer; color: var(--ink);
    background: var(--surface-2); border: var(--ring-w) solid transparent; min-height: var(--target);
    font: 400 var(--fs-chart)/1.3 var(--ff-sans); transition: border-color var(--dur-hover);
  }
  .ns-tile:hover { border-color: var(--axis); }
  .ns-tile[aria-pressed='true'] { border-color: var(--ink); }
  .ns-tile--all { flex-basis: 7rem; align-content: center; }
  .ns-tile__big { font-size: var(--fs-title); font-weight: 650; letter-spacing: -0.02em; line-height: 1.05; }
  .ns-tile__paper { display: grid; place-items: center; height: 56px; background: var(--paper); border: var(--hairline) solid var(--paper-edge); border-radius: 8px; padding: 4px; color-scheme: light; }
  .ns-tile__paper img { max-height: 46px; width: auto; max-width: 100%; }
  .ns-tile__no { font-weight: 600; font-size: var(--fs-small); }
  .ns-tile--reaper .ns-tile__no::after { content: ''; display: inline-block; width: 8px; height: 8px; margin-left: 0.4em; border-radius: 50%; box-shadow: inset 0 0 0 2px var(--c-mark); }
  .ns-tile__wk, .ns-tile__topics { color: var(--ink-2); }
  .ns-tile__topics { display: -webkit-box; -webkit-line-clamp: 1; line-clamp: 1; -webkit-box-orient: vertical; overflow: hidden; }
  .ns-tile__share { display: grid; gap: 0.2rem; }
  .ns-tile__bar { display: block; height: 6px; border-radius: 3px; background: var(--grid); }
  .ns-tile__bar i { display: block; height: 100%; border-radius: 3px; background: var(--c-topical); }
  .ns-tiles__note { font-size: var(--fs-chart); color: var(--ink-2); }
  .ns-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem 2rem; }
  .ns-stepcap { display: none; flex: 1 1 24rem; max-width: 40rem; }
  .ns-stepcap :global(p) { font-size: var(--fs-small); line-height: 1.45; color: var(--ink); }
  .ns-stepcap :global(.linkish) { min-height: var(--target); font-size: var(--fs-small); padding: 0; }
  :global(html.js) .ns-stepcap:not(:empty) { display: block; }
  @media (min-width: 1024px) { :global(html.js) .ns-stepcap { display: block; } }
  @media (min-width: 1024px) {
    .ns-stepcap :global(p) { font-size: 1rem; }
  }
  /* panel */
  .ns-panel { display: grid; gap: 0.75rem; }
  .ns-panel__head { display: flex; flex-wrap: wrap; gap: 0.4rem 0.75rem; align-items: baseline; }
  .ns-panel__title { font-size: 1.0625rem; font-weight: 600; }
  .ns-chart { min-height: 18.5rem; position: relative; }
  .ns-cap { min-height: 2.9em; }
  .ns-panel__head { min-height: 1.6rem; }
  /* vote mix */
  .mix { display: grid; gap: 1.4rem; }
  .mix__row { display: grid; gap: 0.45rem; }
  .mix__lab { font-size: var(--fs-small); font-weight: 600; transition: color var(--dur-state); }
  .mix__row.is-ref .mix__lab { color: var(--ink-2); }
  .mix__bar { display: flex; gap: var(--gap-mark); height: 28px; transform-origin: 50% 50%; }
  .seg { flex-basis: 0; min-width: 2px; height: 100%; }
  .seg:first-child { border-radius: 4px 0 0 4px; }
  .seg:last-child { border-radius: 0 4px 4px 0; }
  .seg--v1, .sw--v1 { background: var(--vote-1); }
  .seg--v2, .sw--v2 { background: var(--vote-2); }
  .seg--v3, .sw--v3 { background: var(--vote-3); }
  .sw--both { background: var(--c-topical); }
  .sw--sel { border-radius: 50%; background: transparent; box-shadow: inset 0 0 0 2px var(--link); margin-left: 1rem; }
  .mix__vals { display: flex; flex-wrap: wrap; gap: 0.3rem 1.1rem; font-size: var(--fs-chart); color: var(--ink); font-variant-numeric: tabular-nums; }
  .mix__val { display: inline-flex; align-items: center; gap: 0.4rem; }
  /* magnify */
  .mag { display: grid; gap: 0.7rem; --lab: 9.5rem; --gutter-v: 4.6em; }
  .mag__row { display: grid; grid-template-columns: var(--lab) minmax(0, 1fr); align-items: center; gap: 0.75rem; }
  .mag__lab { display: flex; align-items: center; gap: 0.45rem; font-size: var(--fs-small); color: var(--ink); }
  .mag__row--total .mag__lab { font-weight: 600; }
  .mag__track { position: relative; height: 44px; }
  .mag__plot { position: absolute; inset: 0 var(--gutter-v) 0 0; }
  .mag__grid { position: absolute; top: 0; bottom: 0; width: 1px; background: var(--grid); }
  .mag__grid--zero { background: var(--axis); width: 1.5px; }
  .mag__bar {
    position: absolute; top: 14px; height: 16px; border-radius: 4px; min-width: 2px;
    transition: left var(--dur-state) var(--ease-state), width var(--dur-state) var(--ease-state);
  }
  .mag__bar--v1 { background: var(--vote-1); }
  .mag__bar--v2 { background: var(--vote-2); }
  .mag__bar--v3 { background: var(--vote-3); }
  .mag__bar--both { background: var(--c-topical); top: 12px; height: 20px; }
  .mag__ci { position: absolute; top: 21px; height: 2px; background: var(--ink); border-radius: 1px; }
  .mag__ci::before, .mag__ci::after { content: ''; position: absolute; top: -6px; width: 2px; height: 14px; background: var(--ink); border-radius: 1px; }
  .mag__ci::before { left: 0; }
  .mag__ci::after { right: 0; }
  .mag__v {
    position: absolute; top: 50%; transform: translateY(-50%); font-size: var(--fs-chart); font-weight: 600; color: var(--ink);
    white-space: nowrap; font-variant-numeric: tabular-nums; text-shadow: 0 0 3px var(--surface), 0 0 3px var(--surface), 0 0 3px var(--surface);
    transition: left var(--dur-state) var(--ease-state);
  }
  .mag__row--total .mag__v { font-size: var(--fs-small); }
  .mag__axis { position: relative; height: 1.4rem; margin-left: calc(var(--lab) + 0.75rem); margin-right: var(--gutter-v); font-size: var(--fs-chart); }
  .mag__tick { position: absolute; transform: translateX(-50%); font-size: var(--fs-chart); color: var(--ink-2); font-variant-numeric: tabular-nums; }
  .mag__tick--zero { color: var(--ink); font-weight: 600; }
  @media (max-width: 600px) {
    .mag { --lab: 6.6rem; }
    .mag__lab { font-size: var(--fs-chart); }
    .mag__tick:not(.mag__tick--zero):nth-child(even) { visibility: hidden; }
  }
  /* strips */
  .strips { display: grid; gap: 0.6rem; }
  .strip__head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.2rem 1rem; font-size: var(--fs-chart); }
  .strip__title { color: var(--ink); font-weight: 600; }
  .strip__count { color: var(--ink); }
  .strip__area { position: relative; height: 84px; touch-action: pan-y; cursor: pointer; }
  .strip__svg { position: absolute; inset: 0; width: 100%; height: 100%; }
  .strip__dot { fill: var(--c-topical); }
  .strip__dot.is-sel { fill: var(--c-topical); }
  .strip__selring { fill: none; stroke: var(--link); stroke-width: 2; }
  .strip__x { position: relative; height: 1.3rem; }
  .strip__x .tick { transform: translateX(-50%); top: 0.2rem; }
  .strip__x .tick:first-child { transform: none; }
  .strip__x .tick:last-child { transform: translateX(-100%); }
  .strip__hints { display: flex; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
  .strip__legend { display: flex; align-items: center; gap: 0.4rem; }
  @media (min-width: 1024px) {
    .ns-chart { min-height: 21.5rem; }
    .ns-stepcap { min-height: calc(3 * 1.45em + var(--target)); }
    .mag__track { height: 52px; }
    .mag__bar { top: 16px; height: 20px; }
    .mag__bar--both { top: 14px; height: 24px; }
    .mag__ci { top: 25px; }
  }
</style>
