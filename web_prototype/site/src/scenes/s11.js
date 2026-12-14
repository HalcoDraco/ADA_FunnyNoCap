/* s11 — Verdict board (owner B5). Four flip cards (front: the reader's call from scene 2;
 * back: verdict, key number vs baseline, caveat), then You vs the Model vs the Coin. */
CW.ready(function () {
  'use strict';
  var root = document.getElementById('s11');
  if (!root) return;
  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  var SAID = { helps: 'goes with higher ratings', none: 'makes no difference', hurts: 'goes with lower ratings' };
  // story.md scene 11, "The votes say" lines (verbatim; numbers from facts)
  function disp(id) { var f = CW.fact(id); return f ? f.display : ''; }
  var VOTES_SAY = {
    short: 'a long caption goes with lower ratings (' + disp('a2_longest_below_avg') + ' of ' + disp('a2_course_pools') + ' pools); the shortest are only average.',
    original: "an idea few others had goes with lower ratings, as far as 'unlike the others' can be measured: isolated captions rate lowest, often typos.",
    wording: "plainer, calmer phrasing goes with slightly higher ratings, but the difference is tiny, so 'no difference' and 'higher' both count.",
    news: "no detectable difference in the crowd's rating. If you said 'lower': editors shortlist news captions less often (extension), but the crowd does not rate them lower."
  };

  /* ---------------- key number vs baseline meters ---------------- */
  function val(id) { var f = CW.fact(id); return f && typeof f.value === 'number' ? f.value : null; }
  var METERS = {
    short: function () { var v = val('a2_longest_below_avg'), n = val('a2_course_pools'); return v && n ? { lo: 0, hi: 100, v: 100 * v / n, base: 50, unit: '% of pools', baseLab: 'half' } : null; },
    original: function () { var v = val('a3_rho_minilm_uniform22'); return v != null ? { lo: -0.5, hi: 0.5, v: v, base: 0, unit: '', baseLab: 'no link', zero: true } : null; },
    wording: function () { var v = val('a6_acc_stylelm_orig'), c = val('a6_chance'); return v != null && c != null ? { lo: 0, hi: 100, v: v, base: c, unit: '%', baseLab: 'the Coin' } : null; },
    news: function () { var v = val('a8_fin_observed'), e = val('a8_fin_expected'); return v != null && e != null ? { lo: 0, hi: Math.ceil(e / 5) * 5, v: v, base: e, unit: ' finalists', baseLab: 'random draw' } : null; }
  };
  $$('[data-meter]').forEach(function (box) {
    var spec = METERS[box.getAttribute('data-meter')] && METERS[box.getAttribute('data-meter')]();
    if (!spec) return;
    var X = function (v) { return 100 * (v - spec.lo) / (spec.hi - spec.lo); };
    var m = el('div', 's11-meter');
    m.setAttribute('aria-hidden', 'true');
    var bar = el('span', 's11-meter__bar');
    var a = spec.zero ? Math.min(X(0), X(spec.v)) : 0, b = spec.zero ? Math.max(X(0), X(spec.v)) : X(spec.v);
    bar.style.left = a + '%';
    bar.style.width = Math.max(1.5, b - a) + '%';
    m.appendChild(bar);
    var base = el('span', 's11-meter__base');
    base.style.left = X(spec.base) + '%';
    m.appendChild(base);
    if (spec.zero) base.classList.add('s11-meter__base--solid');   // dashed = chance only
    var bl = el('span', 's11-meter__lab', spec.baseLab);
    var bx = X(spec.base);
    bl.style.left = bx + '%';
    if (bx > 80) bl.classList.add('s11-meter__lab--r');
    m.appendChild(bl);
    box.appendChild(m);
  });

  /* ---------------- flip cards ---------------- */
  var cards = $$('.s11-card');
  $('.s11-board').classList.add('s11-board--js');
  var allBtn = $('#s11-all');
  function showBack(card, back, animate) {
    var front = card.querySelector('.s11-front'), bk = card.querySelector('.s11-back'), btn = card.querySelector('.s11-flip');
    function swap() {
      front.hidden = back;
      bk.hidden = !back;
      card.classList.toggle('is-flipped', back);
      btn.setAttribute('aria-expanded', String(back));
      btn.textContent = back ? 'See your guess' : 'See the verdict';
    }
    if (!animate || CW.reduced || !card.animate) { swap(); return; }
    card.animate([{ transform: 'perspective(900px) rotateY(0deg)' }, { transform: 'perspective(900px) rotateY(88deg)' }],
      { duration: 140, easing: 'ease-in' }).finished.then(function () {
      swap();
      card.animate([{ transform: 'perspective(900px) rotateY(-88deg)' }, { transform: 'perspective(900px) rotateY(0deg)' }],
        { duration: 180, easing: 'cubic-bezier(.3,.7,.2,1)' });
    }).catch(swap);
  }
  cards.forEach(function (card) {
    var btn = card.querySelector('.s11-flip');
    btn.hidden = false;
    showBack(card, false, false);
    btn.addEventListener('click', function () {
      showBack(card, btn.getAttribute('aria-expanded') !== 'true', true);
      updateAllBtn();
    });
  });
  function updateAllBtn() {
    var anyFront = cards.some(function (c) { return !c.classList.contains('is-flipped'); });
    allBtn.textContent = anyFront ? 'Flip all four' : 'Back to your guesses';
  }
  allBtn.hidden = false;
  allBtn.addEventListener('click', function () {
    var toBack = cards.some(function (c) { return !c.classList.contains('is-flipped'); });
    cards.forEach(function (c, i) {
      if (c.classList.contains('is-flipped') === toBack) return;
      if (CW.reduced) showBack(c, toBack, false);
      else setTimeout(function () { showBack(c, toBack, true); }, i * 90);
    });
    allBtn.textContent = toBack ? 'Back to your guesses' : 'Flip all four';
  });

  /* ---------------- reader state ---------------- */
  var bars = { you: $('#s11-you-bar'), model: $('#s11-model-bar'), coin: $('#s11-coin-bar') };
  var model = val('a6_acc_stylelm_orig'), coin = val('a6_chance');
  if (model != null) bars.model.style.width = model + '%';
  if (coin != null) bars.coin.style.width = coin + '%';

  // exact (Clopper-Pearson) 95% interval for k hits in n, by bisection on the binomial tail
  function binomCdf(k, n, p) {
    var s = 0, c = 1;
    for (var i = 0; i <= k; i++) {
      if (i > 0) c = c * (n - i + 1) / i;
      s += c * Math.pow(p, i) * Math.pow(1 - p, n - i);
    }
    return s;
  }
  function solve(f, target) {   // f decreasing in p on [0, 1]
    var lo = 0, hi = 1;
    for (var it = 0; it < 50; it++) { var mid = (lo + hi) / 2; if (f(mid) > target) lo = mid; else hi = mid; }
    return (lo + hi) / 2;
  }
  function cp95(k, n) {
    var lower = k === 0 ? 0 : solve(function (p) { return binomCdf(k - 1, n, p); }, 0.975);
    var upper = k === n ? 1 : solve(function (p) { return binomCdf(k, n, p); }, 0.025);
    return [lower, upper];
  }
  function refresh(r) {
    var hits = 0, called = 0;
    cards.forEach(function (card) {
      var key = card.getAttribute('data-key'), dir = card.getAttribute('data-dir');
      var p = r.predictions ? r.predictions[key] : null;
      var you = card.querySelector('.s11-you__v');
      you.textContent = p ? SAID[p] || p : 'no guess yet';
      card.classList.toggle('has-guess', !!p);
      var match = card.querySelector('.s11-match');
      match.textContent = '';
      match.className = 's11-match';
      if (!p) {
        match.appendChild(document.createTextNode('You did not make a call here. The votes say: ' + VOTES_SAY[key]));
        return;
      }
      called++;
      var ok = dir.split(' ').indexOf(p) >= 0;   // several answers can count (story.md grading map)
      if (ok) hits++;
      match.classList.add(ok ? 's11-match--yes' : 's11-match--no');
      var ic = CW.svg('svg', { 'class': 'stamp', 'aria-hidden': 'true', focusable: 'false' });
      CW.svg('use', { href: ok ? '#st-check' : '#st-cross' }, ic);
      match.appendChild(ic);
      match.appendChild(document.createTextNode(ok
        ? ' Your call matches. The votes say: ' + VOTES_SAY[key]
        : ' You said it ' + SAID[p] + '. The votes say: ' + VOTES_SAY[key]));
    });
    var calls = $('#s11-calls');
    calls.textContent = '';
    if (called) {
      calls.textContent = 'Your four calls: ' + hits + ' of ' + called + ' match the verdicts' + (called < 4 ? ' (' + (4 - called) + ' skipped).' : '.');
    } else {
      calls.appendChild(document.createTextNode('Your four calls: none made yet. '));
      var q = el('a', null, 'Answer the four questions');
      q.href = '#s02';
      calls.appendChild(q);
      calls.appendChild(document.createTextNode(' and come back.'));
    }
    var g = CW.readerScore('game');
    var youV = $('#s11-you-v'), note = $('#s11-race-note');
    note.textContent = '';
    var ci = $('#s11-you-ci');
    if (g.answered) {
      var pc = 100 * g.hits / g.answered, iv = cp95(g.hits, g.answered);
      bars.you.style.width = Math.max(1, pc) + '%';
      ci.hidden = false;
      ci.style.left = (100 * iv[0]) + '%';
      ci.style.width = (100 * (iv[1] - iv[0])) + '%';
      youV.textContent = g.hits + ' of ' + g.answered + ' (' + CW.num(pc, 0, { unit: '%' }) + ')';
      youV.appendChild(el('span', 's11-lane__ci', 'likely range ' + CW.num(100 * iv[0], 0) + '–' + CW.num(100 * iv[1], 0, { unit: '%' })));
      note.appendChild(document.createTextNode(g.answered < (val('a6_game_vs_pairs') || g.answered) ? 'You have not finished the game yet. ' : ''));
      note.appendChild(document.createTextNode('A handful of pairs cannot tell you apart from the Coin; the Model was tested on thousands.'));
    } else {
      ci.hidden = true;
      bars.you.style.width = '0';
      youV.textContent = 'not played yet';
      var a = el('a', null, 'Play the game against the Model');
      a.href = '#s08';
      note.appendChild(a);
      note.appendChild(document.createTextNode(' to put yourself on the board.'));
    }
  }
  refresh(CW.reader);
  CW.onReader(refresh);
});
