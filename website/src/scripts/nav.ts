// Local nav behaviour: current chapter (v1 line at 30% of the viewport), compact label, menu close,
// progress line fallback, cinema tone under the bar (T4 "Nav over cinema") and the theme button. No IO needed.
import { CHAPTERS } from '../utils/chapters';
export function initNav(): void {
  const nav = document.getElementById('cw-nav');
  if (!nav) return;
  const links = [...nav.querySelectorAll<HTMLAnchorElement>('.nav__chapters a')];
  const cur = nav.querySelector<HTMLElement>('[data-nav-current]');
  const menu = nav.querySelector<HTMLDetailsElement>('#cw-nav-menu');
  const bar = nav.querySelector<HTMLElement>('.nav__progress');
  const firsts = CHAPTERS.map((c) => document.getElementById(c.scenes[0]));
  const tones = [...document.querySelectorAll<HTMLElement>('[data-tone="cinema"]')].filter((el) => el !== nav);
  const cssProgress = CSS.supports?.('animation-timeline: scroll()') && matchMedia('(prefers-reduced-motion: no-preference)').matches;
  let ticking = false, last = -2;
  function update() {
    ticking = false;
    const line = innerHeight * 0.3;
    let best = -1;
    firsts.forEach((s, i) => { if (s && s.getBoundingClientRect().top <= line) best = i; });
    if (best !== last) {
      last = best;
      links.forEach((a, i) => (i === best ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')));
      if (cur) cur.textContent = best >= 0 ? CHAPTERS[best].label : 'Chapters';
    }
    const y = nav!.getBoundingClientRect().bottom + 1; // the block directly under the bar (X1 §7.1: cinema over the header)
    const under = tones.some((el) => { const r = el.getBoundingClientRect(); return r.top <= y && r.bottom > y; });
    if (under) nav!.setAttribute('data-tone', 'cinema'); else nav!.removeAttribute('data-tone');
    if (bar && !cssProgress) {
      const max = document.documentElement.scrollHeight - innerHeight;
      bar.style.setProperty('--p', String(max > 0 ? Math.min(1, scrollY / max) : 0));
    }
  }
  const schedule = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', schedule);
  // Light unless the reader asks for dark; Base.astro restores the choice before the first paint.
  const theme = nav.querySelector<HTMLButtonElement>('[data-theme-toggle]');
  const nameTheme = () => theme?.setAttribute('aria-label', `Switch to the ${document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'} theme`);
  theme?.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch { /* private mode or sandboxed frame: the choice lasts for this visit */ }
    nameTheme();
  });
  nameTheme();
  menu?.addEventListener('click', (e) => { if ((e.target as Element).closest('a')) menu.open = false; });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary')?.focus(); } });
  update();
}
