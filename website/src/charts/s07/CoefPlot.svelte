<script lang="ts">
  // s07 coefficient plot + R² takeaway line (owner B4). v1 s07.js:395-495, X3 §1.2 C. One shared x axis fixed at
  // [-0.06, 0.06] (v1), 17 rows; Holm-passing dots solid ink, the rest hollow context rings;
  // whiskers ink-2. No post-hoc badge (D18). Cohort pills = v1's toggle; marks tween 0.45 s (reduce: instant).
  // Desktop sticky scene (S07PolishWording .s07-coef-scene, variant 'full' only): the scroll picks the cohort,
  // even exposure in the first half of the scene and uneven exposure in the second; a pill click holds until the
  // reader crosses the halfway line again. compact / reduce / no JS: the pills alone drive the state.
  // All capitals carries a "very rare" note: its interval is narrow but it rests on a handful of captions.
  // All text is HTML (X1 §5.1).
  import { onMount } from 'svelte';
  import { Tween, prefersReducedMotion } from 'svelte/motion';
  import { cubicInOut } from 'svelte/easing';
  import { ScrollTrigger } from 'gsap/ScrollTrigger';
  import { scene, requestRefresh } from '../../motion';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import FactSpan from '../FactSpan.svelte';

  type F = { id: string; display: string };
  type Row = { cohort: 'original' | 'extension'; feature: string; label: string; est: number; lo: number; hi: number; holm: boolean };
  let { rows, order, keyFacts, r2Facts, nFeatures }: {
    rows: Row[]; order: string[];
    keyFacts: Record<string, F>; r2Facts: { original: F; extension: F }; nFeatures: F;
  } = $props();

  type Co = 'original' | 'extension';
  let co: Co = $state('original');
  let ready = $state(false);
  let active = $state(-1);           // row with the tooltip (hover or focus)
  let focusIdx = $state(0);          // roving tab stop
  let live: HTMLElement | undefined = $state();
  let root: HTMLElement | undefined = $state();
  const DOM: [number, number] = [-0.06, 0.06];
  const X = (v: number) => Math.round(((Math.max(DOM[0], Math.min(DOM[1], v)) - DOM[0]) / (DOM[1] - DOM[0])) * 10000) / 100;
  const TICKS = [-0.06, -0.04, -0.02, 0, 0.02, 0.04, 0.06].map((t, i) => ({
    t, pos: X(t), minor: i % 2 === 0 && t !== 0, label: Math.abs(t) < 1e-9 ? '0' : num(t, 2, { sign: true }),
  }));
  const byKey = new Map(rows.map((r) => [r.cohort + ':' + r.feature, r]));
  const rowsOf = (c: Co) => order.map((f) => byKey.get(c + ':' + f)!).filter(Boolean);
  const cur = $derived(rowsOf(co));
  const flat = (c: Co) => rowsOf(c).flatMap((r) => [X(r.est), X(r.lo), X(r.hi)]);
  const tw = new Tween(flat('original'), { duration: 450, easing: cubicInOut });
  $effect(() => { tw.set(flat(co), { duration: prefersReducedMotion.current ? 0 : 450 }); });

  const nSig = $derived(cur.filter((r) => r.holm).length);
  const aria = $derived('Dot and whisker plot of ' + order.length + ' wording coefficients, ' +
    (co === 'original' ? 'even' : 'uneven') + ' contests. ' + nSig + ' are clear after the Holm correction. ' +
    'Caption surprise and exclamation marks sit below zero; every coefficient is within a few hundredths of an SD. Table below.');
  const RARE = new Set(['all_caps']);
  const valueText = (r: Row) => num(r.est, 3, { sign: true }) + ' SD';
  const tipText = (r: Row) => r.label + ': ' + valueText(r) + ', likely range ' + num(r.lo, 3, { sign: true }) + ' to ' +
    num(r.hi, 3, { sign: true }) + '; ' + (r.holm ? 'clear' : 'not clear') + ' after the Holm correction';

  function setCo(c: Co, say = true) {
    if (c === co) return;
    co = c;
    if (say) announce(live, (c === 'original' ? 'Even contests' : 'Uneven contests') + '. ' + aria);
  }
  let list: HTMLElement | undefined = $state();
  function onKey(e: KeyboardEvent, i: number) {
    const n = cur.length;
    let j = i;
    if (e.key === 'ArrowDown') j = Math.min(n - 1, i + 1);
    else if (e.key === 'ArrowUp') j = Math.max(0, i - 1);
    else if (e.key === 'Home') j = 0;
    else if (e.key === 'End') j = n - 1;
    else if (e.key === 'Escape') { active = -1; return; }
    else return;
    e.preventDefault();
    focusIdx = j;
    list?.querySelectorAll<HTMLElement>('.row')[j]?.focus();
  }
  onMount(() => {
    ready = true;
    const sc = root?.closest<HTMLElement>('[data-sticky-scene]');
    const off = sc ? scene(sc, (v) => {
      if (v !== 'full' || document.documentElement.dataset.frame === 'autosized') return;
      let last: Co | null = null;                 // the cohort the scroll last decided
      const sync = (p: number) => {
        const want: Co = p >= 0.5 ? 'extension' : 'original';
        if (want === last) return;                // a pill click holds until the halfway line is crossed again
        last = want;
        setCo(want, false);                       // scroll-driven: silent (announce.ts: never for scroll steps); pills announce
      };
      const st = ScrollTrigger.create({
        trigger: sc, start: 'top top', end: 'bottom bottom',
        onUpdate: (self) => sync(self.progress),
        onRefresh: (self) => sync(self.progress),
      });
      return () => st.kill();
    }) : () => {};
    requestRefresh();
    return off;
  });
</script>

<div class="coef" bind:this={root}>
  <div class="coef__controls">
    <div class="seg" role="group" aria-label="Choose contests">
      <button type="button" class="pill" aria-pressed={co === 'original'} onclick={() => setCo('original')}>Even contests</button>
      <button type="button" class="pill" aria-pressed={co === 'extension'} onclick={() => setCo('extension')}>Uneven contests</button>
    </div>
    <ul class="key coef__key" aria-hidden="true">
      <li><span class="coef__sw-pair"><span class="sw sw--line coef__sw-sig"></span><span class="sw sw--dot coef__sw-sig"></span></span>clear after correcting for testing many features (Holm)</li>
      <li><span class="sw sw--hollow coef__sw-ns"></span>not clear</li>
      <li><span class="sw sw--line coef__sw-line"></span>line: likely range</li>
    </ul>
  </div>

  <div class="coef__plot">
    <span class="sr-only" id="s07-coef-desc" data-datum>{aria}</span>
    <div class="coef__axis coef__xt" aria-hidden="true">
      <span></span>
      <p class="ax-x"><span class="coef__dir">← rated lower</span><span>Change in rating <small>(SD)</small></span><span class="coef__dir">rated higher →</span></p>
      <span></span>
    </div>
    <div class="coef__axis" aria-hidden="true">
      <span></span>
      <span class="coef__ticks">
        {#each TICKS as k (k.t)}<span class="tick" class:tick--minor={k.minor} style:left="{k.pos}%" data-datum>{k.label}</span>{/each}
      </span>
      <span></span>
    </div>
    <ol class="coef__rows" bind:this={list} aria-labelledby="s07-coef-desc">
      {#each cur as r, i (r.feature)}
        {@const v = tw.current}
        <li class="row" class:is-sig={r.holm} class:is-active={active === i}
          tabindex={ready ? (i === focusIdx ? 0 : -1) : undefined} aria-label={ready ? tipText(r) : undefined}
          onpointerenter={() => (active = i)} onpointerleave={() => (active = -1)}
          onfocus={() => { active = i; focusIdx = i; }} onblur={() => (active = -1)} onkeydown={(e) => onKey(e, i)}>
          <span class="row__lab">{r.label}{#if RARE.has(r.feature)}<span class="row__rare">very rare</span>{/if}</span>
          <span class="row__track">
            <svg class="row__svg" aria-hidden="true" focusable="false">
              {#each TICKS as k (k.t)}<line class={k.t === 0 ? 'zero' : 'gridline'} x1="{k.pos}%" x2="{k.pos}%" y1="0" y2="100%" />{/each}
              <line class="whisker coef__wh" class:coef__wh--sig={r.holm} x1="{v[i * 3 + 1]}%" x2="{v[i * 3 + 2]}%" y1="50%" y2="50%" />
              <circle class="dot" class:fill-ink={r.holm} class:dot--hollow={!r.holm} class:coef__ns={!r.holm} cx="{v[i * 3]}%" cy="50%" r="5.5" />
              {#if active === i}<circle class="focus-ring" cx="{v[i * 3]}%" cy="50%" r="10" />{/if}
            </svg>
            {#if active === i}
              <span class="tip coef__tip" style:left="{v[i * 3]}%" class:flip={v[i * 3] > 60}>
                <span class="tip__value" data-datum>{valueText(r)}</span>
                <span class="tip__label" data-datum>likely range {num(r.lo, 3, { sign: true })} to {num(r.hi, 3, { sign: true })}</span>
                <span class="tip__label">{r.holm ? 'clear' : 'not clear'} after the Holm correction</span>
              </span>
            {/if}
          </span>
          <span class="row__val">
            {#if r.holm}
              {#if co === 'original' && keyFacts[r.feature]}<FactSpan f={keyFacts[r.feature]} />{:else}<span data-datum>{valueText(r)}</span>{/if}
            {/if}
          </span>
        </li>
      {/each}
    </ol>
  </div>
  <p class="fig__caption">Each row is one wording feature: how a caption’s rating changes, compared with other wordings of the same joke, when it has a bit more of that feature (one within-family SD).</p>
  <p class="coef__takeaway"><strong>All <FactSpan f={nFeatures} /> features together explain only <FactSpan f={r2Facts.original} /> of the gap between versions of a joke</strong> (<FactSpan f={r2Facts.extension} /> in the uneven contests); the rest is the joke's execution, taste and vote noise.</p>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .coef__xt { margin-bottom: 0.2rem; }
  .coef__xt .ax-x { margin: 0; display: flex; justify-content: space-between; align-items: baseline; gap: 0.5rem; }
  .coef__dir { font-weight: 400; color: var(--ink-2); white-space: nowrap; }
  .coef { display: grid; gap: 1.25rem; }
  .coef__controls { display: flex; flex-wrap: wrap; gap: 0.75rem 1.5rem; align-items: center; }
  .coef__sw-sig { color: var(--ink); }
  .coef__sw-pair { display: inline-flex; align-items: center; }
  .coef__sw-pair .sw--dot { margin-left: -13px; }
  .coef__sw-ns { color: var(--ink-2); }
  .coef__sw-line { color: var(--ink-2); }

  .coef__plot { container-type: inline-size; position: relative; }
  .coef__axis, .row { display: grid; grid-template-columns: minmax(9rem, 13rem) minmax(0, 1fr) 6.5rem; gap: 0 1rem; align-items: center; }
  .coef__ticks { position: relative; height: 1.5rem; }
  .coef__ticks .tick { top: 0.2rem; transform: translateX(-50%); }
  .coef__rows { list-style: none; margin: 0; padding: 0; }
  .row { min-height: 44px; border-radius: 8px; outline-offset: 0; }
  .row:focus-visible { outline: var(--ring-w) solid var(--link); }
  .row__lab { font-size: var(--fs-chart); color: var(--ink); text-align: right; padding-left: 0.5rem; display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 0 0.5rem; }
  .row__rare { margin-left: 0.4em; font-size: var(--fs-small); font-weight: 400; color: var(--ink-2); }
  .row__track { position: relative; height: 44px; }
  .row__svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
  .coef__wh { stroke: var(--ink-2); }
  .coef__wh--sig { stroke: var(--ink); }
  .coef__ns { stroke: var(--ink-2); stroke-width: 1.5; }
  .row__val { font-size: var(--fs-chart); font-weight: 600; color: var(--ink); white-space: nowrap; }
  .coef__tip { top: 50%; transform: translate(14px, -50%); display: grid; min-width: 12rem; }
  .coef__tip.flip { transform: translate(calc(-100% - 14px), -50%); }
  .coef__tip :global(.tip__value) { font-size: 0.9375rem; font-weight: 650; }
  .coef__tip :global(.tip__label) { color: var(--ink-2); }

  @container (max-width: 560px) {
    .coef__axis { grid-template-columns: minmax(0, 1fr); }
    .coef__axis > span:not(.coef__ticks) { display: none; }
    .tick--minor { display: none; }
    .row { grid-template-columns: minmax(0, 1fr) auto; grid-template-areas: 'lab val' 'track track'; padding-top: 0.35rem; }
    .row__lab { grid-area: lab; text-align: left; justify-content: flex-start; padding-left: 0.25rem; }
    .row__val { grid-area: val; padding-right: 0.25rem; }
    .row__track { grid-area: track; height: 26px; }
  }

  .coef__takeaway { max-width: var(--measure); margin-top: 0.25rem; padding-top: 0.75rem; border-top: var(--hairline) solid var(--grid);
                    font-size: 1.0625rem; line-height: 1.5; font-weight: 400; color: var(--ink); text-wrap: pretty; }
  .coef__takeaway strong { font-weight: 600; }

  /* Desktop sticky stage (the same gate as the sticky contract, global.css §6: >= 1024 px, motion allowed, JS, not an
     autosized frame). The whole figure must fit the stage (100svh - nav), so the 17 rows share what the fixed parts
     leave. Fixed parts measured with the real fonts: title 24 + figure gap 14 + pills 54 + axis title 20 + ticks 24 +
     caption 41 (2 lines) + takeaway 68 (2 lines + rule) + three 12px gaps = ~282px (17.6rem); 20rem leaves ~2.4rem
     of air for the centred stage. Floor 26px (1280x800 lands on it: 17 x 26 + 282 = 724 <= 744). Applied by CSS,
     not by [data-motion], so the stage fits before the island hydrates too. */
  @media (min-width: 1024px) and (prefers-reduced-motion: no-preference) {
    :global(html.js:not([data-frame='autosized']) .s07-coef-scene) .coef {
      --coef-row: clamp(26px, calc((100svh - var(--nav-offset, 0px) - 20rem) / 17), 44px);
      gap: 0.75rem;
    }
    :global(html.js:not([data-frame='autosized']) .s07-coef-scene) .row { min-height: var(--coef-row); }
    :global(html.js:not([data-frame='autosized']) .s07-coef-scene) .row__track { height: var(--coef-row); }
  }
</style>
