<script lang="ts">
  // s08 game: you vs the Model and the Coin (owner B4). v1 s08.js:145-321, X3 §2.2 A. Seven rounds from
  // game_pairs.vs_model_pairs (sorted by id). Writes reader.game[i] via setRound (read by the nav badge,
  // ScoreRace and s11); "Play again" calls resetRounds. Strings are v1's. One live region: the round result.
  import { onMount } from 'svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { reader, setRound, resetRounds } from '../../state/reader.svelte';
  import type { CartoonProps } from '../../utils/cartoons';
  import VoteBar from '../VoteBar.svelte';

  type Side = { text: string; mean: number; votes: number; v1: number; v2: number; v3: number };
  type Pair = { id: number; drawing: number; order: ('winner' | 'loser')[]; photo: boolean; gap: number; gapSE: number; winner: Side; loser: Side };
  let { pairs, images, modelDisplay }: { pairs: Pair[]; images: Record<string, CartoonProps>; modelDisplay: string } = $props();

  let i = $state(0);
  let answers: (boolean | null)[] = $state(pairs.map(() => null));
  let picks: Record<number, 'winner' | 'loser'> = $state({});
  let live: HTMLElement | undefined = $state();
  let opts: HTMLElement | undefined = $state();
  const p = $derived(pairs[i]);
  const img = $derived(images[String(p.drawing)]);
  const done = $derived(answers[i] != null);
  const answered = $derived(answers.filter((a) => a != null).length);
  const msg = $derived(!done ? '' :
    (answers[i] ? 'Right. ' : 'Not this time. ') + 'The crowd preferred "' + p.winner.text + '" by ' + num(p.gap, 2) +
    ' points' + (p.photo ? ', a photo finish: under 2 standard errors.' : '.') +
    ' The Model has no saved answer for this round; overall it is right ' + modelDisplay + ' of the time.');

  function nextOpen(): number {
    for (let k = 1; k <= pairs.length; k++) { const j = (i + k) % pairs.length; if (answers[j] == null) return j; }
    return -1;
  }
  const focusFirst = () => queueMicrotask(() => opts?.querySelector<HTMLButtonElement>('button')?.focus({ preventScroll: true }));
  function answer(side: 'winner' | 'loser') {
    if (done) return;
    const ok = side === 'winner';
    answers[i] = ok;
    picks[i] = side;
    setRound('game', i, ok);
    announce(live, msg);
  }
  function next() { const j = nextOpen(); if (j < 0) return; i = j; focusFirst(); }
  function again() {
    answers = pairs.map(() => null); picks = {}; i = 0;
    resetRounds('game');
    focusFirst();
  }
  let ready = $state(false);   // SSR options say aria-disabled until hydrated (I3 M-11)
  onMount(() => {
    ready = true;
    // restore a game kept by claude.ai hot reload (v1 s08.js:331)
    const prev = reader.game || [];
    let any = false;
    for (let k = 0; k < pairs.length; k++) if (prev[k] === true || prev[k] === false) { answers[k] = prev[k]; any = true; }
    if (any) { let j = 0; while (j < pairs.length - 1 && answers[j] != null) j++; i = j; }
  });
</script>

<div class="game">
  <div class="game__top">
    <p class="fig__title">Rematch: one joke, two wordings</p>
    <p class="note game__round"><span data-datum>{'Round ' + (i + 1) + ' of ' + pairs.length}</span></p>
  </div>
  <ol class="pips" aria-label="Your rounds so far">
    {#each pairs as _, k (k)}
      <li class="pip" class:is-hit={answers[k] === true} class:is-miss={answers[k] === false} class:is-now={k === i && answers[k] == null}>
        {#if answers[k] === true}<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M3.5 8.5 6.5 11.5 12.5 4.5" /></svg>
        {:else if answers[k] === false}<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M4.5 4.5l7 7M11.5 4.5l-7 7" /></svg>{/if}
        <span class="sr-only" data-nolint>{'Round ' + (k + 1) + ': ' + (answers[k] === true ? 'right' : answers[k] === false ? 'wrong' : 'not played')}</span>
      </li>
    {/each}
  </ol>

  <div class="game__stage">
    <figure class="cartoon game__thumb">
      <div class="paper"><img src={img.src} width={img.width} height={img.height} alt={img.alt} loading="lazy" decoding="async" /></div>
      <figcaption class="cartoon__cap"><span class="paper-credit" data-datum>{img.label}</span></figcaption>
    </figure>
    <div class="game__q">
      <p class="game__ask">Which wording did the crowd rate higher?</p>
      <div class="game__opts" bind:this={opts}>
        {#each p.order as side (p.id + side)}
          {@const c = p[side]}
          <button type="button" class="option game__opt" class:is-win={done && side === 'winner'}
            aria-pressed={done ? picks[i] === side : undefined} aria-disabled={done || !ready ? 'true' : undefined} onclick={() => answer(side)}>
            <span class="game__txt">
              <q class="cq cq--md">{c.text}</q>
              {#if done}
                <span class="game__info">
                  <span class="game__line"><b class="game__mean" data-datum>{num(c.mean, 2)}</b> <span class="game__votes" data-datum>{'mean of ' + num(c.votes, 0) + ' votes'}</span>
                    {#if side === 'winner'}<span class="game__tag">crowd’s pick</span>{/if}</span>
                  <VoteBar n1={c.v1} n2={c.v2} n3={c.v3} />
                </span>
              {/if}
            </span>
          </button>
        {/each}
      </div>
    </div>
  </div>

  {#if done}
    <div class="game__res">
      <p class="game__stamp" class:is-photo={p.photo}>
        <span class="game__stamp-big">{p.photo ? 'Photo finish' : 'Clearer gap'}</span>
        <span class="game__stamp-small" data-datum>{'gap ' + num(p.gap, 2) + ' points = ' + num(p.gapSE, 1) + ' SE' + (p.photo ? ', under 2 SE' : '')}</span>
      </p>
      <p class="game__msg"><span data-datum>{msg}</span></p>
    </div>
  {/if}
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
  <div class="game__btns">
    {#if done && nextOpen() >= 0}<button type="button" class="btn" onclick={next}>Next round</button>{/if}
    {#if answered === pairs.length}<button type="button" class="btn btn--ghost" onclick={again}>Play again</button>{/if}
  </div>
</div>

<style>
  .game { display: grid; gap: 1rem; }
  .game__top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 0.25rem 1rem; }
  .pips { display: flex; gap: 0.5rem; list-style: none; margin: 0; padding: 0; }
  .pip { width: 22px; height: 22px; border-radius: 50%; border: 1.5px solid var(--axis); display: grid; place-items: center; color: var(--surface); }
  .pip svg { width: 14px; height: 14px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
  .pip.is-now { border: 2px solid var(--ink); }
  .pip.is-hit { background: var(--c-you); border-color: var(--c-you); }
  .pip.is-miss { border-color: var(--ink-2); color: var(--ink); }
  .game__stage { display: grid; gap: 1rem 1.5rem; align-items: start; }
  @media (min-width: 600px) { .game__stage { grid-template-columns: minmax(0, 4fr) minmax(0, 8fr); } }
  .game__thumb .paper { padding: 10px; }
  @media (max-width: 599.98px) { .game__thumb { max-width: 15rem; } }
  .game__q { display: grid; gap: 0.75rem; min-width: 0; }
  .game__ask { font-weight: 600; color: var(--ink); }
  .game__opts { display: grid; gap: 0.6rem; }
  .game__opt { grid-template-columns: minmax(0, 1fr); background: var(--surface); }
  .game__opt.is-win { box-shadow: inset 0 0 0 2px var(--c-mark); }
  .game__txt { display: grid; gap: 0.6rem; min-width: 0; }
  .game__info { display: grid; gap: 0.5rem; font: 400 var(--fs-chart)/1.35 var(--ff-sans); }
  .game__line { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.2rem 0.4rem; color: var(--ink-2); }
  .game__mean { font-size: 0.9375rem; font-weight: 650; color: var(--ink); }
  .game__tag { margin-left: auto; font-weight: 600; color: var(--ink); }
  .game__res { display: grid; gap: 0.6rem; justify-items: start; }
  .game__stamp { display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 0.2rem 0.6rem; padding: 0.35rem 0.9rem; border-radius: 9999px;
                 border: 1.5px solid var(--ink); animation: stamp-in 0.2s var(--ease-reveal); }
  @keyframes stamp-in { from { transform: scale(0.92); opacity: 0; } }
  .game__stamp-big { font-weight: 650; color: var(--ink); }
  .game__stamp-small { font-size: var(--fs-small); color: var(--ink-2); }
  .game__msg { color: var(--ink); }
  .game__btns { display: flex; flex-wrap: wrap; gap: 0.75rem; }
  .game__btns:empty { display: none; }
</style>
