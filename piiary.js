/* «Піари в Дубровиці»: записи хроніки, список учнів, учителі за роками, добірка документів */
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

  // документи
  (function () {
    if (!$('#pDl')) return;
    var li = A('#pDl li'), q = $('#pDq'), gb = A('#pDg button'), dv = $('#pDv'), g = '', usi = false, max = tel ? 6 : 12, tx = li.map(function (l) { return norm(l.textContent) });
    function run() {
      var w = norm(q.value).split(/\s+/).filter(Boolean), n = 0, vs = usi || g || w.length;
      li.forEach(function (l, i) { var ok = (!g || l.dataset.g === g) && w.every(function (s) { return tx[i].indexOf(s) >= 0 }); if (ok) n++; l.hidden = !ok || !vs && n > max });
      $('#pD0').hidden = n > 0; dv.hidden = !!vs; $('#pDn').textContent = 'Знайдено: ' + n;
      gb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.g === g) });
    }
    q.addEventListener('input', run);
    gb.forEach(function (b) { b.addEventListener('click', function () { g = b.dataset.g; run() }) });
    var pg = /[?&]g=(\w+)/.exec(location.search); if (pg && gb.some(function (b) { return b.dataset.g === pg[1] })) g = pg[1];
    dv.addEventListener('click', function () { usi = true; run(); $('a', li[max]).focus({ preventScroll: true }) });
    run();
  })();

  // на телефоні довгий розділ відкривається кнопкою
  A('.p-ch .p-tx').forEach(function (x) {
    var p = A('p', x); if (p.length < 4) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'p-ma'; b.textContent = 'Читати далі'; x.classList.add('zh'); x.appendChild(b);
    b.addEventListener('click', function () { x.classList.remove('zh'); p[2].tabIndex = -1; p[2].focus({ preventScroll: true }); b.remove() });
  });
})();
