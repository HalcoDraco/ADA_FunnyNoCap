// s10 period chart behaviour (Ch3 plain rewrite, User 18 Dec). The chart is server-rendered in its final state
// (data-state="2": both "without COVID jokes" markers), which is what no-JS, reduced-motion and phone readers see,
// with every step text listed under it. Every state is reachable by a button: the pills in the figure and the
// "Show ..." button of each step. At `full` (desktop, motion allowed) the scroll steps drive the same states and
// the active step's text is cloned into the stage caption (WideScrolly contract).
import { scene, scrollySteps, prefersReduced, currentVariant } from '../../motion';
import { announce } from '../../utils/announce';

const SAY = [
  'Chart: every period, news jokes against ordinary captions with the same average score.',
  'Chart: the COVID year highlighted.',
  'Chart: the markers show each period without COVID jokes.',
];

export function initPeriods(root: HTMLElement): void {
  const chart = root.querySelector<HTMLElement>('[data-periods]');
  const sceneEl = root.querySelector<HTMLElement>('[data-sticky-scene]');
  if (!chart || !sceneEl) return;
  const stepcap = root.querySelector<HTMLElement>('[data-stepcap]');
  const live = root.querySelector<HTMLElement>('#s10-live');
  const pills = Array.from(root.querySelectorAll<HTMLButtonElement>('[data-pstate]'));
  const cards = Array.from(sceneEl.querySelectorAll<HTMLElement>('[data-step] .step__card'));
  let lastCap = -1;

  const fillCap = (i: number) => {
    if (!stepcap || currentVariant() !== 'full' || i === lastCap || !cards[i]) return;
    lastCap = i;
    // the text only: the pills above the chart already reach every state
    stepcap.replaceChildren(...Array.from(cards[i].children).filter((c) => !c.matches('button')).map((c) => c.cloneNode(true)));
  };
  const apply = (i: number) => {
    chart.dataset.state = String(i);
    pills.forEach((b) => b.setAttribute('aria-pressed', String(Number(b.dataset.pstate) === i)));
    fillCap(i);
  };
  const choose = (i: number, scrollTo: boolean) => {
    apply(i);
    if (scrollTo && currentVariant() !== 'full') root.querySelector('.s10-stage')?.scrollIntoView({ behavior: prefersReduced() ? 'auto' : 'smooth', block: 'start' });
    announce(live, SAY[i] || '');
  };
  pills.forEach((b) => b.addEventListener('click', () => choose(Number(b.dataset.pstate), false)));
  sceneEl.querySelectorAll<HTMLElement>('[data-step] [data-go]').forEach((b) => b.addEventListener('click', () => choose(Number(b.dataset.go), true)));

  scene(sceneEl, (v) => {
    if (v === 'full') {
      lastCap = -1;
      // below the viewport: start on step 0 so the scroll tells the story in order
      apply(sceneEl.getBoundingClientRect().top > innerHeight * 0.5 ? 0 : 2);
      return () => { stepcap?.replaceChildren(); lastCap = -1; };
    }
    stepcap?.replaceChildren();
    lastCap = -1;
    apply(2);
  });
  scrollySteps(sceneEl, (e) => apply(e.index));
}
