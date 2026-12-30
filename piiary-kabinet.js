/* «Фізичний кабінет»: десять дослідів і реєстр. Розрахунки спрощені, але числа справжні. */
(function () {
  var A = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)) }, DU = Math.PI / 180;
  var ch = function (n, d) { return n.toFixed(d || 0).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, ' ') };
  function dosl(k) {
    var r = document.querySelector('[data-d="' + k + '"]'); if (!r) return null;
    var o = { r: r, v: r.querySelector('.f-v'), n: function (x) { return r.querySelector('[data-n="' + x + '"]') }, k: function (x) { return A('[data-k="' + x + '"]', r) } };
    o.kaz = function (t) { if (o.v.textContent !== t) o.v.textContent = t };
    o.pov = function (x, f) { var i = o.k(x)[0], u = r.querySelector('[data-o="' + x + '"]'); function g() { u.textContent = ch(+i.value, i.step % 1 ? 1 : 0) + (i.dataset.od === '°' || i.dataset.od === '%' ? '' : ' ') + i.dataset.od; f(+i.value) } i.addEventListener('input', g); g(); return i };
    o.vyb = function (x, f) { var b = o.k(x); b.forEach(function (e, i) { e.setAttribute('aria-pressed', i === 0); e.addEventListener('click', function () { b.forEach(function (z) { z.setAttribute('aria-pressed', z === e) }); f(e.dataset.v, e) }) }) };
    // кнопка, яку тримають: миша, палець, пробіл
    o.trym = function (x, f) { var b = o.k(x)[0]; function a(e) { if (e.type === 'keydown' && e.key !== ' ' && e.key !== 'Enter' || e.repeat) return; e.preventDefault(); b.classList.add('on'); f(true) } function z() { if (b.classList.contains('on')) { b.classList.remove('on'); f(false) } } b.addEventListener('pointerdown', a); b.addEventListener('keydown', a); ['pointerup', 'pointercancel', 'pointerleave', 'keyup', 'blur'].forEach(function (e) { b.addEventListener(e, z) }); b.addEventListener('contextmenu', function (e) { e.preventDefault() }) };
    return o;
  }
  // один годинник на дослід; спиняється, коли крок поверне false
  function hod(f) { var id = 0, t0; function k(t) { var d = Math.min(.05, (t - t0) / 1000 || 0); t0 = t; id = f(d, t / 1000) === false ? 0 : requestAnimationFrame(k) } return function () { if (!id) { t0 = performance.now(); id = requestAnimationFrame(k) } } }

  // 1. півкулі
  (function () {
    var o = dosl('pivkuli'); if (!o) return;
    var L = o.r.querySelector('.l'), P = o.r.querySelector('.p'), vak = 0, d = 24, kh = 40, im = 'Двоє хлопців', x = 0, rozd = false, fz = 0, sy = false;
    var F = function () { return Math.PI * d * d / 4 * 1.033 * vak / 100 };
    function mal(q) { L.style.transform = 'translateX(' + (-x + (q || 0)) + '%)'; P.style.transform = 'translateX(' + (x + (q || 0)) + '%)' }
    function st() { if (rozd) { rozd = false; x = 0; mal() } o.kaz(vak < 1 ? 'Усередині повно повітря. Півкулі ніщо не тримає.' : 'Повітря притискає півкулі так, ніби на них лежить ' + ch(F()) + ' кг.') }
    var go = hod(function (dt) {
      fz += dt;
      if (sy) { x = Math.min(5.5, x + dt * 16); mal(); return x < 5.5 }
      if (fz < 1.5) { mal(Math.sin(fz * 46) * .35 * (1 - fz / 1.5)); return true }
      mal(); return false;
    });
    o.pov('vak', function (v) { vak = v; st() }); o.pov('dia', function (v) { d = v; st() });
    o.vyb('khto', function (v, e) { kh = +v; im = e.textContent; st() });
    o.k('tiah')[0].addEventListener('click', function () {
      if (rozd) { st() } var f = F(); fz = 0; sy = f < kh; rozd = sy;
      o.kaz(sy ? im + ' розірвали півкулі. ' + (vak < 1 ? 'Повітря з них ніхто не викачав.' : 'Вистачило сили на ' + ch(f) + ' кг.') : im + ' тягнуть із силою ' + kh + ' кг, а треба ' + ch(f) + '. Півкулі тримаються.'); go();
    });
  })();

  // 2. млинок
  (function () {
    var o = dosl('mlynok'); if (!o) return;
    var kr = o.r.querySelector('.kr'), pl = o.r.querySelector('.pal'), por = false, w = 0, u = 0, pus = o.k('pus')[0], pom = o.k('pom')[0];
    var go = hod(function (dt) { u += w * dt; w *= Math.pow(.62, dt); if (w < .7) w -= dt * .5; kr.style.transform = 'scaleX(' + Math.cos(u).toFixed(3) + ')'; if (w <= 0) { w = 0; o.kaz('Тиск зрівнявся, і млинок спинився. Можна викачати повітря ще раз.'); return false } });
    pus.disabled = true; o.kaz('Під дзвоном звичайне повітря. Млинок стоїть.');
    pom.addEventListener('click', function () { por = true; w = 0; pl.classList.add('on'); pus.disabled = false; pom.disabled = true; o.kaz('Дірочку затулено, повітря викачано. Млинок стоїть: крутити його нема чому.') });
    pus.addEventListener('click', function () { if (!por) return; por = false; pl.classList.remove('on'); pus.disabled = true; pom.disabled = false; w = 24; o.kaz('Повітря вривається крізь дірочку.'); go(); pom.focus({ preventScroll: true }) });
  })();

  // 3. фонтан Герона
  (function () {
    var o = dosl('heron'); if (!o) return;
    var a = 0, b = 1, c = 0, s = o.n('st'), kn = o.k('ger')[0], t = 0;
    function mal(h) {
      var y = 118 - 26 * a, k = (118 - y) / 40; o.n('ca').setAttribute('d', a > .02 ? 'M' + (100 - 8 * k) + ' ' + y + 'H' + (260 + 8 * k) + 'L260 118H100Z' : '');
      o.n('mid').setAttribute('d', 'M108 ' + (300 - 94 * b) + 'H252V300H108Z'); o.n('low').setAttribute('d', 'M108 ' + (500 - 94 * c) + 'H252V500H108Z');
      if (h > 4) { var q = Math.sin(t * 21) * 1.6; s.setAttribute('d', 'M180 62V' + (62 - h + 6) + 'M180 ' + (62 - h + 6) + 'Q' + (171 + q) + ' ' + (62 - h - 5) + ' 158 ' + (62 - h * .55) + 'T' + (134 + q) + ' ' + y + 'M180 ' + (62 - h + 6) + 'Q' + (189 - q) + ' ' + (62 - h - 5) + ' 202 ' + (62 - h * .55) + 'T' + (226 - q) + ' ' + y); s.style.strokeDashoffset = -t * 90 } else s.setAttribute('d', '');
    }
    var go = hod(function (dt) { t += dt; var d = dt * .052; b -= d; c += d; mal(b > 0 ? 50 * Math.min(1, t * 2) * (1 - .35 * c) : 0); if (b <= 0) { b = 0; mal(0); kn.disabled = false; kn.textContent = 'Перелити воду назад і почати знову'; o.kaz('Середня посудина порожня, вся вода внизу. Фонтан затих.'); return false } });
    mal(0); o.kaz('У середній посудині вода, у нижній повітря. Чаша порожня.');
    kn.addEventListener('click', function () { a = 1; b = 1; c = 0; t = 0; kn.disabled = true; o.kaz('Вода з чаші йде вниз і витісняє повітря нагору. Воно виганяє воду в тонку трубку.'); go() });
  })();

  // 4. келих
  (function () {
    var o = dosl('kelykh'); if (!o) return;
    var h = 0, ly = false, te = false, t = 0, V = o.n('vy'), P = o.n('pot'), L = o.n('lyv');
    // половина ширини келиха на висоті y
    function sh(y) { var a = 0, b = 1, t, u; for (var i = 0; i < 16; i++) { t = (a + b) / 2; u = 1 - t; if (60 * u * u * u + 570 * u * u * t + 750 * u * t * t + 262 * t * t * t < y) a = t; else b = t } return 180 - (95 * u * u * u + 285 * u * u * t + 390 * u * t * t + 168 * t * t * t) }
    function mal() {
      var y = 258 - h, d = '', i, n = 14;
      if (h > 1) { d = 'M' + (180 - sh(y) + 3) + ' ' + y; for (i = 1; i <= n; i++) d += 'L' + (180 - sh(y + h * i / n) + 3).toFixed(1) + ' ' + (y + h * i / n).toFixed(1); for (i = n; i >= 0; i--) d += 'L' + (180 + sh(y + h * i / n) - 3).toFixed(1) + ' ' + (y + h * i / n).toFixed(1); d += 'Z' }
      V.setAttribute('d', d); L.setAttribute('d', ly ? 'M140 0V' + (y - 1) : ''); P.setAttribute('d', te ? 'M205 246V128Q205 112 192.500 112T180 128V462' : ''); P.style.strokeDashoffset = L.style.strokeDashoffset = -t * 110;
    }
    var go = hod(function (dt) {
      t += dt; if (ly) h = Math.min(178, h + dt * (h < 70 ? 60 : 38)); if (h >= 148 && !te) { te = true; o.kaz('Вино піднялося вище коліна трубки. Тепер воно витече все.') }
      if (te) { h -= dt * 62; if (h <= 6) { h = 0; te = false; mal(); o.kaz('Келих порожній, а вино на колінах.'); return ly } }
      else if (ly) o.kaz(h < 90 ? 'Наливаємо.' : 'Ще трохи, і буде по вінця.');
      mal(); return ly || te;
    });
    mal(); o.kaz('Келих порожній.');
    o.trym('lyt', function (v) { ly = v; if (v) go(); else if (!te && h > 0) o.kaz('Келих тримає вино, з ним усе гаразд.') });
    o.k('vyl')[0].addEventListener('click', function () { if (!te) { h = 0; mal(); o.kaz('Келих порожній.') } });
  })();

  // 5. кулі
  (function () {
    var o = dosl('kuli'); if (!o) return;
    var e = .94, a = [0, 0], v = [0, 0], K = [o.n('k1'), o.n('k2')], n = 0;
    function mal() { K.forEach(function (g, i) { g.setAttribute('transform', 'translate(' + (i ? 248.5 : 191.500) + ' 40) rotate(' + (-a[i] / DU).toFixed(2) + ')') }) }
    var go = hod(function (dt) {
      for (var s = 0; s < 6; s++) { var d = dt / 6; [0, 1].forEach(function (i) { v[i] += -14 * Math.sin(a[i]) * d; v[i] *= 1 - .05 * d; a[i] += v[i] * d });
        if (a[0] >= a[1] && v[0] > v[1]) { var p = (v[0] + v[1]) / 2, r = (v[0] - v[1]) / 2 * e; v = [p - r, p + r]; var m = (a[0] + a[1]) / 2; a = [m, m]; if (!n++) o.kaz(e ? 'Ліва куля майже спинилася, права полетіла.' : 'Глина не відскакує: кулі рушили разом, удвічі повільніше.') } }
      mal(); if (Math.abs(a[0]) + Math.abs(a[1]) + Math.abs(v[0]) + Math.abs(v[1]) < .02) { a = [0, 0]; v = [0, 0]; mal(); return false }
    });
    function sk() { a = [0, 0]; v = [0, 0]; mal(); o.kaz(e ? 'Дві кулі зі слонової кістки.' : 'Дві кулі з м’якої глини.') }
    o.vyb('mat', function (x) { e = +x; o.r.classList.toggle('hl', !e); sk() }); sk();
    o.k('vid')[0].addEventListener('click', function () { a = [-.72, 0]; v = [0, 0]; n = 0; o.kaz('Куля летить.'); go() });
  })();

  // 6. циліндр
  (function () {
    var o = dosl('tsylindr'); if (!o) return;
    var al = 10 * DU, f = 0, w = 0, ru = false, r = 52, d = 29, dov = 600, s0 = 250;
    function mal() {
      var x0 = 30, y0 = 330, ca = Math.cos(al), sa = Math.sin(al); o.n('do').setAttribute('transform', 'translate(' + x0 + ' ' + (y0 - 14) + ') rotate(' + (-al / DU) + ')');
      var s = s0 + r * f, x = x0 + s * ca - r * sa, y = y0 - 14 - s * sa - r * ca; o.n('cy').setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ') rotate(' + (f / DU + 55).toFixed(1) + ')'); o.n('ct').setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ')');
    }
    var go = hod(function (dt) {
      if (!ru) return false;
      for (var i = 0; i < 4; i++) { var q = dt / 4; w += (d * Math.sin(f + 55 * DU) - r * Math.sin(al)) * .28 * q * 1.6; w *= 1 - 2.4 * q; f += w * q }
      mal(); var s = s0 + r * f;
      if (s < 46) { ru = false; o.kaz('Дошка надто крута. Циліндр скотився, як звичайний кружок.'); return false }
      if (Math.abs(w) < .05 && Math.abs(d * Math.sin(f + 55 * DU) - r * Math.sin(al)) < 1.6) { ru = false; o.kaz(f > .05 ? 'Викотився вгору ' + (f > 1.85 ? 'на цілий свій діаметр' : 'на ' + ch(f / 2, 1) + ' свого діаметра') + ' і став. Свинець тепер унизу.' : 'Циліндр лишився на місці.'); return false }
    });
    function pos() { ru = false; f = 0; w = 0; mal(); o.kaz('Свинець угорі, трохи збоку, з того краю, куди дошка підіймається.') }
    o.pov('nakh', function (v) { al = v * DU; pos() });
    o.k('sta')[0].addEventListener('click', function () { pos(); ru = true; o.kaz('Котиться.'); go() });
  })();

  // 7. електрична машина
  (function () {
    var o = dosl('elektryka'); if (!o) return;
    var g = 2, q = 0, kr = false, u = 0, w = 0, is = 0, S = o.n('is'), n = 0;
    function ku() { o.n('ku2').setAttribute('transform', 'translate(' + (478 + g * 11) + ' 0)') }
    function iskra() { var x = 463, x2 = 463 + g * 11, d = 'M' + x + ' 220', k = 5 + g, i; for (i = 1; i < k; i++) d += 'L' + (x + (x2 - x) * i / k).toFixed(1) + ' ' + (220 + (Math.random() - .5) * (6 + g * 4)).toFixed(1); return d + 'L' + x2 + ' 220' }
    var go = hod(function (dt) {
      w += ((kr ? 9 : 0) - w) * Math.min(1, dt * 3); u += w * dt; o.n('dy').setAttribute('transform', 'rotate(' + (u / DU % 360).toFixed(1) + ' 175 220)');
      q += w * dt * 5.2; q *= 1 - .06 * dt; if (is > 0) { is -= dt; S.setAttribute('d', is > 0 ? iskra() : '') }
      if (q >= g * 30) { q = 0; is = .16; n++; S.style.strokeWidth = 1.5 + g * .5; o.r.classList.add('bl'); setTimeout(function () { o.r.classList.remove('bl') }, 90); o.kaz('Іскра перескочила ' + ch(g) + ' см. Напруга була близько ' + ch(g * 30) + ' тисяч вольтів.') }
      else if (kr && is <= 0 && q > g * 6 && n === 0) o.kaz('Заряд росте. Уже близько ' + ch(Math.round(q / 5) * 5) + ' тисяч вольтів.');
      return kr || w > .05 || is > 0;
    });
    o.pov('vids', function (v) { g = v; ku(); n = 0; o.kaz('Кулі за ' + ch(v) + ' см одна від одної.') });
    o.trym('krut', function (v) { kr = v; o.r.classList.toggle('no', v); if (v) { n = 0; go() } });
  })();

  // 8. мікроскоп
  (function () {
    var o = dosl('mikroskop'); if (!o) return;
    var c = o.r.querySelector('canvas'), x = c.getContext('2d'), R = 280, zr = 'pisok', T = 0, Z = [], D = o.r.parentNode.querySelector('[data-n="opys"]') || document.querySelector('#mikroskop [data-n="opys"]');
    var OP = {
      pisok: ['Кілька зерен піску. Видно брилки з виразними гранями, прозорі, як кришталь.', 'Кілька або кільканадцять зерен піску, 1764, с. 110', 117], sil: ['Краплю солоної води лишили висохнути на скельці. Сіль лягла правильними кубиками.', '1764, с. 111', 118], nash: ['Розчинений нашатир висихає правильними гілочками.', '1764, с. 111', 118],
      sino: ['Посічене сіно, квіти й корінці залили водою й лишили на тиждень у затінку. У краплі повно дрібних хробачків: одні з рогами, другі з роздвоєним хвостом, круглі й довгасті. Вони «одні женуться за другими й ніби воюють між собою».', '1764, с. 112–113', 119], otset: ['Оцет кілька днів простояв відкритим. У ньому плавають вугрики, або вужики.', '1764, с. 113', 120]
    };
    var z = function (a, b) { return a + Math.random() * (b - a) };
    function gen() {
      Z = []; var i;
      if (zr === 'pisok') for (i = 0; i < 17; i++) { var k = 5 + Math.floor(z(0, 3)), p = []; for (var j = 0; j < k; j++) p.push([j / k * 6.28 + z(-.2, .2), z(.72, 1.1)]); Z.push({ x: z(60, 500), y: z(60, 500), r: z(28, 62), p: p, a: z(0, 6) }) }
      if (zr === 'sil') for (i = 0; i < 26; i++) Z.push({ x: z(50, 510), y: z(50, 510), r: z(10, 34), a: z(-.5, .5) });
      if (zr === 'nash') for (i = 0; i < 9; i++) Z.push({ x: z(70, 490), y: z(70, 490), r: z(80, 170), a: z(0, 6.28) });
      if (zr === 'sino') for (i = 0; i < 46; i++) Z.push({ x: z(40, 520), y: z(40, 520), r: z(7, 17), a: z(0, 6.28), t: i % 4, v: z(24, 90), f: z(0, 6) });
      if (zr === 'otset') for (i = 0; i < 15; i++) Z.push({ x: z(60, 500), y: z(60, 500), r: z(55, 105), a: z(0, 6.28), v: z(14, 34), f: z(0, 6) });
    }
    // тінь по краях скельця: короткі штрихи, густіші знизу праворуч
    var TL = []; for (var q0 = 0; q0 < 420; q0++) { var a0 = q0 / 420 * 6.283, t0 = .35 + .65 * Math.max(0, Math.cos(a0 - .8)); TL.push([a0, 268 - (14 + 46 * t0) * (.55 + .45 * Math.random()), t0]) }
    function tlo() { TL.forEach(function (q) { x.lineWidth = .7 + 1.1 * q[2]; x.beginPath(); x.moveTo(R + 274 * Math.cos(q[0]), R + 274 * Math.sin(q[0])); x.lineTo(R + q[1] * Math.cos(q[0] + .05), R + q[1] * Math.sin(q[0] + .05)); x.stroke() }) }
    // штрихування многокутника під кутом k з кроком s
    function shtr(P, k, s, w) { x.save(); x.beginPath(); P.forEach(function (e, n) { x[n ? 'lineTo' : 'moveTo'](e[0], e[1]) }); x.closePath(); x.clip(); x.rotate(k); x.lineWidth = w; x.beginPath(); for (var v = -110; v < 110; v += s) { x.moveTo(-110, v); x.lineTo(110, v + .8) } x.stroke(); x.restore() }
    function mal(dt) {
      var i = '#1b2a26'; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, 560, 560); x.save(); x.beginPath(); x.arc(R, R, 272, 0, 7); x.clip();
      x.fillStyle = '#f3ead2'; x.fillRect(0, 0, 560, 560); x.strokeStyle = i; x.lineJoin = x.lineCap = 'round'; tlo();
      Z.forEach(function (q) {
        x.save(); x.translate(q.x, q.y); x.rotate(q.a);
        if (zr === 'pisok') { x.lineWidth = 2.4; x.beginPath(); q.p.forEach(function (e, n) { x[n ? 'lineTo' : 'moveTo'](Math.cos(e[0]) * e[1] * q.r, Math.sin(e[0]) * e[1] * q.r) }); x.closePath(); x.fillStyle = '#f3ead2'; x.fill(); x.stroke(); q.p.forEach(function (e, n) { var f = q.p[(n + 1) % q.p.length], m = (e[0] + f[0] + (n + 1 === q.p.length ? 6.283 : 0)) / 2 + q.a, t = .5 + .5 * Math.cos(m - .85), T0 = function (z) { return [Math.cos(z[0]) * z[1] * q.r, Math.sin(z[0]) * z[1] * q.r] }; if (t > .3) shtr([T0(e), T0(f), [q.r * .12, -q.r * .16]], e[0] + 1.2, 6.2 - 3 * t, .5 + 1.1 * t) }); x.lineWidth = 1.3; q.p.forEach(function (e) { x.beginPath(); x.moveTo(Math.cos(e[0]) * e[1] * q.r, Math.sin(e[0]) * e[1] * q.r); x.lineTo(q.r * .12, -q.r * .16); x.stroke() }) }
        if (zr === 'sil') { x.fillStyle = '#f3ead2'; x.lineWidth = 2.2; x.fillRect(-q.r, -q.r, 2 * q.r, 2 * q.r); x.strokeRect(-q.r, -q.r, 2 * q.r, 2 * q.r); x.lineWidth = 1.2; x.strokeRect(-q.r * .58, -q.r * .58, q.r * 1.16, q.r * 1.16); x.strokeRect(-q.r * .22, -q.r * .22, q.r * .44, q.r * .44); var r = q.r, c = r * .58; shtr([[r, -r], [r, r], [c, c], [c, -c]], 0, 3.4, 1); shtr([[r, r], [-r, r], [-c, c], [c, c]], 1.571, 3, 1.3) }
        if (zr === 'nash') { for (var k = 0; k < 6; k++) { x.save(); x.rotate(k * 1.047); x.lineWidth = 2.2; x.beginPath(); x.moveTo(0, 0); x.lineTo(q.r, 0); x.stroke(); x.lineWidth = 1.2; for (var m = .16; m < .96; m += .1) { var l = q.r * .34 * (1 - m); x.beginPath(); x.moveTo(q.r * m + l * .55, -l); x.lineTo(q.r * m, 0); x.lineTo(q.r * m + l * .55, l); x.stroke() } x.restore() } }
        if (zr === 'sino') {
          x.lineWidth = 1.8; x.fillStyle = '#e4d9ba'; var w = Math.sin(T * 13 + q.f) * 5; x.beginPath(); x.ellipse(0, 0, q.t === 2 ? q.r : q.r * 1.7, q.t === 2 ? q.r : q.r * .72, 0, 0, 7); x.fill(); x.stroke(); x.beginPath();
          if (q.t === 0) { x.moveTo(q.r * 1.5, -4); x.quadraticCurveTo(q.r * 2, -9 + w * .5, q.r * 2.5, -9 + w); x.moveTo(q.r * 1.5, 4); x.quadraticCurveTo(q.r * 2, 9 + w * .5, q.r * 2.5, 9 + w) }
          if (q.t === 1) { x.moveTo(-q.r * 1.7, 0); x.lineTo(-q.r * 2.2, 0); x.lineTo(-q.r * 3, -6 + w); x.moveTo(-q.r * 2.2, 0); x.lineTo(-q.r * 3, 6 + w) }
          if (q.t === 3) { x.moveTo(-q.r * 1.7, 0); x.quadraticCurveTo(-q.r * 2.4, w * 1.6, -q.r * 3.2, -w) } x.stroke(); x.beginPath(); x.arc(q.r * .5, 0, 2, 0, 7); x.stroke();
        }
        if (zr === 'otset') { x.lineWidth = 5; x.beginPath(); for (var s = 0; s <= 22; s++) { var h = (s / 22 - .5) * 2 * q.r, y = Math.sin(s * .42 - T * 7 + q.f) * q.r * .16; x[s ? 'lineTo' : 'moveTo'](h, y) } x.stroke(); x.lineWidth = 2.2; x.strokeStyle = '#efe6cb'; x.stroke(); x.strokeStyle = i }
        x.restore();
        if (q.v && dt) { q.a += Math.sin(T * .9 + q.f * 3) * dt * (q.r > 40 ? .5 : 1.7); q.x += Math.cos(q.a) * q.v * dt; q.y += Math.sin(q.a) * q.v * dt; var dx = q.x - R, dy = q.y - R; if (dx * dx + dy * dy > 285 * 285) { q.x = R - dx * .98; q.y = R - dy * .98 } }
      });
      x.restore(); x.lineWidth = 9; x.strokeStyle = i; x.beginPath(); x.arc(R, R, 274, 0, 7); x.stroke();
    }
    var bach = true, go = hod(function (dt) { T += dt; mal(dt); return bach && (zr === 'sino' || zr === 'otset') });
    if (window.IntersectionObserver) new IntersectionObserver(function (e) { bach = e[0].isIntersecting; if (bach) go() }).observe(c);
    function pre(v) {
      zr = v; gen(); mal(0); go(); D.innerHTML = '';
      var p = document.createElement('p'), a = document.createElement('a'); p.textContent = OP[v][0]; a.href = 'https://polona.pl/preview/b8cf1bdb-39c1-45bf-b5c8-16f946069849?page=' + OP[v][2]; a.textContent = 'Підручник 1764 року, ' + OP[v][1].replace(/^.*(с\.)/, '$1'); D.appendChild(p); D.appendChild(a);
    }
    o.vyb('pre', pre); pre('pisok');
  })();

  // 9. невидиме чорнило
  (function () {
    var o = dosl('chornylo'); if (!o) return;
    var s = o.r.querySelector('svg'), M = o.n('ma'), N = o.n('na'), i = o.k('slo')[0], n = 0, l = null, NS = 'http://www.w3.org/2000/svg';
    function zn() { M.innerHTML = ''; n = 0; l = null; o.kaz('Аркуш чистий. Проведіть по ньому пляшкою.') }
    function pl(x, y) { if (l && Math.hypot(x - l[0], y - l[1]) < 16 || n > 260) return; l = [x, y]; var c = document.createElementNS(NS, 'circle'); c.setAttribute('cx', x); c.setAttribute('cy', y); c.setAttribute('r', 62); c.setAttribute('fill', 'url(#fkR)'); c.setAttribute('class', 'dy'); M.appendChild(c); if (++n === 14) o.kaz('Від запаху сірчаної печінки літери чорніють.') }
    function ruk(e) { var b = s.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * 660, y = (e.clientY - b.top) / b.height * 380; o.n('pl').setAttribute('transform', 'translate(' + x.toFixed(0) + ' ' + (y + 74).toFixed(0) + ')'); pl(x, y) }
    s.addEventListener('pointermove', ruk);
    s.addEventListener('pointerdown', function (e) { l = null; ruk(e) });
    function sl() { var t = i.value || ' '; N.textContent = t; N.style.fontSize = Math.min(118, 1150 / Math.max(5, t.length)) + 'px'; zn() }
    i.addEventListener('input', sl); o.k('zno')[0].addEventListener('click', zn); sl();
  })();

  // 10. столик землеміра
  (function () {
    var o = dosl('stolyk'); if (!o) return;
    var x1 = 150, x2 = 300, y = 330, dx = 430, dy = 150, sh = 40, k = 0, V = [[150, 300, 40], [120, 250, 30], [200, 330, 40], [110, 330, 60]], pi = o.k('kut')[0];
    // дерево намальовано на x=430, y=150; основу міряли шнуром
    function mal(a) {
      var T = 480 / Math.max(.0001, Math.cos(a * DU)); o.n('s1').setAttribute('transform', 'translate(' + x1 + ' ' + y + ')'); o.n('s2').setAttribute('transform', 'translate(' + x2 + ' ' + y + ')'); o.n('r2').setAttribute('transform', 'rotate(' + -a + ')'); o.n('r1').setAttribute('transform', 'rotate(' + -(Math.atan2(y - dy, dx - x1) / DU).toFixed(1) + ')'); o.n('dr').setAttribute('transform', 'translate(' + dx + ' ' + dy + ')');
      o.n('p1').setAttribute('transform', 'translate(' + x1 + ' ' + (y + 58) + ')'); o.n('p2').setAttribute('transform', 'translate(' + x2 + ' ' + (y + 58) + ')');
      o.n('l1').setAttribute('d', 'M' + x1 + ' ' + y + 'L' + dx + ' ' + dy); var L = 330 / Math.max(.25, Math.sin(a * DU)); L = Math.min(L, 420);
      o.n('l2').setAttribute('d', 'M' + x2 + ' ' + y + 'L' + (x2 + Math.cos(a * DU) * L).toFixed(1) + ' ' + (y - Math.sin(a * DU) * L).toFixed(1)); o.n('ba').setAttribute('d', 'M' + x1 + ' ' + (y + 52) + 'Q' + (x1 + x2) / 2 + ' ' + (y + 57) + ' ' + x2 + ' ' + (y + 52));
      var tb = o.n('tb'); tb.setAttribute('x', (x1 + x2) / 2); tb.setAttribute('y', y + 77); tb.textContent = sh + ' м шнуром';
      var t = Math.atan2(y - dy, dx - x2) / DU, r = Math.abs(a - t) < .8; o.r.classList.toggle('tr', r);
      o.kaz(r ? 'Лінії зійшлися на дереві. За масштабом до нього від нашої лінії ' + ch((y - dy) * sh / (x2 - x1)) + ' м.' : a > t ? 'Лінія проходить ліворуч від дерева.' : 'Лінія проходить праворуч від дерева.');
    }
    var i = o.pov('kut', mal);
    o.k('nov')[0].addEventListener('click', function () { k = (k + 1) % V.length; x1 = V[k][0]; x2 = V[k][1]; sh = V[k][2]; i.value = k % 2 ? 88 : 24; i.dispatchEvent(new Event('input')) });
  })();

  // реєстр
  (function () {
    var li = A('#fL li'), q = document.getElementById('fQ'), gb = A('#fG button'), g = '', vs = false, bt = document.getElementById('fV'); if (!q) return;
    var no = function (s) { return s.toLowerCase().replace(/[’'ʼ]/g, '') }, tx = li.map(function (l) { return no(l.textContent) });
    function run() { var w = no(q.value).split(/\s+/).filter(Boolean), n = 0; li.forEach(function (l, i) { var ok = (!g || l.dataset.g === g) && w.every(function (s) { return tx[i].indexOf(s) >= 0 }); if (ok) n++; l.hidden = !ok || !vs && !g && !w.length && n > 24 }); bt.hidden = vs || !!g || w.length > 0; document.getElementById('f0').hidden = n > 0; gb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.g === g) }) }
    bt.addEventListener('click', function () { vs = true; run(); li[24].tabIndex = -1; li[24].focus({ preventScroll: true }) }); run(); q.addEventListener('input', run); gb.forEach(function (b) { b.addEventListener('click', function () { g = b.dataset.g; run() }) });
  })();
})();
