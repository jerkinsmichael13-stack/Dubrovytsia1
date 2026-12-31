/* «Піари в Дубровиці»: записи хроніки, список учнів, учителі за роками, пошук у документах */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s) }, A = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)) };
  var norm = function (s) { return s.toLowerCase().replace(/[’'ʼ]/g, '').replace(/ґ/g, 'г') };

  // на телефоні видно назву поточної сторінки
  var pc = $('.p-n [aria-current]'), po = pc && pc.closest('ol'); if (po) po.scrollLeft = pc.offsetLeft - po.offsetLeft - po.clientWidth / 2 + pc.offsetWidth / 2;

  // адреса розділу в рядку браузера, щоб ним можна було поділитися
  A('a[href^="#"]').forEach(function (a) { a.addEventListener('click', function () { if (a.hash.length > 1) try { history.replaceState(null, '', a.hash) } catch (e) {} }) });

  // учителі за роками
  var vb = A('#pVc button');
  vb.forEach(function (b) { b.addEventListener('click', function () { vb.forEach(function (x) { var on = x === b; x.setAttribute('aria-pressed', on); document.getElementById(x.getAttribute('aria-controls')).classList.toggle('on', on) }) }) });

  // записи хроніки
  var tb = A('#pKe [role=tab]'), tek = 0;
  function pick(i, f) {
    tek = i;
    tb.forEach(function (b, k) { b.setAttribute('aria-selected', k === i); b.tabIndex = k === i ? 0 : -1; document.getElementById(b.getAttribute('aria-controls')).classList.toggle('on', k === i) });
    var o = tb[i].closest('ol'); if (o.scrollWidth > o.clientWidth) o.scrollTo({ left: tb[i].parentNode.offsetLeft - 18, behavior: 'smooth' });
    if (f) tb[i].focus({ preventScroll: true });
  }
  tb.forEach(function (b, i) {
    b.addEventListener('click', function () { pick(i) });
    b.addEventListener('keydown', function (e) {
      var n = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: tb.length - 1 }[e.key];
      if (n !== undefined) { e.preventDefault(); pick((n + tb.length) % tb.length, true) }
    });
  });
  if ($('#pNas')) $('#pNas').addEventListener('click', function () { pick((tek + 1) % tb.length); var y = $('#pKe').getBoundingClientRect().top - 130; scrollBy({ top: y, behavior: 'smooth' }) });

  var tel = matchMedia('(max-width:760px)').matches;
  // повний список учнів
  (function () {
    var ul = $('#uL'); if (!ul) return;
    var li = A('#uL>li'), q = $('#uQ'), gb = A('#uG button'), ab = A('#uA a'), tx = li.map(function (l) { return norm(l.textContent + ' ' + (l.dataset.p || '')) }), g = '';
    var sl = function (n) { var a = n % 10, b = n % 100; return a === 1 && b !== 11 ? 'ім’я' : a > 1 && a < 5 && (b < 12 || b > 14) ? 'імені' : 'імен' };
    function run() {
      var w = norm(q.value).split(/\s+/).filter(Boolean), n = 0, lit = null, vydno = {};
      li.forEach(function (l, i) {
        if (l.className === 'a') { if (lit) lit.hidden = true; lit = l; l.hidden = true; return }
        var ok = (!g || (' ' + l.dataset.g + ' ').indexOf(' ' + g + ' ') >= 0) && w.every(function (s) { return tx[i].indexOf(s) >= 0 });
        l.hidden = !ok; if (ok) { n++; if (lit) { lit.hidden = false; vydno['#' + lit.id] = 1; lit = null } }
      });
      ab.forEach(function (a) { a.classList.toggle('n', !vydno[a.hash]) });
      $('#uN').textContent = n + ' ' + sl(n); $('#u0').hidden = n > 0;
      gb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.g === g) });
    }
    q.addEventListener('input', run); gb.forEach(function (b) { b.addEventListener('click', function () { g = b.dataset.g; run() }) });
    try { q.value = new URLSearchParams(location.search).get('q') || '' } catch (e) {}
    run();
  })();

  // сім каменів
  (function () {
    ['#pKa', '#pPl'].forEach(function (id) {
      var all = A(id + ' [data-k]');
      function on(k) { all.forEach(function (x) { x.classList.toggle('on', x.dataset.k === k) }) }
      all.forEach(function (x) { ['mouseenter', 'click', 'focus'].forEach(function (e) { x.addEventListener(e, function () { on(x.dataset.k) }) }) }); if (all[0]) on(all[0].dataset.k);
    });
  })();

  // документи: пошук у повних перекладах і порядок за роками
  (function () {
    var f = $('#kF'); if (!f) return;
    var q = $('#kQ'), R = $('#kR'), U = $('#kU'), L = $('#kL'), N = $('#kN'), dani = null, li = {}, nm = 0;
    A('#kP li').forEach(function (l) { li[l.dataset.i] = l });
    var bukvy = 'а-яіїєґa-ząćęłńóśźż0-9’';
    // останні літери довгих слів відкидаємо, щоб знаходилися й інші відмінки
    function osn(w) { w = w.replace(/['ʼ`]/g, '’').replace(/[^а-яіїєґa-ząćęłńóśźż0-9’-]/gi, ''); return /^\d+$/.test(w) ? w : w.length > 7 ? w.slice(0, -2) : w.length > 4 ? w.slice(0, -1) : w }
    function vyraz(q) {
      var w = q.toLowerCase().split(/\s+/).map(osn).filter(function (x) { return x.length > 1 });
      return w.map(function (x) { return new RegExp('(^|[^' + bukvy + '])(' + x.replace(/[-]/g, '[-‑ ]?') + '[' + bukvy + ']*)', 'gi') });
    }
    function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;') }
    function pidsv(t, W) { t = esc(t); W.forEach(function (r) { r.lastIndex = 0; t = t.replace(r, '$1<mark>$2</mark>') }); return t }
    function uryvky(x, W) {
      var o = [], kin = -1, n = 0, m, r = W[0];
      r.lastIndex = 0;
      while ((m = r.exec(x))) {
        n++; if (m.index < kin || o.length > 2) continue;
        var a = Math.max(0, m.index - 110), b = Math.min(x.length, m.index + 170); kin = b;
        while (a > 0 && !/\s/.test(x[a - 1])) a--; while (b < x.length && !/\s/.test(x[b])) b++;
        o.push({ a: a, t: (a ? '… ' : '') + x.slice(a, b).replace(/\n/g, ' ') + (b < x.length ? ' …' : '') });
      }
      return { n: n, o: o };
    }
    function vid(n, a, b, c) { var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : x > 1 && x < 5 && (y < 12 || y > 14) ? b : c }
    function run(v, adr) {
      v = v.trim(); q.value = v; var W = vyraz(v), my = ++nm;
      if (adr) try { history.replaceState(null, '', v ? '?q=' + encodeURIComponent(v) : location.pathname) } catch (e) {}
      if (!W.length) { R.hidden = true; U.hidden = false; return }
      R.hidden = false; U.hidden = true;
      if (!dani) {
        N.textContent = 'Шукаємо…'; L.innerHTML = '';
        fetch('piiary-poshuk.json?v=1').then(function (r) { if (!r.ok) throw 0; return r.json() }).then(function (d) { dani = d; if (my === nm) run(v) })
          .catch(function () { N.textContent = 'Тексти не завантажилися. Перевірте з’єднання й натисніть «Знайти» ще раз.' });
        return;
      }
      var zn = [];
      dani.forEach(function (d) {
        var l = li[d.i], h = l.textContent, vse = h + '\n' + d.x;
        if (!W.every(function (r) { r.lastIndex = 0; return r.test(vse) })) return;
        var u = uryvky(d.x, W), hb = $('b', l).textContent, zg = W.every(function (r) { r.lastIndex = 0; return r.test(hb) });
        zn.push({ l: l, u: u, b: hb, v: (zg ? 1000 : 0) + Math.min(u.n, 60) });
      });
      zn.sort(function (a, b) { return b.v - a.v });
      N.textContent = zn.length ? zn.length + ' ' + vid(zn.length, 'документ', 'документи', 'документів') + ' зі словом «' + v + '»' : 'Слова «' + v + '» в перекладах немає. Спробуйте коротше слово або інше написання прізвища.';
      L.innerHTML = zn.map(function (z) {
        var a = $('a', z.l);
        return '<li><a href="' + a.getAttribute('href') + '"><time>' + $('time', z.l).innerHTML + '</time><b>' + pidsv(z.b, W) + '</b></a>' + z.u.o.map(function (o) { return '<p>' + pidsv(o.t, W) + '</p>' }).join('') + (z.u.n > z.u.o.length ? '<i>Усього в тексті ' + z.u.n + ' ' + vid(z.u.n, 'раз', 'рази', 'разів') + '</i>' : '') + '</li>';
      }).join('');
    }
    f.addEventListener('submit', function (e) { e.preventDefault(); run(q.value, 1) });
    var tm; q.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(function () { run(q.value, 1) }, dani ? 160 : 450) });
    q.addEventListener('focus', function () { if (!dani) fetch('piiary-poshuk.json?v=1').then(function (r) { return r.json() }).then(function (d) { dani = d }).catch(function () {}) }, { once: true });
    A('.k-pi button').forEach(function (b) { b.addEventListener('click', function () { run(b.textContent, 1) }) });
    try { var p = new URLSearchParams(location.search).get('q'); if (p) run(p) } catch (e) {}

    // за темами або за роками
    var tb = A('.k-t button'), P = $('#kP'), Y = $('#kY'), Z = $('#kZ'), tema = Z.innerHTML, rik = '';
    var DOBA = [[1684, 1705, 'Перші роки', '1684–1705'], [1706, 1772, 'Від пожежі до нового монастиря', '1706–1772'], [1773, 1794, 'За Едукаційної комісії', '1773–1794'], [1795, 1808, 'Перші роки під Росією', '1795–1808'], [1809, 1831, 'Останні двадцять років школи', '1809–1831'], [1832, 1900, 'Після закриття', '1832–1852']];
    tb.forEach(function (b) { b.addEventListener('click', function () {
      var r = b.dataset.t === 'rik'; tb.forEach(function (x) { x.setAttribute('aria-pressed', x === b) });
      if (r && !rik) {
        var vs = A('#kP li').sort(function (a, b) { return a.dataset.s < b.dataset.s ? -1 : 1 });
        DOBA.forEach(function (d, k) {
          var m = vs.filter(function (l) { var y = +l.dataset.s.slice(0, 4); return y >= d[0] && y <= d[1] });
          rik += '<li><a href="#doba-' + k + '"><span>' + d[3] + '</span><i>' + m.length + '</i></a></li>';
          var s = document.createElement('section'); s.className = 'k-po'; s.id = 'doba-' + k; s.innerHTML = '<h2>' + d[2] + '</h2><p>' + d[3] + '</p>';
          var o = document.createElement('ol'); m.forEach(function (l) { o.appendChild(l.cloneNode(true)) }); s.appendChild(o); Y.appendChild(s);
        });
      }
      P.hidden = r; Y.hidden = !r; Z.innerHTML = r ? rik : tema; stezh();
    }) });
    // тема, яку зараз читають
    var io;
    function stezh() {
      if (io) io.disconnect(); if (!window.IntersectionObserver) return;
      var a = {}; A('#kZ a').forEach(function (x) { a[x.hash.slice(1)] = x });
      io = new IntersectionObserver(function (E) { E.forEach(function (e) { if (e.isIntersecting) { for (var k in a) a[k].removeAttribute('aria-current'); if (a[e.target.id]) a[e.target.id].setAttribute('aria-current', 'true') } }) }, { rootMargin: '-25% 0px -65% 0px' });
      A('.k-po').forEach(function (s) { io.observe(s) });
    }
    stezh();
    // на телефоні в полиці видно перші чотири документи
    function kn() { A('.k-po').forEach(function (s) { var n = A('li', s).length; if (n < 5 || $('.k-bi', s)) return; var b = document.createElement('button'); b.type = 'button'; b.className = 'k-bi'; b.textContent = 'Показати ще ' + (n - 4); b.addEventListener('click', function () { s.classList.add('usi'); $('li:nth-child(5) a', s).focus({ preventScroll: true }) }); s.appendChild(b) }) }
    kn(); tb.forEach(function (b) { b.addEventListener('click', kn) });
  })();

  // на телефоні довгий розділ відкривається кнопкою
  A('.p-ch .p-tx').forEach(function (x) {
    var p = A('p', x); if (p.length < 4) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'p-ma'; b.textContent = 'Читати далі'; x.classList.add('zh'); x.appendChild(b);
    b.addEventListener('click', function () { x.classList.remove('zh'); p[2].tabIndex = -1; p[2].focus({ preventScroll: true }); b.remove() });
  });

  // гравюри саду: перегляд великим планом
  (function () {
    var z = A('a[data-hr]'); if (!z.length || !window.HTMLDialogElement) return;
    var d = document.createElement('dialog'), n = 0;
    d.className = 's-vk'; d.setAttribute('aria-label', 'Гравюра зблизька');
    d.innerHTML = '<img alt=""><div></div><button type="button" data-x aria-label="Закрити">×</button><button type="button" data-d="-1" aria-label="Попередня">‹</button><button type="button" data-d="1" aria-label="Наступна">›</button>';
    document.body.appendChild(d);
    var im = d.querySelector('img'), pd = d.querySelector('div');
    function show(i) {
      n = (i + z.length) % z.length;
      var a = z[n], f = a.parentNode.querySelector('figcaption'), b = f.querySelector('b');
      im.removeAttribute('src'); im.src = a.href; im.alt = a.querySelector('img').alt;
      pd.textContent = '';
      if (b) { [b, f.querySelector('small')].forEach(function (x) { var e = document.createElement(x === b ? 'b' : 'span'); e.textContent = x.textContent + (x === b ? '' : '. '); pd.appendChild(e) }) }
      else { var s = document.createElement('span'); s.textContent = f.textContent + ' '; pd.appendChild(s) }
      var l = document.createElement('a'); l.href = a.dataset.hr; l.target = '_blank'; l.rel = 'noopener'; l.textContent = 'Файл у Вікісховищі'; pd.appendChild(l);
    }
    z.forEach(function (a, i) { a.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); show(i); d.showModal() }) });
    d.addEventListener('click', function (e) { var t = e.target.closest('button'); if (t && t.hasAttribute('data-d')) show(n + +t.dataset.d); else if (t || e.target === d || e.target === im) d.close() });
    d.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') show(n - 1); if (e.key === 'ArrowRight') show(n + 1) });
  })();

  // оранжерея: карта батьківщин і повний список рослин
  (function () {
    var ul = $('#plL'); if (!ul) return;
    var li = A('#plL>li'), q = $('#plQ'), kb = A('.s-kb button'), tb = A('.s-pd button'), kl = A('.s-km g[data-k]'), vsi = $('#plVsi'), ly = $('.s-km .ly'), k = '', t = '', usi = false;
    function run() {
      var w = norm(q.value).split(/\s+/).filter(Boolean), n = 0, f = !!(k || t || w.length);
      li.forEach(function (l) {
        var ok = (!k || l.dataset.k === k) && (!t || l.dataset.t === t) && w.every(function (s) { return norm(l.dataset.q).indexOf(s) >= 0 });
        if (ok) n++; l.hidden = !ok || (!f && !usi && n > 24);
      });
      $('#plN').textContent = 'Видів: ' + n; $('#pl0').hidden = n > 0;
      vsi.hidden = f || usi; vsi.textContent = 'Показати всі ' + li.length;
      kb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.k === k) }); tb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.t === t) });
      var d = '';
      kl.forEach(function (g) {
        var on = g.dataset.k === k; g.classList.toggle('on', on); g.setAttribute('aria-pressed', on);
        if (on) { var x = +g.dataset.x, y = +g.dataset.y; d = 'M' + x + ' ' + y + 'Q' + (x + 563.8) / 2 + ' ' + (Math.min(y, 150.2) - 70) + ' 563.8 150.2' }
      });
      ly.setAttribute('d', d);
    }
    function krai(v) { k = k === v ? '' : v; run() }
    kb.forEach(function (b) { b.addEventListener('click', function () { k = b.dataset.k; run() }) });
    tb.forEach(function (b) { b.addEventListener('click', function () { t = b.dataset.t; run() }) });
    kl.forEach(function (g) {
      g.setAttribute('tabindex', 0); g.setAttribute('role', 'button');
      g.addEventListener('click', function () { krai(g.dataset.k) });
      g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); krai(g.dataset.k) } });
    });
    q.addEventListener('input', run); vsi.addEventListener('click', function () { usi = true; run() });
    ul.addEventListener('click', function (e) { var b = e.target.closest('.s-pl-g'), a = b && A('.s-gv a[data-hr]')[+b.dataset.g]; if (a) a.click() });
    run();
  })();

  // сад: позначки на рисунку й картки місць
  (function () {
    var kn = A('.s-mz button'), pt = A('.s-r .pt'), kr = A('.s-mc>div'); if (!kn.length) return;
    function vybir(p, z) {
      kn.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.p === p) });
      kr.forEach(function (d) { d.hidden = d.dataset.p !== p });
      pt.forEach(function (g) {
        var on = g.dataset.p === p; g.classList.toggle('on', on);
        if (on && z) { var f = g.closest('figure'), w = g.ownerSVGElement.getBoundingClientRect().width; if (f.scrollWidth > f.clientWidth) f.scrollTo({ left: +g.dataset.x / 1240 * w - f.clientWidth / 2, behavior: 'smooth' }) }
      });
    }
    kn.forEach(function (b) { b.addEventListener('click', function () { vybir(b.dataset.p, true) }) });
    pt.forEach(function (g) {
      g.addEventListener('click', function () { vybir(g.dataset.p) });
      g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); vybir(g.dataset.p) } });
    });
    vybir('0');
  })();

  // сад: календар садівника, відкривається на нинішньому місяці
  (function () {
    var kn = A('.s-calb button'), pn = A('.s-calm'); if (!kn.length) return;
    function vybir(m) {
      kn.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.m === m) });
      pn.forEach(function (p) { p.hidden = m !== 'all' && p.dataset.m !== m });
    }
    kn.forEach(function (b) { b.addEventListener('click', function () { vybir(b.dataset.m) }) });
    vybir(String(new Date().getMonth()));
  })();

  // зміст сторінки: розділи угорі там, де списку ще не було, і кнопка «Зміст», поки гортаєш
  (function () {
    var tabs = document.querySelector('.p-n'); if (!tabs || !document.getElementById('zmist') || !window.HTMLDialogElement) return;
    function rozdily() {
      return A('main h2').filter(function (h) { return !h.closest('dialog, nav, footer') && h.getClientRects().length });
    }
    var hs = rozdily(); if (hs.length < 3) return;
    hs.forEach(function (h, i) { if (!h.id) h.id = 'r-' + (i + 1); h.classList.add('p-zh') });
    function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e }
    function nazva(h) { return h.textContent.replace(/\s+/g, ' ').trim() }

    var d = el('dialog', 'p-zd'), dh = el('div', 'p-zd-h'), x = el('button', '', '×'), ol = el('ol');
    d.setAttribute('aria-label', 'Зміст сторінки'); x.type = 'button'; x.setAttribute('aria-label', 'Закрити');
    dh.appendChild(el('b', '', 'Зміст сторінки')); dh.appendChild(x); d.appendChild(dh); d.appendChild(ol); document.body.appendChild(d);
    function vidkryty() {
      var poriv = innerHeight * .4, tut = null;
      ol.textContent = '';
      rozdily().forEach(function (h) {
        var li = el('li'), a = el('a', '', nazva(h)); a.href = '#' + h.id; li.appendChild(a); ol.appendChild(li);
        if (h.getBoundingClientRect().top < poriv) tut = a;
      });
      if (tut) tut.setAttribute('aria-current', 'true');
      d.showModal();
      (tut || ol.querySelector('a')).focus();
    }
    x.addEventListener('click', function () { d.close() });
    d.addEventListener('click', function (e) { if (e.target === d) d.close() });
    // перехід одразу на місце; підправляємо, бо довгі списки й картинки вище можуть змінити висоту
    function pereity(e) {
      var a = e.target.closest('a'), h = a && document.getElementById(a.hash.slice(1)); if (!h) return;
      e.preventDefault(); if (d.open) d.close();
      var tsil = function () { h.scrollIntoView({ behavior: 'instant', block: 'start' }) };
      h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); history.replaceState(null, '', '#' + h.id);
      tsil();
      var chasy = [60, 250, 600].map(function (t) { return setTimeout(tsil, t) });
      // щойно людина гортає сама, більше не підправляємо
      ;['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (n) {
        addEventListener(n, function () { chasy.forEach(clearTimeout) }, { once: true, passive: true });
      });
    }
    ol.addEventListener('click', pereity);

    var kn = el('button', 'p-zb', 'Зміст'); kn.type = 'button'; kn.hidden = true; kn.setAttribute('aria-haspopup', 'dialog');
    kn.addEventListener('click', vidkryty); document.body.appendChild(kn);
    function pokazaty() { kn.hidden = scrollY < innerHeight * .9 }
    addEventListener('scroll', pokazaty, { passive: true }); pokazaty();

    if (document.querySelector('.p-zm, .i-zm, .f-n, .j-n, .k-zm, .h-st, .pb-zm')) return;
    var v = el('nav', 'p-zv p-w'), ul = el('ul'), v1 = el('button', '', 'Зміст сторінки'); v.setAttribute('aria-label', 'Розділи сторінки');
    hs.forEach(function (h) { var li = el('li'), a = el('a', '', nazva(h)); a.href = '#' + h.id; li.appendChild(a); ul.appendChild(li) });
    v1.type = 'button'; v1.setAttribute('aria-haspopup', 'dialog'); v1.addEventListener('click', vidkryty); ul.addEventListener('click', pereity);
    v.appendChild(ul); v.appendChild(v1); tabs.parentNode.insertBefore(v, tabs.nextSibling);
  })();
})();
