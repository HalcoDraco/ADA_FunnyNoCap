/* ink.js - "draw-on" ink strokes with stroke-dasharray / stroke-dashoffset (Web
 * Animations API), with a prefers-reduced-motion fallback (strokes appear at once).
 *
 *   Ink.prepare(svgOrGroup)            hide strokes until drawn (data-ink="pending")
 *   Ink.drawOn(svgOrGroup, {duration, stagger, delay}) -> Promise (resolves when drawn)
 *   Ink.onView(svgOrGroup, opts)        draw once when 40% visible
 *   Ink.circle(svg, cx, cy, diameter, {seed}) hand-drawn circle: rough.js if loaded,
 *                                       else a slightly wobbly path (no library)
 *
 * Works on <path>, <line>, <polyline>, <polygon>, <circle>, <ellipse>, <rect>, and on
 * rough.js output (a <g> with one <path> holding two passes of the outline, so the
 * draw-on traces it like a pen going round twice). Pass a fixed `seed` so a redraw
 * gives the same wobble.
 * CSS (snippets.css): [data-ink="pending"] { visibility: hidden } except under
 * reduced motion. No JS -> attribute never set -> strokes simply visible.
 */
(function (global) {
  'use strict';
  var SHAPES = 'path,line,polyline,polygon,circle,ellipse,rect';

  function reducedMotion() {
    return global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function strokes(target) {
    if (target.matches && target.matches(SHAPES)) return [target];
    return Array.prototype.slice.call(target.querySelectorAll(SHAPES));
  }

  function prepare(target) { target.setAttribute('data-ink', 'pending'); return target; }

  function drawOn(target, opts) {
    opts = opts || {};
    var duration = opts.duration || 900, stagger = opts.stagger == null ? 120 : opts.stagger;
    var delay = opts.delay || 0;
    var list = strokes(target);
    target.setAttribute('data-ink', 'drawn');          // make visible before animating
    if (reducedMotion() || !list.length || !list[0].animate) return Promise.resolve();

    var anims = list.map(function (s, i) {
      var len = s.getTotalLength ? s.getTotalLength() : 0;
      if (!(len > 0)) return null;
      len = Math.ceil(len) + 1;                          // +1 hides the round-cap dot
      s.style.strokeDasharray = len + ' ' + len;
      var a = s.animate(
        [{ strokeDashoffset: len }, { strokeDashoffset: 0 }],
        { duration: duration, delay: delay + i * stagger, easing: 'cubic-bezier(.45,.05,.3,1)', fill: 'backwards' });
      return a.finished.then(function () { s.style.strokeDasharray = ''; }); // clean: resize-safe
    }).filter(Boolean);
    return Promise.all(anims).then(function () {});
  }

  function onView(target, opts) {
    prepare(target);
    if (!('IntersectionObserver' in global)) return drawOn(target, opts);
    var io = new IntersectionObserver(function (entries) {
      if (entries.some(function (e) { return e.isIntersecting; })) { io.disconnect(); drawOn(target, opts); }
    }, { threshold: 0.4 });
    io.observe(target);
    return io;
  }

  // Deterministic PRNG so a redraw (resize) gives the same wobble.
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  function circle(svg, cx, cy, d, o) {
    o = o || {};
    var seed = o.seed || 1;
    if (global.rough) {                                  // rough.js path
      var g = global.rough.svg(svg).ellipse(cx, cy, d, d * (o.squash || 0.9), {
        stroke: 'currentColor', strokeWidth: o.strokeWidth || 2, roughness: o.roughness || 1.6,
        bowing: 1.2, seed: seed
      });
      g.setAttribute('class', 'ink');
      svg.appendChild(g);
      return g;
    }
    // Fallback: a loop that overshoots its start, radius jittered by a seeded PRNG.
    var rnd = mulberry32(seed), r = d / 2, pts = [], n = 28, turn = 1.12;
    for (var i = 0; i <= n; i++) {
      var t = -0.6 + (i / n) * Math.PI * 2 * turn;
      var rr = r * (1 + (rnd() - 0.5) * 0.06);
      pts.push((cx + rr * Math.cos(t)).toFixed(1) + ',' + (cy + rr * 0.9 * Math.sin(t)).toFixed(1));
    }
    var p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', 'M' + pts.join('L'));
    p.setAttribute('class', 'ink');
    svg.appendChild(p);
    return p;
  }

  global.Ink = { prepare: prepare, drawOn: drawOn, onView: onView, circle: circle, reducedMotion: reducedMotion };
})(typeof window !== 'undefined' ? window : this);
