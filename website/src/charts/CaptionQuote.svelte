<script lang="ts">
  let { text, size = 'md' }: { text: string; size?: 'sm' | 'md' | 'lg' } = $props();
</script>
<q class="cq cq--{size}">{text}</q>
