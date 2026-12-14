<script lang="ts">
  // Horizontal HTML % bar with label and ONE value at the end (dataviz: a bar's end label is one number).
  // value is a display string (fact or CW.num port), never typed. tone = ROLE bg class name.
  import type { Snippet } from 'svelte';
  let { label, pct, value, tone = 'bg-context', posthoc = false }:
    { label: Snippet | string; pct: number; value?: Snippet | string; tone?: string; posthoc?: boolean } = $props();
</script>
<div class="bar-row">
  <span class="bar-row__label">{#if typeof label === 'string'}{label}{:else}{@render label()}{/if}</span>
  <span class="bar-row__track"><span class="bar-row__bar {tone}" style:width="{Math.max(0, Math.min(100, pct))}%"
    style:outline={posthoc ? '1.5px dotted var(--ink-2)' : null}></span></span>
  <span class="bar-row__value">{#if value}{#if typeof value === 'string'}{value}{:else}{@render value()}{/if}{/if}</span>
</div>
