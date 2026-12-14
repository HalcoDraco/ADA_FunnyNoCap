<script lang="ts">
  // s07 families lab (owner B4). Chapter hero of The wording (D17): "Group by idea" regroups the loose
  // captions into one provisional family with GSAP Flip (motion/regroup), a second Flip re-ranks them by the
  // crowd's mean with ±2 SE whiskers. v1 s07.js:71-206, strings verbatim. X3 §1.2 A.
  //  - mode 'static' (no client directive, inside .nojs-only): both families stacked, grouped and revealed.
  //  - mode 'live' (client:near, inside .js-only): one family per tab; SSR = family 1 revealed; on mount, if the
  //    lab is still below the viewport, it starts 'loose' (hidden state from JS only, AGENTS §8).
  import { onMount, flushSync } from 'svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { regroup, requestRefresh, prefersReduced } from '../../motion';
  import type { CartoonProps } from '../../utils/cartoons';
  import { mulberry32, seRating, type Family } from './wording';

  let { families, images, mode = 'live', idp = 's07-lab' }:
    { families: Family[]; images: Record<string, CartoonProps>; mode?: 'live' | 'static'; idp?: string } = $props();

  type Chip = { key: string; text: string; mean: number; votes: number; se: number; dx: number; dy: number };
  type State = 'loose' | 'grouped' | 'revealed';
  const TABS = ['Eminent domain', 'Shivering timbers'];
  const NUMSCALE = ' on the 1-to-3 scale';

  /** Chips of family i in v1's deterministic "loose" order, with jitter offsets (no rotation: D9). */
  function chipsOf(i: number): Chip[] {
    const f = families[i];
    const r = mulberry32(17 + i * 31);
    const mem = f.members.map((m, k) => ({ k, m }));
    const order = mem.slice().sort((a, b) => Math.sin(a.k * 7.3 + i) - Math.sin(b.k * 7.3 + i));
    return order.map(({ k, m }) => ({
      key: `${i}-${k}`, text: m.caption, mean: m.mean, votes: m.votes, se: seRating(m.counts, m.votes, m.mean),
      dx: Math.round((r() * 2 - 1) * 24), dy: Math.round((r() * 2 - 1) * 14),
    }));
  }

  /** Revealed geometry and v1's result sentence for a family. */
  function stats(chips: Chip[], fam: Family, pick: string | null) {
    let lo = Infinity, hi = -Infinity;
    for (const m of chips) { lo = Math.min(lo, m.mean - 2 * m.se); hi = Math.max(hi, m.mean + 2 * m.se); }
    lo = Math.floor((lo - 0.02) * 20) / 20; hi = Math.ceil((hi + 0.02) * 20) / 20;
    const X = (v: number) => Math.round(((v - lo) / (hi - lo)) * 10000) / 100;
    const best = chips.reduce((a, b) => (b.mean > a.mean ? b : a));
    const worst = chips.reduce((a, b) => (b.mean < a.mean ? b : a));
    const noise = chips.reduce((s, m) => s + 2 * m.se, 0) / chips.length;
    const pickChip = chips.find((c) => c.key === pick);
    let msg = (pickChip ? (pickChip === best ? 'You found the crowd’s top wording. ' : 'Not this time. ') : '') +
      'Top and bottom wording are ' + num(best.mean - worst.mean, 2) + ' points apart' + NUMSCALE +
      ', while one caption’s vote noise alone is about ±' + num(noise, 2) + '.';
    if (fam.cohort === 'uneven') msg += ' Uneven exposure: the better-rated versions also got more votes (' +
      num(best.votes, 0) + ' vs ' + num(worst.votes, 0) + '), so the counts are not comparable.';
    const axis = 'Rating zoomed in: ' + num(lo, 2) + ' to ' + num(hi, 2) + NUMSCALE + '. Dot: mean; line: about ±2 standard errors of vote noise.';
    return { X, best, msg, axis };
  }
  const ranked = (c: Chip[]) => c.slice().sort((a, b) => b.mean - a.mean);
  const cohortCap = (f: Family) => (f.cohort === 'uneven' ? 'Uneven-exposure contest' : 'Even-exposure contest');

  // ---- live state ----
  let fi = $state(0);
  let st: State = $state('revealed');
  let pick: string | null = $state(null);
  let anim = $state(false);
  let tabIn = $state(false);           // folder label fade (0.2 s) only after "Group by idea"
  let root: HTMLElement | undefined = $state();
  let live: HTMLElement | undefined = $state();
  let shown = $state(ranked(chipsOf(0)));
  const fam = $derived(families[fi]);
  const S = $derived(stats(shown, fam, pick));

  const prompt = $derived(
    st === 'loose' ? 'Entries sent for one drawing, loose on the desk. Do they tell one joke?'
    : st === 'grouped' ? 'One family: "' + fam.title + '". Which wording did the crowd rate highest? Tap one.'
    : 'One family: "' + fam.title + '", ranked by the crowd.');

  const chipEls = () => (root ? Array.from(root.querySelectorAll<HTMLElement>('.chip')) : []);
  let busy = false;
  async function move(mutate: () => void, vars: Record<string, unknown> = {}) {
    busy = true;
    await regroup(chipEls(), () => { mutate(); flushSync(); }, { duration: 0.8, stagger: 0.06, absolute: false, ...vars });
    busy = false;
    requestRefresh();
  }

  function setFam(i: number) {
    fi = i; pick = null; anim = false;
    shown = chipsOf(i); st = 'loose';
    if (live) live.textContent = '';
    requestRefresh();
  }
  async function group() {
    if (st !== 'loose' || busy) return;
    tabIn = !prefersReduced();
    await move(() => { st = 'grouped'; }, { delay: prefersReduced() ? 0 : 0.15 });
    announce(live, 'Grouped into one provisional family. Now pick the wording you think the crowd rated highest.');
    root?.querySelector<HTMLButtonElement>('.chip__btn')?.focus({ preventScroll: true });
  }
  async function reveal(p: string | null) {
    if (st === 'revealed' || busy) return;
    pick = p; anim = !prefersReduced();
    await move(() => { st = 'revealed'; shown = ranked(shown); }, { duration: 0.5 });
    announce(live, S.msg);
  }
  async function scatter() {
    if (busy) return;
    const loose = chipsOf(fi);
    pick = null; anim = false;
    if (live) live.textContent = '';
    await move(() => { st = 'loose'; shown = loose.map((c) => shown.find((s) => s.key === c.key) ?? c); }, { duration: 0.6 });
  }
  function onChip(key: string) {
    if (st === 'loose') group();
    else if (st === 'grouped') reveal(key);
  }

  let mounted = $state(false);  // SSR buttons say aria-disabled until hydrated (I3 M-11)
  onMount(() => {
    mounted = true;
    // Still below the viewport: start loose (the answer leaves the page until the reader asks, R5 item 18).
    if (root && root.getBoundingClientRect().top > innerHeight) { shown = chipsOf(0); st = 'loose'; }
    requestRefresh();
  });
</script>

{#snippet card(f: Family, id: string)}
  {@const c = images[String(f.drawing)]}
  <figure class="cartoon lab__card" id={id}>
    <div class="paper"><img src={c.src} width={c.width} height={c.height} alt={c.alt} loading="lazy" decoding="async" /></div>
    <figcaption class="cartoon__cap">
      <span class="cartoon__label">{cohortCap(f)}</span>
      <span class="paper-credit" data-datum>{c.credit}</span>
    </figcaption>
  </figure>
{/snippet}

{#snippet meter(m: Chip, X: (v: number) => number)}
  <div class="meter">
    <span class="meter__track" aria-hidden="true">
      <span class="meter__wh" style:left="{X(m.mean - 2 * m.se)}%" style:right="{100 - X(m.mean + 2 * m.se)}%"
        style:transform-origin="{((X(m.mean) - X(m.mean - 2 * m.se)) / Math.max(0.01, X(m.mean + 2 * m.se) - X(m.mean - 2 * m.se))) * 100}% 50%"></span>
      <span class="meter__dot" style:left="{X(m.mean)}%"></span>
    </span>
    <span class="meter__num" data-datum>{num(m.mean, 2)}</span>
    <span class="meter__votes" data-datum>{num(m.votes, 0)} votes</span>
  </div>
{/snippet}

{#if mode === 'static'}
  <div class="lab lab--static">
    {#each families as f, i (f.title)}
      {@const chips = ranked(chipsOf(i))}
      {@const s = stats(chips, f, null)}
      <section class="lab__fam" aria-labelledby="{idp}-f{i}">
        <p class="fig__title" id="{idp}-f{i}">{TABS[i]}</p>
        <div class="lab__grid">
          {@render card(f, `${idp}-card${i}`)}
          <div class="desk" data-state="revealed">
            <div class="folder">
              <p class="folder__tab">Provisional family: similar captions, mostly one punchline</p>
              <ol class="chips">
                {#each chips as m (m.key)}
                  <li class="chip" class:is-top={m === s.best}>
                    <div class="chip__btn">
                      <q class="cq cq--md">{m.text}</q>
                      {#if m === s.best}<span class="chip__badge">crowd’s top</span>{/if}
                    </div>
                    {@render meter(m, s.X)}
                  </li>
                {/each}
              </ol>
              <p class="note meter-axis"><span data-datum>{s.axis}</span></p>
            </div>
            <p class="lab__prompt">One family: "{f.title}", ranked by the crowd.</p>
            <p class="lab__out"><span data-datum>{s.msg}</span></p>
          </div>
        </div>
      </section>
    {/each}
  </div>
{:else}
  <div class="lab" bind:this={root} data-state={st} class:is-anim={anim} class:is-tabin={tabIn}>
    <div class="lab__head">
      <p class="fig__title" id="{idp}-h">Group the captions by idea</p>
      <div class="seg lab__seg" role="group" aria-label="Choose a family">
        {#each TABS as t, i (t)}
          <button type="button" class="pill" aria-pressed={fi === i} onclick={() => fi !== i && setFam(i)}>{t}</button>
        {/each}
      </div>
    </div>
    <div class="lab__grid">
      {@render card(fam, `${idp}-card`)}
      <div class="desk" data-state={st}>
        <div class="folder">
          {#if st !== 'loose'}<p class="folder__tab">Provisional family: similar captions, mostly one punchline</p>{/if}
          <ol class="chips" aria-labelledby="{idp}-h">
            {#each shown as m (m.key)}
              <li class="chip" class:is-top={st === 'revealed' && m === S.best} class:is-pick={st === 'revealed' && m.key === pick}
                style:--dx="{m.dx}px" style:--dy="{m.dy}px">
                <button type="button" class="chip__btn" aria-disabled={st !== 'grouped' ? 'true' : undefined} onclick={() => onChip(m.key)}>
                  <q class="cq cq--md">{m.text}</q>
                  {#if st === 'revealed' && (m === S.best || m.key === pick)}
                    <span class="chip__badge">{(m === S.best ? 'crowd’s top' : '') + (m.key === pick ? (m === S.best ? ', your pick' : 'your pick') : '')}</span>
                  {/if}
                </button>
                {#if st === 'revealed'}{@render meter(m, S.X)}{/if}
              </li>
            {/each}
          </ol>
          {#if st === 'revealed'}<p class="note meter-axis"><span data-datum>{S.axis}</span></p>{/if}
        </div>
        <p class="lab__prompt">{prompt}</p>
        <div class="lab__btns">
          {#if st === 'loose'}
            <button type="button" class="btn" aria-disabled={mounted ? undefined : 'true'} onclick={group}>Group by idea</button>
          {:else if st === 'revealed'}
            <button type="button" class="btn btn--ghost" aria-disabled={mounted ? undefined : 'true'} onclick={scatter}>Scatter again</button>
          {/if}
          {#if st !== 'revealed'}<button type="button" class="linkish" onclick={() => reveal(null)}>Just show the ratings</button>{/if}
        </div>
        <p class="lab__out" bind:this={live} aria-live="polite" aria-atomic="true"></p>
      </div>
    </div>
  </div>
{/if}

<style>
  .lab { display: grid; gap: 1.25rem; }
  .lab--static { gap: var(--space-block); }
  .lab__fam { display: grid; gap: 1rem; }
  .lab__head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem 1.5rem; }
  .lab__seg { flex-wrap: nowrap; }
  .lab__seg .pill { padding-inline: 0.85em; }
  .lab__grid { display: grid; gap: var(--gap); align-items: start; }
  @media (min-width: 900px) { .lab__grid { grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); } }
  @media (min-width: 1024px) and (prefers-reduced-motion: no-preference) {
    :global(html.js) .lab__card { position: sticky; top: calc(var(--nav-offset) + 1.5rem); }
  }
  .lab__card .paper img { width: 100%; }

  /* the desk: a surface-2 tile; loose slips sit on it, the folder appears when grouped */
  .desk { background: var(--surface-2); border-radius: var(--r-tile); padding: clamp(1rem, 2.5vw, 2rem); display: grid; gap: 1rem; min-width: 0; }
  @media (min-width: 900px) { .desk { min-height: max(26rem, 48svh); align-content: start; } }
  .folder { display: grid; gap: 0.75rem; border-radius: 20px; padding: 0; transition: background-color var(--dur-state), padding var(--dur-state); }
  .desk[data-state='grouped'] .folder, .desk[data-state='revealed'] .folder {
    background: var(--surface); border: var(--hairline) solid var(--grid); padding: clamp(0.9rem, 2vw, 1.25rem);
  }
  .folder__tab { font-size: var(--fs-small); font-weight: 600; color: var(--ink); }
  .is-tabin .folder__tab { animation: tab-in 0.2s var(--ease-reveal); }
  @keyframes tab-in { from { opacity: 0; transform: translateY(6px); } }

  .chips { list-style: none; margin: 0; padding: 0; display: grid; gap: 0.6rem; }
  .desk[data-state='loose'] .chips { gap: 1.1rem 1.25rem; padding-block: 0.5rem; }
  @media (min-width: 560px) {
    .desk[data-state='loose'] .chips { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .desk[data-state='loose'] .chip:nth-child(odd) { justify-self: start; }
    .desk[data-state='loose'] .chip:nth-child(even) { justify-self: end; margin-top: 1.25rem; }
  }
  .chip {
    position: relative; min-width: 0; border-radius: 14px; background: var(--surface);
    border: var(--hairline) solid var(--grid);
  }
  .desk[data-state='loose'] .chip {
    left: var(--dx); top: var(--dy); max-width: 22rem;
    box-shadow: 0 6px 18px rgb(0 0 0 / 0.08);
  }
  @media (max-width: 559.98px) { .desk[data-state='loose'] .chip { left: calc(var(--dx) * 0.4); top: calc(var(--dy) * 0.4); } }
  .desk[data-state='grouped'] .chip, .desk[data-state='revealed'] .chip { background: var(--surface-2); border-color: transparent; }
  .chip.is-top { box-shadow: inset 0 0 0 2px var(--c-mark); }
  .chip.is-pick { box-shadow: inset 0 0 0 2px var(--c-you); }
  .chip.is-top.is-pick { box-shadow: inset 0 0 0 2px var(--c-mark), inset 0 0 0 4px var(--c-you); }
  .chip__btn {
    display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0.25rem 0.75rem;
    width: 100%; min-height: var(--target); padding: 0.75rem 1rem; text-align: left;
    background: none; border: 0; border-radius: 14px; color: var(--ink); cursor: pointer;
  }
  .chip__btn[aria-disabled='true'] { cursor: default; }
  .desk[data-state='loose'] .chip__btn { cursor: pointer; }
  .desk[data-state='grouped'] .chip__btn:hover { background: color-mix(in oklab, var(--ink) 6%, transparent); }
  div.chip__btn { cursor: default; }
  .chip__btn .cq { flex: 1 1 14rem; }
  .chip__badge { font-size: var(--fs-small); font-weight: 600; color: var(--ink); white-space: nowrap; }

  .meter { display: grid; grid-template-columns: minmax(0, 1fr) auto auto; align-items: center; gap: 0.25rem 0.75rem; padding: 0 1rem 0.8rem; font-size: var(--fs-chart); }
  .meter__track { position: relative; height: 14px; }
  .meter__track::before { content: ''; position: absolute; left: 0; right: 0; top: 50%; border-top: var(--hairline) solid var(--axis); }
  .meter__wh { position: absolute; top: 50%; height: 2px; margin-top: -1px; border-radius: 1px; background: var(--ink-2); }
  .meter__dot { position: absolute; top: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%;
                background: var(--ink); box-shadow: 0 0 0 2px var(--surface-2); }
  .is-top .meter__dot { background: var(--c-mark); }
  .meter__num { font-weight: 650; font-size: 0.9375rem; color: var(--ink); font-variant-numeric: tabular-nums; }
  .meter__votes { color: var(--ink-2); font-variant-numeric: tabular-nums; white-space: nowrap; }
  .is-anim .meter { animation: meter-in 0.25s var(--ease-reveal) 0.4s both; }
  .is-anim .meter__wh { animation: wh-grow 0.4s var(--ease-state) 0.55s both; }
  @keyframes meter-in { from { opacity: 0; } }
  @keyframes wh-grow { from { transform: scaleX(0); } }
  .meter-axis { color: var(--ink-2); }

  .lab__prompt { font-size: var(--fs-body); color: var(--ink); }
  .lab__btns { display: flex; flex-wrap: wrap; gap: 0.75rem 1rem; align-items: center; }
  .lab__btns:empty { display: none; }
  .lab__out { font-size: var(--fs-body); color: var(--ink); }
  .lab__out:empty { display: none; }
</style>
