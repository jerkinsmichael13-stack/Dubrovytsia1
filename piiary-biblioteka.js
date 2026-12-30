/* «Бібліотека»: 740 назв каталогу 1805 року на полицях. Дані: piiary-biblioteka-dani.js. */
(function () {
    'use strict';
    var J = window.BIBL, $ = function (i) { return document.getElementById(i); }, K = $('bK'); if (!J || !K) return;
    var Z = J.z, st = { q: '', v: 0, m: '' }, NI = [], tykho = matchMedia('(prefers-reduced-motion: reduce)').matches;
    function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
    function chy(n, a, b, c) { var x = n % 10, y = n % 100; return n + ' ' + (x === 1 && y !== 11 ? a : x > 1 && x < 5 && (y < 12 || y > 14) ? b : c); }
    function rnd(n, k) { var x = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); }
    function hol(s) { return (s || '').toLowerCase().replace(/[’'ʼ]/g, '').normalize('NFD').replace(/[\u0300-\u0305\u0307\u0309-\u036f]/g, '').normalize('NFC').replace(/ł/g, 'l').replace(/ſ/g, 's'); }
    var VIKY = [['XVI століття', 1500, 1599], ['XVII', 1600, 1699], ['XVIII', 1700, 1799], ['1800–1804', 1800, 1810]];
    var FARBY = { d: ['#e6d8b4', '#dccba2', '#eee2c4', '#d2ba8c', '#c9a273'], n: ['#c99a6b', '#b98a63', '#d3ae80', '#c98672', '#a5b08a', '#dccba2'], p: ['#cf8f7a', '#a9b894', '#a3b6bc', '#d3ae80', '#c99a6b', '#c8a0a4'] };
    var POL = 4, vid = 0, RZ = false;      // відкрита шафа; RZ — показуємо знайдене

    /* корінець штрихом. Повертає розмітку однієї книжки шириною w і висотою h, що стоїть на y=0 */
    function skilky(n) { var z = Z[n], t = z[3] || 1; return t > 9 ? 17 : t > 3 ? 19 : t > 1 ? 21 : skoroch(z[2], 16).length < z[2].trim().length ? 28 + Math.round(rnd(n, 1) * 7) : 20 + Math.round(rnd(n, 1) * 8); }
    function vysota(n) { var z = Z[n], b = z[3] > 9 || z[0] === 0 || z[0] === 1 || z[0] === 3 ? 144 : 126; return b + Math.round(rnd(n, 2) * 25); }
    function skoroch(t, m) { t = t.replace(/\s+/g, ' ').trim(); if (t.length <= m) return t; var k = t.indexOf(' ', m); if (k < 0) k = t.length; var i = t.lastIndexOf(' ', m), c = k - m <= 2 ? t.slice(0, k) : i > 3 ? t.slice(0, i) : t.slice(0, Math.min(k, m + 5)); return c.replace(/[\s,.;:]+$/, '').replace(/\s(?:\S|de|do|na|ou|in|et|la|le|les|ad|sive|seu|per|ex|po|tak|przez|pro)$/i, ''); }
    function korin(n, x, i, w, h) {
        var z = Z[n], r = +z[4] || 1750, P = z[0] >= 24 ? FARBY.p : r < 1700 ? FARBY.d : FARBY.n, c = P[Math.floor(rnd(n, 3) * P.length)], hr = '', kr = '', k = x, j, u, t = z[3] || 1;
        var R = function (q) { return (rnd(n * 7 + i, q) - .5); };
        hr += 'M' + (k + w - 2.4) + ' ' + (4 - h) + 'V-3' + 'M' + (k + 2.2) + ' ' + (9 - h) + 'V' + (h * -.6);
        var B = w > 22 || r < 1700 ? [.07, .17, .86, .94] : [.12, .84, .93]; B.forEach(function (q) { u = -h * q; kr += 'M' + (k + .5) + ' ' + u.toFixed(1) + 'q' + w / 2 + ' ' + 1.6 + ' ' + (w - 1) + ' 0m0 2.600q' + -w / 2 + ' 1.600 ' + -(w - 1) + ' 0'; });
        var o = '<path fill="' + c + '" d="M' + k + ' 0V' + (3 - h) + 'q' + w / 2 + ' -4 ' + w + ' 0V0Z"/><path class="t1" d="' + hr + '"/><path class="t2" d="' + kr + 'M' + k + ' 0V' + (3 - h) + 'q' + w / 2 + ' -4 ' + w + ' 0"/><path class="t3" d="M' + (k + w) + ' ' + (3 - h) + 'V0"/>';
        var y0 = -h * B[B.length - 2] + 6, y1 = -h * B[0] - 4, dl = B.length === 4 ? [-h * .86 + 6, -h * .17 - 3] : [-h * .84 + 6, -h * .12 - 3], d = dl[1] - dl[0], f = Math.min(12.5, Math.max(10.5, w * .54)), T = z[2].replace(/\s+/g, ' ').trim(), m = Math.floor(d / (f * .46)), A = [skoroch(T, m)];
        if (w > 27 && A[0].length < T.length) { f = 11; m = Math.floor(d / (f * .46)); A = [skoroch(T, m)]; var ost = T.slice(T.indexOf(A[0]) + A[0].length).replace(/^[\s,.;:]+/, ''), dr = ost && skoroch(ost, m); if (dr) A.push(dr); }
        A.forEach(function (q, i) { var len = q.length * f * .46; o += '<text x="' + (-dl[1]).toFixed(1) + '" y="' + (k + w / 2 + f * .3 + (A.length > 1 ? (i ? .56 : -.52) * f : 0) - 1).toFixed(1) + '" transform="rotate(-90)" font-size="' + f + '"' + (len > d * .92 ? ' textLength="' + (d - 2).toFixed(0) + '" lengthAdjust="spacingAndGlyphs"' : '') + '>' + esc(q) + '</text>'; });
        if (t > 1) o += '<text class="nr" x="' + (k + w / 2) + '" y="' + (-h * (B.length === 4 ? .07 : .02) - 2).toFixed(1) + '" font-size="' + (i > 8 ? 9 : 11) + '">' + (i + 1) + '</text>';
        return o;
    }
    function esc(t) { return t.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
    function hlobus(x) { return '<path class="t2" fill="none" d="M' + (x + 14) + ' 0h32m-16 0v-16"/><circle cx="' + (x + 30) + '" cy="-42" r="26" fill="#cfd8cc" stroke="#2a2018" stroke-width="1.6"/><path class="t2" d="M' + (x + 4) + ' -42q26 10 52 0M' + (x + 9) + ' -57q21 7 42 0M' + (x + 9) + ' -27q21 7 42 0M' + (x + 30) + ' -68q-20 26 0 52M' + (x + 30) + ' -68q20 26 0 52M' + (x + 30) + ' -68v52"/><path class="t1" d="M' + (x + 40) + ' -20l12 -9M' + (x + 42) + ' -25l12 -12M' + (x + 44) + ' -31l11 -11"/>'; }

    /* полиці: розставляє книжки зі списку a, повертає ряди */
    function rozstav(a, W) {
        var L = [], cur = { b: [], l: [], x: 10 }, r = -1, kin = 0;
        function novyi() { L.push(cur); cur = { b: [], l: [], x: 10 }; kin = 0; }
        a.forEach(function (n) {
            var z = Z[n], t = z[3] || 1, gl = /Глобуси/.test(z[1]), w = gl ? 62 : skilky(n), i;
            if (z[0] !== r) {
                r = z[0]; var lw = J.r[r].length * 8.4 + 26, x = Math.max(cur.x + (cur.b.length ? 12 : 0), kin + 10);
                if (x + Math.max(lw, w) > W - 8) { novyi(); x = 10; } cur.x = x; cur.l.push([x, lw, J.r[r], J.R[r]]); kin = x + lw;
            }
            if (gl) { for (i = 0; i < 2; i++) { if (cur.x + 62 > W - 8) novyi(); cur.b.push([n, cur.x, i, 62, 70, 1]); cur.x += 64; } return; }
            for (i = 0; i < t; i++) { if (cur.x + w > W - 6) novyi(); cur.b.push([n, cur.x, i, w, vysota(n), 0]); cur.x += w + (i === t - 1 ? 1.4 : .4); }
        });
        novyi(); return L.filter(function (q) { return q.b.length || q.l.length; });
    }
    var RV = 214, BOK = 18;
    function shafa(a, nazva) {
        var vuz = K.clientWidth < 700, W0 = K.clientWidth, sum = 0; a.forEach(function (n) { sum += (Z[n][3] || 1) * skilky(n) + 3; });
        var W = vuz ? Math.max(W0, Math.ceil(sum / 3) + 220) : sum < W0 * .8 ? Math.max(Math.min(W0, 420), sum + 90) : W0, L = rozstav(a, W - BOK * 2), H = 40 + L.length * RV + 16, o = '', zr = 5;
        function r() { zr = (zr * 16807) % 2147483647; return zr / 2147483647; }
        o += '<defs><pattern id="bGl" width="5.500" height="5.500" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><path d="M0 1H5.500" stroke="#2a2018" stroke-width="1.15"/></pattern><linearGradient id="bGm" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".42" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity=".18"/></linearGradient><mask id="bMa" maskContentUnits="objectBoundingBox"><path fill="url(#bGm)" d="M0 0H1V1H0Z"/></mask></defs>';
        function dosh(x, y, w, h, k) { var d = '', q, v; if (w > h) for (q = y + 3; q < y + h - 1; q += 3.4) { v = x + r() * 60; while (v < x + w - 20) { var l = 40 + r() * 170; d += 'M' + v.toFixed(0) + ' ' + q.toFixed(1) + 'q' + (l / 2).toFixed(0) + ' ' + (r() * 1.6 - .8).toFixed(1) + ' ' + Math.min(l, x + w - v - 3).toFixed(0) + ' 0'; v += l + 14 + r() * 80; } } else for (q = x + 3; q < x + w - 1; q += 3.4) { v = y + r() * 60; while (v < y + h - 20) { l = 40 + r() * 170; d += 'M' + q.toFixed(1) + ' ' + v.toFixed(0) + 'q' + (r() * 1.6 - .8).toFixed(1) + ' ' + (l / 2).toFixed(0) + ' 0 ' + Math.min(l, y + h - v - 3).toFixed(0); v += l + 14 + r() * 80; } } return '<path class="ya" d="M' + x + ' ' + y + 'h' + w + 'v' + h + 'h' + -w + 'z"/><path class="t0" d="' + d + '"/><path class="t2" d="M' + x + ' ' + y + 'h' + w + 'v' + h + 'h' + -w + 'z"/>'; }
        o += '<path class="nu" d="M' + BOK + ' 30H' + (W - BOK) + 'V' + (H - 10) + 'H' + BOK + 'Z"/>';
        L.forEach(function (q, i) { o += '<path fill="url(#bGl)" mask="url(#bMa)" d="M' + BOK + ' ' + (40 + i * RV) + 'H' + (W - BOK) + 'v' + (RV - 28) + 'H' + BOK + 'Z"/>'; });
        L.forEach(function (q, i) {
            var y = 40 + (i + 1) * RV - 28; o += dosh(BOK, y, W - BOK * 2, 26); o += '<path class="t3" d="M' + BOK + ' ' + (y + 26) + 'H' + (W - BOK) + '"/>';
            q.l.forEach(function (l) { o += '<g class="ta"><title>' + esc(l[3]) + '</title><path d="M' + (BOK + l[0]) + ' ' + (y + 4) + 'h' + (l[1] - 10) + 'v18h' + -(l[1] - 10) + 'z"/><text x="' + (BOK + l[0] + (l[1] - 10) / 2) + '" y="' + (y + 18) + '">' + esc(l[2]) + '</text></g>'; });
            var p = -1; o += '<g transform="translate(' + BOK + ' ' + y + ')">';
            q.b.forEach(function (b) { if (b[0] !== p) { if (p >= 0) o += '</g></g>'; p = b[0]; var z = Z[p]; o += '<g class="kn' + (z[7] ? ' sk' : '') + '" data-n="' + p + '" tabindex="0" role="button" aria-label="' + esc(z[1] + (z[4] ? ', ' + z[4] : '')).replace(/"/g, '&quot;') + '"><g>' + (z[7] ? '<path class="zk" d="M' + (b[1] + b[3] / 2 - 3.500) + ' ' + (4 - b[4]) + 'v-15h7v15l-3.500 -3z"/>' : ''); } o += b[5] ? hlobus(b[1]) : korin(b[0], b[1], b[2], b[3], b[4]); });
            o += (p >= 0 ? '</g></g>' : '') + '</g>';
        });
        o += dosh(0, 26, BOK, H - 30) + dosh(W - BOK, 26, BOK, H - 30) + dosh(0, H - 14, W, 14) + dosh(0, 14, W, 16) + dosh(0, 2, W, 12) + '<path class="t3" d="M0 14H' + W + 'M0 ' + H + 'H' + W + 'M' + W + ' 2V' + H + '"/>';
        K.innerHTML = '<svg width="' + W + '" height="' + (H + 2) + '" viewBox="0 0 ' + W + ' ' + (H + 2) + '" role="group" aria-label="' + nazva + '">' + o + '</svg>'; K.scrollLeft = 0; K.dataset.w = K.clientWidth;
    }
    function maliui() {
        if (RZ) { var a = []; Z.forEach(function (z, n) { if (!NI[n]) a.push(n); }); if (a.length) shafa(a, 'Знайдені книжки'); else K.innerHTML = ''; }
        else { var s = J.sh[vid], c = []; Z.forEach(function (z, n) { if (z[0] >= s[1] && z[0] < s[2]) c.push(n); }); shafa(c, s[0]); }
        [].forEach.call(document.querySelectorAll('[data-sh]'), function (b) { b.setAttribute('aria-pressed', !RZ && +b.dataset.sh === vid); });
        K.classList.toggle('por', !K.firstChild);
    }
    [].forEach.call(document.querySelectorAll('[data-sh]'), function (b) { b.onclick = function () { vid = +b.dataset.sh; st = { q: '', v: 0, m: '' }; $('bQ').value = ''; viky(); filtr(); misto(); if (b.closest('.b-ki2')) $('shafy').scrollIntoView({ behavior: tykho ? 'auto' : 'smooth' }); }; });
    K.addEventListener('click', function (e) { var b = e.target.closest('.kn'); if (b) karta(+b.dataset.n); });
    K.addEventListener('keydown', function (e) { var b = e.target.closest('.kn'); if (!b) return; if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); karta(+b.dataset.n); } var q = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (q) { e.preventDefault(); var A = [].slice.call(K.querySelectorAll('.kn')), c = A[A.indexOf(b) + q]; if (c) c.focus(); } });
    var rt = 0; addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { if (Math.abs(K.clientWidth - K.dataset.w) > 12) maliui(); }, 180); });
    var pid = el('div', 'b-pi'); pid.hidden = true; document.body.appendChild(pid);
    K.addEventListener('pointerover', function (e) {
        var b = e.target.closest('.kn'); if (!b || e.pointerType === 'touch') { pid.hidden = true; return; }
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
        var c = 0, t = 0, ye = !!(st.q || st.v || st.m); Z.forEach(function (z, n) { var o = !ye || pasuie(n); if (o) { c++; t += z[3]; } NI[n] = !o; });
        RZ = ye; maliui(); var S = $('bS'); S.replaceChildren();
        if (!ye) { var s = J.sh[vid], k = 0, v = 0; Z.forEach(function (z) { if (z[0] >= s[1] && z[0] < s[2]) { k++; v += z[3]; } }); S.append(el('b', '', s[0]), ' ' + chy(k, 'назва', 'назви', 'назв') + ', ' + chy(v, 'том', 'томи', 'томів') + '. Червона закладка стирчить із тих книжок, де є справжня титульна сторінка.'); }
        else {
            S.append(el('b', '', c ? 'Знайдено' : 'Такої книжки в каталозі немає'), c ? ' ' + chy(c, 'назву', 'назви', 'назв') + ', ' + chy(t, 'том', 'томи', 'томів') + (st.m ? '. Місто: ' + st.m : '') + '.' : '');
            var x = el('button', 'x', 'Повернутися до шаф'); x.type = 'button'; x.onclick = function () { st = { q: '', v: 0, m: '' }; $('bQ').value = ''; viky(); filtr(); misto(); }; S.append(x);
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
        var N = el('div', 'na'); [['Попередня книжка', n - 1], ['Наступна', n + 1]].forEach(function (q) { var b = el('button', '', q[0]); b.type = 'button'; b.disabled = q[1] < 0 || q[1] >= Z.length; b.onclick = function () { karta(q[1]); }; N.appendChild(b); }); T.appendChild(N);
        var x = el('button', 'zk', 'Закрити'); x.type = 'button'; x.onclick = function () { D.close(); };
        C.replaceChildren(L, T, x); if (!D.open) D.showModal(); D.scrollTop = 0;
        [].forEach.call(K.querySelectorAll('.kn'), function (b) { b.classList.toggle('on', +b.dataset.n === n); }); try { history.replaceState(null, '', '#knyha-' + (n + 1)); } catch (e) { }
    }
    D.addEventListener('click', function (e) { if (e.target === D) D.close(); });
    D.addEventListener('close', function () { [].forEach.call(K.querySelectorAll('.kn.on'), function (b) { b.classList.remove('on'); }); try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { } });
    D.addEventListener('keydown', function (e) { var b = C.querySelectorAll('.na button'); if (e.key === 'ArrowLeft' && !b[0].disabled) b[0].click(); if (e.key === 'ArrowRight' && !b[1].disabled) b[1].click(); });
    [].forEach.call(document.querySelectorAll('.b-ob [data-n]'), function (b) { b.onclick = function () { karta(+b.dataset.n); }; });

    /* добірки: одна відкрита */
    var DB = [].slice.call(document.querySelectorAll('.b-do')), DK = [].slice.call(document.querySelectorAll('#bN button'));
    function dobirka(i, f) { DB.forEach(function (d, j) { d.hidden = j !== i; }); DK.forEach(function (b, j) { b.setAttribute('aria-selected', j === i); b.tabIndex = j === i ? 0 : -1; if (j === i && f) b.focus(); }); }
    DK.forEach(function (b, i) { b.onclick = function () { dobirka(i); }; b.onkeydown = function (e) { var q = /Down|Right/.test(e.key) ? 1 : /Up|Left/.test(e.key) ? -1 : 0; if (/^Arrow/.test(e.key)) { e.preventDefault(); dobirka((i + q + DK.length) % DK.length, true); } }; });
    var d0 = DB.findIndex(function (d) { return '#' + d.id === location.hash; }); dobirka(d0 < 0 ? 1 : d0); document.querySelector('.b-ob').classList.add('js');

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
