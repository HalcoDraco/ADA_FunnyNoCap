/* s05 · Keep it short: guess with a slider, then 381 dots drop to their longest-group z. (B3) */
CW.ready(function () {
  var root = document.getElementById('s05');
  if (!root) return;
  var S = CW.svg;
  var box = root.querySelector('#s05-box');
  var tally = root.querySelector('#s05-tally');
  var range = root.querySelector('#s05-range');
  var out = root.querySelector('#s05-out');
  var lockBtn = root.querySelector('#s05-lock');
  var skipBtn = root.querySelector('#s05-skip');
  var counter = root.querySelector('#s05-counter');
  var readout = root.querySelector('#s05-readout');
  var live = root.querySelector('#s05-live');
  var table = root.querySelector('#s05-table');
  var gBtns = Array.prototype.slice.call(root.querySelectorAll('.s05-g'));

  function lin(d0, d1, r0, r1) { return function (v) { return r0 + (v - d0) / (d1 - d0) * (r1 - r0); }; }
  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }

  var pools = [], N = 0, drawings = {}, guess = null, revealed = false, field = 'longest_z';
  var cur = [];             // current y value (z) per pool, 0 before the reveal
  var sel = 0, i636 = 0, W = 0, H = 0, x, y, dotEls = [], focusEl, svg, tsvg;
  var anim = 0, shownCount = 0;

  Promise.all([CW.data('length_by_pool'), CW.data('drawings')]).then(function (r) {
    var d = r[0];
    drawings = r[1] || {};
    pools = d.pools.filter(function (p) { return p.in_381_count; })
      .sort(function (a, b) { return a.image_id - b.image_id; });
    N = pools.length;
    cur = pools.map(function () { return 0; });
    pools.forEach(function (p, i) { if (p.image_id === 636) i636 = i; });
    sel = i636;
    range.max = String(N);
    range.value = String(Math.round(N / 2));
    range.disabled = false;
    lockBtn.disabled = false;
    setGuessText(false);
    buildTable(d.summary);
    var nojs = box.querySelector('.s05-nojs');
    if (nojs) nojs.remove();
    box.tabIndex = 0;
    box.setAttribute('role', 'slider');
    box.setAttribute('aria-label', 'Browse the pools one by one with the arrow keys');
    box.setAttribute('aria-valuemin', '1');
    box.setAttribute('aria-valuemax', String(N));
    draw();
    drawTally();
    setCounter(0);
    showPool(sel, false);
    var ro = new ResizeObserver(function () {
      if (Math.round(box.clientWidth) !== W || Math.round(box.clientHeight) !== H) { draw(); drawTally(); showPool(sel, false); }
    });
    ro.observe(box);
  }).catch(function () { /* static headline and text carry the finding */ });

  /* ---------- guess ---------- */
  function setGuessText(locked) {
    var v = +range.value;
    out.textContent = String(v);
    range.setAttribute('aria-valuetext', v + ' of ' + N + ' pools' + (locked ? ' (your guess)' : ''));
  }
  range.addEventListener('input', function () {
    if (revealed) return;
    setGuessText(false);
    drawTally();
  });
  lockBtn.addEventListener('click', function () {
    guess = +range.value;
    setGuessText(true);
    reveal();
  });
  skipBtn.addEventListener('click', function () { reveal(); });
  gBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      field = b.getAttribute('data-g');
      gBtns.forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      if (!revealed) { reveal(); return; }
      moveTo(field, 650, 0);
    });
  });

  function reveal() {
    if (!N) return;
    if (!revealed) {
      revealed = true;
      range.disabled = true;
      lockBtn.disabled = true;
      skipBtn.hidden = true;
      if (guess == null) out.textContent = '–';
    }
    moveTo(field, 1700, 1);
  }

  function countBelow(f) {
    var n = 0;
    pools.forEach(function (p) { if (p[f] < 0) n++; });
    return n;
  }

  /* drop (stagger = 1) or glide (stagger = 0) every dot to field f; the counter follows landed dots */
  function moveTo(f, ms, stagger) {
    cancelAnimationFrame(anim);
    var from = cur.slice(), to = pools.map(function (p) { return p[f]; });
    var total = countBelow(f);
    var msg = (f === 'longest_z' ? 'Longest' : 'Shortest') + ' tenth: below its pool’s average in ' + total + ' of ' + N + ' pools.' +
      (guess != null && f === 'longest_z' ? ' Your guess was ' + guess + '.' : '');
    if (CW.reduced || ms <= 0) {
      cur = to; place(); setCounter(total); drawTally(); showPool(sel, false); CW.announce(live, msg); return;
    }
    var t0 = performance.now(), each = stagger ? 420 : ms, spread = stagger ? ms - each : 0;
    function frame(now) {
      var el = now - t0, landedBelow = 0, done = true;
      for (var i = 0; i < N; i++) {
        var start = spread * i / N, p = Math.max(0, Math.min(1, (el - start) / each));
        if (p < 1) done = false;
        cur[i] = from[i] + (to[i] - from[i]) * easeOut(p);
        if (p >= 1 && to[i] < 0) landedBelow++;
      }
      place();
      setCounter(stagger ? landedBelow : Math.round(countNow()));
      if (!done) anim = requestAnimationFrame(frame);
      else { cur = to; place(); setCounter(total); drawTally(); showPool(sel, false); CW.announce(live, msg); }
    }
    function countNow() { var n = 0; for (var i = 0; i < N; i++) if (cur[i] < 0) n++; return n; }
    anim = requestAnimationFrame(frame);
  }

  function setCounter(n) {
    shownCount = n;
    counter.textContent = '';
    var b = document.createElement('b');
    b.textContent = revealed ? String(n) : '?';
    var sm = document.createElement('small');
    sm.textContent = ' of ' + N;
    b.appendChild(sm);
    counter.appendChild(b);
    counter.appendChild(document.createTextNode(
      (field === 'longest_z' ? 'pools where the longest tenth' : 'pools where the shortest tenth') + ' scores below its pool’s average'));
  }

  /* ---------- strip ---------- */
  function draw() {
    W = Math.round(box.clientWidth); H = Math.round(box.clientHeight);
    if (W < 50) return;
    var narrow = W < 520;
    var m = { l: narrow ? 40 : 52, r: narrow ? 8 : 16, t: 14, b: 30 };
    x = lin(0, N - 1, m.l + 4, W - m.r - 4);
    y = lin(-0.6, 0.45, H - m.b, m.t);
    var old = box.querySelector('svg');
    svg = S('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true' });
    S('rect', { x: m.l, y: y(0), width: W - m.l - m.r, height: y(-0.6) - y(0), class: 's05-below' }, svg);
    [-0.5, -0.25, 0.25].forEach(function (t) {
      S('line', { x1: m.l, x2: W - m.r, y1: Math.round(y(t)) + .5, y2: Math.round(y(t)) + .5, class: 's05-grid' }, svg);
      S('text', { x: m.l - 6, y: y(t) + 4, 'text-anchor': 'end', text: CW.num(t, 2, { sign: true }) }, svg);
    });
    S('line', { x1: m.l, x2: W - m.r, y1: y(0), y2: y(0), class: 's05-zero' }, svg);
    S('text', { x: m.l - 6, y: y(0) + 4, 'text-anchor': 'end', class: 's05-ann', text: narrow ? 'avg' : 'average' }, svg);
    S('text', { x: W - m.r, y: y(-0.6) - 8, 'text-anchor': 'end', class: 's05-ann', text: 'below average' }, svg);
    S('text', { x: m.l, y: H - 6, text: narrow ? 'one dot per pool, in contest order' : 'one dot per pool, in contest order; height = SD above or below its pool\u2019s average' }, svg);
    // even-exposure stretch: a bracket over the uniform pools
    var u = pools.map(function (p, i) { return p.cohort === 'approx_uniform' ? i : -1; }).filter(function (i) { return i >= 0; });
    if (u.length) {
      var ux0 = x(u[0]) - 3, ux1 = x(u[u.length - 1]) + 3;
      S('path', { d: 'M' + ux0 + ' ' + (m.t + 8) + ' V ' + (m.t + 2) + ' H ' + ux1 + ' V ' + (m.t + 8), fill: 'none', stroke: 'currentColor', class: 's05-grid', style: 'stroke:var(--ink-soft)' }, svg);
      S('text', { x: (ux0 + ux1) / 2, y: m.t - 2, 'text-anchor': 'middle', text: 'filled: ' + u.length + ' even contests' }, svg);
    }
    var gd = S('g', null, svg);
    var r = narrow ? 2 : 2.6;
    dotEls = pools.map(function (p, i) {
      return S('circle', { cx: x(i).toFixed(1), r: p.cohort === 'approx_uniform' ? r + .6 : r, class: 's05-dot ' + (p.cohort === 'approx_uniform' ? 'is-u' : 'is-a') }, gd);
    });
    // uniform dots on top
    dotEls.forEach(function (e, i) { if (pools[i].cohort === 'approx_uniform') gd.appendChild(e); });
    svg.ring = S('circle', { r: 7, class: 'r636' }, svg);
    svg.ringLab = S('text', { class: 's05-ann s05-ann--r', text: 'Reaper' }, svg);
    focusEl = S('circle', { r: 6, class: 's05-focus' }, svg);
    if (old) box.replaceChild(svg, old); else box.appendChild(svg);
    place();
  }

  function place() {
    if (!svg) return;
    for (var i = 0; i < N; i++) dotEls[i].setAttribute('cy', y(cur[i]).toFixed(1));
    var rx = x(i636), ry = y(cur[i636]);
    svg.ring.setAttribute('cx', rx); svg.ring.setAttribute('cy', ry);
    svg.ringLab.setAttribute('x', rx + 10); svg.ringLab.setAttribute('y', ry + 18);
    focusEl.setAttribute('cx', x(sel)); focusEl.setAttribute('cy', y(cur[sel]));
    focusEl.style.display = sel === i636 ? 'none' : '';
  }

  /* ---------- tally: your guess, the coin, the count ---------- */
  function drawTally() {
    var w = Math.round(tally.clientWidth), h = Math.round(tally.clientHeight);
    if (w < 50 || !N) return;
    var m = { l: 4, r: 4 };
    var tx = lin(0, N, m.l, w - m.r);
    var yb = 34, bh = 14;
    var old = tally.querySelector('svg');
    tsvg = S('svg', { width: w, height: h, viewBox: '0 0 ' + w + ' ' + h });
    S('rect', { x: tx(0), y: yb, width: tx(N) - tx(0), height: bh, class: 's05-ttrack' }, tsvg);
    var total = countBelow(field);
    if (revealed) S('rect', { x: tx(0), y: yb, width: tx(total) - tx(0), height: bh, class: 's05-tbar' }, tsvg);
    // coin: if length told you nothing, about half the pools would fall below by chance
    var half = N / 2;
    S('line', { x1: tx(half), x2: tx(half), y1: yb - 8, y2: yb + bh + 8, class: 'coin-line' }, tsvg);
    var narrow = w < 520;
    S('text', { x: tx(half), y: yb + bh + 42, 'text-anchor': 'middle', class: 's05-ann', text: 'coin flip: about half' }, tsvg);
    if (revealed) {
      S('text', { x: tx(total), y: yb + bh + 20, 'text-anchor': 'end', class: 's05-ann', text: 'the crowd: ' + total }, tsvg);
    }
    var gv = guess != null ? guess : (!revealed ? +range.value : null);
    if (gv != null) {
      var gx = tx(gv);
      S('path', { d: 'M' + (gx - 7) + ' ' + (yb - 14) + ' L ' + (gx + 7) + ' ' + (yb - 14) + ' L ' + gx + ' ' + (yb - 2) + ' Z', class: 's05-you' }, tsvg);
      var anc = gv > N * 0.8 ? 'end' : (gv < N * 0.2 ? 'start' : 'middle');
      S('text', { x: gx + (anc === 'end' ? 8 : anc === 'start' ? -8 : 0), y: yb - 19, 'text-anchor': anc, class: 's05-ann s05-ann--r', text: 'you: ' + gv }, tsvg);
    }
    S('text', { x: tx(0), y: yb + bh + 20, text: '0' }, tsvg);
    if (gv == null || gv < N * 0.85) S('text', { x: tx(N), y: yb - 6, 'text-anchor': 'end', text: String(N) }, tsvg);  // right end of the scale (B1)
    if (old) tally.replaceChild(tsvg, old); else tally.appendChild(tsvg);
  }

  /* ---------- browsing pools: pointer + arrow keys ---------- */
  function showPool(i, announce) {
    sel = Math.max(0, Math.min(N - 1, i));
    place();
    var p = pools[sel];
    box.setAttribute('aria-valuenow', String(sel + 1));
    var txt = 'Contest ' + p.image_id + ', ' + (p.cohort === 'approx_uniform' ? 'even' : 'uneven') + ' exposure' +
      (p.image_id === 636 ? ' (the Reaper)' : '') + ': longest tenth ' + CW.num(p.longest_z, 2, { sign: true }) +
      ' SD, shortest tenth ' + CW.num(p.shortest_z, 2, { sign: true }) + ' SD, ' + CW.num(p.n_captions) + ' captions.';
    box.setAttribute('aria-valuetext', txt);
    readout.textContent = '';
    var dr = drawings[String(p.image_id)];
    if (dr && dr.src) {
      var fig = document.createElement('figure');
      fig.className = 'card';
      var img = document.createElement('img');
      img.src = dr.src; img.alt = dr.alt || ''; img.width = dr.w; img.height = dr.h; img.loading = 'lazy'; img.decoding = 'async';
      fig.appendChild(img);
      readout.appendChild(fig);
    }
    var div = document.createElement('div');
    var p1 = document.createElement('p');
    var b = document.createElement('b');
    b.textContent = 'Contest ' + p.image_id + (p.image_id === 636 ? ', the Reaper' : '');
    p1.appendChild(b);
    p1.appendChild(document.createTextNode(', ' + (p.cohort === 'approx_uniform' ? 'even exposure' : 'uneven exposure') + ', ' + CW.num(p.n_captions) + ' captions'));
    div.appendChild(p1);
    var p2 = document.createElement('p');
    p2.textContent = revealed
      ? 'Longest tenth: ' + CW.num(p.longest_z, 2, { sign: true }) + ' SD. Shortest tenth: ' + CW.num(p.shortest_z, 2, { sign: true }) + ' SD.'
      : 'Lock in a guess (or skip) to drop the dots.';
    div.appendChild(p2);
    var p3 = document.createElement('p');
    p3.className = 's05-key';
    p3.textContent = 'Hover, tap or use the arrow keys on the strip to visit any pool. Contest 540 is not counted (random allocation, sanity check only). Coin flip: if length told nothing, about half of the pools would fall below average.';
    div.appendChild(p3);
    readout.appendChild(div);
    if (announce) CW.announce(live, revealed ? txt : 'Contest ' + p.image_id + '.');
  }

  function nearest(clientX, clientY) {
    var r = box.getBoundingClientRect(), px = clientX - r.left, py = clientY - r.top, best = 0, bd = Infinity;
    for (var i = 0; i < N; i++) {
      var dx = x(i) - px, dy = (y(cur[i]) - py) * 0.35, dd = dx * dx + dy * dy;
      if (dd < bd) { bd = dd; best = i; }
    }
    return best;
  }
  box.addEventListener('pointermove', function (e) { if (N && e.pointerType === 'mouse') showPool(nearest(e.clientX, e.clientY), false); });
  box.addEventListener('click', function (e) { if (N) showPool(nearest(e.clientX, e.clientY), false); });
  box.addEventListener('keydown', function (e) {
    if (!N) return;
    var k = e.key, i = sel;
    if (k === 'ArrowRight' || k === 'ArrowUp') i++;
    else if (k === 'ArrowLeft' || k === 'ArrowDown') i--;
    else if (k === 'PageUp') i += 10;
    else if (k === 'PageDown') i -= 10;
    else if (k === 'Home') i = 0;
    else if (k === 'End') i = N - 1;
    else if (k === 'r' || k === 'R') i = i636;
    else return;
    e.preventDefault();
    showPool(i, true);
  });

  /* ---------- table twin (from the summary in the data file) ---------- */
  function buildTable(sm) {
    table.textContent = '';
    var cap = table.createCaption();
    cap.textContent = 'Pools where the longest and the shortest tenth of captions score below the pool average (per-pool values: website recomputation from the raw files with the project code; it reproduces ' + sm.longest_below_zero + ' of ' + sm.pools_in_count + ')';
    var hr = table.insertRow();
    ['Group', 'Pools', 'Longest tenth below average', 'Mean z of longest tenth', 'Shortest tenth below average'].forEach(function (t) {
      var th = document.createElement('th'); th.scope = 'col'; th.textContent = t; hr.appendChild(th);
    });
    [['approx_uniform', 'Even exposure'], ['uneven', 'Uneven exposure']].forEach(function (c) {
      var s = sm.by_cohort[c[0]];
      var ps = pools.filter(function (p) { return p.cohort === c[0]; });
      var tr = table.insertRow();
      [c[1], s.pools, s.longest_below_zero, CW.num(s.mean_longest_z, 2), ps.filter(function (p) { return p.shortest_z < 0; }).length]
        .forEach(function (v) { tr.insertCell().textContent = String(v); });
    });
  }
});
