/* s08 — Game vs model vs coin (owner: B4).
 * Seven rounds from game_pairs.vs_model_pairs, "photo finish" stamp when the crowd's own
 * gap is under 2 SE (clearer_pair_notebook_rule false), scoreboard with an exact binomial
 * 95% interval for the reader, the Model at its benchmark, the Coin as a dashed line, and
 * a lane of simulated coin players. Writes CW.reader.game. */
CW.ready(function () {
  'use strict';
  var root = document.getElementById('s08');
  if (!root) return;
  var $ = function (sel) { return root.querySelector(sel); };
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function svgUse(id, cls) {
    var s = CW.svg('svg', { class: 'stamp ' + (cls || ''), 'aria-hidden': 'true', focusable: 'false' });
    CW.svg('use', { href: '#' + id }, s);
    return s;
  }
  function pct(v) { return (Math.max(0, Math.min(1, v)) * 100).toFixed(2) + '%'; }

  /* ---------- exact (Clopper-Pearson) binomial interval ---------- */
  function binomCdf(k, n, p) {          // P(X <= k)
    if (k < 0) return 0;
    if (k >= n) return 1;
    var s = 0, c = 1;
    for (var i = 0; i <= k; i++) {
      if (i > 0) c = c * (n - i + 1) / i;
      s += c * Math.pow(p, i) * Math.pow(1 - p, n - i);
    }
    return s;
  }
  function cpInterval(k, n, alpha) {
    alpha = alpha || 0.05;
    // lower: p where P(X >= k | p) = alpha/2 (increases with p)
    var lower = 0;
    if (k > 0) {
      var lo = 0, hi = 1;
      for (var a = 0; a < 60; a++) { var m = (lo + hi) / 2; if (1 - binomCdf(k - 1, n, m) < alpha / 2) lo = m; else hi = m; }
      lower = (lo + hi) / 2;
    }
    // upper: p where P(X <= k | p) = alpha/2 (decreases with p)
    var upper = 1;
    if (k < n) {
      var lo2 = 0, hi2 = 1;
      for (var b = 0; b < 60; b++) { var m2 = (lo2 + hi2) / 2; if (binomCdf(k, n, m2) > alpha / 2) lo2 = m2; else hi2 = m2; }
      upper = (lo2 + hi2) / 2;
    }
    return [lower, upper];
  }
  function tailAtLeast(k, n) { return 1 - binomCdf(k - 1, n, 0.5); }   // coin does at least this well

  /* ---------- seeded coin players ---------- */
  function rng(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  var NCOINS = 9;
  var G = { pairs: null, i: 0, answers: [], seed: 636, coins: [], rand: null, drawings: {}, bench: null };

  var stage = $('#s08-stage'), res = $('#s08-res'), roundEl = $('#s08-round'), pips = $('#s08-pips');
  var btnNext = $('#s08-next'), btnAgain = $('#s08-again');
  var crowd = $('#s08-crowd'), crowdVal = $('#s08-crowd-val'), youVal = $('#s08-you-val'), sum = $('#s08-sum');
  var youTrack = $('#s08-you-track');

  /* ---------- scoreboard ---------- */
  function drawAxis() {
    var ax = $('#s08-axis');
    ax.textContent = '';
    [0, 0.25, 0.5, 0.75, 1].forEach(function (t) {
      var s = el('span', 's08-tick' + (t === 0.5 ? ' is-coin' : ''), CW.num(t * 100, 0) + '%');
      s.style.left = pct(t);
      ax.appendChild(s);
    });
    var over = root.querySelector('.s08-overlay');
    over.querySelector('.s08-coinline').style.left = pct(G.bench ? G.bench.chance : 0.5);
  }
  function drawModel() {
    var b = G.bench;
    var t = $('#s08-model-track');
    var band = t.querySelector('.s08-band');
    band.style.left = pct(b.ci[0]); band.style.width = 'calc(' + pct(b.ci[1]) + ' - ' + pct(b.ci[0]) + ')';
    t.querySelector('.s08-dot').style.left = pct(b.model);
    $('#s08-coin-track .s08-coin').style.left = pct(b.chance);
  }
  function answered() { return G.answers.length; }
  function hits() { return G.answers.filter(Boolean).length; }

  function drawYou() {
    var n = answered(), k = hits();
    var dot = youTrack.querySelector('.s08-dot'), wh = youTrack.querySelector('.s08-wh');
    if (!n) { youTrack.classList.remove('is-on'); youVal.textContent = 'Play a round to get on the board.'; return; }
    var ci = cpInterval(k, n);
    youTrack.classList.add('is-on');
    dot.style.left = pct(k / n);
    wh.style.left = pct(ci[0]); wh.style.width = 'calc(' + pct(ci[1]) + ' - ' + pct(ci[0]) + ')';
    youVal.textContent = k + '/' + n + ' = ' + CW.num(k / n * 100, 0) + '%, 95% interval ' +
      CW.num(ci[0] * 100, 0) + '% to ' + CW.num(ci[1] * 100, 0) + '% (exact binomial)';
  }

  function buildCoins() {
    crowd.textContent = '';
    G.coins = [];
    for (var c = 0; c < NCOINS; c++) {
      var s = el('span', 's08-cp');
      s.style.left = '50%';
      s.style.setProperty('--lane', c % 3);
      s.style.visibility = 'hidden';          // shown from round 1 on (B1 final pass: no stacked chain before play)
      crowd.appendChild(s);
      G.coins.push({ el: s, wins: 0 });
    }
  }
  function flipCoins() {
    var n = answered();
    var stackAt = {};
    G.coins.forEach(function (c) {
      if (G.rand() < 0.5) c.wins++;
      var share = c.wins / n;
      var key = c.wins;
      var lane = stackAt[key] = (stackAt[key] || 0) + 1;
      c.el.style.left = pct(share);
      c.el.style.visibility = '';
      c.el.style.setProperty('--lane', (lane - 1) % 4);
      c.el.title = '';
      if (!CW.reduced && c.el.animate) {
        c.el.animate([
          { transform: 'translate(-50%,0) rotateY(0deg)' },
          { transform: 'translate(-50%,-7px) rotateY(180deg)', offset: 0.5 },
          { transform: 'translate(-50%,0) rotateY(360deg)' }
        ], { duration: 520 + (c.wins * 37 % 160), easing: 'ease-in-out' });
      }
    });
    var w = G.coins.map(function (c) { return c.wins; });
    var lo = Math.min.apply(null, w), hi = Math.max.apply(null, w);
    crowdVal.textContent = NCOINS + ' coins, ' + n + ' flip' + (n > 1 ? 's' : '') + ' each: from ' + lo + '/' + n + ' to ' + hi + '/' + n + '.';
  }

  /* ---------- the rounds ---------- */
  function drawPips() {
    pips.textContent = '';
    G.pairs.forEach(function (p, k) {
      var li = el('li', 's08-pip');
      var a = G.answers[k];
      if (a === true) { li.classList.add('is-hit'); li.appendChild(svgUse('st-check')); li.appendChild(el('span', 'sr-only', 'Round ' + (k + 1) + ': right')); }
      else if (a === false) { li.classList.add('is-miss'); li.appendChild(svgUse('st-cross')); li.appendChild(el('span', 'sr-only', 'Round ' + (k + 1) + ': wrong')); }
      else { li.appendChild(el('span', 'sr-only', 'Round ' + (k + 1) + ': not played')); }
      if (k === G.i && a == null) li.classList.add('is-now');
      pips.appendChild(li);
    });
  }

  function voteBar(c) {
    var wrap = el('span', 's08-vbar');
    var tot = c.votes;
    [['votes_1_not_funny', 'v1'], ['votes_2_somewhat', 'v2'], ['votes_3_funny', 'v3']].forEach(function (kk) {
      var seg = el('span', 's08-seg s08-seg--' + kk[1]);
      seg.style.width = (c[kk[0]] / tot * 100).toFixed(2) + '%';
      wrap.appendChild(seg);
    });
    return wrap;
  }

  function loadRound() {
    var p = G.pairs[G.i];
    stage.textContent = '';
    res.textContent = '';
    btnNext.hidden = true;
    roundEl.textContent = 'Round ' + (G.i + 1) + ' of ' + G.pairs.length;
    var row = el('div', 's08-stage__row');
    var fig = el('figure', 'card s08-thumb');
    var d = G.drawings[String(p.cartoon)] || {};
    if (p.image) {
      var img = el('img');
      img.src = p.image;
      img.alt = d.alt || 'Contest drawing';
      if (d.w && d.h) { img.width = d.w; img.height = d.h; }
      img.loading = 'lazy';
      img.decoding = 'async';
      fig.appendChild(img);
    }
    row.appendChild(fig);
    var right = el('div', 's08-stage__q');
    right.appendChild(el('p', 's08-q', 'Which wording did the crowd rate higher?'));
    var opts = el('div', 's08-opts');
    p.display_order.forEach(function (side) {
      var b = el('button', 'caption-slip s08-opt');
      b.type = 'button';
      b.setAttribute('data-side', side);
      b.appendChild(el('span', 'quote s08-opt__txt', '"' + p[side].text + '"'));
      b.addEventListener('click', function () { answer(side); });
      opts.appendChild(b);
    });
    right.appendChild(opts);
    row.appendChild(right);
    stage.appendChild(row);
    drawPips();
  }

  function answer(side) {
    if (G.answers[G.i] != null) return;
    var p = G.pairs[G.i];
    var ok = side === 'winner';
    G.answers[G.i] = ok;
    var idx = G.i;
    CW.updateReader(function (r) { r.game[idx] = ok; });
    // reveal on the two cards
    Array.prototype.forEach.call(stage.querySelectorAll('.s08-opt'), function (b) {
      var s = b.getAttribute('data-side'), c = p[s];
      b.setAttribute('aria-disabled', 'true');
      b.classList.toggle('is-win', s === 'winner');
      b.classList.toggle('is-pick', s === side);
      var info = el('span', 's08-opt__info');
      var top = el('span', 's08-opt__line');
      top.appendChild(el('b', 's08-opt__mean', CW.num(c.mean, 2)));
      top.appendChild(el('span', 's08-opt__votes', ' mean of ' + CW.num(c.votes, 0) + ' votes'));
      if (s === 'winner') top.appendChild(el('span', 's08-opt__tag', 'crowd’s pick'));
      info.appendChild(top);
      info.appendChild(voteBar(c));
      b.appendChild(info);
    });
    var gapSE = (p.winner.z - p.loser.z) / Math.sqrt(p.winner.se_z * p.winner.se_z + p.loser.se_z * p.loser.se_z);
    var photo = !p.clearer_pair_notebook_rule;
    var stamp = el('p', 's08-stamp' + (photo ? ' is-photo' : ''));
    stamp.appendChild(el('span', 's08-stamp__big', photo ? 'Photo finish' : 'Clearer gap'));
    stamp.appendChild(el('span', 's08-stamp__small', 'gap ' + CW.num(p.mean_gap, 2) + ' points = ' + CW.num(gapSE, 1) + ' SE' + (photo ? ', under 2 SE' : '')));
    res.appendChild(stamp);
    if (!CW.reduced && stamp.animate) {
      stamp.animate([{ transform: 'scale(1.18) rotate(-6deg)', opacity: 0 }, { transform: 'scale(1) rotate(-2deg)', opacity: 1 }],
        { duration: 180, easing: 'ease-out' });
    }
    var msg = (ok ? 'Right. ' : 'Not this time. ') + 'The crowd preferred "' + p.winner.text + '" by ' + CW.num(p.mean_gap, 2) +
      ' points' + (photo ? ', a photo finish: under 2 standard errors.' : '.') +
      ' The Model has no saved answer for this round; overall it is right ' + CW.fact('a6_acc_stylelm_orig').display + ' of the time.';
    res.appendChild(el('p', 's08-msg', msg));
    CW.announce(msg);
    drawPips();
    drawYou();
    flipCoins();
    summary();
    var next = nextOpen();
    if (next >= 0) { btnNext.hidden = false; }
    btnAgain.hidden = answered() < G.pairs.length;
  }

  function nextOpen() {
    for (var k = 1; k <= G.pairs.length; k++) {
      var j = (G.i + k) % G.pairs.length;
      if (G.answers[j] == null) return j;
    }
    return -1;
  }

  function summary() {
    var n = answered(), k = hits(), N = G.pairs.length;
    if (!n) { sum.textContent = ''; return; }
    var ci = cpInterval(k, n);
    var t;
    if (n < N) {
      t = 'After ' + n + ' of ' + N + ' rounds: you ' + k + '/' + n + '. Your likely range still runs from ' +
        CW.num(ci[0] * 100, 0) + '% to ' + CW.num(ci[1] * 100, 0) + '%.';
    } else {
      var coinOK = ci[0] <= (G.bench ? G.bench.chance : 0.5);
      t = 'Final: you ' + k + '/' + N + ' (95% interval ' + CW.num(ci[0] * 100, 0) + '% to ' + CW.num(ci[1] * 100, 0) + '%). ';
      t += coinOK
        ? 'That range includes the coin’s 50%, so these rounds cannot tell you apart from chance, and the same goes for the Model’s edge: it took thousands of pairs to see it.'
        : 'That range clears 50%, yet a coin scores this well ' + CW.num(tailAtLeast(k, N) * 100, 1) + '% of the time; and the Model’s small edge needed thousands of pairs to show.';
    }
    sum.textContent = t;
  }

  btnNext.addEventListener('click', function () {
    var j = nextOpen();
    if (j < 0) return;
    G.i = j;
    loadRound();
    var first = stage.querySelector('.s08-opt');
    if (first) first.focus({ preventScroll: true });
  });
  btnAgain.addEventListener('click', function () {
    G.answers = []; G.i = 0; G.seed += 1; G.rand = rng(G.seed);
    CW.updateReader(function (r) { r.game = []; });
    buildCoins();
    crowdVal.textContent = 'Each one flips a coin every time you play a round.';
    btnAgain.hidden = true;
    drawYou(); summary();
    loadRound();
    var first = stage.querySelector('.s08-opt');
    if (first) first.focus({ preventScroll: true });
  });

  /* ---------- start ---------- */
  G.rand = rng(G.seed);
  buildCoins();
  drawAxis();
  Promise.all([CW.data('game_pairs'), CW.data('drawings').catch(function () { return {}; })]).then(function (r) {
    var gp = r[0];
    G.drawings = r[1] || {};
    var mb = gp.model_benchmarks;
    G.bench = {
      model: mb.style_lm_original.value,
      ci: [mb.style_lm_original_ci95.value[0] / 100, mb.style_lm_original_ci95.value[1] / 100],
      chance: mb.chance.value
    };
    G.pairs = gp.vs_model_pairs.slice().sort(function (a, b) { return a.id - b.id; });
    drawAxis();
    drawModel();
    // restore from a reader state kept by claude.ai hot reload, if any
    var prev = CW.reader.game || [];
    for (var k = 0; k < G.pairs.length; k++) if (prev[k] === true || prev[k] === false) G.answers[k] = prev[k];
    G.i = 0;
    while (G.i < G.pairs.length - 1 && G.answers[G.i] != null) G.i++;
    loadRound();
    drawYou();
  }).catch(function () { /* static scoreboard text stays */ });
});
