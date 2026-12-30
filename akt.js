/* Сторінка документа: переглядач сканів і робота з текстом. Розмітку робить akt_storinka.py. */
(function () {
  'use strict';
  var M = document.getElementById('ak'); if (!M) return;
  var D = JSON.parse(document.getElementById('ak-d').textContent), S = D.scans, doc = document.documentElement;
  var $ = function (id) { return document.getElementById('ak-' + id); };
  var $$ = function (q, r) { return Array.prototype.slice.call((r || document).querySelectorAll(q)); };
  var calm = matchMedia('(prefers-reduced-motion: reduce)');
  var LS = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  var el = function (t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; };
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var toast = el('div', 'ak-toast'), tt; toast.setAttribute('role', 'status'); document.body.appendChild(toast);
  function say(t) { toast.textContent = t; toast.classList.add('on'); clearTimeout(tt); tt = setTimeout(function () { toast.classList.remove('on'); }, 2200); }
  function copy(t, ok) {
    var old = function () { var a = el('textarea'); a.value = t; a.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(a); a.select(); var r = false; try { r = document.execCommand('copy'); } catch (e) {} a.remove(); say(r ? ok : 'Не вдалося скопіювати'); };
    if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(t).then(function () { say(ok); }, old); else old();
  }
  var URL0 = (document.querySelector('link[rel=canonical]') || {}).href || location.href.split('#')[0];
  var hdr = function () { var h = document.querySelector('.header'); return h && getComputedStyle(h).position === 'sticky' ? h.offsetHeight : 0; };
  function go(e, block) { e.scrollIntoView({ block: block || 'start', behavior: calm.matches ? 'instant' : 'smooth' }); }
  function setHash(h) { try { history.replaceState(null, '', h); } catch (e) {} }

  /* ── випадні панелі ── */
  var pops = [];
  function pop(btn, box, open) {
    if (!btn || !box) return;
    box.setAttribute('data-pop', '');
    var set = function (v) { box.hidden = !v; btn.setAttribute('aria-expanded', String(v)); if (v && open) open(); };
    pops.push({ b: btn, x: box, set: set });
    btn.addEventListener('click', function () { var v = box.hidden; closePops(); set(v); });
  }
  function closePops() { var n = 0; pops.forEach(function (p) { if (!p.x.hidden) { p.set(false); n++; } }); return n; }
  document.addEventListener('pointerdown', function (e) { pops.forEach(function (p) { if (!p.x.hidden && !p.x.contains(e.target) && !p.b.contains(e.target)) p.set(false); }); });

  /* ── режими ── */
  var modes = $$('.ak-modes button'), langs = $$('.ak-lang button');
  function anchor() { var t = hdr() + $('bar').offsetHeight + 4, r = $$('.ak-row'); for (var i = 0; i < r.length; i++) { var c = $$('.uk,.or', r[i]).filter(function (x) { return x.getClientRects().length || x.children.length && x.children[0].getClientRects().length; }); for (var j = 0; j < c.length; j++) { var k = $$('p,h3', c[j]); for (var q = 0; q < k.length; q++) { var b = k[q].getBoundingClientRect(); if (b.height && b.bottom > t) return { r: r[i], y: b.top, i: i }; } } } return null; }
  function setMode(m, lang, tmp) {
    var a = $('bar').getBoundingClientRect().top <= hdr() + 1 && window.scrollY > 200 ? anchor() : null;
    M.dataset.mode = m; M.dataset.scan = m === 'scan' ? 1 : 0;
    if (lang) LS.set('ak-lang', lang);
    M.dataset.show = m === 'scan' ? (lang || (LS.get('ak-lang') === 'or' ? 'or' : 'uk')) : m;
    if (!tmp) LS.set(S.length ? 'ak-mode' : 'ak-mode0', m);
    modes.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.m === m)); });
    langs.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.l === M.dataset.show)); });
    if (a) { var n = $$('p,h3', a.r).filter(function (x) { return x.getClientRects().length; })[0]; if (n) window.scrollBy({ top: n.getBoundingClientRect().top - clamp(a.y, hdr() + $('bar').offsetHeight + 8, innerHeight * .6), behavior: 'instant' }); }
    hideTip(); if ($('q') && $('q').value) find(true); layoutNotes(); if (V) V.resize(); onScroll();
  }
  modes.forEach(function (b) { b.addEventListener('click', function () { setMode(b.dataset.m); }); });
  langs.forEach(function (b) { b.addEventListener('click', function () { setMode('scan', b.dataset.l); }); });

  /* ── переглядач ── */
  var V = null;
  if (S.length) V = (function () {
    var view = $('view'), st = $('stage'), im = $('img'), lo = $('lo'), lens = $('lens'), li = lens.firstChild, cap = $('cap'), zp = $('zp'), th = $$('.ak-th a');
    var cur = 0, W = S[0].w, H = S[0].h, z = 1, x = 0, y = 0, r = 0, fit = 'page', raf = 0, tz = 1, fx = 0, fy = 0, vx = 0, vy = 0, anim = '', lensOn = false, big = {}, pagin = false;
    var sw = function () { return st.clientWidth; }, sh = function () { return st.clientHeight; };
    var bw = function () { return r % 180 ? H : W; }, bh = function () { return r % 180 ? W : H; };
    var PAD = function () { return sw() < 500 ? 8 : 18; };
    function zFit(k) { var p = PAD() * 2; return k === 'width' ? (sw() - p) / bw() : k === 'one' ? 1 / (devicePixelRatio || 1) * 1 : Math.min((sw() - p) / bw(), (sh() - p) / bh()); }
    function lim() { var p = zFit('page'); return [Math.min(p, 1), Math.max(p * 10, 5)]; }
    function mat(px, py, k) { var o = r === 90 ? [H, 0] : r === 180 ? [W, H] : r === 270 ? [0, W] : [0, 0]; return 'translate(' + px + 'px,' + py + 'px) scale(' + k + ') translate(' + o[0] + 'px,' + o[1] + 'px) rotate(' + r + 'deg)'; }
    function bound() { /* менший за вікно скан стоїть посередині; щойно його збільшують, може відходити, щоб точка під курсором лишалась на місці */
      var ax = function (v, s, a) { var p = PAD(), c = (s - a) / 2; if (a >= s - 2 * p) return clamp(v, s - a - p, p); var q = Math.max(0, c - p) * clamp((z / zFit('page') - 1) * 5, 0, 1); return clamp(v, c - q, c + q); };
      x = ax(x, sw(), bw() * z); y = ax(y, sh(), bh() * z); }
    function draw() {
      var t = mat(x, y, z); im.style.transform = t; if (!lo.hidden) lo.style.transform = t;
      var zoomed = z > zFit('page') * 1.02; st.classList.toggle('z', zoomed);
      zp.textContent = Math.round(z * 100) + ' %';
      if (z * (devicePixelRatio || 1) > 1.15 && S[cur].b && !big[cur]) hi(cur);
      st.dataset.z = z.toFixed(4); st.dataset.x = Math.round(x); st.dataset.y = Math.round(y); st.dataset.r = r; st.dataset.i = cur;
    }
    function hi(n) { big[n] = 1; var t = new Image(); t.onload = function () { if (cur === n) { im.src = t.src; } }; t.src = S[n].b; }
    function stop() { cancelAnimationFrame(raf); raf = 0; anim = ''; }
    function zoomTo(nz, px, py, smooth) {
      var l = lim(); nz = clamp(nz, l[0], l[1]); if (px == null) { px = sw() / 2; py = sh() / 2; }
      fit = '';
      if (!smooth || calm.matches) { stop(); step(nz, px, py); return; }
      tz = nz; fx = px; fy = py; if (anim !== 'z') { stop(); anim = 'z'; raf = requestAnimationFrame(tick); }
    }
    function step(nz, px, py) { x = px - (px - x) * nz / z; y = py - (py - y) * nz / z; z = nz; bound(); draw(); }
    var last = 0;
    function tick(t) {
      var dt = Math.min(40, t - (last || t - 16)); last = t;
      if (anim === 'z') { var k = 1 - Math.pow(.78, dt / 16), n = z * Math.pow(tz / z, k); if (Math.abs(n / tz - 1) < .002) n = tz; step(n, fx, fy); if (n === tz) { stop(); last = 0; return; } }
      else if (anim === 'f') { var ox = x, oy = y; x += vx * dt; y += vy * dt; var wx = x, wy = y; bound(); if (x !== wx) vx = 0; if (y !== wy) vy = 0; var q = Math.pow(.94, dt / 16); vx *= q; vy *= q; draw(); if (Math.hypot(vx, vy) < .02 || (ox === x && oy === y)) { stop(); last = 0; return; } }
      raf = requestAnimationFrame(tick);
    }
    function fitTo(k) { stop(); fit = k; z = clamp(zFit(k), .01, 20); if (k === 'one') z = 1; if (k === 'page') { x = y = 0; } else { x = (sw() - bw() * z) / 2; y = PAD(); } bound(); draw(); }
    function pan(dx, dy) { var px = x, py = y; x += dx; y += dy; bound(); draw(); return [dx - (x - px), dy - (y - py)]; }
    function resize() { if (!st.clientWidth || !W) return; if (fit) fitTo(fit); else { bound(); draw(); } }
    function dims(w, h) { W = w; H = h; [im, lo].forEach(function (e) { e.style.width = w + 'px'; e.style.height = h + 'px'; }); }
    function show(n, quiet) {
      if (n < 0 || n >= S.length) return; var s = S[n], same = n === cur && im.classList.contains('in'); cur = n;
      if (same) return;
      stop(); r = 0; im.classList.remove('in'); $('err').hidden = true; st.classList.add('load');
      if (s.w) dims(s.w, s.h);
      lo.hidden = !(s.t && s.w); if (!lo.hidden) lo.src = s.t;
      li.src = im.src = s.s; im.alt = 'Скан документа «' + D.title + '»: ' + s.c;
      if (S[cur].w) fitTo('page');
      cap.textContent = s.c; if (S.length > 1) { var m = el('small', '', (n + 1) + ' з ' + S.length); cap.appendChild(m); $('pv').disabled = n === 0; $('nx').disabled = n === S.length - 1; }
      th.forEach(function (a, i) { if (i === n) { a.setAttribute('aria-current', 'true'); var o = $('th'), b = a.parentNode; o.scrollTo({ left: b.offsetLeft - o.offsetLeft - (o.clientWidth - b.offsetWidth) / 2, top: b.offsetTop - o.offsetTop - (o.clientHeight - b.offsetHeight) / 2, behavior: 'instant' }); } else a.removeAttribute('aria-current'); });
      $('file').href = s.b || s.s; $('arx').hidden = !s.a; if (s.a) $('arx').firstChild.href = s.a;
      chipUp(cur); if (!quiet) setHash('#skan-' + (n + 1));
      marks.forEach(function (b) { b.classList.toggle('on', +b.dataset.s === n); });
    }
    function loaded() { if (!im.naturalWidth) return; if (!S[cur].w) { S[cur].w = im.naturalWidth; S[cur].h = im.naturalHeight; } if (W !== S[cur].w || H !== S[cur].h || !im.style.width) { dims(S[cur].w, S[cur].h); fitTo('page'); } im.classList.add('in'); st.classList.remove('load'); if (big[cur]) li.src = im.src; if (!lo.hidden) setTimeout(function () { lo.hidden = true; }, 60); else resize(); [cur + 1, cur - 1].forEach(function (n) { if (S[n] && S[n].w && !S[n].p) { S[n].p = 1; new Image().src = S[n].s; } }); }
    im.addEventListener('load', loaded);
    th.forEach(function (a, i) { var t = a.querySelector('img'); if (!t) return; var no = function () { t.replaceWith(el('b', '', String(i + 1))); S[i].t = ''; if (i === chipN) { chipN = -1; chipUp(i); } }; if (t.complete && t.getAttribute('src') && !t.naturalWidth && t.currentSrc) no(); else t.addEventListener('error', no); });
    im.addEventListener('error', function () { st.classList.remove('load'); lo.hidden = true; $('err').hidden = false; $('err').querySelector('a').href = S[cur].a || S[cur].s; });
    /* коліщатко: масштаб до курсора; якщо сторінку вже гортають і скан лише наїхав під курсор, не заважаємо */
    var moved = true, lastWheel = 0;
    window.addEventListener('wheel', function (e) { if (!st.contains(e.target)) { moved = false; } }, { passive: true, capture: true });
    st.addEventListener('mousemove', function (e) { if (e.movementX || e.movementY || !('movementX' in e)) moved = true; });
    st.addEventListener('wheel', function (e) {
      var full = view.classList.contains('full'); if (!moved && !e.ctrlKey && !full) return;
      var base = anim === 'z' ? tz : z, out = e.deltaY > 0 && base <= lim()[0] * 1.001;
      if (out && !e.ctrlKey && !full) { if (e.timeStamp - lastWheel < 260) { e.preventDefault(); lastWheel = e.timeStamp; } else moved = false; return; }
      e.preventDefault(); lastWheel = e.timeStamp;
      var b = st.getBoundingClientRect(), d = e.deltaY * (e.deltaMode === 1 ? 28 : e.deltaMode === 2 ? 300 : 1);
      zoomTo(base * Math.exp(-clamp(d, -240, 240) * (e.ctrlKey ? .01 : .0019)), e.clientX - b.left, e.clientY - b.top, true);
    }, { passive: false });
    /* миша й перо */
    var dn = null, tr = [];
    function vel(px, py, t) { tr.push([px, py, t]); while (tr.length > 1 && t - tr[0][2] > 90) tr.shift(); }
    function fling(t) { var a = tr[0], b = tr[tr.length - 1]; if (!a || t - b[2] > 60 || b[2] - a[2] < 8 || calm.matches) return; vx = (b[0] - a[0]) / (b[2] - a[2]); vy = (b[1] - a[1]) / (b[2] - a[2]); if (Math.hypot(vx, vy) > .12) { stop(); anim = 'f'; last = 0; raf = requestAnimationFrame(tick); } }
    st.addEventListener('pointerdown', function (e) { if (e.pointerType === 'touch' || e.button || e.target.closest('a')) return; stop(); dn = [e.clientX, e.clientY]; tr = []; vel(e.clientX, e.clientY, e.timeStamp); try { st.setPointerCapture(e.pointerId); } catch (q) {} st.classList.add('drag'); });
    st.addEventListener('pointermove', function (e) { if (e.pointerType === 'touch') return; if (lensOn) lensAt(e.clientX, e.clientY); if (!dn) return; fit = ''; pan(e.clientX - dn[0], e.clientY - dn[1]); dn = [e.clientX, e.clientY]; vel(e.clientX, e.clientY, e.timeStamp); });
    ['pointerup', 'pointercancel'].forEach(function (n) { st.addEventListener(n, function (e) { if (!dn) return; dn = null; st.classList.remove('drag'); fling(e.timeStamp); }); });
    st.addEventListener('pointerleave', function () { if (!dn) lens.hidden = true; });
    function dbl(cx, cy) { var b = st.getBoundingClientRect(), p = zFit('page'); if (z > p * 1.3) { tz = p; fx = cx - b.left; fy = cy - b.top; if (calm.matches) fitTo('page'); else { stop(); anim = 'z'; last = 0; raf = requestAnimationFrame(tick); } } else zoomTo(Math.max(p * 2.6, zFit('width') * 1.25), cx - b.left, cy - b.top, true); }
    st.addEventListener('dblclick', function (e) { if (Date.now() - tapT > 700) dbl(e.clientX, e.clientY); });
    /* дотик: один палець гортає сторінку або аркуші, збільшений скан тягнеться, два пальці змінюють масштаб */
    var tc = null, tapT = 0, tapX = 0, tapY = 0;
    var mid = function (t) { var b = st.getBoundingClientRect(); return [(t[0].clientX + t[1].clientX) / 2 - b.left, (t[0].clientY + t[1].clientY) / 2 - b.top, Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY)]; };
    st.addEventListener('touchstart', function (e) {
      if (e.target.closest('a')) return; stop(); var t = e.touches;
      if (t.length === 2) { e.preventDefault(); tc = { m: 'pinch', p: mid(t), z: z }; lens.hidden = true; return; }
      if (t.length === 1) { tc = { m: lensOn ? 'lens' : z > zFit('page') * 1.02 ? 'pan' : '', x0: t[0].clientX, y0: t[0].clientY, x: t[0].clientX, y: t[0].clientY, t: e.timeStamp }; tr = []; vel(tc.x, tc.y, e.timeStamp); if (lensOn) lensAt(tc.x, tc.y, true); }
    }, { passive: false });
    st.addEventListener('touchmove', function (e) {
      if (!tc) return; var t = e.touches;
      if (tc.m === 'pinch' && t.length === 2) { e.preventDefault(); var q = mid(t); fit = ''; x += q[0] - tc.p[0]; y += q[1] - tc.p[1]; var l = lim(); step(clamp(z * q[2] / tc.p[2], l[0], l[1]), q[0], q[1]); tc.p = q; return; }
      if (t.length !== 1) return; var cx = t[0].clientX, cy = t[0].clientY;
      if (tc.m === 'lens') { e.preventDefault(); lensAt(cx, cy, true); return; }
      if (tc.m === '') { var dx = cx - tc.x0, dy = cy - tc.y0; if (Math.hypot(dx, dy) < 8) return; tc.m = Math.abs(dx) > Math.abs(dy) * 1.2 ? 'swipe' : 'page'; }
      if (tc.m === 'swipe') { if (e.cancelable) e.preventDefault(); var d = cx - tc.x0, edge = d > 0 && cur === 0 || d < 0 && cur === S.length - 1; im.style.transform = mat(x + d * (edge ? .25 : 1), y, z); }
      else if (tc.m === 'pan') { if (e.cancelable) e.preventDefault(); fit = ''; var o = pan(cx - tc.x, cy - tc.y); if (Math.abs(o[1]) > .5 && !view.classList.contains('full')) window.scrollBy({ top: -o[1], behavior: 'instant' }); }
      tc.x = cx; tc.y = cy; vel(cx, cy, e.timeStamp);
    }, { passive: false });
    st.addEventListener('touchend', function (e) {
      if (!tc) return; var m = tc.m;
      if (e.touches.length) { if (m === 'pinch') tc = { m: 'pan', x: e.touches[0].clientX, y: e.touches[0].clientY }; return; }
      if (m === 'pinch' && z < zFit('page') * 1.04) fitTo('page');
      if (m === 'swipe') { var d = tc.x - tc.x0; if (Math.abs(d) > Math.min(70, sw() * .2) && S[cur + (d < 0 ? 1 : -1)]) show(cur + (d < 0 ? 1 : -1)); else draw(); }
      if (m === 'pan') { if (Math.hypot(tc.x - tc.x0, tc.y - tc.y0) > 6) fling(e.timeStamp); }
      if (m === 'lens') lens.hidden = true;
      if ((m === '' || m === 'pan') && tc.x0 != null && Math.hypot(tc.x - tc.x0, tc.y - tc.y0) < 8 && e.timeStamp - tc.t < 300) { var n = Date.now(); if (n - tapT < 330 && Math.hypot(tapX - tc.x, tapY - tc.y) < 32) { e.preventDefault(); dbl(tc.x, tc.y); } tapT = n; tapX = tc.x; tapY = tc.y; }
      tc = null;
    }, { passive: false });
    st.addEventListener('touchcancel', function () { if (tc && tc.m === 'swipe') draw(); tc = null; lens.hidden = true; });
    st.addEventListener('gesturestart', function (e) { e.preventDefault(); });
    /* лупа */
    function lensAt(cx, cy, touch) { var b = st.getBoundingClientRect(), px = cx - b.left, py = cy - b.top, R = 115, k = Math.max(2.4, 1 / z * .9); lens.hidden = false; lens.style.transform = 'translate(' + (px - R) + 'px,' + (py - R - (touch ? 130 : 0)) + 'px)'; li.style.width = W + 'px'; li.style.height = H + 'px'; li.style.transform = mat(R - (px - x) * k, R - (py - y) * k, z * k); }
    function setLens(v) { lensOn = v; $('lu').setAttribute('aria-pressed', String(v)); st.classList.toggle('lens', v); if (!v) lens.hidden = true; }
    /* вигляд */
    var iv = $('iv'), gr = $('gr');
    function look() { var f = 'brightness(' + $('br').value / 100 + ') contrast(' + $('co').value / 100 + ')' + (gr.getAttribute('aria-pressed') === 'true' ? ' grayscale(1)' : '') + (iv.getAttribute('aria-pressed') === 'true' ? ' invert(1)' : ''); if (f === 'brightness(1) contrast(1)') f = ''; im.style.filter = lo.style.filter = li.style.filter = f; }
    var tog = function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); };
    ['br', 'co'].forEach(function (k) { $(k).addEventListener('input', look); }); [iv, gr].forEach(function (b) { b.onclick = function () { tog(b); look(); }; });
    $('rs').onclick = function () { $('br').value = $('co').value = 100; iv.setAttribute('aria-pressed', 'false'); gr.setAttribute('aria-pressed', 'false'); look(); };
    /* кнопки */
    function turn() { stop(); r = (r + 90) % 360; fitTo('page'); }
    $('zi').onclick = function () { zoomTo((anim === 'z' ? tz : z) * 1.5, null, null, true); }; $('zo').onclick = function () { zoomTo((anim === 'z' ? tz : z) / 1.5, null, null, true); };
    $('ro').onclick = turn; $('lu').onclick = function () { setLens(!lensOn); };
    if (S.length > 1) { $('pv').onclick = function () { show(cur - 1); }; $('nx').onclick = function () { show(cur + 1); }; }
    pop(zp, $('zm')); pop($('ad'), $('am')); pop($('mo'), $('sm'));
    $$('[data-fit]').forEach(function (b) { b.onclick = function () { fitTo(b.dataset.fit); closePops(); }; });
    th.forEach(function (a) { a.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); show(+a.dataset.i); }); });
    $('sl').onclick = function () { copy(URL0 + '#skan-' + (cur + 1), 'Посилання на скан скопійовано'); closePops(); };
    var follow = true; if ($('fw')) $('fw').onclick = function () { follow = !follow; $('fw').setAttribute('aria-pressed', String(follow)); };
    /* на весь екран */
    var back = null, inertE = [];
    function full(v) {
      if (v === view.classList.contains('full')) return; view.classList.toggle('full', v); doc.classList.toggle('ak-lock', v); $('fs').setAttribute('aria-pressed', String(v)); $('fs').setAttribute('aria-label', v ? 'Вийти з повного екрана' : 'На весь екран'); $('fs').title = $('fs').getAttribute('aria-label');
      if (v) { back = document.activeElement; $$('body>*').concat($$('#ak>*'), $$('.ak-split>*')).forEach(function (e) { if (!e.contains(view) && e !== view && e !== toast && !e.inert) { e.inert = true; inertE.push(e); } }); view.style.display = 'flex'; if (view.requestFullscreen) view.requestFullscreen().catch(function () {}); st.focus({ preventScroll: true }); }
      else { inertE.forEach(function (e) { e.inert = false; }); inertE = []; view.style.display = ''; if (document.fullscreenElement) document.exitFullscreen().catch(function () {}); if (back) back.focus({ preventScroll: true }); setLens(false); }
      var f = fit || 'page'; fitTo(f); setTimeout(resize, 120);
    }
    $('fs').onclick = function () { full(!view.classList.contains('full')); };
    document.addEventListener('fullscreenchange', function () { if (!document.fullscreenElement && view.classList.contains('full')) full(false); resize(); });
    /* клавіатура */
    view.addEventListener('keydown', function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey || /INPUT/.test(e.target.tagName)) return;
      var k = e.key, zm = z > zFit('page') * 1.02, onSt = e.target === st, A = { ArrowLeft: [90, 0], ArrowRight: [-90, 0], ArrowUp: [0, 90], ArrowDown: [0, -90] }[k];
      if (A) { if (!onSt) return; if (zm) { fit = ''; pan(A[0], A[1]); } else if (k === 'ArrowLeft') show(cur - 1); else if (k === 'ArrowRight') show(cur + 1); else return; }
      else if (k === '+' || k === '=') $('zi').click(); else if (k === '-' || k === '_') $('zo').click(); else if (k === '0') fitTo('page'); else if (k === '1') fitTo('one');
      else if (k === 'PageDown') show(cur + 1); else if (k === 'PageUp') show(cur - 1); else if (k === 'Home') show(0); else if (k === 'End') show(S.length - 1);
      else if (/^[wWцЦ]$/.test(k)) fitTo('width'); else if (/^[rRкК]$/.test(k)) turn(); else if (/^[fFаА]$/.test(k)) $('fs').click(); else if (/^[iIшШ]$/.test(k)) iv.click(); else if (/^[lLдД]$/.test(k)) setLens(!lensOn); else return;
      e.preventDefault();
    });
    new ResizeObserver(resize).observe(st);
    /* роздільник */
    var sp = $('sep'), split = sp.parentNode, L = +LS.get('ak-split') || 50;
    function setL(v, save) { L = clamp(v, 28, 72); split.style.setProperty('--l', L + '%'); sp.setAttribute('aria-valuenow', Math.round(L)); if (save) LS.set('ak-split', L.toFixed(1)); }
    setL(L); sp.addEventListener('pointerdown', function (e) { e.preventDefault(); sp.setPointerCapture(e.pointerId); sp.classList.add('on'); });
    sp.addEventListener('pointermove', function (e) { if (sp.classList.contains('on')) { var b = split.getBoundingClientRect(); setL((e.clientX - b.left) / b.width * 100); } });
    ['pointerup', 'pointercancel'].forEach(function (n) { sp.addEventListener(n, function () { sp.classList.remove('on'); setL(L, true); }); });
    sp.addEventListener('dblclick', function () { setL(50, true); });
    sp.addEventListener('keydown', function (e) { var d = { ArrowLeft: -2, ArrowRight: 2 }[e.key]; if (d) setL(L + d, true); else if (e.key === 'Home') setL(28, true); else if (e.key === 'End') setL(72, true); else return; e.preventDefault(); });
    /* мініатюра поточного скана, поки читають текст на телефоні */
    var chip = el('button', 'ak-chip'); chip.type = 'button'; chip.setAttribute('aria-label', 'Відкрити скан');
    var bb = $('bar').querySelector('.ak-bb'); bb.insertBefore(chip, bb.firstChild);
    var chipN = -1;
    function chipUp(n) { if (n === chipN || !S[n]) return; chipN = n; chip.textContent = ''; if (S[n].t) { var i = el('img'); i.alt = ''; i.src = S[n].t; chip.appendChild(i); } else chip.textContent = 'Скан'; }
    chip.onclick = function () { var n = M.dataset.scan === '1' ? cur : here(); full(true); if (n !== cur) show(n); };
    var marks = $$('button.ak-pg');
    marks.forEach(function (b) { b.addEventListener('click', function () { hush = Date.now() + 900; var n = +b.dataset.s; if (innerWidth <= 900) { show(n); full(true); } else { if (M.dataset.scan !== '1') { var o = M.dataset.show; setMode('scan', o === 'or' ? 'or' : null, true); } show(n); } }); });
    var lastM = null, hush = 0;
    /* номер скана, сторінку якого зараз читають */
    function here() {
      var t = hdr() + $('bar').offsetHeight + innerHeight * .28, n = 0;
      for (var i = 0; i < marks.length; i++) { var b = marks[i].getBoundingClientRect(); if (!b.height) continue; if (b.top > t) break; n = +marks[i].dataset.s; }
      return n;
    }
    function scrolled() {
      var txt = M.dataset.scan !== '1';
      chip.classList.toggle('on', innerWidth <= 900 && (txt || view.getBoundingClientRect().bottom < 90 && view.parentNode.getBoundingClientRect().bottom > innerHeight * .5));
      if (innerWidth <= 900) chipUp(txt ? here() : cur);
      if (!follow || M.dataset.scan !== '1' || view.classList.contains('full')) return;
      var t = hdr() + $('bar').offsetHeight + innerHeight * .28, m = null;
      for (var i = 0; i < marks.length; i++) { var b = marks[i].getBoundingClientRect(); if (!b.height) continue; if (b.top > t) break; m = marks[i]; }
      if (m && m !== lastM) { var first = lastM === null; lastM = m; if (Date.now() > hush && !(first && scrollY < 200) && z <= zFit('page') * 1.05) show(+m.dataset.s, true); }
    }
    function init() {
      if (W) { dims(W, H); lo.src = S[0].t; lo.hidden = false; fitTo('page'); }
      if (S.length > 1) $('pv').disabled = true; chipUp(cur); marks.forEach(function (b) { b.classList.toggle('on', +b.dataset.s === 0); });
      if (im.complete) { if (im.naturalWidth) loaded(); else im.dispatchEvent(new Event('error')); } else st.classList.add('load'); li.src = S[0].s;
    }
    return { show: show, resize: resize, full: full, init: init, scrolled: scrolled, isFull: function () { return view.classList.contains('full'); }, cur: function () { return cur; } };
  })();

  /* ── підказки: люди, місця, терміни ── */
  var tip = el('div', 'ak-tip'), tipFor = null, hideT; tip.hidden = true; tip.setAttribute('role', 'dialog'); tip.setAttribute('aria-label', 'Пояснення'); document.body.appendChild(tip);
  tip.style.setProperty('--gold', '#d4b25a'); var tipBox = el('div', 'ak'); tipBox.style.background = 'none';
  function hideTip() { tip.hidden = true; tipFor = null; }
  function gloss(n) { var g = document.getElementById('g' + n); return g && g.querySelector('.ak-gt').cloneNode(true); }
  function showTip(g) {
    clearTimeout(hideT); if (tipFor === g) return; tipFor = g; var c = gloss(g.dataset.g); if (!c) return; tip.textContent = '';
    var s = c.querySelector('strong'); if (s) { tip.appendChild(el('strong', '', s.textContent)); s.remove(); var f = c.firstChild; if (f && f.nodeType === 3) f.textContent = f.textContent.replace(/^\s*[—–-]\s*/, ''); }
    if (c.textContent.trim()) tip.appendChild(c);
    if ($$('.g[data-g="' + g.dataset.g + '"]', M).length > 1) { var b = el('button', '', 'Показати всі згадки'); b.type = 'button'; b.onclick = function () { hideTip(); mentions(g.dataset.g); }; tip.appendChild(b); }
    tip.hidden = false; var r = g.getClientRects()[0], w = tip.offsetWidth, h = tip.offsetHeight, up = r.bottom + h + 14 > innerHeight && r.top > h + hdr() + 60;
    tip.style.left = clamp(r.left + r.width / 2 - w / 2, 12, doc.clientWidth - w - 12) + scrollX + 'px'; tip.style.top = (up ? r.top - h - 8 : r.bottom + 8) + scrollY + 'px';
  }
  var hov = matchMedia('(hover: hover)'), inT;
  M.addEventListener('mouseover', function (e) { var g = e.target.closest('.g'); if (!g || !hov.matches || !M.classList.contains('gl')) return; clearTimeout(inT); inT = setTimeout(function () { showTip(g); }, 160); });
  M.addEventListener('mouseout', function (e) { if (hov.matches && e.target.closest('.g')) { clearTimeout(inT); clearTimeout(hideT); hideT = setTimeout(hideTip, 260); } });
  tip.addEventListener('mouseenter', function () { clearTimeout(hideT); }); tip.addEventListener('mouseleave', function () { hideT = setTimeout(hideTip, 260); });
  M.addEventListener('click', function (e) { var g = e.target.closest('.g'); if (g && M.classList.contains('gl') && String(getSelection()) === '') { tipFor = null; showTip(g); } });
  M.addEventListener('keydown', function (e) { var g = e.target.closest && e.target.closest('.g'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); tipFor = null; showTip(g); } });
  document.addEventListener('pointerdown', function (e) { if (!tip.hidden && !tip.contains(e.target) && !(e.target.closest && e.target.closest('.g'))) hideTip(); });

  /* ── пошук у документі та перехід по згадках ── */
  var hits = [], hi = -1, Q = $('q');
  var norm = function (s) { return s.toLowerCase().replace(/[’ʼ`‘]/g, "'").replace(/ґ/g, 'г'); };
  function clear() { $$('mark', M).forEach(function (m) { var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); m.remove(); p.normalize(); }); $$('.g.hi').forEach(function (g) { g.classList.remove('hi'); }); hits = []; hi = -1; }
  function seek(sel, q) {
    var out = [];
    $$(sel, M).forEach(function (b) {
      var w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT, { acceptNode: function (n) { return n.parentNode.closest('.ak-pg') ? 2 : 1; } }), ns = [], t = '', n; while ((n = w.nextNode())) { ns.push([n, t.length]); t += n.data; }
      var s = norm(t), p = -1; if (s.length !== t.length) return; while ((p = s.indexOf(q, p + 1)) > -1) { out.push([ns, p, p + q.length]); p += q.length - 1; }
    }); return out;
  }
  function find(keep) {
    clear(); var q = norm(Q.value.trim()), o = $('qn'); o.textContent = ''; if (q.length < 2) return;
    var s = M.dataset.show, vis = s === 'or' ? '.ak-row .or>*' : s === 'uk' ? '.ak-row .uk>*' : '.ak-row .uk>*,.ak-row .or>*', f = seek(vis, q);
    for (var i = f.length - 1; i >= 0; i--) { var r = f[i], parts = []; for (var j = r[0].length - 1; j >= 0; j--) { var n = r[0][j][0], a = Math.max(0, r[1] - r[0][j][1]), z = Math.min(n.data.length, r[2] - r[0][j][1]); if (z <= 0 || a >= n.data.length || a >= z) continue; var g = document.createRange(); g.setStart(n, a); g.setEnd(n, z); var m = el('mark'); g.surroundContents(m); parts.unshift(m); } hits.unshift(parts); }
    if (!f.length) { var ot = s === 'uk' ? 'or' : s === 'or' ? 'uk' : '', c = ot ? seek('.ak-row .' + ot + '>*', q).length : 0; if (c) { var b = el('button', '', (ot === 'or' ? 'В оригіналі: ' : 'У перекладі: ') + c); b.type = 'button'; b.onclick = function () { if (M.dataset.scan === '1') setMode('scan', ot); else setMode(ot); step(1); }; o.appendChild(b); } else o.textContent = 'Не знайдено'; return; }
    if (!keep) step(1); else o.textContent = String(f.length);
  }
  function step(d) { if (!hits.length) return; if (hits[hi]) hits[hi].forEach(function (m) { m.classList.remove('on'); }); hi = (hi + d + hits.length) % hits.length; hits[hi].forEach(function (m) { m.classList.add('on'); }); $('qn').textContent = (hi + 1) + ' з ' + hits.length; go(hits[hi][0], 'center'); }
  var men = { n: null, i: -1 };
  function mentions(n) {
    if (M.dataset.show === 'or') { if (M.dataset.scan === '1') setMode('scan', 'uk'); else setMode('uk'); }
    var g = $$('.g[data-g="' + n + '"]', M); if (!g.length) return; if (men.n !== n) { clear(); men = { n: n, i: -1 }; } g.forEach(function (x) { x.classList.add('hi'); });
    men.i = (men.i + 1) % g.length; go(g[men.i], 'center'); say(g.length > 1 ? 'Згадка ' + (men.i + 1) + ' з ' + g.length : 'Одна згадка в тексті');
  }
  $$('.ak-in').forEach(function (b) { b.addEventListener('click', function () { mentions(b.dataset.g); }); });
  var fbx = $('find'); function openFind(v) { fbx.hidden = !v; $('fb').setAttribute('aria-expanded', String(v)); if (v) { Q.focus(); Q.select(); if (Q.value) find(true); } else { clear(); $('fb').focus(); } }
  $('fb').onclick = function () { closePops(); openFind(fbx.hidden); }; $('qx').onclick = function () { openFind(false); };
  var ft; Q.addEventListener('input', function () { clearTimeout(ft); ft = setTimeout(find, 180); }); fbx.addEventListener('submit', function (e) { e.preventDefault(); if (hits.length) step(1); else find(); }); $('qp').onclick = function () { step(-1); };

  /* ── вигляд тексту ── */
  var SZ = [1.06, 1.16, 1.28, 1.42, 1.6, 1.82], si = LS.get('ak-size') === null ? 2 : clamp(+LS.get('ak-size') || 0, 0, 5);
  function size(n) { si = clamp(n, 0, 5); if (si === 2) M.style.removeProperty('--fs'); else M.style.setProperty('--fs', SZ[si] + 'rem'); $('s0').disabled = si === 0; $('s1').disabled = si === 5; layoutNotes(); }
  $('s0').onclick = function () { size(si - 1); LS.set('ak-size', si); }; $('s1').onclick = function () { size(si + 1); LS.set('ak-size', si); };
  function flag(b, c, k, on) { var set = function (v) { M.classList.toggle(c, v); b.setAttribute('aria-pressed', String(v)); }; set(LS.get(k) === null ? on : LS.get(k) === '1'); b.onclick = function () { var v = !M.classList.contains(c); set(v); LS.set(k, v ? 1 : 0); layoutNotes(); }; }
  flag($('ff'), 'sans', 'ak-sans', false); flag($('gl'), 'gl', 'ak-gloss', true);
  pop($('ab'), $('aa')); pop($('eb'), $('em'));
  if ($('tb')) { pop($('tb'), $('tm')); var tcl = $('toc'); $('tm').innerHTML = tcl.innerHTML; }
  $$('.ak-toc a,.ak-tocp a').forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); closePops(); var h = a.getAttribute('href'); if (M.dataset.show === 'or') { var v = seen(document.getElementById(h.slice(1))); if (v) { go(v); return; } } jump(h); }); });
  if ($('mb')) { $('mb').hidden = false; $('mb').onclick = function () { var v = $('more').classList.toggle('on'); $('mb').textContent = v ? 'Згорнути' : 'Повністю'; $('mb').setAttribute('aria-expanded', String(v)); }; }

  /* ── пояснення на берегах ── */
  var notes = $('notes');
  function layoutNotes() {
    if (!notes) return; if (!notes.offsetParent || !M.classList.contains('gl')) { notes.textContent = ''; return; }
    notes.textContent = ''; var top = notes.getBoundingClientRect().top, end = 0, H = notes.parentNode.querySelector('.ak-txt').offsetHeight;
    $$('.uk .g.f', M).forEach(function (g) {
      var y = g.getBoundingClientRect().top - top - 2; if (end - y > 110) return; var c = gloss(g.dataset.g); if (!c) return;
      var n = el('div', 'ak-note'); n.dataset.g = g.dataset.g; var s = c.querySelector('strong'); if (s) { n.appendChild(el('strong', '', s.textContent.replace(/\s*\([^)]*\)/g, ''))); s.remove(); }
      var t = c.textContent.replace(/^\s*[—–-]\s*/, '').trim(); if (!t) return; n.appendChild(document.createTextNode(t.length > 130 ? t.slice(0, 130).replace(/\s\S*$/, '') + '…' : t));
      notes.appendChild(n); y = Math.max(y, end); if (y + n.offsetHeight > H) { n.remove(); return; } n.style.top = y + 'px'; end = y + n.offsetHeight + 16;
    });
  }

  /* ── посилання на абзац, цитата ── */
  var pl = el('button', 'ak-pl', '¶'); pl.type = 'button'; pl.hidden = true; pl.title = 'Копіювати посилання на цей абзац'; pl.setAttribute('aria-label', pl.title); M.appendChild(pl); M.style.position = 'relative'; var plp = null;
  if (hov.matches) M.querySelector('.ak-txt').addEventListener('mouseover', function (e) { var p = e.target.closest('p[id],h3[id]'); if (!p || p === plp && !pl.hidden) return; plp = p; pl.hidden = false; var r = p.getClientRects()[0], m = M.getBoundingClientRect(); if (r.left - m.left < 34) { pl.hidden = true; return; } pl.style.left = r.left - m.left - 31 + 'px'; pl.style.top = r.top - m.top + 'px'; });
  pl.onclick = function () { copy(URL0 + '#' + plp.id, 'Посилання на абзац скопійовано'); setHash('#' + plp.id); };
  var qb = el('div', 'ak-qb'), q1 = el('button', '', 'Копіювати цитату'), q2 = el('button', '', 'Посилання на абзац'), qt; q1.type = q2.type = 'button'; qb.appendChild(q1); qb.appendChild(q2); qb.hidden = true; document.body.appendChild(qb);
  var selP = function () { var s = getSelection(); if (!s.rangeCount || s.isCollapsed) return null; var n = s.getRangeAt(0).startContainer; n = n.nodeType === 1 ? n : n.parentNode; if (!n || !n.closest || !n.closest('.ak-row')) return null; var p = n.closest('[id]'); if (p && p.closest('.ak-row')) return p; var a = $$('.or [id]', M).filter(function (x) { return x.compareDocumentPosition(n) & 4; }); return a[a.length - 1] || null; };
  var selText = function () { var f = getSelection().getRangeAt(0).cloneContents(); $$('.ak-pg', f).forEach(function (x) { x.remove(); }); $$('p,h3', f).forEach(function (x) { x.appendChild(document.createTextNode(' ')); }); return f.textContent.replace(/\s+/g, ' ').trim(); };
  document.addEventListener('selectionchange', function () { clearTimeout(qt); qt = setTimeout(function () { var p = selP(); if (!p || selText().length < 4) { qb.hidden = true; return; } hideTip(); var r = getSelection().getRangeAt(0).getBoundingClientRect(); qb.hidden = false; var w = qb.offsetWidth, low = !hov.matches || r.top < hdr() + 110; qb.style.left = clamp(r.left + r.width / 2 - w / 2, 8, doc.clientWidth - w - 8) + scrollX + 'px'; qb.style.top = (low ? r.bottom + 12 : r.top - 54) + scrollY + 'px'; }, 220); });
  qb.addEventListener('pointerdown', function (e) { e.preventDefault(); });
  q1.onclick = function () { var p = selP(); if (p) copy('«' + selText().replace(/^«|»$/g, '') + '»\n' + D.title + ', ' + D.date + (p.id.indexOf('or-') === 0 ? ', оригінал' : ', переклад') + '. ' + D.src + '\n' + URL0 + '#' + p.id, 'Цитату з посиланням скопійовано'); qb.hidden = true; };
  q2.onclick = function () { var p = selP(); if (p) copy(URL0 + '#' + p.id, 'Посилання на абзац скопійовано'); qb.hidden = true; };
  $('lk').onclick = function () { copy(URL0, 'Посилання скопійовано'); closePops(); };
  if (!navigator.share) $('sr').hidden = true; else $('sr').onclick = function () { closePops(); navigator.share({ title: D.title, url: URL0 }).catch(function () {}); };

  /* ── друк ── */
  var prn = $('prn'), sv = null;
  function prep(sc) { prn.textContent = ''; prn.appendChild(el('p', '', D.title + ', ' + D.date + '. ' + URL0)); return Promise.all(sc.map(function (s) { return new Promise(function (ok) { var f = el('figure'), i = el('img'); i.onload = i.onerror = ok; i.src = s.s; i.alt = ''; f.appendChild(i); f.appendChild(el('figcaption', '', s.c)); prn.appendChild(f); setTimeout(ok, 15000); }); })); }
  $('pr').onclick = function () {
    var u = $('p-uk').checked, o = $('p-or').checked, sc = $('p-sc') && $('p-sc').checked; if (!u && !o && !sc) { say('Виберіть, що друкувати'); return; } closePops(); say('Готую сторінки до друку');
    prep(sc ? S : []).then(function () { sv = [M.dataset.show, M.dataset.scan]; M.dataset.show = u && o ? 'par' : o ? 'or' : 'uk'; M.classList.toggle('no-ref', !$('p-rf').checked); M.classList.add('pr'); window.print(); restore(); });
  };
  function restore() { if (sv) { M.dataset.show = sv[0]; M.dataset.scan = sv[1]; sv = null; } M.classList.remove('no-ref', 'pr'); }
  window.addEventListener('beforeprint', function () { if (!M.classList.contains('pr')) prep(V && M.dataset.scan === '1' ? [S[V.cur()]] : []); });

  /* видимий відповідник абзацу: в режимі «Оригінал» це перший абзац того самого рядка */
  function seen(p) { if (!p || p.getClientRects().length) return p; return $$('.or p,.or h3', p.closest('.ak-row')).filter(function (x) { return x.getClientRects().length; })[0] || null; }

  /* ── прокрутка, якорі, клавіші ── */
  var tl = $$('.ak-toc a'), tlon, tick = false, bar = $('bar');
  function onScroll() {
    if (tick) return; tick = true; requestAnimationFrame(function () {
      tick = false; var h1 = M.querySelector('h1').getBoundingClientRect(); bar.classList.toggle('st', h1.bottom < hdr() + bar.offsetHeight); if (V) V.scrolled();
      if (tl.length && tl[0].offsetParent) { var t = hdr() + bar.offsetHeight + 60, on = null; tl.forEach(function (a) { var p = seen(document.getElementById(a.getAttribute('href').slice(1))); if (p && p.getBoundingClientRect().top < t) on = a; }); if (on !== tlon) { tlon = on; tl.forEach(function (a) { a.classList.toggle('on', a === on); }); if (on) { var bx = $('toc'), ar = on.getBoundingClientRect(), br = bx.getBoundingClientRect(); if (ar.top < br.top + 40 || ar.bottom > br.bottom - 40) bx.scrollTop += ar.top - br.top - bx.clientHeight / 2; } } }
    });
  }
  addEventListener('scroll', onScroll, { passive: true });
  function jump(h) {
    var ka = h && document.getElementById(h.slice(1)); if (ka && ka.className === 'kh-a') h = '#' + ka.parentNode.id;   // іменовані розділи хроніки
    var m = /^#skan-(\d+)$/.exec(h); if (m && V && S[m[1] - 1]) { if (M.dataset.scan !== '1') setMode('scan', null, true); V.show(m[1] - 1, true); return; }
    if (h === '#p-or') { setMode('or', null, true); return; }
    m = /^#(uk|or)-\d+$/.exec(h); if (!m) return; var p = document.getElementById(h.slice(1)); if (!p) return;
    if (M.dataset.show !== 'par' && M.dataset.show !== m[1]) { if (M.dataset.scan === '1') { M.dataset.show = m[1]; langs.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.l === m[1])); }); } else setMode(m[1], null, true); }
    go(p); setHash(h); p.classList.add('t'); setTimeout(function () { p.classList.remove('t'); }, 2600);
  }
  addEventListener('hashchange', function () { jump(location.hash); });
  document.addEventListener('keydown', function (e) { if (e.key !== 'Escape') return; if (!tip.hidden) hideTip(); else if (closePops()) return; else if (V && V.isFull()) V.full(false); else if (!fbx.hidden) openFind(false); });

  size(si); var m0 = M.dataset.mode; if (!modes.some(function (b) { return b.dataset.m === m0; })) m0 = 'uk';
  if (V) V.init(); setMode(m0, null, true); if (location.hash) setTimeout(function () { jump(location.hash); }, 60);
  var rz; addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(function () { layoutNotes(); hideTip(); }, 150); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(layoutNotes);
})();
