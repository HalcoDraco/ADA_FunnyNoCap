<script lang="ts">
  // s09 NewsSeason (owner B5; plain rewrite s09a, OV-56a–c; one name for the finding, "divided votes", OV-59b).
  // Three views of one comparison, news jokes against ordinary captions with the same average score:
  //   mix     = the two groups' vote mix, lukewarm ('somewhat funny') highlighted, the other votes muted;
  //   magnify = the difference between the two bars, enlarged, per 100 votes, with its margin of error;
  //   strips  = the key visual: one dot per contest, score difference | divided votes, same layout.
  // Driven by the week tiles (mix, magnify), the view pills, the step buttons [data-go] and, at `full`, by
  // scrollySteps on the sticky scene (v1 applyStep). View changes are a short crossfade.
  // SSR = strips (the state the h2 claims: no better score, but more divided votes in every contest).
  import { onMount, tick } from 'svelte';
  import { gsap } from 'gsap';
  import Segmented from '../Segmented.svelte';
  import FactSpan from '../FactSpan.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { scrollySteps, requestRefresh, prefersReduced, currentVariant } from '../../motion';
  import { story } from '../../state/story.svelte';
  import { weekLabel, REAPER, type Week, type Pooled, type Mix } from './weeks';

  type Mode = 'mix' | 'magnify' | 'strips';
  type F = { id: string; display: string };
  type Facts = {
    a7_rating_above: F; a7_extreme_gap_above: F; a7_extreme_gap_pp_v100: F; a7_rating_gap_sd: F; a7_rating_gap_ci: F;
  };
  let { weeks, pooled, facts, years }: { weeks: Week[]; pooled: Pooled; facts: Facts; years: string } = $props();

  // ---- state (SSR: the two panels, all contests)
  let mode: Mode = $state('strips');
  let sel = $state(-1);
  let hydrated = $state(false);
  let root: HTMLDivElement;
  let row: HTMLDivElement | undefined = $state();
  let chartEl: HTMLDivElement;
  let live: HTMLParagraphElement;
  let stepcap: HTMLDivElement;
  let running: gsap.core.Timeline | null = null;

  const reaperIdx = weeks.findIndex((w) => w.contest === REAPER);
  // lukewarm is the vote the chapter is about; the votes at the two ends are muted context
  const VOTES = [
    { k: 'nf', name: "'not funny'", short: 'not funny', cls: 'v1' },
    { k: 'sf', name: "lukewarm ('somewhat funny')", short: 'lukewarm', cls: 'v2' },
    { k: 'f', name: "'funny'", short: 'funny', cls: 'v3' },
  ] as const;
  const TITLES: Record<Mode, string> = {
    mix: 'The mix of votes',
    magnify: 'The difference between the two bars, enlarged',
    strips: 'Every contest: score and divided votes',
  };
  const CAP_MIX = "Each bar is a group of captions with all their votes added up, not one caption. The ordinary captions are picked on the same drawings to have the news jokes' average score, because the mix of votes depends heavily on how good a caption is.";
  const CAP_MAG = "News jokes minus ordinary captions with the same average score. Both ends: 'funny' plus 'not funny' votes, the divided votes.";
  const MODES = [
    { value: 'mix', label: 'Vote mix' },
    { value: 'magnify', label: 'Magnify' },
    { value: 'strips', label: 'Every contest' },
  ];
  const pct = (x: number, dp = 1) => num(x * 100, dp, { unit: '%' });
  const d100 = (x: number) => num(x, 1, { sign: true });   // a pp difference = votes per 100 votes
  const maxShare = Math.max(...weeks.map((w) => w.share));

  // ---- current numbers (v1 current())
  const cur = $derived(
    sel < 0
      ? { t: pooled.t, p: pooled.p, gap: pooled.gap, ci: pooled.ci as [number, number] | null, n: null as number | null }
      : { t: weeks[sel].t, p: weeks[sel].p, gap: weeks[sel].gap, ci: null, n: weeks[sel].n },
  );
  const scope = $derived.by(() => {
    if (sel < 0) return `All ${weeks.length} contests, all votes added up`;
    const w = weeks[sel];
    return `${w.contest === REAPER ? 'The Reaper, contest ' : 'Contest '}${w.contest}, week of ${weekLabel(w.start, w.end, true)}, ${w.n} news jokes`;
  });
  // lukewarm difference, per 100 votes (news minus ordinary), and where the lukewarm segments end on the bars
  const lukeD = $derived(100 * (cur.t.sf - cur.p.sf));
  const lukeEnd = $derived(100 * Math.max(cur.t.nf + cur.t.sf, cur.p.nf + cur.p.sf));

  // ---- Magnify geometry (v1 drawMagnify, s09.js:287)
  const mag = $derived.by(() => {
    const rows = VOTES.map((v) => ({ k: v.k as string, name: v.name as string, cls: v.cls as string, d: 100 * (cur.t[v.k as keyof Mix] - cur.p[v.k as keyof Mix]), total: false }));
    rows.push({ k: 'both', name: "Both ends ('funny' + 'not funny')", cls: 'both', d: rows[0].d + rows[2].d, total: true });
    let m = 0;
    for (const r of rows) m = Math.max(m, Math.abs(r.d));
    if (cur.ci) m = Math.max(m, Math.abs(cur.ci[1]));
    m = Math.max(2, Math.ceil(m * 1.3)); // headroom so value labels fit
    const x = (v: number) => 50 + (50 * v) / m;
    const ticks: number[] = [];
    for (let t = -m; t <= m; t++) ticks.push(t);
    return { rows, m, x, ticks };
  });

  // ---- Strips: two panels with the same layout, deterministic swarm on the measured width
  let stripW = $state(360); // SSR / no-JS: lay the swarm out for a phone, so dots never overlap at any width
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
    const r = stripW < 420 ? 5.5 : 6.5;
    const specs = [
      { key: 'gapSd' as const, title: 'Score', sub: 'news jokes minus ordinary captions', lo: 'news jokes score lower', hi: 'news jokes score higher',
        pre: 'Better score in only', fact: facts.a7_rating_above, post: 'contests: no clear winner', unit: ' SD',
        axis: "difference in standard deviations (SD) of the drawing's scores", aria: 'Score: the dots fall on both sides of no difference.', dp: 2 },
      { key: 'gap' as const, title: 'Divided votes', sub: 'extra, compared with ordinary captions', lo: 'less divided', hi: 'more divided',
        pre: 'More divided votes in', fact: facts.a7_extreme_gap_above, post: 'contests: every time', unit: ' per 100 votes',
        axis: 'extra votes at the two ends per 100 votes', aria: "Divided votes: every dot is on the 'more' side.", dp: 1 },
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
      const dy = b.height * 0.72 + d.dy - (e.clientY - b.top);
      const dist = Math.hypot(dx, dy);
      if (dist < bd) { bd = dist; best = d.i; }
    }
    return best;
  }

  // ---- selection, modes, steps
  function scrollTileIntoView(i: number) {
    const t = row?.children[i + 1] as HTMLElement | undefined;
    if (!row || !t) return;
    const l = t.offsetLeft - row.offsetLeft, w = t.offsetWidth;
    if (l < row.scrollLeft || l + w > row.scrollLeft + row.clientWidth) {
      const to = Math.max(0, l - (row.clientWidth - w) / 2);
      row.scrollTo?.({ left: to, behavior: prefersReduced() ? 'auto' : 'smooth' });
    }
  }
  function select(i: number, user: boolean, focus = false) {
    sel = i;
    scrollTileIntoView(i);
    if (focus) (row?.children[i + 1] as HTMLElement | undefined)?.focus();
    if (user) {
      if (i < 0) announce(live, `All contests: divided votes, ${d100(pooled.gap)} per 100 votes for news jokes.`);
      else announce(live, `Contest ${weeks[i].contest}: divided votes, ${d100(weeks[i].gap)} per 100 votes for news jokes, from ${weeks[i].n} news jokes.`);
    }
  }
  function tileKey(e: KeyboardEvent) {
    if (!row) return;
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
  /** Every view change is the same short crossfade: the new view fades in where the old one was. */
  async function goMode(next: Mode, animate: boolean) {
    finish();
    if (next === mode) return;
    mode = next;
    requestRefresh();
    if (!animate || !hydrated || prefersReduced()) return;
    await tick();
    const t = gsap.timeline({ onComplete: () => { if (running === t) running = null; } });
    running = t;
    t.from(chartEl.children, { autoAlpha: 0, duration: 0.3, ease: 'power2.out' });
  }
  function applyStep(i: number, animate: boolean) {
    if (i === 0) { select(-1, false); goMode('mix', animate); }
    else if (i === 1) { select(-1, false); goMode('magnify', animate); }
    else if (i === 2) { select(reaperIdx, false); goMode('magnify', animate); }
    else { select(-1, false); goMode('strips', animate); }
  }

  // step caption: the active step's text above the chart (W2_G3 I5)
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
    hydrated = true;
    const sc = root.closest<HTMLElement>('[data-sticky-scene]');
    // full (sticky, scroll-driven): below the viewport at hydration, start on step 0 (the vote mix), so the reader
    // sees the story unfold. Phones and reduced motion keep the SSR view (the two panels, the h2's claim); the pills
    // and the step caption reach the other views.
    if (currentVariant() === 'full' && root.getBoundingClientRect().top > innerHeight * 0.5) applyStep(0, false);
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

{#snippet mixView()}
    <div class="mix">
      {#each [{ lab: 'All news jokes', sub: 'every vote they got, added up', v: cur.t, news: true }, { lab: 'Ordinary captions, same average score', sub: 'picked on the same drawings to match', v: cur.p, news: false }] as r (r.lab)}
        <div class="mix__row" class:mix__row--plain={!r.news}>
          <p class="mix__lab">{r.lab} <small>({r.sub})</small></p>
          <div class="mix__bar" aria-hidden="true">
            {#each VOTES as v (v.k)}
              <span class="mseg mseg--{v.cls}" style:flex-grow={r.v[v.k]}></span>
            {/each}
          </div>
          <p class="mix__vals">
            {#each VOTES as v (v.k)}<span class="mix__val" class:mix__val--on={v.k === 'sf'}><span class="sw msw--{v.cls}"></span><span data-datum>{v.short} {pct(r.v[v.k])}</span></span>{/each}
          </p>
        </div>
      {/each}
      <div class="mix__diff" style:--end="{lukeEnd}%">
        <p class="mix__difflab"><span class="mix__arrow" aria-hidden="true">↑</span> <span>Lukewarm votes, news jokes:</span> <b data-datum>{d100(lukeD)}</b> <span data-nolint>per 100 votes</span></p>
      </div>
      <p class="note">Most votes in these contests are 'not funny' anyway, so the grey part is long in both bars.</p>
    </div>
{/snippet}

{#snippet magView()}
    <div class="mag">
      {#each mag.rows as r (r.k)}
        {@const lo = Math.min(0, r.d)}
        {@const hi = Math.max(0, r.d)}
        {@const end = r.total && cur.ci ? Math.max(r.d, cur.ci[1]) : r.d}
        {@const at = r.d >= 0 ? mag.x(end) : mag.x(0)}
        <div class="mag__row" class:mag__row--total={r.total} class:mag__row--muted={r.k === 'nf' || r.k === 'f'}>
          <p class="mag__lab" aria-hidden="true"><span class="sw msw--{r.cls}"></span><span>{r.name}</span></p>
          <span class="sr-only" data-datum>{r.name + ': ' + d100(r.d) + ' per 100 votes for news jokes'}</span>
          <div class="mag__track" aria-hidden="true"><div class="mag__plot">
            {#each mag.ticks as g (g)}<i class="mag__grid" class:mag__grid--zero={g === 0} style:left="{mag.x(g)}%"></i>{/each}
            <span class="mag__bar mag__bar--{r.cls}" style:left="{mag.x(lo)}%" style:width="{mag.x(hi) - mag.x(lo)}%"></span>
            {#if r.total && cur.ci}
              <span class="mag__ci" title="margin of error"
                style:left="{mag.x(cur.ci[0])}%" style:width="{mag.x(cur.ci[1]) - mag.x(cur.ci[0])}%"></span>
            {/if}
            <span class="mag__v" data-datum style:left="calc({at}% + 6px)">{d100(r.d)}</span>
          </div></div>
        </div>
      {/each}
      <div class="mag__axis" aria-hidden="true">
        {#each mag.ticks as t (t)}<span class="mag__tick" class:mag__tick--zero={t === 0} style:left="{mag.x(t)}%" data-datum>{t === 0 ? '0' : num(t, 0, { sign: true })}</span>{/each}
      </div>
      <p class="mag__xt" aria-hidden="true"><span class="mag__dir">← fewer for news jokes</span><span class="mag__unit" data-nolint>votes per 100 votes</span><span class="mag__dir mag__dir--r">more for news jokes →</span></p>
      <p class="note">{cur.ci ? 'The whisker on the last bar is its margin of error. ' : 'One contest has few news jokes, so its numbers are noisy. '}Lukewarm votes go down by about as much as votes at the two ends go up: divided votes.</p>
    </div>
{/snippet}

<div class="ns" bind:this={root} data-mode={mode}>
  <div class="ns-bar">
    <div class="ns-stepcap" data-stepcap bind:this={stepcap}></div>
    <div class="ns-modes js-only">
      <Segmented label="Chart view" options={MODES} value={mode} onchange={(v) => { goMode(v as Mode, true); announce(live, MODES.find((o) => o.value === v)!.label + ': chart updated.'); }} />
    </div>
  </div>

  <!-- tile row (mix and magnify only): a native horizontal scroller at every width (D9b, OV-45) -->
  {#if mode !== 'strips'}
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
          <span class="ns-tile__wk">contests</span>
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
              <span class="ns-tile__paper"><img src={w.src} alt="" width="160" height="120" loading="lazy" decoding="async" /></span>
              <span class="ns-tile__no" data-datum>{w.contest === REAPER ? 'Reaper' : 'No. ' + w.contest}</span>
              <span class="ns-tile__wk" data-datum>{(w.unsure ? '≈ ' : '') + weekLabel(w.start, w.end)}</span>
              <span class="ns-tile__topics">{w.topics.join(', ')}</span>
              <span class="ns-tile__share"><span class="ns-tile__bar"><i style:width="{Math.max(4, (100 * w.share) / maxShare)}%"></i></span><span data-datum>{pct(w.share)} news</span></span>
            </span>
            <span class="sr-only" data-datum>{`Contest ${w.contest}${w.contest === REAPER ? ', the Reaper' : ''}, week of ${weekLabel(w.start, w.end, true)}. Top topics: ${w.topics.join(', ')}. ${pct(w.share)} of captions are news jokes.`}</span>
          </button>
        {/each}
      </div>
      <p class="ns-tiles__note">≈ submission dates uncertain by a day or more (timing only; votes unaffected).</p>
    </div>
  {/if}

  <div class="ns-panel">
    <div class="ns-panel__head">
      <p class="ns-panel__title">{TITLES[mode]}</p>
      {#if mode !== 'strips'}<p class="ns-panel__scope"><span data-datum>{scope}</span></p>{/if}
    </div>
    <div class="ns-chart" bind:this={chartEl}>
      {#if mode === 'mix'}
        {@render mixView()}
      {:else if mode === 'magnify'}
        {@render magView()}
      {:else}
        <div class="strips" bind:clientWidth={stripW}>
          {#each strips as sp, si (sp.key)}
            <div class="strip">
              <div class="strip__head">
                <p class="strip__title">{sp.title} <small>({sp.sub})</small></p>
                <p class="strip__claim" class:strip__claim--yes={si === 1}>{sp.pre} <FactSpan f={sp.fact} /> {sp.post}</p>
              </div>
              <p class="strip__sides" aria-hidden="true"><span>← {sp.lo}</span><span>{sp.hi} →</span></p>
              <div class="strip__area" role="img" aria-label={sp.aria}
                onpointermove={(e) => { const i = nearest(e, si); hover = i >= 0 ? { s: si, i } : null; }}
                onpointerleave={() => (hover = null)}
                onclick={(e) => { const i = nearest(e as unknown as PointerEvent, si); if (i >= 0) select(i, true); }}>
                <span class="strip__half strip__half--hi" aria-hidden="true"></span>
                <svg class="strip__svg" aria-hidden="true">
                  <line class="baseline" x1="0%" x2="100%" y1="90%" y2="90%" />
                  {#each sp.ticks as t (t)}
                    <line class={Math.abs(t) < 1e-9 ? 'zero strip__zero' : 'gridline'} x1="{sp.X(t)}%" x2="{sp.X(t)}%" y1="4%" y2="94%" />
                  {/each}
                  {#each sp.dots as d (d.i)}
                    <circle class="dot strip__dot" class:is-sel={d.i === sel} cx="{d.x}%" cy="72%" r={sp.r} style:transform="translateY({d.dy}px)" />
                    {#if weeks[d.i].contest === REAPER}<circle class="reaper-ring" cx="{d.x}%" cy="72%" r={sp.r + 3.5} style:transform="translateY({d.dy}px)" />{/if}
                    {#if d.i === sel && weeks[d.i].contest !== REAPER}<circle class="strip__selring" cx="{d.x}%" cy="72%" r={sp.r + 7} style:transform="translateY({d.dy}px)" />{/if}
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
                {#each sp.ticks as t, ti (t)}
                  {#if Math.abs(t) < 1e-9}<span class="tick strip__nodiff" style:left="{sp.X(t)}%">no difference</span>
                  {:else}<span class="tick" class:tick--end={ti === 0 || ti === sp.ticks.length - 1} style:left="{sp.X(t)}%" data-datum>{num(t, sp.step < 1 ? 1 : 0, { sign: true })}</span>{/if}
                {/each}
              </div>
              <p class="strip__unit" data-nolint>{sp.axis}</p>
            </div>
          {/each}
          <p class="strip__legend note"><span class="sw sw--ring"></span> <span>the Reaper</span>{#if sel >= 0 && weeks[sel].contest !== REAPER}<span class="sw sw--sel"></span> <span data-datum>contest {weeks[sel].contest}</span>{/if}</p>
        </div>
      {/if}
    </div>
    {#if mode === 'mix'}
      <p class="fig__caption ns-cap">{CAP_MIX}</p>
    {:else if mode === 'magnify'}
      <p class="fig__caption ns-cap">{CAP_MAG}</p>
    {:else}
      <p class="fig__caption ns-cap">One dot per contest. Average score difference <FactSpan f={facts.a7_rating_gap_sd} /> (margin of error <FactSpan f={facts.a7_rating_gap_ci} />); divided votes compared with ordinary captions with the same average score.</p>
    {/if}
  </div>

  <!-- No JS: the views the steps describe, below the two panels (all contests; hidden once JS runs) -->
  <div class="ns-static nojs-only">
    <div class="ns-panel">
      <div class="ns-panel__head"><p class="ns-panel__title">{TITLES.mix}</p><p class="ns-panel__scope"><span data-datum>{scope}</span></p></div>
      {@render mixView()}
      <p class="fig__caption ns-cap">{CAP_MIX}</p>
    </div>
    <div class="ns-panel">
      <div class="ns-panel__head"><p class="ns-panel__title">{TITLES.magnify}</p><p class="ns-panel__scope"><span data-datum>{scope}</span></p></div>
      {@render magView()}
      <p class="fig__caption ns-cap">{CAP_MAG}</p>
    </div>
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
    padding: 4px 2px 8px; scrollbar-width: thin; min-width: 0;
  }
  .ns-tile__vis { display: grid; gap: 0.15rem; align-content: start; }
  .ns-tile {
    position: relative; flex: 0 0 11rem; scroll-snap-align: start; scroll-margin-inline: 1rem; display: grid; gap: 0.2rem; align-content: start;
    text-align: left; padding: 0.5rem; border-radius: 16px; cursor: pointer; color: var(--ink);
    background: var(--surface-2); border: var(--ring-w) solid transparent; min-height: var(--target);
    font: 400 var(--fs-chart)/1.3 var(--ff-sans); transition: border-color var(--dur-hover);
  }
  .ns-tile:hover { border-color: var(--axis); }
  .ns-tile[aria-pressed='true'] { border-color: var(--ink); }
  .ns-tile--all { flex-basis: 8.5rem; align-content: center; }
  .ns-tile__big { font-size: var(--fs-title); font-weight: 650; letter-spacing: -0.02em; line-height: 1.05; }
  /* the drawing: a paper box, the image contained (never cropped, tinted or filtered) */
  .ns-tile__paper { display: grid; place-items: center; height: 88px; margin-bottom: 0.15rem; background: var(--paper); border: var(--hairline) solid var(--paper-edge); border-radius: 8px; padding: 4px; color-scheme: light; }
  .ns-tile__paper img { max-height: 78px; width: auto; height: auto; max-width: 100%; }
  .ns-tile__no { font-weight: 600; font-size: var(--fs-small); }
  .ns-tile--reaper .ns-tile__no::after { content: ''; display: inline-block; width: 8px; height: 8px; margin-left: 0.4em; border-radius: 50%; box-shadow: inset 0 0 0 2px var(--c-mark); }
  .ns-tile__wk, .ns-tile__topics { color: var(--ink-2); }
  .ns-tile__topics { display: -webkit-box; -webkit-line-clamp: 1; line-clamp: 1; -webkit-box-orient: vertical; overflow: hidden; }
  .ns-tile__share { display: grid; grid-template-columns: minmax(1.5rem, 1fr) auto; align-items: center; gap: 0.5rem; }
  .ns-tile__bar { display: block; height: 6px; border-radius: 3px; background: var(--grid); }
  .ns-tile__bar i { display: block; height: 100%; border-radius: 3px; background: var(--c-topical); }
  .ns-tiles__note { font-size: var(--fs-chart); color: var(--ink-2); }
  .ns-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem 2rem; }
  .ns-stepcap { display: none; flex: 1 1 24rem; max-width: 44rem; }
  .ns-stepcap :global(p) { font-size: var(--fs-small); line-height: 1.45; color: var(--ink); }
  .ns-stepcap :global(.linkish) { min-height: var(--target); font-size: var(--fs-small); padding: 0; }
  :global(html.js) .ns-stepcap:not(:empty) { display: block; }
  @media (min-width: 1024px) { :global(html.js) .ns-stepcap { display: block; } }
  .ns-modes :global(.pill) { padding-inline: 0.85em; }
  /* panel */
  .ns-panel { display: grid; gap: 0.75rem; }
  .ns-static { display: grid; gap: 2rem; margin-top: 1rem; }
  .ns-panel__head { display: flex; flex-wrap: wrap; gap: 0.2rem 0.9rem; align-items: baseline; min-height: 1.6rem; }
  .ns-panel__title { font-size: 1.0625rem; font-weight: 600; }
  .ns-panel__scope { font-size: var(--fs-small); color: var(--ink-2); }
  .ns-chart { min-height: 18.5rem; position: relative; }
  .ns-cap { min-height: 2.9em; }
  /* vote mix: lukewarm in colour, the votes at the two ends muted grey */
  .mix { display: grid; gap: 1.2rem; }
  .mix__row { display: grid; gap: 0.45rem; }
  .mix__lab { font-size: var(--fs-small); font-weight: 600; }
  .mix__lab small { font-size: inherit; font-weight: 400; color: var(--ink-2); }
  .mix__bar { display: flex; gap: var(--gap-mark); height: 28px; }
  .mseg { flex-basis: 0; min-width: 2px; height: 100%; }
  .mseg:first-child { border-radius: 4px 0 0 4px; }
  .mseg:last-child { border-radius: 0 4px 4px 0; }
  .mseg--v1, .msw--v1 { background: var(--context); }
  .mseg--v2, .msw--v2 { background: var(--vote-2); }
  .mseg--v3, .msw--v3 { background: color-mix(in srgb, var(--context) 55%, transparent); }
  .msw--both { background: var(--c-topical); }
  .sw--sel { border-radius: 50%; background: transparent; box-shadow: inset 0 0 0 2px var(--link); margin-left: 1rem; }
  .mix__vals { display: flex; flex-wrap: wrap; gap: 0.3rem 1.1rem; font-size: var(--fs-chart); color: var(--ink-2); font-variant-numeric: tabular-nums; }
  .mix__val { display: inline-flex; align-items: center; gap: 0.4rem; }
  .mix__val--on { color: var(--ink); font-weight: 600; }
  /* the direct label: ends under the lukewarm segments, points up at them */
  .mix__diff { position: relative; height: 1.6rem; margin-top: -0.6rem; }
  .mix__difflab {
    position: absolute; right: calc(100% - var(--end)); top: 0; white-space: nowrap; max-width: 100%;
    font-size: var(--fs-small); color: var(--ink); text-align: right;
  }
  .mix__difflab b { font-weight: 700; }
  @media (max-width: 600px) {
    .mix__diff { height: auto; }
    .mix__difflab { position: static; white-space: normal; max-width: none; }
  }
  .mix__arrow { color: var(--vote-2); font-weight: 700; }
  /* magnify */
  .mag { display: grid; gap: 0.6rem; --lab: 14.5rem; --gutter-v: 3.2em; }
  .mag__row { display: grid; grid-template-columns: var(--lab) minmax(0, 1fr); align-items: center; gap: 0.75rem; }
  .mag__lab { display: flex; align-items: center; gap: 0.45rem; font-size: var(--fs-small); color: var(--ink); }
  .mag__row--total .mag__lab { font-weight: 600; }
  .mag__row--muted .mag__lab { color: var(--ink-2); }
  .mag__track { position: relative; height: 44px; }
  .mag__plot { position: absolute; inset: 0 var(--gutter-v) 0 0; }
  .mag__grid { position: absolute; top: 0; bottom: 0; width: 1px; background: var(--grid); }
  .mag__grid--zero { background: var(--axis); width: 1.5px; }
  .mag__bar {
    position: absolute; top: 14px; height: 16px; border-radius: 4px; min-width: 2px;
    transition: left var(--dur-state) var(--ease-state), width var(--dur-state) var(--ease-state);
  }
  .mag__bar--v1 { background: var(--context); }
  .mag__bar--v2 { background: var(--vote-2); }
  .mag__bar--v3 { background: color-mix(in srgb, var(--context) 55%, transparent); }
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
  .mag__row--muted .mag__v { color: var(--ink-2); font-weight: 400; }
  .mag__row--total .mag__v { font-size: var(--fs-small); }
  .mag__xt {
    display: grid; grid-template-columns: 1fr auto 1fr; align-items: baseline; gap: 0.75rem;
    margin: 0.2rem var(--gutter-v) 0 calc(var(--lab) + 0.75rem); font-size: var(--fs-chart);
  }
  .mag__unit { font-weight: 600; color: var(--ink); text-align: center; }
  .mag__dir { color: var(--ink-2); }
  .mag__dir--r { text-align: right; }
  .mag__axis { position: relative; height: 1.4rem; margin-left: calc(var(--lab) + 0.75rem); margin-right: var(--gutter-v); font-size: var(--fs-chart); }
  .mag__tick { position: absolute; transform: translateX(-50%); font-size: var(--fs-chart); color: var(--ink-2); font-variant-numeric: tabular-nums; }
  .mag__tick--zero { color: var(--ink); font-weight: 600; }
  @media (max-width: 600px) {
    /* labels above their bars, so the bars get the full width */
    .mag { --lab: 0rem; --gutter-v: 2.6em; gap: 0.2rem; }
    .mag__row { grid-template-columns: minmax(0, 1fr); gap: 0; }
    .mag__lab { font-size: var(--fs-chart); }
    .mag__track { height: 34px; }
    .mag__bar { top: 9px; }
    .mag__bar--both { top: 7px; }
    .mag__ci { top: 16px; }
    .mag__xt { grid-template-columns: 1fr 1fr; margin-left: 0; }
    .mag__unit { grid-row: 2; grid-column: 1 / -1; }
    .mag__axis { margin-left: 0; }
    .mag__tick:not(.mag__tick--zero):nth-child(even) { visibility: hidden; }
  }
  /* strips: two panels, same layout; the "higher / more" half is shaded in both */
  .strips { display: grid; gap: 1.1rem; }
  .strip { display: grid; gap: 0.2rem; }
  .strip__head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 0.2rem 1.25rem; margin-bottom: 0.2rem; }
  .strip__title { font-size: var(--fs-small); color: var(--ink); font-weight: 600; }
  .strip__title small { font-size: inherit; font-weight: 400; color: var(--ink-2); }
  .strip__claim { font-family: var(--ff-display); font-size: clamp(1.0625rem, 0.95rem + 0.5vw, 1.375rem); line-height: 1.2; font-weight: 600; color: var(--ink); }
  .strip__claim--yes { color: var(--c-topical); }
  .strip__claim :global(.fact) { white-space: nowrap; }
  .strip__sides { display: flex; justify-content: space-between; gap: 1rem; font-size: var(--fs-chart); color: var(--ink-2); }
  .strip__sides span:last-child { text-align: right; color: var(--ink); font-weight: 600; }
  .strip__area { position: relative; height: 92px; touch-action: pan-y; cursor: pointer; }
  .strip__half { position: absolute; top: 4%; bottom: 10%; left: 50%; right: 0; background: color-mix(in srgb, var(--c-topical) 9%, transparent); border-radius: 0 8px 8px 0; }
  .strip__svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
  .strip__zero { stroke: var(--ink-2); stroke-width: 1.5; stroke-dasharray: 3 3; }
  .strip__dot { fill: var(--c-topical); }
  .strip__selring { fill: none; stroke: var(--link); stroke-width: 2; }
  .strip__x { position: relative; height: 1.3rem; }
  .strip__x .tick { transform: translateX(-50%); top: 0.2rem; }
  .strip__x .tick:first-child { transform: none; }
  .strip__x .tick:last-child { transform: translateX(-100%); }
  .strip__nodiff { color: var(--ink); font-weight: 600; }
  @media (max-width: 600px) { .strip__x .tick:not(.tick--end):not(.strip__nodiff) { visibility: hidden; } }
  .strip__unit { font-size: var(--fs-chart); color: var(--ink-2); text-align: center; }
  .strip__legend { display: flex; align-items: center; gap: 0.4rem; }
  /* >= 1024px the stage is sticky and calc(100svh - nav) tall (WideScrolly). In strips mode the tile row is gone,
     so the two panels have the room; in mix / magnify the tile row is back and the charts are shorter. */
  @media (min-width: 1024px) {
    .ns { gap: 0.75rem; }
    /* the "≈" note joins the title row instead of taking a line of its own */
    .ns-tiles { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: center; column-gap: 1.25rem; }
    .ns-tiles__head { display: contents; }
    .ns-tiles__title { grid-area: 1 / 1; }
    .ns-tiles__note { grid-area: 1 / 2; line-height: 1.3; text-wrap: pretty; }
    .ns-tiles__nav { grid-area: 1 / 3; }
    .ns-tiles__row { grid-area: 2 / 1 / 3 / -1; }
    .ns-stepcap { font-size: 1rem; line-height: 1.45; min-height: calc(4 * 1.45rem); }
    .ns-stepcap :global(p) { display: inline; font-size: 1rem; line-height: 1.45; margin-right: 0.4em; }
    .ns-stepcap :global(.linkish) { font-size: 1rem; margin-block: calc((1.45rem - var(--target)) / 2); }
    .ns-panel { gap: 0.6rem; }
    .ns-chart { min-height: 17rem; }
    .ns-cap { max-width: none; min-height: 1.45em; }
    .mag__track { height: 40px; }
    .mag__bar { top: 11px; height: 18px; }
    .mag__bar--both { top: 9px; height: 22px; }
    .mag__ci { top: 19px; }
    .strip__area { height: 100px; }
    .mix { gap: 0.9rem; }
    .mix__diff { margin-top: -0.4rem; height: 1.4rem; }
  }
  @media (min-width: 1200px) {
    .ns-stepcap { min-height: calc(3 * 1.45rem); }
  }
</style>
