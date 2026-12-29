/* Підказки до давніх слів і фільтр сторінки словника */
(function () {
  'use strict';
  var d = document, D = d.getElementById('slD'); D = D ? JSON.parse(D.textContent) : null;
  /* сторінки, які не збираються з Python: слова з slovnyk-dani.js підкреслюємо тут */
  var A = window.SLD;
  if (!D && A) {
    D = {}; var M = d.querySelector('main') || d.body, R = null, uz = {}, por = 0, NO = 'a,button,h1,h2,h3,h4,h5,figcaption,nav,footer,header,label,script,style,svg,summary,select,option,[class*=gloss],[class*=kicker],[class*=cover-],.leaflet-container,[lang]:not([lang=uk]),.sl';
    if (window.SL_BEZ) A = A.filter(function (r) { return window.SL_BEZ.indexOf(r[0]) < 0; });      /* слова, які тут означають інше */
    R = A.map(function (r) { return new RegExp(r[1], r[3] > 1 ? 'g' : 'gi'); });
    var W = d.createTreeWalker(M, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT), Q = [], n; while ((n = W.nextNode())) { if (n.nodeType === 1) { if (n.nodeName === 'H2') Q.push(0); } else if (n.data.length > 3 && /\S/.test(n.data)) Q.push(n); }
    var one = function (t) {
      var p = t.parentNode; if (!p || !p.closest('p,li,td,dd,blockquote') || p.closest(NO)) return;
      var s = t.data, hv = [];
      R.forEach(function (r, k) {
        if (uz[k]) return; r.lastIndex = 0; var m;
        while ((m = r.exec(s))) {
          var x = m.index, y = x + m[0].length, c = m[0][0]; if (!m[0]) { r.lastIndex++; continue; }
          if (c !== c.toLowerCase() && !A[k][3] && (x ? !/(?:[.!?:;…)\]]|\d)\s*[«„]?$/.test(s.slice(0, x)) : !!t.previousSibling)) continue;
          if (hv.some(function (h) { return x < h[1] && y > h[0]; })) continue;
          hv.push([x, y, k]); uz[k] = 1; break;
        }
      });
      if (!hv.length) return; hv.sort(function (a, b) { return a[0] - b[0]; }); var f = d.createDocumentFragment(), o = 0;
      hv.forEach(function (h) { f.append(s.slice(o, h[0])); var e = d.createElement('span'); e.className = 'sl'; e.tabIndex = 0; e.setAttribute('role', 'button'); e.dataset.k = h[2]; e.textContent = s.slice(h[0], h[1]); f.append(e); o = h[1]; D[h[2]] = [A[h[2]][0], A[h[2]][2]]; });
      f.append(s.slice(o)); t.replaceWith(f);
      if (!por && p.closest('p')) { por = 1; var z = d.createElement('span'); z.className = 'sl-h'; z.textContent = 'Натисніть на виділене слово, і з’явиться пояснення.'; p.closest('p').append(z); }
    };
    var i = 0, idle = window.requestIdleCallback || function (f) { return setTimeout(function () { f({ timeRemaining: function () { return 12; } }); }, 16); };
    var step = function (q) { do { if (i >= Q.length) return; Q[i] ? one(Q[i]) : uz = {}; i++; } while (q.timeRemaining() > 3); idle(step); };
    idle(step);
  }
  var root = d.documentElement, ls = function (v) { try { if (v) localStorage.setItem('slovnyk', v); return localStorage.getItem('slovnyk'); } catch (e) { return null; } };
  if (ls()) root.classList.add('sl-ok');
  if (D) {
    var tip = d.createElement('div'), cur = null, tm, hov = matchMedia('(hover: hover)');
    tip.className = 'sl-tip'; tip.id = 'slTip'; tip.hidden = true; tip.setAttribute('role', 'tooltip'); d.body.appendChild(tip);
    var hide = function () { tip.hidden = true; if (cur) cur.removeAttribute('aria-describedby'); cur = null; };
    var show = function (e) {
      clearTimeout(tm); if (cur === e) return; hide(); var v = D[e.dataset.k]; if (!v) return; cur = e; tip.textContent = '';
      var b = d.createElement('b'), s = d.createElement('span'), a = d.createElement('a'); b.textContent = v[0]; s.textContent = v[1]; a.href = 'slovnyk.html'; a.textContent = 'Увесь словник';
      tip.append(b, s, a); tip.hidden = false; e.setAttribute('aria-describedby', 'slTip');
      var r = e.getClientRects()[0], w = tip.offsetWidth, h = tip.offsetHeight, up = r.bottom + h + 80 > innerHeight && r.top > h + 130;
      tip.style.left = Math.min(Math.max(r.left + r.width / 2 - w / 2, 12), d.documentElement.clientWidth - w - 12) + scrollX + 'px';
      tip.style.top = (up ? r.top - h - 8 : r.bottom + 8) + scrollY + 'px';
    };
    var at = function (e) { return e.target.closest && e.target.closest('.sl'); };
    d.addEventListener('click', function (e) { var s = at(e); if (s) { ls('1'); var o = cur === s && !hov.matches; o ? hide() : show(s); } else if (!tip.contains(e.target)) hide(); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); var s = at(e); if (s && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); show(s); } });
    if (hov.matches) {
      d.addEventListener('mouseover', function (e) { var s = at(e); if (s) { clearTimeout(tm); tm = setTimeout(function () { show(s); }, 160); } });
      d.addEventListener('mouseout', function (e) { if (at(e)) { clearTimeout(tm); tm = setTimeout(hide, 260); } });
      tip.addEventListener('mouseenter', function () { clearTimeout(tm); }); tip.addEventListener('mouseleave', function () { tm = setTimeout(hide, 260); });
    }
  }
  var q = d.getElementById('slQ'); if (!q) return;
  var L = [].slice.call(d.querySelectorAll('#slL>li')), G = d.getElementById('slG'), N = d.getElementById('slN'), Z = d.getElementById('sl0'), g = '';
  var nm = function (s) { return s.toLowerCase().replace(/[’'ʼ]/g, '').replace(/ґ/g, 'г'); };
  var T = L.map(function (l) { return l.dataset.g ? [nm(l.querySelector('h3').textContent), nm(l.querySelector('p').textContent)] : null; });
  function go() {
    var s = nm(q.value.trim()), n = 0, h = null, any = false;
    L.forEach(function (l, i) {
      if (!T[i]) { if (h) h.hidden = !any; h = l; any = false; return; }
      var ok = (!g || l.dataset.g === g) && (!s || T[i][0].indexOf(s) > -1 || (s.length > 3 && T[i][1].indexOf(s) > -1)); l.hidden = !ok; if (ok) { n++; any = true; }
    });
    if (h) h.hidden = !any;
    var a = n % 10, b = n % 100; N.textContent = n + (a === 1 && b !== 11 ? ' слово' : a > 1 && a < 5 && (b < 12 || b > 14) ? ' слова' : ' слів'); Z.hidden = n > 0;
  }
  q.addEventListener('input', go);
  G.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; g = b.dataset.g; [].forEach.call(G.children, function (x) { x.setAttribute('aria-pressed', x === b); }); go(); });
  var p = new URLSearchParams(location.search).get('q'); if (p) { q.value = p; go(); }
})();
