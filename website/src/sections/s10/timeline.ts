// s10 behaviour (owner B5): port of v1 s10.js applyState / setCovid / show / initFinalists on top of the
// server-rendered timeline. Every state is reachable by a button (view pills, COVID toggle, step buttons, D24);
// at `full` the scroll steps drive the same states. ext_timeline is loaded lazily, only for the readout.
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { scrollySteps, prefersReduced, currentVariant, requestRefresh } from '../../motion';
import { announce } from '../../utils/announce';
import { loadData } from '../../utils/data';
import { num } from '../../utils/format';

type C = { contest: number; deadline: string; regime: string; topical_pct: number; covid_pct: number; q3_gap_pp: number | null; q3_se_pp: number | null };
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const dlabel = (s: string) => { const p = s.split('-'); return MON[+p[1] - 1] + ' ' + +p[2] + ', ' + p[0]; };
const dt = (s: string) => { const p = s.split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2]); };
const pp = (x: number, dp = 2) => num(x, dp, { sign: true, unit: ' pp' });

export function initTimeline(root: HTMLElement): void {
  const tl = root.querySelector<HTMLElement>('#s10-tl');
  const scene = root.querySelector<HTMLElement>('[data-sticky-scene]');
  if (!tl || !scene) return;
  const plot = tl.querySelector<HTMLElement>('.s10-tl__plot')!;
  const readout = root.querySelector<HTMLElement>('#s10-readout');
  const live = root.querySelector<HTMLElement>('#s10-live');
  const covidBtn = root.querySelector<HTMLButtonElement>('#s10-covid')!;
  const views = Array.from(root.querySelectorAll<HTMLButtonElement>('[data-view]'));
  const stepcap = root.querySelector<HTMLElement>('[data-stepcap]');
  const scroller = root.querySelector<HTMLElement>('#s10-scroll');
  const swipe = root.querySelector<HTMLElement>('#s10-swipe');
  const ring = tl.querySelector<SVGCircleElement>('.s10-focus')!;
  const dots = Array.from(tl.querySelectorAll<SVGCircleElement>('.s10-dot'));
  const stepCards = Array.from(scene.querySelectorAll<HTMLElement>('[data-step] .step__card'));
  const st = { step: 1, covid: false };
  let lastCap = -1;

  function apply() {
    tl!.dataset.state = String(st.step);
    tl!.classList.toggle('is-nocovid', st.covid);
    covidBtn.setAttribute('aria-pressed', String(st.covid));
    covidBtn.textContent = st.covid ? 'Put COVID captions back' : 'Remove COVID captions';
    views.forEach((b) => b.setAttribute('aria-pressed', String(!st.covid && Number(b.dataset.view) === Math.min(st.step, 2))));
    const i = st.covid ? 3 : Math.min(st.step, 2);
    if (stepcap && i !== lastCap && stepCards[i]) {
      lastCap = i;
      stepcap.replaceChildren(...Array.from(stepCards[i].children).map((c) => c.cloneNode(true)));
    }
    if (cur >= 0) show(cur, false);
  }
  function applyStep(i: number) {
    st.step = i;
    st.covid = i === 3;
    apply();
  }
  function setCovid(on: boolean, say: boolean) {
    st.covid = on;
    apply();
    if (say) {
      const w = covidBtn.dataset.with || '', wo = covidBtn.dataset.without || '';
      announce(live, on
        ? 'COVID captions left out (planned for the two COVID eras, post hoc for the others). The COVID era split moves from ' + w + ' to ' + wo + '.'
        : 'COVID captions back in. The COVID era split is ' + w + '.');
    }
  }
  covidBtn.addEventListener('click', () => {
    setCovid(!st.covid, true);
    // narrow screens: the chart scrolls sideways, bring the COVID era into view (v1)
    const band = tl.querySelector<SVGRectElement>('.s10-band--covid');
    if (scroller && band && scroller.scrollWidth > scroller.clientWidth + 4) {
      const b = band.getBoundingClientRect(), s = scroller.getBoundingClientRect();
      const to = Math.max(0, scroller.scrollLeft + (b.left + b.width / 2) - s.left - scroller.clientWidth / 2);
      scroller.scrollTo({ left: to, behavior: prefersReduced() ? 'auto' : 'smooth' });
    }
  });
  views.forEach((b) => b.addEventListener('click', () => {
    applyStep(Number(b.dataset.view));
    announce(live, (b.textContent || '').trim() + ': chart updated.');
  }));
  const onGo = (b: HTMLElement) => {
    applyStep(Number(b.dataset.go));
    if (currentVariant() !== 'full') root.querySelector('.s10-stage')?.scrollIntoView({ behavior: prefersReduced() ? 'auto' : 'smooth', block: 'start' });
    announce(live, (b.textContent || '').trim() + ': chart updated.');
  };
  scene.querySelectorAll<HTMLElement>('[data-step] [data-go]').forEach((b) => b.addEventListener('click', () => onGo(b)));
  stepcap?.addEventListener('click', (e) => {
    const b = (e.target as HTMLElement).closest<HTMLElement>('[data-go]');
    if (b) onGo(b);
  });

  // ---- reading contests: pointer + arrow keys (v1 show); the readout is not live while arrowing (R5)
  let data: C[] | null = null;
  let regs: Record<string, string> = {};
  let cur = -1;
  // lazy (I3 G3 M-4): fetch ext_timeline only when the reader first points at or focuses the timeline
  let asked = false;
  const ensureData = () => {
    if (asked) return;
    asked = true;
    loadData<{ contests: C[]; regimes: { regime: string; name: string }[] }>('ext_timeline')
      .then((d) => {
        data = [...d.contests].sort((a, b) => dt(a.deadline) - dt(b.deadline));
        regs = Object.fromEntries(d.regimes.map((g) => [g.regime, g.name]));
        if (cur >= 0) show(cur, false);
      })
      .catch(() => { asked = false; /* chart and toggles still work; only the per-contest readout is missing */ });
  };
  plot.addEventListener('pointerenter', ensureData);
  plot.addEventListener('focusin', ensureData);
  function show(i: number, keyboard: boolean) {
    i = Math.max(0, Math.min(dots.length - 1, i));
    cur = i;
    const d = dots[i];
    const dy = st.covid ? parseFloat(d.style.getPropertyValue('--dy')) || 0 : 0;
    ring.setAttribute('cx', d.getAttribute('cx') || '0');
    ring.setAttribute('cy', String(+(d.getAttribute('cy') || 0) + dy));
    ring.setAttribute('visibility', 'visible');
    if (keyboard && scroller) {
      const x = d.getBoundingClientRect().left - scroller.getBoundingClientRect().left;
      if (x < 20 || x > scroller.clientWidth - 20) scroller.scrollLeft += x - scroller.clientWidth / 2;
    }
    if (!data || !readout) return;
    const c = data[i];
    const share = st.covid ? Math.max(0, c.topical_pct - (c.covid_pct || 0)) : c.topical_pct;
    readout.textContent = 'Contest ' + c.contest + (c.contest === 636 ? ' (the Reaper)' : '') + ', ' + dlabel(c.deadline) + ', ' +
      regs[c.regime] + ' voting, ' + num(share, 1, { unit: '%' }) + ' news captions' +
      (c.covid_pct > 0 && !st.covid ? ' (' + num(c.covid_pct, 1, { unit: '%' }) + ' COVID)' : '') + ', ' +
      (c.q3_gap_pp == null ? 'split not measured: too few news captions' : 'split ' + pp(c.q3_gap_pp) + ' ± ' + num(c.q3_se_pp, 2));
  }
  plot.addEventListener('pointermove', (e) => {
    const r = plot.getBoundingClientRect();
    const x = e.clientX - r.left;
    let best = -1, bd = 12;
    dots.forEach((d, i) => {
      const dx = Math.abs((parseFloat(d.getAttribute('cx') || '0') / 100) * r.width - x);
      if (dx < bd) { bd = dx; best = i; }
    });
    if (best >= 0) show(best, false);
  });
  plot.addEventListener('keydown', (e) => {
    const k = e.key;
    if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(k)) return;
    e.preventDefault();
    const n = cur < 0 ? 0 : k === 'ArrowRight' ? cur + 1 : k === 'ArrowLeft' ? cur - 1 : k === 'Home' ? 0 : dots.length - 1;
    show(n, true);
  });
  plot.addEventListener('focusin', () => { if (cur < 0) show(0, true); }); // D24: focus auto-selects the first contest

  // swipe hint below 1024 (v1)
  const syncSwipe = () => { if (swipe && scroller) swipe.hidden = scroller.scrollWidth <= scroller.clientWidth + 1; };
  syncSwipe();
  addEventListener('resize', syncSwipe, { passive: true });

  // below the viewport at hydration: start on step 0, so the scroll steps tell the story in order
  if (scene.getBoundingClientRect().top > innerHeight * 0.5) applyStep(0);
  else apply();
  scrollySteps(scene, (e) => applyStep(e.index));
  requestRefresh();
}

/** "Who reaches the shortlist?": both states are server-rendered; the pills only switch which one shows. */
export function initFinalists(root: HTMLElement): void {
  const box = root.querySelector<HTMLElement>('.s10-fin');
  if (!box) return;
  const live = root.querySelector<HTMLElement>('#s10-live');
  const btns = Array.from(box.querySelectorAll<HTMLButtonElement>('[data-fin]'));
  box.dataset.mode = 'all';
  const draw = (mode: string) => {
    const set = box.querySelector<HTMLElement>(`.s10-ink[data-set="${mode}"]`);
    if (!set || prefersReduced()) return;
    const rings = set.querySelectorAll('.s10-ink__exp'), fills = set.querySelectorAll('.s10-ink__obs');
    gsap.fromTo(rings, { autoAlpha: 0, scale: 0.92 }, { autoAlpha: 1, scale: 1, duration: 0.3, stagger: 0.025, ease: 'power3.out' });
    gsap.fromTo(fills, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25, stagger: 0.08, delay: rings.length * 0.025 + 0.2 });
  };
  btns.forEach((b) => b.addEventListener('click', () => {
    const mode = b.dataset.fin || 'all';
    box.dataset.mode = mode;
    btns.forEach((o) => o.setAttribute('aria-pressed', String(o === b)));
    draw(mode);
    announce(live, b.dataset.say || '');
  }));
  if (!prefersReduced()) {
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.create({ trigger: box, start: 'top 85%', once: true, onEnter: () => draw('all') });
  }
}
