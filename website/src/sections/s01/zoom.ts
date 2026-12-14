// s01 zoom-and-frame (D17, X2 card s01, R4 A2), built on the shared scrubBuild helper (src/motion).
// full variant only (>=1024 px, motion allowed, sticky stage): progress 0 = a white sheet fills the card's region
// of the black stage (full height, left of the text column, above the credit) with drawing 636 centred on it;
// scrolling folds the sheet (clip-path inset, same number of values at both ends) into the paper card's own rect
// while the card slides and shrinks into its seat (scale >= 1, never above the 720 px source). The h2, Lead and
// credit are never hidden or covered (opacity 1, on black from frame 0); the text rises 24px with the fold.
// The cartoon is never clipped or tinted: the clip is on the sheet, the transform on the .paper card.
// compact / reduce / no-JS: nothing runs; the CSS layout is the final frame.
import { setupMotion, scrubBuild, requestRefresh, type Cleanup } from '../../motion';

export function initZoom(): void {
  // Section scripts can run before Base's bootstrap; setupMotion() is idempotent (registers the plugins once).
  setupMotion();
  const scene = document.querySelector<HTMLElement>('[data-s01-scene]');
  const stage = scene?.querySelector<HTMLElement>('[data-s01-stage]');
  const sheet = scene?.querySelector<HTMLElement>('[data-s01-sheet]');
  const card = scene?.querySelector<HTMLElement>('[data-s01-card] .paper');
  const cap = scene?.querySelector<HTMLElement>('[data-s01-card] .cartoon__cap');
  const text = scene?.querySelector<HTMLElement>('[data-s01-text]');
  const img = card?.querySelector('img');
  if (!scene || !stage || !sheet || !card || !text || !img) return;

  let off: Cleanup = () => {};
  const build = () => {
    off();
    off = scrubBuild(scene, (tl, v) => {
      if (v !== 'full' || document.documentElement.dataset.frame === 'autosized') return;
      if (getComputedStyle(stage).position !== 'sticky') return;
      const st = stage.getBoundingClientRect();
      const pr = card.getBoundingClientRect();
      if (!pr.width || !st.height) return;
      // Coordinator decision (AGENTS §2.6/§8: never hide content): the h2, Lead and credit stay readable at
      // every scroll position. So the white sheet starts over the card's region only (full stage height, left
      // of the text column, above the credit line), never under the light cinema text, and folds into the card.
      const tr = text.getBoundingClientRect();
      const cr = cap?.getBoundingClientRect();
      const reg = { left: st.left, top: st.top, right: Math.min(st.right, tr.left - 32), bottom: Math.min(st.bottom, (cr?.top ?? st.bottom) - 12) };
      const rw = reg.right - reg.left, rh = reg.bottom - reg.top;
      if (rw <= pr.width || rh <= pr.height) return; // no room for a zoom: keep the static final frame
      // start scale: fill most of the region, never above the 720 px source (no upscaling)
      const natural = img.naturalWidth || 720;
      const imgW = img.getBoundingClientRect().width || pr.width;
      const s0 = Math.max(1, Math.min(natural / imgW, (rh * 0.92) / pr.height, (rw * 0.92) / pr.width));
      const dx = reg.left + rw / 2 - (pr.left + pr.width / 2);
      const dy = reg.top + rh / 2 - (pr.top + pr.height / 2);
      const px = (n: number) => `${Math.round(n)}px`;
      const from = [0, st.right - reg.right, st.bottom - reg.bottom, 0].map(px);
      const to = [pr.top - st.top, st.right - pr.right, st.bottom - pr.bottom, pr.left - st.left].map(px);
      tl.set(sheet, { visibility: 'visible' }, 0)
        .fromTo(sheet, { clipPath: `inset(${from.join(' ')} round 0px)` },
          { clipPath: `inset(${to.join(' ')} round 12px)`, duration: 0.7 }, 0)
        .fromTo(card, { x: dx, y: dy, scale: s0, transformOrigin: '50% 50%' }, { x: 0, y: 0, scale: 1, duration: 0.7 }, 0)
        // the text only rises 24px into place, in step with the fold; opacity stays 1
        .fromTo(text, { y: 24 }, { y: 0, duration: 0.7 }, 0);
      tl.set(sheet, { visibility: 'hidden' }, 0.72).to({}, { duration: 0.28 }); // hold the final frame
    });
  };
  build();
  // geometry is measured at build time: rebuild after a resize (debounced) and once fonts have settled
  let t = 0;
  addEventListener('resize', () => {
    clearTimeout(t);
    t = window.setTimeout(() => { build(); requestRefresh(); }, 200);
  });
  document.fonts?.ready.then(() => { build(); requestRefresh(); });
}
