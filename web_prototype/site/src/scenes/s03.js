/* s03 — mini contest on 636 (owner B2): vote blind on three captions, reveal the crowd's
 * counts, tick the mean and z with your extra vote, and place each caption on the z ladder.
 * Data: cartoon_636.json (examples[3], rating.mean/sd, rating_hist). Static HTML keeps the
 * three captions with the crowd's verdict in words. */
CW.ready(function () {
  var contest = document.getElementById('s03-contest');
  var rails = document.getElementById('s03-rails');
  var note = document.getElementById('s03-ladder-note');
  var skip = document.getElementById('s03-skip');
  var live = document.getElementById('s03-live');
  if (!contest || !rails) return;
  var slips = Array.prototype.slice.call(contest.querySelectorAll('.s03-slip'));
  var ex = null, rating = null, hist = null, nCaptions = null;
  var votes = {};          // tag -> 1|2|3
  var shown = {};          // tag -> true once the crowd's verdict is revealed
  var WORD = { 1: 'not funny', 2: 'somewhat funny', 3: 'funny' };
  var KIND = { 1: 'unfunny', 2: 'somewhat', 3: 'funny' };

  contest.classList.add('is-js');
  skip.hidden = false;
  note.textContent = 'Three rungs are taken. Vote to find out which caption stands where.';

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function stampSvg(kind) {
    var s = CW.svg('svg', { 'class': 'stamp stamp--' + kind, 'aria-hidden': 'true', focusable: 'false' });
    CW.svg('use', { href: '#st-' + kind }, s);
    return s;
  }
  function exOf(slip) { return ex ? ex[+slip.getAttribute('data-ex')] : null; }
  function exact(e) { return (e.not_funny + 2 * e.somewhat_funny + 3 * e.funny) / e.votes; }
  function after(e, v) {                        // mean and z once your vote is added
    var m0 = exact(e), m1 = (m0 * e.votes + v) / (e.votes + 1);
    return { m0: m0, m1: m1, z0: e.z, z1: e.z + (m1 - m0) / rating.sd };
  }
  function tick(node, from, to, fmt) {
    if (CW.reduced || from === to) { node.textContent = fmt(to); return; }
    var t0 = performance.now(), dur = 600;
    (function step(now) {
      var k = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      node.textContent = fmt(from + (to - from) * e);
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }
  var f3 = function (x) { return CW.num(x, 3); };
  var fz = function (x) { return CW.num(x, 2, { sign: true }); };

  /* ---------- reveal inside a slip ---------- */
  function reveal(slip) {
    var e = exOf(slip), tag = slip.getAttribute('data-tag');
    shown[tag] = true;
    slip.classList.add('is-revealed');
    if (!e) return;
    var box = slip.querySelector('.s03-reveal');
    var fresh = !box;
    if (fresh) {
      box = el('div', 's03-reveal');
      var bar = el('div', 's03-vbar');
      bar.setAttribute('role', 'img');
      bar.setAttribute('aria-label', 'The crowd: ' + e.not_funny + ' not funny, ' + e.somewhat_funny + ' somewhat funny and ' + e.funny + ' funny votes');
      [[e.not_funny, 'unfunny'], [e.somewhat_funny, 'somewhat'], [e.funny, 'funny']].forEach(function (s) {
        var seg = el('span', 's03-seg s03-seg--' + s[1]);
        seg.style.flex = s[0] + ' 0 0';
        bar.appendChild(seg);
      });
      var leg = el('p', 's03-vleg');
      leg.setAttribute('aria-hidden', 'true');
      [[e.not_funny, 'unfunny'], [e.somewhat_funny, 'somewhat'], [e.funny, 'funny']].forEach(function (s) {
        var sp = el('span');
        sp.appendChild(stampSvg(s[1]));
        sp.appendChild(document.createTextNode(CW.num(s[0])));
        leg.appendChild(sp);
      });
      leg.appendChild(el('span', 's03-of', 'of ' + CW.num(e.votes) + ' votes'));
      var tk = el('div', 's03-ticker');
      ['mean', 'z'].forEach(function (k) {
        var row = el('p', 's03-tk s03-tk--' + k);
        row.appendChild(el('span', 's03-tk__k', k === 'mean' ? 'Average' : 'z in drawing'));
        row.appendChild(el('span', 's03-tk__from'));
        row.appendChild(el('span', 's03-tk__arrow', '→'));
        row.appendChild(el('span', 's03-tk__to'));
        tk.appendChild(row);
      });
      box.appendChild(bar);
      box.appendChild(leg);
      box.appendChild(tk);
      slip.insertBefore(box, slip.querySelector('.s03-crowd'));
      if (!CW.reduced && bar.animate) {
        bar.animate([{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0 0 0)' }],
          { duration: 450, easing: 'cubic-bezier(.3,.7,.2,1)' });
      }
    }
    var v = votes[tag];
    var mean = box.querySelector('.s03-tk--mean'), zr = box.querySelector('.s03-tk--z');
    var a = v ? after(e, v) : null;
    var m0 = exact(e);
    mean.querySelector('.s03-tk__from').textContent = f3(m0);
    zr.querySelector('.s03-tk__from').textContent = fz(e.z);
    box.classList.toggle('has-vote', !!v);
    if (a) {
      var mt = mean.querySelector('.s03-tk__to'), zt = zr.querySelector('.s03-tk__to');
      var prevM = mt.textContent ? parseFloat(mt.textContent) : m0;
      tick(mt, isFinite(prevM) ? prevM : m0, a.m1, f3);
      tick(zt, e.z, a.z1, fz);
    }
  }

  /* ---------- the ladder ---------- */
  var ZMIN = -3.6, ZMAX = 4.8;
  function renderLadder(drawTag) {
    if (!ex) return;
    rails.textContent = '';
    var H = 420, pad = 16;
    var y = function (z) { return pad + (ZMAX - z) / (ZMAX - ZMIN) * (H - 2 * pad); };
    rails.style.height = H + 'px';
    var sd = rating.sd, mu = rating.mean;

    // all captions, as a sideways histogram behind the tick labels
    var dist = el('div', 's03-dist');
    dist.setAttribute('aria-hidden', 'true');
    var maxC = Math.max.apply(null, hist.counts);
    hist.counts.forEach(function (c, i) {
      if (!c) return;
      var z0 = (hist.edges[i] - mu) / sd, z1 = (hist.edges[i + 1] - mu) / sd;
      var b = el('span', 's03-dist__bar');
      b.style.top = y(z1) + 'px';
      b.style.height = Math.max(1, y(z0) - y(z1) - 1) + 'px';
      b.style.width = (c / maxC * 100) + '%';
      dist.appendChild(b);
    });
    var dl = el('span', 's03-dist__lab', 'grey bars: all ' + CW.num(nCaptions) + ' captions');
    dl.style.top = y(-3.45) + 'px';
    rails.appendChild(dist);

    // ticks
    for (var z = -3; z <= 4; z++) {
      var t = el('span', 's03-tickl' + (z === 0 ? ' is-zero' : ''), z === 0 ? '0' : CW.num(z, 0, { sign: true }));
      t.style.top = y(z) + 'px';
      t.setAttribute('aria-hidden', 'true');
      rails.appendChild(t);
    }
    var avg = el('span', 's03-avg', 'average');
    avg.style.top = y(0) + 'px';
    avg.setAttribute('aria-hidden', 'true');
    rails.appendChild(avg);
    rails.appendChild(dl);

    // the ladder itself (two rails, rungs every half SD)
    var svg = CW.svg('svg', { 'class': 's03-ladsvg', width: 30, height: H, viewBox: '0 0 30 ' + H, 'aria-hidden': 'true', focusable: 'false' });
    CW.svg('line', { x1: 4, x2: 4, y1: pad - 6, y2: H - pad + 6 }, svg);
    CW.svg('line', { x1: 26, x2: 26, y1: pad - 6, y2: H - pad + 6 }, svg);
    for (var r = Math.ceil(ZMIN * 2) / 2; r <= ZMAX; r += 0.5) {
      CW.svg('line', { 'class': r % 1 === 0 ? 'is-major' : null, x1: 4, x2: 26, y1: y(r), y2: y(r) }, svg);
    }
    rails.appendChild(svg);

    // the three captions
    var list = el('ul', 's03-marks');
    slips.forEach(function (slip) {
      var tag = slip.getAttribute('data-tag');
      var e = exOf(slip), v = votes[tag];
      if (!shown[tag]) {                       // a taken rung, caption not yet revealed
        var gh = el('li', 's03-mark is-ghost');
        gh.style.top = y(e.z) + 'px';
        var gd = el('span', 's03-mark__dot'); gd.setAttribute('aria-hidden', 'true'); gh.appendChild(gd);
        var gl = el('div', 's03-mark__lab'); gl.setAttribute('aria-hidden', 'true');
        gl.appendChild(el('p', 's03-mark__head', '? one of your three'));
        gh.appendChild(gl);
        list.appendChild(gh);
        return;
      }
      var li = el('li', 's03-mark');
      li.style.top = y(e.z) + 'px';
      var dot = el('span', 's03-mark__dot');
      dot.setAttribute('aria-hidden', 'true');
      li.appendChild(dot);
      var lab = el('div', 's03-mark__lab');
      var head = el('p', 's03-mark__head');
      head.appendChild(el('span', 's03-mark__tag', tag));
      head.appendChild(el('span', 's03-mark__z', fz(e.z)));
      if (v) {
        var you = el('span', 's03-mark__you');
        you.appendChild(stampSvg(KIND[v]));
        you.appendChild(document.createTextNode('you: ' + WORD[v]));
        head.appendChild(you);
      }
      lab.appendChild(head);
      lab.appendChild(el('p', 's03-mark__cap', e.caption));
      li.appendChild(lab);
      var sr = el('span', 'sr-only', 'Caption ' + tag + ', z ' + fz(e.z) + (v ? ', your vote ' + WORD[v] : ''));
      li.appendChild(sr);
      list.appendChild(li);
      if (tag === drawTag && !CW.reduced && li.animate) {
        li.animate([{ opacity: 0, transform: 'translate(-10px,-50%)' }, { opacity: 1, transform: 'translate(0,-50%)' }],
          { duration: 360, easing: 'cubic-bezier(.3,.7,.2,1)' });
      }
    });
    rails.appendChild(list);
    renderNote();
  }

  function renderNote() {
    var tags = slips.map(function (s) { return s.getAttribute('data-tag'); });
    var nShown = tags.filter(function (t) { return shown[t]; }).length;
    var voted = tags.filter(function (t) { return votes[t]; });
    if (!nShown) { note.textContent = 'Three rungs are taken. Vote to find out which caption stands where.'; return; }
    var parts = [];
    var biggest = 0;
    slips.forEach(function (s) { var e = exOf(s); biggest = Math.max(biggest, 1 / (e.votes + 1) * Math.abs(3 - exact(e))); });
    if (voted.length) {
      parts.push('One more vote moves a caption’s average by at most ' + CW.num(biggest, 3) +
        ', a speck next to the ' + CW.num(ex[0].mean - ex[2].mean, 2) + ' between the top and bottom captions here.');
    }
    if (voted.length === tags.length) {
      var z = {}; slips.forEach(function (s) { z[s.getAttribute('data-tag')] = exOf(s).z; });
      var vs = voted.map(function (t) { return votes[t]; });
      if (Math.max.apply(null, vs) === Math.min.apply(null, vs)) {
        parts.push('You gave all three the same vote; the crowd spread them from ' + fz(Math.min(z.A, z.B, z.C)) + ' to ' + fz(Math.max(z.A, z.B, z.C)) + '.');
      } else {
        var agree = 0, clash = null, pairs = 0;
        for (var i = 0; i < tags.length; i++) for (var j = i + 1; j < tags.length; j++) {
          var a = tags[i], b = tags[j];
          if (votes[a] === votes[b]) continue;
          pairs++;
          if ((votes[a] - votes[b]) * (z[a] - z[b]) > 0) agree++;
          else clash = votes[a] > votes[b] ? [a, b] : [b, a];
        }
        parts.push(agree === pairs
          ? 'Your ranking matches the crowd’s order.'
          : 'You rated ' + clash[0] + ' above ' + clash[1] + '; the crowd did the opposite.');
      }
    } else if (nShown < tags.length) {
      parts.push('Vote on the others to place them too.');
    }
    note.textContent = parts.join(' ');
  }

  /* ---------- events ---------- */
  slips.forEach(function (slip) {
    var tag = slip.getAttribute('data-tag');
    Array.prototype.forEach.call(slip.querySelectorAll('.s03-vote'), function (b) {
      b.addEventListener('click', function () {
        var v = +b.getAttribute('data-v');
        votes[tag] = v;
        Array.prototype.forEach.call(slip.querySelectorAll('.s03-vote'), function (o) {
          o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
        });
        slip.classList.add('is-voted');
        if (!CW.reduced && b.animate) {
          b.animate([{ transform: 'scale(1.12) rotate(-4deg)' }, { transform: 'scale(1) rotate(0)' }], { duration: 180, easing: 'cubic-bezier(.3,.7,.2,1)' });
        }
        reveal(slip);
        var e = exOf(slip);
        if (e) {
          var a = after(e, v);
          CW.announce(live, 'Your ‘' + WORD[v] + '’ moved the mean of caption ' + tag + ' from ' + f3(a.m0) + ' to ' + f3(a.m1) +
            '. The crowd: ' + e.not_funny + ' not funny, ' + e.somewhat_funny + ' somewhat funny, ' + e.funny + ' funny.');
        } else {
          CW.announce(live, slip.querySelector('.s03-crowd').textContent);
        }
        renderLadder(tag);
      });
    });
  });
  skip.addEventListener('click', function () {
    slips.forEach(reveal);
    renderLadder(null);
    skip.hidden = true;
    CW.announce(live, 'All three captions are on the ladder.');
  });

  CW.data('cartoon_636').then(function (c) {
    ex = c.examples; rating = c.rating; hist = c.rating_hist; nCaptions = c.n_captions;
    slips.forEach(function (s) { if (s.classList.contains('is-revealed')) reveal(s); });
    renderLadder(null);
  }).catch(function () {
    // keep the static verdicts: show them all and restore the static ladder sentence
    contest.classList.remove('is-js');
    skip.hidden = true;
    note.textContent = 'The crowd’s verdicts are written under each caption.';
  });
});
