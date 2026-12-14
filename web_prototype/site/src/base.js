/* base.js — global helpers for every scene (owner: B1). Exposes window.CW.
 * Contract: site/NOTES.md. Runs before the scene scripts (all scripts sit last in <body>). */
(function () {
  'use strict';
  var CW = window.CW = {};
  var doc = document;
  doc.documentElement.classList.remove('no-js');           // W3 G3 M-3: .no-js .js-only hides JS-only hints
  doc.documentElement.classList.add('js');

  /* ---------- reduced motion (live) ---------- */
  var mqReduce = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  Object.defineProperty(CW, 'reduced', { get: function () { return !!(mqReduce && mqReduce.matches); } });

  /* ---------- ready: run fn after DOM parse; errors are logged with the scene name ---------- */
  function sceneOf() {
    var s = doc.currentScript;
    return (s && s.getAttribute('data-scene')) || 'scene';
  }
  CW.ready = function (fn) {
    var name = sceneOf();
    function run() {
      try { fn(); } catch (e) { console.error('[' + name + ']', e); }
    }
    if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', run, { once: true });
    else run();
  };

  /* ---------- facts (inlined by build.py as <script type="application/json" id="cw-facts">) ---------- */
  var FACTS = {};
  try {
    var fx = doc.getElementById('cw-facts');
    if (fx) FACTS = JSON.parse(fx.textContent);
  } catch (e) { console.error('[base] cannot parse inlined facts', e); }
  CW.fact = function (id) {
    var f = FACTS[id];
    if (!f) { console.error('[CW.fact] unknown or unused fact id: ' + id); return undefined; }
    return f;
  };
  CW.factEl = function (id, tag) {
    var f = CW.fact(id);
    var el = doc.createElement(tag || 'span');
    el.className = 'fact';
    el.setAttribute('data-fact', id);
    if (!tag || tag === 'span') el.tabIndex = -1;
    el.textContent = f ? f.display : '?';
    return el;
  };

  /* ---------- number formatting (true minus sign, thousands separators) ---------- */
  CW.num = function (x, dp, opts) {
    opts = opts || {};
    if (x == null || !isFinite(x)) return '–';
    var s = Math.abs(x).toLocaleString('en-US', { minimumFractionDigits: dp || 0, maximumFractionDigits: dp || 0 });
    var zero = Number(s.replace(/,/g, '')) === 0;
    var sign = x < 0 && !zero ? '−' : (opts.sign && !zero ? '+' : '');
    return sign + s + (opts.unit || '');
  };

  /* ---------- data: data/<name>.json (or inlined #d-<name>), cached ---------- */
  var cache = {};
  CW.data = function (name) {
    if (cache[name]) return cache[name];
    var inl = doc.getElementById('d-' + name);
    var p = inl
      ? Promise.resolve().then(function () { return JSON.parse(inl.textContent); })
      : fetch('data/' + name + '.json').then(function (r) {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        });
    p = p.catch(function (e) {
      console.error('[CW.data] ' + name + ': ' + (e && e.message ? e.message : e));
      throw e;
    });
    cache[name] = p;
    return p;
  };

  /* ---------- svg element factory ---------- */
  var NS = 'http://www.w3.org/2000/svg';
  CW.svg = function (tag, attrs, parent) {
    var el = doc.createElementNS(NS, tag);
    if (attrs) for (var k in attrs) {
      if (!Object.prototype.hasOwnProperty.call(attrs, k) || attrs[k] == null) continue;
      if (k === 'text') el.textContent = attrs[k];
      else el.setAttribute(k, attrs[k]);
    }
    if (parent) parent.appendChild(el);
    return el;
  };

  /* ---------- announce: polite live region (own region el, or the global one) ---------- */
  var timers = new WeakMap();
  CW.announce = function (el, text) {
    if (typeof el === 'string' && text === undefined) { text = el; el = null; }
    var r = el || doc.getElementById('cw-live');
    if (!r) return;
    if (!r.hasAttribute('aria-live')) r.setAttribute('aria-live', 'polite');
    r.textContent = '';
    clearTimeout(timers.get(r));
    timers.set(r, setTimeout(function () { r.textContent = text; }, 60));
  };

  /* ---------- onVisible: once el scrolls into view (root: document, W3 I3) ---------- */
  CW.onVisible = function (el, fn, opts) {
    opts = opts || {};
    var once = opts.once !== false, frac = opts.margin == null ? 0.15 : opts.margin;
    var fired = false, io = null, ticking = false, wasIn = false;
    function inView() {
      var r = el.getBoundingClientRect(), h = window.innerHeight || doc.documentElement.clientHeight;
      return r.bottom > 0 && r.top < h * (1 - frac) && r.width + r.height > 0;
    }
    function check() {
      ticking = false;
      var now = inView();
      if (now && !wasIn) {
        if (!(once && fired)) {
          fired = true;
          try { fn(el); } catch (e) { console.error('[CW.onVisible]', e); }
          if (once) stop();
        }
      }
      wasIn = now;
    }
    function schedule() { if (!ticking) { ticking = true; requestAnimationFrame(check); } }
    function stop() {
      if (io) io.disconnect();
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
    }
    try {
      io = new IntersectionObserver(schedule, { root: doc, rootMargin: '0px 0px -' + (frac * 100) + '% 0px', threshold: [0, 0.01] });
      io.observe(el);
    } catch (e) {
      io = null;
      window.addEventListener('scroll', schedule, { passive: true });
    }
    window.addEventListener('resize', schedule);
    schedule();
    return { disconnect: stop };
  };

  /* ---------- scrolly: design/snippets/scrolly.js, unchanged API ---------- */
  CW.scrolly = function (opts) {
    var steps = Array.prototype.slice.call(
      typeof opts.steps === 'string' ? doc.querySelectorAll(opts.steps) : opts.steps);
    var offset = opts.offset == null ? 0.5 : opts.offset;
    var onStep = opts.onStep || function () {};
    var onProgress = opts.onProgress || null;
    var current = -1, io = null, ticking = false, usingScroll = false;
    function pick() {
      var line = window.innerHeight * offset, best = 0;
      for (var k = 0; k < steps.length; k++) {
        if (steps[k].getBoundingClientRect().top <= line) best = k; else break;
      }
      return best;
    }
    function activate(i) {
      if (i === current || !steps[i]) return;
      var direction = i > current ? 'down' : 'up';
      for (var k = 0; k < steps.length; k++) steps[k].classList.toggle('is-active', k === i);
      current = i;
      try { onStep({ index: i, element: steps[i], direction: direction }); } catch (e) { console.error('[CW.scrolly]', e); }
    }
    function progress() {
      if (!onProgress || current < 0) return;
      var r = steps[current].getBoundingClientRect(), line = window.innerHeight * offset;
      var p = (line - r.top) / Math.max(1, r.height);
      onProgress({ index: current, progress: Math.min(1, Math.max(0, p)) });
    }
    function update() { ticking = false; activate(pick()); progress(); }
    function schedule() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
    var margin = (-offset * 100) + '% 0px ' + (-(1 - offset) * 100) + '% 0px';
    try {
      io = new IntersectionObserver(schedule, { root: opts.root === undefined ? doc : opts.root, rootMargin: margin, threshold: 0 });
    } catch (e) { io = null; }
    if (io) steps.forEach(function (s) { io.observe(s); });
    usingScroll = true; // always: jumps (nav links, scroll-up past the scene) must re-sync the step
    if (usingScroll) window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    update();
    return {
      get index() { return current; },
      go: function (i) { activate(Math.max(0, Math.min(steps.length - 1, i))); },
      refresh: schedule,
      destroy: function () {
        if (io) io.disconnect();
        if (usingScroll) window.removeEventListener('scroll', schedule);
        window.removeEventListener('resize', schedule);
      }
    };
  };

  /* ---------- reader state + badge ---------- */
  var reader = CW.reader = {
    duel: [],                                   // scene 0: true/false per hook round
    predictions: { short: null, original: null, wording: null, news: null },  // 'helps'|'none'|'hurts'
    game: []                                    // scene 8: true/false per vs-model round
  };
  var listeners = [];
  function hits(a) { var n = 0; for (var i = 0; i < a.length; i++) if (a[i] === true) n++; return n; }
  function answered(a) { var n = 0; for (var i = 0; i < a.length; i++) if (a[i] === true || a[i] === false) n++; return n; }
  function renderBadge() {
    var d = doc.querySelector('[data-badge="duel"]'), g = doc.querySelector('[data-badge="game"]');
    if (d) d.textContent = answered(reader.duel) ? String(hits(reader.duel)) : '–';
    if (g) g.textContent = answered(reader.game) ? String(hits(reader.game)) : '–';
  }
  CW.updateReader = function (fn) {
    if (fn) { try { fn(reader); } catch (e) { console.error('[CW.updateReader]', e); } }
    renderBadge();
    for (var i = 0; i < listeners.length; i++) {
      try { listeners[i](reader); } catch (e) { console.error('[CW.onReader]', e); }
    }
  };
  CW.onReader = function (fn) { listeners.push(fn); };
  CW.readerScore = function (key) { var a = reader[key] || []; return { hits: hits(a), answered: answered(a) }; };
  // optional live-reload state keeping in claude.ai (W3 M9): reader only
  try {
    var hot = window.claude && window.claude.hot;
    if (hot && typeof hot.snapshot === 'function') hot.snapshot(function () { return reader; });
    var saved = hot && hot.data;
    if (saved && saved.duel && saved.game) {
      reader.duel = saved.duel.slice(); reader.game = saved.game.slice();
      if (saved.predictions) for (var k in reader.predictions) reader.predictions[k] = saved.predictions[k] || null;
    }
  } catch (e) { /* optional */ }
  renderBadge();

  /* ---------- provenance popover for [data-fact] ---------- */
  var pop = doc.getElementById('cw-pop');
  var opener = null, pinned = false, hoverT = 0;
  var SCENE_NAMES = {};
  Array.prototype.forEach.call(doc.querySelectorAll('#cw-nav-links a'), function (a) {
    SCENE_NAMES[a.getAttribute('href').slice(1)] = a.textContent;
  });
  function row(dl, k, v) {
    if (v == null || v === '') return;
    var dt = doc.createElement('dt'); dt.textContent = k;
    var dd = doc.createElement('dd');
    if (v instanceof Node) dd.appendChild(v); else dd.textContent = v;
    dl.appendChild(dt); dl.appendChild(dd);
  }
  // provenance text lives once, in the scene-12 table row #f-<id> (no-JS index); FACTS has display/value/unit/post_hoc/scenes
  function prov(id) {
    var tr = doc.getElementById('f-' + id), P = {};
    if (!tr) return P;
    [['label', '.fl'], ['caveat', '.fc'], ['source_file', '.fs'], ['locator', '.fw'], ['branch', '.fb']].forEach(function (k) {
      var e = tr.querySelector(k[1]); if (e) P[k[0]] = e.textContent;
    });
    return P;
  }
  function fillPop(id) {
    var f = FACTS[id];
    pop.textContent = '';
    if (!f) { pop.textContent = 'No source recorded for this number.'; return; }
    var P = prov(id);
    var close = doc.createElement('button');
    close.type = 'button'; close.className = 'pop-close'; close.setAttribute('aria-label', 'Close');
    close.textContent = '×';
    close.addEventListener('click', function () { hide(true); });
    var big = doc.createElement('p'); big.className = 'pop-big'; big.id = 'cw-pop-title'; big.textContent = f.display;
    var lab = doc.createElement('p'); lab.className = 'pop-label'; lab.textContent = P.label || '';
    var dl = doc.createElement('dl');
    if (f.value != null && typeof f.value !== 'object') row(dl, 'Value', String(f.value) + (f.unit ? ' ' + f.unit : ''));
    row(dl, 'Source', P.source_file);
    row(dl, 'Where', P.locator);
    row(dl, 'Branch', P.branch);
    if (f.post_hoc) {
      var b = doc.createElement('span'); b.className = 'badge badge--ph'; b.textContent = 'post hoc';
      row(dl, 'Status', b);
    }
    var scenes = [];
    Array.prototype.forEach.call(doc.querySelectorAll('[data-fact="' + id + '"]'), function (el) {
      var sec = el.closest('section.scene');
      if (sec && scenes.indexOf(sec.id) < 0) scenes.push(sec.id);
    });
    if (scenes.length) {
      var span = doc.createElement('span');
      scenes.forEach(function (s) {
        var a = doc.createElement('a'); a.href = '#' + s; a.textContent = SCENE_NAMES[s] || s;
        a.addEventListener('click', function () { hide(false); });
        if (span.childNodes.length) span.appendChild(doc.createTextNode(', '));
        span.appendChild(a);
      });
      if (span.childNodes.length) row(dl, 'Used in', span);
    }
    pop.appendChild(close); pop.appendChild(big); pop.appendChild(lab); pop.appendChild(dl);
    if (P.caveat) {
      var c = doc.createElement('p'); c.className = 'pop-caveat'; c.textContent = P.caveat; pop.appendChild(c);
    }
  }
  function place(el) {
    if (window.innerWidth <= 600) { pop.style.left = ''; pop.style.top = ''; return; }
    var r = el.getBoundingClientRect(), pw = pop.offsetWidth, ph = pop.offsetHeight;
    var vw = doc.documentElement.clientWidth, vh = window.innerHeight;
    var left = Math.min(Math.max(8, r.left), vw - pw - 8);
    var top = r.bottom + 8;
    if (top + ph > vh - 8) top = Math.max(8, r.top - ph - 8);
    pop.style.left = left + 'px'; pop.style.top = top + 'px';
  }
  function show(el, pin) {
    var id = el.getAttribute('data-fact');
    if (opener && opener !== el) opener.classList.remove('is-open');
    opener = el; pinned = !!pin;
    fillPop(id);
    pop.hidden = false;
    el.classList.add('is-open');
    if (el.tagName === 'BUTTON') el.setAttribute('aria-expanded', 'true');
    place(el);
  }
  function hide(returnFocus) {
    if (pop.hidden) return;
    pop.hidden = true; pinned = false;
    if (opener) {
      opener.classList.remove('is-open');
      if (opener.tagName === 'BUTTON') opener.setAttribute('aria-expanded', 'false');
      if (returnFocus) { try { opener.focus({ preventScroll: true }); } catch (e) { /* ignore */ } }
    }
    opener = null;
  }
  function focusClose() { var c = pop.querySelector('.pop-close'); if (c) c.focus({ preventScroll: true }); }
  CW.showFact = function (el) { show(el, true); };
  if (pop) {
    doc.addEventListener('click', function (e) {
      var t = e.target.closest ? e.target.closest('[data-fact]') : null;
      if (t && !pop.contains(t)) {
        e.preventDefault();
        if (opener === t && pinned) hide(false);
        else { show(t, true); if (e.detail === 0) focusClose(); }   // keyboard activation: move into the card (W3 G3 M-2)
        return;
      }
      if (!pop.hidden && !pop.contains(e.target)) hide(false);
    });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !pop.hidden) { hide(true); return; }
      var t = e.target;
      if ((e.key === 'Enter' || e.key === ' ') && t && t.matches && t.matches('span[data-fact]')) {
        e.preventDefault(); show(t, true); focusClose();
      }
    });
    var fine = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;
    if (fine) {
      doc.addEventListener('mouseover', function (e) {
        var t = e.target.closest ? e.target.closest('span[data-fact]') : null;
        if (!t || pinned) return;
        clearTimeout(hoverT);
        hoverT = setTimeout(function () { if (!pinned) show(t, false); }, 220);
      });
      doc.addEventListener('mouseout', function (e) {
        var t = e.target.closest ? e.target.closest('span[data-fact]') : null;
        if (!t) return;
        clearTimeout(hoverT);
        if (!pinned && opener === t && !(e.relatedTarget && pop.contains(e.relatedTarget))) hide(false);
      });
      pop.addEventListener('mouseleave', function () { if (!pinned) hide(false); });
    }
    window.addEventListener('resize', function () { if (!pop.hidden && opener) place(opener); });
    window.addEventListener('scroll', function () { if (!pop.hidden && !pinned) hide(false); }, { passive: true });
  }

  /* ---------- links to a closed <details> (e.g. #s12-index) open it ---------- */
  doc.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a) return;
    var t = doc.getElementById(a.getAttribute('href').slice(1));
    if (t && t.tagName === 'DETAILS') t.open = true;
  });

  /* ---------- nav: mark the current section, keep its link in view ---------- */
  (function () {
    var links = Array.prototype.slice.call(doc.querySelectorAll('#cw-nav-links a'));
    var row = doc.getElementById('cw-nav-links');
    if (!links.length || !row) return;
    var secs = links.map(function (a) { return doc.getElementById(a.getAttribute('href').slice(1)); });
    var cur = -1, ticking = false;
    function update() {
      ticking = false;
      var line = window.innerHeight * 0.3, best = -1;
      for (var i = 0; i < secs.length; i++) {
        if (secs[i] && secs[i].getBoundingClientRect().top <= line) best = i;
      }
      if (best === cur) return;
      if (cur >= 0) links[cur].removeAttribute('aria-current');
      cur = best;
      if (cur < 0) { row.scrollLeft = 0; return; }
      var a = links[cur];
      a.setAttribute('aria-current', 'true');
      var l = a.offsetLeft, w = a.offsetWidth;
      if (l < row.scrollLeft || l + w > row.scrollLeft + row.clientWidth) row.scrollLeft = Math.max(0, l - 16);
    }
    function schedule() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    schedule();
  })();
})();
