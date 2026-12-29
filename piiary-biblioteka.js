/* «Бібліотека»: 740 назв каталогу 1805 року на полицях. Дані: piiary-biblioteka-dani.js. */
(function () {
    'use strict';
    var J = window.BIBL, $ = function (i) { return document.getElementById(i); }, K = $('bK'); if (!J || !K) return;
    var Z = J.z, st = { q: '', v: 0, m: '' }, KN = [], NI = [], tykho = matchMedia('(prefers-reduced-motion: reduce)').matches;
    function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
    function chy(n, a, b, c) { var x = n % 10, y = n % 100; return n + ' ' + (x === 1 && y !== 11 ? a : x > 1 && x < 5 && (y < 12 || y > 14) ? b : c); }
    function rnd(n, k) { var x = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); }
    function hol(s) { return (s || '').toLowerCase().replace(/[’'ʼ]/g, '').normalize('NFD').replace(/[\u0300-\u0305\u0307\u0309-\u036f]/g, '').normalize('NFC').replace(/ł/g, 'l').replace(/ſ/g, 's'); }
    var VIKY = [['XVI століття', 1500, 1599], ['XVII', 1600, 1699], ['XVIII', 1700, 1799], ['1800–1804', 1800, 1810]];
    var DAVNI = ['#d9cba8', '#cdbb92', '#e0d5b9', '#b99d6b', '#8d5f37', '#7a4a2b'], NOVI = ['#6f3d22', '#8a4f2a', '#5a3220', '#94612f', '#7b2f24', '#3f4a38', '#4b3a2c', '#a5743f'], PARYZH = ['#8c5a31', '#a26b38', '#6b2c22', '#2f4038', '#b08347', '#59402b'];

    /* корінець: одна кнопка на видання, усередині стільки корінців, скільки томів */
    function kn(n, k, dali) {
        var z = Z[n], b = el('button', 'b-kn' + (z[7] ? ' sk' : '')); b.type = 'button'; b.dataset.n = n;
        if (/Глобуси/.test(z[1])) { b.className = 'b-kn gl'; b.innerHTML = '<svg viewBox="0 0 70 60" aria-hidden="true"><g fill="none" stroke="#e8d9b4" stroke-width="1.6"><circle cx="18" cy="26" r="14" fill="#35607a"/><path d="M4 26h28M18 12q-9 14 0 28M18 12q9 14 0 28M18 42v12M8 56h20"/><circle cx="52" cy="26" r="14" fill="#a5743f"/><path d="M38 26h28M52 12q-9 14 0 28M52 12q9 14 0 28M52 42v12M42 56h20"/></g></svg>'; }
        else {
            var t = k || 1, zt = z[3], r = +z[4] || 1750, P = z[0] >= 24 ? PARYZH : r < 1700 ? DAVNI : NOVI, w = z[0] === 24 ? 10 : zt > 9 ? 7 : zt > 3 ? 8 : 9 + Math.round(rnd(n, 1) * 6), h = (z[0] === 1 || z[0] === 3 || z[0] === 0 ? 64 : 56) + Math.round(rnd(n, 2) * 30);
            if (zt > 9) h = 66 + Math.round(rnd(n, 2) * 12);
            b.style.cssText = '--w:' + w + 'px;--t:' + t + ';--h:' + h + '%;--c:' + P[Math.floor(rnd(n, 3) * P.length)] + ';--y:' + (18 + Math.round(rnd(n, 4) * 14)) + '%;--e:' + (rnd(n, 5) > .45 && r > 1690 ? ['#7a2a22', '#2c2620', '#24443c'][Math.floor(rnd(n, 6) * 3)] : 'transparent');
        }
        b.setAttribute('aria-label', z[1] + (z[4] ? ', ' + z[4] : '')); b.onclick = function () { karta(n); };
        if (dali) { b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); }
        KN[n].push(b); return b;
    }
    J.sh.forEach(function (s, i) {
        var a = [], d = el('section', 'b-sf s' + i), p = el('div', 'b-po'), v = 0;
        Z.forEach(function (z, n) { if (z[0] >= s[1] && z[0] < s[2]) a.push(n); });
        var r = -1; a.forEach(function (n) {
            var z = Z[n]; v += z[3];
            if (z[0] !== r) { r = z[0]; var t = el('span', 'b-ro', J.r[r]); t.title = J.R[r]; p.appendChild(t); }
            KN[n] = []; var u = z[3] || 1, f = 0; while (u > 0) { p.appendChild(kn(n, Math.min(u, 8), f)); u -= 8; f = 1; }
        });
        d.append(el('h3', '', s[0]), p, el('p', '', chy(v, 'том', 'томи', 'томів'))); d.setAttribute('aria-label', s[0]); K.appendChild(d);
    });
    var pid = el('div', 'b-pi'); pid.hidden = true; document.body.appendChild(pid);
    K.addEventListener('pointerover', function (e) {
        var b = e.target.closest('.b-kn'); if (!b || e.pointerType === 'touch') { pid.hidden = true; return; }
        var z = Z[b.dataset.n], q = b.getBoundingClientRect(); pid.replaceChildren(el('b', '', z[1]), el('span', '', [z[5], z[4]].filter(Boolean).join(', ') + (z[3] > 1 ? '. ' + chy(z[3], 'том', 'томи', 'томів') : '')));
        pid.hidden = false; var w = pid.offsetWidth; pid.style.left = Math.max(8, Math.min(innerWidth - w - 8, q.left + q.width / 2 - w / 2)) + 'px'; pid.style.top = (q.top - pid.offsetHeight - 8 < 120 ? q.bottom + 8 : q.top - pid.offsetHeight - 8) + 'px';
    });
    K.addEventListener('pointerleave', function () { pid.hidden = true; }); addEventListener('scroll', function () { pid.hidden = true; }, { passive: true });

    /* пошук, століття, місто */
    var X = Z.map(function (z) { return hol([z[1], z[2], z[4], z[5], z[6], J.R[z[0]]].join(' ')); });
    function pasuie(n) {
        var z = Z[n]; if (st.v && !(+z[4] >= VIKY[st.v - 1][1] && +z[4] <= VIKY[st.v - 1][2])) return false;
        if (st.m && z[5] !== st.m) return false;
        return !st.q || hol(st.q).split(/\s+/).every(function (w) { return X[n].indexOf(w) >= 0; });
    }
    function filtr() {
        var c = 0, t = 0, ye = st.q || st.v || st.m; Z.forEach(function (z, n) { var o = !ye || pasuie(n); if (o) { c++; t += z[3]; } NI[n] = !o; KN[n].forEach(function (b, i) { b.classList.toggle('ni', !o); b.tabIndex = o && !i ? 0 : -1; }); });
        K.classList.toggle('f', !!ye); var S = $('bS'); S.replaceChildren();
        if (!ye) S.append('740 назв, 1316 томів. Наведи на корінець або натисни. Світліша стрічка зверху в тих, де є справжня титульна сторінка.');
        else {
            S.append((c ? 'Знайдено: ' + chy(c, 'назва', 'назви', 'назв') + ', ' + chy(t, 'том', 'томи', 'томів') : 'Такої книжки в каталозі немає') + (st.m ? '. Місто: ' + st.m : '') + '. ');
            if (c && c < 9) Z.forEach(function (z, n) { if (!NI[n]) { var b = el('button', '', z[1]); b.type = 'button'; b.onclick = function () { karta(n); }; S.append(b); } });
            var x = el('button', 'x', 'Показати всі'); x.type = 'button'; x.onclick = function () { st = { q: '', v: 0, m: '' }; $('bQ').value = ''; viky(); filtr(); misto(); }; S.append(x);
        }
    }
    function viky() {
        var V = $('bV'); V.replaceChildren(); VIKY.forEach(function (v, i) {
            var k = Z.filter(function (z) { return +z[4] >= v[1] && +z[4] <= v[2]; }).length, b = el('button', '', v[0]); b.type = 'button'; b.appendChild(el('span', '', ' ' + k)); b.setAttribute('aria-pressed', st.v === i + 1);
            b.onclick = function () { st.v = st.v === i + 1 ? 0 : i + 1; viky(); filtr(); }; V.appendChild(b);
        });
    }
    $('bQ').oninput = function () { st.q = this.value.trim(); filtr(); };
    $('bF').onsubmit = function (e) { e.preventDefault(); var n = Z.findIndex(function (z, i) { return !NI[i]; }); if (st.q && n >= 0) karta(n); };

    /* картка книжки */
    var D = $('bD'), C = $('bX');
    function karta(n) {
        var z = Z[n], s = J.s[z[7]], L = el('div', 'b-ty'), T = el('div', 'b-tx'); pid.hidden = true;
        if (s) { var a = el('a'), i = el('img'); a.href = 'https://polona.pl/preview/' + s[2]; i.src = 'vlasnyky-scans/kn-' + z[7] + '.webp'; i.width = s[0]; i.height = s[1]; i.alt = 'Титульна сторінка: ' + z[1]; a.appendChild(i); L.appendChild(a); }
        else { var p = el('div', 'b-ar'); p.append(el('b', '', z[2]), el('span', '', [z[6], z[4]].filter(Boolean).join(' '))); L.append(p); }
        T.appendChild(el('p', 'rz', J.R[z[0]])); var h = el('h2', '', z[1]); h.id = 'bT'; T.appendChild(h);
        if (s || z[8]) { var k = el('p', 'ko'); k.innerHTML = s ? s[5] : z[8]; T.appendChild(k); }
        var l = el('dl'); function dd(x, y) { if (y) l.append(el('dt', '', x), el('dd', '', y)); }
        dd('У каталозі', z[2]); dd('Томів', z[3] || ''); dd('Рік', z[4]); dd('Надруковано', z[5]); T.appendChild(l);
        if (s) { var o = el('p', 'sk'); o.append((s[3] === z[4] ? 'На зображенні видання того самого року. ' : 'На зображенні інше видання: ' + s[4] + ', ' + s[3] + '. ')); var u = el('a', '', 'Гортати всю книжку на Polona'); u.href = 'https://polona.pl/preview/' + s[2]; o.appendChild(u); T.appendChild(o); }
        else T.appendChild(el('p', 'sk', 'Титульної сторінки ми не маємо, тож тут рядок із каталогу.'));
        var N = el('div', 'na'); [['Ліворуч на полиці', n - 1], ['Праворуч', n + 1]].forEach(function (q) { var b = el('button', '', q[0]); b.type = 'button'; b.disabled = q[1] < 0 || q[1] >= Z.length; b.onclick = function () { karta(q[1]); }; N.appendChild(b); }); T.appendChild(N);
        var x = el('button', 'zk', 'Закрити'); x.type = 'button'; x.onclick = function () { D.close(); };
        C.replaceChildren(L, T, x); if (!D.open) D.showModal(); D.scrollTop = 0;
        KN.forEach(function (a, i) { a.forEach(function (b) { b.classList.toggle('on', i === n); }); }); try { history.replaceState(null, '', '#knyha-' + (n + 1)); } catch (e) { }
    }
    D.addEventListener('click', function (e) { if (e.target === D) D.close(); });
    D.addEventListener('close', function () { KN.forEach(function (a) { a.forEach(function (b) { b.classList.remove('on'); }); }); try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { } });
    D.addEventListener('keydown', function (e) { var b = C.querySelectorAll('.na button'); if (e.key === 'ArrowLeft' && !b[0].disabled) b[0].click(); if (e.key === 'ArrowRight' && !b[1].disabled) b[1].click(); });
    [].forEach.call(document.querySelectorAll('.b-ob [data-n]'), function (b) { b.onclick = function () { karta(+b.dataset.n); }; });

    /* мапа */
    var NS = 'http://www.w3.org/2000/svg', PIDP = { 'Варшава': [0, -23, 'middle'], 'Вільно': [0, -18, 'middle'], 'Париж': [0, 29, 'middle'], 'Краків': [0, 27, 'middle'], 'Рим': [16, 5, 'start'], 'Львів': [0, 21, 'middle'], 'Лейпциг': [0, 23, 'middle'], 'Базель': [-10, 14, 'end'], 'Ліон': [-13, 5, 'end'], 'Антверпен': [-12, 1, 'end'], 'Кельн': [13, -6, 'start'], 'Відень': [0, 21, 'middle'], 'Чернігів': [0, -8, 'middle'], 'Почаїв': [7, 14, 'start'], 'Луцьк': [8, -2, 'start'], 'Бердичів': [8, 5, 'start'], 'Петербург': [-8, 5, 'end'], 'Лондон': [-8, 5, 'end'], 'Неаполь': [9, 5, 'start'], 'Венеція': [11, 5, 'start'], 'Амстердам': [-9, -3, 'end'], 'Гданськ': [0, -10, 'middle'], 'Познань': [0, -12, 'middle'] };
    function svg(t, o) { var e = document.createElementNS(NS, t); Object.keys(o).forEach(function (k) { e.setAttribute(k, o[k]); }); return e; }
    J.m.forEach(function (m) {
        var g = svg('g', { 'class': 'mi', tabindex: 0, role: 'button', 'aria-label': m[0] + ': ' + chy(m[1], 'назва', 'назви', 'назв') }); g.dataset.m = m[0];
        var r = 2.6 + Math.sqrt(m[1]) * 1.55; g.append(svg('circle', { cx: m[2], cy: m[3], r: Math.max(9, r), 'class': 'tr' }), svg('circle', { cx: m[2], cy: m[3], r: r.toFixed(1) }));
        var p = PIDP[m[0]]; if (p) { var t = svg('text', { x: m[2] + p[0], y: m[3] + p[1], 'text-anchor': p[2], 'class': m[1] > 23 && m[0] !== 'Ліон' && m[0] !== 'Антверпен' ? 've' : '' }); t.textContent = m[0]; g.appendChild(t); }
        g.append(function () { var t = svg('title', {}); t.textContent = m[0] + ', ' + m[1]; return t; }());
        function o() { st.m = st.m === m[0] ? '' : m[0]; filtr(); misto(); if (st.m) $('shafy').scrollIntoView({ behavior: tykho ? 'auto' : 'smooth' }); }
        g.onclick = o; g.onkeydown = function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); o(); } }; $('bM').appendChild(g);
        if (m[1] > 11) { var l = el('li'), b = el('button', '', m[0]); b.type = 'button'; b.dataset.m = m[0]; b.appendChild(el('span', '', m[1])); b.onclick = o; b.style.setProperty('--s', m[1] / J.m[0][1]); l.appendChild(b); $('bL').appendChild(l); }
    });
    var d = svg('g', { 'class': 'du' }); d.append(svg('path', { d: 'M' + J.d[0] + ' ' + (J.d[1] - 7) + 'l6 7-6 7-6-7z' })); var dt = svg('text', { x: J.d[0] + 10, y: J.d[1] + 4 }); dt.textContent = 'Дубровиця'; d.append(dt); $('bM').appendChild(d);
    function misto() { [].forEach.call(document.querySelectorAll('[data-m]'), function (e) { e.classList.toggle('on', e.dataset.m === st.m); }); }

    viky(); filtr();
    var q = new URLSearchParams(location.search).get('q'); if (q) { $('bQ').value = st.q = q; filtr(); }
    var h = (location.hash.match(/^#knyha-(\d+)$/) || [])[1]; if (h && Z[h - 1]) karta(h - 1);
})();
