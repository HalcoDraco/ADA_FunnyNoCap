/* s00 — caption duel (owner B2). Static HTML holds all four pairs (readable without JS);
 * this script turns them into a four-round game, reveals the crowd's vote bars from
 * game_pairs.json and records each call in CW.reader.duel. */
CW.ready(function () {
  var root = document.getElementById('s00');
  var game = document.getElementById('s00-game');
  if (!root || !game) return;
  var rounds = Array.prototype.slice.call(root.querySelectorAll('.s00-round'));
  var progress = document.getElementById('s00-progress');
  var dotsEl = document.getElementById('s00-dots');
  var result = document.getElementById('s00-result');
  var nextBtn = document.getElementById('s00-next');
  var summary = document.getElementById('s00-summary');
  var scoreEl = document.getElementById('s00-score');
  var marksEl = document.getElementById('s00-marks');
  var againBtn = document.getElementById('s00-again');
  var N = rounds.length;
  var pairs = null;          // hook_pairs from game_pairs.json (null until loaded / if it fails)
  var cur = 0;
  var calls = [];            // true / false per round

  game.classList.add('is-js');
  rounds.forEach(function (r) {
    var hint = document.createElement('p');
    hint.className = 's00-hint';
    hint.textContent = 'Tap a caption to lock in your call; the crowd\u2019s votes then appear under both.';
    r.querySelector('.s00-pair').appendChild(hint);
  });

  /* ---------- helpers ---------- */
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function stampSvg(kind, cls) {
    var s = CW.svg('svg', { 'class': 'stamp ' + (cls || ''), 'aria-hidden': 'true', focusable: 'false' });
    CW.svg('use', { href: '#st-' + kind }, s);
    return s;
  }
  function stampIn(node) {
    if (CW.reduced || !node.animate) return;
    node.animate([
      { transform: 'scale(1.18) rotate(-6deg)', opacity: 0 },
      { transform: 'scale(1) rotate(-2deg)', opacity: 1 }
    ], { duration: 180, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'backwards' });
    var ring = el('span', 's00-blot');
    node.appendChild(ring);
    var a = ring.animate([{ opacity: .55, transform: 'scale(.9)' }, { opacity: 0, transform: 'scale(1.35)' }],
      { duration: 420, delay: 160, easing: 'ease-out', fill: 'both' });
    a.onfinish = function () { if (ring.parentNode) ring.parentNode.removeChild(ring); };
  }
  function inkDraw(svg) {
    if (CW.reduced) return;
    Array.prototype.forEach.call(svg.querySelectorAll('path'), function (p, i) {
      if (!p.getTotalLength || !p.animate) return;
      var len = Math.ceil(p.getTotalLength()) + 1;
      p.style.strokeDasharray = len + ' ' + len;
      var a = p.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }],
        { duration: 520, delay: 140 + i * 90, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'backwards' });
      a.onfinish = function () { p.style.strokeDasharray = ''; };
    });
  }
  // a hand-drawn tick or cross as an inline path (the sprite <use> cannot be drawn on)
  function doodle(ok) {
    var s = CW.svg('svg', { viewBox: '0 0 24 24', 'class': 's00-doodle', 'aria-hidden': 'true', focusable: 'false' });
    if (ok) CW.svg('path', { d: 'M4.5 12.8 L9.6 18.2 L19.8 5.4' }, s);
    else { CW.svg('path', { d: 'M5.6 5.2 L18.6 18.9' }, s); CW.svg('path', { d: 'M18.9 5.5 L5.3 18.4' }, s); }
    return s;
  }
  function pairOf(i) {                      // round i shows hook_pairs[data-pair]
    if (!pairs) return null;
    var id = +rounds[i].getAttribute('data-pair');
    for (var k = 0; k < pairs.length; k++) if (pairs[k].id === id) return pairs[k];
    return pairs[id] || null;
  }
  function sideOf(i, opt) {                 // 'winner' | 'loser' for option A/B of round i
    var p = pairOf(i);
    if (!p || !p.display_order) return null;
    return p.display_order[opt === 'A' ? 0 : 1];
  }

  /* ---------- progress dots ---------- */
  var dots = [];
  for (var d = 0; d < N; d++) {
    var li = el('li', 's00-dot');
    dotsEl.appendChild(li);
    dots.push(li);
  }
  function renderDots() {
    dots.forEach(function (li, i) {
      li.className = 's00-dot' + (i === cur && calls[i] == null ? ' is-cur' : '') +
        (calls[i] === true ? ' is-hit' : calls[i] === false ? ' is-miss' : '');
      li.textContent = '';
      if (calls[i] != null) li.appendChild(doodle(calls[i]));
    });
  }

  /* ---------- vote bars (from data) ---------- */
  function voteBlock(c) {
    var wrap = el('div', 's00-reveal');
    var n1 = c.votes_1_not_funny, n2 = c.votes_2_somewhat, n3 = c.votes_3_funny;
    var tot = n1 + n2 + n3;
    var bar = el('div', 's00-vbar');
    bar.setAttribute('role', 'img');
    bar.setAttribute('aria-label', n1 + ' not funny, ' + n2 + ' somewhat funny and ' + n3 + ' funny votes');
    [[n1, 'unfunny'], [n2, 'somewhat'], [n3, 'funny']].forEach(function (v) {
      var seg = el('span', 's00-seg s00-seg--' + v[1]);
      seg.style.flexGrow = String(v[0]);
      seg.style.flexBasis = '0';
      bar.appendChild(seg);
    });
    var meta = el('p', 's00-vmeta');
    var mean = el('span', 's00-mean', CW.num(c.mean, 2));
    meta.appendChild(mean);
    meta.appendChild(document.createTextNode(' average from ' + CW.num(tot) + ' votes'));
    var leg = el('ul', 's00-vleg');
    leg.setAttribute('aria-hidden', 'true');
    [[n1, 'unfunny'], [n2, 'somewhat'], [n3, 'funny']].forEach(function (v) {
      var li = el('li');
      li.appendChild(stampSvg(v[1], 'stamp--' + v[1]));
      li.appendChild(document.createTextNode(CW.num(v[0])));
      leg.appendChild(li);
    });
    wrap.appendChild(meta);
    wrap.appendChild(bar);
    wrap.appendChild(leg);
    if (!CW.reduced && bar.animate) {
      bar.animate([{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }],
        { duration: 450, delay: 120, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'backwards' });
    }
    return wrap;
  }

  /* ---------- rounds ---------- */
  function resetRound(r) {
    r.classList.remove('is-done');
    Array.prototype.forEach.call(r.querySelectorAll('.s00-slip'), function (s) {
      s.classList.remove('is-you', 'is-crowd', 'is-other');
      var b = s.querySelector('.s00-pick');
      b.removeAttribute('aria-disabled');
      b.setAttribute('aria-pressed', 'false');
      Array.prototype.forEach.call(s.querySelectorAll('.s00-reveal,.s00-crowd,.s00-you'), function (x) { x.remove(); });
    });
  }
  function show(i) {
    cur = i;
    rounds.forEach(function (r, k) { r.hidden = k !== i; });
    progress.textContent = 'Pair ' + (i + 1) + ' of ' + N;
    nextBtn.hidden = true;
    CW.announce(result, '');
    result.textContent = '';
    renderDots();
  }
  function answer(i, opt) {
    var r = rounds[i];
    if (r.classList.contains('is-done') || i !== cur) return;
    var win = r.getAttribute('data-win');
    // trust the data when it has loaded; the static data-win is the fallback
    var side = sideOf(i, 'A');
    if (side) win = side === 'winner' ? 'A' : 'B';
    var ok = opt === win;
    calls[i] = ok;
    r.classList.add('is-done');
    CW.updateReader(function (rd) { rd.duel[i] = ok; });

    Array.prototype.forEach.call(r.querySelectorAll('.s00-slip'), function (s) {
      var o = s.getAttribute('data-opt');
      var b = s.querySelector('.s00-pick');
      b.setAttribute('aria-disabled', 'true');
      b.setAttribute('aria-pressed', o === opt ? 'true' : 'false');
      if (o === opt) {
        s.classList.add('is-you');
        var you = el('span', 's00-you', 'Your pick');
        s.appendChild(you);
      }
      if (o === win) {
        s.classList.add('is-crowd');
        var st = el('span', 's00-crowd');
        var dd = doodle(true);
        st.appendChild(dd);
        st.appendChild(document.createTextNode("Crowd's pick"));
        s.appendChild(st);
        stampIn(st);
        inkDraw(dd);
      } else {
        s.classList.add('is-other');
      }
      var p = pairOf(i);
      var sd = sideOf(i, o);
      if (p && sd && p[sd]) s.appendChild(voteBlock(p[sd]));
    });

    var gap = pairOf(i) && pairOf(i).mean_gap;
    var msg = (ok ? 'Right. ' : 'Not this time. ') + 'The crowd preferred ' + win +
      (gap != null ? ', by ' + CW.num(gap, 2) + ' points.' : '.');
    CW.announce(result, msg);
    result.className = 's00-result ' + (ok ? 'is-hit' : 'is-miss');
    renderDots();
    nextBtn.hidden = false;
    nextBtn.firstChild.nodeValue = i + 1 < N ? 'Next pair ' : 'See your score ';
  }

  rounds.forEach(function (r, i) {
    Array.prototype.forEach.call(r.querySelectorAll('.s00-slip'), function (s) {
      s.querySelector('.s00-pick').addEventListener('click', function () { answer(i, s.getAttribute('data-opt')); });
    });
  });

  function finish() {
    rounds.forEach(function (r) { r.hidden = true; });
    nextBtn.hidden = true;
    CW.announce(result, '');
    result.textContent = '';
    var hits = calls.filter(function (c) { return c === true; }).length;
    progress.textContent = 'All ' + N + ' pairs played.';
    scoreEl.textContent = 'You called ' + hits + ' of ' + N + '.';
    var said = hits === N ? 'A perfect read of the crowd.'
      : hits >= N - 1 ? 'Sharp instincts: you and the crowd mostly agree.'
      : hits * 2 === N ? 'Exactly what a coin would expect. The story shows why the crowd is hard to read.'
      : 'The crowd is hard to read, even on clear-cut pairs. The rest of the story shows why.';
    sumSaid.textContent = said;
    marksEl.textContent = '';
    calls.forEach(function (c, i) {
      var li = el('li', 's00-mark ' + (c ? 'is-hit' : 'is-miss'));
      var src = rounds[i].querySelector('.s00-thumb img');
      if (src) {
        var im = document.createElement('img');
        im.src = src.getAttribute('src'); im.alt = ''; im.loading = 'lazy';
        var fr = el('span', 's00-mark__img'); fr.appendChild(im); li.appendChild(fr);
      }
      var st = el('span', 's00-mark__st');
      var dd = doodle(c);
      st.appendChild(dd);
      li.appendChild(st);
      marksEl.appendChild(li);
      inkDraw(dd);
    });
    summary.hidden = false;
    stampIn(scoreEl);
    CW.announce(scoreEl.textContent + ' ' + said + ' Your calls are kept for the last screen.');
    try { scoreEl.focus({ preventScroll: true }); } catch (e) { /* ignore */ }
  }
  scoreEl.tabIndex = -1;
  var sumSaid = el('p', 's00-said');
  scoreEl.parentNode.insertBefore(sumSaid, scoreEl.nextSibling);

  nextBtn.addEventListener('click', function () {
    if (cur + 1 < N) {
      show(cur + 1);
      var b = rounds[cur].querySelector('.s00-pick');
      if (b) b.focus();
    } else finish();
  });
  againBtn.addEventListener('click', function () {
    calls = [];
    rounds.forEach(resetRound);
    summary.hidden = true;
    CW.updateReader(function (rd) { rd.duel = []; });
    show(0);
    var b = rounds[0].querySelector('.s00-pick');
    if (b) b.focus();
  });

  show(0);

  CW.data('game_pairs').then(function (d) {
    pairs = d && d.hook_pairs;
    if (!pairs) return;
    // if a round was answered before the data arrived, add its bars now
    rounds.forEach(function (r, i) {
      if (!r.classList.contains('is-done')) return;
      Array.prototype.forEach.call(r.querySelectorAll('.s00-slip'), function (s) {
        var sd = sideOf(i, s.getAttribute('data-opt'));
        var pp = pairOf(i);
        if (sd && pp && pp[sd] && !s.querySelector('.s00-reveal')) s.appendChild(voteBlock(pp[sd]));
      });
    });
  }).catch(function () { /* the game still works from the static data-win attributes */ });
});
