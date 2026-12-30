/* Газетний архів: нічний стіл архіваріуса.
   Вирізки з вибраних статей лежать на шкіряному бюварі; світло настільної лампи йде за курсором.
   Наведення піднімає вирізку, клацання відкриває переклад. Основний скрипт віддає window.psApi.
   Без WebGL лишається звичайний стос вирізок. */
(function () {
  'use strict';
  var host = document.getElementById('psDesk');
  var API = window.psApi;
  if (!host || !API) return;
  var hero = host.closest('.px-hero');
  var tag = document.getElementById('psDeskTag');
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var small = matchMedia('(max-width: 980px)');
  function hasGL() { try { var c = document.createElement('canvas'); return !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { return false; } }
  if (!hasGL()) return;

  var started = false;
  function start() {
    if (started) return; started = true;
    if (window.THREE) return init();
    var s = document.createElement('script'); s.src = 'three-r147.js'; s.async = true; s.onload = init; document.head.appendChild(s);
  }

  var T, renderer, scene, camera, lamp, lampTarget, desk, clips = [], dust, dustPos, dustCol, dustBase;
  var ray, mouse, plane, hit, aim, want, hover = -1, pointerIn = false, lastT = 0, visible = true, t0 = 0;
  var LIST = (API.desk || []).slice();

  /* ── фактура: горіх і шкіряний бювар із золотим тисненням ── */
  function deskTexture() {
    var W = 2048, H = 1280, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d');
    var g = ctx.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#2b1b10'); g.addColorStop(1, '#22150c');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    for (var i = 0; i < 260; i++) {           /* волокна горіха */
      var y = Math.random() * H, a = 0.04 + Math.random() * 0.08, amp = 6 + Math.random() * 22, fr = 0.002 + Math.random() * 0.004, ph = Math.random() * 6;
      ctx.strokeStyle = Math.random() < 0.5 ? 'rgba(90,58,30,' + a + ')' : 'rgba(8,4,2,' + (a * 1.4) + ')';
      ctx.lineWidth = 0.6 + Math.random() * 2.2; ctx.beginPath();
      for (var x = 0; x <= W; x += 16) { var yy = y + Math.sin(x * fr + ph) * amp + Math.sin(x * fr * 3.1 + ph) * amp * 0.25; if (x) ctx.lineTo(x, yy); else ctx.moveTo(x, yy); }
      ctx.stroke();
    }
    /* бювар */
    var bx = W * 0.43, by = H * 0.12, bw = W * 0.52, bh = H * 0.76;
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 8;
    ctx.fillStyle = '#3a1712'; ctx.fillRect(bx, by, bw, bh); ctx.restore();
    var lg = ctx.createRadialGradient(bx + bw * 0.5, by + bh * 0.45, 10, bx + bw * 0.5, by + bh * 0.5, bw * 0.7);
    lg.addColorStop(0, 'rgba(120,48,36,.35)'); lg.addColorStop(1, 'rgba(0,0,0,.25)'); ctx.fillStyle = lg; ctx.fillRect(bx, by, bw, bh);
    var nd = ctx.getImageData(bx | 0, by | 0, bw | 0, bh | 0), d = nd.data;   /* зерно шкіри */
    for (var k = 0; k < d.length; k += 4) { var n = (Math.random() - 0.5) * 16; d[k] += n; d[k + 1] += n * 0.7; d[k + 2] += n * 0.6; }
    ctx.putImageData(nd, bx | 0, by | 0);
    ctx.strokeStyle = 'rgba(205,165,80,.55)'; ctx.lineWidth = 3; ctx.strokeRect(bx + 22, by + 22, bw - 44, bh - 44);
    ctx.lineWidth = 1.2; ctx.strokeRect(bx + 32, by + 32, bw - 64, bh - 64);
    [[bx + 32, by + 32], [bx + bw - 32, by + 32], [bx + 32, by + bh - 32], [bx + bw - 32, by + bh - 32]].forEach(function (c) {
      ctx.beginPath(); ctx.arc(c[0], c[1], 7, 0, Math.PI * 2); ctx.fillStyle = 'rgba(205,165,80,.6)'; ctx.fill();
    });
    return cv;
  }

  /* вирізка: скан на папері, тонована, з нерівно відрізаним краєм */
  function clipCanvas(img, ar) {
    var W = 1024, H = Math.round(W / ar); if (H > 1024) { H = 1024; W = Math.round(H * ar); }
    var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d');
    ctx.beginPath();                                   /* ножиці не ріжуть ідеально рівно */
    var j = function () { return (Math.random() - 0.5) * 3; }, st = 24;
    ctx.moveTo(2 + j(), 2 + j());
    for (var x = st; x < W; x += st) ctx.lineTo(x, 2 + j());
    for (var y = st; y < H; y += st) ctx.lineTo(W - 2 + j(), y);
    for (x = W - st; x > 0; x -= st) ctx.lineTo(x, H - 2 + j());
    for (y = H - st; y > 0; y -= st) ctx.lineTo(2 + j(), y);
    ctx.closePath(); ctx.save(); ctx.clip();
    ctx.fillStyle = '#e9dfc6'; ctx.fillRect(0, 0, W, H);
    if (img) ctx.drawImage(img, 0, 0, W, H);
    ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = 'rgba(236,214,170,.55)'; ctx.fillRect(0, 0, W, H);
    var v = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.25, W / 2, H / 2, Math.max(W, H) * 0.72);
    v.addColorStop(0, 'rgba(255,255,255,1)'); v.addColorStop(1, 'rgba(170,135,85,1)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
    ctx.restore();
    return cv;
  }

  function curl(geo, w, h, seed) {
    var p = geo.attributes.position, cx = (seed % 2 ? 1 : -1), cy = (seed % 3 ? 1 : -1);
    for (var i = 0; i < p.count; i++) {
      var x = p.getX(i) / (w / 2), y = p.getY(i) / (h / 2);
      var z = 0.01 * w * x * x;                                   /* лагідний вигин уздовж */
      var c = Math.max(0, (x * cx + y * cy - 1.35)); z += c * c * 0.12;   /* загнутий кут */
      p.setZ(i, z);
    }
    geo.computeVertexNormals();
  }

  /* розкладка: сітка комірок на бюварі, у кожній одна вирізка з легким поворотом і зсувом,
     щоб вирізки не налазили одна на одну */
  function cells(n) {
    var sm = small.matches, cols = 3, rows = Math.ceil(n / cols);
    var x0 = sm ? 1.6 : 2.7, x1 = sm ? 9.8 : 10.9, z0 = sm ? -2.6 : -3.9, z1 = sm ? 3.6 : 4.1;
    var cw = (x1 - x0) / cols, ch = (z1 - z0) / rows, out = [];
    for (var i = 0; i < n; i++) {
      var r = Math.floor(i / cols), c = i % cols, sd = Math.sin(i * 12.9898 + 4.1) * 43758.5453, rnd = sd - Math.floor(sd), rnd2 = (rnd * 7.31) % 1;
      var shift = r % 2 ? cw * 0.18 : -cw * 0.12;   /* ряди зсунуті, як розкладають на столі руками */
      out.push({ x: x0 + cw * (c + 0.5) + shift + (rnd - 0.5) * 0.45, z: z0 + ch * (r + 0.5) + (rnd2 - 0.5) * 0.35, rot: (rnd2 - 0.5) * 0.36, cw: cw * 0.84, ch: ch * 0.84 });
    }
    return out;
  }

  function init() {
    T = window.THREE;
    renderer = new T.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(small.matches ? 1.5 : 2, window.devicePixelRatio || 1));
    renderer.setClearColor(0x120c07, 1);
    renderer.outputEncoding = T.sRGBEncoding;
    renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
    host.appendChild(renderer.domElement);
    scene = new T.Scene();
    camera = new T.PerspectiveCamera(34, 1, 0.1, 120);

    var dt = new T.CanvasTexture(deskTexture()); dt.encoding = T.sRGBEncoding; dt.anisotropy = renderer.capabilities.getMaxAnisotropy();
    desk = new T.Mesh(new T.PlaneGeometry(40, 25), new T.MeshStandardMaterial({ map: dt, roughness: 0.62, metalness: 0.05 }));
    desk.rotation.x = -Math.PI / 2; desk.position.x = 2; desk.receiveShadow = true; scene.add(desk);

    scene.add(new T.AmbientLight(0x5a3e26, 0.16));
    scene.add(new T.HemisphereLight(0x3a2a1c, 0x0a0604, 0.22));
    lamp = new T.SpotLight(0xffd39a, 3.4, 46, 0.36, 0.9, 1.3);
    lamp.position.set(5, 11, 3); lamp.castShadow = true;
    lamp.shadow.mapSize.set(small.matches ? 1024 : 2048, small.matches ? 1024 : 2048); lamp.shadow.bias = -0.0004; lamp.shadow.radius = 6;
    lamp.shadow.camera.near = 2; lamp.shadow.camera.far = 30;
    lampTarget = new T.Object3D(); lampTarget.position.set(5, 0, 0); scene.add(lampTarget); lamp.target = lampTarget;
    scene.add(lamp);

    ray = new T.Raycaster(); mouse = new T.Vector2(); plane = new T.Plane(new T.Vector3(0, 1, 0), 0); hit = new T.Vector3();
    aim = new T.Vector3(5, 0, 0.6); want = aim.clone();

    makeDust();
    resize();
    bind();
    if (LIST.length) build();
    hero.classList.add('has-desk');
    requestAnimationFrame(tick);
  }

  function makeDust() {
    var n = small.matches ? 220 : 520, g = new T.BufferGeometry();
    dustPos = new Float32Array(n * 3); dustCol = new Float32Array(n * 3); dustBase = new Float32Array(n * 4);
    for (var i = 0; i < n; i++) {
      dustBase[i * 4] = -2 + Math.random() * 14; dustBase[i * 4 + 1] = 0.4 + Math.random() * 6; dustBase[i * 4 + 2] = -6 + Math.random() * 11; dustBase[i * 4 + 3] = Math.random() * 100;
    }
    g.setAttribute('position', new T.BufferAttribute(dustPos, 3));
    g.setAttribute('color', new T.BufferAttribute(dustCol, 3));
    var sp = document.createElement('canvas'); sp.width = sp.height = 32; var c = sp.getContext('2d');
    var rg = c.createRadialGradient(16, 16, 0, 16, 16, 16); rg.addColorStop(0, 'rgba(255,255,255,1)'); rg.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = rg; c.fillRect(0, 0, 32, 32);
    dust = new T.Points(g, new T.PointsMaterial({ size: 0.07, map: new T.CanvasTexture(sp), vertexColors: true, transparent: true, depthWrite: false, blending: T.AdditiveBlending }));
    scene.add(dust);
  }

  function build() {
    clips.forEach(function (c) { scene.remove(c.m); }); clips = [];
    var n = Math.min(LIST.length, small.matches ? 6 : 9), lay = cells(n);
    LIST.slice(0, n).forEach(function (d, i) {
      var L = lay[i], c = { d: d, i: i, lift: 0, m: null, base: L };
      var mat = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, metalness: 0, side: T.DoubleSide, transparent: true, alphaTest: 0.5 });
      var m = new T.Mesh(new T.PlaneGeometry(1, 1, 24, 24), mat);
      m.rotation.x = -Math.PI / 2; m.rotation.z = L.rot;
      m.position.set(L.x, 0.02 + i * 0.05, L.z);
      m.castShadow = true; m.receiveShadow = true; m.userData.i = i;
      c.m = m; scene.add(m); clips.push(c);
      function shape(ar, img) {
        var w = Math.min(L.cw, L.ch * ar), h = w / ar;   /* уміщаємо в комірку зі збереженням пропорцій */
        var geo = new T.PlaneGeometry(w, h, 24, 24); curl(geo, w, h, i + 1);
        m.geometry.dispose(); m.geometry = geo;
        var tex = new T.CanvasTexture(clipCanvas(img, ar)); tex.encoding = T.sRGBEncoding; tex.anisotropy = 8;
        if (mat.map) mat.map.dispose(); mat.map = tex; mat.needsUpdate = true;
        c.w = w; c.h = h;
      }
      shape(0.72, null);
      var im = new Image(); im.crossOrigin = 'anonymous'; im.decoding = 'async';
      im.onload = function () { shape(im.naturalWidth / im.naturalHeight, im); };
      im.src = API.imgs(d)[0];
    });
  }

  function resize() {
    var w = host.clientWidth, h = host.clientHeight; if (!w || !h || !renderer) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    if (small.matches) { camera.fov = 40; camera.position.set(5.6, 13.5, 9.5); camera.lookAt(5.6, 0, 0.7); camera.setViewOffset(w, h, 0, -h * 0.26, w, h); }
    else { camera.fov = 34; camera.position.set(3.2, 12.5, 10.5); camera.lookAt(3.2, 0, 0.6); camera.clearViewOffset(); }
    camera.updateProjectionMatrix();
  }

  function tick(t) {
    requestAnimationFrame(tick);
    if (small.matches && lastT && t - lastT < 30) return;   /* на телефоні досить 30 кадрів */
    var dt = Math.min(0.05, (t - (lastT || t)) / 1000); lastT = t;
    if (!visible || document.hidden) return;
    var s = t / 1000;
    if (!pointerIn && !RM) { want.set(5.3 + Math.sin(s * 0.23) * 2.6, 0, 0.6 + Math.sin(s * 0.31 + 1) * 1.9); }
    aim.lerp(want, Math.min(1, dt * (pointerIn ? 4 : 1.2)));
    lampTarget.position.copy(aim);
    lamp.position.set(aim.x - 1.2, 11, aim.z + 2.4);
    clips.forEach(function (c) {
      var goal = c.i === hover ? 0.42 : 0;
      c.lift += (goal - c.lift) * Math.min(1, dt * 9);
      c.m.position.y = 0.02 + c.i * 0.05 + c.lift;
      c.m.rotation.x = -Math.PI / 2 + c.lift * 0.12;
    });
    if (dust) {
      for (var i = 0, n = dustPos.length / 3; i < n; i++) {
        var b = i * 4, ph = dustBase[b + 3];
        var x = dustBase[b] + Math.sin(s * 0.13 + ph) * 0.6, y = dustBase[b + 1] + Math.sin(s * 0.09 + ph * 1.7) * 0.35, z = dustBase[b + 2] + Math.cos(s * 0.11 + ph) * 0.6;
        dustPos[i * 3] = x; dustPos[i * 3 + 1] = y; dustPos[i * 3 + 2] = z;
        /* пил видно лише в конусі світла */
        var dx = x - aim.x, dz = z - aim.z, rr = 2.2 + (11 - y) * 0.15, k = Math.max(0, 1 - (dx * dx + dz * dz) / (rr * rr));
        k = k * k * (0.55 + 0.45 * Math.sin(s * 1.3 + ph * 3));
        dustCol[i * 3] = k * 1.0; dustCol[i * 3 + 1] = k * 0.82; dustCol[i * 3 + 2] = k * 0.55;
      }
      dust.geometry.attributes.position.needsUpdate = true; dust.geometry.attributes.color.needsUpdate = true;
    }
    renderer.render(scene, camera);
  }

  function setMouse(e) { var r = host.getBoundingClientRect(); mouse.x = (e.clientX - r.left) / r.width * 2 - 1; mouse.y = -(e.clientY - r.top) / r.height * 2 + 1; return r; }
  function pickAt() {
    ray.setFromCamera(mouse, camera);
    var h = ray.intersectObjects(clips.map(function (c) { return c.m; }), false);
    if (!h.length) return -1;
    var best = h[0].object.userData.i, by = -1;
    h.forEach(function (x) { if (x.object.position.y > by) { by = x.object.position.y; best = x.object.userData.i; } });
    return best;
  }
  function showTag(i, e, r) {
    if (i < 0) { tag.classList.remove('is-on'); return; }
    var d = clips[i].d;
    tag.querySelector('b').textContent = d.source + ', ' + API.fdate(d);
    tag.querySelector('span').textContent = d.headline;
    var x = e.clientX - r.left + 18, y = e.clientY - r.top + 18;
    x = Math.min(x, r.width - tag.offsetWidth - 10); y = Math.min(y, r.height - tag.offsetHeight - 10);
    tag.style.transform = 'translate(' + x + 'px,' + y + 'px)';
    tag.classList.add('is-on');
  }
  function bind() {
    var el = renderer.domElement;
    function move(e) {
      var r = setMouse(e); pointerIn = true;
      ray.setFromCamera(mouse, camera);
      if (ray.ray.intersectPlane(plane, hit)) { want.set(Math.max(-1, Math.min(11, hit.x)), 0, Math.max(-5, Math.min(5, hit.z))); }
      hover = pickAt(); host.classList.toggle('is-hot', hover >= 0); showTag(hover, e, r);
    }
    hero.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') move(e); });
    hero.addEventListener('pointerleave', function () { pointerIn = false; hover = -1; host.classList.remove('is-hot'); tag.classList.remove('is-on'); });
    el.addEventListener('click', function (e) { setMouse(e); var i = pickAt(); if (i >= 0) API.open(clips[i].d.id); });
    el.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') { move(e); } });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { visible = en[0].isIntersecting; }).observe(host);
    var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(resize, 100); });
  }

  function later(fn) {
    if (!small.matches) return fn();
    var go = function () { if (window.requestIdleCallback) requestIdleCallback(fn, { timeout: 1500 }); else setTimeout(fn, 600); };
    if (document.readyState === 'complete') go(); else addEventListener('load', go);
  }
  window.psDesk = function (list) { LIST = list; if (T) build(); };
  if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); later(start); } }, { rootMargin: '200px' }); io.observe(host); }
  else start();
})();
