// s11 verdict board behaviour (owner B5). Port of v1 s11.js with the D17 closing moment: a clip-path WIPE
// (no 3D flip, no rotation). It grades ONLY the reader's s02 calls against v1's grading map (data-dir, several
// answers can count: W1_G3 B1/I1); it never grades the advice (D18, I1 I12). Reads the store, never writes it.
import { gsap } from 'gsap';
import { prefersReduced } from '../../motion';
import { announce } from '../../utils/announce';
import { watchReader, type Preds } from './watch.svelte';

// v1 SAID (s11.js:15), verbatim
const SAID: Record<string, string> = { helps: 'goes with higher ratings', none: 'makes no difference', hurts: 'goes with lower ratings' };
const ICON_OK = 'M4.5 12.8 L9.6 18.2 L19.8 5.4';
const ICON_NO = 'M5.6 5.2 L18.6 18.9 M18.9 5.5 L5.3 18.4';

export function initBoard(root: HTMLElement): void {
  const cards = Array.from(root.querySelectorAll<HTMLLIElement>('.s11-card'));
  const live = root.querySelector<HTMLElement>('#s11-live');
  const allBtn = root.querySelector<HTMLButtonElement>('#s11-all');
  const calls = root.querySelector<HTMLElement>('#s11-calls');
  if (!cards.length) return;
  root.querySelector('.s11-board')?.classList.add('s11-board--js');

  const parts = (card: HTMLElement) => ({
    front: card.querySelector<HTMLElement>('.verdict__front')!,
    back: card.querySelector<HTMLElement>('.verdict__back')!,
    btn: card.querySelector<HTMLButtonElement>('.verdict__flip')!,
  });
  const isBack = (card: HTMLElement) => card.classList.contains('is-flipped');

  function setFace(card: HTMLElement, back: boolean, animate: boolean): Promise<void> {
    const { front, back: bk, btn } = parts(card);
    gsap.killTweensOf([front, bk]);
    card.classList.toggle('is-flipped', back);
    btn.setAttribute('aria-expanded', String(back));
    btn.textContent = back ? 'See your guess' : 'See the verdict';
    const done = () => {
      front.hidden = back;
      bk.hidden = !back;
      gsap.set([front, bk], { clearProps: 'clipPath,opacity,visibility' });
    };
    if (!animate || prefersReduced()) { done(); return Promise.resolve(); }
    front.hidden = false;
    bk.hidden = false;
    return new Promise((res) => {
      const tl = gsap.timeline({ onComplete: () => { done(); res(); } });
      if (back) {
        // the verdict wipes in from the left over the reader's guess
        tl.fromTo(bk, { clipPath: 'inset(0% 100% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 0.4, ease: 'power2.inOut' }, 0);
        tl.to(front, { autoAlpha: 0, duration: 0.2, ease: 'power1.out' }, 0.2);
      } else {
        // back to the guess: the verdict wipes out to the right
        tl.fromTo(front, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, 0);
        tl.fromTo(bk, { clipPath: 'inset(0% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 100%)', duration: 0.4, ease: 'power2.inOut' }, 0);
      }
    });
  }

  const updateAll = () => {
    if (allBtn) allBtn.textContent = cards.some((c) => !isBack(c)) ? 'Flip all four' : 'Back to your guesses';
  };
  // JS init: fronts first (v1 showBack(card, false))
  cards.forEach((card) => {
    setFace(card, false, false);
    const { btn } = parts(card);
    btn.addEventListener('click', async () => {
      const toBack = !isBack(card);
      await setFace(card, toBack, true);
      updateAll();
      if (toBack) announce(live, (card.querySelector('.verdict__title')?.textContent || '') + '. ' + (card.querySelector('.verdict__match')?.textContent || ''));
    });
  });
  allBtn?.addEventListener('click', () => {
    const toBack = cards.some((c) => !isBack(c));
    cards.forEach((c, i) => {
      if (isBack(c) === toBack) return;
      gsap.delayedCall(prefersReduced() ? 0 : i * 0.1, () => setFace(c, toBack, true));
    });
    if (allBtn) allBtn.textContent = toBack ? 'Back to your guesses' : 'Flip all four';
  });

  // ---- reader state (v1 refresh)
  watchReader((preds: Preds) => {
    let hits = 0, called = 0;
    for (const card of cards) {
      const key = card.dataset.key as keyof Preds;
      const dir = card.dataset.dir || '';
      const p = preds[key];
      const you = card.querySelector<HTMLElement>('[data-you]');
      if (you) you.textContent = p ? SAID[p] || p : 'no guess yet';
      card.classList.toggle('has-guess', !!p);
      const match = card.querySelector<HTMLElement>('.verdict__match');
      const says = root.querySelector<HTMLTemplateElement>(`#s11-says-${key}`)?.content;
      if (!match || !says) continue;
      match.replaceChildren();
      match.className = 'verdict__match js-only';
      if (!p) {
        match.append('You did not make a call here. The votes say: ', says.cloneNode(true));
        continue;
      }
      called++;
      const ok = dir.split(' ').includes(p); // several answers can count (story.md grading map)
      if (ok) hits++;
      match.classList.add(ok ? 'is-yes' : 'is-no');
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('class', 'verdict__icon');
      svg.setAttribute('aria-hidden', 'true');
      const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      path.setAttribute('d', ok ? ICON_OK : ICON_NO);
      svg.append(path);
      match.append(svg, ok ? ' Your call matches. The votes say: ' : ' You said it ' + SAID[p] + '. The votes say: ', says.cloneNode(true));
    }
    if (!calls) return;
    calls.replaceChildren();
    if (called) {
      calls.textContent = 'Your four calls: ' + hits + ' of ' + called + ' match the verdicts' + (called < 4 ? ' (' + (4 - called) + ' skipped).' : '.');
    } else {
      const a = document.createElement('a');
      a.href = '#s02';
      a.textContent = 'Answer the four questions';
      calls.append('Your four calls: none made yet. ', a, ' and come back.');
    }
  });
  updateAll();
}
