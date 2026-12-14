/* s04 · Can you trust this data? Spotlight: even (636) vs uneven (855) exposure, then all pools. (B3) */
CW.ready(function () {
  var root = document.getElementById('s04');
  if (!root) return;
  var box = root.querySelector('#s04-box');
  var keyEl = root.querySelector('#s04-key');
  var twin = root.querySelector('#s04-twin');
  var live = root.querySelector('#s04-live');
  var stBtns = Array.prototype.slice.call(root.querySelectorAll('.s04-st'));
  var wide = window.matchMedia('(min-width:900px)');

  /* ---------- guess (no reader state; the answer depends on the contest) ---------- */
  var gOut = root.querySelector('#s04-guess-out');
  var gBtns = Array.prototype.slice.call(root.querySelectorAll('[data-guess]'));
  var gText = { none: 'No link', little: 'A little', strong: 'Strongly' };
  gBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      gBtns.forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      gOut.textContent = '';
      var you = document.createElement('b');
      you.textContent = 'You said: ' + gText[b.getAttribute('data-guess')] + '. ';
      gOut.appendChild(you);
      gOut.appendChild(document.createTextNode(
        'It depends on the contest: almost no link where every caption was shown equally, a strong one where the software picked favourites. Compare the two below.'));
    });
  });
  var skip = root.querySelector('.s04-skip');
  skip.addEventListener('click', function (e) {
    e.preventDefault();
    var fig = root.querySelector('#s04-fig');
    fig.scrollIntoView({ behavior: CW.reduced ? 'auto' : 'smooth', block: 'start' });
    fig.focus({ preventScroll: true });
  });

  /* ---------- helpers ---------- */
  function lin(d0, d1, r0, r1) { return function (v) { return r0 + (v - d0) / (d1 - d0) * (r1 - r0); }; }
  function ease(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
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
  var S = CW.svg;

  /* ---------- state ---------- */
  var data = null, lbp = null, state = 0, svg = null, W = 0, H = 0;
  var dots = [], layers = {};

  function setButtons() {
    stBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-state') === state)); });
  }

  Promise.all([CW.data('exposure_two_contests'), CW.data('length_by_pool')]).then(function (r) {
    data = r[0]; lbp = r[1];
    var nojs = box.querySelector('.s04-nojs');
    if (nojs) nojs.remove();
    prep();
    draw();
    apply(state, false);
    var ro = new ResizeObserver(function () {
      var w = Math.round(box.clientWidth), h = Math.round(box.clientHeight);
      if (w !== W || h !== H) { draw(); apply(state, false); }
    });
    ro.observe(box);
  }).catch(function () { /* static text carries the finding */ });

  stBtns.forEach(function (b) {
    b.addEventListener('click', function () { go(+b.getAttribute('data-state'), true); });
  });

  /* below 900px (stacked stage): one live caption under the buttons replaces the step stack (W2 G3 I5) */
  var cap = root.querySelector('#s04-cap');
  var rcBadge = root.querySelector('.s04-b-rc');
  var stepEls = Array.prototype.slice.call(root.querySelectorAll('.step'));
  root.classList.add('s04-js');
  function setCap() {
    if (!cap || !rcBadge) return;
    var st = stepEls[state], p = st && st.querySelector('p');
    cap.textContent = '';
    if (p) Array.prototype.forEach.call(p.childNodes, function (n) { cap.appendChild(n.cloneNode(true)); });
    rcBadge.hidden = state !== 2;
  }
  setCap();

  CW.scrolly({
    steps: root.querySelectorAll('.step'),
    offset: 0.55,
    onStep: function (e) { if (wide.matches) go(e.index, false); }
  });

  function go(i, announce) {
    if (i === state && svg) return;
    state = i;
    setButtons();
    setCap();
    if (svg) apply(i, true);
    if (announce !== false && data && wide.matches) CW.announce(live, svgLabel());
  }

  /* ---------- data prep ---------- */
  var U, A, pools, poolU, poolA, p540, vmax;
  function prep() {
    // pair the two samples by rating rank so dots glide instead of jumping randomly
    function sorted(pts) { return pts.slice().sort(function (a, b) { return a[1] - b[1]; }); }
    U = sorted(data.uniform.points);
    A = sorted(data.adaptive.points);
    vmax = 0;
    U.concat(A).forEach(function (p) { if (p[0] > vmax) vmax = p[0]; });
    pools = lbp.pools;
    poolU = pools.filter(function (p) { return p.cohort === 'approx_uniform'; });
    poolA = pools.filter(function (p) { return p.cohort === 'uneven'; });
    p540 = pools.filter(function (p) { return p.image_id === 540; })[0];
    var n = Math.min(U.length, A.length);
    dots = [];
    for (var i = 0; i < n; i++) dots.push({ u: U[i], a: A[i] });
    // twin sentence for screen readers (all values from the data files)
    var med = function (a) { var s = a.slice().sort(function (x, y) { return x - y; }); var m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
    var ru2 = poolU.map(function (p) { return p.exposure_rho; }), ra2 = poolA.map(function (p) { return p.exposure_rho; });
    twin.textContent = 'Data behind the chart. Even contests (' + poolU.length + '): exposure–rating correlation from ' +
      CW.num(Math.min.apply(null, ru2), 2) + ' to ' + CW.num(Math.max.apply(null, ru2), 2) + ', median ' + CW.num(med(ru2), 2) +
      '. Uneven contests (' + poolA.length + '): from ' + CW.num(Math.min.apply(null, ra2), 2) + ' to ' + CW.num(Math.max.apply(null, ra2), 2) +
      ', median ' + CW.num(med(ra2), 2) + '. Contest 540, random allocation, sanity check only: ' + CW.num(p540.exposure_rho, 3) + '. Per-pool values: website recomputation from the raw files with the project code; it reproduces the medians ' + CW.num(med(ru2), 2) + ' and ' + CW.num(med(ra2), 2) + '.';
  }

  /* ---------- drawing ---------- */
  var g = {};
  function draw() {
    W = Math.round(box.clientWidth); H = Math.round(box.clientHeight);
    if (W < 50 || H < 50) return;
    var old = box.querySelector('svg');
    svg = S('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, role: 'img' });
    var defs = S('defs', null, svg);
    var pat = S('pattern', { id: 's04-hatch', width: 5, height: 5, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' }, defs);
    S('rect', { width: 5, height: 5, class: 's04-hatch-bg' }, pat);
    S('line', { x1: 0, y1: 0, x2: 0, y2: 5, class: 's04-hatch-ln' }, pat);

    var narrow = W < 480;
    var m = { l: 10, r: narrow ? 14 : 22, t: 44, b: 46 };
    g.m = m; g.narrow = narrow;

    /* layer 1: one contest; x = mean rating, y = times shown (log), dot area = times shown */
    var L1 = layers.dots = S('g', { class: 's04-layer' }, svg);
    var x = g.x = lin(1, 1.65, m.l + 34, W - m.r);
    var y0 = m.t + 10, y1 = H - m.b - 8;
    var lv0 = Math.log(40), lv1 = Math.log(vmax * 1.15);
    var yv = g.yv = function (v) { return y1 - (Math.log(v) - lv0) / (lv1 - lv0) * (y1 - y0); };
    var ax = S('g', { class: 's04-axis', 'aria-hidden': 'true' }, L1);
    [1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6].forEach(function (t, i) {
      if (narrow && i % 2) return;
      S('line', { x1: x(t), x2: x(t), y1: H - m.b, y2: H - m.b + 4, class: 'tick' }, ax);
      S('text', { x: x(t), y: H - m.b + 18, 'text-anchor': 'middle', text: CW.num(t, 1) }, ax);
    });
    [50, 100, 200, 500, 1000].forEach(function (v) {
      if (yv(v) < y0 - 4) return;
      S('line', { x1: m.l + 30, x2: W - m.r, y1: Math.round(yv(v)) + .5, y2: Math.round(yv(v)) + .5, class: 's04-grid' }, ax);
      S('text', { x: m.l + 26, y: yv(v) + 4, 'text-anchor': 'end', text: CW.num(v) }, ax);
    });
    S('line', { x1: m.l + 30, x2: W - m.r, y1: H - m.b + .5, y2: H - m.b + .5 }, ax);
    S('text', { x: m.l, y: H - 6, text: 'mean rating of each caption (1 = not funny) →' }, ax);
    S('text', { x: m.l, y: m.t - 10, text: '↑ times shown (votes)' }, ax);
    // one area scale for both contests: the median even caption gets rU
    var rU = narrow ? 2.4 : 3.2;
    var k = rU / Math.sqrt(data.uniform.median_votes);
    g.r = function (v) { return Math.max(1.2, k * Math.sqrt(v)); };
    var gd = S('g', { 'aria-hidden': 'true' }, L1);
    dots.forEach(function (d) {
      d.el = S('circle', { class: 's04-dot is-u' }, gd);
    });
    g.ann = S('g', { 'aria-hidden': 'true' }, L1);

    /* layer 2: every pool's exposure-rating correlation, histogram, adaptive hatched */
    var L2 = layers.all = S('g', { class: 's04-layer' }, svg);
    var b0 = m.t + 22, b1 = H - m.b - 30;
    var xr = lin(0, 1, m.l + 4, W - m.r);
    var bw = 0.05, nb = 20, cu = [], ca = [];
    for (var i = 0; i < nb; i++) { cu.push(0); ca.push(0); }
    function bin(v) { return Math.max(0, Math.min(nb - 1, Math.floor(v / bw + 1e-9))); }
    poolU.forEach(function (p) { cu[bin(p.exposure_rho)]++; });
    poolA.forEach(function (p) { ca[bin(p.exposure_rho)]++; });
    var cmax = 0;
    for (i = 0; i < nb; i++) cmax = Math.max(cmax, cu[i] + ca[i]);
    var yc = lin(0, cmax, b1, b0);
    var ax2 = S('g', { class: 's04-axis', 'aria-hidden': 'true' }, L2);
    [0, 0.25, 0.5, 0.75, 1].forEach(function (t) {
      S('line', { x1: xr(t), x2: xr(t), y1: b1, y2: b1 + 4, class: 'tick' }, ax2);
      S('text', { x: xr(t), y: b1 + 18, 'text-anchor': t === 0 ? 'start' : (t === 1 ? 'end' : 'middle'), text: CW.num(t, t % 0.5 ? 2 : (t ? 1 : 0)) }, ax2);
    });
    var bars = S('g', { 'aria-hidden': 'true' }, L2);
    var gap = 1.5;
    for (i = 0; i < nb; i++) {
      var bx = xr(i * bw) + gap / 2, bwid = xr(bw) - xr(0) - gap;
      if (cu[i]) S('rect', { x: bx, y: yc(cu[i]), width: bwid, height: b1 - yc(cu[i]), class: 's04-bar-u' }, bars);
      if (ca[i]) S('rect', { x: bx, y: yc(cu[i] + ca[i]), width: bwid, height: yc(cu[i]) - yc(cu[i] + ca[i]), class: 's04-bar-a' }, bars);
    }
    S('line', { x1: m.l, x2: W - m.r, y1: b1 + .5, y2: b1 + .5 }, ax2);
    S('text', { x: m.l, y: H - 6, text: 'exposure–rating correlation per contest →' }, ax2);
    // direct labels
    var ia = 0; for (i = 0; i < nb; i++) if (ca[i] > ca[ia]) ia = i;
    var iu = bin(poolU[0].exposure_rho);
    var lu = S('text', { x: xr(iu * bw) + 2, y: yc(cu[iu]) - 10, class: 's04-ann', text: poolU.length + ' even contests' }, L2);
    var la = S('text', { x: xr((ia + 1) * bw), y: yc(cu[ia] + ca[ia]) - 8, 'text-anchor': 'end', class: 's04-ann', text: poolA.length + ' uneven (hatched)' }, L2);
    // Reaper ring sits on top of its bar
    var u636 = pools.filter(function (p) { return p.image_id === 636; })[0];
    var rx = xr(u636.exposure_rho), ry = yc(cu[bin(u636.exposure_rho)]) - 4;
    S('circle', { cx: rx, cy: ry - 0, r: 7, class: 'r636' }, L2);
    lu.setAttribute('y', ry - 14);
    lu.setAttribute('x', rx + 10);
    S('text', { x: rx + 10, y: ry + 4, class: 's04-ann s04-ann--r', text: 'Reaper' }, L2);
    // 855 example, ringed in ink
    var a855 = pools.filter(function (p) { return String(p.image_id) === String(data.adaptive.file); })[0];
    if (a855) {
      var ex = xr(a855.exposure_rho);
      var ey = yc(cu[bin(a855.exposure_rho)] + ca[bin(a855.exposure_rho)]) + 10;
      S('circle', { cx: ex, cy: Math.min(ey, b1 - 8), r: 5, class: 's04-855' }, L2);
      la.setAttribute('y', yc(cu[ia] + ca[ia]) - 8);
    }
    // 540: drawn apart, hollow, below the axis labels
    var y540 = b1 + 38;
    S('circle', { cx: xr(p540.exposure_rho), cy: y540 - 4, r: 5, class: 's04-540' }, L2);
    S('text', { x: xr(p540.exposure_rho) + 10, y: y540, text: 'contest 540 (random allocation): sanity check only' }, L2);
    // move the x-axis caption out of the way of the 540 row
    ax2.lastChild.setAttribute('y', H - 2);

    if (old) box.replaceChild(svg, old); else box.appendChild(svg);
    g.xr = xr;
  }

  function pos(d, which) {
    var p = which ? d.a : d.u;
    return { x: g.x(p[1]), y: g.yv(p[0]), r: g.r(p[0]) };
  }

  function annotate(which) {
    var a = g.ann;
    while (a.firstChild) a.removeChild(a.firstChild);
    var src = which ? data.adaptive : data.uniform;
    var label = (which ? 'Contest ' + src.file + ': uneven exposure' : 'Contest 636, the Reaper: even exposure');
    S('text', { x: g.m.l, y: 14, class: 's04-ann' + (which ? '' : ' s04-ann--r'), text: label }, a);
    if (which) {
      var best = null;
      dots.forEach(function (d) { if (!best || d.a[0] > best.a[0]) best = d; });
      var p = pos(best, 1);
      var tx = p.x - 40, ty = p.y - 10;
      S('path', { d: 'M' + (tx + 4) + ' ' + (ty - 5) + ' Q ' + (p.x - 12) + ' ' + (p.y - 30) + ' ' + (p.x - p.r * .7 - 2) + ' ' + (p.y - p.r * .7 - 2), class: 's04-arrow' }, a);
      S('text', { x: tx, y: ty, 'text-anchor': 'end', class: 's04-ann', text: 'shown most, rated high' }, a);
    } else {
      var lo = g.yv(data.uniform.max_votes) - 8;
      S('text', { x: g.x(1.0) + 2, y: Math.max(g.m.t + 22, lo), class: 's04-ann', text: g.narrow ? 'all shown about equally' : 'every caption shown about equally often' }, a);
    }
  }

  function setKey(which) {
    keyEl.textContent = '';
    if (state === 2) {
      keyEl.appendChild(document.createTextNode('Each bar counts contests. Solid: even exposure. Hatched: uneven exposure, analysed separately. Correlation 0 means exposure tells you nothing about the rating.'));
      return;
    }
    var src = which ? data.adaptive : data.uniform;
    var small = 100, big = 1000;
    keyEl.appendChild(document.createTextNode('A random sample of ' + src.sampled + ' of ' + CW.num(src.n_captions) + ' captions. Height and dot area = times shown; in the whole contest, from ' +
      CW.num(src.min_votes) + ' to ' + CW.num(src.max_votes) + ' votes per caption. '));
    [small, big].forEach(function (v) {   // legend: each dot beside its own label (B1 final pass)
      var lg = document.createElement('span'); lg.className = 's04-lg';
      var sv = CW.svg('svg', { width: 2 * g.r(big) + 4, height: 2 * g.r(big) + 4, 'aria-hidden': 'true' });
      S('circle', { cx: g.r(big) + 2, cy: g.r(big) + 2, r: g.r(v), class: 's04-dot ' + (which ? 'is-a' : 'is-u') }, sv);
      lg.appendChild(sv); lg.appendChild(document.createTextNode(' ' + CW.num(v) + ' votes'));
      keyEl.appendChild(lg);
    });
  }

  function svgLabel() {
    if (state === 2) return 'Histogram of the exposure–rating correlation in every contest. The ' + poolU.length +
      ' even contests all sit near zero; most of the ' + poolA.length + ' uneven contests sit near one. Contest 540 is drawn apart as a sanity check.';
    var src = state ? data.adaptive : data.uniform;
    return (state ? 'Contest ' + src.file + ', uneven exposure' : 'Contest 636, even exposure') + ': ' + src.sampled +
      ' captions placed by mean rating, dot area by votes. Correlation between votes and rating in this contest: ' + CW.num(src.rho, 2) +
      (state ? '. The most-shown captions are the best-rated ones.' : '. All captions got about the same number of votes.');
  }

  var shownDots = 0;
  function apply(i, animate) {
    if (!svg) return;
    svg.setAttribute('aria-label', svgLabel());
    var dotsOn = i !== 2;
    layers.dots.style.opacity = dotsOn ? 1 : 0;
    layers.all.style.opacity = dotsOn ? 0 : 1;
    layers.dots.style.visibility = dotsOn ? 'visible' : 'hidden';
    layers.all.style.visibility = dotsOn ? 'hidden' : 'visible';
    setKey(i === 1 ? 1 : 0);
    if (!dotsOn) return;
    var which = i === 1 ? 1 : 0;
    annotate(which);
    var from = dots.map(function (d) {
      return { x: +d.el.getAttribute('cx') || pos(d, shownDots).x, y: +d.el.getAttribute('cy') || pos(d, shownDots).y, r: +d.el.getAttribute('r') || pos(d, shownDots).r };
    });
    var to = dots.map(function (d) { return pos(d, which); });
    dots.forEach(function (d) { d.el.setAttribute('class', 's04-dot ' + (which ? 'is-a' : 'is-u')); });
    // big dots behind small ones
    var order = dots.slice().sort(function (a, b) { return (which ? b.a[0] - a.a[0] : b.u[0] - a.u[0]); });
    var par = dots[0].el.parentNode;
    order.forEach(function (d) { par.appendChild(d.el); });
    tween(animate ? 750 : 0, function (t) {
      for (var k = 0; k < dots.length; k++) {
        var f = from[k], q = to[k], e = dots[k].el;
        e.setAttribute('cx', (f.x + (q.x - f.x) * t).toFixed(1));
        e.setAttribute('cy', (f.y + (q.y - f.y) * t).toFixed(1));
        e.setAttribute('r', (f.r + (q.r - f.r) * t).toFixed(2));
      }
    });
    shownDots = which;
  }
});
