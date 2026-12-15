// Scene helpers (AGENTS §8 vocabulary). Every helper:
//  - takes a root element and returns a cleanup function (call it from $effect cleanup or astro:before-swap);
//  - builds inside gsap.matchMedia(root) so variants switch live and everything reverts on cleanup;
//  - sets initial hidden states from JS only, so no-JS and failed-JS pages show final content.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import { Flip } from 'gsap/Flip';
import { Q, type Variant, prefersReduced } from './env';
import { scrollToTarget } from './setup';

export type Cleanup = () => void;
type Build = (v: Variant, root: HTMLElement) => void | Cleanup;

/** Run build() once per active variant; reverts tweens, triggers and splits when the variant changes or on cleanup. */
export function scene(root: HTMLElement, build: Build): Cleanup {
  // An island can hydrate before Base.astro's setupMotion() runs: register here too (idempotent, browser only).
  gsap.registerPlugin(ScrollTrigger, Flip);
  const mm = gsap.matchMedia(root);
  mm.add(Q, (ctx) => {
    const c = ctx.conditions as Record<Variant, boolean>;
    const v: Variant = c.reduce ? 'reduce' : c.full ? 'full' : 'compact';
    root.dataset.motion = v;
    return build(v, root) || undefined;
  }, root);
  return () => mm.revert();
}

/** Rise-in reveal: [data-reveal] children rise 32px and fade in, batched. reduce: nothing (final state). */
export function revealBatch(root: HTMLElement, selector = '[data-reveal]'): Cleanup {
  return scene(root, (v) => {
    if (v === 'reduce') return;
    const els = gsap.utils.toArray<HTMLElement>(selector, root).filter((el) => el.getBoundingClientRect().top > innerHeight);
    if (!els.length) return; // never hide above-the-fold content
    gsap.set(els, { autoAlpha: 0, y: 32 });
    ScrollTrigger.batch(els, {
      start: 'top 88%', once: true,
      onEnter: (b) => gsap.to(b, { autoAlpha: 1, y: 0, duration: 0.9, stagger: 0.08, overwrite: true, clearProps: 'transform,visibility' }),
    });
  });
}

/** Masked line reveal for section headlines below the fold. Plain text only (§8 SplitText).
 *  D9: never splits an element that contains a .fact span (provenance and the digit lint depend on it).
 *  One-shot: split once AFTER fonts are ready (no autoSplit: a font-load re-split of an already reverted
 *  split threw "Cannot set properties of undefined (setting 'width')" on fast scrolls, B3 report), play,
 *  then revert to the original DOM. Cleanup kills the tween and trigger and reverts the split. */
export function maskedLines(el: HTMLElement): Cleanup {
  if (el.querySelector('.fact, [data-fact]')) return () => {};
  return scene(el, (v) => {
    if (v === 'reduce' || el.getBoundingClientRect().top < innerHeight) return;
    let split: SplitText | null = null;
    let tw: gsap.core.Tween | null = null;
    let dead = false;
    const done = () => { split?.revert(); split = null; };
    const go = () => {
      if (dead || !el.isConnected) return;
      split = SplitText.create(el, { type: 'lines', mask: 'lines', aria: 'auto' });
      tw = gsap.from(split.lines, {
        yPercent: 105, duration: 1, stagger: 0.08, ease: 'expo.out',
        scrollTrigger: { trigger: el, start: 'top 85%', once: true },
        onComplete: done,
      });
    };
    (document.fonts?.ready ?? Promise.resolve()).then(go, go);
    return () => { dead = true; tw?.scrollTrigger?.kill(); tw?.kill(); tw = null; done(); };
  });
}

/**
 * Lit paragraph (D9: colour, not opacity): <strong> phrases go from ink-2 to ink as the paragraph crosses
 * the viewport. Theme-safe: JS only toggles attributes, CSS owns the colours and the transition
 * (global.css: `.lit[data-lit-armed] strong:not([data-on])` = ink-2). GSAP cannot tween var() colours,
 * and resolved rgb() would go stale when the viewer switches theme. reduce / no-JS: fully lit (CSS default).
 */
export function litParagraph(p: HTMLElement): Cleanup {
  return scene(p, (v) => {
    const keys = Array.from(p.querySelectorAll<HTMLElement>('strong'));
    if (v === 'reduce' || !keys.length) return;
    const light = (progress: number) =>
      keys.forEach((k, i) => k.toggleAttribute('data-on', progress >= (i + 0.5) / keys.length));
    p.setAttribute('data-lit-armed', '');
    const st = ScrollTrigger.create({
      trigger: p, start: 'top 80%', end: 'bottom 45%',
      onUpdate: (self) => light(self.progress),
      onRefresh: (self) => light(self.progress),
    });
    return () => { st.kill(); p.removeAttribute('data-lit-armed'); keys.forEach((k) => k.removeAttribute('data-on')); };
  });
}

/** Scrubbed build inside a sticky scene: progress 0..1 of the tall section drives the timeline. */
export function scrubBuild(sceneEl: HTMLElement, make: (tl: gsap.core.Timeline, v: Variant) => void,
  { compactOnce = true } = {}): Cleanup {
  return scene(sceneEl, (v) => {
    if (v === 'reduce') return;
    const tl = gsap.timeline({ defaults: { ease: 'none' } });
    make(tl, v);
    ScrollTrigger.create(v === 'full'
      ? { trigger: sceneEl, start: 'top top', end: 'bottom bottom', scrub: 0.6, animation: tl }
      : { trigger: sceneEl, start: 'top 75%', once: compactOnce, animation: tl.timeScale(tl.duration() / 1.2 || 1) });
  });
}

/** Zoom and frame (s01): the paper card scales from full-bleed into its laid-out size. Final = no-JS layout. */
export function zoomFrame(sceneEl: HTMLElement, card: HTMLElement, after?: (tl: gsap.core.Timeline) => void): Cleanup {
  return scrubBuild(sceneEl, (tl, v) => {
    if (v !== 'full') { after?.(tl); return; }
    const r = card.getBoundingClientRect();
    const s = Math.max(innerWidth / r.width, innerHeight / r.height) * 0.98;
    tl.fromTo(card, { scale: s, clipPath: 'inset(8% 0% 8% 0% round 0px)' },
      { scale: 1, clipPath: 'inset(0% 0% 0% 0% round 28px)', duration: 1 });
    after?.(tl);
  });
}

export interface StepEvent { index: number; el: HTMLElement; direction: 1 | -1; instant: boolean }
/**
 * Scrollytelling: [data-step] blocks scroll over a sticky graphic (sticky only in 'full', via CSS
 * [data-motion="full"]). The active step is decided by ScrollTrigger onToggle at the 55% line.
 * compact/reduce: steps are plain stacked text; the stage's own pills drive the state (v1 behaviour).
 */
export function scrollySteps(sceneEl: HTMLElement, onStep: (e: StepEvent) => void,
  { line = '55%', scrollDriven = (v: Variant): boolean => v === 'full' }: { line?: string; scrollDriven?: (v: Variant) => boolean } = {}): Cleanup {
  return scene(sceneEl, (v) => {
    if (!scrollDriven(v)) return;
    const steps = gsap.utils.toArray<HTMLElement>('[data-step]', sceneEl);
    let current = -1;
    const set = (i: number, dir: 1 | -1) => {
      if (i === current) return;
      current = i;
      steps.forEach((s, k) => s.toggleAttribute('data-active', k === i));
      onStep({ index: i, el: steps[i], direction: dir, instant: v === 'reduce' });
    };
    steps.forEach((el, i) => ScrollTrigger.create({
      trigger: el, start: `top ${line}`, end: `bottom ${line}`,
      onToggle: (st) => { if (st.isActive) set(i, st.direction as 1 | -1); },
    }));
    // jumps (nav links, scroll back above the scene) re-sync: before the first step -> step 0
    ScrollTrigger.create({ trigger: sceneEl, start: 'top bottom', end: 'bottom top',
      onLeaveBack: () => set(0, -1), onEnter: () => { if (current < 0) set(0, 1); } });
  });
}

/** Regroup with Flip (s07 families, re-sorts): record, mutate the DOM/classes, animate. reduce: instant. */
export function regroup(targets: gsap.DOMTarget, mutate: () => void, vars: Flip.FromToVars = {}): Promise<void> {
  if (prefersReduced()) { mutate(); return Promise.resolve(); }
  const state = Flip.getState(targets);
  mutate();
  const n = gsap.utils.toArray(targets).length;
  return new Promise((res) => {
    Flip.from(state, { duration: 0.5, ease: 'power2.inOut', absolute: true, nested: true,
      stagger: Math.min(0.06, 0.8 / Math.max(1, n)), onComplete: res, ...vars });
  });
}

/**
 * Horizontal track (s09, the 22 drawings): full = the tall scene holds a sticky stage, the track
 * translates by scroll progress; keyboard focus on an off-screen tile scrolls the page to it.
 * compact/reduce = native horizontal scroller with scroll-snap (the no-JS markup), untouched.
 */
export function horizontalTrack(sceneEl: HTMLElement, track: HTMLElement): Cleanup {
  return scene(sceneEl, (v) => {
    if (v !== 'full') return;
    const dist = () => Math.max(0, track.scrollWidth - track.parentElement!.clientWidth);
    sceneEl.style.setProperty('--track-dist', `${dist()}px`); // CSS: height: calc(100svh + var(--track-dist))
    const tw = gsap.to(track, { x: () => -dist(), ease: 'none',
      scrollTrigger: { trigger: sceneEl, start: 'top top', end: 'bottom bottom', scrub: 0.6, invalidateOnRefresh: true,
        onRefresh: () => sceneEl.style.setProperty('--track-dist', `${dist()}px`) } });
    const onFocus = (e: FocusEvent) => {
      const tile = (e.target as HTMLElement).closest<HTMLElement>('[data-tile]');
      const st = tw.scrollTrigger;
      if (!tile || !st) return;
      const p = Math.min(1, Math.max(0, (tile.offsetLeft - track.parentElement!.clientWidth / 3) / (dist() || 1)));
      scrollToTarget(st.start + p * (st.end - st.start), { immediate: true });
    };
    sceneEl.addEventListener('focusin', onFocus);
    sceneEl.classList.add('is-track');
    return () => { sceneEl.removeEventListener('focusin', onFocus); sceneEl.classList.remove('is-track'); sceneEl.style.removeProperty('--track-dist'); };
  });
}
