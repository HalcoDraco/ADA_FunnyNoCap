<script lang="ts">
  // Scoreboard: you vs the Model vs the Coin (owner B4; also used by B5 in s11 with context='s11', showCoins=false).
  // v1 s08.js:60-140 + 262-275 (s08) and s11.js:100-185 (s11). One shared percent axis 0-100% (D17), the reader's
  // exact Clopper-Pearson 95% interval (cp.ts = v1 verbatim), the Model at its OVERALL rate with v1's own value
  // text, the Coin as the page's only dashed line at 50%. No chance-distribution chart, no Wilson, no model
  // "scaled to n" (D18). Reads reader.game after mount (T2 G4); never writes it.
  import { onMount } from 'svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { score } from '../../state/reader.svelte';
  import { mulberry32 } from '../s07/wording';
  import FactSpan from '../FactSpan.svelte';
  import { cpInterval, tailAtLeast } from './cp';

  type F = { id: string; display: string };
  let { bench, facts, total, showCoins = true, context = 's08' }: {
    bench: { model: number; ci: [number, number]; chance: number };
    facts: { model: F; ci: F; pairs: F; chance: F };
    total: number; showCoins?: boolean; context?: 's08' | 's11';
  } = $props();

  const NCOINS = 9;
  let ready = $state(false);
  let live: HTMLElement | undefined = $state();
  let tip: 'you' | 'model' | null = $state(null);
  const g = $derived(ready ? score('game') : { hits: 0, answered: 0 });
  const n = $derived(g.answered);
  const k = $derived(g.hits);
  const ci = $derived(n ? cpInterval(k, n) : [0, 0]);
  const P = (v: number) => (Math.max(0, Math.min(1, v)) * 100).toFixed(2);
  const TICKS = [0, 0.25, 0.5, 0.75, 1];

  // ---- simulated coin players (v1: mulberry32 seed 636, one flip per coin per round; seed + 1 on "Play again")
  let seed = 636;
  let rand = mulberry32(seed);
  let flips = 0;
  let coins: { wins: number; lane: number }[] = $state(Array.from({ length: NCOINS }, () => ({ wins: 0, lane: 0 })));
  $effect(() => {
    if (!showCoins || !ready) return;
    const target = n;
    if (target === 0 && flips > 0) { seed += 1; rand = mulberry32(seed); flips = 0; coins = coins.map(() => ({ wins: 0, lane: 0 })); return; }
    if (target <= flips) return;
    const next = coins.map((c) => ({ ...c }));
    while (flips < target) { for (const c of next) if (rand() < 0.5) c.wins++; flips++; }
    const stackAt: Record<number, number> = {};
    for (const c of next) { const lane = (stackAt[c.wins] = (stackAt[c.wins] || 0) + 1); c.lane = (lane - 1) % 4; }
    coins = next;
  });
  const coinRange = $derived.by(() => { const w = coins.map((c) => c.wins); return [Math.min(...w), Math.max(...w)]; });

  // ---- text (v1 strings)
  const youVal = $derived(!n ? null : context === 's08'
    ? k + '/' + n + ' = ' + num((k / n) * 100, 0) + '%, 95% interval ' + num(ci[0] * 100, 0) + '% to ' + num(ci[1] * 100, 0) + '% (exact binomial)'
    : k + ' of ' + n + ' (' + num((100 * k) / n, 0, { unit: '%' }) + ')');
  const youRange = $derived(n && context === 's11' ? 'likely range ' + num(100 * ci[0], 0) + '–' + num(100 * ci[1], 0, { unit: '%' }) : '');
  const summary = $derived.by(() => {
    if (!n || context !== 's08') return '';
    if (n < total) return 'After ' + n + ' of ' + total + ' rounds: you ' + k + '/' + n + '. Your likely range still runs from ' +
      num(ci[0] * 100, 0) + '% to ' + num(ci[1] * 100, 0) + '%.';
    const coinOK = ci[0] <= bench.chance;
    return 'Final: you ' + k + '/' + total + ' (95% interval ' + num(ci[0] * 100, 0) + '% to ' + num(ci[1] * 100, 0) + '%). ' +
      (coinOK
        ? 'That range includes the coin’s 50%, so these rounds cannot tell you apart from chance, and the same goes for the Model’s edge: it took thousands of pairs to see it.'
        : 'That range clears 50%, yet a coin scores this well ' + num(tailAtLeast(k, total) * 100, 1) + '% of the time; and the Model’s small edge needed thousands of pairs to show.');
  });
  // R5: announce the summary only once the game is finished (the game island announces each round).
  let announcedFinal = false;
  $effect(() => {
    if (context !== 's08' || !ready) return;
    if (n === total && !announcedFinal) { announcedFinal = true; announce(live, summary); }
    if (n < total) announcedFinal = false;
  });
  const tipYou = $derived(n ? 'You: ' + num((k / n) * 100, 0) + '%, likely range ' + num(ci[0] * 100, 0) + '–' + num(ci[1] * 100, 0) + '%, n = ' + n : '');
  const tipModel = 'The Model: ' + num(bench.model * 100, 1) + '%, likely range ' + num(bench.ci[0] * 100, 1) + '–' + num(bench.ci[1] * 100, 1) + '%, n = ' + facts.pairs.display;

  onMount(() => { ready = true; });
</script>

<div class="race" class:race--s11={context === 's11'} style:--coin-f={bench.chance}>
  <p class="sr-only">The Coin's level is drawn as a dashed line across every row.</p>
  <div class="race__grid">
    <p class="ax-x race__xt" aria-hidden="true">Share of rounds where the better-rated caption was picked <small>(dot: score; line: likely range)</small></p>
    <div class="race__axis" aria-hidden="true">
      {#each TICKS as t (t)}<span class="tick" class:is-coin={t === 0.5} class:tick--minor={t === 0.25 || t === 0.75} style:left="{P(t)}%" data-datum>{num(t * 100, 0)}%</span>{/each}
    </div>
    <span class="race__coinline" aria-hidden="true"></span>

    <p class="race__name js-only">You</p>
    <div class="race__track js-only" aria-hidden={n ? undefined : 'true'}>
      {#if n}
        <span class="race__wh race__wh--you" style:left="{P(ci[0])}%" style:width="{(+P(ci[1]) - +P(ci[0])).toFixed(2)}%"></span>
        <span class="race__dot race__dot--you" style:left="{P(k / n)}%" tabindex={ready ? 0 : undefined} role="img" aria-label={ready ? tipYou : undefined}
          onpointerenter={() => (tip = 'you')} onpointerleave={() => (tip = null)} onfocus={() => (tip = 'you')} onblur={() => (tip = null)}></span>
        {#if tip === 'you'}<span class="tip race__tip" style:left="{P(k / n)}%"><span class="tip__value" data-datum>{tipYou}</span></span>{/if}
      {/if}
    </div>
    <p class="race__val js-only">
      {#if youVal}<span data-datum>{youVal}</span>{#if youRange} <span class="race__range" data-datum>{youRange}</span>{/if}
      {:else if context === 's08'}Play a round to get on the board.{:else}not played yet{/if}
    </p>

    <p class="race__name">The Model</p>
    <div class="race__track">
      <span class="race__band" style:left="{P(bench.ci[0])}%" style:width="{(+P(bench.ci[1]) - +P(bench.ci[0])).toFixed(2)}%"></span>
      <span class="race__dot race__dot--model" style:left="{P(bench.model)}%" tabindex={ready ? 0 : undefined} role="img" aria-label={ready ? tipModel : undefined}
        onpointerenter={() => (tip = 'model')} onpointerleave={() => (tip = null)} onfocus={() => (tip = 'model')} onblur={() => (tip = null)}></span>
      {#if tip === 'model'}<span class="tip race__tip" style:left="{P(bench.model)}%"><span class="tip__value" data-datum>{tipModel}</span></span>{/if}
    </div>
    <p class="race__val">
      {#if context === 's08'}<FactSpan f={facts.model} />, likely range <FactSpan f={facts.ci} />, over <FactSpan f={facts.pairs} /> pairs{:else}<FactSpan f={facts.model} />{/if}
    </p>

    <p class="race__name">The Coin</p>
    <div class="race__track"><span class="race__coin" style:left="{P(bench.chance)}%"></span></div>
    <p class="race__val">{#if context === 's08'}<FactSpan f={facts.chance} />, every time, in the long run{:else}<FactSpan f={facts.chance} />{/if}</p>

    {#if showCoins}
      <p class="race__name js-only">Coin players <span class="race__sim">simulated</span></p>
      <div class="race__track race__track--coins js-only">
        {#if n}{#each coins as c, i (i)}<span class="race__cp" style:left="{P(c.wins / n)}%" style:--lane={c.lane}></span>{/each}{/if}
      </div>
      <p class="race__val js-only">
        {#if n}<span data-datum>{NCOINS + ' coins, ' + n + ' flip' + (n > 1 ? 's' : '') + ' each: from ' + coinRange[0] + '/' + n + ' to ' + coinRange[1] + '/' + n + '.'}</span>
        {:else}Each one flips a coin every time you play a round.{/if}
      </p>
    {/if}
  </div>

  {#if context === 's08' && summary}<p class="race__sum"><span data-datum>{summary}</span></p>{/if}
  {#if context === 's11'}
    <p class="note race__note">
      {#if n}{n < total ? 'You have not finished the game yet. ' : ''}A handful of pairs cannot tell you apart from the Coin; the Model was tested on thousands.
      {:else}<a href="#s08">Play the game against the Model</a> to put yourself on the board.{/if}
    </p>
  {/if}

  <div class="sr-only"><table>
    <caption>Scoreboard: share of rounds won, with a likely range</caption>
    <thead><tr><th scope="col">Player</th><th scope="col">Share</th><th scope="col">Likely range</th><th scope="col">n</th></tr></thead>
    <tbody>
      <tr><th scope="row">You</th><td>{n ? num((k / n) * 100, 0) + '%' : '–'}</td><td>{n ? num(ci[0] * 100, 0) + '% to ' + num(ci[1] * 100, 0) + '%' : '–'}</td><td>{n || '–'}</td></tr>
      <tr><th scope="row">The Model</th><td>{facts.model.display}</td><td>{facts.ci.display}</td><td>{facts.pairs.display}</td></tr>
      <tr><th scope="row">The Coin</th><td>{facts.chance.display}</td><td>–</td><td>–</td></tr>
    </tbody>
  </table></div>
  <p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
</div>

<style>
  .race { --name-w: 6.5rem; --col-gap: 1rem; display: grid; gap: 1.25rem; container-type: inline-size; }
  @container (max-width: 380px) { .race__axis .tick--minor { display: none; } }
  .race__grid { position: relative; display: grid; grid-template-columns: var(--name-w) minmax(0, 1fr); column-gap: var(--col-gap); row-gap: 0.3rem; align-items: center; }
  .race__axis { grid-column: 2; position: relative; height: 1.5rem; margin-bottom: 0.4rem; }
  .race__xt { grid-column: 2; margin: 0 0 0.3rem; text-align: left; }
  .race__axis .tick { top: 0; transform: translateX(-50%); }
  .race__axis .tick:first-child { transform: none; }
  .race__axis .tick:last-child { transform: translateX(-100%); }
  .race__axis .tick.is-coin { color: var(--ink); font-weight: 600; }
  /* the Coin: the page's only dashed mark, across every lane (v1 overlay) */
  .race__coinline {
    position: absolute; top: 1.6rem; bottom: 0; width: 0; pointer-events: none;
    left: calc(var(--name-w) + var(--col-gap) + (100% - var(--name-w) - var(--col-gap)) * var(--coin-f, 0.5));
    border-left: 1.5px dashed var(--c-coin);
  }
  .race__name { grid-column: 1; font-size: var(--fs-small); font-weight: 600; color: var(--ink); line-height: 1.25; }
  .race__sim { display: block; font-weight: 400; color: var(--ink-2); }
  .race__track { grid-column: 2; position: relative; height: 28px; }
  .race__track::before { content: ''; position: absolute; left: 0; right: 0; top: 50%; border-top: var(--hairline) solid var(--grid); }
  .race__track--coins { height: 52px; }
  .race__val { grid-column: 2; justify-self: start; position: relative; z-index: 1; font-size: var(--fs-small); color: var(--ink-2);
               margin-bottom: 0.9rem; padding-right: 0.25rem; background: var(--surface-2); }
  :global(.tile) .race__val { background: var(--surface-2); }
  .race--s11 .race__val { background: transparent; }
  .race__val :global(.fact) { color: var(--ink); }
  .race__range { display: block; }
  .race__dot { position: absolute; top: 50%; width: 14px; height: 14px; margin: -7px 0 0 -7px; border-radius: 50%;
               box-shadow: 0 0 0 2px var(--surface-2); transition: left var(--dur-state) var(--ease-state); outline-offset: 3px; }
  .race__dot::before { content: ''; position: absolute; inset: -15px; border-radius: 50%; }   /* 44px hit area (D12) */
  .race__dot--you { background: var(--c-you); }
  .race__dot--model { background: var(--c-model); }
  .race__wh { position: absolute; top: 50%; height: 6px; margin-top: -3px; border-radius: 3px;
              transition: left var(--dur-state) var(--ease-state), width var(--dur-state) var(--ease-state); }
  .race__wh--you { background: color-mix(in oklab, var(--c-you) 45%, transparent); }
  .race__band { position: absolute; top: 50%; height: 10px; margin-top: -5px; border-radius: 4px; background: var(--context); }
  .race__coin { position: absolute; top: 50%; width: 12px; height: 12px; margin: -6px 0 0 -6px; border-radius: 50%;
                background: var(--surface-2); box-shadow: inset 0 0 0 1.5px var(--c-coin); }
  .race__cp { position: absolute; top: calc(6px + var(--lane) * 11px); width: 10px; height: 10px; margin-left: -5px; border-radius: 50%;
              background: var(--context); box-shadow: 0 0 0 1px var(--surface-2); transition: left var(--dur-state) var(--ease-state); }
  .race__cp:nth-child(n) { transition-delay: calc(var(--lane) * 40ms); }
  .race__tip { top: 50%; bottom: auto; transform: translate(-50%, calc(-100% - 14px)); min-width: 12rem; }
  .race__sum { color: var(--ink); max-width: var(--measure); }
  .race__note { color: var(--ink); }
  @media (max-width: 480px) { .race { --name-w: 5.75rem; --col-gap: 0.75rem; } }
</style>
