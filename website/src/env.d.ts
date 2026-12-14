// Typing for the custom client:near directive (src/motion/client-near.ts, registered in astro.config.mjs).
declare module 'astro' {
  interface AstroClientDirectives {
    'client:near'?: boolean | { margin?: number | `${number}px` };
  }
}
export {};
