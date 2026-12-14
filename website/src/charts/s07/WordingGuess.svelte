<script lang="ts">
  // s07 "Your guess" controls (owner B4). v1 s07.js:191-199 + 497-520. Writes story.s07Guess (CoefPlot highlights
  // those rows). "Check my guess" grades the READER's picks (D17): a check or cross inside each pill says
  // whether the reader's choice for that habit agreed with the data; the v1 result sentence says the rest.
  import { onMount } from 'svelte';
  import { num } from '../../utils/format';
  import { announce } from '../../utils/announce';
  import { story, type S07Feature } from '../../state/story.svelte';

  type F = { id: string; display: string };
  let { keyFacts, wordLen }: { keyFacts: { surprisal: F; exclamation: F }; wordLen: number } = $props();
  const OPTS: { f: S07Feature; label: string }[] = [
    { f: 'exclamation', label: 'Exclamation marks' },
    { f: 'mean_word_len', label: 'Long words' },
    { f: 'surprisal', label: 'Unusual phrasing' },
  ];
  const RIGHT: Record<S07Feature, boolean> = { exclamation: true, surprisal: true, mean_word_len: false };
  let picked: Record<S07Feature, boolean> = $state({ exclamation: false, mean_word_len: false, surprisal: false });
  let checked = $state(false);
  let out: HTMLElement | undefined = $state();

  function check() {
    const picks = OPTS.filter((o) => picked[o.f]).map((o) => o.f);
    const hits = OPTS.filter((o) => picked[o.f] === RIGHT[o.f]).length;
    story.s07Guess = picks;
    checked = true;
    const msg = 'You matched the data on ' + hits + ' of 3. ' +
      'Exclamation marks: lower (' + keyFacts.exclamation.display + '). ' +
      'Unusual phrasing: lower (' + keyFacts.surprisal.display + '). ' +
      'Long words: not clearly (' + num(wordLen, 3, { sign: true }) + ' SD, if anything higher). ' +
      'All three are tiny; your picks are highlighted in the plot below.';
    announce(out, msg);
  }
  let ready = $state(false);   // SSR buttons say aria-disabled until hydrated (I3 M-11)
  onMount(() => { ready = true; });
  function toggle(f: S07Feature) {
    picked[f] = !picked[f];
    checked = false;
  }
</script>

<div class="guess__opts" role="group" aria-label="Writing habits">
  {#each OPTS as o (o.f)}
    {@const ok = picked[o.f] === RIGHT[o.f]}
    <button type="button" class="pill guess__pill" aria-pressed={picked[o.f]} onclick={() => toggle(o.f)}>
      {#if checked}
        <svg class="guess__mark" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
          {#if ok}<path d="M3 8.5 6.5 12 13 4.5" />{:else}<path d="M4 4l8 8M12 4l-8 8" />{/if}
        </svg>
      {/if}
      {o.label}
    </button>
  {/each}
</div>
<div class="guess__go">
  <button type="button" class="btn" aria-disabled={ready ? undefined : 'true'} onclick={check}>Check my guess</button>
  <a class="linkish" href="#s07-coef">Skip to the answer</a>
</div>
<p class="guess__out" bind:this={out} aria-live="polite" aria-atomic="true"></p>

<style>
  .guess__opts, .guess__go { display: flex; flex-wrap: wrap; gap: 0.6rem 0.75rem; align-items: center; }
  .guess__go { margin-top: 1rem; }
  .guess__mark { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
  .guess__out { margin-top: 1rem; color: var(--ink); max-width: var(--measure); }
  .guess__out:empty { display: none; }
</style>
