/* scrolly.js - sticky-graphic scrollytelling with IntersectionObserver. No library.
 *
 * Markup (see demo.html):
 *   <section class="scrolly">
 *     <figure class="scrolly__graphic"> ...sticky chart... </figure>
 *     <div class="scrolly__steps">
 *       <div class="step" data-step="0">...</div>  (one per state of the graphic)
 *     </div>
 *   </section>
 *
 * Usage:
 *   const s = Scrolly.create({ steps: '#scene5 .step', offset: 0.5,
 *     onStep: ({ index, element, direction }) => chart.update(STATES[index]) });
 *   s.destroy();
 * Options: steps, offset (0.5), onStep, onProgress (optional, adds a scroll listener),
 *          root (default document; pass null only to reproduce the iframe problem).
 *
 * Why root: document?  An artifact page runs inside an iframe. For a cross-origin
 * iframe, an observer with the implicit root (null) measures against the TOP window
 * and the spec says rootMargin is then IGNORED, so the "trigger line" trick breaks.
 * root: document makes the iframe's own viewport the root, and rootMargin applies.
 * Browsers without Document-root support throw; we then fall back to a rAF-throttled
 * scroll listener. The callback only schedules a check; the active step is decided by
 * geometry (pick()), so extra or early callbacks are harmless.
 * Tested (headless Chrome 158, cross-origin iframe): root document -> correct step;
 * root null -> step 1 missed when its top crossed the line with no edge crossing.
 */
(function (global) {
  'use strict';

  function create(opts) {
    var steps = Array.prototype.slice.call(
      typeof opts.steps === 'string' ? document.querySelectorAll(opts.steps) : opts.steps);
    var offset = opts.offset == null ? 0.5 : opts.offset; // trigger line, 0 = top, 1 = bottom
    var onStep = opts.onStep || function () {};
    var onProgress = opts.onProgress || null;
    var current = -1, io = null, ticking = false, usingScroll = false;

    // Last step whose top edge is above the trigger line; before the first step -> 0.
    function pick() {
      var line = window.innerHeight * offset, best = 0;
      for (var k = 0; k < steps.length; k++) {
        if (steps[k].getBoundingClientRect().top <= line) best = k; else break;
      }
      return best;
    }

    function activate(i) {
      if (i === current || !steps[i]) return;
      var direction = i > current ? 'down' : 'up';
      for (var k = 0; k < steps.length; k++) steps[k].classList.toggle('is-active', k === i);
      current = i;
      onStep({ index: i, element: steps[i], direction: direction });
    }

    function progress() {
      if (!onProgress || current < 0) return;
      var r = steps[current].getBoundingClientRect(), line = window.innerHeight * offset;
      var p = (line - r.top) / Math.max(1, r.height);
      onProgress({ index: current, progress: Math.min(1, Math.max(0, p)) });
    }

    function update() { ticking = false; activate(pick()); progress(); }
    function schedule() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }

    var margin = (-offset * 100) + '% 0px ' + (-(1 - offset) * 100) + '% 0px';
    try {
      io = new IntersectionObserver(schedule, {
        root: opts.root === undefined ? document : opts.root, rootMargin: margin, threshold: 0 });
    } catch (e) {
      io = null; // old browser: no Document root
    }
    if (io) steps.forEach(function (s) { io.observe(s); });
    // Scroll listener: always when there is no observer; also when progress is wanted.
    usingScroll = !io || !!onProgress;
    if (usingScroll) window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    update(); // initial state, no scroll needed

    return {
      get index() { return current; },
      refresh: schedule,
      destroy: function () {
        if (io) io.disconnect();
        if (usingScroll) window.removeEventListener('scroll', schedule);
        window.removeEventListener('resize', schedule);
      }
    };
  }

  global.Scrolly = { create: create };
})(typeof window !== 'undefined' ? window : this);
