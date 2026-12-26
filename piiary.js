/* «Піари в Дубровиці»: навігація, записи хроніки, пошук учнів, добірка документів */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s) }, A = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)) };
  var norm = function (s) { return s.toLowerCase().replace(/[’'ʼ]/g, '').replace(/ґ/g, 'г') };

  // поточний розділ
  var ln = A('.p-n a'), sec = ln.map(function (a) { return document.getElementById(a.hash.slice(1)) }), cur = null;
  function mark() {
    var y = innerHeight * .35, k = -1;
    sec.forEach(function (s, i) { if (s && s.getBoundingClientRect().top < y) k = i });
    if (k === cur) return; cur = k;
    ln.forEach(function (a, i) { if (i === k) { a.setAttribute('aria-current', 'true'); var o = a.closest('ol'); o.scrollTo({ left: a.offsetLeft - o.clientWidth / 2 + a.offsetWidth / 2 }) } else a.removeAttribute('aria-current') });
  }
  var t; addEventListener('scroll', function () { if (!t) t = requestAnimationFrame(function () { t = 0; mark() }) }, { passive: true }); mark();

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
  $('#pNas').addEventListener('click', function () { pick((tek + 1) % tb.length); var y = $('#pKe').getBoundingClientRect().top - 130; scrollBy({ top: y, behavior: 'smooth' }) });

  var tel = matchMedia('(max-width:760px)').matches;
  // учні
  (function () {
    var li = A('#pUl li'), q = $('#pUq'), yb = A('#pUc [data-y]').filter(function (b) { return b.tagName === 'BUTTON' }), db = A('#pDm button'), ud = $('#pUd'), uv = $('#pUv');
    var tx = li.map(function (l) { return norm(l.textContent + ' ' + l.dataset.p) }), y = '', h = '', max = tel ? 8 : 16, kil = max;
    var sl = function (n) { var a = n % 10, b = n % 100; return a === 1 && b !== 11 ? 'ім’я' : a > 1 && a < 5 && (b < 12 || b > 14) ? 'імені' : 'імен' };
    function run() {
      var w = norm(q.value).split(/\s+/).filter(Boolean), n = 0;
      li.forEach(function (l, i) { var ok = (!y || l.dataset.y === y) && (!h || l.dataset.h === h) && w.every(function (s) { return tx[i].indexOf(s) >= 0 }); if (ok) n++; l.hidden = !ok || n > kil });
      $('#pUn').textContent = n ? n + ' ' + sl(n) : 'Такого імені в цих списках немає'; uv.hidden = n <= kil;
      yb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.y === y) }); db.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.h === h) });
      ud.hidden = !h; if (h) $('span', ud).textContent = $('#pDm [data-h=' + h + '] b').textContent;
    }
    q.addEventListener('input', function () { kil = max; run() });
    yb.forEach(function (b) { b.addEventListener('click', function () { y = b.dataset.y; if (y !== '1798') h = ''; kil = max; run() }) });
    db.forEach(function (b) { b.addEventListener('click', function () { h = b.dataset.h; y = '1798'; q.value = ''; kil = max; run(); $('#pUc').scrollIntoView({ behavior: 'smooth' }) }) });
    $('button', ud).addEventListener('click', function () { h = ''; y = ''; run(); q.focus() });
    uv.addEventListener('click', function () { var k = kil; kil += tel ? 16 : 40; run(); var v = li.filter(function (l) { return !l.hidden }); if (v[k]) { v[k].tabIndex = -1; v[k].focus({ preventScroll: true }) } });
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
    var li = A('#pDl li'), q = $('#pDq'), gb = A('#pDg button'), dv = $('#pDv'), g = '', usi = false, max = tel ? 6 : 12, tx = li.map(function (l) { return norm(l.textContent) });
    function run() {
      var w = norm(q.value).split(/\s+/).filter(Boolean), n = 0, vs = usi || g || w.length;
      li.forEach(function (l, i) { var ok = (!g || l.dataset.g === g) && w.every(function (s) { return tx[i].indexOf(s) >= 0 }); if (ok) n++; l.hidden = !ok || !vs && n > max });
      $('#pD0').hidden = n > 0; dv.hidden = !!vs; $('#pDn').textContent = 'Знайдено: ' + n;
      gb.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.g === g) });
    }
    q.addEventListener('input', run);
    gb.forEach(function (b) { b.addEventListener('click', function () { g = b.dataset.g; run() }) });
    A('.p-fl a').forEach(function (a) { a.addEventListener('click', function () { g = a.dataset.g; q.value = ''; run() }) });
    dv.addEventListener('click', function () { usi = true; run(); $('a', li[max]).focus({ preventScroll: true }) });
    run();
  })();

  // на телефоні довгий розділ відкривається кнопкою
  A('.p-ch .p-tx,.p-sh-b .p-tx').forEach(function (x) {
    var p = A('p', x); if (p.length < 4) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'p-ma'; b.textContent = 'Читати далі'; x.classList.add('zh'); x.appendChild(b);
    b.addEventListener('click', function () { x.classList.remove('zh'); p[2].tabIndex = -1; p[2].focus({ preventScroll: true }); b.remove() });
  });
})();
