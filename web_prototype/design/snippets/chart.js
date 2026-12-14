/* chart.js - responsive SVG bar chart drawn at container.clientWidth, redrawn by a
 * ResizeObserver. No library (a 10-line linear scale + "nice" ticks). If the page
 * loads d3 anyway, d3.scaleLinear().nice().ticks() can replace scaleLinear/niceTicks.
 *
 * Usage:
 *   const c = BarChart.mount(document.querySelector('#chart'), data, {
 *     title: 'Share of pools where ...', desc: 'One bar per ...',
 *     format: v => v.toFixed(0) + '%', highlight: 2 });
 *   c.update(newData, { highlight: 0, animate: true });  // e.g. from a scrolly step
 *   c.destroy();
 * data: [{ label: 'text', value: number }]
 *
 * Colours come from CSS custom properties (see snippets.css), so light/dark themes
 * via [data-theme] need no JS. Text uses currentColor.
 */
(function (global) {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var uid = 0;

  function el(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) if (attrs[k] != null) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }

  function scaleLinear(d0, d1, r0, r1) {
    return function (v) { return d1 === d0 ? r0 : r0 + (v - d0) / (d1 - d0) * (r1 - r0); };
  }

  // Ticks at 1, 2 or 5 x 10^k, about `count` of them, from 0 to >= max.
  function niceTicks(max, count) {
    if (!(max > 0)) return [0, 1];
    var raw = max / count, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    var step = [1, 2, 5, 10].map(function (m) { return m * mag; })
      .filter(function (s) { return s >= raw; })[0];
    var out = [];
    for (var v = 0; v < max + step * 0.999; v += step) out.push(+v.toPrecision(12));
    return out;
  }

  function reducedMotion() {
    return global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function mount(container, data, opts) {
    opts = opts || {};
    var fmt = opts.format || function (v) { return String(v); };
    var id = 'bc' + (++uid), lastWidth = -1, raf = 0;
    var state = { data: data, highlight: opts.highlight == null ? -1 : opts.highlight };

    // Screen-reader table: the SVG is a picture; the numbers live in a real table.
    var table = document.createElement('table');
    table.className = 'sr-only';
    container.appendChild(table);

    function renderTable() {
      table.innerHTML = '';
      var cap = table.createCaption(); cap.textContent = opts.title || '';
      state.data.forEach(function (d) {
        var tr = table.insertRow();
        var th = document.createElement('th'); th.scope = 'row'; th.textContent = d.label;
        tr.appendChild(th);
        tr.insertCell().textContent = fmt(d.value);
      });
    }

    function draw(animate) {
      var width = Math.floor(container.clientWidth);
      if (width <= 0) return;
      lastWidth = width;
      var narrow = width < 480;                      // 360 px phones: labels above bars
      var bar = 18, gap = narrow ? 30 : 12, top = 8, bottom = 24;
      var labelW = narrow ? 0 : Math.min(220, Math.round(width * 0.35));
      var valueW = 48;                               // room for the value label
      var rowH = bar + gap;
      var height = top + state.data.length * rowH + bottom;
      var max = opts.max != null ? opts.max
        : Math.max.apply(null, state.data.map(function (d) { return d.value; }));
      var ticks = niceTicks(max, narrow ? 3 : 5);
      var x = scaleLinear(0, ticks[ticks.length - 1], labelW, width - valueW);

      var old = container.querySelector('svg');
      var svg = el('svg', {
        width: width, height: height, viewBox: '0 0 ' + width + ' ' + height,
        role: 'img', 'aria-labelledby': id + 't ' + id + 'd', class: 'chart'
      });
      el('title', { id: id + 't' }, svg).textContent = opts.title || '';
      el('desc', { id: id + 'd' }, svg).textContent = opts.desc || '';

      var grid = el('g', { class: 'chart__grid', 'aria-hidden': 'true' }, svg);
      ticks.forEach(function (t) {
        var gx = Math.round(x(t)) + 0.5;
        el('line', { x1: gx, x2: gx, y1: top, y2: height - bottom }, grid);
        el('text', { x: gx, y: height - 6, 'text-anchor': 'middle' }, grid).textContent = fmt(t);
      });

      var rows = el('g', { 'aria-hidden': 'true' }, svg);
      state.data.forEach(function (d, i) {
        var y = top + i * rowH + (narrow ? gap - 4 : gap / 2);
        var g = el('g', { class: 'chart__row' + (i === state.highlight ? ' is-highlight' : '') }, rows);
        var w = Math.max(0, x(d.value) - x(0));
        var r = el('rect', { x: x(0), y: y, width: w, height: bar, rx: 2, class: 'chart__bar' }, g);
        el('text', narrow
          ? { x: 0, y: y - 6, class: 'chart__label' }
          : { x: labelW - 8, y: y + bar / 2, dy: '0.35em', 'text-anchor': 'end', class: 'chart__label' },
          g).textContent = d.label;
        el('text', { x: x(0) + w + 6, y: y + bar / 2, dy: '0.35em', class: 'chart__value' }, g)
          .textContent = fmt(d.value);
        if (animate && !reducedMotion() && r.animate) {
          r.animate([{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }],
            { duration: 700, delay: i * 60, easing: 'cubic-bezier(.2,.7,.2,1)', fill: 'backwards' });
        }
      });

      if (old) container.replaceChild(svg, old); else container.insertBefore(svg, table);
    }

    // ResizeObserver: redraw only when the width really changed (height changes are
    // our own doing and must not loop). rAF coalesces bursts during a drag-resize.
    var ro = new ResizeObserver(function () {
      if (Math.floor(container.clientWidth) === lastWidth) return;
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(function () { draw(false); });
    });
    ro.observe(container);
    renderTable();
    draw(opts.animate !== false);

    return {
      update: function (newData, o) {
        o = o || {};
        if (newData) state.data = newData;
        if (o.highlight != null) state.highlight = o.highlight;
        renderTable();
        draw(!!o.animate);
      },
      destroy: function () { ro.disconnect(); cancelAnimationFrame(raf); container.innerHTML = ''; }
    };
  }

  global.BarChart = { mount: mount, niceTicks: niceTicks, scaleLinear: scaleLinear };
})(typeof window !== 'undefined' ? window : this);
