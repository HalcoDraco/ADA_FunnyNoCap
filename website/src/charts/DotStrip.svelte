<script lang="ts">
  // 1-D dot strip / beeswarm with PRECOMPUTED positions (layout.ts beeswarm at build time). x in %, dy in px
  // around the band centre yc (%). One focusable group with roving selection (R5 G5, v1 NOTES §7):
  // ←/→ previous/next, Home/End, PageUp/PageDown ±10; pointer = nearest point within 24px (no Delaunay, I3 M-4).
  const FILL = { you: 'fill-you', uniform: 'fill-uniform', adaptive: 'fill-adaptive', topical: 'fill-topical', tfidf: 'fill-tfidf', minilm: 'fill-minilm', context: 'fill-context', ink: 'fill-ink' } as const;
  type Pt = { id: string | number; x: number; dy: number; tone: keyof typeof FILL; hollow?: boolean; ring?: boolean };
  let { points, yc = 50, r = 4, label, selected = $bindable(-1), onselect, valuetext }:
    { points: Pt[]; yc?: number; r?: number; label: string; selected?: number; onselect?: (i: number) => void; valuetext?: (i: number) => string } = $props();
  let area: SVGRectElement;
  const order = $derived(points.map((p, i) => i).sort((a, b) => points[a].x - points[b].x));
  function pick(i: number) { selected = i; onselect?.(i); }
  function key(e: KeyboardEvent) {
    const k = order.indexOf(selected); let n = k;
    if (e.key === 'ArrowRight') n = k + 1; else if (e.key === 'ArrowLeft') n = k - 1;
    else if (e.key === 'PageUp') n = k + 10; else if (e.key === 'PageDown') n = k - 10;
    else if (e.key === 'Home') n = 0; else if (e.key === 'End') n = order.length - 1; else return;
    e.preventDefault(); pick(order[Math.max(0, Math.min(order.length - 1, n < 0 && k < 0 ? 0 : n))]);
  }
  function near(e: PointerEvent) {
    const b = area.getBoundingClientRect(); let best = -1, bd = 24 * 24;
    points.forEach((p, i) => {
      const dx = (p.x / 100) * b.width - (e.clientX - b.left), dy = (yc / 100) * b.height + p.dy - (e.clientY - b.top);
      const d = dx * dx + dy * dy; if (d < bd) { bd = d; best = i; }
    });
    if (best >= 0 && (e.pointerType === 'mouse' ? true : e.type === 'pointerdown')) pick(best);
  }
</script>
<g aria-hidden="true">
  {#each points as p, i (p.id)}
    <circle class="dot {FILL[p.tone]}" class:dot--hollow={p.hollow} cx="{p.x}%" cy="{yc}%" r={r}
      style:stroke={p.hollow ? `var(--c-${p.tone === 'ink' ? 'mark' : p.tone})` : null} style:transform={`translateY(${p.dy}px)`} />
  {/each}
  {#each points as p (p.id)}{#if p.ring}<circle class="reaper-ring" cx="{p.x}%" cy="{yc}%" r={r + 4} style:transform={`translateY(${p.dy}px)`} />{/if}{/each}
  {#if selected >= 0}<circle class="focus-ring" cx="{points[selected].x}%" cy="{yc}%" r={r + 6} style:transform={`translateY(${points[selected].dy}px)`} />{/if}
</g>
<rect bind:this={area} class="hitlayer" width="100%" height="100%" tabindex="0" role="slider" aria-label={label}
  aria-valuemin={0} aria-valuemax={points.length - 1} aria-valuenow={selected < 0 ? 0 : selected}
  aria-valuetext={selected >= 0 && valuetext ? valuetext(selected) : 'none selected'}
  onkeydown={key} onpointermove={near} onpointerdown={near} />
