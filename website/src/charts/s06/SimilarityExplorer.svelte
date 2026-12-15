<script lang="ts">
  // s06 "Be original?" similarity explorer (B3). Port of v1 s06.js; X2 card s06; I1 G2-I3 (table headers in the section).
  // v1 state ids (story.s06): 0 "The Reaper's map" (600-point cloud), 3 "All pools" (per-pool beeswarm or official
  // MiniLM medians), 2 "Even contests, by tenth" (word-overlap curve, post hoc), 1 "The Reaper, by tenth" (the cloud
  // poured into ten crowdedness columns, stars = the 10 best captions).
  // SSR / no-JS: state 3, measure "Word overlap" (the h2 state). The 600 points are NOT props (D8): they come from
  // loadData('similarity_636') after hydration; until then the state 0/1 pills are aria-disabled and the chart stays
  // in state 3. Caption text only for allowlisted points (v1 design §5b).
  import { onMount } from 'svelte';
  import { gsap } from 'gsap';
  import Axis from '../Axis.svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { loadData } from '../../utils/data';
  import { beeswarm } from '../layout';
  import { story } from '../../state/story.svelte';
  import { scrollySteps, requestRefresh, prefersReduced } from '../../motion';

  type Lane = { key: 'uniform22' | 'uneven359' | 'random540'; pools: [number, number][] }; // [pool, tfidf_rho]
  type K = Record<string, Record<string, { MiniLM: number; 'TF-IDF': number }>>;
  let { lanes, dec, top, curve, kMed, poolCaptions, sample }:
    { lanes: Lane[]; dec: number[]; top: number[]; curve: number[]; kMed: K; poolCaptions: number; sample: number } = $props();

  type SimPt = { allowlisted: boolean; density: number; density_decile: number; mean_rating: number; text: string | null;
                 nearest_caption: string | null; votes: number; x: number; y: number; z: number };
  const ORDER = [0, 3, 2, 1] as const; // v1 pill and step order
  const LABEL: Record<number, string> = { 0: "The Reaper's map", 3: 'All pools', 2: 'Even contests, by tenth', 1: 'The Reaper, by tenth' };
  const N540 = 'contest 540 (random allocation, a separate replication case)';
  const KS = Object.keys(kMed.uniform22).sort((a, b) => +a - +b);
  const med = (a: number[]) => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
  const q = (d: number) => Math.min(5, Math.max(1, Math.ceil(d / 2))); // 10 tenths -> 5 amber classes (X2 §0.4)

  let mounted = $state(false);
  let pts: SimPt[] | null = $state.raw(null);
  let loadFailed = $state(false);
  let want: 0 | 1 | 2 | 3 = $state(3);
  const st = $derived(want <= 1 && !pts ? 3 : want);
  let measure: 'TF-IDF' | 'MiniLM' = $state('TF-IDF');
  let kSel = $state('10');
  let sel = $state(-1);
  let W = $state(640), H = $state(420);
  let host: HTMLElement, area: HTMLElement, live: HTMLElement, cap: HTMLElement;

  // ---------- state 3: per-pool swarm (x in %, dy in px; deterministic, re-laid out for the real width) ----------
  const sx = (v: number) => Math.round((1 + ((v + 0.1) / 0.55) * 98) * 100) / 100;
  const LANE_Y = { uniform22: 20, uneven359: 57, random540: 89 } as const;
  const LANE_MAX = { uniform22: 26, uneven359: 52, random540: 0 } as const;
  const RF = { uniform22: 1, uneven359: 0.85, random540: 1.3 } as const;
  const R0 = $derived(W < 480 ? 2.6 : 3.4);
  const swarm = $derived(lanes.map((ln) => {
    const order = ln.pools.map((_, i) => i).sort((a, b) => (ln.pools[a][0] === 636 ? -1 : ln.pools[b][0] === 636 ? 1 : ln.pools[a][1] - ln.pools[b][1]));
    const bs = beeswarm(order.map((i) => sx(ln.pools[i][1])), { width: W, r: R0 * RF[ln.key], pad: 0.8, maxDy: Math.min(LANE_MAX[ln.key], H * 0.14) });
    const dots = order.map((i, k) => ({ pool: ln.pools[i][0], v: ln.pools[i][1], x: bs[k].x, dy: bs[k].dy }));
    return { key: ln.key, n: ln.pools.length, dots, median: med(ln.pools.map((p) => p[1])) };
  }));
  const laneName = (key: Lane['key'], n: number) => (key === 'uniform22' ? `${n} even contests` : key === 'uneven359' ? `${n} uneven contests` : N540);
  // below 440px Axis hides odd ticks (last kept): five ticks keep the visible ones evenly spaced (B2 review)
  const sTicks = $derived((W < 440 ? [-0.1, 0, 0.1, 0.2, 0.3] : [-0.1, 0, 0.1, 0.2, 0.3, 0.4]).map((v) => ({ v, pos: sx(v), label: num(v, 1) })));
  const mlVal = (key: string) => kMed[key][kSel].MiniLM;

  // ---------- states 1 and 2: ten tenths ----------
  const yr = (v: number) => Math.round((14 + ((1.7 - v) / 0.7) * 86) * 100) / 100; // rating 1..1.7 (state 1)
  const yz = (v: number) => Math.round((6 + (0.5 - v) * 88) * 100) / 100; // z -0.5..0.5 (state 2)
  const decTicks = Array.from({ length: 10 }, (_, i) => ({ v: i + 1, pos: i * 10 + 5, label: String(i + 1) }));
  const rTicks = [1, 1.2, 1.4, 1.6].map((v) => ({ v, pos: yr(v), label: num(v, 1) }));
  const zTicks = [0.4, 0.2, 0, -0.2, -0.4].map((v) => ({ v, pos: yz(v), label: v ? num(v, 1, { sign: true }) : '0' }));
  const stars = top.flatMap((nTop, i) => Array.from({ length: nTop }, (_, k) => ({ i, k, n: nTop })));

  // ---------- states 0 and 1: the 600 points in px (equal-scale cloud, then columns) ----------
  type Geo = { c: { x: number; y: number }[]; k: { x: number; y: number }[] };
  const jit = (() => { let s = 636 | 0; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })();
  let jx: number[] = [];
  const geo: Geo | null = $derived.by(() => {
    if (!pts) return null;
    const xs = pts.map((d) => d.x), ys = pts.map((d) => d.y);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const pad = 14, sc = Math.min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0));
    const ox = (W - (x1 - x0) * sc) / 2, oy = (H - (y1 - y0) * sc) / 2, colW = W / 10;
    return {
      c: pts.map((d) => ({ x: ox + (d.x - x0) * sc, y: oy + (y1 - d.y) * sc })),
      k: pts.map((d, i) => ({ x: (d.density_decile - 0.5) * colW + (jx[i] - 0.5) * colW * 0.62, y: (yr(d.mean_rating) / 100) * H })),
    };
  });
  const readable = $derived(pts ? pts.map((d, i) => i).filter((i) => pts![i].allowlisted && pts![i].text).sort((a, b) => pts![a].density - pts![b].density) : []);
  let mix = $state(0); // 0 = cloud layout, 1 = columns layout
  let tw: gsap.core.Tween | null = null;
  const dotPos = (i: number) => {
    const g = geo!, a = g.c[i], b = g.k[i];
    const t = Math.max(0, Math.min(1, mix * 1.35 - pts![i].density * 0.6)); // v1 pour: stagger by density
    const e = mix >= 1 ? 1 : mix <= 0 ? 0 : t;
    return { x: a.x + (b.x - a.x) * e, y: a.y + (b.y - a.y) * e };
  };
  const rDot = $derived((W < 480 ? 2.7 : 3.4) * (1 - 0.22 * mix));

  function pour(to: 0 | 1, animate: boolean) {
    tw?.kill();
    if (!animate || prefersReduced()) { mix = to; return; }
    const o = { m: mix };
    tw = gsap.to(o, { m: to, duration: 0.9, ease: 'power2.inOut', onUpdate: () => { mix = o.m; } });
  }

  // ---------- state changes ----------
  function setState(s: 0 | 1 | 2 | 3, animate: boolean) {
    want = s;
    if (s <= 1 && pts) pour(s as 0 | 1, animate && mounted);
    if (cap) fillCap();
  }
  function fillCap() {
    const card = host?.closest('[data-sticky-scene]')?.querySelector(`[data-step="${ORDER.indexOf(st as 0)}"] .step__card`);
    cap?.replaceChildren(...(card ? Array.from(card.childNodes).map((c) => c.cloneNode(true)) : []));
  }
  function choose(s: 0 | 1 | 2 | 3) {
    if (s <= 1 && !pts) return;
    story.s06 = s;
    queueMicrotask(() => announce(live, label()));
  }

  function label() {
    if (st === 0) return `Map of a random sample of ${sample} of the ${num(poolCaptions)} captions for the Reaper drawing; captions with similar wording sit close together, coloured from lonely to crowded. A table version follows.`;
    if (st === 1) return `The same captions sorted into ten crowdedness tenths. Mean rating of all captions rises from ${num(dec[0], 2)} in the loneliest tenth to ${num(dec[9], 2)} in the most crowded. The 10 best captions sit in tenths ${top.findIndex((n) => n) + 1} to ${10 - [...top].reverse().findIndex((n) => n)} (post hoc, one drawing).`;
    if (st === 2) return `Even contests, word-overlap measure (post hoc): mean z by crowdedness tenth rises from ${num(curve[0], 2, { sign: true })} to ${num(curve[9], 2, { sign: true })}, symmetric around the average.`;
    if (measure === 'MiniLM') return `Official MiniLM medians with the ${kSel} nearest neighbours, after length and predictability controls: even ${num(mlVal('uniform22'), 2)}, uneven ${num(mlVal('uneven359'), 2)}, ${N540} ${num(mlVal('random540'), 2)}. Per-pool MiniLM values are not available.`;
    return `Beeswarm of the crowdedness–rating correlation in every pool, word-overlap measure, website recomputation (post hoc). Medians: even ${num(swarm[0].median, 2)}, uneven ${num(swarm[1].median, 2)}, ${N540} ${num(swarm[2].dots[0]?.v, 2)}.`;
  }

  // ---------- selection (states 0/1) ----------
  function select(i: number, say: boolean) {
    if (i < 0 || !pts) return;
    sel = i;
    if (say) { const p = pts[i]; announce(live, `${p.allowlisted && p.text ? p.text : 'Hidden caption'}. Rating ${num(p.mean_rating, 2)}, crowdedness tenth ${p.density_decile}.`); }
  }
  function pickFrom(lo: number, hi: number) {
    const c = readable.filter((i) => pts![i].density_decile >= lo && pts![i].density_decile <= hi);
    if (!c.length) return;
    let pick: number;
    do { pick = c[Math.floor(Math.random() * c.length)]; } while (c.length > 1 && pick === sel);
    select(pick, true);
  }
  function step(dir: number) {
    if (!readable.length) return;
    const at = readable.indexOf(sel);
    const nx = at < 0 ? (dir > 0 ? 0 : readable.length - 1) : (at + dir + readable.length) % readable.length;
    select(readable[nx], true);
  }
  function nearest(e: PointerEvent | MouseEvent) {
    if (!geo) return -1;
    const b = area.getBoundingClientRect(), px = e.clientX - b.left, py = e.clientY - b.top;
    let best = -1, bd = 24 * 24;
    for (let i = 0; i < pts!.length; i++) { const p = dotPos(i), d = (p.x - px) ** 2 + (p.y - py) ** 2; if (d < bd) { bd = d; best = i; } }
    return best;
  }
  function key(e: KeyboardEvent) {
    if (st > 1) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { e.preventDefault(); step(1); }
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { e.preventDefault(); step(-1); }
    else if (e.key === 'Home') { e.preventDefault(); select(readable[0], true); }
    else if (e.key === 'End') { e.preventDefault(); select(readable[readable.length - 1], true); }
    else if (e.key === 'Escape') { sel = -1; }
  }

  onMount(() => {
    mounted = true;
    const sc = host.closest<HTMLElement>('[data-sticky-scene]');
    if (host.getBoundingClientRect().top > innerHeight && story.s06 === 3) story.s06 = 0; // arriving from above: step 0
    setState(story.s06, false);
    sc?.setAttribute('data-cap', '');
    loadData<{ points: SimPt[] }>('similarity_636').then((d) => {
      const r = (() => { let s = 636; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })();
      jx = d.points.map(() => r());
      pts = d.points;
      mix = want === 1 ? 1 : 0;
      if (cap) fillCap();
      requestRefresh();
    }).catch(() => { loadFailed = true; });
    const off = sc ? scrollySteps(sc, (e) => { story.s06 = ORDER[e.index] ?? 3; }) : () => {};
    requestRefresh();
    return () => { off(); tw?.kill(); sc?.removeAttribute('data-cap'); };
  });
  $effect(() => {
    const s = story.s06;
    if (mounted && s !== want) setState(s, true);
  });
  $effect(() => { st; if (mounted && cap) fillCap(); });

  const ph = (b: boolean) => (b ? 'badge badge--ph' : 'badge');
  const selP = $derived(sel >= 0 && pts ? pts[sel] : null);
  const selXY = $derived(sel >= 0 && geo ? dotPos(sel) : null);
</script>

<div class="s06" bind:this={host}>
  <div class="seg js-only" role="group" aria-label="What the chart shows">
    {#each ORDER as s (s)}
      <button type="button" class="pill" aria-pressed={st === s} aria-disabled={s <= 1 && !pts} onclick={() => choose(s)}>{LABEL[s]}</button>
    {/each}
  </div>
  <p class="s06-cap" bind:this={cap}></p>
  <p class="s06-head">
    {#if st === 0}
      <b>The Reaper:</b> <span data-datum>{sample}</span> of <span data-datum>{num(poolCaptions)}</span> captions, similar wording sits close (the axes mean nothing).
      <span class="s06-ramp" aria-hidden="true">lonely<i></i>crowded</span> <span class={ph(true)}>post hoc</span>
    {:else if st === 1}
      <b>The Reaper, by crowdedness tenth.</b> Each star is one of the <span data-datum>{top.reduce((a, b) => a + b, 0)}</span> best captions. <span class={ph(true)}>post hoc, one drawing</span>
    {:else if st === 2}
      <b><span data-datum>{lanes[0].pools.length}</span> even contests:</b> how far each crowdedness tenth sits from its drawing’s average, word-overlap measure. <span class={ph(true)}>post hoc</span>
    {:else if measure === 'MiniLM'}
      <b>Meaning measure (MiniLM): official medians only.</b> <span class="badge">official</span>
    {:else}
      <b>Every pool, word-overlap measure.</b> <span class={ph(true)}>website recomputation, post hoc</span>
    {/if}
  </p>

  <div class="plot s06-plot" style:--y-gutter="44px">
    {#if st === 1}<Axis orient="y" ticks={rTicks} />{:else if st === 2}<Axis orient="y" ticks={zTicks} />{:else}<div class="plot__y"></div>{/if}
    <div class="plot__area s06-area" bind:this={area} bind:clientWidth={W} bind:clientHeight={H}
      role={mounted && st <= 1 ? 'group' : undefined} tabindex={mounted && st <= 1 ? 0 : undefined}
      aria-roledescription={mounted && st <= 1 ? 'caption map' : undefined}
      aria-label={mounted && st <= 1 ? 'Caption map of the Reaper drawing. Left and right arrow keys step through the readable captions, from lonely to crowded.' : undefined}
      onkeydown={key}
      onpointermove={(e) => { if (e.pointerType === 'mouse' && st <= 1) { const i = nearest(e); if (i >= 0 && i !== sel) select(i, false); } }}
      onclick={(e) => { if (st <= 1) { const i = nearest(e); if (i >= 0) select(i, false); } }}>
      <svg class="plot__svg" role="img" aria-label={label()} focusable="false">
        <!-- state 1: decile bars under the dots -->
        <g class="s06-layer" class:is-on={st === 1} aria-hidden="true">
          {#each rTicks as t (t.v)}<line class="gridline" x1="0" x2="100%" y1="{t.pos}%" y2="{t.pos}%" />{/each}
          {#each dec as v, i (i)}<rect class="s06-dbar q{q(i + 1)}" x="{i * 10 + 0.8}%" width="8.4%" y="{yr(v)}%" height="{100 - yr(v)}%" />{/each}
          <line class="baseline" x1="0" x2="100%" y1="100%" y2="100%" />
        </g>
        <!-- state 2: the even-contest curve (post hoc: dotted outline) -->
        <g class="s06-layer" class:is-on={st === 2} aria-hidden="true">
          {#each zTicks as t (t.v)}{#if t.v}<line class="gridline" x1="0" x2="100%" y1="{t.pos}%" y2="{t.pos}%" />{/if}{/each}
          {#each curve as v, i (i)}<rect class="s06-cbar ph-stroke" x="{i * 10 + 1.2}%" width="7.6%" y="{Math.min(yz(v), yz(0))}%" height="{Math.max(0.3, Math.abs(yz(v) - yz(0)))}%" />{/each}
          <line class="s06-axis" x1="0" x2="100%" y1="{yz(0)}%" y2="{yz(0)}%" />
        </g>
        <!-- state 3: per-pool swarm (word overlap) or official MiniLM medians -->
        <g class="s06-layer" class:is-on={st === 3} aria-hidden="true">
          {#each sTicks as t (t.v)}<line class={t.v ? 'gridline' : 's06-nolink'} y1="0" y2="100%" x1="{t.pos}%" x2="{t.pos}%" />{/each}
          <line class="baseline" x1="0" x2="100%" y1="100%" y2="100%" />
          <g class="s06-sub" class:is-on={measure === 'TF-IDF'}>
            {#each swarm as ln (ln.key)}
              {#each ln.dots as d (d.pool)}<circle class="s06-sw s06-sw--{ln.key}" cx="{d.x}%" cy="{LANE_Y[ln.key]}%" r={R0 * RF[ln.key]} style:transform="translateY({d.dy}px)" />{/each}
              {#each ln.dots as d (d.pool)}{#if d.pool === 636}<circle class="reaper-ring" cx="{d.x}%" cy="{LANE_Y[ln.key]}%" r="7" style:transform="translateY({d.dy}px)" />{/if}{/each}
              {#if ln.n > 1}{@const h = Math.min(LANE_MAX[ln.key], H * 0.14) + 6}<rect class="s06-med" x="{sx(ln.median)}%" y="{LANE_Y[ln.key]}%" width="2" height={2 * h} style:transform="translate(-1px, -{h}px)" />{/if}
            {/each}
          </g>
          <g class="s06-sub" class:is-on={measure === 'MiniLM'}>
            {#each lanes as ln (ln.key)}<rect class="s06-medm" x="{sx(mlVal(ln.key))}%" y="{LANE_Y[ln.key]}%" width="3" height="20" style:transform="translate(-1.5px, -10px)" />{/each}
          </g>
        </g>
        <!-- states 0 and 1: the 600 captions -->
        {#if geo && pts}
          <g class="s06-layer" class:is-on={st <= 1} aria-hidden="true">
            {#each pts as p, i (i)}{#if !(p.allowlisted && p.text)}{@const xy = dotPos(i)}<circle class="s06-dot q{q(p.density_decile)}" cx={xy.x} cy={xy.y} r={rDot} />{/if}{/each}
            {#each pts as p, i (i)}{#if p.allowlisted && p.text}{@const xy = dotPos(i)}<circle class="s06-dot is-txt q{q(p.density_decile)}" cx={xy.x} cy={xy.y} r={rDot} />{/if}{/each}
            {#if selXY && st <= 1}<circle class="s06-sel" cx={selXY.x} cy={selXY.y} r="7.5" />{/if}
          </g>
          <g class="s06-layer" class:is-on={st === 1} aria-hidden="true">
            {#each dec as v, i (i)}<line class="s06-mean" x1="{i * 10 + 0.8}%" x2="{i * 10 + 9.2}%" y1="{yr(v)}%" y2="{yr(v)}%" />{/each}
            {#each stars as s (s.i * 10 + s.k)}
              <path class="s06-star" transform="translate({(s.i + 0.5) * (W / 10) + (s.k - (s.n - 1) / 2) * 12}, {(yr(1.7) / 100) * H - 18})" d="M0 -6 L1.6 -2.2 L5.7 -1.9 L2.6 0.8 L3.5 4.9 L0 2.7 L-3.5 4.9 L-2.6 0.8 L-5.7 -1.9 L-1.6 -2.2 Z" />
            {/each}
          </g>
        {/if}
      </svg>
      <div class="plot__layer" aria-hidden="true">
        {#if st === 1}
          {#each top as nTop, i (i)}{#if !nTop}<span class="dl dl--muted s06-none" style:left="{i * 10 + 5}%" style:top="{yr(1.7)}%">none</span>{/if}{/each}
          <span class="dl s06-endlab" style:left="5%" style:top="{yr(dec[0])}%"><span data-datum>{num(dec[0], 2)}</span></span>
          <span class="dl s06-endlab" style:left="95%" style:top="{yr(dec[9])}%"><span data-datum>{num(dec[9], 2)}</span></span>
        {:else if st === 2}
          <span class="dl s06-endlab is-below" style:left="5%" style:top="{yz(curve[0])}%"><span data-datum>{num(curve[0], 2, { sign: true })}</span> SD</span>
          <span class="dl s06-endlab" style:left="95%" style:top="{yz(curve[9])}%"><span data-datum>{num(curve[9], 2, { sign: true })}</span> SD</span>
          <span class="dl dl--muted s06-avg" style:top="{yz(0)}%">drawing’s average</span>
        {:else if st === 3}
          <span class="dl dl--muted" style:left="{sx(0)}%" style:top="100%" style:transform="translate(4px, calc(-100% - 4px))">no link</span>
          {#each swarm as ln (ln.key)}
            <span class="dl s06-lane" style:top="calc({LANE_Y[ln.key]}% - {Math.min(LANE_MAX[ln.key], H * 0.14) + 10}px)"><span class="s06-wide">{#if ln.key === 'random540'}contest <span data-datum>{ln.dots[0]?.pool}</span> (random allocation, a separate replication case){:else}<span data-datum>{ln.n}</span> {ln.key === 'uniform22' ? 'even' : 'uneven'} contests{/if}</span><span class="s06-narrow">{#if ln.key === 'random540'}contest <span data-datum>{ln.dots[0]?.pool}</span> (separate case){:else}<span data-datum>{ln.n}</span> {ln.key === 'uniform22' ? 'even' : 'uneven'} contests{/if}</span></span>
            {#if measure === 'TF-IDF'}
              {#if ln.n > 1}<span class="dl s06-medlab" style:left="{sx(ln.median)}%" style:top="calc({LANE_Y[ln.key]}% - {Math.min(LANE_MAX[ln.key], H * 0.14) + 2}px)">median <span data-datum>{num(ln.median, 2)}</span></span>{/if}
              {#each ln.dots as d (d.pool)}{#if d.pool === 636}<span class="dl s06-reaper" style:left="{d.x}%" style:top="calc({LANE_Y[ln.key]}% + {d.dy}px)">Reaper</span>{/if}{/each}
            {:else}
              <span class="dl s06-medlab is-ml" class:is-left={sx(mlVal(ln.key)) > 70} style:left="{sx(mlVal(ln.key))}%" style:top="{LANE_Y[ln.key]}%">median <span data-datum>{num(mlVal(ln.key), 2)}</span></span>
            {/if}
          {/each}
        {/if}
      </div>
    </div>
    {#if st === 1 || st === 2}<Axis orient="x" ticks={decTicks} />{:else if st === 3}<Axis orient="x" ticks={sTicks} />{:else}<div class="plot__x"></div>{/if}
  </div>
  <p class="s06-xcap" aria-hidden="true">
    {#if st === 1 || st === 2}<span>← lonely</span><span>tenth</span><span>crowded →</span>
    {:else if st === 3}<span><span class="s06-wide">{measure === 'MiniLM' ? 'official median per group, after length and predictability controls' : 'correlation between crowdedness and rating, one dot per pool'}</span><span class="s06-narrow">{measure === 'MiniLM' ? 'official median per group, after controls' : 'correlation per pool (one dot each)'}</span></span>{/if}
  </p>

  <!-- sub-controls: one row, per state (v1) -->
  <div class="js-only s06-subbox">
  {#if st <= 1}
    <div class="controls s06-subrow">
      <button class="btn btn--ghost" type="button" onclick={() => pickFrom(1, 2)}>Show a lonely caption</button>
      <button class="btn btn--ghost" type="button" onclick={() => pickFrom(9, 10)}>Show a crowded caption</button>
      <span class="s06-pn">
        <button class="btn btn--ghost" type="button" aria-label="Previous readable caption, towards lonely" onclick={() => step(-1)}><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3 L5 8 L10 13" fill="none" stroke="currentColor" stroke-width="1.5" /></svg></button>
        <button class="btn btn--ghost" type="button" aria-label="Next readable caption, towards crowded" onclick={() => step(1)}><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3 L11 8 L6 13" fill="none" stroke="currentColor" stroke-width="1.5" /></svg></button>
      </span>
    </div>
  {:else if st === 3}
    <div class="controls s06-subrow">
      <span class="s06-sublab" id="s06-m-lab">Measure</span>
      <span class="seg" role="group" aria-labelledby="s06-m-lab">
        <button type="button" class="pill" aria-pressed={measure === 'TF-IDF'} onclick={() => { measure = 'TF-IDF'; queueMicrotask(() => announce(live, label())); }}>Word overlap</button>
        <button type="button" class="pill" aria-pressed={measure === 'MiniLM'} onclick={() => { measure = 'MiniLM'; queueMicrotask(() => announce(live, label())); }}>Meaning</button>
      </span>
      {#if measure === 'MiniLM'}
        <span class="s06-sublab" id="s06-k-lab">Neighbours</span>
        <span class="seg" role="group" aria-labelledby="s06-k-lab">
          {#each KS as kk (kk)}<button type="button" class="pill" aria-pressed={kSel === kk} aria-label="{kk} nearest neighbours" data-datum onclick={() => { kSel = kk; queueMicrotask(() => announce(live, label())); }}>{kk}</button>{/each}
        </span>
      {/if}
    </div>
  {/if}
  </div>

  <!-- readout (v1 setRead) -->
  <div class="s06-read">
    {#if st <= 1}
      {#if !selP}
        <p class="s06-twin">Hover or tap a dot, or use the buttons. Outlined dots are the <span data-datum>{readable.length}</span> hand-checked captions whose text we show; the others stay hidden.</p>
        {#if st === 1}<p class="s06-twin">Dots: the same <span data-datum>{sample}</span> captions, now by tenth and rating. Bars: the mean rating of all <span data-datum>{num(poolCaptions)}</span> captions in each tenth.</p>{/if}
      {:else}
        {#if selP.allowlisted && selP.text}<q class="cq cq--md">{selP.text}</q>{:else}<p class="s06-hidden">Caption text not shown: only hand-checked captions are displayed.</p>{/if}
        <p class="s06-twin">Rating <span data-datum>{num(selP.mean_rating, 2)}</span> (<span data-datum>{num(selP.z, 2, { sign: true })}</span> SD), <span data-datum>{selP.votes}</span> votes, crowdedness tenth <span data-datum>{selP.density_decile}</span> of <span data-datum>{dec.length}</span>.</p>
        {#if selP.allowlisted && selP.nearest_caption}<p class="s06-twin">Nearest neighbour in the pool: <q class="cq cq--sm">{selP.nearest_caption}</q></p>{/if}
      {/if}
    {:else if st === 2}
      <p class="s06-twin">Each bar averages the <span data-datum>{lanes[0].pools.length}</span> even contests. Dotted outline: post hoc. The main meaning-based measure (MiniLM) gives the gap in the text; its per-tenth values are not on this page.</p>
    {:else if measure === 'MiniLM'}
      <p>The <span data-datum>{kSel}</span> nearest neighbours, after length and predictability controls (official): even <span data-datum>{num(mlVal('uniform22'), 2)}</span>, uneven <span data-datum>{num(mlVal('uneven359'), 2)}</span>, contest <span data-datum>{swarm[2].dots[0]?.pool}</span> <span data-datum>{num(mlVal('random540'), 2)}</span>. Try <span data-datum>{KS.join(', ').replace(/, (?=[^,]*$)/, ' or ')}</span> neighbours.</p>
      <p class="s06-twin">Per-pool MiniLM values were not available to us, so this view shows the official group medians only, never mixed with the word-overlap dots.</p>
    {:else}
      <p class="s06-twin">Dots: our website recomputation of the word-overlap correlation per pool, with the <span data-nolint>10</span> nearest neighbours and no controls; its medians reproduce the official ones. The Reaper is ringed. The text quotes the main meaning measure (MiniLM): switch to Meaning to see its medians.</p>
    {/if}
  </div>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .s06 { display: grid; gap: 0.7rem; min-width: 0; }
  .s06 > .seg .pill { padding: 0 0.85em; font-size: 0.9375rem; }
  .s06-cap { display: none; font-size: var(--fs-body); line-height: 1.5; border-left: 3px solid var(--axis); padding: 0.1rem 0 0.1rem 0.8rem; max-width: var(--measure); }
  .s06-head { font-size: var(--fs-small); line-height: 1.5; color: var(--ink-2); }
  .s06-head b { color: var(--ink); font-weight: 600; }
  .s06-head .badge { margin-left: 0.2rem; }
  .s06-ramp { display: inline-flex; align-items: center; gap: 0.35rem; margin-left: 0.4rem; color: var(--ink-2); white-space: nowrap; }
  .s06-ramp i { display: inline-block; width: 64px; height: 10px; border-radius: 3px;
    background: linear-gradient(90deg, var(--tfidf-q1), var(--tfidf-q2), var(--tfidf-q3), var(--tfidf-q4), var(--tfidf-q5)); }
  .s06-plot { --plot-h: var(--plot-h-main); }
  @media (min-width: 1024px) { .s06-plot { --plot-h: clamp(320px, calc(100svh - var(--nav-offset) - 25rem), var(--plot-h-main)); } }
  .s06-area { touch-action: pan-y; }
  .s06-area:focus-visible { outline: var(--ring-w) solid var(--link); outline-offset: 4px; border-radius: 4px; }
  .s06-layer { opacity: 0; visibility: hidden; transition: opacity 0.45s, visibility 0s 0.45s; }
  .s06-layer.is-on { opacity: 1; visibility: visible; transition: opacity 0.45s, visibility 0s; }
  .s06-sub { opacity: 0; transition: opacity 0.45s; }
  .s06-sub.is-on { opacity: 1; }

  .q1 { --q: var(--tfidf-q1); --qs: var(--tfidf-q2); } .q2 { --q: var(--tfidf-q2); --qs: var(--tfidf-q3); }
  .q3 { --q: var(--tfidf-q3); --qs: var(--tfidf-q4); } .q4 { --q: var(--tfidf-q4); --qs: var(--tfidf-q5); }
  .q5 { --q: var(--tfidf-q5); --qs: var(--tfidf-q5); }
  .s06-dot { fill: var(--q); stroke: var(--qs); stroke-width: 0.8; }
  .s06-dot.is-txt { stroke: var(--ink); stroke-width: 1.3; }
  .s06-sel { fill: none; stroke: var(--c-mark); stroke-width: 2; }
  .s06-dbar { fill: var(--q); fill-opacity: 0.45; }
  .s06-mean { stroke: var(--ink); stroke-width: 2.5; }
  .s06-star { fill: var(--c-mark); stroke: var(--surface); stroke-width: 2; paint-order: stroke; }
  .s06-cbar { fill: var(--c-tfidf); stroke: var(--ink); stroke-width: 1.5; }
  .s06-axis { stroke: var(--axis); stroke-width: 1.5; }
  .s06-nolink { stroke: var(--ink-2); stroke-width: 1; }
  .s06-sw { stroke-width: 1; }
  .s06-sw--uniform22 { fill: var(--c-tfidf); stroke: var(--surface); }
  .s06-sw--uneven359 { fill: var(--surface); stroke: var(--c-tfidf); }
  .s06-sw--random540 { fill: var(--surface); stroke: var(--c-tfidf); stroke-width: 1.5; }
  .s06-med { fill: var(--ink); }
  .s06-medm { fill: var(--c-minilm); transition: x 0.45s; }

  .s06-none { transform: translate(-50%, -1.9rem); }
  .s06-endlab { transform: translate(-50%, calc(-100% - 6px)); font-weight: 600; }
  .s06-endlab.is-below { transform: translate(-50%, 6px); }
  .s06-avg { right: 0; transform: translateY(6px); }
  .s06-lane { left: 0; transform: translateY(-100%); font-weight: 600; }
  .s06-medlab { transform: translate(6px, -100%); }
  .s06-medlab.is-ml { transform: translate(8px, -50%); }
  .s06-medlab.is-ml.is-left { transform: translate(calc(-100% - 8px), -50%); }
  .s06-reaper { transform: translate(calc(-100% - 10px), -1.3rem); font-weight: 600; }

  .s06-xcap { display: flex; justify-content: space-between; gap: 1rem; margin-left: 44px; font-size: var(--fs-chart); color: var(--ink-2); min-height: 1.3em; }
  .s06-subrow { gap: 0.5rem 0.75rem; }
  /* I3 G3 I-1: every state has the same stage height (no layout shift while the stage is sticky) */
  @media (min-width: 1024px) {
    .s06-subbox { min-height: var(--target); }
    .s06-head { min-height: 3.4rem; }
    .s06-read { min-height: 8.75rem; align-content: start; }
  }
  .s06-pn { display: inline-flex; gap: 0.5rem; }
  .s06-sublab { font-size: var(--fs-small); font-weight: 600; color: var(--ink-2); }
  .s06-read { display: grid; gap: 0.35rem; min-height: 6.5rem; max-width: var(--measure); font-size: 0.9375rem; }
  .s06-twin { font-size: var(--fs-small); color: var(--ink-2); }
  .s06-hidden { font-size: var(--fs-small); color: var(--ink); font-style: normal; }
  .s06-narrow { display: none; }
  @media (max-width: 600px) {
    .s06-wide { display: none; }
    .s06-narrow { display: inline; }
    .s06 > .seg { display: flex; }
    .s06 > .seg .pill { flex: 1 1 45%; padding: 0 0.6em; font-size: 0.9375rem; }
  }
  @media (max-width: 1023.98px), (prefers-reduced-motion: reduce) {
    :global([data-cap]) .s06-cap { display: block; }
  }
</style>
