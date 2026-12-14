<script lang="ts">
  // Estimate + interval (CI, Clopper-Pearson, ±2 SE ...). x/lo/hi/y in %. `tone` = a ROLE (D10), never a hex.
  // hollow = not significant / expected; posthoc = dotted whisker (+ a badge in HTML next to the figure).
  const FILL = { you: 'fill-you', model: 'fill-model', topical: 'fill-topical', tfidf: 'fill-tfidf', minilm: 'fill-minilm', uniform: 'fill-uniform', context: 'fill-context', ink: 'fill-ink' } as const;
  const STROKE = { you: 'stroke-you', model: 'stroke-model', topical: 'stroke-topical', tfidf: 'stroke-tfidf', minilm: 'stroke-minilm', uniform: 'stroke-uniform', context: 'stroke-context', ink: 'stroke-ink' } as const;
  type Tone = keyof typeof FILL;
  let { x, lo, hi, y, tone = 'ink', r = 5, hollow = false, posthoc = false, focused = false }:
    { x: number; lo?: number; hi?: number; y: number; tone?: Tone; r?: number; hollow?: boolean; posthoc?: boolean; focused?: boolean } = $props();
</script>
<g aria-hidden="true">
  {#if lo != null && hi != null}
    <line class="whisker {STROKE[tone]}" class:ph-stroke={posthoc} x1="{lo}%" x2="{hi}%" y1="{y}%" y2="{y}%" />
  {/if}
  <circle class="dot {FILL[tone]} {STROKE[tone]}" class:dot--hollow={hollow} cx="{x}%" cy="{y}%" r={r} style:stroke={hollow ? null : 'var(--surface)'} />
  {#if focused}<circle class="focus-ring" cx="{x}%" cy="{y}%" r={r + 5} />{/if}
</g>
