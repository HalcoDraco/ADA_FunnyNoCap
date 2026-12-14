<script lang="ts">
  // HTML tick labels positioned in %. 3-6 ticks, tabular figures, ink-2, 13px (X1 §5.2).
  // D25 I-2: data-datum sits on each tick label (the element holding the number), never on the container.
  // D25 I-3: below ~440px of plot width, alternate ticks (odd index, never the first or last) are hidden by a
  // container query in global.css (.plot is the inline-size container), so labels never collide at 390px.
  type Tick = { v: number; pos: number; label: string };
  let { orient, ticks, title }: { orient: 'x' | 'y'; ticks: Tick[]; title?: string } = $props();
</script>

<div class={orient === 'x' ? 'plot__x' : 'plot__y'} aria-hidden="true">
  {#each ticks as t, i (t.v)}
    {#if orient === 'x'}
      <span
        class="tick"
        class:tick--start={i === 0 && t.pos <= 2}
        class:tick--end={i === ticks.length - 1 && t.pos >= 98}
        class:tick--alt={i % 2 === 1 && i !== ticks.length - 1}
        style:left="{t.pos}%"
        data-datum>{t.label}</span
      >
    {:else}
      <span class="tick" class:tick--alt={i % 2 === 1 && i !== ticks.length - 1} style:top="{t.pos}%" data-datum
        >{t.label}</span
      >
    {/if}
  {/each}
  {#if title}<span class="axis-title" style="position:absolute;right:0;top:1.7rem">{title}</span>{/if}
</div>
