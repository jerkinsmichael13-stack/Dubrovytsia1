/* «Якби ти тут учився»: записує відвідувача до списку 1798 або 1807 року й розсаджує клас. */
(function () {
    'use strict';
    var J = JSON.parse(document.getElementById('uJ').textContent), $ = function (i) { return document.getElementById(i); }, V = $('uV');
    if (!V) return;
    var CIFRY = { 1: 'Перший', 2: 'Другий', 3: 'Третій', 4: 'Четвертий' }, MIS = { 1: 'першому', 2: 'другому', 3: 'третьому', 4: 'четвертому' }, tykho = matchMedia('(prefers-reduced-motion: reduce)').matches;
    var st = { r: '1798', v: 13, i: '', k: '1', gl: '1', sus: null, hata: '', ves: null, d: 0, h: 7.5, oc: {}, is: null };
    function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
    function lit(n) { var a = n % 10, b = n % 100; return n + ' ' + (a === 1 && b !== 11 ? 'рік' : a > 1 && a < 5 && (b < 12 || b > 14) ? 'роки' : 'років'); }
    function chy(n, a, b, c) { var x = n % 10, y = n % 100; return n + ' ' + (x === 1 && y !== 11 ? a : x > 1 && x < 5 && (y < 12 || y > 14) ? b : c); }
    function U() { return J.u[st.r]; }
    function im() { return st.i || 'Ти'; }
    function hata(k) { return J.h.filter(function (h) { return h.k === k; })[0]; }

    /* клас за віком: де сиділо найбільше однолітків; коли таких немає, беремо найближчих */
    function vyznachyty() {
        var d = Math.min.apply(null, U().map(function (a) { return Math.abs(a.v - st.v); })), bl = U().filter(function (a) { return Math.abs(a.v - st.v) === d; }), l = {};
        bl.forEach(function (a) { l[a.k] = (l[a.k] || 0) + 1; });
        st.k = Object.keys(l).sort(function (a, b) { return l[b] - l[a] || a - b; })[0]; st.gl = st.k;
        var c = bl.filter(function (a) { return a.k === st.k; });
        st.sus = c[st.v * 7 % c.length]; st.ves = null; st.hata = st.sus.h || 'k'; st.rivnia = d;
        st.odno = d ? 0 : c.length; st.is = { n: 0, b: 0 }; st.oc = {};
    }

    /* аркуш */
    function arkush() {
        var t = $('uT'), T = U(), x = T.indexOf(st.sus), r98 = st.r === '1798', od = Math.max(0, Math.min(x - 2, T.length - 6));
        var g = r98 ? ['№', 'Ім’я та прізвище', 'Роки', 'Клас', 'Старанність', 'Письмо'] : ['№', 'Ім’я та прізвище', 'Роки'].concat(['Старанність'], Object.keys(st.sus.o).map(function (q) { return q.charAt(0).toUpperCase() + q.slice(1); }));
        t.caption.textContent = r98 ? 'Рапорт про учнів дубровицьких шкіл, 1798 рік. ' + hata(st.hata).t : 'Відомість про учнів, 1807 рік. ' + CIFRY[st.k] + ' клас';
        var h = el('tr'); g.forEach(function (q) { var c = el('th', '', q); c.scope = 'col'; h.appendChild(c); }); t.tHead.replaceChildren(h);
        var b = t.tBodies[0]; b.replaceChildren();
        T.slice(od, od + 6).filter(function (a) { return r98 ? a.h === st.sus.h : a.k === st.k; }).forEach(function (a) {
            b.appendChild(riad(r98 ? [a.n, a.i, a.v, a.k, /старанність/.test(a.z) ? 'посередня' : 'добра', /письмо/.test(a.z) ? 'посереднє' : 'добре'] : [nom(a), a.i, a.v, a.s].concat(Object.keys(a.o).map(function (q) { return a.o[q]; }))));
            if (a === st.sus) {
                var y = st.oc.y || '…';
                b.appendChild(riad((r98 ? ['', im(), st.v, st.k, y === '…' ? y : y === 'добре' ? 'добра' : 'посередня', y === 'слабо' ? 'посереднє' : y === 'посередньо' ? 'посереднє' : y] : ['', im(), st.v, y === '…' ? y : y === 'добре' ? 'добра' : 'посередня'].concat(Object.keys(a.o).map(function () { return y; }))), 'ty'));
            }
        });
        $('uTd').innerHTML = '';
        var p = $('uTd'), a = el('a', '', r98 ? 'Увесь список 1798 року' : 'Увесь рапорт 1807 року'); a.href = J.url[st.r];
        p.append('Твій рядок дописано, решта справжні. ' + (st.oc.y ? 'Оцінку поставлено за іспит. ' : 'Оцінка з’явиться після іспиту внизу. ')); p.appendChild(a);
    }
    function nom(a) { return U().filter(function (q) { return q.k === a.k && q.n <= a.n; }).length; }
    function riad(c, k) { var r = el('tr', k || ''); c.forEach(function (q) { r.appendChild(el('td', '', q)); }); return r; }

    function vyrok() {
        var p = $('uR'), kl = J.k[st.r][st.k], T = U(), max = Math.max.apply(null, T.map(function (a) { return a.v; })), min = Math.min.apply(null, T.map(function (a) { return a.v; })), t;
        if (st.v > max) t = 'Найстаршому учневі було ' + lit(max) + ', але тебе ми все одно візьмемо.';
        else if (st.v < min) t = 'Молодших за ' + min + ' років у списку немає. Підеш до найменших.';
        else if (!st.odno) t = 'Однолітків у тебе тут не було.';
        else t = 'Хлопців твого віку в цьому класі ' + st.odno + '.';
        p.replaceChildren(el('b', '', CIFRY[st.k] + ' клас. '), document.createTextNode(t + ' Поруч у списку ' + st.sus.i + ', ' + lit(st.sus.v) + '. ' + (kl.d.indexOf(' і ') > 0 ? 'Вчитимуть ' : 'Вчитиме ') + kl.d + '.'));
    }

    /* класна кімната */
    var TK = ['#8a5a3a', '#4f6d66', '#8d7440', '#7a4a52', '#5f7050', '#49608a', '#96613f'];
    function postat(a, n, ty) {
        var b = el('button', 'u-po' + (ty ? ' ty' : '')); b.type = 'button';
        b.style.setProperty('--m', (.66 + (Math.min(a.v, 23) - 6) / 17 * .4).toFixed(3));
        b.setAttribute('aria-label', a.i + ', ' + lit(a.v)); b.title = a.i + ', ' + lit(a.v);
        b.style.setProperty('--po', ty ? 'var(--u-ty)' : TK[(n * 5 + a.v) % TK.length]);
        b.innerHTML = '<svg viewBox="0 0 40 58" aria-hidden="true"><use href="#kh' + (n * 5 + a.v * 3 + (n >> 2)) % 8 + '"/></svg>';
        b.onclick = function () { vybraty(ty ? 'ty' : a); };
        b._a = ty ? 'ty' : a; return b;
    }
    function kimnata() {
        var K = $('uK'), kl = J.k[st.r][st.gl], T = U().filter(function (a) { return a.k === st.gl; }), L = [], n = 0;
        T.forEach(function (a) { L.push([a, 0]); if (a === st.sus && st.gl === st.k) L.push([{ i: im(), v: st.v }, 1]); });
        K.className = 'u-ki'; K.replaceChildren();
        var kf = el('div', 'u-kf'); kf.innerHTML = '<svg viewBox="0 0 120 112" aria-hidden="true"><use href="#kuch"/></svg>';
        kf.appendChild(el('span', '', kl.d)); K.appendChild(kf);
        var R = [[], [], [], [], [], []]; L.forEach(function (q, x) { R[Math.floor(x * 6 / L.length)].push(q); });
        var g = el('div', 'u-la');
        [0, 1].forEach(function (s) {
            var c = el('div', 'u-bik');
            [0, 1, 2].forEach(function (r) { var l = el('div', 'u-lava'); R[r * 2 + s].forEach(function (q) { l.appendChild(postat(q[0], n++, q[1])); }); c.appendChild(l); });
            g.appendChild(c);
        });
        K.appendChild(g);
        $('uKb').replaceChildren.apply($('uKb'), Object.keys(J.k[st.r]).map(function (k) {
            var b = el('button', '', CIFRY[k]); b.type = 'button'; b.setAttribute('aria-pressed', k === st.gl); b.onclick = function () { st.gl = k; st.ves = null; krok = 0; kimnata(); urok(); nauka(); }; return b;
        }));
        var v = T.map(function (a) { return a.v; });
        $('uKt').textContent = 'У ' + MIS[st.gl] + ' класі ' + chy(T.length, 'хлопець', 'хлопці', 'хлопців') + (st.gl === st.k ? ' і ти' : '') + '. Наймолодшому ' + lit(Math.min.apply(null, v)) + ', найстаршому ' + Math.max.apply(null, v) + '. ' + (kl.m ? kl.m + ' ' : '') + 'Натисни на будь-кого, щоб дізнатися, хто це.';
        vybraty(st.gl === st.k ? st.ves || st.sus : T[0]);
    }
    function vybraty(a) {
        var C = $('uC'); C.replaceChildren(); st.ves = a;
        [].forEach.call($('uK').querySelectorAll('.u-po'), function (b) { b.setAttribute('aria-pressed', b._a === a); });
        if (a === 'ty') {
            C.append(el('h3', '', st.i || 'Це ти'), el('p', '', lit(st.v) + ', ' + CIFRY[st.k].toLowerCase() + ' клас. Єдиний у цій кімнаті, кого тут не було.'));
            return;
        }
        C.append(el('h3', '', a.i)); if (a.p) C.appendChild(el('p', 'pl', 'У списку: ' + a.p));
        var h = a.h && hata(a.h), dl = el('dl'); function dd(x, y) { dl.append(el('dt', '', x), el('dd', '', y)); }
        dd('Вік', lit(a.v)); if (a === st.sus) dd('Місце', 'поруч з тобою');
        if (h) dd('Жив', h.t + (h.v === 'pi' ? ', Пінська' : h.v === 'vo' ? ', Волинська' : '')); if (h && h.v !== 'm') dd('Наглядав', h.d);
        if (a.b) dd('Син', a.b);
        if (a.w) dd('Звідки', a.w); if (a.s) dd('Старанність', a.s);
        if (a.o) Object.keys(a.o).forEach(function (q) { dd(q.charAt(0).toUpperCase() + q.slice(1), a.o[q]); });
        if (a.z) dd('Зауваги', a.z);
        C.appendChild(dl);
        if (a.d) { C.appendChild(el('h4', '', 'Ще про нього')); var u = el('ul'); a.d.forEach(function (q) { var l = el('li'); l.append(el('b', '', q[0] + ' '), document.createTextNode(q[1])); u.appendChild(l); }); C.appendChild(u); }
        var l = el('a', '', 'Знайти в списку всіх учнів'); l.href = 'piiary-uchni.html?q=' + encodeURIComponent(a.i.replace(/ ?\[\?\]/, '').split(' ').pop()); C.appendChild(l);
    }

    /* невивчений урок */
    var krok = 0;
    function urok() {
        var D = $('uU'), q = J.ur[krok]; D.replaceChildren();
        D.append(el('p', '', q[1]), el('blockquote', '', q[2]));
        var n = el('div', 'u-kn2');
        var a = el('button', '', 'Назад'), b = el('button', '', krok + 1 < J.ur.length ? 'Що далі' : 'Спочатку'); a.type = b.type = 'button'; a.disabled = !krok;
        a.onclick = function () { krok--; urok(); }; b.onclick = function () { krok = (krok + 1) % J.ur.length; urok(); };
        n.append(a, b, el('span', '', (krok + 1) + ' з ' + J.ur.length)); D.appendChild(n);
        $('uK').classList.toggle('kl', q[0] === 'kl' || q[0] === 'tr'); $('uK').classList.toggle('tr3', q[0] === 'tr');
        var P = $('uK').querySelectorAll('.u-po'); [].forEach.call(P, function (p, x) { p.classList.toggle('vs', x === 1 || x === Math.floor(P.length / 2) || x === P.length - 2); });
    }

    /* хати */
    var VUL = { m: 'При монастирі', x: 'Вулицю не названо', pi: 'Вулиця Пінська', vo: 'Вулиця Волинська' };
    function khaty() {
        var T = J.u['1798'], H = $('uH'), moia = st.r === '1798'; H.replaceChildren();
        $('uHt').textContent = moia ? 'Тебе поселимо там, де живе твій сусід за списком: ' + hata(st.hata).t.replace(/^Х/, 'х').replace(/^П/, 'п').replace(/^К/, 'к') + '.' : 'Рапорт 1807 року не каже, де хто жив. Тому ось хати з 1798-го, коли це записали.';
        Object.keys(VUL).forEach(function (v) {
            var g = el('div', 'u-vg'), r = el('div', 'u-vr'); g.append(el('h3', '', VUL[v]), r);
            J.h.filter(function (h) { return h.v === v; }).forEach(function (h) {
                var n = T.filter(function (a) { return a.h === h.k; }).length + (moia && h.k === st.hata ? 1 : 0), b = el('button', 'u-ht' + (h.k === st.hata && moia ? ' moia' : '') + (v === 'm' ? ' mur' : '')); b.type = 'button'; b.dataset.k = h.k;
                b.setAttribute('aria-label', h.t + ', хлопців: ' + n); b.setAttribute('aria-pressed', false);
                b.innerHTML = budynok(n, v === 'm', 7 + h.t.length * 131 + n * 17); b.appendChild(el('span', '', h.t)); b.onclick = function () { khata(h.k); }; r.appendChild(b);
            });
            H.appendChild(g);
        });
        khata(st.hata);
    }
    /* хата штрихом: зерно випадку стале, щоб рисунок не мінявся */
    function budynok(n, mur, zr) {
        var rd = mur && n > 6 ? 2 : 1, c = Math.ceil(n / rd), w = Math.max(84, c * 17 + 30), h = rd * 26 + 20, dh = mur ? 30 : 44, x0 = (w - c * 17) / 2, H = dh + h, o = '', f = '', z = zr || 7, k = mur ? 11 : 15;
        function R(a, b) { z = (z * 16807) % 2147483647; return a + (b - a) * z / 2147483647; }
        function t(v) { return v.toFixed(1); }
        function L(a, b, q, d, s) { var m = (a + q) / 2, u = (b + d) / 2, l = Math.hypot(q - a, d - b) || 1, nx = -(d - b) / l, ny = (q - a) / l, v = R(-.5, .5); o += 'M' + t(a) + ' ' + t(b) + 'Q' + t(m + nx * (v + s)) + ' ' + t(u + ny * (v + s)) + ' ' + t(q) + ' ' + t(d) + 'Q' + t(m + nx * (v - s)) + ' ' + t(u + ny * (v - s)) + ' ' + t(a) + ' ' + t(b) + 'Z'; }
        var i, y, x, e, dk = function (p) { return k * (1 - p); };
        f += '<path class="st" d="M7 ' + dh + 'H' + (w - 7) + 'V' + H + 'H7z"/>';
        if (mur) { for (i = 0; i < w / 5; i++) { x = R(9, w - 24); y = R(dh + 6, H - 3); L(x, y, x + R(5, 16), y, .5); } L(5, dh + 2.5, w - 5, dh + 2.5, .8); L(5, dh + 5, w - 5, dh + 5, .5); if (rd > 1) L(7, dh + 33, w - 7, dh + 33, .7); }
        else for (y = dh + 5; y < H; y += 6) { x = 5; while (x < w - 6) { e = Math.min(w - 5, x + R(22, 60)); L(x, y + R(-.3, .3), e, y + R(-.3, .3), .8); x = e + R(0, 3); } for (i = 0; i < 2; i++) f += '<circle class="ko" cx="' + (i ? w - 5.5 : 5.5) + '" cy="' + (y - 3) + '" r="2.7"/>'; }
        L(7, dh, 7, H, .9); L(w - 7, dh, w - 7, H, 1.3); L(3, H, w - 2, H, 1.3); for (i = 0; i < 6; i++) { x = R(0, w - 20); L(x, H + R(1.5, 4), x + R(10, 26), H + R(1.5, 4), .5); }
        f += '<path class="da" d="M0 ' + (dh + 3) + 'L' + k + ' 6H' + (w - k) + 'L' + w + ' ' + (dh + 3) + 'z"/>';
        if (mur) for (y = 10; y < dh + 2; y += 4) { e = dk((y - 6) / (dh - 3)); L(e, y, w - e, y, .55); for (x = e + R(2, 7); x < w - e - 2; x += R(5, 10)) L(x, y - 4, x, y, .45); }
        else { for (i = 0; i < w * 2.6; i++) { var p = R(-.06, .84), q = Math.min(1.04, p + R(.14, .26)); p = Math.max(0, p); var s = R(-1, 1); L(w / 2 + s * (w / 2 - dk(p)), 6 + p * (dh - 3), w / 2 + s * (w / 2 - dk(q)), 6 + q * (dh - 3), .3 + .4 * (s > 0) + .3 * p); } for (x = 1; x < w; x += 2.6) L(x, dh + 1, x + R(-.6, .6), dh + R(4, 7), .6); for (x = k + 5; x < w - k - 3; x += 9) { L(x - 3, 8.500, x + 3, 1.500, .7); L(x + 3, 8.500, x - 3, 1.500, .7); } }
        L(0, dh + 3, k, 6, .9); L(w, dh + 3, w - k, 6, 1.2); L(k - 1, 6, w - k + 1, 6, 1.2); L(0, dh + 3, w, dh + 3, 1.1);
        for (i = 0; i < n; i++) { x = x0 + i % c * 17 + 3.5; y = dh + 12 + Math.floor(i / c) * 26; f += '<rect class="vk" x="' + x + '" y="' + y + '" width="10" height="13"/>'; L(x - 1, y, x + 11, y, .7); L(x - 1.5, y + 13.500, x + 11.5, y + 13.500, .9); L(x, y, x, y + 13, .6); L(x + 10, y, x + 10, y + 13, .7); L(x + 5, y, x + 5, y + 13, .45); L(x, y + 5.500, x + 10, y + 5.500, .4); }
        return '<svg viewBox="0 0 ' + w + ' ' + (H + 5) + '" style="width:' + w * 1.15 + 'px" aria-hidden="true">' + f + '<path class="gi" d="' + o + '"/></svg>';
    }
    function khata(k) {
        var h = hata(k), D = $('uHd'), T = J.u['1798'].filter(function (a) { return a.h === k; }), o = el('ol');
        [].forEach.call($('uH').querySelectorAll('.u-ht'), function (b) { b.setAttribute('aria-pressed', b.dataset.k === k); });
        T.forEach(function (a) { var l = el('li'); l.append(el('b', '', a.i), el('span', '', lit(a.v) + ', ' + a.k + ' клас')); o.appendChild(l); });
        if (st.r === '1798' && k === st.hata) { var l = el('li', 'ty'); l.append(el('b', '', im()), el('span', '', lit(st.v) + ', ' + st.k + ' клас')); o.appendChild(l); }
        D.replaceChildren(el('h3', '', h.t), el('p', '', (h.v === 'pi' || h.v === 'vo' ? VUL[h.v] + '. ' : '') + (h.d.indexOf(' і ') > 0 ? 'Наглядають ' : 'Наглядає ') + h.d + '.'), o);
    }

    /* день */
    var hra = 0;
    function hhmm(h) { var m = Math.round(h * 60); return Math.floor(m / 60) + ':' + ('0' + m % 60).slice(-2); }
    var CHOV = ''; for (var c = 0; c < 26; c++) CHOV += '<g transform="translate(' + (10 + (c * 137.5 + c * c * 11) % 382).toFixed(0) + ' ' + (177 + c * 1.72).toFixed(0) + ') scale(' + (.45 + c / 34).toFixed(2) + ')"><path d="M-11 -1.500Q-6 1 0 1T12 -2.500Q9 4 5 5H-5Q-9 4-11-1.500Z" fill="#0c1216"/><path d="M-3 1V-5q0-2.500 1.500-2.500T0-5V1Z" fill="#0c1216"/><circle cx="7" cy="-3" r="7" fill="#ffb84a" opacity=".22"/><circle cx="7" cy="-3" r="2" fill="#ffd98a"/></g>';
    var PRO = ''; for (var c = 0; c < 24; c++) { var a0 = c * Math.PI / 12, r0 = c % 2 ? 24 : 31, C0 = Math.cos(a0), S0 = Math.sin(a0); PRO += 'M' + (17 * C0 - .8 * S0).toFixed(1) + ' ' + (17 * S0 + .8 * C0).toFixed(1) + 'L' + (r0 * C0).toFixed(1) + ' ' + (r0 * S0).toFixed(1) + 'L' + (17 * C0 + .8 * S0).toFixed(1) + ' ' + (17 * S0 - .8 * C0).toFixed(1) + 'Z'; }
    $('uW').innerHTML = '<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice"><rect id="wN" width="400" height="172"/><g id="wS"><path d="' + PRO + '" fill="#2a2018" opacity=".75"/><circle r="14" fill="#f7e2a0" stroke="#2a2018" stroke-width="1.3"/></g><path d="M0 172v-13q40-9 85-5t95-3 96 4 124-6v23z" id="wB"/><rect id="wR" y="171" width="400" height="80"/><g id="wC">' + CHOV + '</g><path d="M0 231q90-9 190-2t210-5v76H0z" id="wL"/><image href="vlasnyky-scans/hr-vikno.webp" width="400" height="300"/></svg><i class="ra"></i><i class="sv"></i>';
    function mix(a, b, t) { return 'rgb(' + a.map(function (q, i) { return Math.round(q + (b[i] - q) * t); }).join(',') + ')'; }
    function nebo(h) {
        var s = Math.max(0, Math.min(1, h < 12 ? (h - 5.8) / 1.7 : (19.6 - h) / 1.9)), z = Math.max(0, 1 - Math.abs(s - .5) * 2);
        $('wN').style.fill = mix([20, 29, 44], z > 0 && s < .5 ? [170, 120, 100] : [205, 214, 200], s < .5 ? s * 1.6 : s);
        $('wB').style.fill = mix([15, 21, 25], [172, 180, 144], s); $('wR').style.fill = mix([27, 38, 54], [168, 194, 190], s); $('wL').style.fill = mix([10, 15, 14], [190, 188, 142], s);
        var t = (h - 6) / 13; $('wS').setAttribute('transform', 'translate(' + (30 + 340 * t).toFixed(1) + ' ' + (172 - Math.sin(Math.PI * Math.max(0, Math.min(1, t))) * 130 + (t < 0 || t > 1 ? 40 : 0)).toFixed(1) + ')'); $('wS').style.opacity = t < 0 || t > 1 ? 0 : 1;
        $('wC').style.opacity = h > 18.5 ? Math.min(1, (h - 18.5) / 1.5) : 0; $('uW').classList.toggle('nich', s < .45);
    }
    function den(h) {
        var X = J.den[st.d]; st.h = h; $('uD').value = h; $('uDh').textContent = hhmm(h); nebo(h);
        $('uD').setAttribute('aria-valuetext', hhmm(h));
        var n = X.findIndex(function (q) { return h >= q[0] && h < q[1]; }); if (n < 0) n = X.length - 1; if (n === den.n && st.d === den.d) return; den.n = n; den.d = st.d;
        var q = X[n]; $('uDx').replaceChildren(el('h3', '', q[2]), el('p', '', q[3])); $('uDq').replaceChildren();
        if (q[4]) { var b = el('blockquote', '', q[4][0]), a = el('a', '', q[4][2]); a.href = q[4][1]; $('uDq').append(b, a); }
        [].forEach.call($('uDl').children, function (c, x) { c.classList.toggle('on', x === n); });
    }
    function smuha() {
        var L = $('uDl'), a = 5.5, b = 21.25; L.replaceChildren();
        J.den[st.d].forEach(function (q) { var i = el('i'); i.style.left = (q[0] - a) / (b - a) * 100 + '%'; i.style.width = (Math.min(q[1], b) - q[0]) / (b - a) * 100 + '%'; L.appendChild(i); });
        den.n = -1;
    }
    function stop() { clearInterval(hra); hra = 0; $('uDp').textContent = 'Прожити день'; }
    $('uD').oninput = function () { stop(); den(+this.value); };
    $('uDp').onclick = function () {
        if (hra) { stop(); return; }
        var X = J.den[st.d], n = 0; this.textContent = 'Зупинити';
        if (tykho) { den(X[0][0]); hra = setInterval(function () { n++; if (n >= X.length) stop(); else den(X[n][0]); }, 5000); return; }
        var h = 5.5; den(h); hra = setInterval(function () { h += .02; if (h >= 21.25) { den(21.25); stop(); } else den(h); }, 60);
    };
    [].forEach.call($('uDb').children, function (b) { b.onclick = function () { stop(); st.d = +b.dataset.d; [].forEach.call($('uDb').children, function (q) { q.setAttribute('aria-pressed', q === b); }); smuha(); den(st.d ? 13 : 7.5); }; });

    /* предмети й іспит */
    function nauka() {
        var kl = J.k[st.r][st.gl]; $('uNt').textContent = CIFRY[st.gl] + ' клас, ' + st.r + ' рік. ' + (st.r === '1798' ? 'Окремо охочі вчили французьку, німецьку й малювання.' : 'Оцінки ставили саме за ці предмети.');
        $('uN').replaceChildren.apply($('uN'), kl.p.map(function (q) { return el('li', '', q); }));
        ispyt();
    }
    function ispyt() {
        var D = $('uE'), P = J.is[+st.k >= (st.r === '1807' ? 3 : 2) ? 'b' : 'a']; D.replaceChildren();
        var I = st.is;
        if (I.n < P.length) {
            var q = P[I.n], g = el('div', 'u-va'), v = el('div', 'u-vi2'); v.setAttribute('role', 'status');
            D.append(el('h3', '', 'Іспит: ' + q[0].toLowerCase()), el('p', 'pyt', q[1]), g, v);
            if (!I.n) v.appendChild(el('p', '', 'П’ять питань за ' + CIFRY[st.k].toLowerCase() + ' клас. Оцінка потрапить до твого рядка у списку.'));
            q[2].forEach(function (o, x) {
                var b = el('button', '', o); b.type = 'button'; g.appendChild(b);
                b.onclick = function () {
                    var ok = x === q[3]; if (ok) I.b++;
                    [].forEach.call(g.children, function (c, y) { c.disabled = true; if (y === q[3]) c.className = 'ok'; else if (y === x) c.className = 'ni'; });
                    var p = el('p'); v.replaceChildren(); p.innerHTML = (ok ? 'Так. ' : 'Ні. ') + q[4]; var d = el('button', 'go', I.n + 1 < P.length ? 'Наступне' : 'Почути вирок'); d.type = 'button'; d.onclick = function () { I.n++; ispyt(); (D.querySelector('button') || D).focus({ preventScroll: true }); }; v.append(p, d); d.focus({ preventScroll: true });
                };
            });
            D.appendChild(el('span', 'nn', (I.n + 1) + ' з ' + P.length)); return;
        }
        st.oc.y = I.b >= 4 ? 'добре' : I.b === 3 ? 'посередньо' : 'слабо'; arkush();
        var z = I.b === 5 ? 1 : I.b >= 3 ? 0 : 2, N = J.na[z], s = el('div', 'nag');
        if (z === 1) s.innerHTML = '<svg viewBox="0 0 120 130" aria-hidden="true"><use href="#kmed"/></svg>';
        if (z === 0) s.innerHTML = '<svg viewBox="0 0 120 130" aria-hidden="true"><use href="#khru"/></svg>';
        var q2 = el('blockquote', '', N[0]), a = el('a', '', 'Лукаш Голембйовський'), b2 = el('button', 'go', 'Скласти ще раз'); a.href = N[1]; b2.type = 'button'; b2.onclick = function () { st.is = { n: 0, b: 0 }; ispyt(); };
        D.append(el('h3', '', ['Груша від візитатора', 'Медаль на блакитній стрічці', 'Навколішки'][z]), s, el('p', '', 'Правильних відповідей: ' + I.b + '. У списку тепер стоїть «' + st.oc.y + '».'), q2, a, b2);
    }

    function vse() { vyznachyty(); V.dataset.rik = st.r; $('uO').textContent = st.v; vyrok(); arkush(); krok = 0; kimnata(); urok(); khaty(); nauka(); }
    [].forEach.call(document.querySelectorAll('#uF [data-r]'), function (b) { b.onclick = function () { st.r = b.dataset.r; [].forEach.call(document.querySelectorAll('#uF [data-r]'), function (q) { q.setAttribute('aria-pressed', q === b); }); vse(); }; });
    $('uA').oninput = function () { st.v = +this.value; vse(); };
    $('uI').oninput = function () { st.i = this.value.trim(); arkush(); if (st.r === '1798') khata(st.hata); var t = document.querySelector('.u-po.ty'); if (t) { t.title = im() + ', ' + lit(st.v); t.setAttribute('aria-label', t.title); } };
    $('uF').onsubmit = function (e) { e.preventDefault(); $('klas').scrollIntoView({ behavior: tykho ? 'auto' : 'smooth' }); };
    st.v = +$('uA').value || 13; st.i = $('uI').value.trim();
    vse(); smuha(); den(7.5);
})();
