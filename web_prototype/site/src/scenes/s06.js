/* s06 · Be original? 636 similarity cloud -> decile bars -> 22-pool curve -> per-pool beeswarm; image-fit aside. (B3)
 * Caption text is shown ONLY for points with allowlisted:true (design 5b); the trimmed file nulls all other text. */
CW.ready(function () {
  var root = document.getElementById('s06');
  if (!root) return;
  var S = CW.svg;
  var box = root.querySelector('#s06-box');
  var head = root.querySelector('#s06-head');
  var read = root.querySelector('#s06-read');
  var live = root.querySelector('#s06-live');
  var table = root.querySelector('#s06-table');
  var stBtns = Array.prototype.slice.call(root.querySelectorAll('.s06-st'));
  var subs = Array.prototype.slice.call(root.querySelectorAll('.s06-sub'));
  var mBtns = Array.prototype.slice.call(root.querySelectorAll('[data-measure]'));
  var kseg = root.querySelector('#s06-kseg');
  var wide = window.matchMedia('(min-width:900px)');

  function lin(d0, d1, r0, r1) { return function (v) { return r0 + (v - d0) / (d1 - d0) * (r1 - r0); }; }
  function ease(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  var anim = 0;
  function tween(ms, fn) {
    cancelAnimationFrame(anim);
    if (CW.reduced || ms <= 0) { fn(1); return; }
    var t0 = performance.now();
    (function frame(now) {
      var p = Math.min(1, (now - t0) / ms);
      fn(ease(p));
      if (p < 1) anim = requestAnimationFrame(frame);
    })(t0);
  }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function median(a) { var s = a.slice().sort(function (x, y) { return x - y; }); var m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; }

  /* ---------- image-fit aside (independent of the chart) ---------- */
  CW.data('families_examples').then(function (fx) {
    var ex = (fx.extras && fx.extras.drawing_635_image_fit_examples) || [];
    var list = root.querySelector('#s06-fit-list');
    ex.slice().sort(function (a, b) { return b.image_fit - a.image_fit; }).forEach(function (c) {
      var li = el('li');
      var slip = el('div', 'caption-slip');
      slip.appendChild(document.createTextNode('"' + c.caption + '"'));
      var meta = el('span', 'meta');
      meta.appendChild(el('span', null, 'Image fit: ' + c.fit_level + ' (' + CW.num(c.image_fit, 3) + ')'));
      meta.appendChild(el('span', null, 'Crowd rating: ' + CW.num(c.mean_rating, 2) + ' from ' + CW.num(c.votes) + ' votes'));
      slip.appendChild(meta);
      li.appendChild(slip);
      list.appendChild(li);
    });
  }).catch(function () {});

  /* ---------- state ---------- */
  var sim, rho, pts = [], readable = [], state = 0, sel = -1, measure = 'TF-IDF', kSel = '10';
  var svg = null, W = 0, H = 0, L = {}, dotEls = [], selRing, G = {};
  var COH = [
    { key: 'uniform22', cls: 's06-u', r: 1 },
    { key: 'uneven359', cls: 's06-a', r: 0.85 },
    { key: 'random540', cls: 's06-540', r: 1.3 }
  ];

  Promise.all([CW.data('similarity_636'), CW.data('rho_by_pool')]).then(function (r) {
    sim = r[0]; rho = r[1];
    var nojs = box.querySelector('.s06-nojs');
    if (nojs) nojs.remove();
    prep();
    buildK();
    buildTable();
    box.tabIndex = 0;
    box.setAttribute('role', 'group');
    box.setAttribute('aria-roledescription', 'caption map');
    box.setAttribute('aria-label', 'Caption map of the Reaper drawing. Left and right arrow keys step through the readable captions, from lonely to crowded.');
    draw();
    apply(false);
    var ro = new ResizeObserver(function () {
      if (Math.round(box.clientWidth) !== W || Math.round(box.clientHeight) !== H) { draw(); apply(false); }
    });
    ro.observe(box);
  }).catch(function () { /* the text carries the finding */ });

  function prep() {
    var j = rng(636);
    pts = sim.points.map(function (p) { return { p: p, jx: j() }; });
    readable = pts.filter(function (d) { return d.p.allowlisted && d.p.text; })
      .sort(function (a, b) { return a.p.density - b.p.density; });
    G.dec = sim.meta.mean_rating_by_density_decile_full_pool;
    G.top = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
    (sim.meta.density_decile_of_10_top_rated_captions || []).forEach(function (d) { G.top[d - 1]++; });
    G.curve = rho.tfidf_decile_curve_uniform22.mean_z_by_decile;
    G.pools = {};
    COH.forEach(function (c) { G.pools[c.key] = rho.pools.filter(function (p) { return p.cohort === c.key; }); });
  }

  /* ---------- controls ---------- */
  stBtns.forEach(function (b) { b.addEventListener('click', function () { go(+b.getAttribute('data-state'), true); }); });
  var stepEls = Array.prototype.slice.call(root.querySelectorAll('.step'));
  /* below 900px (stacked stage): one live caption under the buttons replaces the step stack (W2 G3 I5) */
  var cap = root.querySelector('#s06-cap');
  var kwrap = root.querySelector('#s06-kwrap');
  root.classList.add('s06-js');
  function setCap() {
    if (!cap) return;
    var st = stepEls.filter(function (e) { return +e.getAttribute('data-state') === state; })[0], p = st && st.querySelector('p');
    cap.textContent = '';
    if (p) Array.prototype.forEach.call(p.childNodes, function (n) { cap.appendChild(n.cloneNode(true)); });
  }
  setCap();
  CW.scrolly({ steps: stepEls, offset: 0.55, onStep: function (e) { if (wide.matches) go(+stepEls[e.index].getAttribute('data-state'), false); } });

  function go(i, announce) {
    if (i === state && svg) return;
    state = i;
    setCap();
    if (!svg) { stBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-state') === state)); }); return; }
    apply(true);
    if (announce && wide.matches) CW.announce(live, svg.getAttribute('aria-label'));
  }

  function pickFrom(lo, hi) {
    var c = readable.filter(function (d) { return d.p.density_decile >= lo && d.p.density_decile <= hi; });
    if (!c.length) return;
    var cur = sel >= 0 ? pts[sel] : null, pick;
    do { pick = c[Math.floor(Math.random() * c.length)]; } while (c.length > 1 && pick === cur);
    select(pts.indexOf(pick), true);
  }
  root.querySelector('#s06-lonely').addEventListener('click', function () { pickFrom(1, 2); });
  root.querySelector('#s06-crowded').addEventListener('click', function () { pickFrom(9, 10); });
  function step(dir) {
    if (!readable.length) return;
    var at = sel >= 0 ? readable.indexOf(pts[sel]) : -1;
    var n = at < 0 ? (dir > 0 ? 0 : readable.length - 1) : (at + dir + readable.length) % readable.length;
    select(pts.indexOf(readable[n]), true);
  }
  root.querySelector('#s06-prev').addEventListener('click', function () { step(-1); });
  root.querySelector('#s06-next').addEventListener('click', function () { step(1); });
  box.addEventListener('keydown', function (e) {
    if (state > 1) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { e.preventDefault(); step(1); }
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { e.preventDefault(); step(-1); }
    else if (e.key === 'Home') { e.preventDefault(); select(pts.indexOf(readable[0]), true); }
    else if (e.key === 'End') { e.preventDefault(); select(pts.indexOf(readable[readable.length - 1]), true); }
  });
  function nearest(e) {
    var r = box.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top, best = -1, bd = 18 * 18;
    for (var i = 0; i < pts.length; i++) {
      var q = state === 1 ? pts[i].k : pts[i].c, dx = q.x - px, dy = q.y - py, dd = dx * dx + dy * dy;
      if (dd < bd) { bd = dd; best = i; }
    }
    return best;
  }
  box.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse' || state > 1 || !svg) return;
    var i = nearest(e);
    if (i >= 0 && i !== sel) select(i, false);
  });
  box.addEventListener('click', function (e) {
    if (state > 1 || !svg) return;
    var i = nearest(e);
    if (i >= 0) select(i, false);
  });

  mBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      measure = b.getAttribute('data-measure');
      mBtns.forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      apply(true);
      CW.announce(live, svg ? svg.getAttribute('aria-label') : '');
    });
  });
  function buildK() {
    var ks = Object.keys(rho.official_k_sizes_fluency_adjusted_median.uniform22).sort(function (a, b) { return a - b; });
    ks.forEach(function (k) {
      var b = el('button', 'btn', k);
      b.type = 'button';
      b.setAttribute('aria-pressed', String(k === kSel));
      b.setAttribute('aria-label', k + ' nearest neighbours');
      b.addEventListener('click', function () {
        kSel = k;
        Array.prototype.forEach.call(kseg.children, function (o) { o.setAttribute('aria-pressed', String(o === b)); });
        moveML(true);
        setRead();
        if (svg) { svg.setAttribute('aria-label', label()); CW.announce(live, label()); }
      });
      kseg.appendChild(b);
    });
  }

  /* ---------- table twin ---------- */
  function buildTable() {
    table.textContent = '';
    table.createCaption().textContent = 'Crowdedness tenths, from the loneliest (1) to the most crowded (10)';
    var hr = table.insertRow();
    ['Tenth', 'Reaper: mean rating of all its captions', 'Reaper: how many of the 10 best captions', 'Even contests: mean z, word-overlap measure (post hoc)'].forEach(function (t) {
      var th = el('th', null, t); th.scope = 'col'; hr.appendChild(th);
    });
    for (var d = 0; d < 10; d++) {
      var tr = table.insertRow();
      [d + 1, CW.num(G.dec[d], 3), G.top[d], CW.num(G.curve[d], 2, { sign: true })].forEach(function (v) { tr.insertCell().textContent = String(v); });
    }
  }

  /* ---------- drawing ---------- */
  function star(cx, cy, r, parent) {
    var d = '';
    for (var i = 0; i < 10; i++) {
      var a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r;
      d += (i ? 'L' : 'M') + (cx + rr * Math.cos(a)).toFixed(1) + ' ' + (cy + rr * Math.sin(a)).toFixed(1);
    }
    return S('path', { d: d + 'Z', class: 's06-star' }, parent);
  }

  function draw() {
    W = Math.round(box.clientWidth); H = Math.round(box.clientHeight);
    if (W < 60 || H < 60) return;
    var narrow = W < 480;
    G.narrow = narrow;
    var old = box.querySelector('svg');
    svg = S('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, role: 'img' });

    /* cloud geometry: equal scale on both axes (only nearness means anything) */
    var xs = pts.map(function (d) { return d.p.x; }), ys = pts.map(function (d) { return d.p.y; });
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    var pad = 14, sc = Math.min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0));
    var ox = (W - (x1 - x0) * sc) / 2, oy = (H - (y1 - y0) * sc) / 2;
    /* column geometry (state 1) and shared axes (states 1-2) */
    var m = { l: narrow ? 38 : 46, r: 8, t: 40, b: 40 };
    var colW = (W - m.l - m.r) / 10;
    G.m = m; G.colW = colW;
    var yr = G.yr = lin(1, 1.7, H - m.b, m.t);
    pts.forEach(function (d) {
      d.c = { x: ox + (d.p.x - x0) * sc, y: oy + (y1 - d.p.y) * sc };
      d.k = { x: m.l + (d.p.density_decile - 0.5) * colW + (d.jx - 0.5) * colW * 0.62, y: yr(d.p.mean_rating) };
    });

    function xAxis(parent) {
      for (var i = 0; i < 10; i++) {
        if (!narrow || i === 0 || i === 9 || i % 3 === 0) S('text', { x: m.l + (i + 0.5) * colW, y: H - m.b + 17, 'text-anchor': 'middle', text: String(i + 1) }, parent);
      }
      S('text', { x: m.l, y: H - 6, text: '← lonely' }, parent);
      S('text', { x: W - m.r, y: H - 6, 'text-anchor': 'end', text: 'crowded →' }, parent);
      S('text', { x: (m.l + W - m.r) / 2, y: H - 6, 'text-anchor': 'middle', text: 'tenth' }, parent);
    }

    /* layer: decile bars of the Reaper (under the dots) */
    L.colsUnder = S('g', { class: 's06-layer', 'aria-hidden': 'true' }, svg);
    [1, 1.2, 1.4, 1.6].forEach(function (t) {
      S('line', { x1: m.l, x2: W - m.r, y1: Math.round(yr(t)) + .5, y2: Math.round(yr(t)) + .5, class: 's06-grid' }, L.colsUnder);
      S('text', { x: m.l - 6, y: yr(t) + 4, 'text-anchor': 'end', text: CW.num(t, 1) }, L.colsUnder);
    });
    G.dec.forEach(function (v, i) {
      var bx = m.l + i * colW + colW * 0.08;
      S('rect', { x: bx, y: yr(v), width: colW * 0.84, height: yr(1) - yr(v), class: 's06-bar d' + (i + 1), 'fill-opacity': .45 }, L.colsUnder);
    });
    S('line', { x1: m.l, x2: W - m.r, y1: yr(1), y2: yr(1), class: 's06-axis' }, L.colsUnder);
    xAxis(L.colsUnder);
    S('text', { x: 2, y: m.t - 24, text: 'rating ↑' }, L.colsUnder);

    /* layer: the 600 dots */
    L.dots = S('g', { class: 's06-layer', 'aria-hidden': 'true' }, svg);
    var r = narrow ? 2.7 : 3.4;
    G.r = r;
    dotEls = pts.map(function (d) {
      return S('circle', { r: r, class: 's06-dot d' + d.p.density_decile + (d.p.allowlisted && d.p.text ? ' is-txt' : '') }, L.dots);
    });
    // readable ones on top
    pts.forEach(function (d, i) { if (d.p.allowlisted && d.p.text) L.dots.appendChild(dotEls[i]); });
    selRing = S('circle', { r: 7.5, class: 's06-sel', style: 'display:none' }, L.dots);

    /* layer: means + stars over the dots */
    L.colsOver = S('g', { class: 's06-layer', 'aria-hidden': 'true' }, svg);
    G.dec.forEach(function (v, i) {
      var bx = m.l + i * colW + colW * 0.08;
      S('line', { x1: bx, x2: bx + colW * 0.84, y1: yr(v), y2: yr(v), class: 's06-mean' }, L.colsOver);
    });
    G.top.forEach(function (n, i) {
      var cx = m.l + (i + 0.5) * colW;
      if (!n) { S('text', { x: cx, y: m.t - 14, 'text-anchor': 'middle', text: 'none' }, L.colsOver); return; }
      for (var k = 0; k < n; k++) star(cx + (k - (n - 1) / 2) * 12, m.t - 18, 6, L.colsOver);
    });
    S('text', { x: m.l + 0.5 * colW + (narrow ? 0 : 0), y: yr(G.dec[0]) - 8, class: 's06-ann', text: CW.num(G.dec[0], 2) }, L.colsOver);
    S('text', { x: m.l + 9.5 * colW, y: yr(G.dec[9]) - 8, 'text-anchor': 'middle', class: 's06-ann', text: CW.num(G.dec[9], 2) }, L.colsOver);

    /* layer: 22-pool curve (post hoc) */
    L.curve = S('g', { class: 's06-layer', 'aria-hidden': 'true' }, svg);
    var yz = lin(-0.5, 0.5, H - m.b, m.t - 10);
    [-0.4, -0.2, 0.2, 0.4].forEach(function (t) {
      S('line', { x1: m.l, x2: W - m.r, y1: Math.round(yz(t)) + .5, y2: Math.round(yz(t)) + .5, class: 's06-grid' }, L.curve);
      S('text', { x: m.l - 6, y: yz(t) + 4, 'text-anchor': 'end', text: CW.num(t, 1, { sign: true }) }, L.curve);
    });
    G.curve.forEach(function (v, i) {
      var bx = m.l + i * colW + colW * 0.12, top = Math.min(yz(v), yz(0)), h = Math.abs(yz(v) - yz(0));
      S('rect', { x: bx, y: top, width: colW * 0.76, height: Math.max(1, h), class: 's06-bar is-ph d' + (i + 1) }, L.curve);
    });
    S('line', { x1: m.l, x2: W - m.r, y1: yz(0), y2: yz(0), class: 's06-axis' }, L.curve);
    S('text', { x: m.l - 6, y: yz(0) + 4, 'text-anchor': 'end', text: '0' }, L.curve);
    S('text', { x: m.l + 0.5 * colW, y: yz(G.curve[0]) + 18, 'text-anchor': narrow ? 'start' : 'middle', class: 's06-ann', text: CW.num(G.curve[0], 2, { sign: true }) + ' SD' }, L.curve);
    S('text', { x: m.l + 9.5 * colW, y: yz(G.curve[9]) - 8, 'text-anchor': narrow ? 'end' : 'middle', class: 's06-ann', text: CW.num(G.curve[9], 2, { sign: true }) + ' SD' }, L.curve);
    S('text', { x: W - m.r, y: yz(0) + 18, 'text-anchor': 'end', class: 's06-ann', text: 'drawing’s average' }, L.curve);
    S('text', { x: 2, y: m.t - 24, text: 'z (SD) ↑' }, L.curve);
    xAxis(L.curve);

    /* layer: per-pool beeswarm, three lanes (22 / 359 / 540) */
    L.swarm = S('g', { class: 's06-layer', 'aria-hidden': 'true' }, svg);
    drawSwarm(L.swarm);

    if (old) box.replaceChild(svg, old); else box.appendChild(svg);
  }

  /* deterministic beeswarm (W3 P2): sort by x, take the first free slot 0, +d, -d, +2d ... */
  function swarm(vals, x, r) {
    var order = vals.map(function (v, i) { return i; }).sort(function (a, b) { return vals[a] - vals[b]; });
    var placed = [], out = new Array(vals.length), d = 2 * r + 0.8, maxOff = 0;
    order.forEach(function (i) {
      var xi = x(vals[i]);
      for (var k = 0; ; k++) {
        var off = (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (d * 0.62), ok = true;
        for (var j = placed.length - 1; j >= 0; j--) {
          var q = placed[j];
          if (xi - q.x > d) break;
          var dx = xi - q.x, dy = off - q.y;
          if (dx * dx + dy * dy < d * d) { ok = false; break; }
        }
        if (ok) { out[i] = off; placed.push({ x: xi, y: off }); if (Math.abs(off) > maxOff) maxOff = Math.abs(off); break; }
      }
    });
    return { off: out, half: maxOff + r };
  }

  var N540 = 'contest 540 (random allocation, sanity check only)';
  function drawSwarm(root) {
    var narrow = G.narrow;
    var n540 = narrow ? 'contest 540 (sanity check only)' : N540;
    var m = { l: 10, r: 12, t: 8, b: 40 };
    var x = G.sx = lin(-0.1, 0.45, m.l + 6, W - m.r);
    function axis(g, y0, y1, caption) {
      S('line', { x1: x(0), x2: x(0), y1: y0, y2: y1, class: 's06-grid', style: 'stroke:var(--ink-soft)' }, g);
      [-0.1, 0, 0.1, 0.2, 0.3, 0.4].forEach(function (t) {
        if (t) S('line', { x1: x(t), x2: x(t), y1: y0, y2: y1, class: 's06-grid' }, g);
        S('text', { x: x(t), y: y1 + 17, 'text-anchor': 'middle', text: CW.num(t, 1) }, g);
      });
      S('line', { x1: m.l, x2: W - m.r, y1: y1 + .5, y2: y1 + .5, class: 's06-axis' }, g);
      S('text', { x: m.l, y: y1 + 34, text: caption }, g);
      S('text', { x: x(0) + 4, y: y1 - 6, text: 'no link' }, g);
    }

    /* word overlap: one dot per pool, three lanes */
    var g = G.tfG = S('g', { class: 's06-swarm' }, root);
    var labH = 20, gapH = 10;
    var r, lanes, need;
    for (r = narrow ? 3 : 3.6; r >= 1.4; r -= 0.2) {
      need = m.t + m.b;
      lanes = COH.map(function (c) {
        var vals = G.pools[c.key].map(function (p) { return p.tfidf_rho; });
        var s = swarm(vals, x, r * c.r);
        need += labH + 2 * s.half + gapH;
        return { c: c, vals: vals, s: s };
      });
      if (need <= H) break;
    }
    axis(g, m.t, H - m.b, narrow ? 'correlation per pool (one dot each)' : 'correlation between crowdedness and rating, one dot per pool');
    var y = m.t;
    var extra = Math.max(0, (H - need) / COH.length);
    G.lanes = [];
    lanes.forEach(function (ln) {
      var n = ln.vals.length, c = ln.c;
      var name = c.key === 'uniform22' ? n + ' even contests' : c.key === 'uneven359' ? n + ' uneven contests' : n540;
      S('text', { x: m.l, y: y + 14, class: 's06-ann', text: name }, g);
      var cy = y + labH + ln.s.half + extra / 2;
      ln.vals.forEach(function (v, i) {
        S('circle', { cx: x(v).toFixed(1), cy: (cy + ln.s.off[i]).toFixed(1), r: (r * c.r).toFixed(2), class: c.cls }, g);
      });
      if (c.key === 'uniform22') {
        G.pools[c.key].forEach(function (p, i) {
          if (p.pool === 636) {
            S('circle', { cx: x(p.tfidf_rho), cy: cy + ln.s.off[i], r: 7, class: 'r636' }, g);
            S('text', { x: x(p.tfidf_rho) - 10, y: cy + ln.s.off[i] - 10, 'text-anchor': 'end', class: 's06-ann s06-ann--r', text: 'Reaper' }, g);
          }
        });
      }
      var tick = Math.max(ln.s.half + 4, 10), mt = median(ln.vals);
      if (n > 1) {
        S('line', { x1: x(mt), x2: x(mt), y1: cy - tick, y2: cy + tick, class: 's06-med' }, g);
        S('text', { x: x(mt) + 6, y: cy - tick + 4, class: 's06-ann', text: 'median ' + CW.num(mt, 2) }, g);
      }
      G.lanes.push({ c: c, vals: ln.vals });
      y += labH + 2 * ln.s.half + gapH + extra;
    });

    /* meaning: official medians only, one compact row per group, driven by the k buttons */
    var h = G.mlG = S('g', { class: 's06-swarm' }, root);
    var rowH = 52, block = COH.length * rowH;
    var top = Math.max(m.t + 6, Math.round((H - m.b - block) / 2));
    axis(h, top - 6, top + block, narrow ? 'official median per group, after controls' : 'official median per group, after length and predictability controls');
    G.ml = COH.map(function (c, i) {
      var cy = top + i * rowH + 32;
      S('text', { x: m.l, y: cy - 16, class: 's06-ann', text: c.key === 'uniform22' ? G.pools[c.key].length + ' even contests' : c.key === 'uneven359' ? G.pools[c.key].length + ' uneven contests' : n540 }, h);
      var ln = S('line', { y1: cy - 9, y2: cy + 9, class: 's06-medm' }, h);
      var tx = S('text', { y: cy + 5, class: 's06-ann' }, h);
      return { c: c, line: ln, text: tx, cur: null };
    });
    moveML(false);
  }

  function mlVal(key) { return rho.official_k_sizes_fluency_adjusted_median[key][kSel].MiniLM; }
  function moveML(animate) {
    if (!G.ml) return;
    var x = G.sx;
    var from = G.ml.map(function (r) { return r.cur == null ? mlVal(r.c.key) : r.cur; });
    var to = G.ml.map(function (r) { return mlVal(r.c.key); });
    var ml = G.ml;
    function put(t) {
      ml.forEach(function (r, i) {
        var v = from[i] + (to[i] - from[i]) * t, px = x(v), farR = px > W * 0.7;
        r.cur = v;
        r.line.setAttribute('x1', px); r.line.setAttribute('x2', px);
        r.text.setAttribute('x', px + (farR ? -8 : 8));
        r.text.setAttribute('text-anchor', farR ? 'end' : 'start');
        r.text.textContent = 'median ' + CW.num(to[i], 2);
      });
    }
    if (!animate || CW.reduced) { put(1); return; }
    var t0 = performance.now();
    (function f(now) { var p = Math.min(1, (now - t0) / 450); put(ease(p)); if (p < 1) requestAnimationFrame(f); })(t0);
  }

  /* ---------- states ---------- */
  var shown = -1; // which layout the dots are in: 0 cloud, 1 columns
  function apply(animate) {
    if (!svg) return;
    stBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-state') === state)); });
    subs.forEach(function (s) {
      var f = +s.getAttribute('data-for');
      s.hidden = f === 0 ? state > 1 : state !== f;
    });
    var vis = function (g, on) { g.style.opacity = on ? 1 : 0; g.style.visibility = on ? 'visible' : 'hidden'; };
    vis(L.dots, state <= 1);
    vis(L.colsUnder, state === 1);
    vis(L.colsOver, state === 1);
    vis(L.curve, state === 2);
    vis(L.swarm, state === 3);
    vis(G.tfG, measure === 'TF-IDF');
    vis(G.mlG, measure === 'MiniLM');
    kwrap.hidden = measure !== 'MiniLM';
    if (state <= 1) {
      var target = state;
      var from = dotEls.map(function (e, i) { var q = shown === 1 ? pts[i].k : pts[i].c; return shown < 0 ? (target ? pts[i].k : pts[i].c) : q; });
      var to = pts.map(function (d) { return target ? d.k : d.c; });
      var r0 = shown === 1 ? G.r * 0.78 : G.r, r1 = target ? G.r * 0.78 : G.r;
      tween(animate && shown >= 0 && shown !== target ? 900 : 0, function (t) {
        for (var i = 0; i < dotEls.length; i++) {
          // a little stagger by density, so the cloud pours into its columns
          var tt = Math.max(0, Math.min(1, t * 1.35 - pts[i].p.density * 0.6));
          dotEls[i].setAttribute('cx', (from[i].x + (to[i].x - from[i].x) * tt).toFixed(1));
          dotEls[i].setAttribute('cy', (from[i].y + (to[i].y - from[i].y) * tt).toFixed(1));
          dotEls[i].setAttribute('r', (r0 + (r1 - r0) * t).toFixed(2));
        }
        placeRing();
      });
      shown = target;
    }
    setHead();
    setRead();
    setCap();
    svg.setAttribute('aria-label', label());
  }

  function label() {
    var n = pts.length, N = sim.meta.pool_captions;
    if (state === 0) return 'Map of a random sample of ' + n + ' of the ' + CW.num(N) + ' captions for the Reaper drawing; captions with similar wording sit close together, coloured from lonely to crowded. A table version follows.';
    if (state === 1) return 'The same captions sorted into ten crowdedness tenths. Mean rating of all captions rises from ' + CW.num(G.dec[0], 2) + ' in the loneliest tenth to ' + CW.num(G.dec[9], 2) + ' in the most crowded. The 10 best captions sit in tenths ' + topLo() + ' to ' + topHi() + ' (post hoc, one drawing).';
    if (state === 2) return 'Even contests, word-overlap measure (post hoc): mean z by crowdedness tenth rises from ' + CW.num(G.curve[0], 2, { sign: true }) + ' to ' + CW.num(G.curve[9], 2, { sign: true }) + ', symmetric around the average.';
    if (measure === 'MiniLM') return 'Official MiniLM medians with the ' + kSel + ' nearest neighbours, after length and predictability controls: even ' + CW.num(mlVal('uniform22'), 2) + ', uneven ' + CW.num(mlVal('uneven359'), 2) + ', ' + N540 + ' ' + CW.num(mlVal('random540'), 2) + '. Per-pool MiniLM values are not available.';
    return 'Beeswarm of the crowdedness–rating correlation in every pool, word-overlap measure, website recomputation (post hoc). Medians: even ' + CW.num(median(G.lanes[0].vals), 2) + ', uneven ' + CW.num(median(G.lanes[1].vals), 2) + ', ' + N540 + ' ' + CW.num(G.lanes[2].vals[0], 2) + '.';
  }

  function topLo() { for (var i = 0; i < 10; i++) if (G.top[i]) return i + 1; return 0; }
  function topHi() { for (var i = 9; i >= 0; i--) if (G.top[i]) return i + 1; return 0; }
  function badge(text, ph) { var b = el('span', 'badge' + (ph ? ' badge--ph' : ''), text); return b; }
  function setHead() {
    head.textContent = '';
    if (state === 0) {
      head.appendChild(el('b', null, 'The Reaper:'));
      head.appendChild(document.createTextNode(' ' + pts.length + ' of ' + CW.num(sim.meta.pool_captions) + ' captions, similar wording sits close (the axes mean nothing).'));
      var rp = el('span', 's06-ramp');
      rp.appendChild(document.createTextNode('lonely'));
      rp.appendChild(el('i'));
      rp.appendChild(document.createTextNode('crowded'));
      head.appendChild(rp);
      head.appendChild(badge('post hoc', true));
    } else if (state === 1) {
      head.appendChild(el('b', null, 'The Reaper, by crowdedness tenth.'));
      head.appendChild(document.createTextNode(' Each star is one of the 10 best captions.'));
      head.appendChild(badge('post hoc, one drawing', true));
    } else if (state === 2) {
      head.appendChild(el('b', null, G.pools.uniform22.length + ' even contests:'));
      head.appendChild(document.createTextNode(' how far each crowdedness tenth sits from its drawing’s average, word-overlap measure.'));
      head.appendChild(badge('post hoc', true));
    } else {
      head.appendChild(el('b', null, measure === 'MiniLM' ? 'Meaning measure (MiniLM): official medians only.' : 'Every pool, word-overlap measure.'));
      head.appendChild(measure === 'MiniLM' ? badge('official') : badge('website recomputation, post hoc', true));
    }
  }

  function setRead() {
    read.textContent = '';
    if (state === 0 || state === 1) {
      if (sel < 0) {
        read.appendChild(el('p', 's06-twin', 'Hover or tap a dot, or use the buttons. Outlined dots are the ' + readable.length +
          ' hand-checked captions whose text we show; the others stay hidden.'));
        if (state === 1) read.appendChild(el('p', 's06-twin', 'Dots: the same ' + pts.length + ' captions, now by tenth and rating. Bars: the mean rating of all ' +
          CW.num(sim.meta.pool_captions) + ' captions in each tenth.'));
        return;
      }
      var p = pts[sel].p;
      var slip = el('div', 'caption-slip' + (p.allowlisted && p.text ? '' : ' is-hidden'));
      slip.textContent = p.allowlisted && p.text ? '"' + p.text + '"' : 'Caption text not shown: only hand-checked captions are displayed.';
      read.appendChild(slip);
      read.appendChild(el('p', 's06-twin', 'Rating ' + CW.num(p.mean_rating, 2) + ' (' + CW.num(p.z, 2, { sign: true }) + ' SD), ' + p.votes +
        ' votes, crowdedness tenth ' + p.density_decile + ' of 10.'));
      if (p.allowlisted && p.nearest_caption) {
        var tw = el('p', 's06-twin');
        tw.appendChild(document.createTextNode('Nearest neighbour in the pool: '));
        tw.appendChild(el('q', null, p.nearest_caption));
        read.appendChild(tw);
      }
      return;
    }
    if (state === 2) {
      read.appendChild(el('p', 's06-twin', 'Each bar averages the ' + G.pools.uniform22.length + ' even contests. Dotted outline: post hoc. The main meaning-based measure (MiniLM) gives the gap in the text; its per-tenth values are not on this page.'));
      return;
    }
    if (measure === 'MiniLM') {
      read.appendChild(el('p', null, 'The ' + kSel + ' nearest neighbours, after length and predictability controls (official): even ' +
        CW.num(mlVal('uniform22'), 2) + ', uneven ' + CW.num(mlVal('uneven359'), 2) + ', contest 540 ' + CW.num(mlVal('random540'), 2) + '. Try 5, 10 or 20 neighbours.'));
      read.appendChild(el('p', 's06-twin', 'Per-pool MiniLM values were not available to us, so this view shows the official group medians only, never mixed with the word-overlap dots.'));
      return;
    }
    read.appendChild(el('p', 's06-twin', 'Dots: our website recomputation of the word-overlap correlation per pool, with the 10 nearest neighbours and no controls; its medians reproduce the official ones. The Reaper is ringed. The text quotes the main meaning measure (MiniLM): switch to Meaning to see its medians.'));
  }

  function placeRing() {
    if (!selRing) return;
    if (sel < 0 || state > 1) { selRing.style.display = 'none'; return; }
    var e = dotEls[sel];
    selRing.style.display = '';
    selRing.setAttribute('cx', e.getAttribute('cx'));
    selRing.setAttribute('cy', e.getAttribute('cy'));
  }

  function select(i, announce) {
    if (i < 0 || !svg) return;
    sel = i;
    placeRing();
    setRead();
    if (announce) {
      var p = pts[i].p;
      CW.announce(live, (p.allowlisted && p.text ? p.text : 'Hidden caption') + '. Rating ' + CW.num(p.mean_rating, 2) + ', crowdedness tenth ' + p.density_decile + '.');
    }
  }
});
