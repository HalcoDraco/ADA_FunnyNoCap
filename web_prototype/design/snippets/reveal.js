/* reveal.js - reveal animation + aria-live announcement (e.g. the "Which caption did
 * the crowd prefer?" game).
 *
 *   Reveal.announce('text')           polite screen-reader announcement
 *   Reveal.show(el) -> Promise        un-hide el and fade/slide it in (instant under
 *                                     prefers-reduced-motion)
 *   Reveal.choiceGame(root, rounds, {onAnswer})  two-button A/B round with reveal
 *
 * Rules that make announcements reliable:
 *  - ONE live region, present in the DOM from page load (created on script run),
 *    empty at first. Regions created at the moment of the message are often not read.
 *  - Clear, then set the text on a later tick, so the same sentence twice is re-read.
 *  - Do not move focus on reveal. Answer buttons get aria-disabled (not `disabled`,
 *    which would drop keyboard focus to <body>); "Next" follows them in tab order.
 */
(function (global) {
  'use strict';
  var live = null, timer = 0;

  function region() {
    if (live) return live;
    live = document.createElement('div');
    live.className = 'sr-only';
    live.setAttribute('aria-live', 'polite');
    live.setAttribute('aria-atomic', 'true');
    document.body.appendChild(live);
    return live;
  }

  function announce(msg) {
    var r = region();
    r.textContent = '';
    clearTimeout(timer);
    timer = setTimeout(function () { r.textContent = msg; }, 60);
  }

  function reducedMotion() {
    return global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function show(el) {
    el.hidden = false;
    if (reducedMotion()) { el.classList.add('is-revealed'); return Promise.resolve(); }
    void el.offsetWidth;                                // commit the hidden-state styles
    el.classList.add('is-revealed');
    return new Promise(function (done) {
      var t = setTimeout(done, 800);                    // safety net if no transitionend
      el.addEventListener('transitionend', function h(e) {
        if (e.target !== el) return;
        el.removeEventListener('transitionend', h); clearTimeout(t); done();
      });
    });
  }

  function hide(el) { el.classList.remove('is-revealed'); el.hidden = true; }

  /* rounds: [{ a: 'caption text', b: 'caption text', winner: 'a'|'b', detail: 'why' }]
   * Markup expected inside root (see demo.html):
   *   [data-a] [data-b] buttons, [data-result] (hidden), [data-next] button (hidden),
   *   [data-score]. */
  function choiceGame(root, rounds, opts) {
    opts = opts || {};
    var q = function (s) { return root.querySelector(s); };
    var btnA = q('[data-a]'), btnB = q('[data-b]'), result = q('[data-result]');
    var next = q('[data-next]'), score = q('[data-score]');
    var i = 0, right = 0;
    region();

    function load() {
      var r = rounds[i];
      btnA.textContent = r.a; btnB.textContent = r.b;
      [btnA, btnB].forEach(function (b) {
        b.removeAttribute('aria-disabled'); b.removeAttribute('aria-pressed');
        b.classList.remove('is-winner');
      });
      hide(result); next.hidden = true;
    }

    function answer(pick) {
      if (btnA.getAttribute('aria-disabled') === 'true') return;   // already answered
      var r = rounds[i], ok = pick === r.winner;
      if (ok) right++;
      (pick === 'a' ? btnA : btnB).setAttribute('aria-pressed', 'true');
      (r.winner === 'a' ? btnA : btnB).classList.add('is-winner');
      btnA.setAttribute('aria-disabled', 'true'); btnB.setAttribute('aria-disabled', 'true');
      var msg = (ok ? 'Right. ' : 'Not this time. ') + 'The crowd preferred caption ' +
        r.winner.toUpperCase() + '. ' + (r.detail || '') +
        ' Score: ' + right + ' of ' + (i + 1) + '.';
      result.textContent = msg;
      score.textContent = right + ' / ' + (i + 1);
      show(result);
      announce(msg);
      if (i + 1 < rounds.length) next.hidden = false;
      if (opts.onAnswer) opts.onAnswer({ round: i, pick: pick, correct: ok, right: right });
    }

    btnA.addEventListener('click', function () { answer('a'); });
    btnB.addEventListener('click', function () { answer('b'); });
    next.addEventListener('click', function () { i++; load(); btnA.focus(); });
    load();
    return { get score() { return { right: right, played: i + (result.hidden ? 0 : 1) }; } };
  }

  if (document.body) region();
  else document.addEventListener('DOMContentLoaded', region);

  global.Reveal = { announce: announce, show: show, hide: hide, choiceGame: choiceGame };
})(typeof window !== 'undefined' ? window : this);
