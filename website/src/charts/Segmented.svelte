<script lang="ts">
  // Segmented pills (one row ABOVE the chart, AGENTS §9). aria-pressed buttons in role=group (one pattern
  // site-wide, not ARIA tabs: R5 s07). 44px. Labels are v1's button labels verbatim.
  let { label, options, value = $bindable(), onchange }:
    { label: string; options: { value: string | number; label: string }[]; value: string | number; onchange?: (v: string | number) => void } = $props();
</script>
<div class="seg" role="group" aria-label={label}>
  {#each options as o (o.value)}
    <button type="button" class="pill" aria-pressed={value === o.value} onclick={() => { value = o.value; onchange?.(o.value); }}>{o.label}</button>
  {/each}
</div>
