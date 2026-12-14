/* s07 — Polish the wording (owner: B4).
 * Families lab (group by idea → guess the top wording → reveal), contrast cards,
 * "!" mini-duel (wording_pairs), coefficient dot plot with cohort toggle (wording_coefs),
 * R² sliver. Static HTML carries the finding; everything here is enhancement. */
CW.ready(function () {
  'use strict';
  var root = document.getElementById('s07');
  if (!root) return;
  var $ = function (sel) { return root.querySelector(sel); };
  var $$ = function (sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); };
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function seRating(c, votes, mean) {
    // standard error of a caption's mean rating from its vote counts (1/2/3)
    var n = votes, v = 0;
    v += c['1_not_funny'] * Math.pow(1 - mean, 2);
    v += c['2_somewhat'] * Math.pow(2 - mean, 2);
    v += c['3_funny'] * Math.pow(3 - mean, 2);
    return Math.sqrt(v / Math.max(1, n - 1) / n);
  }
  function rng(seed) { // mulberry32: deterministic "loose" layout
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function flip(els, mutate, dur) {
    var first = els.map(function (e) { return e.getBoundingClientRect(); });
    var rot = els.map(function (e) { return getComputedStyle(e).transform; });
    mutate();
    if (CW.reduced || !els.length || !els[0].animate) return;
    els.forEach(function (e, i) {
      var last = e.getBoundingClientRect();
      var dx = first[i].left - last.left, dy = first[i].top - last.top;
      if (Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
      var from = 'translate(' + dx + 'px,' + dy + 'px)' + (rot[i] && rot[i] !== 'none' ? ' ' + rot[i] : '');
      e.animate([{ transform: from }, { transform: getComputedStyle(e).transform === 'none' ? 'none' : getComputedStyle(e).transform }],
        { duration: dur || 480, easing: 'cubic-bezier(.3,.7,.2,1)' });
    });
  }
  var NUMSCALE = ' on the 1-to-3 scale';

  /* =========================================================== guess first */
  var guessOut = $('#s07-guess-out');
  var guessed = {};          // feature -> true when the reader picked it and revealed
  var coefState = { cohort: 'original', redraw: null };
  $$('.s07-opt').forEach(function (b) {
    b.addEventListener('click', function () {
      b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
    });
  });

  /* =========================================================== families lab */
  var lab = { fams: null, i: 0, state: 'static', pick: null };
  var chipsUl = $('#s07-chips'), folder = $('#s07-folder'), prompt = $('#s07-prompt');
  var btnGroup = $('#s07-group'), btnShow = $('#s07-show'), labOut = $('#s07-lab-out');
  var labImg = $('#s07-lab-img'), labCap = $('#s07-lab-cap'), labFig = $('#s07-lab-fig');

  function famMembers(f) {
    return f.members.map(function (m) {
      return { text: m.caption, mean: m.mean_rating, votes: m.votes, se: seRating(m.counts, m.votes, m.mean_rating) };
    });
  }

  function buildChips() {
    var f = lab.fams[lab.i];
    var mem = famMembers(f);
    var r = rng(17 + lab.i * 31);
    // loose order: shuffled deterministically, so the best one is not always first
    var order = mem.map(function (m, k) { return k; }).sort(function (a, b) { return Math.sin(a * 7.3 + lab.i) - Math.sin(b * 7.3 + lab.i); });
    chipsUl.textContent = '';
    order.forEach(function (k) {
      var m = mem[k];
      var li = el('li', 'caption-slip s07-chip');
      li.style.setProperty('--rot', ((r() * 2 - 1) * 4.5).toFixed(2) + 'deg');
      li.style.setProperty('--dx', ((r() * 2 - 1) * 8).toFixed(1) + 'px');
      li.style.setProperty('--dy', ((r() * 2 - 1) * 6).toFixed(1) + 'px');
      li._m = m;
      var b = el('button', 's07-chip__btn');
      b.type = 'button';
      b.setAttribute('aria-disabled', 'true');
      b.appendChild(el('span', 's07-chip__txt', m.text));
      var badge = el('span', 's07-chip__badge');
      b.appendChild(badge);
      li.appendChild(b);
      var meter = el('div', 's07-meter');
      meter.hidden = true;
      li.appendChild(meter);
      b.addEventListener('click', function () { onPick(li); });
      chipsUl.appendChild(li);
    });
    // drawing
    if (f.image) {
      labImg.hidden = false;
      if (labImg.getAttribute('src') !== f.image) labImg.setAttribute('src', f.image);
      if (f.alt) labImg.setAttribute('alt', f.alt);
      labFig.classList.remove('is-blank');
    } else {
      labImg.hidden = true;
      labFig.classList.add('is-blank');
    }
    labCap.textContent = (/uneven/i.test(f.cohort) ? 'Uneven-exposure contest' : 'Even-exposure contest');
    folder.classList.remove('is-grouped', 'is-revealed');
    chipsUl.classList.add('is-loose');
    lab.state = 'loose'; lab.pick = null;
    prompt.textContent = 'Entries sent for one drawing, loose on the desk. Do they tell one joke?';
    labOut.textContent = '';
    btnGroup.hidden = false; btnShow.hidden = false;
    btnGroup.textContent = 'Group by idea';
  }

  function doGroup() {
    if (lab.state !== 'loose') return;
    var lis = $$('#s07-chips > li');
    flip(lis, function () {
      chipsUl.classList.remove('is-loose');
      folder.classList.add('is-grouped');
    }, 520);
    lis.forEach(function (li) { li.querySelector('.s07-chip__btn').removeAttribute('aria-disabled'); });
    lab.state = 'grouped';
    var f = lab.fams[lab.i];
    prompt.textContent = 'One family: "' + f.title + '". Which wording did the crowd rate highest? Tap one.';
    btnGroup.hidden = true;
    CW.announce(labOut, 'Grouped into one provisional family. Now pick the wording you think the crowd rated highest.');
    var firstBtn = lis[0] && lis[0].querySelector('.s07-chip__btn');
    if (firstBtn) firstBtn.focus({ preventScroll: true });
  }

  function onPick(li) {
    if (lab.state === 'loose') { doGroup(); return; }
    if (lab.state !== 'grouped') return;
    lab.pick = li;
    reveal();
  }

  function reveal() {
    if (lab.state === 'loose') {
      chipsUl.classList.remove('is-loose');
      folder.classList.add('is-grouped');
    }
    var lis = $$('#s07-chips > li');
    var mems = lis.map(function (li) { return li._m; });
    var lo = Infinity, hi = -Infinity;
    mems.forEach(function (m) { lo = Math.min(lo, m.mean - 2 * m.se); hi = Math.max(hi, m.mean + 2 * m.se); });
    lo = Math.floor((lo - 0.02) * 20) / 20; hi = Math.ceil((hi + 0.02) * 20) / 20;
    var X = function (v) { return ((v - lo) / (hi - lo) * 100).toFixed(2) + '%'; };
    var best = mems.reduce(function (a, b) { return b.mean > a.mean ? b : a; });
    lis.forEach(function (li) {
      var m = li._m, meter = li.querySelector('.s07-meter');
      meter.textContent = '';
      var track = el('div', 's07-meter__track');
      var wh = el('span', 's07-meter__wh');
      wh.style.left = X(m.mean - 2 * m.se); wh.style.right = 'calc(100% - ' + X(m.mean + 2 * m.se) + ')';
      var dot = el('span', 's07-meter__dot');
      dot.style.left = X(m.mean);
      track.appendChild(wh); track.appendChild(dot);
      meter.appendChild(track);
      meter.appendChild(el('span', 's07-meter__num', CW.num(m.mean, 2)));
      meter.appendChild(el('span', 's07-meter__votes', CW.num(m.votes, 0) + ' votes'));
      meter.hidden = false;
      var b = li.querySelector('.s07-chip__btn');
      b.setAttribute('aria-disabled', 'true');
      li.classList.toggle('is-top', m === best);
      li.classList.toggle('is-pick', li === lab.pick);
      var badge = li.querySelector('.s07-chip__badge');
      badge.textContent = (m === best ? 'crowd’s top' : '') + (li === lab.pick ? (m === best ? ', your pick' : 'your pick') : '');
    });
    // re-sort by rating, best first (FLIP)
    var sorted = lis.slice().sort(function (a, b) { return b._m.mean - a._m.mean; });
    flip(lis, function () { sorted.forEach(function (li) { chipsUl.appendChild(li); }); }, 520);
    folder.classList.add('is-revealed');
    folder.style.setProperty('--lo', lo); folder.style.setProperty('--hi', hi);
    var axis = folder.querySelector('.s07-meter-axis') || el('p', 's07-meter-axis');
    axis.textContent = 'Rating zoomed in: ' + CW.num(lo, 2) + ' to ' + CW.num(hi, 2) + NUMSCALE + '. Dot: mean; line: about ±2 standard errors of vote noise.';
    folder.appendChild(axis);
    lab.state = 'revealed';
    btnGroup.hidden = false; btnGroup.textContent = 'Scatter again';
    btnShow.hidden = true;
    var worst = mems.reduce(function (a, b) { return b.mean < a.mean ? b : a; });
    var noise = mems.reduce(function (s, m) { return s + 2 * m.se; }, 0) / mems.length;
    var f = lab.fams[lab.i];
    var msg = (lab.pick ? (lab.pick._m === best ? 'You found the crowd’s top wording. ' : 'Not this time. ') : '') +
      'Top and bottom wording are ' + CW.num(best.mean - worst.mean, 2) + ' points apart' + NUMSCALE +
      ', while one caption’s vote noise alone is about ±' + CW.num(noise, 2) + '.';
    if (/uneven/i.test(f.cohort)) msg += ' Uneven exposure: the better-rated versions also got more votes (' +
      CW.num(best.votes, 0) + ' vs ' + CW.num(worst.votes, 0) + '), so the counts are not comparable.';
    prompt.textContent = 'One family: "' + f.title + '", ranked by the crowd.';
    CW.announce(labOut, msg);
  }

  btnGroup.addEventListener('click', function () {
    if (lab.state === 'revealed') { buildChips(); btnGroup.focus({ preventScroll: true }); return; }
    doGroup();
  });
  btnShow.addEventListener('click', function () { lab.pick = null; reveal(); });
  $$('.s07-tab').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!lab.fams) return;
      $$('.s07-tab').forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
      lab.i = +b.getAttribute('data-fam');
      buildChips();
    });
  });

  function slip(parent, text, meta, cls) {
    var d = el('div', 'caption-slip s07-mslip' + (cls ? ' ' + cls : ''));
    d.appendChild(el('span', 'quote', '"' + text + '"'));
    d.appendChild(el('small', 'meta', meta));
    parent.appendChild(d);
    return d;
  }

  CW.data('families_examples').then(function (d) {
    var fams = d.families.filter(function (f) { return f.human_label === 'same_punchline'; });
    lab.fams = fams;
    buildChips();
    // false friend
    var ff = d.families.filter(function (f) { return f.human_label !== 'same_punchline'; })[0];
    var ffBox = $('#s07-ff');
    if (ff && ffBox) {
      ffBox.textContent = '';
      ff.members.forEach(function (m) {
        slip(ffBox, m.caption, 'rating ' + CW.num(m.mean_rating, 2) + ', ' + CW.num(m.votes, 0) + ' votes');
      });
    }
    // the Reaper's nearest twins
    var rp = d.extras && d.extras.drawing_636_neighbour_pairs;
    var rpBox = $('#s07-reaper');
    if (rp && rpBox) {
      var pair = rp.pairs.slice().sort(function (a, b) { return b.similarity - a.similarity; })[0];
      rpBox.textContent = '';
      pair.captions.forEach(function (c) {
        slip(rpBox, c.caption, 'rating ' + CW.num(c.mean_rating, 2) + ', ' + CW.num(c.votes, 0) + ' votes');
      });
      rpBox.appendChild(el('p', 'note s07-mini__sim', 'Meaning similarity ' + CW.num(pair.similarity, 2) + ' of 1.'));
    }
    // bad cop vote counts
    var cop = d.extras && d.extras.identical_text_noise && d.extras.identical_text_noise.family;
    if (cop) {
      cop.members.forEach(function (m) {
        if (m.caption_id === '613:413') $('#s07-cop-hi').textContent = CW.num(m.votes, 0) + ' votes';
        if (m.caption_id === '613:6362') $('#s07-cop-lo').textContent = CW.num(m.votes, 0) + ' votes';
      });
    }
  }).catch(function () { /* static chips stay */ });

  /* =========================================================== coefficient plot */
  var plot = $('#s07-coef-plot');
  var coef = null;
  var KEY = { surprisal: 'a5_beta_surprisal_orig', exclamation: 'a5_beta_exclamation_orig' };
  // keep the ids visible to build.py's fact scanner
  var KEY_FACTS = { surprisal: CW.fact('a5_beta_surprisal_orig'), exclamation: CW.fact('a5_beta_exclamation_orig') };

  function drawCoef() {
    if (!coef) return;
    var W = Math.round(plot.clientWidth);
    if (W < 10) return;
    var stacked = W < 560;
    var feats = coef.sort_order_original;
    var rows = {};
    coef.main.forEach(function (r) { rows[r.cohort + ':' + r.feature] = r; });
    var dom = [-0.06, 0.06];
    var padL = stacked ? 22 : 200, padR = stacked ? 22 : 70, top = 26;
    var rowH = stacked ? 48 : 28;
    var H = top + feats.length * rowH + 8;
    var x = function (v) { return padL + (v - dom[0]) / (dom[1] - dom[0]) * (W - padL - padR); };
    plot.textContent = '';
    var svg = CW.svg('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true', focusable: 'false' }, plot);
    // guessed-row highlight + gridlines + ticks
    feats.forEach(function (f, i) {
      if (guessed[f]) CW.svg('rect', { x: 0, y: top + i * rowH, width: W, height: rowH, class: 's07-hl' }, svg);
    });
    var step = stacked ? 0.04 : 0.02;
    for (var t = dom[0] + (stacked ? 0.02 : 0); t <= dom[1] + 1e-9; t += step) {
      var tx = x(t);
      CW.svg('line', { x1: tx, x2: tx, y1: top - 6, y2: H - 4, class: Math.abs(t) < 1e-9 ? 's07-zero' : 'gridline' }, svg);
      CW.svg('text', { x: tx, y: 13, 'text-anchor': 'middle', text: Math.abs(t) < 1e-9 ? '0' : CW.num(t, 2, { sign: true }) }, svg);
    }
    var co = coefState.cohort;
    feats.forEach(function (f, i) {
      var r = rows[co + ':' + f];
      if (!r) return;
      var yMid = top + i * rowH + (stacked ? 33 : rowH / 2);
      var lab = CW.svg('text', {
        x: stacked ? padL : padL - 12, y: stacked ? top + i * rowH + 15 : yMid + 4.5,
        'text-anchor': stacked ? 'start' : 'end', class: 's07-flab' + (KEY[f] ? ' is-key' : '')
      }, svg);
      lab.textContent = r.label.replace(/\s*·\s*(.+)$/, ' ($1)');
      var g = CW.svg('g', { class: 's07-pt' + (r.holm_significant ? ' is-sig' : '') }, svg);
      CW.svg('line', { x1: x(r.ci_low), x2: x(r.ci_high), y1: yMid, y2: yMid, class: 's07-wh' }, g);
      CW.svg('circle', { cx: x(r.estimate), cy: yMid, r: 5.5 }, g);
      if (r.holm_significant) {
        var txt = (co === 'original' && KEY[f]) ? KEY_FACTS[f].display : CW.num(r.estimate, 3, { sign: true }) + ' SD';
        if (stacked) CW.svg('text', { x: W - padR, y: top + i * rowH + 15, 'text-anchor': 'end', class: 's07-vlab', text: txt }, svg);
        else CW.svg('text', { x: x(r.ci_high) + 8, y: yMid + 4.5, class: 's07-vlab', text: txt }, svg);
      }
    });
    // twin table
    var tb = root.querySelector('#s07-coef-table tbody');
    tb.textContent = '';
    feats.forEach(function (f) {
      var r = rows[co + ':' + f];
      if (!r) return;
      var tr = el('tr');
      tr.appendChild(el('th', null, r.label.replace(/\s*·\s*(.+)$/, ' ($1)'))).setAttribute('scope', 'row');
      tr.appendChild(el('td', 'num', CW.num(r.estimate, 3, { sign: true })));
      tr.appendChild(el('td', 'num', CW.num(r.ci_low, 3, { sign: true }) + ' to ' + CW.num(r.ci_high, 3, { sign: true })));
      tr.appendChild(el('td', null, r.holm_significant ? 'clear' : 'not clear'));
      tb.appendChild(tr);
    });
    var nSig = feats.filter(function (f) { var r = rows[co + ':' + f]; return r && r.holm_significant; }).length;
    plot.setAttribute('aria-label', 'Dot and whisker plot of ' + feats.length + ' wording coefficients, ' +
      (co === 'original' ? 'even-exposure' : 'uneven-exposure') + ' contests. ' + nSig + ' are clear after the Holm correction. ' +
      'Caption surprise and exclamation marks sit below zero; every coefficient is within a few hundredths of an SD. Table below.');
  }
  coefState.redraw = drawCoef;

  function setCohort(c) {
    coefState.cohort = c;
    $$('.s07-coh').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-coh') === c ? 'true' : 'false'); });
    $$('.s07-r2__row').forEach(function (r) { r.classList.toggle('is-active', r.getAttribute('data-coh') === c); });
    drawCoef();
  }
  $$('.s07-coh').forEach(function (b) {
    b.addEventListener('click', function () { setCohort(b.getAttribute('data-coh')); });
  });

  CW.data('wording_coefs').then(function (d) {
    coef = d;
    // R² slivers
    $$('.s07-r2__row').forEach(function (row) {
      var c = d.cohorts[row.getAttribute('data-coh')];
      if (!c) return;
      var fill = row.querySelector('.s07-r2__fill');
      fill.style.width = 'max(3px, ' + (c.r2_within * 100).toFixed(3) + '%)';
    });
    setCohort('original');
    if ('ResizeObserver' in window) {
      var lastW = 0;
      new ResizeObserver(function () {
        var w = Math.round(plot.clientWidth);
        if (w !== lastW) { lastW = w; drawCoef(); }
      }).observe(plot);
    } else {
      window.addEventListener('resize', drawCoef);
    }
  }).catch(function () { /* static note stays */ });

  /* guess reveal (needs the coefficients) */
  $('#s07-reveal').addEventListener('click', function () {
    var picks = $$('.s07-opt').filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; })
      .map(function (b) { return b.getAttribute('data-feat'); });
    var right = { exclamation: true, surprisal: true, mean_word_len: false };
    var hits = 0;
    ['exclamation', 'mean_word_len', 'surprisal'].forEach(function (f) { if ((picks.indexOf(f) >= 0) === right[f]) hits++; });
    guessed = {};
    picks.forEach(function (f) { guessed[f] = true; });
    var wl = null;
    if (coef) coef.main.forEach(function (r) { if (r.cohort === 'original' && r.feature === 'mean_word_len') wl = r; });
    var msg = 'You matched the data on ' + hits + ' of 3. ' +
      'Exclamation marks: lower (' + KEY_FACTS.exclamation.display + '). ' +
      'Unusual phrasing: lower (' + KEY_FACTS.surprisal.display + '). ' +
      'Long words: not clearly' + (wl ? ' (' + CW.num(wl.estimate, 3, { sign: true }) + ' SD, if anything higher)' : '') + '. ' +
      'All three are tiny; your picks are highlighted in the plot below.';
    CW.announce(guessOut, msg);
    $$('.s07-opt').forEach(function (b) {
      var f = b.getAttribute('data-feat');
      b.classList.toggle('is-right', right[f]);
      b.classList.toggle('is-wrong', !right[f]);
    });
    drawCoef();
  });

  /* =========================================================== "!" mini-duel */
  var bang = { pairs: null, i: 0, played: [], score: 0, all: false };
  var opts = $('#s07-bang-opts'), res = $('#s07-bang-res'), next = $('#s07-bang-next'), roundEl = $('#s07-bang-round');
  var stripBox = $('#s07-strip');

  function drawStrip() {
    if (!bang.pairs) return;
    var W = Math.round(stripBox.clientWidth);
    if (W < 10) return;
    var H = 104, pad = 14, dom = [-2.5, 2.5], B = 68;
    var x = function (v) { return pad + (v - dom[0]) / (dom[1] - dom[0]) * (W - 2 * pad); };
    stripBox.textContent = '';
    var svg = CW.svg('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true', focusable: 'false' }, stripBox);
    CW.svg('text', { x: x(0), y: 13, 'text-anchor': 'middle', class: 's07-band-lab', text: 'within the noise (under 2 SE)' }, svg);
    CW.svg('rect', { x: x(-2), y: 20, width: x(2) - x(-2), height: B - 20, class: 's07-band' }, svg);
    CW.svg('line', { x1: x(0), x2: x(0), y1: 20, y2: B, class: 's07-zero' }, svg);
    CW.svg('line', { x1: pad, x2: W - pad, y1: B, y2: B, class: 'baseline' }, svg);
    [-2, -1, 0, 1, 2].forEach(function (t) {
      CW.svg('line', { x1: x(t), x2: x(t), y1: B, y2: B + 4, class: 'baseline' }, svg);
      CW.svg('text', { x: x(t), y: B + 18, 'text-anchor': 'middle', text: t === 0 ? '0' : CW.num(t, 0, { sign: true }) }, svg);
    });
    CW.svg('text', { x: pad, y: B + 34, 'text-anchor': 'start', text: '← with ’!’ higher' }, svg);
    CW.svg('text', { x: W - pad, y: B + 34, 'text-anchor': 'end', text: 'without ’!’ higher →' }, svg);
    var shown = bang.all ? bang.pairs.map(function (p, k) { return k; }) : bang.played;
    shown.forEach(function (k, j) {
      var p = bang.pairs[k];
      CW.svg('circle', { cx: x(Math.max(dom[0], Math.min(dom[1], p.gap_in_se))), cy: 56 - (k % 3) * 11, r: 6,
        class: 's07-sdot' + (k === bang.i && !bang.all ? ' is-now' : '') }, svg);
    });
  }

  function loadBang() {
    var p = bang.pairs[bang.i];
    var withLeft = bang.i % 2 === 0;
    opts.textContent = '';
    res.textContent = '';
    next.hidden = true;
    roundEl.textContent = 'Pair ' + (bang.i + 1) + ' of ' + bang.pairs.length + (bang.played.length ? ', you: ' + bang.score + '/' + bang.played.length : '');
    [withLeft ? 'with_exclamation' : 'without_exclamation', withLeft ? 'without_exclamation' : 'with_exclamation'].forEach(function (key) {
      var b = el('button', 'caption-slip s07-bopt');
      b.type = 'button';
      b.setAttribute('data-k', key);
      b.appendChild(el('span', 'quote', '"' + p[key].caption + '"'));
      b.addEventListener('click', function () { answerBang(key); });
      opts.appendChild(b);
    });
  }

  function answerBang(key) {
    var p = bang.pairs[bang.i];
    if (bang.played.indexOf(bang.i) >= 0) return;
    var winKey = p.with_exclamation.mean_rating > p.without_exclamation.mean_rating ? 'with_exclamation' : 'without_exclamation';
    var ok = key === winKey;
    if (ok) bang.score++;
    bang.played.push(bang.i);
    var lo = Infinity, hi = -Infinity;
    ['with_exclamation', 'without_exclamation'].forEach(function (k) {
      lo = Math.min(lo, p[k].mean_rating - 2 * p[k].se); hi = Math.max(hi, p[k].mean_rating + 2 * p[k].se);
    });
    lo -= 0.02; hi += 0.02;
    $$('#s07-bang-opts .s07-bopt').forEach(function (b) {
      var k = b.getAttribute('data-k'), c = p[k];
      b.setAttribute('aria-disabled', 'true');
      b.classList.toggle('is-win', k === winKey);
      b.classList.toggle('is-pick', k === key);
      var m = el('span', 's07-meter s07-meter--b');
      var tr = el('span', 's07-meter__track');
      var wh = el('span', 's07-meter__wh');
      wh.style.left = ((c.mean_rating - 2 * c.se - lo) / (hi - lo) * 100).toFixed(2) + '%';
      wh.style.right = (100 - (c.mean_rating + 2 * c.se - lo) / (hi - lo) * 100).toFixed(2) + '%';
      var dot = el('span', 's07-meter__dot');
      dot.style.left = ((c.mean_rating - lo) / (hi - lo) * 100).toFixed(2) + '%';
      tr.appendChild(wh); tr.appendChild(dot); m.appendChild(tr);
      m.appendChild(el('span', 's07-meter__num', CW.num(c.mean_rating, 2)));
      m.appendChild(el('span', 's07-meter__votes', CW.num(c.votes, 0) + ' votes'));
      b.appendChild(m);
    });
    var gap = Math.abs(p.gap_without_minus_with);
    var stamp = el('span', 's07-stamp', 'within the noise');
    res.appendChild(stamp);
    if (!CW.reduced && stamp.animate) stamp.animate([{ transform: 'scale(1.18) rotate(-6deg)', opacity: 0 }, { transform: 'scale(1) rotate(-2deg)', opacity: 1 }], { duration: 180, easing: 'ease-out' });
    var msg = (ok ? 'Right. ' : 'Not this one. ') + 'The crowd rated the version ' + (winKey === 'with_exclamation' ? 'with' : 'without') +
      ' ’!’ higher, by ' + CW.num(gap, 2) + ' points: ' + CW.num(Math.abs(p.gap_in_se), 2) + ' standard errors, ' +
      (Math.abs(p.gap_in_se) < 2 ? 'inside the noise.' : 'a clearer gap.');
    res.appendChild(el('p', 's07-bang__msg', msg));
    CW.announce(msg);
    roundEl.textContent = 'Pair ' + (bang.i + 1) + ' of ' + bang.pairs.length + ', you: ' + bang.score + '/' + bang.played.length;
    if (bang.played.length < bang.pairs.length) { next.hidden = false; }
    else summaryBang();
    drawStrip();
  }

  function summaryBang() {
    var s = bang.wp.summary;
    var t = el('p', 's07-bang__msg s07-bang__sum');
    t.appendChild(document.createTextNode('All pairs: the version without ’!’ is higher in '));
    t.appendChild(CW.factEl('a5_excl_pairs_without_higher'));
    t.appendChild(document.createTextNode(' of '));
    t.appendChild(CW.factEl('a5_excl_pairs_n'));
    t.appendChild(document.createTextNode('; the largest gap is ' + CW.num(s.max_abs_gap_in_se, 2) + ' standard errors. Coin-flip territory, pair by pair.'));
    res.appendChild(t);
    next.hidden = true;
    $('#s07-bang-all').hidden = true;
  }

  next.addEventListener('click', function () {
    // next unplayed pair
    for (var k = 1; k <= bang.pairs.length; k++) {
      var j = (bang.i + k) % bang.pairs.length;
      if (bang.played.indexOf(j) < 0) { bang.i = j; break; }
    }
    loadBang();
    var first = opts.querySelector('button');
    if (first) first.focus({ preventScroll: true });
  });
  $('#s07-bang-all').addEventListener('click', function () {
    if (!bang.pairs) return;
    bang.all = true;
    drawStrip();
    if (!res.querySelector('.s07-bang__sum')) summaryBang();
  });

  CW.data('wording_pairs').then(function (d) {
    bang.wp = d;
    bang.pairs = d.all_pairs;
    loadBang();
    drawStrip();
    if ('ResizeObserver' in window) {
      var lw = 0;
      new ResizeObserver(function () {
        var w = Math.round(stripBox.clientWidth);
        if (w !== lw) { lw = w; drawStrip(); }
      }).observe(stripBox);
    }
  }).catch(function () {
    roundEl.textContent = '';
  });
});
