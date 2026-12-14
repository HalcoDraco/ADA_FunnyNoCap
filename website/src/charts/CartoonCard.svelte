<script lang="ts">
  // Island twin of CartoonCard.astro. Props come from utils/cartoons.ts cartoonProps() in the section.
  import type { CartoonProps } from '../utils/cartoons';
  let { c, thumb = false, eager = false }: { c: CartoonProps; thumb?: boolean; eager?: boolean } = $props();
</script>
<figure class="cartoon" class:cartoon--thumb={thumb}>
  <div class="paper"><img src={c.src} srcset={c.srcset} sizes={c.sizes} width={c.width} height={c.height} alt={c.alt} loading={eager ? 'eager' : 'lazy'} decoding="async" /></div>
  <figcaption class="cartoon__cap"><span class="paper-credit" data-datum>{thumb ? c.label : c.credit}</span></figcaption>
</figure>
