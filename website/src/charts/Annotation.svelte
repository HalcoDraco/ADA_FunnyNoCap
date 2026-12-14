<script lang="ts">
  // Direct label / annotation in the HTML overlay, at (x%, y%). Text = a verbatim story fragment, a fact
  // (FactSpan) or data (v1 labels such as "Reaper"). NEVER a typed number (I3 M-13).
  // anchor: where the label sits relative to the point. key: optional swatch matching the mark.
  import type { Snippet } from 'svelte';
  let { x, y, anchor = 'right', muted = false, children }:
    { x: number; y: number; anchor?: 'right' | 'left' | 'above' | 'below'; muted?: boolean; children: Snippet } = $props();
  const T = { right: 'translate(10px,-50%)', left: 'translate(calc(-100% - 10px),-50%)', above: 'translate(-50%,calc(-100% - 10px))', below: 'translate(-50%,10px)' };
</script>
<span class="dl" class:dl--muted={muted} style:left="{x}%" style:top="{y}%" style:transform={T[anchor]}>{@render children()}</span>
