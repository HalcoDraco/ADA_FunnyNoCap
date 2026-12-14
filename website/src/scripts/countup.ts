// The page's ONE count-up (D17: the s05 tally, played after "Lock in my guess" / "Skip").
// R5 G7 / I3 M-8: the real .fact span keeps its exact text (visually hidden meanwhile, still read by
// screen readers and seen by the lint); an aria-hidden copy counts. Reduced motion: nothing happens.
import { gsap } from 'gsap';
import { prefersReduced } from '../motion';
export function playCountUp(host: HTMLElement, duration = 1.2): void {
  const span = host.querySelector<HTMLElement>('.fact');
  if (!span || prefersReduced()) return;
  const final = span.textContent || '';
  const m = final.match(/^([^\d−-]*)([−-]?[\d,]+(?:\.\d+)?)(.*)$/);
  if (!m) return;
  const to = Number(m[2].replace(/,/g, '').replace('−', '-')), dp = (m[2].split('.')[1] || '').length;
  const fmt = new Intl.NumberFormat('en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp });
  const copy = document.createElement('span');
  copy.setAttribute('aria-hidden', 'true'); copy.className = 'fact';
  span.classList.add('sr-only'); span.before(copy);
  const o = { x: 0 };
  const done = () => { copy.remove(); span.classList.remove('sr-only'); };
  gsap.to(o, { x: to, duration, ease: 'power3.out',
    onUpdate: () => { copy.textContent = m[1] + fmt.format(o.x) + m[3]; }, onComplete: done, onInterrupt: done });
}
