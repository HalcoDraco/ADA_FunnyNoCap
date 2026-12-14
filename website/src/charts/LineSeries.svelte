<script lang="ts">
  // 2px line in an inner <svg viewBox="0 0 100 100" preserveAspectRatio="none"> so % coordinates work for
  // paths; non-scaling-stroke keeps it 2px. Points: [x%, y%]. Never connect what v1 did not (I1 I13: no s10 trend line).
  const STROKE = { you: 'stroke-you', topical: 'stroke-topical', tfidf: 'stroke-tfidf', minilm: 'stroke-minilm', uniform: 'stroke-uniform', context: 'stroke-context', ink: 'stroke-ink', coin: 'stroke-coin' } as const;
  const AREA = { you: 'fill-you', topical: 'fill-topical', tfidf: 'fill-tfidf', minilm: 'fill-minilm', uniform: 'fill-uniform', context: 'fill-context', ink: 'fill-ink', coin: 'fill-context' } as const;
  let { pts, tone = 'ink', dashed = false, posthoc = false, area = false }:
    { pts: [number, number][]; tone?: keyof typeof STROKE; dashed?: boolean; posthoc?: boolean; area?: boolean } = $props();
  const d = $derived(pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x},${y}`).join(''));
  const a = $derived(pts.length ? `${d}L${pts[pts.length - 1][0]},100L${pts[0][0]},100Z` : '');
</script>
<svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%" aria-hidden="true" style="overflow:visible">
  {#if area}<path d={a} class={AREA[tone]} style="opacity:.1" />{/if}
  <path {d} class="series-line {STROKE[tone]}" class:coin-line={dashed} class:ph-stroke={posthoc} />
</svg>
