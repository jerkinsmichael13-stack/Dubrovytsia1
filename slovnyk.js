/* Підказки до давніх слів і фільтр сторінки словника */
(function () {
  'use strict';
  var d = document, D = d.getElementById('slD'); D = D ? JSON.parse(D.textContent) : null;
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
    d.addEventListener('click', function (e) { var s = at(e); if (s) { var o = cur === s && !hov.matches; o ? hide() : show(s); } else if (!tip.contains(e.target)) hide(); });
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
