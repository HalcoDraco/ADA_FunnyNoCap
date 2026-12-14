<script lang="ts">
  // Island twin of Fact.astro: identical markup, so the one delegated popover listener serves both.
  let { f }: { f: { id: string; display: string } } = $props();
</script>
<span class="fact" data-fact={f.id} tabindex="-1">{f.display}</span>
