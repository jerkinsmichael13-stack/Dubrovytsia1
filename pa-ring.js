/* Фотоархів: кружало часу.
   Світлини з відомим роком стоять колом на круглому столі, за порядком років; на краю стола вирізьблено роки.
   Обертання кола — рух у часі. Лицем назовні: ближчі показують світлину, дальні — зворот картки.
   Основний скрипт сторінки віддає window.paApi: thumb(), open(), cat, photos(). three.js вантажиться ліниво. */
(function () {
  'use strict';
  var host = document.getElementById('paRing');
  var API = window.paApi;
  if (!host || !API) return;
  var cover = host.closest('.cover');
  var label = document.getElementById('paRingLabel');
  var hint = document.getElementById('paRingHint');
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var small = matchMedia('(max-width: 760px)');

  function hasGL() { try { var c = document.createElement('canvas'); return !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { return false; } }
  /* без WebGL повертаємо темний перший екран зі стрічкою відбитків */
  function fallback() { cover.classList.remove('cover--ring'); ['.pr-engr'].forEach(function (q) { var e = cover.querySelector(q); if (e) e.remove(); }); host.remove(); }
  if (!hasGL()) { fallback(); return; }

  /* ── вибір світлин: рівно по хронології, без перекосу в один рік ── */
  function pick(all, n) {
    var ok = all.filter(function (p) { return p.exact && !p.trap && p.year >= 1800 && p.year < 2025 && /i\.imgur\.com\//.test(p.src) && p.cat !== 'aerial' && !p.place; });
    ok.sort(function (a, b) { return a.year - b.year || a.order - b.order; });
    var per = {}, cand = [];
    ok.forEach(function (p) { var k = p.year; if ((per[k] || 0) < 2) { per[k] = (per[k] || 0) + 1; cand.push(p); } });
    if (cand.length <= n) return cand;
    var out = [];
    for (var i = 0; i < n; i++) out.push(cand[Math.round(i * (cand.length - 1) / (n - 1))]);
    return out;
  }

  var started = false;
  function start() {
    if (started) return; started = true;
    if (window.THREE) return init();
    var s = document.createElement('script'); s.src = 'three-r147.js'; s.async = true;
    s.onload = init; s.onerror = fallback; document.head.appendChild(s);
  }

  /* шрифти полотен: той самий, що й у заголовку сторінки */
  var DISPLAY = (getComputedStyle(document.documentElement).getPropertyValue('--font-display') || '').trim() || 'Georgia, serif';
  var FACE = {
    year: function (px) { return 'italic 400 ' + px + 'px ' + DISPLAY; },
    /* на зворотах — курсивні цифри Playfair Display (OFL), окремий маленький файл лише з латиницею й цифрами */
    backYear: function (px) { return 'italic 400 ' + px + 'px "PA Ring Numerals", Georgia, serif'; },
    dial: function (px, strong) { return (strong ? 'italic 500 ' : 'italic 400 ') + px + 'px ' + DISPLAY; }
  };
  var numerals = window.FontFace ? new FontFace('PA Ring Numerals', 'url(pa-ring-numerals.woff2) format("woff2")', { style: 'italic', weight: '400' }) : null;
  var numeralsReady = numerals ? numerals.load().then(function (f) { document.fonts.add(f); }).catch(function () {}) : Promise.resolve();
  var fontReady = (document.fonts && document.fonts.load) ? Promise.all([numeralsReady, 
    document.fonts.load('italic 400 40px ' + DISPLAY), document.fonts.load('400 40px ' + DISPLAY), document.fonts.load('600 20px Manrope')
  ]).catch(function () {}) : Promise.resolve();

  /* ── палітри зворотів: кожна картка має свій колір, як картон старих ательє ── */
  var BACKS = [
    ['#ead3c8', '#7a3a2e'], ['#efdfa6', '#6b4a16'], ['#cdd6b9', '#2f4a2a'], ['#cfd9de', '#26405a'],
    ['#efe4cc', '#5a4326'], ['#2c2620', '#cfa95a'], ['#e5cfd8', '#5c2e44'], ['#d9cdb4', '#4a3a22']
  ];
  var MOUNTS = ['#f2ead9', '#ece2cc', '#e6dcc6', '#efe6d3', '#e4dccb'];

  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function grain(ctx, w, h, a) {
    var g = ctx.createImageData(w, h), d = g.data;
    for (var i = 0; i < d.length; i += 4) { var v = (Math.random() * 255) | 0; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = a; }
    var c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').putImageData(g, 0, 0);
    ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.drawImage(c, 0, 0); ctx.restore();
  }

  /* розмита копія для дальніх карток: зменшуємо вдвічі крок за кроком (так сусідні пікселі усереднюються,
     без рябих крапок), а відеокарта потім м'яко розтягує маленьке полотно */
  function soft(src, px) {
    var cur = src;
    while (cur.width / 2 >= px) {
      var c = document.createElement('canvas'); c.width = Math.round(cur.width / 2); c.height = Math.max(2, Math.round(cur.height / 2));
      var x = c.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.drawImage(cur, 0, 0, c.width, c.height); cur = c;
    }
    return cur;
  }

  /* лице картки: паспарту, золотий кант, світлина в сепії, рік олівцем унизу */
  function drawFront(cv, p, img, k) {
    var W = cv.width, H = cv.height, ctx = cv.getContext('2d');
    ctx.clearRect(0, 0, W, H);
    rr(ctx, 0, 0, W, H, W * 0.03); ctx.fillStyle = MOUNTS[k % MOUNTS.length]; ctx.fill();
    var m = W * 0.075, bot = H * 0.15, pw = W - 2 * m, ph = H - m - bot;
    ctx.fillStyle = '#c9b58c'; ctx.fillRect(m - 3, m - 3, pw + 6, ph + 6);           /* кант */
    ctx.strokeStyle = 'rgba(160,120,40,.75)'; ctx.lineWidth = 1.5; ctx.strokeRect(m - 6.5, m - 6.5, pw + 13, ph + 13);
    ctx.fillStyle = '#d8ccb2'; ctx.fillRect(m, m, pw, ph);
    if (img) {
      var ir = img.naturalWidth / img.naturalHeight, fr = pw / ph, sw, sh, sx, sy;
      if (ir > fr) { sh = img.naturalHeight; sw = sh * fr; sx = (img.naturalWidth - sw) / 2; sy = 0; } else { sw = img.naturalWidth; sh = sw / fr; sx = 0; sy = Math.max(0, (img.naturalHeight - sh) * 0.3); }
      ctx.drawImage(img, sx, sy, sw, sh, m, m, pw, ph);
      ctx.save(); ctx.globalCompositeOperation = 'color'; ctx.fillStyle = 'rgba(176,138,84,.38)'; ctx.fillRect(m, m, pw, ph); ctx.restore();   /* сепія */
      ctx.save(); ctx.globalCompositeOperation = 'multiply'; var vg = ctx.createRadialGradient(W / 2, m + ph / 2, Math.min(pw, ph) * 0.3, W / 2, m + ph / 2, Math.max(pw, ph) * 0.75); vg.addColorStop(0, 'rgba(255,255,255,1)'); vg.addColorStop(1, 'rgba(150,120,80,.9)'); ctx.fillStyle = vg; ctx.fillRect(m, m, pw, ph); ctx.restore();
    }
    ctx.fillStyle = 'rgba(70,52,26,.8)'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = FACE.year(Math.round(bot * 0.46));
    ctx.fillText(p.date, W / 2, H - bot * 0.5);
    grain(ctx, W, H, 18);
  }

  /* зворот: кольоровий картон із подвійною рамкою, віньєткою й роком; без дрібного тексту,
     щоб і розмитий здалеку він лишався гарною кольоровою плямою */
  function drawBack(cv, p, k) {
    var W = cv.width, H = cv.height, ctx = cv.getContext('2d'), pal = BACKS[k % BACKS.length], bg = pal[0], ink = pal[1];
    rr(ctx, 0, 0, W, H, W * 0.03); ctx.fillStyle = bg; ctx.fill();
    var sh = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.2, W / 2, H / 2, Math.max(W, H) * 0.75);
    sh.addColorStop(0, 'rgba(255,255,255,.18)'); sh.addColorStop(1, 'rgba(0,0,0,.12)'); ctx.fillStyle = sh; rr(ctx, 0, 0, W, H, W * 0.03); ctx.fill();
    ctx.strokeStyle = ink; ctx.globalAlpha = 0.55;
    ctx.lineWidth = W * 0.008; ctx.strokeRect(W * 0.07, W * 0.07, W * 0.86, H - W * 0.14);
    ctx.lineWidth = W * 0.003; ctx.strokeRect(W * 0.095, W * 0.095, W * 0.81, H - W * 0.19);
    var cx = W / 2, cy = H / 2;
    ctx.globalAlpha = 0.8; ctx.fillStyle = ink; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = FACE.backYear(Math.round(Math.min(W * 0.24, H * 0.3)));
    ctx.fillText(String(p.year), cx, cy + H * 0.015);
    /* віньєтка над і під роком */
    ctx.globalAlpha = 0.5; ctx.lineWidth = W * 0.004;
    [-1, 1].forEach(function (d) {
      var y = cy + d * H * 0.2;
      ctx.beginPath(); ctx.moveTo(cx - W * 0.2, y); ctx.lineTo(cx - W * 0.03, y); ctx.moveTo(cx + W * 0.03, y); ctx.lineTo(cx + W * 0.2, y); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx, y - W * 0.022); ctx.lineTo(cx + W * 0.022, y); ctx.lineTo(cx, y + W * 0.022); ctx.lineTo(cx - W * 0.022, y); ctx.closePath(); ctx.fill();
    });
    ctx.globalAlpha = 1;
    grain(ctx, W, H, 16);
  }

  /* ── сцена ── */
  var T, renderer, scene, camera, ring, disc, dial, cards = [], items = [], N = 32, R = 9;
  var theta = 0, vel = 0, target = null, drag = null, hoverI = -1, frontI = -1, lastT = 0, idleUntil = 0, visible = true, built = false;
  var ray, mouse, fogCol, frontSpot, camBase = null, introT0 = 0, intro = RM ? 1 : 0, par = { x: 0, y: 0, tx: 0, ty: 0 };

  function cssVar(n, d) { var v = getComputedStyle(cover).getPropertyValue(n).trim(); return v || d; }

  function init() {
    T = window.THREE;
    renderer = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(small.matches ? 1.5 : 2, window.devicePixelRatio || 1));
    renderer.outputEncoding = T.sRGBEncoding;
    renderer.shadowMap.enabled = !small.matches; renderer.shadowMap.type = T.PCFSoftShadowMap;
    host.appendChild(renderer.domElement);
    scene = new T.Scene();
    fogCol = new T.Color(cssVar('--ring-fog', '#efe8da'));
    scene.fog = new T.Fog(fogCol, 13, 38);
    camera = new T.PerspectiveCamera(30, 1, 0.1, 100);

    scene.add(new T.HemisphereLight(0xfff6e6, 0xcdbfa6, 0.85));
    var sun = new T.DirectionalLight(0xfff1dc, 0.75); sun.position.set(-6, 14, 10);
    sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
    var sc = sun.shadow.camera; sc.left = -14; sc.right = 14; sc.top = 14; sc.bottom = -14; sc.near = 1; sc.far = 40; sun.shadow.radius = 4; sun.shadow.bias = -0.0005;
    scene.add(sun);
    /* тепле світло на передню картку: погляд сам іде туди */
    var spot = new T.SpotLight(0xffe2b8, 0.9, 30, 0.42, 1, 1.2);
    spot.position.set(0, 8, 16); spot.target.position.set(0, 0.6, 8.6); scene.add(spot); scene.add(spot.target);
    frontSpot = spot;

    ring = new T.Group(); scene.add(ring);
    ray = new T.Raycaster(); mouse = new T.Vector2(-9, -9);
    resize();
    bindInput();
    if (API.photos().length) build(API.photos());
    requestAnimationFrame(tick);
  }

  function makeDisc() {
    if (disc) { ring.remove(disc); ring.remove(dial); }
    var top = new T.MeshStandardMaterial({ color: cssVar('--ring-top', '#f8f3e9'), roughness: 0.32, metalness: 0, transparent: true, opacity: 0.74, depthWrite: false });
    var side = new T.MeshStandardMaterial({ color: cssVar('--ring-side', '#e3d6bd'), roughness: 0.6 });
    /* високий постамент: його бік ховає відбитки, що виходять нижче стільниці */
    disc = new T.Mesh(new T.CylinderGeometry(R + 1.9, R + 1.9, 5, 160, 1, false), [side, top, side]);
    disc.position.y = -2.5; disc.receiveShadow = true; disc.renderOrder = 1;
    ring.add(disc);
    /* непрозоре дно під відбитками: крізь стіл не просвічує тло сторінки */
    var base = new T.Mesh(new T.CircleGeometry(R + 1.9, 96), new T.MeshBasicMaterial({ color: cssVar('--ring-top', '#f8f3e9'), fog: true }));
    base.rotation.x = -Math.PI / 2; base.position.y = -2.4; disc.add(base); base.position.set(0, 0.11, 0);
    /* роки на краю стола */
    var S = 2048, cv = document.createElement('canvas'); cv.width = cv.height = S;
    var ctx = cv.getContext('2d'), c = S / 2, sc = c / (R + 1.9), ink = cssVar('--ring-ink', 'rgba(92,68,30,.78)');
    ctx.translate(c, c);
    ctx.strokeStyle = ink; ctx.fillStyle = ink;
    ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(0, 0, (R + 0.62) * sc, 0, Math.PI * 2); ctx.stroke();
    ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(0, 0, (R + 1.62) * sc, 0, Math.PI * 2); ctx.stroke();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    items.forEach(function (p, i) {
      var a = i / N * Math.PI * 2;
      ctx.save(); ctx.rotate(-a);
      var dec = i === 0 || Math.floor(p.year / 10) !== Math.floor(items[i - 1].year / 10);
      ctx.lineWidth = dec ? 2.2 : 1; ctx.beginPath(); ctx.moveTo(0, (R + 0.62) * sc); ctx.lineTo(0, (R + (dec ? 0.86 : 0.74)) * sc); ctx.stroke();
      ctx.font = FACE.dial(Math.round(sc * (dec ? 0.3 : 0.24)), dec);
      ctx.fillText(String(p.year), 0, (R + 1.12) * sc);
      ctx.restore();
    });
    var tex = new T.CanvasTexture(cv); tex.encoding = T.sRGBEncoding; tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    dial = new T.Mesh(new T.PlaneGeometry(2 * (R + 1.9), 2 * (R + 1.9)), new T.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, fog: true }));
    dial.rotation.x = -Math.PI / 2; dial.position.y = 0.004; dial.renderOrder = 2;
    ring.add(dial);
  }

  function build(all) {
    if (!T) return;
    N = small.matches ? 22 : 28;
    var list = pick(all, N);
    if (list.length < 12) return;
    var keepYear = built && items[frontIndex()] ? items[frontIndex()].year : 1925;
    items = list; N = items.length;
    R = small.matches ? 6 : 7.6;
    cards.forEach(function (c) { ring.remove(c.g); ring.remove(c.rg); });
    cards = [];
    fontReady.then(function () {
      makeDisc();
      var gold = new T.MeshStandardMaterial({ color: 0xb08a45, roughness: 0.38, metalness: 0.55 });
      var edgeMat = new T.MeshStandardMaterial({ color: 0xe8dcc3, roughness: 0.8 });
      items.forEach(function (p, i) {
        var g = new T.Group(), a = i / N * Math.PI * 2;
        g.position.set(Math.sin(a) * R, 0, Math.cos(a) * R); g.rotation.y = a;
        var inner = new T.Group(); inner.rotation.x = -0.07; g.add(inner);
        var fm = new T.MeshStandardMaterial({ roughness: 0.55, transparent: true, alphaTest: 0.02 });
        var bm = new T.MeshStandardMaterial({ roughness: 0.6, transparent: true, alphaTest: 0.02 });
        var rfm = new T.MeshBasicMaterial({ transparent: true, opacity: 0.3, depthWrite: false }), rbm = new T.MeshBasicMaterial({ transparent: true, opacity: 0.3, depthWrite: false });
        var plane = new T.PlaneGeometry(1, 1);
        var front = new T.Mesh(plane, fm), back = new T.Mesh(plane, bm), edge = new T.Mesh(new T.BoxGeometry(1, 1, 1), edgeMat);
        back.rotation.y = Math.PI;
        front.castShadow = back.castShadow = edge.castShadow = true;
        inner.add(front); inner.add(back); inner.add(edge);
        var stand = new T.Mesh(new T.BoxGeometry(0.42, 0.07, 0.16), gold); stand.position.set(0, 0.035, 0.02); stand.castShadow = true; g.add(stand);
        /* відбиток у полірованому столі */
        var rg = new T.Group(); rg.position.copy(g.position); rg.rotation.y = a; rg.scale.y = -1;
        var rinner = new T.Group(); rinner.rotation.x = -0.07; rg.add(rinner);
        var rf = new T.Mesh(plane, rfm), rb = new T.Mesh(plane, rbm);
        rb.rotation.y = Math.PI; rinner.add(rf); rinner.add(rb); rg.renderOrder = 0;
        ring.add(rg); ring.add(g);
        var c = { g: g, inner: inner, front: front, back: back, edge: edge, stand: stand, rg: rg, rinner: rinner, p: p, i: i, lift: 0, img: null, rise: RM ? 1 : 0, mag: 0 };
        /* полотно щоразу нове: змінювати розмір уже завантаженої текстури WebGL не дозволяє */
        function shape(w, h) {
          c.w = w; c.h = h;
          [front, back, rf, rb].forEach(function (m) { m.scale.set(w, h, 1); m.position.y = h / 2 + 0.06; });
          front.position.z = 0.012; back.position.z = -0.012; rf.position.z = 0.012; rb.position.z = -0.012;
          edge.scale.set(w * 0.995, h * 0.995, 0.022); edge.position.y = h / 2 + 0.06;
          var fc = document.createElement('canvas'), bc = document.createElement('canvas'), px = small.matches ? 384 : 512;
          fc.width = bc.width = px; fc.height = bc.height = Math.round(px * h / w);
          drawFront(fc, p, c.img, i); drawBack(bc, p, i);
          function tx(cv, sharp) { var t = new T.CanvasTexture(cv); t.encoding = T.sRGBEncoding; if (sharp) t.anisotropy = 4; else { t.generateMipmaps = false; t.minFilter = T.LinearFilter; } return t; }
          if (c.tx) c.tx.forEach(function (t) { t.dispose(); });
          /* три різкості: спереду чітко, збоку м'якше, позаду розмито, як на знімку з малою глибиною різкості */
          c.F = [tx(fc, 1), tx(soft(fc, 128)), tx(soft(fc, 40))];
          c.B = [tx(bc, 1), tx(soft(bc, 256))];
          c.tx = c.F.concat(c.B); c.lf = c.lb = -1;
          fm.map = rfm.map = c.F[0]; bm.map = rbm.map = c.B[0];
          fm.needsUpdate = bm.needsUpdate = rfm.needsUpdate = rbm.needsUpdate = true;
          c.fm = fm; c.bm = bm; c.rfm = rfm; c.rbm = rbm;
        }
        shape(1.52, 1.16);
        var im = new Image(); im.crossOrigin = 'anonymous'; im.decoding = 'async';
        im.onload = function () {
          c.img = im; var r = im.naturalWidth / im.naturalHeight;
          if (r < 0.95) shape(1.12, 1.5); else shape(1.52, 1.16);
        };
        im.src = API.thumb(p.src, 'l');
        front.userData.i = back.userData.i = edge.userData.i = i;
        cards.push(c);
      });
      theta = -indexAngle(Math.max(0, indexOfYear(keepYear))); target = null; vel = 0;
      built = true;
      cover.classList.add('has-ring');
      if (intro < 1) label.classList.add('is-intro');
      updateFront(true);
    });
  }

  function indexOfYear(y) { var b = 0; items.forEach(function (p, i) { if (p.year <= y) b = i; }); return b; }
  function indexAngle(i) { return i / N * Math.PI * 2; }
  function frontIndex() { var k = Math.round(-theta / (Math.PI * 2) * N); return ((k % N) + N) % N; }

  /* ── кадр ── */
  function resize() {
    var w = host.clientWidth, h = host.clientHeight;
    if (!w || !h || !renderer) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    var sm = small.matches;
    camera.fov = sm ? 38 : 30;
    var Rr = sm ? 6 : 7.6;
    camBase = { p: new T.Vector3(0, sm ? 3.1 : 3.0, Rr + (sm ? 7.4 : 8.2)), l: new T.Vector3(0, sm ? 0.55 : 0.7, Rr - 0.6) };
    if (frontSpot) { frontSpot.position.set(0, 8, Rr + 8); frontSpot.target.position.set(0, 0.6, Rr); }
    placeCamera();
    /* кружало праворуч від тексту: зсуваємо проєкцію, не саму сцену */
    var f = Math.max(0.08, Math.min(0.21, 0.08 + (w - 1000) * 0.13 / 500));   /* на вужчих екранах менше зсуву, щоб етикетка вміщалась */
    if (!sm) camera.setViewOffset(w, h, -w * f, 0, w, h); else camera.clearViewOffset();
    camera.updateProjectionMatrix();
  }

  var tmpP, tmpL, wp = null, fadeL = 0.37;
  function ease(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function placeCamera() {
    if (!camBase) return;
    tmpP = tmpP || new T.Vector3(); tmpL = tmpL || new T.Vector3();
    var e = ease(Math.min(1, intro)), k = 1 - e;
    /* вступ: камера спускається згори до столу */
    tmpP.copy(camBase.p).add(new T.Vector3(0, 6.5 * k, 4.5 * k));
    tmpL.copy(camBase.l).add(new T.Vector3(0, -0.8 * k, -3 * k));
    tmpP.x += par.x * 0.55; tmpP.y += par.y * 0.3;
    camera.position.copy(tmpP); camera.lookAt(tmpL);
  }

  function updateFront(force) {
    var f = frontIndex();
    if (f === frontI && !force) return;
    frontI = f;
    var p = items[f]; if (!p) return;
    label.classList.add('is-swap');
    clearTimeout(label._t);
    label._t = setTimeout(function () {
      label.querySelector('.pr-y').textContent = p.date;
      label.querySelector('.pr-t').textContent = p.title;
      label.querySelector('.pr-m').textContent = [(API.cat && API.cat[p.cat]) || '', (f + 1) + ' з ' + N].filter(Boolean).join(' · ');
      label.querySelector('.pr-o').setAttribute('aria-label', 'Відкрити світлину: ' + p.title);
      label.classList.remove('is-swap');
    }, force || RM ? 0 : 160);
  }

  var v3;
  function placeLabel() {
    var c = cards[frontI]; if (!c) return;
    v3 = v3 || new T.Vector3();
    v3.set(c.w / 2 + 0.12, c.h + 0.06, 0.05); c.inner.localToWorld(v3); v3.project(camera);
    var x = (v3.x + 1) / 2 * host.clientWidth, y = (1 - v3.y) / 2 * host.clientHeight;
    if (small.matches) { label.style.transform = ''; return; }
    var lw = label.offsetWidth, maxX = host.clientWidth - lw - 16;
    label.style.transform = 'translate(' + Math.round(Math.min(maxX, x + 14)) + 'px,' + Math.round(Math.max(12, y)) + 'px)';
  }

  function tick(t) {
    requestAnimationFrame(tick);
    if (small.matches && lastT && t - lastT < 30) return;   /* на телефоні досить 30 кадрів */
    var dt = Math.min(0.05, (t - (lastT || t)) / 1000); lastT = t;
    if (!built || !visible || document.hidden) return;
    var step = Math.PI * 2 / N;
    if (drag) { /* кут ставить сам жест */ }
    else if (target !== null) { var d = target - theta; theta += d * Math.min(1, dt * 4.5); if (Math.abs(d) < 0.0004) { theta = target; target = null; } }
    else if (Math.abs(vel) > 0.002) { theta += vel * dt; vel *= Math.pow(0.04, dt); if (Math.abs(vel) < 0.06) { target = Math.round(theta / step) * step; vel = 0; } }
    else if (!RM && t > idleUntil && hoverI < 0) theta -= dt * step * 0.13;
    ring.rotation.y = theta;
    if (intro < 1) { introT0 = introT0 || t; intro = Math.min(1, (t - introT0) / 2800); if (intro >= 1) { label.classList.remove('is-intro'); } }   /* за годинником, а не за кадрами: на слабкому пристрої вступ не затягується */
    par.x += (par.tx - par.x) * Math.min(1, dt * 2.5); par.y += (par.ty - par.y) * Math.min(1, dt * 2.5);
    placeCamera();
    var f = frontIndex(), TAU = Math.PI * 2; wp = wp || new T.Vector3();
    cards.forEach(function (c, i) {
      /* вступ: картки, що лежали на столі, встають хвилею від передньої */
      if (c.rise < 1) {
        var rel0 = Math.abs(((i / N * TAU + theta) % TAU + TAU * 1.5) % TAU - Math.PI) ;
        var delay = 0.5 + rel0 / Math.PI * 1.4;
        c.rise = Math.max(0, Math.min(1, (intro * 2.8 - delay) / 0.9));
      }
      var r = c.rise, back = 1 - (1 - r) * (1 - r) * (1 - r) + Math.sin(r * Math.PI) * 0.06;
      var tilt = -Math.PI / 2 + (Math.PI / 2 - 0.07) * Math.min(1.04, back);
      /* передня картка більшає й виходить уперед */
      var phi = ((i / N * TAU + theta) % TAU + TAU * 1.5) % TAU - Math.PI, cs = Math.cos(phi);
      var magT = Math.pow(Math.max(0, cs), 80) * c.rise;
      c.mag += (magT - c.mag) * Math.min(1, dt * 7);
      var want = (i === hoverI ? 0.2 : 0);
      c.lift += (want - c.lift) * Math.min(1, dt * 8);
      var sc = 1 + 0.36 * c.mag;
      c.inner.rotation.x = c.rinner.rotation.x = tilt;
      c.inner.scale.set(sc, sc, sc); c.rinner.scale.set(sc, sc, sc);
      c.inner.position.set(0, c.lift + 0.05 * c.mag, 0.9 * c.mag); c.rinner.position.set(0, c.lift + 0.05 * c.mag, 0.9 * c.mag);
      c.stand.position.z = 0.02 + 0.9 * c.mag; c.stand.scale.setScalar(sc);
      /* картки, що заходять за текст ліворуч, тануть: там лишається видно план */
      if (!small.matches) {
        c.g.getWorldPosition(wp); wp.project(camera);
        var sx = (wp.x + 1) / 2, a = Math.max(0, Math.min(1, (sx - fadeL) / 0.12));
        if (a !== c.a) {
          c.a = a; var vis = a > 0.01; c.g.visible = c.rg.visible = vis;
          if (vis && c.fm) { c.fm.opacity = c.bm.opacity = a; c.rfm.opacity = c.rbm.opacity = 0.3 * a; }
        }
      }
      /* різкість за відстанню */
      if (c.F) {
        var lf = cs > 0.62 ? 0 : cs > 0.05 ? 1 : 2, lb = cs < -0.55 ? 1 : 0;   /* звороти лише трохи м'якші, без сильного розмиття */
        if (lf !== c.lf) { c.lf = lf; c.fm.map = c.rfm.map = c.F[lf]; c.fm.needsUpdate = c.rfm.needsUpdate = true; }
        if (lb !== c.lb) { c.lb = lb; c.bm.map = c.rbm.map = c.B[lb]; c.bm.needsUpdate = c.rbm.needsUpdate = true; }
      }
    });
    updateFront(false);
    placeLabel();
    renderer.render(scene, camera);
  }

  /* ── керування ── */
  function setMouse(e) { var r = host.getBoundingClientRect(); mouse.x = (e.clientX - r.left) / r.width * 2 - 1; mouse.y = -(e.clientY - r.top) / r.height * 2 + 1; }
  function hitAt(e) {
    setMouse(e); ray.setFromCamera(mouse, camera);
    var objs = []; cards.forEach(function (c) { if (c.g.visible && (c.a === undefined || c.a > 0.35)) objs.push(c.front, c.back, c.edge); });
    var h = ray.intersectObjects(objs, false)[0];
    return h ? h.object.userData.i : -1;
  }
  function bindInput() {
    var el = renderer.domElement;
    el.addEventListener('pointermove', function (e) {
      if (drag) {
        var dx = e.clientX - drag.x;
        if (!drag.moved && Math.abs(dx) > 5) { drag.moved = true; host.classList.add('is-drag'); try { el.setPointerCapture(e.pointerId); } catch (x) {} }
        if (drag.moved) {
          var k = Math.PI * 2 / N / (host.clientWidth * 0.09);
          var nt = drag.t0 + dx * k, now = performance.now();
          vel = (nt - theta) / Math.max(0.008, (now - drag.lt) / 1000); drag.lt = now;
          theta = nt;
        }
        return;
      }
      if (e.pointerType !== 'mouse') return;
      var i = hitAt(e); hoverI = i; host.classList.toggle('is-hot', i >= 0);
    });
    el.addEventListener('pointerleave', function () { hoverI = -1; host.classList.remove('is-hot'); idleUntil = performance.now() + 1500; });
    cover.addEventListener('pointermove', function (e) { if (e.pointerType !== 'mouse' || RM) return; var r = cover.getBoundingClientRect(); par.tx = ((e.clientX - r.left) / r.width - 0.6) * 2; par.ty = ((e.clientY - r.top) / r.height - 0.5) * -2; });
    cover.addEventListener('pointerleave', function () { par.tx = par.ty = 0; });
    el.addEventListener('pointerdown', function (e) { if (e.button) return; drag = { x: e.clientX, t0: theta, lt: performance.now(), moved: false }; vel = 0; target = null; });
    window.addEventListener('pointerup', function (e) {
      if (!drag) return; var d = drag; drag = null; host.classList.remove('is-drag'); idleUntil = performance.now() + 7000;
      if (hint) hint.classList.add('is-gone');
      if (d.moved) { vel = Math.max(-4, Math.min(4, vel)); return; }
      var i = hitAt(e); if (i < 0) return;
      if (i === frontIndex()) API.open(items, i); else goTo(i);
    });
    host.addEventListener('keydown', function (e) {
      var f = frontIndex();
      if (e.key === 'ArrowRight') { goTo((f + 1) % N); e.preventDefault(); }
      else if (e.key === 'ArrowLeft') { goTo((f - 1 + N) % N); e.preventDefault(); }
      else if (e.key === 'Enter' && e.target === host) { API.open(items, f); e.preventDefault(); }
    });
    label.querySelector('.pr-o').addEventListener('click', function () { API.open(items, frontIndex()); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { visible = en[0].isIntersecting; }).observe(host);
    var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(resize, 100); });
    small.addEventListener && small.addEventListener('change', function () { resize(); build(API.photos()); });
    new MutationObserver(function () {
      fogCol.set(cssVar('--ring-fog', '#efe8da')); if (built) makeDisc();
    }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  }

  function goTo(i) {
    var step = Math.PI * 2 / N, want = -i * step;
    /* найкоротшим шляхом */
    var d = ((want - theta) % (Math.PI * 2) + Math.PI * 3) % (Math.PI * 2) - Math.PI;
    target = theta + d; vel = 0; idleUntil = performance.now() + 7000;
  }

  function later(fn) {
    if (!small.matches) return fn();
    var go = function () { if (window.requestIdleCallback) requestIdleCallback(fn, { timeout: 1500 }); else setTimeout(fn, 600); };
    if (document.readyState === 'complete') go(); else addEventListener('load', go);
  }
  window.paRingBuild = function (all) { if (T) build(all); };
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); later(start); } }, { rootMargin: '200px' });
    io.observe(host);
  } else start();
})();
