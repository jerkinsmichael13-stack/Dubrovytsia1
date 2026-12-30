/* Головна «Піари»: світло йде за мишкою, порошинки в промені, котра година в монастирі. */
(function () {
  var h = document.getElementById('hH'), d = document.getElementById('hD'), c = document.getElementById('hC'), i = h && h.querySelector('.p-h-i');
  if (!h || !d) return;
  var tykho = matchMedia('(prefers-reduced-motion: reduce)').matches, mysha = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var W = 0, H = 0, sx = 0, sy = 0, x = 0, y = 0, tx = 0, ty = 0, g = null, P = [], vydno = true, ruh = 0, q = null, w = 0, v = 0, t0 = 0;
  function rozmir() {
    W = h.clientWidth; H = h.clientHeight; var ri = i.getBoundingClientRect(), rh = h.getBoundingClientRect(); sx = ri.left - rh.left + ri.width * (W < 760 ? .56 : .5); sy = ri.height * .3;          // спокійне місце: головний вівтар
    if (!ruh) { x = tx = sx; y = ty = sy } 
    w = d.width = Math.ceil(W / 5); v = d.height = Math.ceil(H / 5); q = d.getContext && d.getContext('2d'); if (q) { d.style.background = 'none'; svitlo(tykho || t0 ? 1 : .4) }
    if (tykho || !c.getContext) return;
    var k = Math.min(devicePixelRatio || 1, 1.5); c.width = W * k; c.height = H * k; g = c.getContext('2d'); g.setTransform(k, 0, 0, k, 0, 0);
    P = []; for (var n = Math.min(90, W / 14 | 0); n--;) P.push([Math.random() * W, Math.random() * H, .5 + Math.random() * 1.6, (Math.random() - .5) * .16, -.05 - Math.random() * .16, Math.random() * 6.3]);
  }
  // темрява з колом світла: полотно вп’ятеро дрібніше за екран, браузер його розтягує
  function svitlo(k) {
    if (!q) return; var r = Math.max(w, v) * .82, a = q.createRadialGradient(x / 5, y / 5, 0, x / 5, y / 5, r), e = Math.min(1, k);
    a.addColorStop(0, 'rgba(255,196,104,.17)'); a.addColorStop(.12 * e, 'rgba(255,186,92,.07)'); a.addColorStop(.26 * e, 'rgba(12,7,2,.26)'); a.addColorStop(.62 * e, 'rgba(12,7,2,.7)'); a.addColorStop(1, 'rgba(12,7,2,.8)');
    q.clearRect(0, 0, w, v); q.fillStyle = a; q.fillRect(0, 0, w, v);
  }
  function kadr(t) {
    if (!vydno) return;
    if (!ruh) { tx = sx + Math.sin(t / 5200) * W * .06; ty = sy + Math.cos(t / 6700) * H * .06 }
    x += (tx - x) * .06; y += (ty - y) * .06; t0 = t0 || t; var z0 = Math.min(1, (t - t0) / 2400); svitlo(.4 + .6 * (1 - Math.pow(1 - z0, 3)));
    if (g) {
      g.clearRect(0, 0, W, H); var R = Math.max(W, H) * .36;
      for (var n = 0; n < P.length; n++) {
        var p = P[n]; p[0] += p[3] + Math.sin(t / 1900 + p[5]) * .12; p[1] += p[4]; if (p[1] < -4) { p[1] = H + 4; p[0] = Math.random() * W } if (p[0] < -4) p[0] = W; if (p[0] > W + 4) p[0] = 0;
        var a = 1 - Math.hypot(p[0] - x, p[1] - y) / R; if (a <= 0) continue;
        g.globalAlpha = a * (.45 + .35 * Math.sin(t / 900 + p[5])); g.fillStyle = '#ffe2a6'; g.beginPath(); g.arc(p[0], p[1], p[2], 0, 6.3); g.fill();
      }
    }
    requestAnimationFrame(kadr);
  }
  rozmir(); addEventListener('resize', rozmir);
  if (!tykho) {
    if (mysha) {
      h.addEventListener('pointermove', function (e) { var r = h.getBoundingClientRect(); ruh = 1; tx = e.clientX - r.left; ty = e.clientY - r.top });
      h.addEventListener('pointerleave', function () { ruh = 0 });
    }
    if ('IntersectionObserver' in window) new IntersectionObserver(function (z) { var b = z[0].isIntersecting; if (b && !vydno) { vydno = true; requestAnimationFrame(kadr) } else vydno = b }).observe(h);
    requestAnimationFrame(kadr);
  }

  // котра година в Дубровиці й що за розпорядком 1805 року робили ченці
  var L = [[0, 'О цій порі 1805 року монастир спав. О п’ятій у костелі дзвонили на молитву.'], [5, 'О цій порі 1805 року ченці сходилися на ранкові роздуми й ішли молитися до костелу.'], [7, 'О цій порі 1805 року в костелі одна за одною йшли меси. Першу, о сьомій, правили для учнів.'],
    [11, 'О цій порі 1805 року ченці обідали в трапезній і слухали читання.'], [12, 'О цій порі 1805 року кожен був при своїй роботі. Що саме тоді робили, розпорядок не каже.'], [17, 'О п’ятій вечора 1805 року дзвонили на молитву. За годину ченці сходилися на спільну молитву на чотках.'],
    [18, 'О цій порі 1805 року ченці разом читали коротку молитву на чотках, а потім вечеряли.'], [20, 'О цій порі 1805 року ченці востаннє за день молилися разом у трапезній.'], [21, 'О цій порі 1805 року день у монастирі вже скінчився. Наступний дзвін був о п’ятій ранку.']];
  var z = document.getElementById('hZ'), li = document.querySelector('.h-den'), so = document.querySelector('#hA circle');
  function chas() {
    var a, q; try { a = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Kyiv', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).format(new Date()).split(':') } catch (e) { return }
    q = +a[0] + a[1] / 60; var t = L[0][1]; L.forEach(function (r) { if (q >= r[0]) t = r[1] });
    z.querySelector('b').textContent = +a[0] + ':' + a[1]; z.querySelector('span').textContent = t;
    if (!li || !so) return;
    var den = q >= 6 && q < 18, f = den ? (q - 6) / 12 : ((q + 6) % 24) / 12, u = Math.PI * (1 - f);        // удень дугою йде сонце, уночі місяць
    so.setAttribute('cx', 200 + 180 * Math.cos(u)); so.setAttribute('cy', 200 - 180 * Math.sin(u)); so.setAttribute('fill', den ? '#ffc93c' : '#f3ecd9'); so.setAttribute('r', den ? 20 : 15);
    var K = den ? (q < 8 || q > 16 ? ['#e9b98a', '#f3dcb4', '#2b2115'] : ['#9cc3cf', '#dcebe6', '#15302c']) : ['#141d36', '#3b3a55', '#f3ecd9'];
    ['--h-n1', '--h-n2', '--h-nt'].forEach(function (n, m) { li.style.setProperty(n, K[m]) });
  }
  chas(); setInterval(chas, 20000);
})();
