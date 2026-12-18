// s10 period chart behaviour (Ch3 plain rewrite, User 18 Dec; controls OV-59c). The chart is server-rendered in its
// final state (data-state="2": both "without COVID jokes" markers), which is what no-JS, reduced-motion and phone
// readers see, with every step text listed under it. Its one control is the COVID toggle (#s10-covid, state 2 <-> 0);
// the view pills and the steps' "Show ..." buttons are gone. At `full` (desktop, motion allowed, not an autosized
// frame) the scroll steps drive the states (0 every period, 1 the COVID year outlined, 2 without COVID jokes) and the
// text of the step that matches the chart is copied into the stage caption, because the step cards sit hidden under
// the sticky stage. Everywhere else the caption stays empty, so the steps read as plain text under the chart
// (WideScrolly hides them only once that caption is filled).
import { scene, scrollySteps, currentVariant } from '../../motion';
import { announce } from '../../utils/announce';

const SAY = [
  'Chart: every period, news jokes against ordinary captions with the same average score.',
  'Chart: the COVID year outlined.',
  'Chart: the markers show each period without COVID jokes.',
];

export function initPeriods(root: HTMLElement): void {
  const chart = root.querySelector<HTMLElement>('[data-periods]');
  const sceneEl = root.querySelector<HTMLElement>('[data-sticky-scene]');
  if (!chart || !sceneEl) return;
  const stepcap = root.querySelector<HTMLElement>('[data-stepcap]');
  const live = root.querySelector<HTMLElement>('#s10-live');
  const covidBtn = root.querySelector<HTMLButtonElement>('#s10-covid');
  const cards = Array.from(sceneEl.querySelectorAll<HTMLElement>('[data-step] .step__card'));
  // the stage caption is used only where WideScrolly hides the step cards under the sticky stage
  const capOn = () => currentVariant() === 'full' && document.documentElement.dataset.frame !== 'autosized';
  let lastCap = -1;

  const paintCap = (i: number) => {
    if (!stepcap) return;
    const k = capOn() && cards[i] ? i : -1;
    if (k === lastCap) return;
    lastCap = k;
    stepcap.replaceChildren(...(k >= 0 ? Array.from(cards[k].children).map((c) => c.cloneNode(true)) : []));
  };
  const apply = (i: number) => {
    chart.dataset.state = String(i);
    covidBtn?.setAttribute('aria-pressed', String(i === 2));
    paintCap(i);
  };
  covidBtn?.addEventListener('click', () => {
    const i = chart.dataset.state === '2' ? 0 : 2;
    apply(i);
    announce(live, SAY[i]);
  });

  scene(sceneEl, (v) => {
    // full: below the viewport, start on step 0 so the scroll tells the story in order
    apply(v === 'full' && sceneEl.getBoundingClientRect().top > innerHeight * 0.5 ? 0 : 2);
    return () => { stepcap?.replaceChildren(); lastCap = -1; };
  });
  scrollySteps(sceneEl, (e) => apply(e.index));
}
