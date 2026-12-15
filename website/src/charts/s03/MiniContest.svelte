<script lang="ts">
  // s03 mini contest on 636 (X2 card s03, v1 s03.js). Owner B2. Vote blind on three captions, reveal the
  // crowd's counts, tick the mean and z with your extra vote (v1's 600 ms number tick, restored by D24),
  // and place each caption on the drawing's z ladder.
  //  - SSR / no-JS = v1's "skip" end state: crowd lines visible, all three marks on the ladder, static note.
  //  - After hydration (onMount, never CSS): crowd lines hidden until voted, the ladder starts with ghost rungs.
  //  - One polite live region (R5 G3). All labels are HTML (X1 §5.1); numbers are data-datum leaves.
  import { onMount } from 'svelte';
  import { Tween, prefersReducedMotion } from 'svelte/motion';
  import { cubicOut } from 'svelte/easing';
  import CaptionQuote from '../CaptionQuote.svelte';
  import VoteBar from '../VoteBar.svelte';
  import FactSpan from '../FactSpan.svelte';
  import { announce } from '../../utils/announce';
  import { num } from '../../utils/format';

  type Ex = { tag: 'A' | 'B' | 'C'; caption: string; nf: number; sf: number; f: number; votes: number; z: number; mean: number; crowd: string };
  interface Props {
    examples: Ex[];                         // ballot order (v1 data-ex 1, 2, 0)
    spread: number;                         // ex[0].mean - ex[2].mean (top minus bottom caption), v1 renderNote
    sd: number;
    mean: number;
    hist: { edges: number[]; counts: number[] };
    nCaptions: number;
    f: { a2_c636_captions: { id: string; display: string } };
  }
  let { examples, spread, sd, mean, hist, nCaptions, f }: Props = $props();

  const WORD = { 1: 'not funny', 2: 'somewhat funny', 3: 'funny' } as const;
  type V = 1 | 2 | 3;
  const VOTES: V[] = [1, 2, 3];
  let mounted = $state(false);
  let votes: Record<string, V | undefined> = $state({});
  let shown: Record<string, boolean> = $state({});
  let skipped = $state(false);
  let lastDrawn = $state('');
  let live: HTMLElement | undefined = $state();
  let ladderTitle: HTMLElement | undefined = $state();
  onMount(() => { mounted = true; });

  const isShown = (t: string) => !mounted || shown[t];
  const exact = (e: Ex) => (e.nf + 2 * e.sf + 3 * e.f) / e.votes;
  function after(e: Ex, v: number) {
    const m0 = exact(e), m1 = (m0 * e.votes + v) / (e.votes + 1);
    return { m0, m1, z1: e.z + (m1 - m0) / sd };
  }
  const opts = () => ({ duration: prefersReducedMotion.current ? 0 : 600, easing: cubicOut });
  const ticks = Object.fromEntries(examples.map((e) => [e.tag, { m: new Tween(exact(e), opts()), z: new Tween(e.z, opts()) }]));

  function vote(e: Ex, v: V) {
    votes[e.tag] = v;
    shown[e.tag] = true;
    lastDrawn = e.tag;
    const a = after(e, v);
    ticks[e.tag].m.set(a.m1, opts());
    ticks[e.tag].z.set(a.z1, opts());
    announce(live, `Your ‘${WORD[v]}’ moved the mean of caption ${e.tag} from ${num(a.m0, 3)} to ${num(a.m1, 3)}. The crowd: ${e.nf} not funny, ${e.sf} somewhat funny, ${e.f} funny.`);
  }
  function skip() {
    examples.forEach((e) => (shown[e.tag] = true));
    skipped = true;
    lastDrawn = '';
    announce(live, 'All three captions are on the ladder.');
    ladderTitle?.focus({ preventScroll: false });
  }

  /** back to the blank ballot */
  function reset() {
    votes = {}; shown = {}; skipped = false; lastDrawn = '';
    examples.forEach((e) => { ticks[e.tag].m.set(exact(e), { duration: 0 }); ticks[e.tag].z.set(e.z, { duration: 0 }); });
    announce(live, 'Ballot cleared. Vote again.');
  }

  // ---- ladder geometry (percent of a 420px-tall area) ----
  const ZMIN = -3.6, ZMAX = 4.8;
  const y = (z: number) => Math.round((4 + ((ZMAX - z) / (ZMAX - ZMIN)) * 92) * 100) / 100;
  const maxC = Math.max(...hist.counts);
  const dist = hist.counts.map((c, i) => {
    const z0 = (hist.edges[i] - mean) / sd, z1 = (hist.edges[i + 1] - mean) / sd;
    return { c, top: y(z1), h: Math.max(0.3, y(z0) - y(z1) - 0.25), w: (c / maxC) * 100 };
  }).filter((d) => d.c > 0);
  const zTicks = [-3, -2, -1, 0, 1, 2, 3, 4];
  const rungs: number[] = [];
  for (let r = Math.ceil(ZMIN * 2) / 2; r <= ZMAX; r += 0.5) rungs.push(r);

  // ---- note (v1 renderNote) ----
  const note = $derived.by(() => {
    if (!mounted) return null; // SSR: the static v1 sentence
    const tags = examples.map((e) => e.tag);
    const nShown = tags.filter((t) => shown[t]).length;
    const voted = tags.filter((t) => votes[t]);
    if (!nShown) return 'Three rungs are taken. Vote to find out which caption stands where.';
    const parts: string[] = [];
    if (voted.length) {
      const biggest = Math.max(...examples.map((e) => (1 / (e.votes + 1)) * Math.abs(3 - exact(e))));
      parts.push(`One more vote moves a caption’s average by at most ${num(biggest, 3)}, a speck next to the ${num(spread, 2)} between the top and bottom captions here.`);
    }
    if (voted.length === tags.length) {
      const z = Object.fromEntries(examples.map((e) => [e.tag, e.z]));
      const vs = voted.map((t) => votes[t]!);
      if (Math.max(...vs) === Math.min(...vs)) {
        const zs = examples.map((e) => e.z);
        parts.push(`You gave all three the same vote; the crowd spread them from ${num(Math.min(...zs), 2, { sign: true })} to ${num(Math.max(...zs), 2, { sign: true })}.`);
      } else {
        let agree = 0, pairs = 0, clash: string[] = [];
        for (let i = 0; i < tags.length; i++) for (let j = i + 1; j < tags.length; j++) {
          const a = tags[i], b = tags[j];
          if (votes[a] === votes[b]) continue;
          pairs++;
          if ((votes[a]! - votes[b]!) * (z[a] - z[b]) > 0) agree++;
          else clash = votes[a]! > votes[b]! ? [a, b] : [b, a];
        }
        parts.push(agree === pairs ? 'Your ranking matches the crowd’s order.' : `You rated ${clash[0]} above ${clash[1]}; the crowd did the opposite.`);
      }
    } else if (nShown < tags.length) parts.push('Vote on the others to place them too.');
    return parts.join(' ');
  });
  const fz = (z: number) => num(z, 2, { sign: true });
</script>

<div class="contest">
  <div class="booth">
    <p class="booth__head">Rate each caption for the Reaper drawing, as a voter would.</p>
    <ol class="ballot">
      {#each examples as e (e.tag)}
        {@const v = votes[e.tag]}
        <li class="slip">
          <p class="slip__text"><span class="option__tag" aria-hidden="true">{e.tag}</span><CaptionQuote text={e.caption} size="md" /></p>
          <div class="votes js-only" role="group" aria-label="Your vote on caption {e.tag}">
            {#each VOTES as n (n)}
              <button type="button" class="pill vote" aria-pressed={v === n} onclick={() => vote(e, n)}>
                <span class="sw text-vote-{n}" aria-hidden="true"></span>{WORD[n]}
              </button>
            {/each}
          </div>
          {#if mounted && shown[e.tag]}
            <div class="reveal">
              <VoteBar n1={e.nf} n2={e.sf} n3={e.f} />
              <p class="of">of <span data-datum>{num(e.votes)}</span> votes</p>
              <div class="ticker">
                <p class="tk"><span class="tk__k">Average</span> <span data-datum>{num(exact(e), 3)}</span>
                  {#if v}<span class="tk__arrow" aria-hidden="true">→</span> <b data-datum>{num(ticks[e.tag].m.current, 3)}</b>{/if}</p>
                <p class="tk"><span class="tk__k">z in drawing</span> <span data-datum>{fz(e.z)}</span>
                  {#if v}<span class="tk__arrow" aria-hidden="true">→</span> <b data-datum>{fz(ticks[e.tag].z.current)}</b>{/if}</p>
              </div>
            </div>
          {/if}
          {#if isShown(e.tag)}
            <p class="crowd">
              {#if e.tag === 'C'}The crowd: far above average, the top caption of all <FactSpan f={f.a2_c636_captions} />.{:else}{e.crowd}{/if}
            </p>
          {/if}
        </li>
      {/each}
    </ol>
    {#if !skipped && Object.keys(shown).length < examples.length}
      <button type="button" class="linkish js-only" onclick={skip}>Skip the vote: show the crowd's verdict</button>
    {:else if mounted}
      <button type="button" class="linkish js-only" onclick={reset}>Clear and vote again</button>
    {/if}
    <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
  </div>

  <figure class="fig ladder" aria-labelledby="s03-ladder-t">
    <div class="fig__head"><p class="fig__title" id="s03-ladder-t" tabindex="-1" bind:this={ladderTitle}>The drawing's ladder: how far each caption sits above or below the Reaper's average</p></div>
    <p class="ax-y" aria-hidden="true" data-nolint>Rating against the drawing's average <small>(SD; 0 = average, higher = rated better)</small></p>
    <p class="distkey" aria-hidden="true"><span class="sw bg-context"></span><span>grey bars: all <span data-datum>{num(nCaptions)}</span> captions</span></p>

    <div class="rails">
      <div class="dist" aria-hidden="true">
        {#each dist as d, i (i)}<span class="dist__bar bg-context" style:top="{d.top}%" style:height="{d.h}%" style:width="{d.w}%"></span>{/each}
      </div>
      <div class="zt" aria-hidden="true">
        {#each zTicks as z (z)}<span class="zt__t" class:zt__t--zero={z === 0} style:top="{y(z)}%" data-datum>{z === 0 ? '0' : num(z, 0, { sign: true })}</span>{/each}
      </div>
      <svg class="lad" aria-hidden="true" focusable="false">
        <line x1="4" x2="4" y1="1%" y2="99%" /><line x1="26" x2="26" y1="1%" y2="99%" />
        {#each rungs as r (r)}<line class:major={r % 1 === 0} x1="4" x2="26" y1="{y(r)}%" y2="{y(r)}%" />{/each}
      </svg>
      <ul class="marks">
        {#each examples as e (e.tag)}
          {#if isShown(e.tag)}
            {@const v = votes[e.tag]}
            <li class="mark" class:mark--new={mounted && lastDrawn === e.tag} style:top="{y(e.z)}%">
              <span class="mark__dot" aria-hidden="true"></span>
              <div class="mark__lab">
                <p class="mark__head" aria-hidden="true"><b>{e.tag}</b> <span data-datum>{fz(e.z)}</span>
                  {#if v}<span class="mark__you"><span class="sw text-vote-{v}"></span>you: {WORD[v]}</span>{/if}</p>
                <p class="mark__cap"><CaptionQuote text={e.caption} size="sm" /></p>
                <span class="sr-only">Caption {e.tag}, z <span data-datum>{fz(e.z)}</span>{v ? `, your vote ${WORD[v]}` : ''}</span>
              </div>
            </li>
          {:else}
            <li class="mark mark--ghost" style:top="{y(e.z)}%" aria-hidden="true">
              <span class="mark__dot"></span>
              <div class="mark__lab"><p class="mark__head">? one of your three</p></div>
            </li>
          {/if}
        {/each}
      </ul>
    </div>
    <p class="distkey" aria-hidden="true"><span class="sw bg-context"></span><span>grey bars: all <span data-datum>{num(nCaptions)}</span> captions</span></p>
    <figcaption class="fig__caption note-line" data-nolint>
      {#if note === null}
        <CaptionQuote text="Yes, we all had the potato salad. Why?" size="sm" /> stands at the very top of the ladder, <CaptionQuote text="Can you at least wait till' we're finished?" size="sm" /> on the middle rung, and <CaptionQuote text="The Grim Reaper is not allowed!!!" size="sm" /> near the bottom.
      {:else}{note}{/if}
    </figcaption>
    <details class="table-view">
      <summary>Show the numbers as a table</summary>
      <div class="scroll" data-lenis-prevent tabindex="0" role="region" aria-label="The drawing's ladder: table">
        <table class="data-table">
          <thead><tr><th scope="col">Caption</th><th scope="col" class="num">not funny</th><th scope="col" class="num">somewhat funny</th><th scope="col" class="num">funny</th><th scope="col" class="num">votes</th><th scope="col" class="num">z</th></tr></thead>
          <tbody>
            {#each examples as e (e.tag)}<tr><td><CaptionQuote text={e.caption} size="sm" /></td><td class="num">{num(e.nf)}</td><td class="num">{num(e.sf)}</td><td class="num">{num(e.f)}</td><td class="num">{num(e.votes)}</td><td class="num">{fz(e.z)}</td></tr>{/each}
          </tbody>
        </table>
      </div>
    </details>
  </figure>
</div>

<style>
  .contest { display: grid; gap: var(--gap); align-items: start; }
  @media (min-width: 1024px) { .contest { grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); } }
  .booth { display: grid; gap: 1rem; justify-items: start; }
  .booth__head { font-weight: 600; }
  .ballot { display: grid; gap: 1rem; margin: 0; padding: 0; list-style: none; width: 100%; }
  .slip { display: grid; gap: 0.85rem; padding: clamp(1rem, 2.5vw, 1.5rem); border-radius: 20px; background: var(--surface-2); }
  .slip__text { display: grid; grid-template-columns: auto 1fr; gap: 0.75rem; align-items: start; }
  .votes { display: flex; flex-wrap: wrap; gap: 0.5rem; }
  .vote { gap: 0.45rem; }
  .vote:not([aria-pressed='true']) { background: var(--surface); }
  .vote .sw { width: 10px; height: 10px; }
  .vote[aria-pressed='true'] .sw { box-shadow: 0 0 0 1.5px var(--surface); }
  .reveal { display: grid; gap: 0.45rem; }
  .reveal :global(.stack-bar) { animation: build 0.45s var(--ease-state) both; }
  @keyframes build { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }
  .of { font-size: var(--fs-small); color: var(--ink-2); }
  .ticker { display: grid; gap: 0.2rem; font-variant-numeric: tabular-nums; }
  .tk { font-size: var(--fs-small); color: var(--ink); display: flex; flex-wrap: wrap; gap: 0.35rem; align-items: baseline; }
  .tk__k { color: var(--ink-2); min-width: 7.5rem; }
  .tk b { font-weight: 650; }
  .tk__arrow { color: var(--ink-2); }
  .crowd { font-weight: 600; color: var(--ink); }

  .ladder { min-width: 0; }
  .rails { --gut: 5rem; position: relative; height: 420px; }
  .dist { position: absolute; inset: 0 0 0 calc(var(--gut) + 30px + 0.5rem); }
  .dist__bar { position: absolute; left: 0; border-radius: 0 3px 3px 0; opacity: 0.55; }
  .zt { position: absolute; left: 0; top: 0; bottom: 0; width: calc(var(--gut) - 0.5rem); }
  .zt__t { position: absolute; right: 0; transform: translateY(-50%); font-size: var(--fs-chart); color: var(--ink-2); font-variant-numeric: tabular-nums; line-height: 1; }
  .zt__t--zero { color: var(--ink); font-weight: 600; }
  .zt__t--zero::before { content: 'average '; font-weight: 400; color: var(--ink-2); }
  .lad { position: absolute; left: var(--gut); top: 0; width: 30px; height: 100%; overflow: visible; }
  .lad line { stroke: var(--axis); stroke-width: 1.5; }
  .lad line.major { stroke: var(--ink-2); }
  .avg { position: absolute; transform: translateY(-50%); font-size: var(--fs-chart); color: var(--ink-2); line-height: 1.2;
    text-shadow: 0 0 3px var(--surface), 0 0 3px var(--surface); }
  .distkey { display: inline-flex; align-items: center; gap: 0.45rem; font-size: var(--fs-chart); color: var(--ink-2); }
  .distkey .sw { opacity: 0.55; }
  .avg { left: 0; }
  .marks { position: absolute; inset: 0 0 0 var(--gut); margin: 0; padding: 0; list-style: none; }
  .mark { position: absolute; left: 0; right: 0; height: 0; }
  .mark--new { animation: rung 0.36s var(--ease-state) both; }
  @keyframes rung { from { opacity: 0; translate: -10px 0; } to { opacity: 1; translate: 0 0; } }
  .mark__dot { position: absolute; left: 8px; top: 0; transform: translateY(-50%); width: 14px; height: 14px; border-radius: 50%; background: var(--ink); box-shadow: 0 0 0 2px var(--surface); }
  .mark--ghost .mark__dot { background: var(--surface); box-shadow: inset 0 0 0 1.5px var(--ink-2), 0 0 0 2px var(--surface); }
  .mark__lab { position: absolute; left: 36px; right: 0; top: 0; transform: translateY(-14px); width: fit-content; display: grid; gap: 0.15rem; padding: 0.35rem 0.6rem; border-radius: 12px;
    background: color-mix(in oklab, var(--surface) 88%, transparent); max-width: 22rem; }
  .mark__head { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; font-size: var(--fs-chart); color: var(--ink); font-variant-numeric: tabular-nums; }
  .mark--ghost .mark__head { color: var(--ink-2); }
  .mark__you { display: inline-flex; align-items: center; gap: 0.3rem; color: var(--ink); }
  .mark__cap { font-size: var(--fs-small); }
  .note-line { color: var(--ink); }
  @media (prefers-reduced-motion: reduce) { .mark--new, .reveal :global(.stack-bar) { animation: none; } }
</style>
