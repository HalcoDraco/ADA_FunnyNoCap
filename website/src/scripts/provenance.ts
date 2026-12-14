// Provenance popover: port of v1 base.js:228-350, unchanged behaviour (W3_G2 I8, W3_G3 M-2, I1 M10).
// - click on [data-fact]: pinned popover; keyboard activation (detail 0) moves focus to .pop-close
// - fine pointer: hover a prose span 220ms opens an unpinned popover; leaving closes it
// - Enter/Space on a focused span (reached programmatically, tabindex=-1) opens + focuses close
// - Esc closes and returns focus; outside click closes; scroll closes an unpinned one; <=600px bottom sheet
// Rows: label, Value, Source, Where, Branch, Status (post hoc), Used in, caveat. Label/caveat/source/
// locator/branch are read from the s12 index row #f-<id> (one source of truth, no-JS readable).
import { SCENE_LABELS } from '../utils/chapters';
type F = { display: string; value?: unknown; unit?: string; post_hoc?: boolean };

export function initProvenance(): void {
  const doc = document;
  const pop = doc.getElementById('cw-pop');
  if (!pop) return;
  let FACTS: Record<string, F> = {};
  try { FACTS = JSON.parse(doc.getElementById('cw-facts')?.textContent || '{}'); } catch (e) { console.error('[provenance] facts', e); }
  let opener: HTMLElement | null = null, pinned = false, hoverT = 0;

  const row = (dl: HTMLElement, k: string, v: string | Node | undefined) => {
    if (v == null || v === '') return;
    const dt = doc.createElement('dt'); dt.textContent = k;
    const dd = doc.createElement('dd'); if (v instanceof Node) dd.appendChild(v); else dd.textContent = v;
    dl.append(dt, dd);
  };
  const prov = (id: string) => {
    const tr = doc.getElementById('f-' + id), P: Record<string, string> = {};
    if (!tr) return P;
    for (const [k, sel] of [['label', '.fl'], ['caveat', '.fc'], ['source_file', '.fs'], ['locator', '.fw'], ['branch', '.fb']]) {
      const e = tr.querySelector(sel); if (e) P[k] = (e.textContent || '').replace(/^Caveat: /, '');
    }
    return P;
  };
  function fill(id: string) {
    const f = FACTS[id];
    pop!.textContent = '';
    if (!f) { pop!.textContent = 'No source recorded for this number.'; return; }
    const P = prov(id);
    const close = doc.createElement('button');
    close.type = 'button'; close.className = 'pop-close'; close.setAttribute('aria-label', 'Close');
    close.innerHTML = '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 3l10 10M13 3L3 13" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>';
    close.addEventListener('click', () => hide(true));
    const big = doc.createElement('p'); big.className = 'pop-big'; big.id = 'cw-pop-title'; big.textContent = f.display;
    const lab = doc.createElement('p'); lab.className = 'pop-label'; lab.textContent = P.label || '';
    const dl = doc.createElement('dl');
    if (f.value != null && typeof f.value !== 'object') row(dl, 'Value', String(f.value) + (f.unit ? ' ' + f.unit : ''));
    row(dl, 'Source', P.source_file); row(dl, 'Where', P.locator); row(dl, 'Branch', P.branch);
    if (f.post_hoc) { const b = doc.createElement('span'); b.className = 'badge badge--ph'; b.textContent = 'post hoc'; row(dl, 'Status', b); }
    const scenes: string[] = [];
    doc.querySelectorAll(`[data-fact="${CSS.escape(id)}"]`).forEach((el) => {
      const sec = el.closest('section.scene'); if (sec && !scenes.includes(sec.id)) scenes.push(sec.id);
    });
    if (scenes.length) {
      const span = doc.createElement('span');
      scenes.forEach((s, i) => {
        if (i) span.append(', ');
        const a = doc.createElement('a'); a.href = '#' + s; a.textContent = SCENE_LABELS[s] || s;
        a.addEventListener('click', () => hide(false)); span.append(a);
      });
      row(dl, 'Used in', span);
    }
    pop!.append(close, big, lab, dl);
    if (P.caveat) { const c = doc.createElement('p'); c.className = 'pop-caveat'; c.textContent = P.caveat; pop!.append(c); }
  }
  function place(el: HTMLElement) {
    if (innerWidth <= 600) { pop!.style.left = ''; pop!.style.top = ''; return; }
    const r = el.getBoundingClientRect(), pw = pop!.offsetWidth, ph = pop!.offsetHeight;
    const vw = doc.documentElement.clientWidth, vh = innerHeight;
    let top = r.bottom + 8; if (top + ph > vh - 8) top = Math.max(8, r.top - ph - 8);
    pop!.style.left = Math.min(Math.max(8, r.left), vw - pw - 8) + 'px'; pop!.style.top = top + 'px';
  }
  function show(el: HTMLElement, pin: boolean) {
    if (opener && opener !== el) opener.classList.remove('is-open');
    opener = el; pinned = pin; fill(el.dataset.fact!); pop!.hidden = false;
    el.classList.add('is-open'); if (el.tagName === 'BUTTON') el.setAttribute('aria-expanded', 'true');
    place(el);
  }
  function hide(returnFocus: boolean) {
    if (pop!.hidden) return;
    pop!.hidden = true; pinned = false;
    if (opener) {
      opener.classList.remove('is-open'); if (opener.tagName === 'BUTTON') opener.setAttribute('aria-expanded', 'false');
      if (returnFocus) try { opener.focus({ preventScroll: true }); } catch { /* */ }
    }
    opener = null;
  }
  const focusClose = () => (pop!.querySelector('.pop-close') as HTMLElement | null)?.focus({ preventScroll: true });
  doc.addEventListener('click', (e) => {
    const t = (e.target as Element)?.closest?.('[data-fact]') as HTMLElement | null;
    if (t && !pop!.contains(t)) {
      e.preventDefault();
      if (opener === t && pinned) hide(false); else { show(t, true); if (e.detail === 0) focusClose(); }
      return;
    }
    if (!pop!.hidden && !pop!.contains(e.target as Node)) hide(false);
  });
  doc.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !pop!.hidden) { hide(true); return; }
    const t = e.target as HTMLElement;
    if ((e.key === 'Enter' || e.key === ' ') && t?.matches?.('span[data-fact]')) { e.preventDefault(); show(t, true); focusClose(); }
  });
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    doc.addEventListener('mouseover', (e) => {
      const t = (e.target as Element)?.closest?.('span[data-fact]') as HTMLElement | null;
      if (!t || pinned) return;
      clearTimeout(hoverT); hoverT = window.setTimeout(() => { if (!pinned) show(t, false); }, 220);
    });
    doc.addEventListener('mouseout', (e) => {
      const t = (e.target as Element)?.closest?.('span[data-fact]');
      if (!t) return;
      clearTimeout(hoverT);
      if (!pinned && opener === t && !(e.relatedTarget && pop!.contains(e.relatedTarget as Node))) hide(false);
    });
    pop.addEventListener('mouseleave', () => { if (!pinned) hide(false); });
  }
  addEventListener('resize', () => { if (!pop!.hidden && opener) place(opener); });
  addEventListener('scroll', () => { if (!pop!.hidden && !pinned) hide(false); }, { passive: true });
}
