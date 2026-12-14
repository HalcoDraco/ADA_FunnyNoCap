/* s02 — four prediction cards (owner B2). Native radios in fieldsets (W3 M7) work without JS;
 * this script stores each answer in CW.reader.predictions and stamps it onto its card. */
CW.ready(function () {
  var root = document.getElementById('s02-cards');
  var status = document.getElementById('s02-status');
  if (!root) return;
  var cards = Array.prototype.slice.call(root.querySelectorAll('.s02-card'));
  var WORD = { helps: 'higher', none: 'no difference', hurts: 'lower' };
  var DOODLE = {
    helps: 'M5 17 L12 6 L19 17 M12 6 L12 21',
    none: 'M4 9.5 L20 9.2 M4 15.2 L20 14.8',
    hurts: 'M5 7 L12 18 L19 7 M12 18 L12 3'
  };

  function inkDraw(svg) {
    if (CW.reduced) return;
    Array.prototype.forEach.call(svg.querySelectorAll('path'), function (p) {
      if (!p.getTotalLength || !p.animate) return;
      var len = Math.ceil(p.getTotalLength()) + 1;
      p.style.strokeDasharray = len + ' ' + len;
      var a = p.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }],
        { duration: 700, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'backwards' });
      a.onfinish = function () { p.style.strokeDasharray = ''; };
    });
  }
  function stampIn(node) {
    if (CW.reduced || !node.animate) return;
    node.animate([{ transform: 'scale(1.18) rotate(-6deg)', opacity: 0 }, { transform: 'scale(1) rotate(-2deg)', opacity: 1 }],
      { duration: 180, easing: 'cubic-bezier(.3,.7,.2,1)' });
  }

  function paint(card, val, animate) {
    var said = card.querySelector('.s02-said');
    said.textContent = '';
    card.classList.toggle('is-answered', !!val);
    if (!val) return;
    var s = CW.svg('svg', { viewBox: '0 0 24 24', 'class': 's02-saidmark', 'aria-hidden': 'true', focusable: 'false' });
    CW.svg('path', { d: DOODLE[val] }, s);
    said.appendChild(s);
    said.appendChild(document.createTextNode('You said: ' + WORD[val]));
    if (animate) { stampIn(said); }
  }

  function count() {
    var p = CW.reader.predictions, n = 0;
    for (var k in p) if (p[k]) n++;
    return n;
  }
  function renderStatus(announce) {
    var n = count(), total = cards.length;
    var txt = n === total
      ? 'All ' + total + ' calls are in. We check them against the votes in the verdicts.'
      : n + ' of ' + total + ' answered. We check them against the votes in the verdicts.';
    status.textContent = '';
    status.appendChild(document.createTextNode(txt.replace(/the verdicts\.$/, '')));
    var a = document.createElement('a'); a.href = '#s11'; a.textContent = 'the verdicts';
    status.appendChild(a);
    status.appendChild(document.createTextNode('.'));
    status.classList.toggle('is-done', n === total);
  }

  cards.forEach(function (card) {
    var key = card.getAttribute('data-key');
    var prev = CW.reader.predictions[key];
    if (prev) {
      var r = card.querySelector('input[value="' + prev + '"]');
      if (r) r.checked = true;
      paint(card, prev, false);
    }
    card.addEventListener('change', function (e) {
      var t = e.target;
      if (!t || t.type !== 'radio') return;
      CW.updateReader(function (rd) { rd.predictions[key] = t.value; });
      paint(card, t.value, true);
      renderStatus(true);
    });
  });
  if (count()) renderStatus(false);

  // the four spot doodles ink themselves in the first time the cards scroll into view
  CW.onVisible(root, function () {
    Array.prototype.forEach.call(root.querySelectorAll('.s02-doodle'), function (svg, i) {
      if (CW.reduced) return;
      Array.prototype.forEach.call(svg.querySelectorAll('path'), function (p, k) {
        if (!p.getTotalLength || !p.animate) return;
        var len = Math.ceil(p.getTotalLength()) + 1;
        p.style.strokeDasharray = len + ' ' + len;
        var a = p.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }],
          { duration: 700, delay: i * 160 + k * 120, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'backwards' });
        a.onfinish = function () { p.style.strokeDasharray = ''; };
      });
    });
  }, { margin: 0.1 });
});
