/* 蘅桐智算 — interactions. Each block is guarded so the same file serves every page. */
(function () {
  'use strict';

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };

  /* ── Reveal on view ── */
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add('in');
      if (e.target.hasAttribute('data-scramble')) scramble(e.target);
      io.unobserve(e.target);
    });
  }, { threshold: 0.2 });
  $$('.mask, [data-reveal], [data-scramble]').forEach(function (el) { io.observe(el); });

  /* ── Text scramble for mono labels ── */
  function scramble(el) {
    if (reduce) return;
    var final = el.textContent;
    var glyphs = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/—';
    var start = performance.now();
    var dur = 900;
    (function tick(now) {
      var p = clamp((now - start) / dur, 0, 1);
      var settled = Math.floor(p * final.length);
      var out = '';
      for (var i = 0; i < final.length; i++) {
        var c = final[i];
        out += (i < settled || c === ' ' || c.charCodeAt(0) > 255) ? c : glyphs[(Math.random() * glyphs.length) | 0];
      }
      el.textContent = out;
      if (p < 1) requestAnimationFrame(tick); else el.textContent = final;
    })(start);
  }

  /* ── Nav: hide on scroll down, show on scroll up ── */
  var nav = $('#nav');
  var lastY = window.scrollY;

  /* ── 01 Hero: 点阵算力场 ── */
  (function () {
    var cv = $('#field');
    if (!cv) return;
    var ctx = cv.getContext('2d');
    var hero = cv.parentElement;
    var readout = $('#readout-xy');
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = 0, H = 0, pts = [], gap = 30;
    var mouse = { x: -9999, y: -9999 };
    var visible = true;

    function build() {
      W = hero.clientWidth; H = hero.clientHeight;
      cv.width = W * dpr; cv.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      gap = W < 700 ? 24 : 30;
      pts = [];
      for (var y = gap / 2; y < H; y += gap) {
        for (var x = gap / 2; x < W; x += gap) pts.push({ ox: x, oy: y, x: x, y: y, vx: 0, vy: 0 });
      }
    }

    function frame(t) {
      if (visible) {
        ctx.clearRect(0, 0, W, H);
        var R = 170;
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i];
          var dx = p.x - mouse.x, dy = p.y - mouse.y;
          var d = Math.sqrt(dx * dx + dy * dy);
          if (d < R) {
            var f = (1 - d / R) * 2.2;
            p.vx += (dx / (d || 1)) * f;
            p.vy += (dy / (d || 1)) * f;
          }
          p.vx += (p.ox - p.x) * 0.06; p.vy += (p.oy - p.y) * 0.06;
          p.vx *= 0.82; p.vy *= 0.82;
          p.x += p.vx; p.y += p.vy;

          // Ambient diagonal wave so the field breathes without a pointer.
          var wave = Math.sin((p.ox + p.oy) * 0.006 - t * 0.0007);
          var a = 0.2 + Math.max(0, wave) * 0.3;
          var near = d < R ? 1 - d / R : 0;
          a += near * 0.75;
          // Fade toward the bottom-left where the headline sits.
          a *= 0.45 + 0.55 * (p.ox / W) * (1 - (p.oy / H) * 0.55) + near * 0.5;
          var s = 1.1 + near * 1.7;
          ctx.fillStyle = d < 62 ? 'rgba(229,70,45,' + clamp(a + 0.3, 0, 1) + ')' : 'rgba(237,234,227,' + clamp(a, 0, 1) + ')';
          ctx.fillRect(p.x - s / 2, p.y - s / 2, s, s);
        }
      }
      if (!reduce) requestAnimationFrame(frame);
    }

    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top;
      if (readout) {
        var pad = function (n) { return ('0000' + Math.round(n)).slice(-4); };
        readout.textContent = 'X ' + pad(mouse.x) + ' · Y ' + pad(mouse.y);
      }
    });
    hero.addEventListener('pointerleave', function () { mouse.x = mouse.y = -9999; });
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }).observe(hero);
    window.addEventListener('resize', build);
    build();
    requestAnimationFrame(frame);
  })();

  /* ── 02 Manifesto: split into characters, light up with scroll ── */
  var mText = $('#manifesto-text');
  var mChars = [];
  if (mText) {
    var raw = mText.textContent;
    var keys = (mText.getAttribute('data-keys') || '').split(',').filter(Boolean);
    var keyIdx = {};
    keys.forEach(function (k) {
      var at = raw.indexOf(k);
      if (at > -1) for (var j = 0; j < k.length; j++) keyIdx[at + j] = true;
    });
    mText.setAttribute('aria-label', raw);
    mText.textContent = '';
    for (var i = 0; i < raw.length; i++) {
      var s = document.createElement('span');
      s.className = 'ch' + (keyIdx[i] ? ' key' : '');
      s.setAttribute('aria-hidden', 'true');
      s.textContent = raw[i];
      mText.appendChild(s);
      mChars.push(s);
    }
  }

  /* ── 03 Process: sticky numeral flips with the active step ── */
  var steps = $$('.step');
  var strip = $('#digit-strip');
  var bar = $('#process-bar');
  var activeStep = -1;
  function setStep(i) {
    if (i === activeStep) return;
    activeStep = i;
    steps.forEach(function (s, k) { s.classList.toggle('active', k === i); });
    if (strip) strip.style.transform = 'translateY(' + (-i) + 'em)';
    if (bar) bar.style.transform = 'scaleX(' + ((i + 1) / steps.length) + ')';
  }

  /* ── 04 Scenarios / next link: direction-aware fill ── */
  $$('.scn, .next').forEach(function (row) {
    var fill = $('.fill', row);
    function side(e) {
      var r = row.getBoundingClientRect();
      return (e.clientY - r.top) < r.height / 2 ? 'top' : 'bottom';
    }
    row.addEventListener('mouseenter', function (e) {
      fill.style.transition = 'none';
      fill.style.transformOrigin = side(e);
      void fill.offsetWidth;
      fill.style.transition = '';
      row.classList.add('hover');
    });
    row.addEventListener('mouseleave', function (e) {
      fill.style.transformOrigin = side(e);
      row.classList.remove('hover');
    });
    row.addEventListener('focus', function () { row.classList.add('hover'); });
    row.addEventListener('blur', function () { row.classList.remove('hover'); });
  });

  /* ── 05 Stack: select a layer from the list or the plates; pointer tilts the model ── */
  (function () {
    var stage = $('#stage');
    if (!stage) return;
    var model = $('#stack3d');
    var items = $$('.stack-item');
    var plates = $$('.plate');
    var auto = null, current = 0;
    function select(n) {
      current = n;
      items.forEach(function (el) { el.classList.toggle('active', +el.dataset.layer === n); });
      plates.forEach(function (el) { el.classList.toggle('active', +el.dataset.layer === n); });
    }
    function stopAuto() { clearInterval(auto); auto = null; }
    items.concat(plates).forEach(function (el) {
      var go = function () { stopAuto(); select(+el.dataset.layer); };
      el.addEventListener('mouseenter', go);
      el.addEventListener('click', go);
      el.addEventListener('focus', go);
    });
    stage.addEventListener('pointermove', function (e) {
      var r = stage.getBoundingClientRect();
      var nx = (e.clientX - r.left) / r.width - 0.5;
      var ny = (e.clientY - r.top) / r.height - 0.5;
      model.style.setProperty('--tx', (nx * 22) + 'deg');
      model.style.setProperty('--ty', (ny * -14) + 'deg');
    });
    stage.addEventListener('pointerleave', function () {
      model.style.setProperty('--tx', '0deg');
      model.style.setProperty('--ty', '0deg');
    });
    // Walk through the layers on its own until the visitor takes over.
    if (!reduce) {
      new IntersectionObserver(function (es) {
        if (es[0].isIntersecting && !auto) auto = setInterval(function () { select((current + 1) % plates.length); }, 2400);
        else if (!es[0].isIntersecting) stopAuto();
      }, { threshold: 0.4 }).observe(stage);
    }
  })();

  /* ── 06 Standards: vertical scroll drives a horizontal rail ── */
  var railSection = $('#standards');
  var rail = $('#rail');
  var railCount = $('#rail-count');
  var railMax = 0;
  var desktop = function () { return window.innerWidth > 860; };
  function sizeRail() {
    if (!rail) return;
    if (!desktop()) { railSection.style.height = ''; rail.style.transform = ''; railMax = 0; return; }
    railMax = Math.max(0, rail.scrollWidth - window.innerWidth);
    railSection.style.height = (window.innerHeight + railMax) + 'px';
  }

  /* ── 07 Contact: brief builder + magnetic button ── */
  (function () {
    var out = $('#brief-sentence');
    if (!out) return;
    var pick = { scene: [], need: [] };
    var plain = '';
    function render() {
      var s = pick.scene, n = pick.need;
      if (!s.length && !n.length) { plain = ''; out.textContent = '在左侧选择场景与服务，这里会生成一句需求。'; return; }
      var html = '', text = '';
      if (s.length) { html += '我们关注<em>' + s.join('、') + '</em>场景'; text += '我们关注' + s.join('、') + '场景'; }
      if (n.length) {
        html += (s.length ? '，' : '我们') + '希望了解<em>' + n.join('、') + '</em>';
        text += (s.length ? '，' : '我们') + '希望了解' + n.join('、');
      }
      plain = text + '。';
      out.innerHTML = html + '。';
    }
    $$('.chips').forEach(function (group) {
      var key = group.dataset.group;
      $$('.chip', group).forEach(function (chip) {
        chip.addEventListener('click', function () {
          var on = chip.getAttribute('aria-pressed') !== 'true';
          chip.setAttribute('aria-pressed', on);
          var label = chip.textContent;
          if (on) pick[key].push(label); else pick[key] = pick[key].filter(function (x) { return x !== label; });
          render();
        });
      });
    });
    var btn = $('#copy-brief');
    var label = $('span', btn);
    btn.addEventListener('click', function () {
      if (!plain) { label.textContent = '先选一项'; setTimeout(function () { label.textContent = '复制需求'; }, 1400); return; }
      var done = function () { label.textContent = '已复制'; setTimeout(function () { label.textContent = '复制需求'; }, 1600); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(plain).then(done, done);
      else done();
    });
    if (fine && !reduce) {
      var zone = btn.parentElement;
      zone.addEventListener('pointermove', function (e) {
        var r = btn.getBoundingClientRect();
        var dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
        var d = Math.sqrt(dx * dx + dy * dy);
        if (d < 190) {
          btn.style.transform = 'translate(' + dx * 0.32 + 'px,' + dy * 0.32 + 'px)';
          label.style.transform = 'translate(' + dx * 0.12 + 'px,' + dy * 0.12 + 'px)';
        } else { btn.style.transform = ''; label.style.transform = ''; }
      });
      zone.addEventListener('pointerleave', function () { btn.style.transform = ''; label.style.transform = ''; });
    }
  })();

  /* ── Scenario pages: use-case tabs + ghost numeral parallax ── */
  (function () {
    var tabs = $$('[data-tab]');
    if (!tabs.length) return;
    var flows = $$('.flow');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var n = tab.dataset.tab;
        tabs.forEach(function (t) { t.setAttribute('aria-pressed', t === tab); });
        flows.forEach(function (f) { f.hidden = f.dataset.flow !== n; });
      });
    });
  })();
  var ghost = $('.ghost');

  /* ── One scroll loop for everything scroll-linked ── */
  var ticking = false;
  function onScroll() {
    var y = window.scrollY, vh = window.innerHeight;

    if (nav) {
      if (y > lastY + 4 && y > 120) nav.classList.add('hide');
      else if (y < lastY - 4) nav.classList.remove('hide');
      lastY = y;
    }

    if (mText && !reduce) {
      var r = mText.getBoundingClientRect();
      var p = clamp((vh * 0.82 - r.top) / (r.height + vh * 0.3), 0, 1);
      var lit = Math.round(p * mChars.length);
      for (var i = 0; i < mChars.length; i++) mChars[i].classList.toggle('on', i < lit);
    }

    if (steps.length) {
      var best = 0, bestD = Infinity;
      steps.forEach(function (s, k) {
        var b = s.getBoundingClientRect();
        var d = Math.abs(b.top + b.height / 2 - vh * 0.52);
        if (d < bestD) { bestD = d; best = k; }
      });
      setStep(best);
    }

    if (rail && railMax > 0) {
      var top = railSection.getBoundingClientRect().top;
      var rp = clamp(-top / railMax, 0, 1);
      rail.style.transform = 'translate3d(' + (-rp * railMax) + 'px,0,0)';
      var n = rail.children.length;
      if (railCount) railCount.textContent = ('0' + (Math.min(n, Math.floor(rp * n) + 1))).slice(-2) + ' / ' + ('0' + n).slice(-2);
    }

    if (ghost && !reduce) ghost.style.transform = 'translate3d(0,' + (y * 0.22) + 'px,0)';

    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  window.addEventListener('resize', function () { sizeRail(); onScroll(); });
  window.addEventListener('load', function () { sizeRail(); onScroll(); });
  sizeRail();
  onScroll();
})();
