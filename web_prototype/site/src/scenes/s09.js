/* s09 — Advice 4: joke about the news (owner B5).
 * Tiles (22 contests) -> split meter (vote mix | magnify in pp | points-vs-split strips),
 * driven by buttons and, from 900px, by the scrolly steps. Stamps from ch3_checks.json. */
CW.ready(function () {
  'use strict';
  var root = document.getElementById('s09');
  if (!root) return;
  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var REAPER = 636;

  /* ---------------- guess first (no data needed) ---------------- */
  var guessOut = $('#s09-guess-out');
  var GUESS = {
    higher: 'You said higher. The votes say: about the same on average. The surprise is in how people vote.',
    lower: 'You said lower. The votes say: about the same on average. The surprise is in how people vote.',
    same: 'You said about the same, and the votes agree. But read on: the crowd votes differently on them.'
  };
  $$('[data-guess]').forEach(function (b) {
    b.addEventListener('click', function () {
      $$('[data-guess]').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      CW.announce(guessOut, GUESS[b.getAttribute('data-guess')]);
    });
  });

  /* ---------------- helpers ---------------- */
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function stampIcon(kind, cls) {
    var s = CW.svg('svg', { 'class': 'stamp stamp--' + kind + (cls ? ' ' + cls : ''), 'aria-hidden': 'true', focusable: 'false' });
    CW.svg('use', { href: '#st-' + kind }, s);
    return s;
  }
  function pct(x, dp) { return CW.num(x * 100, dp == null ? 1 : dp, { unit: '%' }); }
  function pp(x) { return CW.num(x, 1, { sign: true, unit: ' pp' }); }
  function d8(s) { var p = s.split('-'); return { y: +p[0], m: +p[1] - 1, d: +p[2] }; }
  function weekLabel(w, year) {
    var a = d8(w.window_start), b = d8(w.window_end);
    var t = MON[a.m] + ' ' + a.d + '–' + (a.m === b.m ? '' : MON[b.m] + ' ') + b.d;
    return year ? t + ', ' + b.y : t;
  }
  function grow(elm, from) {
    if (CW.reduced || !elm.animate) return;
    elm.animate([{ transform: from }, { transform: 'none' }], { duration: 450, easing: 'cubic-bezier(.3,.7,.2,1)' });
  }

  /* ---------------- state ---------------- */
  var chart = $('#s09-chart'), panelTitle = $('#s09-panel-title'), cap = $('#s09-stage-cap'), live = $('#s09-live');
  var recomp = $('#s09-recomp'), stepCap = $('#s09-stepcap'), stepEls = $$('.s09-scrolly .step');
  $('.s09-scrolly').classList.add('s09-js');
  // phones (W2 G3 I5): the active step's text sits under the state buttons, so text and chart change together
  var lastCap = -1;
  function syncStepCap() {
    var i = state.mode === 'strips' ? 3 : state.sel >= 0 ? 2 : state.mode === 'magnify' ? 1 : 0;
    if (i === lastCap || !stepEls[i]) return;
    lastCap = i;
    var src = stepEls[i].querySelector('p');
    stepCap.textContent = '';
    if (src) stepCap.appendChild(src.cloneNode(true));
  }
  var row = $('#s09-tiles-row');
  var W = null, S = null, weeks = [], per = [], tiles = [];
  var state = { mode: 'mix', sel: -1 };
  var CAPS = {
    mix: 'Vote shares of news captions and of plain captions with the same average rating, on the same drawing.',
    magnify: 'The same numbers as differences: news minus plain, in percentage points. Extremes are not funny plus funny.',
    strips: 'One dot per contest. Top: the rating gap, news minus plain. Bottom: the split, extra extreme votes at equal rating.'
  };

  Promise.all([CW.data('ch3_weekly'), CW.data('ch3_split')]).then(function (r) {
    W = r[0]; S = r[1];
    weeks = W.weeks;
    var byC = {};
    S.per_contest.forEach(function (p) { byC[p.contest] = p; });
    per = weeks.map(function (w) { return byC[w.contest]; });
    buildTiles();
    buildTable();
    render();
    wireModes();
    wireScrolly();
    if (window.ResizeObserver) {
      var lastW = chart.clientWidth;
      new ResizeObserver(function () {
        if (Math.abs(chart.clientWidth - lastW) > 2) { lastW = chart.clientWidth; render(true); }
      }).observe(chart);
    }
  }).catch(function (e) { console.error('[s09] data', e); });

  CW.data('ch3_checks').then(buildStamps).catch(function (e) { console.error('[s09] checks', e); });

  /* ---------------- tiles ---------------- */
  function buildTiles() {
    var maxShare = Math.max.apply(null, weeks.map(function (w) { return w.topical_share; }));
    var all = el('button', 's09-tile s09-tile--all');
    all.type = 'button';
    all.setAttribute('aria-pressed', 'true');
    all.appendChild(el('span', 's09-tile__big', 'All ' + weeks.length));
    all.appendChild(el('span', 's09-tile__wk', 'contests, pooled'));
    all.appendChild(el('span', 's09-tile__topics', weekLabel(weeks[0], true).split(', ')[1] + '–' + String(d8(weeks[weeks.length - 1].window_end).y).slice(2)));
    all.addEventListener('click', function () { select(-1, true); });
    row.appendChild(all);
    tiles = [all];
    weeks.forEach(function (w, i) {
      var b = el('button', 's09-tile' + (w.contest === REAPER ? ' s09-tile--reaper' : ''));
      b.type = 'button';
      b.setAttribute('aria-pressed', 'false');
      var id = w.cartoon_file_id;
      var img = el('img', 's09-tile__img');
      img.src = id === REAPER ? 'img/cartoon_636.jpg' : 'img/uniform/' + id + '.jpg';
      img.alt = '';
      img.loading = 'lazy';
      img.decoding = 'async';
      img.width = 96; img.height = 72;
      b.appendChild(img);
      var head = el('span', 's09-tile__no', w.contest === REAPER ? 'Reaper' : 'No. ' + w.contest);
      b.appendChild(head);
      var unsure = !!(w.date_caveat || w.long_window_probable);
      var wk = el('span', 's09-tile__wk', (unsure ? '≈ ' : '') + weekLabel(w));
      b.appendChild(wk);
      var topics = w.top_topics.filter(function (t) { return !/\(control\)/.test(t.label); }).slice(0, 2)
        .map(function (t) { return t.label; });
      b.appendChild(el('span', 's09-tile__topics', topics.join(', ')));
      var sh = el('span', 's09-tile__share');
      var bar = el('i');
      bar.style.width = Math.max(4, 100 * w.topical_share / maxShare) + '%';
      var barBox = el('span', 's09-tile__bar'); barBox.appendChild(bar);
      sh.appendChild(barBox);
      sh.appendChild(el('span', null, pct(w.topical_share) + ' news'));
      b.appendChild(sh);
      b.setAttribute('aria-label', 'Contest ' + w.contest + (w.contest === REAPER ? ', the Reaper' : '') + ', week of ' +
        weekLabel(w, true) + '. Top topics: ' + topics.join(', ') + '. ' + pct(w.topical_share) + ' of captions name the news.');
      b.addEventListener('click', function () { select(i, true); });
      row.appendChild(b);
      tiles.push(b);
    });
    row.addEventListener('keydown', function (e) {
      var k = e.key, cur = tiles.indexOf(document.activeElement);
      if (cur < 0) return;
      var nx = k === 'ArrowRight' ? cur + 1 : k === 'ArrowLeft' ? cur - 1 : k === 'Home' ? 0 : k === 'End' ? tiles.length - 1 : -2;
      if (nx === -2) return;
      e.preventDefault();
      nx = Math.max(0, Math.min(tiles.length - 1, nx));
      tiles[nx].focus();
      select(nx - 1, true);
    });
    var note = el('p', 's09-tiles__note', '≈ submission dates uncertain by a day or more (timing only; votes unaffected).');
    row.parentNode.appendChild(note);
    $$('.s09-arrow').forEach(function (a) {
      a.addEventListener('click', function () {
        var nx = Math.max(-1, Math.min(weeks.length - 1, state.sel + Number(a.getAttribute('data-move'))));
        select(nx, true);
      });
    });
  }
  function scrollTileIntoView(i) {
    var t = tiles[i + 1];
    if (!t) return;
    var l = t.offsetLeft - row.offsetLeft, w = t.offsetWidth;
    if (l < row.scrollLeft || l + w > row.scrollLeft + row.clientWidth) {
      var to = Math.max(0, l - (row.clientWidth - w) / 2);
      if (row.scrollTo) row.scrollTo({ left: to, behavior: CW.reduced ? 'auto' : 'smooth' });
      else row.scrollLeft = to;
    }
  }
  function select(i, user) {
    state.sel = i;
    tiles.forEach(function (t, k) { t.setAttribute('aria-pressed', String(k === i + 1)); });
    scrollTileIntoView(i);
    render();
    if (user) {
      if (i < 0) CW.announce(live, 'All contests pooled: news captions get ' + pp(S.matched.extreme_gap_pp) + ' more extreme votes.');
      else CW.announce(live, 'Contest ' + weeks[i].contest + ': news captions get ' + pp(per[i].extreme_gap_pp) +
        ' more extreme votes, from ' + per[i].topical_captions + ' news captions.');
    }
  }

  /* ---------------- modes ---------------- */
  function setMode(m) {
    state.mode = m;
    $$('.s09-mode').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-mode') === m)); });
    render();
  }
  function wireModes() {
    $$('.s09-mode').forEach(function (b) {
      b.addEventListener('click', function () { setMode(b.getAttribute('data-mode')); });
    });
  }
  var reaperIdx = -1;
  function applyStep(i) {
    if (!W) return;
    if (reaperIdx < 0) weeks.forEach(function (w, k) { if (w.contest === REAPER) reaperIdx = k; });
    if (i === 0) { state.sel = -1; setModeSilently('mix'); }
    else if (i === 1) { state.sel = -1; setModeSilently('magnify'); }
    else if (i === 2) { state.sel = reaperIdx; setModeSilently('magnify'); }
    else { state.sel = reaperIdx; setModeSilently('strips'); }
    tiles.forEach(function (t, k) { t.setAttribute('aria-pressed', String(k === state.sel + 1)); });
    scrollTileIntoView(state.sel);
    render();
  }
  function setModeSilently(m) {
    state.mode = m;
    $$('.s09-mode').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-mode') === m)); });
  }
  function wireScrolly() {
    var narrow = function () { return window.innerWidth < 900; };   // B1 G3: stacked stage below 900px
    var sc = CW.scrolly({
      steps: $$('.s09-scrolly .step'),
      offset: 0.55,
      onProgress: function () {},   // also listen to scroll: big jumps (nav links) must still update the step
      onStep: function (o) { if (!narrow()) applyStep(o.index); }
    });
    $$('[data-go]').forEach(function (b) {
      b.addEventListener('click', function () {
        var i = Number(b.getAttribute('data-go'));
        applyStep(i);
        if (sc && sc.go) sc.go(i);
        if (narrow()) {
          var st = $('.s09-stage');
          st.scrollIntoView({ behavior: CW.reduced ? 'auto' : 'smooth', block: 'start' });
        }
        CW.announce(live, b.textContent + ': chart updated.');
      });
    });
  }

  /* ---------------- render ---------------- */
  function current() {
    if (state.sel < 0) return { t: S.matched.topical, p: S.matched.plain, gap: S.matched.extreme_gap_pp, ci: S.matched.ci95_pp, n: null };
    var q = per[state.sel];
    return { t: q.topical, p: q.plain_matched, gap: q.extreme_gap_pp, ci: null, n: q.topical_captions };
  }
  function render(resizeOnly) {
    if (!W) return;
    var w = state.sel >= 0 ? weeks[state.sel] : null;
    panelTitle.textContent = w
      ? (w.contest === REAPER ? 'The Reaper, contest ' : 'Contest ') + w.contest + ', week of ' + weekLabel(w, true) + ', ' + per[state.sel].topical_captions + ' news captions'
      : 'All ' + weeks.length + ' contests, pooled';
    cap.textContent = CAPS[state.mode];
    // per-contest views are a website recomputation (W1 G3 I3)
    recomp.hidden = !(state.sel >= 0 || state.mode === 'strips');
    syncStepCap();
    chart.textContent = '';
    chart.setAttribute('data-mode', state.mode);
    if (state.mode === 'mix') drawMix(resizeOnly);
    else if (state.mode === 'magnify') drawMagnify(resizeOnly);
    else drawStrips();
  }

  var VOTES = [['not_funny', 'unfunny', 'Not funny'], ['somewhat', 'somewhat', 'Somewhat funny'], ['funny', 'funny', 'Funny']];

  function drawMix(still) {
    var c = current();
    var box = el('div', 's09-mix');
    [['News captions', c.t, true], ['Plain captions, same rating', c.p, false]].forEach(function (r) {
      var rw = el('div', 's09-mrow' + (r[2] ? ' s09-mrow--news' : ''));
      rw.appendChild(el('p', 's09-mrow__lab', r[0]));
      var bar = el('div', 's09-bar');
      bar.setAttribute('role', 'img');
      var vals = el('div', 's09-mrow__vals');
      var lab = [];
      VOTES.forEach(function (v) {
        var seg = el('span', 's09-seg s09-seg--' + v[1]);
        seg.style.width = (100 * r[1][v[0]]) + '%';
        bar.appendChild(seg);
        var val = el('span', 's09-val');
        val.appendChild(stampIcon(v[1]));
        val.appendChild(el('span', null, v[2] + ' ' + pct(r[1][v[0]])));
        vals.appendChild(val);
        lab.push(v[2] + ' ' + pct(r[1][v[0]]));
      });
      bar.setAttribute('aria-label', r[0] + ': ' + lab.join(', '));
      rw.appendChild(bar);
      rw.appendChild(vals);
      box.appendChild(rw);
      if (!still) grow(bar, 'scaleX(0)');
    });
    var n = el('p', 's09-mix__note note', 'At this scale the two bars look the same. Press Magnify.');
    box.appendChild(n);
    chart.appendChild(box);
  }

  function drawMagnify(still) {
    var c = current();
    var rows = VOTES.map(function (v) { return { k: v[1], name: v[2], d: 100 * (c.t[v[0]] - c.p[v[0]]) }; });
    rows.push({ k: 'both', name: 'Both extremes', d: rows[0].d + rows[2].d, total: true });
    var m = 0;
    rows.forEach(function (r) { m = Math.max(m, Math.abs(r.d)); });
    if (c.ci) m = Math.max(m, Math.abs(c.ci[1]));
    m = Math.max(2, Math.ceil(m * 1.3));   // headroom so value labels fit right of the bars
    function x(v) { return 50 + 50 * v / m; }
    var box = el('div', 's09-mag');
    var ax = el('div', 's09-mag__axis');
    ax.setAttribute('aria-hidden', 'true');
    for (var t = -m; t <= m; t++) {
      var tk = el('span', 's09-mag__tick' + (t === 0 ? ' s09-mag__tick--zero' : ''), t === 0 ? '0' : CW.num(t, 0, { sign: true }));
      tk.style.left = x(t) + '%';
      ax.appendChild(tk);
    }
    rows.forEach(function (r) {
      var rw = el('div', 's09-mag__row' + (r.total ? ' s09-mag__row--total' : ''));
      var lab = el('p', 's09-mag__lab');
      if (!r.total) lab.appendChild(stampIcon(r.k));
      lab.appendChild(el('span', null, r.name));
      rw.appendChild(lab);
      var tr = el('div', 's09-mag__track');
      tr.setAttribute('role', 'img');
      tr.setAttribute('aria-label', r.name + ': ' + pp(r.d) + ' for news captions');
      for (var g = -m; g <= m; g++) {
        var gl = el('i', 's09-mag__grid' + (g === 0 ? ' s09-mag__grid--zero' : ''));
        gl.style.left = x(g) + '%';
        tr.appendChild(gl);
      }
      var b = el('span', 's09-mag__bar s09-mag__bar--' + r.k);
      var lo = Math.min(0, r.d), hi = Math.max(0, r.d);
      b.style.left = x(lo) + '%';
      b.style.width = (x(hi) - x(lo)) + '%';
      b.style.transformOrigin = r.d >= 0 ? 'left center' : 'right center';
      tr.appendChild(b);
      if (r.total && c.ci) {
        var wh = el('span', 's09-mag__ci');
        wh.style.left = x(c.ci[0]) + '%';
        wh.style.width = (x(c.ci[1]) - x(c.ci[0])) + '%';
        wh.title = 'likely range';
        tr.appendChild(wh);
      }
      var v = el('span', 's09-mag__v', pp(r.d));
      var end = r.total && c.ci ? Math.max(r.d, c.ci[1]) : r.d;
      // labels never cross into the category column: negative values sit right of zero,
      // positive ones are clamped to the track's right edge
      var at = r.d >= 0 ? x(end) : x(0);
      v.style.left = 'min(calc(' + at + '% + 6px), calc(100% - 4.8em))';
      tr.appendChild(v);
      rw.appendChild(tr);
      box.appendChild(rw);
      if (!still) grow(b, 'scaleX(0)');
    });
    box.appendChild(ax);
    var note = el('p', 's09-mag__note note');
    note.textContent = 'Percentage points, news minus plain.' + (c.ci ? ' Whisker: likely range of the extremes gap.' : '') +
      ' Fewer lukewarm votes, more of both extremes.';
    box.appendChild(note);
    chart.appendChild(box);
  }

  function drawStrips() {
    var w = Math.max(280, chart.clientWidth);
    var narrow = w < 480;
    var padL = 12, padR = 12, rH = 138, top = 24;
    var h = top + rH * 2 + 4;
    var svg = CW.svg('svg', { width: w, height: h, viewBox: '0 0 ' + w + ' ' + h, 'class': 's09-strips', role: 'img',
      'aria-label': 'Two strips of one dot per contest. Rating gap: dots on both sides of zero. Split: every dot right of zero.' });
    var specs = [
      { key: 'rating_gap_sd', src: weeks, title: 'Points: rating gap, news minus plain (SD)', fact: 'a7_rating_above', word: 'ahead in', unit: ' SD', dp: 2 },
      { key: 'extreme_gap_pp', src: per, title: 'Split: extra extreme votes at equal rating (pp)', fact: 'a7_extreme_gap_above', word: 'right of zero in', unit: ' pp', dp: 1 }
    ];
    specs.forEach(function (sp, si) {
      var vals = sp.src.map(function (o) { return o[sp.key]; });
      var m = 0; vals.forEach(function (v) { m = Math.max(m, Math.abs(v)); });
      var step = m > 1.5 ? 1 : 0.5;
      m = Math.ceil(m / step) * step;
      var x0 = padL + 4, x1 = w - padR - 4;
      var X = function (v) { return x0 + (x1 - x0) * (v + m) / (2 * m); };
      var y0 = top + si * rH;
      var g = CW.svg('g', { 'class': 's09-strip' }, svg);
      CW.svg('text', { x: padL, y: y0 - 10, 'class': 's09-strip__title', text: sp.title }, g);
      var base = y0 + 76;
      CW.svg('line', { x1: x0, x2: x1, y1: base + 14, y2: base + 14, 'class': 'baseline' }, g);
      for (var t = -m; t <= m + 1e-9; t += step) {
        CW.svg('line', { x1: X(t), x2: X(t), y1: base - 50, y2: base + 18, 'class': Math.abs(t) < 1e-9 ? 's09-zero' : 'gridline' }, g);
        CW.svg('text', { x: X(t), y: base + 32, 'text-anchor': 'middle', text: Math.abs(t) < 1e-9 ? '0' : CW.num(t, step < 1 ? 1 : 0, { sign: true }) }, g);
      }
      // simple deterministic swarm: dots in a row, nudged up/down when they would overlap
      var r = narrow ? 5 : 6, placed = [];
      var order = vals.map(function (v, i) { return i; }).sort(function (a, b) { return vals[a] - vals[b]; });
      order.forEach(function (i) {
        var cx = X(vals[i]), dy = 0, k = 0;
        for (;;) {
          var ok = true;
          for (var j = 0; j < placed.length; j++) {
            var p = placed[j];
            if (Math.abs(p.x - cx) < 2 * r + 1 && Math.abs(p.dy - dy) < 2 * r + 1) { ok = false; break; }
          }
          if (ok) break;
          k++; dy = -k * (2 * r + 1) * 0.92;   // stack upwards, never into the axis labels
          if (k > 5) break;
        }
        placed.push({ x: cx, dy: dy, i: i });
      });
      placed.forEach(function (p) {
        var cy = base + p.dy, sel = p.i === state.sel, wk = weeks[p.i];
        var dot = CW.svg('circle', { cx: p.x, cy: cy, r: r, 'class': 's09-dot' + (sel ? ' is-sel' : '') }, g);
        dot.addEventListener('click', function () { select(p.i, true); });
        var tt = CW.svg('title', { text: 'Contest ' + wk.contest + ': ' + CW.num(vals[p.i], sp.dp, { sign: true, unit: sp.unit }) }, dot);
        void tt;
        if (wk.contest === REAPER) CW.svg('circle', { cx: p.x, cy: cy, r: r + 3.5, 'class': 'r636' }, g);
        if (sel) CW.svg('circle', { cx: p.x, cy: cy, r: r + 7, 'class': 's09-selring' }, g);
      });
      var f = CW.fact(sp.fact);
      var cnt = CW.svg('text', { x: w < 560 ? padL : w - padR, y: w < 560 ? y0 + 8 : y0 - 10, 'text-anchor': w < 560 ? 'start' : 'end', 'class': 's09-strip__count', text: sp.word + ' ' + (f ? f.display : '') }, g);
      void cnt;
    });
    var lab = CW.svg('text', { x: padL, y: h - 4, 'class': 's09-strip__hint', text: '← plain ahead' }, svg);
    void lab;
    CW.svg('text', { x: w - padR, y: h - 4, 'text-anchor': 'end', 'class': 's09-strip__hint', text: 'news ahead →' }, svg);
    chart.appendChild(svg);
    var leg = el('p', 's09-strip__legend note');
    leg.appendChild(el('span', 's09-leg-ring'));
    leg.appendChild(document.createTextNode(' the Reaper'));
    if (state.sel >= 0 && weeks[state.sel].contest !== REAPER) {
      leg.appendChild(el('span', 's09-leg-sel'));
      leg.appendChild(document.createTextNode(' contest ' + weeks[state.sel].contest));
    }
    chart.appendChild(leg);
  }

  /* ---------------- table twin ---------------- */
  function buildTable() {
    var tb = $('#s09-table tbody');
    weeks.forEach(function (w, i) {
      var tr = document.createElement('tr');
      var cells = [
        ['Contest', String(w.contest) + (w.contest === REAPER ? ' (Reaper)' : ''), false],
        ['Week', weekLabel(w, true) + (w.date_caveat || w.long_window_probable ? ' (dates uncertain)' : ''), false],
        ['Top topics', w.top_topics.slice(0, 3).map(function (t) { return t.label; }).join(', '), false],
        ['News share', pct(w.topical_share), true],
        ['Rating gap (SD)', CW.num(w.rating_gap_sd, 2, { sign: true }), true],
        ['Split (pp)', CW.num(per[i].extreme_gap_pp, 2, { sign: true }), true]
      ];
      cells.forEach(function (c) {
        var td = el('td', c[2] ? 'num' : null, c[1]);
        td.setAttribute('data-label', c[0]);
        tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
  }

  /* ---------------- stamps ---------------- */
  var ICON = {
    pass: 'M4.5 12.8 L9.6 18.2 L19.8 5.4',
    fail: 'M5.6 5.2 L18.6 18.9 M18.9 5.5 L5.3 18.4',
    neutral: 'M5 9.4 L19.2 9 M5.2 15.2 L19 14.8',
    mixed: 'M4 13 Q8 7.5 12 12.4 Q16 17.4 20.2 11.6',
    weak: 'M4 13 Q8 7.5 12 12.4 Q16 17.4 20.2 11.6',
    warning: 'M12 4.4 L11.8 14.6 M11.9 19.2 L12 19.6'
  };
  function buildStamps(C) {
    var box = $('#s09-stamps'), list = $('#s09-attn-list');
    var robust = C.checks.filter(function (c) { return !/^attention/.test(c.id); });
    var attn = C.checks.filter(function (c) { return /^attention/.test(c.id); });
    robust.forEach(function (c, i) {
      var wrap = el('div', 's09-stamp s09-stamp--' + c.verdict);
      var b = el('button', 's09-stamp__btn');
      b.type = 'button';
      b.setAttribute('aria-expanded', 'false');
      b.setAttribute('aria-controls', 's09-st-' + c.id);
      var mark = el('span', 's09-stamp__mark');
      var ic = CW.svg('svg', { viewBox: '0 0 24 24', 'class': 's09-stamp__icon', 'aria-hidden': 'true', focusable: 'false' });
      CW.svg('path', { d: ICON[c.verdict] || ICON.neutral }, ic);
      mark.appendChild(ic);
      mark.appendChild(el('span', 's09-stamp__label', c.label));
      mark.style.setProperty('--tilt', ((i % 3) - 1) * 1.6 - 1 + 'deg');
      b.appendChild(mark);
      b.appendChild(el('span', 's09-stamp__q', c.question));
      var res = el('p', 's09-stamp__res', c.result);
      res.id = 's09-st-' + c.id;
      res.hidden = true;
      if (c.caveat) {
        res.appendChild(document.createElement('br'));
        res.appendChild(el('span', 's09-stamp__cav', 'Caveat: ' + c.caveat));
      }
      b.addEventListener('click', function () {
        var open = b.getAttribute('aria-expanded') !== 'true';
        b.setAttribute('aria-expanded', String(open));
        res.hidden = !open;
        wrap.classList.toggle('is-open', open);
        if (open && !CW.reduced && mark.animate) {
          mark.animate([
            { transform: 'scale(1.18) rotate(-6deg)' },
            { transform: 'scale(1) rotate(var(--tilt))' }
          ], { duration: 180, easing: 'cubic-bezier(.3,.7,.2,1)' });
        }
      });
      wrap.appendChild(b);
      wrap.appendChild(res);
      box.appendChild(wrap);
    });
    var all = el('button', 'linkish s09-stamps__all', 'Open every stamp');
    all.type = 'button';
    all.addEventListener('click', function () {
      var btns = $$('.s09-stamp__btn');
      var openAll = btns.some(function (b) { return b.getAttribute('aria-expanded') !== 'true'; });
      btns.forEach(function (b) {
        b.setAttribute('aria-expanded', String(openAll));
        document.getElementById(b.getAttribute('aria-controls')).hidden = !openAll;
        b.parentNode.classList.toggle('is-open', openAll);
      });
      all.textContent = openAll ? 'Close every stamp' : 'Open every stamp';
    });
    box.parentNode.insertBefore(all, box.nextSibling);
    attn.forEach(function (c) {
      var li = el('li');
      li.appendChild(el('b', null, c.question + ' '));
      li.appendChild(el('span', 's09-attn__lab', '(' + c.label + ') '));
      li.appendChild(document.createTextNode(c.result));
      list.appendChild(li);
    });
  }
});
