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

  // записи хроніки
  var tb = A('#pKe [role=tab]');
  function pick(i, f) {
    tb.forEach(function (b, k) { b.setAttribute('aria-selected', k === i); b.tabIndex = k === i ? 0 : -1; document.getElementById(b.getAttribute('aria-controls')).hidden = k !== i });
    if (f) tb[i].focus();
  }
  tb.forEach(function (b, i) {
    b.addEventListener('click', function () { pick(i) });
    b.addEventListener('keydown', function (e) {
      var d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (d) { e.preventDefault(); pick((i + d + tb.length) % tb.length, true) }
    });
  });

  // список із пошуком і кнопками
  function filt(inp, btns, items, key, done) {
    var g = '', tx = items.map(function (l) { return norm(l.textContent) });
    function run() {
      var q = norm(inp.value).split(/\s+/).filter(Boolean), n = 0;
      items.forEach(function (l, i) { var ok = (!g || l.dataset[key] === g) && q.every(function (w) { return tx[i].indexOf(w) >= 0 }); l.hidden = !ok; if (ok) n++ });
      done(n);
    }
    inp.addEventListener('input', run);
    btns.forEach(function (b) { b.addEventListener('click', function () { g = b.dataset[key]; btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b) }); run() }) });
  }
  var sl = function (n) { var a = n % 10, b = n % 100; return a === 1 && b !== 11 ? 'ім’я' : a > 1 && a < 5 && (b < 12 || b > 14) ? 'імені' : 'імен' };
  filt($('#pUq'), A('#pUc button'), A('#pUl li'), 'y', function (n) { $('#pUn').textContent = n ? n + ' ' + sl(n) : 'Такого імені в цих списках немає'; $('#pUl').scrollTop = 0 });
  var dl = A('#pDl li'), dv = $('#pDv'), usi = false, KIL = matchMedia('(max-width:760px)').matches ? 6 : 12;
  function docs(n) {
    var f = $('#pDq').value.trim() || $('#pDg [aria-pressed=true]').dataset.g, k = 0;
    $('#pD0').hidden = n > 0; dv.hidden = !!f || usi;
    if (!f && !usi) dl.forEach(function (l) { l.hidden = ++k > KIL });
  }
  filt($('#pDq'), A('#pDg button'), dl, 'g', docs); docs(dl.length);
  dv.addEventListener('click', function () { usi = true; dl.forEach(function (l) { l.hidden = false }); dv.hidden = true; $('a', dl[KIL]).focus({ preventScroll: true }) });

  // на телефоні довгий розділ відкривається кнопкою
  A('.p-ch .p-tx,.p-sh-b .p-tx').forEach(function (x) {
    if (A('p', x).length < 4) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'p-ma'; b.textContent = 'Читати далі'; x.classList.add('zh'); x.appendChild(b);
    b.addEventListener('click', function () { x.classList.remove('zh'); b.remove() });
  });
})();
