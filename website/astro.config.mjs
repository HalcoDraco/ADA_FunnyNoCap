// Astro config for the v2 data story (owner: B1). Plan: V1/v2/plan/T1_astro.md §2; decisions D5, D6, D8a.
// The default build is for the claude.ai artifact: base '/', then scripts/relativize.mjs makes every
// reference relative (see package.json "build"). For a GitHub Pages sub-path set BASE_PATH (and SITE_URL)
// and use `npm run build:pages`; relativize skips itself when BASE_PATH is not '/'.
import { defineConfig } from 'astro/config';
import svelte from '@astrojs/svelte';
import tailwindcss from '@tailwindcss/vite';

/** client:near: IntersectionObserver with root: document + scroll fallback (src/motion/client-near.ts, D8a). */
const clientNear = {
  name: 'client-near',
  hooks: {
    'astro:config:setup': ({ addClientDirective }) =>
      addClientDirective({ name: 'near', entrypoint: './src/motion/client-near.ts' }),
  },
};

export default defineConfig({
  site: process.env.SITE_URL || undefined,
  base: process.env.BASE_PATH || '/', // never './' (Astro 7.5.1 emits "/./assets", T1 §7.1)
  output: 'static',
  compressHTML: true,
  trailingSlash: 'ignore',
  // claude.ai refuses file paths that start with "_", so no "_astro/" (BRIEF, D5)
  build: { assets: 'assets' },
  // WebP only (D6): components call <Image format="webp"> / getImage({format:'webp'}); never <Picture>, never AVIF.
  // responsiveStyles off: no injected global image CSS, cartoons are sized by our own CSS.
  image: { responsiveStyles: false },
  integrations: [svelte(), clientNear],
  vite: {
    plugins: [tailwindcss()],
    // Relative URLs inside built JS (dynamic-import preload helper) and CSS (T1 §0.2, tested).
    experimental: {
      renderBuiltUrl: (_file, { hostType }) => (hostType === 'js' || hostType === 'css' ? { relative: true } : undefined),
    },
  },
});
