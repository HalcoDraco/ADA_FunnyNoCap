<script lang="ts">
  // s00 caption duel (X2 card s00, v1 s00.js). Owner B2. Four rounds, two caption buttons each; after a pick the
  // crowd's vote bars build under both captions and the call goes to reader.duel (nav badge). JS-only: the
  // section wraps this island in .js-only and renders the no-JS twin (all rounds + <details>) itself.
  // Before a pick no node holds the answer (I3 #29): the winner side is only read in pick().
  import { tick } from 'svelte';
  import { fade } from 'svelte/transition';
  import { prefersReducedMotion } from 'svelte/motion';
  import CartoonCard from '../CartoonCard.svelte';
  import CaptionQuote from '../CaptionQuote.svelte';
  import VoteBar from '../VoteBar.svelte';
  import { setRound, resetRounds } from '../../state/reader.svelte';
  import { announce } from '../../utils/announce';
  import { num } from '../../utils/format';
  import type { CartoonProps } from '../../utils/cartoons';

  type Votes = { n1: number; n2: number; n3: number; mean: number; total: number };
  type Round = { c: CartoonProps; a: string; b: string; win: 'A' | 'B'; gap: number; votes: { A: Votes; B: Votes } };
  let { rounds, total }: { rounds: Round[]; total: { id: string; display: string } } = $props();

  const N = rounds.length;
  let cur = $state(0);
  let calls: (boolean | null)[] = $state(rounds.map(() => null));
  let picks: ('A' | 'B' | null)[] = $state(rounds.map(() => null));
  let done = $state(false);
  let live: HTMLElement | undefined = $state();
  let root: HTMLElement | undefined = $state();
  let scoreEl: HTMLElement | undefined = $state();
  const dur = $derived(prefersReducedMotion.current ? 0 : 300);

  const hits = $derived(calls.filter((c) => c === true).length);
  const said = $derived(
    hits === N ? 'A perfect read of the crowd.'
      : hits >= N - 1 ? 'Sharp instincts: you and the crowd mostly agree.'
      : hits * 2 === N ? 'Exactly what a coin would expect. The story shows why the crowd is hard to read.'
      : 'The crowd is hard to read, even on clear-cut pairs. The rest of the story shows why.',
  );
  const r = $derived(rounds[cur]);
  const picked = $derived(picks[cur]);

  function pick(opt: 'A' | 'B') {
    if (picks[cur] || done) return;
    const ok = opt === r.win;
    picks[cur] = opt;
    calls[cur] = ok;
    setRound('duel', cur, ok);
    announce(live, `${ok ? 'Right. ' : 'Not this time. '}The crowd preferred ${r.win}, by ${num(r.gap, 2)} points.`);
  }
  async function next() {
    if (cur + 1 < N) {
      cur += 1;
      await tick();
      root?.querySelector<HTMLButtonElement>('.option')?.focus();
    } else {
      done = true;
      await tick();
      scoreEl?.focus({ preventScroll: true });
    }
  }
  async function again() {
    calls = rounds.map(() => null);
    picks = rounds.map(() => null);
    resetRounds('duel');
    cur = 0;
    done = false;
    announce(live, '');
    await tick();
    root?.querySelector<HTMLButtonElement>('.option')?.focus();
  }
</script>

{#snippet icon(ok: boolean)}
  <svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    {#if ok}<path d="M5 12.5 9.5 17 19 7" />{:else}<path d="M6.5 6.5l11 11M17.5 6.5l-11 11" />{/if}
  </svg>
{/snippet}

{#snippet option(tag: 'A' | 'B', text: string)}
  {@const isPick = picked === tag}
  {@const isWin = picked !== null && r.win === tag}
  <div class="opt" class:opt--win={isWin}>
    <button type="button" class="option" aria-pressed={isPick} aria-disabled={picked ? 'true' : undefined} onclick={() => pick(tag)}>
      <span class="option__tag" aria-hidden="true">{tag}</span>
      <CaptionQuote {text} size="md" />
    </button>
    {#if picked}
      {@const v = r.votes[tag]}
      <div class="reveal">
        {#if isPick || isWin}
          <p class="marks">
            {#if isPick}<span class="mark mark--you">Your pick</span>{/if}
            {#if isWin}<span class="mark mark--crowd">{@render icon(true)}Crowd's pick</span>{/if}
          </p>
        {/if}
        <p class="vmeta"><b data-datum>{num(v.mean, 2)}</b> average from <span data-datum>{num(v.total)}</span> votes</p>
        <VoteBar n1={v.n1} n2={v.n2} n3={v.n3} />
      </div>
    {/if}
  </div>
{/snippet}

<div class="tile game" bind:this={root}>
  <div class="bar">
    <p class="progress" data-nolint>{done ? `All ${total.display} pairs played.` : `Pair ${cur + 1} of ${total.display}`}</p>
    <ol class="dots" aria-hidden="true">
      {#each rounds as _, i (i)}
        <li class="dot" class:is-cur={!done && i === cur && calls[i] === null} class:is-hit={calls[i] === true} class:is-miss={calls[i] === false}>
          {#if calls[i] !== null}{@render icon(calls[i] === true)}{/if}
        </li>
      {/each}
    </ol>
  </div>

  {#if !done}
    {#key cur}
      <div class="round" in:fade={{ duration: dur }}>
        <div class="thumb"><CartoonCard c={r.c} /></div>
        <div class="pair">
          <p class="ask" id="s00-ask-{cur}">Which caption did the crowd rate higher?</p>
          <div class="opts" role="group" aria-labelledby="s00-ask-{cur}">
            {@render option('A', r.a)}
            <span class="or" aria-hidden="true">or</span>
            {@render option('B', r.b)}
          </div>
          {#if !picked}<p class="hint">Tap a caption to lock in your call; the crowd’s votes then appear under both.</p>{/if}
        </div>
      </div>
    {/key}
    <div class="foot">
      <p class="result" class:is-hit={picked && calls[cur]} aria-hidden="true">
        {#if picked}{calls[cur] ? 'Right. ' : 'Not this time. '}The crowd preferred {r.win}, by <span data-datum>{num(r.gap, 2)}</span> points.{/if}
      </p>
      {#if picked}
        <button type="button" class="btn" onclick={next}>{cur + 1 < N ? 'Next pair' : 'See your score'}
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 8h11M9 3.5 13.5 8 9 12.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /></svg>
        </button>
      {/if}
    </div>
  {:else}
    <div class="summary" in:fade={{ duration: dur }}>
      <p class="score" tabindex="-1" bind:this={scoreEl} data-nolint>You called {hits} of {total.display}.</p>
      <p class="said">{said}</p>
      <ol class="sum-marks" aria-hidden="true">
        {#each rounds as rr, i (i)}
          <li class:is-hit={calls[i]}>
            <span class="sum-paper"><img src={rr.c.src} alt="" width={rr.c.width} height={rr.c.height} loading="lazy" decoding="async" /></span>
            <span class="sum-ic">{@render icon(calls[i] === true)}</span>
          </li>
        {/each}
      </ol>
      <p class="sumnote">Your calls are kept for the last screen. Now meet the drawing behind the last pair.</p>
      <button type="button" class="btn btn--ghost" onclick={again}>Play the pairs again</button>
    </div>
  {/if}
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .game { display: grid; gap: 1.5rem; }
  .bar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.75rem 1.5rem; }
  .progress { font-size: var(--fs-small); font-weight: 600; color: var(--ink-2); }
  .dots { display: flex; gap: 0.6rem; margin: 0; padding: 0; list-style: none; }
  .dot { width: 22px; height: 22px; border-radius: 50%; border: 1.5px solid var(--axis); display: grid; place-items: center; color: var(--ink); }
  .dot.is-cur { border: 2px solid var(--ink); }
  .dot.is-hit { background: var(--ink); border-color: var(--ink); color: var(--surface); }
  .dot.is-miss { border-color: var(--ink-2); color: var(--ink-2); }
  .ic { width: 14px; height: 14px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; flex: none; }
  .dot .ic { width: 13px; height: 13px; stroke-width: 2; }

  .round { display: grid; gap: clamp(1.25rem, 3vw, 2.5rem); align-items: start; }
  .thumb { max-width: 360px; width: 100%; }
  @media (min-width: 1024px) {
    .round { grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); }
    .thumb { max-width: none; }
  }
  .pair { display: grid; gap: 1rem; align-content: start; }
  .ask { font-size: var(--fs-lead); line-height: 1.3; font-weight: 600; color: var(--ink); }
  .opts { display: grid; gap: 0.6rem; }
  .or { justify-self: center; font-size: var(--fs-small); color: var(--ink-2); }
  .opt { display: grid; gap: 0.6rem; }
  .game .option { background: var(--surface); }
  .opt--win .option { border-color: var(--ink); }
  .opt--win .option[aria-pressed='true'] { border-color: var(--c-you); }
  .hint { font-size: var(--fs-small); color: var(--ink-2); }
  .reveal { display: grid; gap: 0.45rem; padding: 0 0.25rem 0.25rem 2.25rem; }
  .reveal :global(.stack-bar) { animation: build 0.45s var(--ease-state) 0.12s both; }
  @keyframes build { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }
  .marks { display: flex; flex-wrap: wrap; gap: 0.5rem; }
  .mark { display: inline-flex; align-items: center; gap: 0.35rem; min-height: 26px; padding: 0 0.65rem; border-radius: 9999px;
    font-size: 0.8125rem; font-weight: 600; }
  .mark--you { border: 2px solid var(--c-you); color: var(--ink); }
  .mark--crowd { background: var(--ink); color: var(--surface); animation: stamp 0.2s var(--ease-reveal) both; }
  @keyframes stamp { from { scale: 0.92; opacity: 0; } to { scale: 1; opacity: 1; } }
  .vmeta { font-size: var(--fs-small); color: var(--ink-2); }
  .vmeta b { color: var(--ink); font-weight: 650; }

  .foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem; min-height: var(--target); }
  .result { font-size: var(--fs-body); font-weight: 600; color: var(--ink); }

  .summary { display: grid; gap: 1rem; justify-items: start; }
  .score { font-size: var(--fs-title); line-height: 1.15; font-weight: 650; letter-spacing: -0.02em; }
  .said { font-size: var(--fs-lead); line-height: 1.35; font-weight: 500; max-width: var(--measure); }
  .sum-marks { display: flex; flex-wrap: wrap; gap: 1rem; margin: 0.5rem 0; padding: 0; list-style: none; }
  .sum-marks li { position: relative; }
  .sum-paper { display: block; width: 96px; padding: 0.35rem; background: var(--paper); border: 1px solid var(--paper-edge); border-radius: 8px; }
  .sum-paper img { display: block; width: 100%; height: auto; }
  .sum-ic { position: absolute; right: -8px; bottom: -8px; width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center;
    background: var(--surface); color: var(--ink-2); border: 1.5px solid var(--ink-2); }
  .is-hit .sum-ic { background: var(--ink); color: var(--surface); border-color: var(--ink); }
  .sumnote { color: var(--ink-2); max-width: var(--measure); }
  @media (prefers-reduced-motion: reduce) {
    .reveal :global(.stack-bar), .mark--crowd { animation: none; }
  }
</style>
