<script lang="ts">
  // s07 "!" mini-duel (owner B4). v1 s07.js:522-659, X3 §1.2 F, D24 (round counter restored). Post hoc: the badge
  // sits on this tile (not on the coefficient plot, D18). Strings are v1's. One live region: the result message.
  import { onMount } from 'svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import FactSpan from '../FactSpan.svelte';
  import BangStrip from './BangStrip.svelte';

  type V = { caption: string; mean: number; se: number; votes: number };
  type Pair = { with: V; without: V; gapInSe: number; gap: number };
  type F = { id: string; display: string };
  let { pairs, maxGapSe, facts }: { pairs: Pair[]; maxGapSe: number; facts: { n: F; withoutHigher: F } } = $props();
  type K = 'with' | 'without';

  let i = $state(0);
  let played: number[] = $state([]);
  let picks: Record<number, K> = $state({});
  let score = $state(0);
  let all = $state(false);
  let summary = $state(false);
  let live: HTMLElement | undefined = $state();
  let opts: HTMLElement | undefined = $state();
  const p = $derived(pairs[i]);
  const done = $derived(played.includes(i));
  const winKey = $derived<K>(p.with.mean > p.without.mean ? 'with' : 'without');
  const order = $derived<K[]>(i % 2 === 0 ? ['with', 'without'] : ['without', 'with']);
  const round = $derived('Pair ' + (i + 1) + ' of ' + pairs.length + (played.length ? ', you: ' + score + '/' + played.length : ''));
  const lohi = $derived.by(() => {
    let lo = Infinity, hi = -Infinity;
    for (const k of ['with', 'without'] as K[]) { lo = Math.min(lo, p[k].mean - 2 * p[k].se); hi = Math.max(hi, p[k].mean + 2 * p[k].se); }
    return [lo - 0.02, hi + 0.02];
  });
  const P = (v: number) => (((v - lohi[0]) / (lohi[1] - lohi[0])) * 100).toFixed(2);
  const msg = $derived(done
    ? (picks[i] === winKey ? 'Right. ' : 'Not this one. ') + 'The crowd rated the version ' + (winKey === 'with' ? 'with' : 'without') +
      ' ’!’ higher, by ' + num(Math.abs(p.gap), 2) + ' points: ' + num(Math.abs(p.gapInSe), 2) + ' standard errors, ' +
      (Math.abs(p.gapInSe) < 2 ? 'inside the noise.' : 'a clearer gap.')
    : '');

  function answer(k: K) {
    if (done) return;
    picks[i] = k;
    if (k === winKey) score++;
    played.push(i);
    if (played.length >= pairs.length) summary = true;
    announce(live, msg);
  }
  function next() {
    for (let k = 1; k <= pairs.length; k++) {
      const j = (i + k) % pairs.length;
      if (!played.includes(j)) { i = j; break; }
    }
    queueMicrotask(() => opts?.querySelector<HTMLButtonElement>('button')?.focus({ preventScroll: true }));
  }
  function showAll() { all = true; summary = true; }
  let ready = $state(false);   // SSR buttons say aria-disabled until hydrated (I3 M-11)
  onMount(() => { ready = true; });
</script>

<p class="bang__q">Same words; one has an exclamation mark. Which did the crowd rate higher?</p>
<p class="note bang__round"><span data-datum>{round}</span></p>
<div class="bang__opts" bind:this={opts}>
  {#each order as k (i + k)}
    {@const c = p[k]}
    <button type="button" class="option bang__opt" class:is-win={done && k === winKey} aria-pressed={done ? picks[i] === k : undefined}
      aria-disabled={done || !ready ? 'true' : undefined} onclick={() => answer(k)}>
      <span class="bang__txt"><q class="cq cq--md">{c.caption}</q>
        {#if done}
          <span class="bang__meter">
            <span class="bang__track" aria-hidden="true">
              <span class="bang__wh" style:left="{P(c.mean - 2 * c.se)}%" style:right="{(100 - +P(c.mean + 2 * c.se)).toFixed(2)}%"></span>
              <span class="bang__dot" style:left="{P(c.mean)}%"></span>
            </span>
            <span class="bang__num" data-datum>{num(c.mean, 2)}</span>
            <span class="bang__votes" data-datum>{num(c.votes, 0)} votes</span>
          </span>
        {/if}
      </span>
    </button>
  {/each}
</div>
<div class="bang__res">
  {#if done}
    <span class="bang__stamp">within the noise</span>
    <p class="bang__msg"><span data-datum>{msg}</span></p>
  {/if}
  {#if summary}
    <p class="bang__msg bang__sum">All pairs: the version without ’!’ is higher in <FactSpan f={facts.withoutHigher} /> of <FactSpan f={facts.n} />; the largest gap is <span data-datum>{num(maxGapSe, 2)}</span> standard errors. Coin-flip territory, pair by pair.</p>
  {/if}
</div>
<p class="sr-only" aria-live="polite" aria-atomic="true" bind:this={live}></p>
<div class="bang__btns">
  {#if done && played.length < pairs.length}<button type="button" class="btn" onclick={next}>Next pair</button>{/if}
  {#if !summary}<button type="button" class="linkish" aria-disabled={ready ? undefined : 'true'} onclick={showAll}>Show all pairs</button>{/if}
</div>
<BangStrip gaps={pairs.map((q) => q.gapInSe)} shown={all ? pairs.map((_, k) => k) : played} current={all ? -1 : i} />

<style>
  .bang__q { font-size: var(--fs-body); font-weight: 600; color: var(--ink); }
  .bang__round { margin-top: 0.25rem; }
  .bang__opts { display: grid; gap: 0.6rem; margin-top: 0.9rem; }
  .bang__opt { grid-template-columns: minmax(0, 1fr); }
  .bang__opt.is-win { box-shadow: inset 0 0 0 2px var(--c-mark); }
  .bang__txt { display: grid; gap: 0.5rem; min-width: 0; }
  .bang__meter { display: grid; grid-template-columns: minmax(0, 1fr) auto auto; gap: 0.75rem; align-items: center; font: 400 var(--fs-chart)/1.3 var(--ff-sans); }
  .bang__track { position: relative; height: 12px; }
  .bang__track::before { content: ''; position: absolute; left: 0; right: 0; top: 50%; border-top: var(--hairline) solid var(--axis); }
  .bang__wh { position: absolute; top: 50%; height: 2px; margin-top: -1px; background: var(--ink-2); }
  .bang__dot { position: absolute; top: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%; background: var(--ink); }
  .bang__num { font-weight: 650; color: var(--ink); }
  .bang__votes { color: var(--ink-2); white-space: nowrap; }
  .bang__res { display: grid; gap: 0.5rem; justify-items: start; margin-top: 0.9rem; }
  .bang__res:empty { display: none; }
  .bang__stamp { display: inline-flex; align-items: center; min-height: 28px; padding: 0 0.8rem; border-radius: 9999px;
                 border: 1.5px solid var(--ink); font-size: var(--fs-small); font-weight: 650; color: var(--ink);
                 animation: stamp-in 0.2s var(--ease-reveal); }
  @keyframes stamp-in { from { transform: scale(0.92); opacity: 0; } }
  .bang__msg { color: var(--ink); }
  .bang__btns { display: flex; flex-wrap: wrap; gap: 0.5rem 1rem; align-items: center; margin-block: 0.75rem 1rem; }
</style>
