<script lang="ts">
  // Vote composition (not funny / somewhat / funny): one 100% stacked HTML bar, teal ramp (D10), 2px gaps,
  // labelled with words (never colour alone). Screen readers get one sentence with the counts (v1 s00.js:106).
  // D25 I-2: data-datum only on the leaf elements that hold numbers (the sr sentence, each key count).
  import { num } from '../utils/format';
  let {
    n1,
    n2,
    n3,
    words = true,
    grow = false,
  }: { n1: number; n2: number; n3: number; words?: boolean; grow?: boolean } = $props();
  const tot = $derived(n1 + n2 + n3 || 1);
  const sr = $derived(`${num(n1)} not funny, ${num(n2)} somewhat funny, ${num(n3)} funny`);
</script>

<div class="votebar">
  <span class="sr-only" data-datum>{sr}</span>
  <div class="stack-bar" class:votebar--grow={grow} aria-hidden="true">
    <span class="bg-vote-1" style:flex-grow={n1 / tot}></span><span class="bg-vote-2" style:flex-grow={n2 / tot}
    ></span><span class="bg-vote-3" style:flex-grow={n3 / tot}></span>
  </div>
  {#if words}
    <ul class="key" aria-hidden="true">
      <li><span class="sw text-vote-1"></span>not funny <span data-datum>{num(n1)}</span></li>
      <li><span class="sw text-vote-2"></span>somewhat <span data-datum>{num(n2)}</span></li>
      <li><span class="sw text-vote-3"></span>funny <span data-datum>{num(n3)}</span></li>
    </ul>
  {/if}
</div>

<style>
  .votebar {
    display: grid;
    gap: 0.45rem;
  }
  .votebar .key {
    color: var(--ink);
  }
  .stack-bar > span {
    flex-basis: 0;
  }
</style>
