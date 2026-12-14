// Motion bootstrap (AGENTS §8 "Setup"), made frame-safe for the claude.ai artifact iframe.
// Call setupMotion() once from Base.astro. Nothing runs on import.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import { Flip } from 'gsap/Flip';
import { DrawSVGPlugin } from 'gsap/DrawSVGPlugin';
import Lenis from 'lenis';
import { prefersReduced } from './env';

export type SmoothMode = 'auto' | 'on' | 'off';
export interface MotionHandle {
  lenis(): Lenis | null;
  scrollTo(target: Element | string | number, opts?: { immediate?: boolean }): void;
  refresh(): void;
  destroy(): void;
}

let handle: MotionHandle | null = null;
let lenis: Lenis | null = null;
let tick: ((time: number) => void) | null = null;
let refreshTimer = 0;

/** Debounced ScrollTrigger.refresh(); call after any late layout change (island hydration, image, toggle). */
export function requestRefresh(delay = 150): void {
  if (typeof window === 'undefined') return;
  clearTimeout(refreshTimer);
  refreshTimer = window.setTimeout(() => ScrollTrigger.refresh(), delay);
}

export function getLenis(): Lenis | null { return lenis; }

function startLenis(): void {
  if (lenis) return;
  lenis = new Lenis({ lerp: 0.1, anchors: false, autoRaf: false });
  lenis.on('scroll', ScrollTrigger.update);
  tick = (time) => lenis?.raf(time * 1000);
  gsap.ticker.add(tick);
  gsap.ticker.lagSmoothing(0);
  document.documentElement.dataset.smooth = 'lenis';
}

function stopLenis(): void {
  if (!lenis) return;
  if (tick) gsap.ticker.remove(tick);
  lenis.destroy();
  lenis = null; tick = null;
  gsap.ticker.lagSmoothing(500, 33);
  document.documentElement.dataset.smooth = 'native';
}

/** Same-page anchors: nav offset, open a closed <details>, move focus for keyboard and screen-reader users. */
function onAnchorClick(e: MouseEvent): void {
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = (e.target as Element | null)?.closest?.('a[href^="#"]') as HTMLAnchorElement | null;
  if (!a || a.hasAttribute('data-no-scroll')) return;
  const id = decodeURIComponent(a.getAttribute('href')!.slice(1));
  const target = id ? document.getElementById(id) : null;
  if (!target) return;
  if (target instanceof HTMLDetailsElement) target.open = true;
  e.preventDefault();
  scrollToTarget(target);
  if (!target.hasAttribute('tabindex') && !/^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(target.tagName)) target.setAttribute('tabindex', '-1');
  target.focus({ preventScroll: true });
  try { history.replaceState(null, '', '#' + id); } catch { /* sandboxed frame: ignore */ }
}

export function scrollToTarget(target: Element | string | number, { immediate = false } = {}): void {
  const el = typeof target === 'string' ? document.querySelector(target) : target;
  if (el == null) return;
  const instant = immediate || prefersReduced();
  // Nav offset comes from CSS `html { scroll-padding-top: calc(var(--nav-offset) + 1rem) }`: Lenis.scrollTo(element) and
  // scrollIntoView() both honour it (lenis.mjs:886-889), so no JS offset (adding one doubled it in test).
  if (lenis) { lenis.scrollTo(el as HTMLElement | number, { immediate: instant }); return; }
  if (typeof el === 'number') window.scrollTo({ top: el, behavior: instant ? 'auto' : 'smooth' });
  else el.scrollIntoView({ block: 'start', behavior: instant ? 'auto' : 'smooth' });
}

/**
 * smooth: 'auto' = Lenis on fine pointers with motion allowed (also inside the artifact iframe:
 * tested, see v2/plan/T3_motion.md §2); 'off' = native scroll everywhere (the documented fallback).
 * Override at runtime with <html data-smooth-mode="off"> or ?smooth=off for testing.
 */
export function setupMotion({ smooth = 'auto' as SmoothMode } = {}): MotionHandle {
  if (handle) return handle;
  gsap.registerPlugin(ScrollTrigger, SplitText, Flip, DrawSVGPlugin);
  ScrollTrigger.config({ ignoreMobileResize: true });
  gsap.defaults({ ease: 'power3.out', duration: 0.8 });

  const html = document.documentElement;
  let mode: SmoothMode = smooth;
  const forced = html.dataset.smoothMode || new URLSearchParams(location.search).get('smooth');
  if (forced === 'on' || forced === 'off') mode = forced;
  // Guard (W3 G2 I1): a viewer that sizes the iframe to its content has nothing to scroll inside the
  // frame, so svh-tall sticky scenes would feed back into the frame height. Go static instead.
  if (innerHeight > 2.5 * (screen.availHeight || 900)) { mode = 'off'; html.dataset.frame = 'autosized'; }

  // Lenis follows the media query live: on only when motion is allowed and the pointer is fine.
  const mq = window.matchMedia('(prefers-reduced-motion: no-preference) and (pointer: fine)');
  const sync = () => {
    const want = mode === 'on' || (mode === 'auto' && mq.matches);
    want ? startLenis() : stopLenis();
    ScrollTrigger.refresh();
  };
  sync();
  mq.addEventListener?.('change', sync);
  document.addEventListener('click', onAnchorClick);
  document.fonts?.ready.then(() => ScrollTrigger.refresh());
  window.addEventListener('load', () => requestRefresh(0), { once: true });
  html.classList.add('motion-ready');

  handle = {
    lenis: () => lenis,
    scrollTo: scrollToTarget,
    refresh: () => requestRefresh(),
    destroy() {
      mq.removeEventListener?.('change', sync);
      document.removeEventListener('click', onAnchorClick);
      stopLenis();
      ScrollTrigger.getAll().forEach((t) => t.kill());
      handle = null;
    },
  };
  return handle;
}
