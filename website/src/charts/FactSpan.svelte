<script lang="ts">
  // Island twin of Fact.astro: identical markup (plain text, data-fact for the digit lint).
  let { f }: { f: { id: string; display: string } } = $props();
</script>
<span class="fact" data-fact={f.id}>{f.display}</span>
