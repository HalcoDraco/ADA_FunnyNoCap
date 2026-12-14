/* s01 — the Reaper (636): histogram of caption averages on the full 1–3 scale, a zoom,
 * and "Draw a random caption" that pins an ALLOWLISTED caption (design 5b) on the chart.
 * Owner B2. Static HTML keeps a bar-only SVG and the sentence with the median. */
CW.ready(function () {
  var plot = document.getElementById('s01-plot');
  var drawBtn = document.getElementById('s01-draw');
  var zoomBtn = document.getElementById('s01-zoom');
  var slip = document.getElementById('s01-slip');
  var poolNote = document.getElementById('s01-pool');
  if (!plot || !drawBtn || !slip) return;

  var hist = null, rating = null, nCaptions = null;
  var sample = [], bag = [], drawn = 0, allowN = 0;
  var pin = null;                 // {v, label, kind:'best'|'drawn'}
  var lo = 1, hi = 3;             // current x domain
  var FULL = 3, ZOOM = 1.75;
  var svg = null, width = 0, tween = 0;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  /* ---------- chart ---------- */
  function render(animatePin) {
    if (!hist) return;
    width = plot.clientWidth;
    if (!width) return;
    var narrow = width < 520;
    var H = narrow ? 250 : 280;
    var m = { t: 56, r: 12, b: 58, l: 12 };
    var iw = width - m.l - m.r, ih = H - m.t - m.b;
    var x = function (v) { return m.l + (v - lo) / (hi - lo) * iw; };
    var maxC = Math.max.apply(null, hist.counts);
    var yMax = Math.ceil(maxC / 200) * 200;
    var y = function (c) { return m.t + ih - c / yMax * ih; };
    var base = m.t + ih;

    if (svg) svg.remove();
    svg = CW.svg('svg', { width: width, height: H, viewBox: '0 0 ' + width + ' ' + H, 'class': 's01-svg', 'aria-hidden': 'true', focusable: 'false' });
    // static svg + axis out, live svg in (in the document now, so text can be measured)
    var st = plot.querySelector('.s01-static'); if (st) st.remove();
    var sa = plot.querySelector('.s01-static-axis'); if (sa) sa.remove();
    plot.appendChild(svg);

    // gridlines + count labels (horizontal only, solid 1px rule)
    for (var g = 200; g <= yMax; g += 200) {
      CW.svg('line', { 'class': 'gridline', x1: m.l, x2: width - m.r, y1: y(g), y2: y(g) }, svg);
    }
    // bars
    var gb = CW.svg('g', { 'class': 's01-bars' }, svg);
    var pinBin = -1;
    hist.counts.forEach(function (c, i) {
      var a = hist.edges[i], b = hist.edges[i + 1];
      if (pin && pin.v >= a && pin.v < b) pinBin = i;
      if (!c || a >= hi) return;
      var x0 = x(a) + 0.75, x1 = Math.min(x(b), x(hi)) - 0.75;
      CW.svg('rect', { x: x0, y: y(c), width: Math.max(0.5, x1 - x0), height: base - y(c),
        'class': i === pinBin ? 'is-pin' : null }, gb);
    });
    CW.svg('line', { 'class': 'baseline', x1: m.l, x2: width - m.r, y1: base, y2: base }, svg);
    for (var gl = 200; gl <= yMax; gl += 200) {     // count labels above the bars, with a halo
      CW.svg('text', { 'class': 's01-ylab', x: m.l, y: y(gl) - 5, 'text-anchor': 'start', text: CW.num(gl) + (gl === yMax ? ' captions' : '') }, svg);
    }

    // x ticks
    var zoomed = hi < 2;
    var step = zoomed ? 0.1 : 0.5;
    for (var t = lo; t <= hi + 1e-9; t += step) {
      var tv = Math.round(t * 10) / 10;
      CW.svg('line', { 'class': 's01-tick', x1: x(tv), x2: x(tv), y1: base, y2: base + 4 }, svg);
      var anchor = tv === lo ? 'start' : (Math.abs(tv - hi) < 1e-9 ? 'end' : 'middle');
      if (narrow && zoomed && Math.round(tv * 10) % 2) continue;      // every other label on phones
      CW.svg('text', { 'class': 's01-xlab', x: x(tv), y: base + 19, 'text-anchor': anchor,
        text: zoomed ? tv.toFixed(1) : String(tv) }, svg);
    }
    // vote stamps under 1 / 2 / 3 (only those in view): [stamp word] as one unit at the tick
    [[1, 'unfunny', 'not funny'], [2, 'somewhat', 'somewhat funny'], [3, 'funny', 'funny']].forEach(function (s) {
      if (s[0] > hi + 1e-9) return;
      var cx = x(s[0]);
      var anchor = s[0] === lo ? 'start' : (Math.abs(s[0] - hi) < 1e-9 ? 'end' : 'middle');
      var g = CW.svg('g', { 'class': 's01-vote' }, svg);
      var u = CW.svg('svg', { x: 0, y: base + 27, width: 22, height: 22, viewBox: '0 0 24 24', 'class': 'stamp stamp--' + s[1] }, g);
      CW.svg('use', { href: '#st-' + s[1] }, u);
      var tx = CW.svg('text', { 'class': 's01-vlab', x: 25, y: base + 43, text: narrow && s[0] === 2 ? 'somewhat' : s[2] }, g);
      var unit = 25 + (tx.getComputedTextLength ? tx.getComputedTextLength() : 60);
      var x0 = anchor === 'start' ? cx - 2 : anchor === 'end' ? cx - unit + 2 : cx - unit / 2;
      g.setAttribute('transform', 'translate(' + x0.toFixed(1) + ',0)');
    });
    if (zoomed) {
      CW.svg('text', { 'class': 's01-vlab', x: width - m.r, y: base + 43, 'text-anchor': 'end',
        text: (narrow ? 'somewhat funny' : "'somewhat funny' is at 2") + ' \u2192' }, svg);
    }

    // median marker (solid, ink-soft)
    var med = rating.median, mx = x(med);
    CW.svg('line', { 'class': 's01-med', x1: mx, x2: mx, y1: base, y2: m.t - 14 }, svg);
    var medLeft = mx > 110;
    CW.svg('text', { 'class': 's01-medlab', x: mx + (medLeft ? -6 : 6), y: m.t - 22, 'text-anchor': medLeft ? 'end' : 'start',
      text: 'median ' + CW.num(med, 2) }, svg);

    // annotation in the empty right part (full scale only)
    if (!zoomed && rating.max < 2) {
      var ax = narrow ? width - m.r : x(2.45), ay = m.t + ih * 0.36;
      var note = CW.svg('text', { 'class': 's01-anno', x: ax, y: ay, 'text-anchor': narrow ? 'end' : 'middle' }, svg);
      CW.svg('tspan', { x: ax, dy: 0, text: 'Not one caption' }, note);
      CW.svg('tspan', { x: ax, dy: 18, text: "averages 'somewhat funny'" }, note);
      var p0x = ax - (narrow ? 120 : 70), p0y = ay + 30, p1x = x(2) + 4, p1y = base - 10;
      CW.svg('path', { 'class': 's01-arrow', d: 'M' + p0x + ' ' + p0y + ' Q' + (p0x - 6) + ' ' + (p1y - 4) + ' ' + p1x + ' ' + p1y +
        ' M' + (p1x + 1) + ' ' + (p1y - 9) + ' L' + p1x + ' ' + p1y + ' L' + (p1x + 9) + ' ' + (p1y - 2) }, svg);
    }

    // the pin
    if (pin) {
      var px = x(pin.v);
      var gp = CW.svg('g', { 'class': 's01-pin' + (pin.kind === 'best' ? ' is-best' : '') }, svg);
      CW.svg('line', { x1: px, x2: px, y1: base, y2: m.t - 2 }, gp);
      CW.svg('circle', { cx: px, cy: m.t - 2, r: 6 }, gp);
      var right = px > width * 0.62;
      CW.svg('text', { 'class': 's01-pinlab', x: px + (right ? -11 : 11), y: m.t + 3, 'text-anchor': right ? 'end' : 'start',
        text: pin.label + ' ' + CW.num(pin.v, 2) }, gp);
      if (animatePin && !CW.reduced && gp.animate) {
        gp.animate([{ transform: 'translateY(-26px)', opacity: 0 }, { transform: 'translateY(3px)', opacity: 1, offset: 0.7 },
          { transform: 'translateY(0)', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.3,.7,.2,1)' });
      }
    }
    if (inkArrow && !CW.reduced) {
      inkArrow = false;
      Array.prototype.forEach.call(svg.querySelectorAll('.s01-arrow'), function (p) {
        if (!p.getTotalLength || !p.animate) return;
        var len = Math.ceil(p.getTotalLength()) + 1;
        p.style.strokeDasharray = len + ' ' + len;
        p.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }],
          { duration: 700, delay: 250, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'backwards' })
          .onfinish = function () { p.style.strokeDasharray = ''; };
      });
    }
  }
  var inkArrow = false;

  function setDomain(target) {
    cancelAnimationFrame(tween);
    if (CW.reduced) { hi = target; render(false); return; }
    var from = hi, t0 = performance.now(), dur = 650;
    (function step(now) {
      var k = Math.min(1, (now - t0) / dur);
      var e = 1 - Math.pow(1 - k, 3);
      hi = from + (target - from) * e;
      render(false);
      if (k < 1) tween = requestAnimationFrame(step);
    })(t0);
  }

  /* ---------- draw ---------- */
  function draw() {
    if (!sample.length) return;
    if (!bag.length) bag = shuffle(sample.slice());
    var p = bag.pop();
    drawn++;
    var below = 0;
    for (var i = 0; i < allPoints.length; i++) if (allPoints[i].mean_rating < p.mean_rating) below++;
    slip.textContent = '';
    slip.appendChild(el('p', 's01-slip__label', 'Drawn at random'));
    slip.appendChild(el('p', 's01-slip__text', '“' + p.text + '”'));
    slip.appendChild(el('p', 's01-slip__meta', 'Average ' + CW.num(p.mean_rating, 2) + ' from ' + CW.num(p.votes) +
      ' votes: higher than ' + CW.num(below) + ' of the ' + CW.num(allPoints.length) + ' sampled captions.'));
    slip.classList.add('is-drawn');
    if (!CW.reduced && slip.animate) {
      slip.animate([{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }],
        { duration: 450, easing: 'cubic-bezier(.3,.7,.2,1)' });
    }
    pin = { v: p.mean_rating, label: 'this one', kind: 'drawn' };
    render(true);
    drawBtn.lastChild.nodeValue = ' Draw another';
  }

  var allPoints = [];

  Promise.all([CW.data('cartoon_636'), CW.data('similarity_636')]).then(function (res) {
    var c = res[0], s = res[1];
    hist = c.rating_hist; rating = c.rating; nCaptions = c.n_captions;
    allPoints = s.points.filter(function (p) { return p.mean_rating != null; });
    // design 5b: only allowlisted entries, and only ones whose text survived the trim
    sample = allPoints.filter(function (p) { return p.allowlisted === true && typeof p.text === 'string' && p.text.length; });
    allowN = sample.length;
    bag = shuffle(sample.slice());
    if (c.top5 && c.top5[0]) pin = { v: c.top5[0].mean, label: 'best', kind: 'best' };
    poolNote.textContent = 'Each draw is one of ' + CW.num(allowN) + ' hand-checked captions from a random sample of ' +
      CW.num(allPoints.length) + ' (of all ' + CW.num(nCaptions) + '); unchecked text is never shown.';
    zoomBtn.hidden = false;
    drawBtn.hidden = !allowN;
    render(false);
    // first time the chart is seen: the pin drops and the note's arrow inks itself in
    CW.onVisible(plot, function () { inkArrow = true; render(true); }, { margin: 0.25 });
    if ('ResizeObserver' in window) {
      var ro = new ResizeObserver(function () { if (plot.clientWidth !== width) render(false); });
      ro.observe(plot);
    } else window.addEventListener('resize', function () { render(false); });
  }).catch(function () {
    drawBtn.hidden = true;            // static histogram + sentence stay
  });

  drawBtn.addEventListener('click', draw);
  zoomBtn.addEventListener('click', function () {
    var z = zoomBtn.getAttribute('aria-pressed') !== 'true';
    zoomBtn.setAttribute('aria-pressed', z ? 'true' : 'false');
    zoomBtn.textContent = z ? 'Show the full scale' : 'Zoom in';
    setDomain(z ? ZOOM : FULL);
  });
});
