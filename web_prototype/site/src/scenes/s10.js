/* s10 — Extension 2016–2024 (owner B5).
 * 378-contest timeline (topical share, COVID layer, epoch bands, regime underline, split per era),
 * "Remove COVID captions" toggle (post hoc for some eras), regime forest, finalist ink dots. */
CW.ready(function () {
  'use strict';
  var root = document.getElementById('s10');
  if (!root) return;
  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var REAPER = 636;
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function dt(s) { var p = s.split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function dlabel(s, day) { var p = s.split('-'); return (day ? MON[+p[1] - 1] + ' ' + (+p[2]) + ', ' : MON[+p[1] - 1] + ' ') + p[0]; }
  function pp(x, dp) { return CW.num(x, dp == null ? 2 : dp, { sign: true, unit: ' pp' }); }

  var tlBox = $('#s10-tl'), readout = $('#s10-readout'), covidBtn = $('#s10-covid');
  var stepCap = $('#s10-stepcap'), stepEls = $$('.s10-scrolly .step'), lastCap = -1;
  $('.s10-scrolly').classList.add('s10-js');
  // phones (W2 G3 I5): the active step's text sits under the state buttons
  function syncStepCap() {
    var i = st.covid ? 3 : Math.min(st.step, 2);
    if (i === lastCap || !stepEls[i]) return;
    lastCap = i;
    var src = stepEls[i].querySelector('p');
    stepCap.textContent = '';
    if (src) stepCap.appendChild(src.cloneNode(true));
  }
  var T = null, R = null, F = null;
  var st = { covid: false, step: 0 };
  var epochRows = {};   // code -> {with, without}
  var tl = null;        // drawn timeline handles

  Promise.all([CW.data('ext_timeline'), CW.data('ext_split_by_regime')]).then(function (r) {
    T = r[0]; R = r[1];
    R.rows.forEach(function (row) {
      var code = row.label.split(' ')[0];
      if (row.section === 'epoch') (epochRows[code] = epochRows[code] || {}).with = row;
      if (row.section === 'epoch_no_covid') (epochRows[code] = epochRows[code] || {}).without = row;
    });
    T.contests.sort(function (a, b) { return dt(a.deadline) - dt(b.deadline); });
    drawTimeline();
    buildTable();
    drawForest();
    wireTimeline();
    if (window.ResizeObserver) {
      var lw = tlBox.clientWidth;
      new ResizeObserver(function () {
        if (Math.abs(tlBox.clientWidth - lw) > 2) { lw = tlBox.clientWidth; drawTimeline(); drawForest(); }
      }).observe($('#s10-tl-scroll'));
    }
  }).catch(function (e) { console.error('[s10] data', e); });

  CW.data('ext_finalists').then(function (f) { F = f; initFinalists(); }).catch(function (e) { console.error('[s10] finalists', e); });

  /* ================= timeline ================= */
  function drawTimeline() {
    var host = $('#s10-tl-scroll');
    var w = Math.max(600, host.clientWidth);
    var C = T.contests, E = T.epochs;
    var mL = 34, mR = 10, top = 62;
    var shareH = 150, gapTop = top + shareH + 34, gapH = 96, regY = gapTop + gapH + 16, h = regY + 58;
    var t0 = dt(E[0].start) - 6 * 864e5, t1 = dt(E[E.length - 1].end) + 6 * 864e5;
    var X = function (s) { return mL + (w - mL - mR) * (dt(s) - t0) / (t1 - t0); };
    var maxS = Math.ceil(Math.max.apply(null, C.map(function (c) { return c.topical_pct; })) / 5) * 5;
    var YS = function (v) { return top + shareH - shareH * v / maxS; };
    var gmax = 1.8;
    var YG = function (v) { return gapTop + gapH - gapH * Math.max(0, v) / gmax; };

    tlBox.textContent = '';
    tlBox.style.width = w + 'px';
    var svg = CW.svg('svg', { width: w, height: h, viewBox: '0 0 ' + w + ' ' + h, 'class': 's10-svg', tabindex: '0',
      role: 'group', 'aria-label': 'Timeline of ' + C.length + ' contests. Use the left and right arrow keys to read each contest.',
      'aria-describedby': 's10-readout' });
    tlBox.appendChild(svg);
    $('#s10-swipe').hidden = host.clientWidth >= w - 1;

    // epoch bands + labels
    var gBands = CW.svg('g', { 'class': 's10-bands' }, svg);
    var bands = {};
    E.forEach(function (e, i) {
      var xa = i === 0 ? mL : (X(E[i - 1].end) + X(e.start)) / 2;
      var xb = i === E.length - 1 ? w - mR : (X(e.end) + X(E[i + 1].start)) / 2;
      var g = CW.svg('g', { 'class': 's10-band' + (i % 2 ? ' s10-band--odd' : '') + (e.epoch === 'P3' ? ' s10-band--covid' : '') }, gBands);
      CW.svg('rect', { x: xa, y: 0, width: xb - xa, height: regY + 10, 'class': 's10-band__bg' }, g);
      // label: wrap the name into at most two lines that fit, else the code
      var words = e.name.split(' '), lines = [''], maxw = xb - xa - 6, cw = 7.3;
      words.forEach(function (wd) {
        var cur = lines[lines.length - 1];
        if (!cur) lines[lines.length - 1] = wd;
        else if ((cur.length + 1 + wd.length) * cw <= maxw) lines[lines.length - 1] = cur + ' ' + wd;
        else lines.push(wd);
      });
      var fits = lines.length <= 2 && lines.every(function (l) { return l.length * cw <= maxw; });
      if (!fits) lines = [e.epoch];
      lines.forEach(function (l, k) {
        CW.svg('text', { x: xa + 4, y: 15 + k * 14, 'class': 's10-band__lab', text: l }, g);
      });
      bands[e.epoch] = { g: g, xa: xa, xb: xb };
    });

    // share lane axis
    var gS = CW.svg('g', { 'class': 's10-share' }, svg);
    for (var v = 0; v <= maxS; v += 5) {
      CW.svg('line', { x1: mL, x2: w - mR, y1: YS(v), y2: YS(v), 'class': v === 0 ? 'baseline' : 'gridline' }, gS);
      CW.svg('text', { x: mL - 6, y: YS(v) + 4, 'text-anchor': 'end', text: v + (v === maxS ? '%' : '') }, gS);
    }
    CW.svg('text', { x: mL - 30, y: top - 12, 'class': 's10-lane__title', text: 'Captions naming the news, % of each contest' }, gS);

    // COVID layer
    var plotW = w - mL - mR, bw = Math.max(1.2, plotW / C.length * 0.95);
    var gCov = CW.svg('g', { 'class': 's10-covlayer' }, gS);
    C.forEach(function (c) {
      if (!(c.covid_pct > 0)) return;
      var x = X(c.deadline);
      CW.svg('rect', { x: x - bw / 2, y: YS(c.covid_pct), width: bw, height: YS(0) - YS(c.covid_pct) }, gCov);
    });
    var p3 = bands.P3;
    CW.svg('text', { x: p3 ? p3.xb + 4 : mL, y: YS(maxS * 0.8), 'class': 's10-covlab', text: '← pale: COVID captions' }, gS);

    // dots
    var gD = CW.svg('g', { 'class': 's10-dots' }, gS);
    var r = w > 900 ? 2.8 : 2.4, dots = [];
    C.forEach(function (c) {
      var x = X(c.deadline), y = YS(c.topical_pct);
      var hollow = c.q3_gap_pp == null;
      var d = CW.svg('circle', { cx: x, cy: y, r: hollow ? r + 0.4 : r, 'class': 's10-dot' + (hollow ? ' s10-dot--hollow' : '') }, gD);
      dots.push({ c: c, el: d, x: x, y: y, dy: YS(Math.max(0, c.topical_pct - (c.covid_pct || 0))) - y });
    });
    var reaper = null;
    dots.forEach(function (o) {
      if (o.c.contest === REAPER) {
        reaper = CW.svg('g', { 'class': 's10-reaper' }, gS);
        CW.svg('circle', { cx: o.x, cy: o.y, r: 7, 'class': 'r636' }, reaper);
        CW.svg('path', { d: 'M' + o.x + ' ' + (o.y - 8) + 'V' + (o.y - 26), 'class': 's10-reaper__lead' }, reaper);
        CW.svg('text', { x: o.x, y: o.y - 30, 'text-anchor': 'middle', 'class': 's10-reaper__lab', text: 'Reaper' }, reaper);
      }
    });

    // split lane
    var gG = CW.svg('g', { 'class': 's10-gap' }, svg);
    CW.svg('text', { x: mL - 30, y: gapTop - 14, 'class': 's10-lane__title', text: 'The split: extra extreme votes (pp), by era' }, gG);
    [0, 0.5, 1, 1.5].forEach(function (t) {
      CW.svg('line', { x1: mL, x2: w - mR, y1: YG(t), y2: YG(t), 'class': t === 0 ? 'baseline' : 'gridline' }, gG);
      CW.svg('text', { x: mL - 6, y: YG(t) + 4, 'text-anchor': 'end', text: t === 0 ? '0' : CW.num(t, 1) }, gG);
    });
    var core = R.core_reference_pp;
    CW.svg('line', { x1: mL, x2: w - mR, y1: YG(core), y2: YG(core), 'class': 's10-core' }, gG);
    CW.svg('text', { x: w - mR - 2, y: YG(core) - 5, 'text-anchor': 'end', 'class': 's10-core__lab', text: 'core season ' + pp(core, 1) }, gG);
    var marks = {};
    E.forEach(function (e) {
      var b = bands[e.epoch], rows = epochRows[e.epoch];
      if (!b || !rows || !rows.with) return;
      var g = CW.svg('g', { 'class': 's10-era' }, gG);
      var x0 = b.xa + 3, x1 = b.xb - 3;
      var ci = CW.svg('rect', { x: x0, width: x1 - x0, 'class': 's10-era__ci' }, g);
      var ln = CW.svg('line', { x1: x0, x2: x1, 'class': 's10-era__m' }, g);
      var lab = CW.svg('text', { x: (x0 + x1) / 2, 'text-anchor': 'middle', 'class': 's10-era__v' }, g);
      marks[e.epoch] = { g: g, ci: ci, ln: ln, lab: lab, rows: rows };
    });

    // regime underline
    var gR = CW.svg('g', { 'class': 's10-reg' }, svg);
    C.forEach(function (c) {
      CW.svg('rect', { x: X(c.deadline) - bw / 2, y: regY, width: bw, height: 8, 'class': c.regime === 'U' ? 's10-reg--u' : 's10-reg--a' }, gR);
    });
    var span = {};
    C.forEach(function (c) {
      if (c.regime === 'U') return;
      var s = span[c.regime] = span[c.regime] || { a: Infinity, b: -Infinity };
      s.a = Math.min(s.a, X(c.deadline)); s.b = Math.max(s.b, X(c.deadline));
    });
    var names = {};
    T.regimes.forEach(function (g) { names[g.regime] = g.name.replace(/\s*\(.*\)$/, ''); });
    Object.keys(span).forEach(function (k) {
      var s = span[k], y = regY + 14;
      CW.svg('path', { d: 'M' + s.a + ' ' + (y + 4) + 'V' + y + 'H' + s.b + 'V' + (y + 4), 'class': 's10-reg__br' }, gR);
      var full = k + ' ' + names[k];
      var txt = full.length * 7 <= s.b - s.a ? full : k;
      CW.svg('text', { x: (s.a + s.b) / 2, y: y + 16, 'text-anchor': 'middle', 'class': 's10-reg__lab', text: txt }, gR);
    });
    // years
    var y0 = +E[0].start.slice(0, 4) + 1, y1 = +E[E.length - 1].end.slice(0, 4);
    for (var yr = y0; yr <= y1; yr++) {
      var xx = X(yr + '-01-01');
      CW.svg('line', { x1: xx, x2: xx, y1: regY + 34, y2: regY + 40, 'class': 's10-tick' }, gR);
      CW.svg('text', { x: xx, y: regY + 54, 'text-anchor': 'middle', text: String(yr) }, gR);
    }
    var label16 = CW.svg('text', { x: mL, y: regY + 54, 'text-anchor': 'start', text: E[0].start.slice(0, 4) }, gR);
    void label16;

    var focusRing = CW.svg('circle', { r: 6, 'class': 's10-focus', visibility: 'hidden' }, svg);
    tl = { svg: svg, dots: dots, marks: marks, bands: bands, YG: YG, gS: gS, gG: gG, focusRing: focusRing, X: X, w: w };
    applyState(true);
  }

  function applyState(instant) {
    if (!tl) return;
    var svg = tl.svg;
    svg.classList.toggle('is-nocovid', st.covid);
    svg.classList.toggle('em-gap', st.step === 1);
    svg.classList.toggle('em-covid', st.step >= 2);
    tl.dots.forEach(function (o) {
      o.el.style.transform = st.covid && o.dy ? 'translateY(' + o.dy.toFixed(2) + 'px)' : '';
    });
    Object.keys(tl.marks).forEach(function (k) {
      var m = tl.marks[k], row = st.covid && m.rows.without ? m.rows.without : m.rows.with;
      var y = tl.YG(row.mean_pp), oldY = +m.ln.getAttribute('y1') || y;
      m.ci.setAttribute('y', tl.YG(row.high_pp));
      m.ci.setAttribute('height', Math.max(1, tl.YG(row.low_pp) - tl.YG(row.high_pp)));
      m.ln.setAttribute('y1', y); m.ln.setAttribute('y2', y);
      m.lab.setAttribute('y', tl.YG(row.high_pp) - 5);
      m.lab.textContent = CW.num(row.mean_pp, 2, { sign: true });
      m.g.classList.toggle('is-ph', !!(st.covid && row.post_hoc));
      if (!instant && !CW.reduced && m.g.animate && Math.abs(oldY - y) > 0.5) {
        m.g.animate([{ transform: 'translateY(' + (oldY - y) + 'px)' }, { transform: 'none' }], { duration: 600, easing: 'cubic-bezier(.3,.7,.2,1)' });
      }
    });
    covidBtn.setAttribute('aria-pressed', String(st.covid));
    $$('.s10-view').forEach(function (b) { b.setAttribute('aria-pressed', String(!st.covid && Number(b.getAttribute('data-view')) === Math.min(st.step, 2))); });
    syncStepCap();
    covidBtn.textContent = st.covid ? 'Put COVID captions back' : 'Remove COVID captions';
  }

  function setCovid(on, announce) {
    st.covid = on;
    applyState(false);
    if (announce) {
      var p = epochRows.P3;
      CW.announce(readout, on
        ? 'COVID captions counted as plain (post hoc for most eras). The COVID era split moves from ' + pp(p.with.mean_pp) + ' to ' + pp(p.without.mean_pp) + '.'
        : 'COVID captions back in. The COVID era split is ' + pp(p.with.mean_pp) + '.');
    }
  }
  covidBtn.addEventListener('click', function () {
    setCovid(!st.covid, true);
    // on a narrow screen the chart scrolls sideways: bring the COVID era into view
    var sc = $('#s10-tl-scroll');
    if (tl && tl.bands.P3 && sc.scrollWidth > sc.clientWidth + 4) {
      var to = Math.max(0, (tl.bands.P3.xa + tl.bands.P3.xb) / 2 - sc.clientWidth / 2);
      if (sc.scrollTo) sc.scrollTo({ left: to, behavior: CW.reduced ? 'auto' : 'smooth' }); else sc.scrollLeft = to;
    }
  });

  $$('.s10-view').forEach(function (b) {
    b.addEventListener('click', function () {
      applyStep(Number(b.getAttribute('data-view')));
      CW.announce(readout, b.textContent + ': chart updated.');
    });
  });
  function applyStep(i) {
    st.step = i;
    st.covid = i === 3;
    applyState(false);
  }

  function wireTimeline() {
    var narrow = function () { return window.innerWidth < 900; };   // B1 G3: stacked stage below 900px
    var sc = CW.scrolly({ steps: $$('.s10-scrolly .step'), offset: 0.55, onProgress: function () {}, onStep: function (o) { if (!narrow()) applyStep(o.index); } });
    $$('[data-go]').forEach(function (b) {
      b.addEventListener('click', function () {
        var i = Number(b.getAttribute('data-go'));
        applyStep(i);
        if (sc && sc.go) sc.go(i);
        if (narrow()) $('.s10-stage').scrollIntoView({ behavior: CW.reduced ? 'auto' : 'smooth', block: 'start' });
        CW.announce(readout, b.textContent + ': chart updated.');
      });
    });
    // reading contests: pointer + arrow keys
    var cur = -1;
    function show(i, focus) {
      if (!tl) return;
      i = Math.max(0, Math.min(tl.dots.length - 1, i));
      cur = i;
      var o = tl.dots[i], c = o.c;
      var y = o.y + (st.covid ? o.dy : 0);
      tl.focusRing.setAttribute('cx', o.x); tl.focusRing.setAttribute('cy', y);
      tl.focusRing.setAttribute('visibility', 'visible');
      var reg = {};
      T.regimes.forEach(function (g) { reg[g.regime] = g.name; });
      var share = st.covid ? Math.max(0, c.topical_pct - (c.covid_pct || 0)) : c.topical_pct;
      var txt = 'Contest ' + c.contest + (c.contest === REAPER ? ' (the Reaper)' : '') + ', ' + dlabel(c.deadline, true) + ', ' +
        reg[c.regime] + ' voting, ' + CW.num(share, 1, { unit: '%' }) + ' news captions' +
        (c.covid_pct > 0 && !st.covid ? ' (' + CW.num(c.covid_pct, 1, { unit: '%' }) + ' COVID)' : '') + ', ' +
        (c.q3_gap_pp == null ? 'split not measured: too few news captions' : 'split ' + pp(c.q3_gap_pp) + ' ± ' + CW.num(c.q3_se_pp, 2));
      if (focus) CW.announce(readout, txt); else readout.textContent = txt;
    }
    tlBox.addEventListener('pointermove', function (e) {
      if (!tl) return;
      var r = tl.svg.getBoundingClientRect(), x = e.clientX - r.left, best = 0, bd = Infinity;
      tl.dots.forEach(function (o, i) { var d = Math.abs(o.x - x); if (d < bd) { bd = d; best = i; } });
      if (bd < 12) show(best, false);
    });
    tlBox.addEventListener('keydown', function (e) {
      var k = e.key;
      if (['ArrowRight', 'ArrowLeft', 'Home', 'End'].indexOf(k) < 0) return;
      e.preventDefault();
      var n = cur < 0 ? 0 : k === 'ArrowRight' ? cur + 1 : k === 'ArrowLeft' ? cur - 1 : k === 'Home' ? 0 : tl.dots.length - 1;
      show(n, true);
      var sc2 = $('#s10-tl-scroll'), x = tl.dots[cur].x;
      if (x < sc2.scrollLeft + 20 || x > sc2.scrollLeft + sc2.clientWidth - 20) sc2.scrollLeft = x - sc2.clientWidth / 2;
    });
    tlBox.addEventListener('focusin', function () { if (cur < 0) show(0, true); });
  }

  /* ================= era table ================= */
  function buildTable() {
    var tb = $('#s10-table tbody');
    T.epochs.forEach(function (e) {
      var rows = epochRows[e.epoch] || {};
      var tr = document.createElement('tr');
      var wo = rows.without;
      [
        ['Era', e.epoch + ' ' + e.name, false],
        ['Dates', dlabel(e.start) + ' – ' + dlabel(e.end), false],
        ['Contests', String(e.contests), true],
        ['News share', CW.num(e.topical_pct, 1, { unit: '%' }), true],
        ['COVID share', CW.num(e.covid_pct, 1, { unit: '%' }), true],
        ['Split (pp)', rows.with ? CW.num(rows.with.mean_pp, 2, { sign: true }) + ' (' + CW.num(rows.with.low_pp, 2) + ' to ' + CW.num(rows.with.high_pp, 2) + ')' : '–', true],
        ['Without COVID', wo ? CW.num(wo.mean_pp, 2, { sign: true }) + (wo.post_hoc ? ' (post hoc)' : ' (planned)') : '–', true]
      ].forEach(function (c) {
        var td = el('td', c[2] ? 'num' : null, c[1]);
        td.setAttribute('data-label', c[0]);
        tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
  }

  /* ================= regime forest ================= */
  function drawForest() {
    var box = $('#s10-forest');
    var rows = R.rows.filter(function (r) { return r.section === 'overall' || r.section === 'regime'; });
    var lo = -0.2, hi = 1.8;
    var X = function (v) { return 100 * (v - lo) / (hi - lo); };
    box.textContent = '';
    var grid = el('div', 's10-fo');
    var names = { U: 'Even voting', A1: 'Mildly adaptive', A2: 'Strongly adaptive', A3: 'Floor and boosted top' };
    rows.forEach(function (r) {
      var code = r.label.split(' ')[0];
      var rw = el('div', 's10-fo__row' + (r.section === 'overall' ? ' s10-fo__row--all' : ''));
      var lab = el('p', 's10-fo__lab');
      var nm = r.section === 'regime' ? (names[code] || r.label) + ' (' + code + ')'
        : /anchor/i.test(r.label) ? 'Evenly voted (the 22 core contests plus one)' : /^All/.test(r.label) ? 'All contests' : r.label;
      lab.appendChild(el('span', 's10-fo__name', nm));
      lab.appendChild(el('span', 's10-fo__n', r.cartoons + ' contests, positive in ' + Math.round(r.positive)));
      rw.appendChild(lab);
      var tr = el('div', 's10-fo__track');
      [0, 0.5, 1, 1.5].forEach(function (t) {
        var g = el('i', 's10-fo__grid' + (t === 0 ? ' s10-fo__grid--zero' : ''));
        g.style.left = X(t) + '%';
        tr.appendChild(g);
      });
      var core = el('i', 's10-fo__core'); core.style.left = X(R.core_reference_pp) + '%'; tr.appendChild(core);
      if (r.null_band_pp) {
        var nb = el('span', 's10-fo__null');
        nb.style.left = X(r.null_band_pp[0]) + '%';
        nb.style.width = (X(r.null_band_pp[1]) - X(r.null_band_pp[0])) + '%';
        tr.appendChild(nb);
      }
      var ci = el('span', 's10-fo__ci');
      ci.style.left = X(r.low_pp) + '%';
      ci.style.width = (X(r.high_pp) - X(r.low_pp)) + '%';
      tr.appendChild(ci);
      var dot = el('span', 's10-fo__dot');
      dot.style.left = X(r.mean_pp) + '%';
      tr.appendChild(dot);
      rw.appendChild(tr);
      rw.appendChild(el('p', 's10-fo__v', CW.num(r.mean_pp, 2, { sign: true })));
      grid.appendChild(rw);
    });
    var ax = el('div', 's10-fo__axis');
    ax.setAttribute('aria-hidden', 'true');
    [0, 0.5, 1, 1.5].forEach(function (t) {
      var s = el('span', null, t === 0 ? '0' : CW.num(t, 1, { sign: true }));
      s.style.left = X(t) + '%';
      ax.appendChild(s);
    });
    var cl = el('span', 's10-fo__corelab', 'core season');
    cl.style.left = X(R.core_reference_pp) + '%';
    ax.appendChild(cl);
    grid.appendChild(ax);
    box.appendChild(grid);
  }

  /* ================= finalists: ink dots ================= */
  var finMode = 'all', finDrawn = false;
  function finData(mode) {
    if (mode === 'all') return { obs: F.overall.observed, exp: F.overall.expected };
    var row = F.rows.filter(function (r) { return r.split === 'all' && /covid captions become plain/i.test(r.variant); })[0];
    return { obs: row.observed, exp: row.expected };
  }
  function drawInk(animate) {
    var box = $('#s10-fin-ink');
    var d = finData(finMode);
    var w = Math.max(240, box.clientWidth);
    var D = w < 420 ? 22 : 26, gap = 8, per = Math.max(5, Math.min(20, Math.floor((w + gap) / (D + gap))));
    var nFull = Math.floor(d.exp), frac = d.exp - nFull, n = nFull + (frac > 0.01 ? 1 : 0);
    var nRows = Math.ceil(20 / per), h = nRows * (D + gap) + 4;
    box.textContent = '';
    var svg = CW.svg('svg', { width: w, height: h, viewBox: '0 0 ' + w + ' ' + h, 'aria-hidden': 'true', focusable: 'false', 'class': 's10-ink' });
    var defs = CW.svg('defs', null, svg);
    var hollows = [], fills = [];
    for (var i = 0; i < n; i++) {
      var cx = 2 + D / 2 + (i % per) * (D + gap), cy = 2 + D / 2 + Math.floor(i / per) * (D + gap);
      var circ = CW.svg('circle', { cx: cx, cy: cy, r: D / 2 - 1.5, 'class': 's10-ink__exp' }, svg);
      if (i === nFull && frac > 0.01) {
        var cp = CW.svg('clipPath', { id: 's10-clip-' + finMode }, defs);
        CW.svg('rect', { x: cx - D / 2, y: cy - D / 2, width: D * frac, height: D }, cp);
        circ.setAttribute('clip-path', 'url(#s10-clip-' + finMode + ')');
      }
      hollows.push(circ);
    }
    for (var j = 0; j < d.obs; j++) {
      var fx = 2 + D / 2 + (j % per) * (D + gap), fy = 2 + D / 2 + Math.floor(j / per) * (D + gap);
      fills.push(CW.svg('circle', { cx: fx, cy: fy, r: D / 2 - 3.5, 'class': 's10-ink__obs' }, svg));
    }
    box.appendChild(svg);
    if (animate && !CW.reduced && svg.animate) {
      hollows.forEach(function (c, k) {
        var len = Math.ceil(Math.PI * (D - 3)) + 1;
        c.style.strokeDasharray = len + ' ' + len;
        c.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }], { duration: 500, delay: k * 35, easing: 'cubic-bezier(.45,.05,.3,1)', fill: 'backwards' })
          .finished.then(function () { c.style.strokeDasharray = ''; }).catch(function () {});
      });
      fills.forEach(function (c, k) {
        c.style.transformOrigin = c.getAttribute('cx') + 'px ' + c.getAttribute('cy') + 'px';
        c.animate([{ transform: 'scale(0)', opacity: 0 }, { transform: 'scale(1.18)', opacity: 1, offset: 0.7 }, { transform: 'scale(1)', opacity: 1 }],
          { duration: 260, delay: hollows.length * 35 + 250 + k * 120, easing: 'ease-out', fill: 'backwards' });
      });
    }
    var lab = $('#s10-fin-ink');
    lab.setAttribute('aria-label', 'Shortlist: ' + d.obs + ' news captions picked by the editors, where a random draw predicts ' + CW.num(d.exp, 1) + '.');
  }
  function initFinalists() {
    var share = el('p', 's10-fin__share note');
    share.textContent = 'News captions were ' + CW.num(F.overall.share_of_submissions_pct, 1, { unit: '%' }) + ' of all entries in those ' + F.overall.contests + ' contests (mean per contest) but ' +
      CW.num(F.overall.share_of_finalists_pct, 1, { unit: '%' }) + ' of finalists.';
    $('#s10-fin-read').parentNode.insertBefore(share, $('#s10-fin-alt').nextSibling);
    drawInk(false);
    CW.onVisible($('#s10-fin-ink'), function () { if (!finDrawn) { finDrawn = true; drawInk(true); } }, { margin: 0.25 });
    $$('.s10-fin__btn').forEach(function (b) {
      b.addEventListener('click', function () {
        finMode = b.getAttribute('data-fin');
        $$('.s10-fin__btn').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
        var alt = finMode !== 'all';
        $('#s10-fin-alt').hidden = !alt;
        $('#s10-fin-read').hidden = alt;
        share.hidden = alt;
        drawInk(true);
        var d = finData(finMode);
        CW.announce('Shortlist ' + (alt ? 'without COVID captions, post hoc' : 'with all news captions') + ': ' + d.obs + ' picked where a random draw predicts ' + CW.num(d.exp, 1) + '.');
      });
    });
    if (window.ResizeObserver) {
      var box = $('#s10-fin-ink'), lw = box.clientWidth;
      new ResizeObserver(function () { if (Math.abs(box.clientWidth - lw) > 2) { lw = box.clientWidth; drawInk(false); } }).observe(box);
    }
  }
});
