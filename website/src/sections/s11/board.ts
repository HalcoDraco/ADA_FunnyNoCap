// s11 verdict board behaviour (owner B5). The cards are always visible (the clip-path flip was cut on 15 Dec).
// It grades ONLY the reader's s02 calls against v1's grading map (data-dir, several answers can count: W1_G3 B1/I1);
// it never grades the advice (D18, I1 I12). Reads the store, never writes it.
import { watchReader, type Preds } from './watch.svelte';

// v1 SAID (s11.js:15), verbatim
const SAID: Record<string, string> = { helps: 'goes with higher ratings', none: 'makes no difference', hurts: 'goes with lower ratings' };
const ICON_OK = 'M4.5 12.8 L9.6 18.2 L19.8 5.4';
const ICON_NO = 'M5.6 5.2 L18.6 18.9 M18.9 5.5 L5.3 18.4';

export function initBoard(root: HTMLElement): void {
  const cards = Array.from(root.querySelectorAll<HTMLLIElement>('.s11-card'));
  const calls = root.querySelector<HTMLElement>('#s11-calls');
  if (!cards.length) return;

  // ---- reader state (v1 refresh)
  watchReader((preds: Preds) => {
    let hits = 0, called = 0;
    for (const card of cards) {
      const key = card.dataset.key as keyof Preds;
      const dir = card.dataset.dir || '';
      const p = preds[key];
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
}
