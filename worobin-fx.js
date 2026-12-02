/* «Бібліотека» у Воробині: час доби й старі світлини поверх моделі.
   ── Час доби: день, ранок у тумані над Горинню, сутінки, ніч. Світло переходить плавно; уночі світяться вікна й ліхтар
      у портику, над лугом літають світлячки, на небі зорі; уранці низький серпанок повільно сповзає схилом до ріки.
   ── Світлини: камера стає туди, звідки фотографували (позиції розв'язано за вікнами, колонами й димарями на знімках),
      і повзунком можна порівняти фото з моделлю.
   Підключення після x3d-extras.js:  <script src="worobin-fx.js" defer></script>; модель має віддати api з post, pose, light. */
(function(){
'use strict';
var D = document;
function el(tag, cls, html){ var e = D.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
function lerp(a, b, t){ return a + (b - a)*t; }
function ease(k){ return k < .5 ? 4*k*k*k : 1 - Math.pow(-2*k + 2, 3)/2; }

/* ── настрої: світло (як у sun-3d.js), обробка кадру, тло сторінки й атмосфера ── */
var MOODS = {
  day: {t: 'День', dir: [-.53, .69, .49], sunColor: '#ffeccd', sunI: 1.6, fillColor: '#d3dcff', fillI: .5, sky: '#fff4de', ground: '#3a3420', hemiI: .42, exposure: 1, env: 1, lamps: 0,
    mist: 0, flies: 0, stars: 0, bg: [0, 0, 0],
    pp: {bloom: .55, th: .9, sat: .96, contrast: .16, vig: 1.05, lift: [.008, .006, .002], shT: [.97, 1, 1.03], hiT: [1.04, 1, .94], vigC: [.86, .74, .58]}},
  morning: {t: 'Ранок у тумані', dir: [.8, .2, .56], sunColor: '#ffd8aa', sunI: .9, fillColor: '#c6cfdc', fillI: .5, sky: '#e3e6e4', ground: '#55574a', hemiI: .62, exposure: .92, env: .75, lamps: 0,
    mist: 1, flies: 0, stars: 0, bg: [1, 0, 0],
    pp: {bloom: .95, th: .72, sat: .8, contrast: .05, vig: .8, lift: [.05, .056, .062], shT: [.98, 1, 1.03], hiT: [1.03, 1.01, .97], vigC: [.8, .82, .85]}},
  dusk: {t: 'Сутінки', dir: [-.85, .08, -.52], sunColor: '#ff8746', sunI: 1.15, fillColor: '#6a76b4', fillI: .32, sky: '#a088b8', ground: '#2b2433', hemiI: .34, exposure: .82, env: .4, lamps: .75,
    mist: .18, flies: .55, stars: .3, bg: [0, 1, 0],
    pp: {bloom: 1.05, th: .78, sat: 1, contrast: .2, vig: 1.2, lift: [.012, .006, .022], shT: [.9, .95, 1.1], hiT: [1.08, .98, .86], vigC: [.62, .5, .62]}},
  night: {t: 'Ніч', dir: [.3, .62, .72], sunColor: '#a8bcff', sunI: .35, fillColor: '#34467a', fillI: .2, sky: '#2c3b68', ground: '#0e111d', hemiI: .24, exposure: 1, env: .2, lamps: 1,
    mist: .12, flies: 1, stars: 1, bg: [0, 0, 1],
    pp: {bloom: 1.35, th: .68, sat: .8, contrast: .22, vig: 1.35, lift: [.004, .008, .022], shT: [.86, .95, 1.16], hiT: [1.08, 1, .88], vigC: [.45, .5, .72]}}
};
var ORDER = ['day', 'morning', 'dusk', 'night'];

/* ── світлини: камера розв'язана за точками на фасадах (f — фокусна відстань у пікселях знімка, cx/cy — головна точка) ── */
var PHOTOS = [
  {id: 'west', src: 'worobin-biblioteka-front.jpg', t: 'Західний фасад', y: '', W: 395, H: 226, f: 1185, cx: 196.4, cy: 112.4,
    pos: [-82.92, 2.6, -.47], fwd: [.997, .058, .044], up: [-.061, .997, .052]},
  {id: 'nw', src: 'worobin-biblioteka-portyk-1937.jpg', t: 'Портик з північного заходу', y: '1937', W: 1600, H: 1118, f: 3015.7, cx: 800.7, cy: 557.3,
    pos: [-60.45, .5, -28.64], fwd: [.882, .122, .455], up: [-.105, .993, -.062], k: 'Narodowe Archiwum Cyfrowe'},
  {id: 'south', src: 'worobin-biblioteka-pivden-1937.jpg', t: 'Південна колонада', y: '1937', W: 1600, H: 1110, f: 1641.5, cx: 798.7, cy: 553.9,
    pos: [-1.225, 3.88, 49.65], fwd: [.017, .109, -.994], up: [.006, .994, .109], k: 'Narodowe Archiwum Cyfrowe'},
  {id: 'east', src: 'worobin-biblioteka-stav.jpg', t: 'Від ставу й Горині', y: 'до 1917', W: 1428, H: 846, f: 2256.7, cx: 714.6, cy: 423.6,
    pos: [52.67, 1.85, 16.25], fwd: [-.957, .114, -.265], up: [.106, .993, .043]}
];

var CSS = [
'.xbg{position:fixed;inset:0;z-index:0;pointer-events:none;opacity:0;transition:opacity 1.8s ease}',
'.xbg.m{background:radial-gradient(90% 70% at 50% 46%,#c9ccc8 0%,#9ea3a2 48%,#5e6262 100%)}',
'.xbg.d{background:linear-gradient(180deg,#221a3a 0%,#4a3558 38%,#a65f4e 66%,#2a1e1a 100%)}',
'.xbg.n{background:radial-gradient(110% 80% at 50% 35%,#18223f 0%,#0b1124 55%,#04060d 100%)}',
'.xph{position:fixed;inset:0;z-index:3;pointer-events:none;opacity:0;transition:opacity .9s ease}',
'.xph.on{opacity:1}',
'.xph-f{position:absolute;overflow:hidden;pointer-events:auto;cursor:ew-resize;touch-action:none;box-shadow:0 0 0 1px rgba(244,233,200,.35),0 24px 60px rgba(0,0,0,.45)}',
'.xph-f img{position:absolute;left:0;top:0;display:block;max-width:none;user-select:none;-webkit-user-drag:none;filter:sepia(.18) contrast(1.04)}',
'.xph-h{position:absolute;top:0;bottom:0;width:0;border-left:1.5px solid #f4e9c8;box-shadow:0 0 10px rgba(0,0,0,.6);pointer-events:none}',
'.xph-h i{position:absolute;top:50%;left:-17px;width:34px;height:34px;margin-top:-17px;border-radius:50%;background:#f4e9c8;color:#17120b;display:grid;place-items:center;box-shadow:0 4px 14px rgba(0,0,0,.45)}',
'.xph-h svg{width:16px;height:16px}',
'.xph-l{position:absolute;top:10px;padding:.2rem .55rem;border-radius:6px;background:rgba(23,18,11,.72);color:#f4e9c8;font:500 .72rem var(--body);pointer-events:none}',
'.xph-c{position:absolute;display:flex;align-items:baseline;gap:.7rem;flex-wrap:wrap;pointer-events:auto;color:#f4e9c8;text-shadow:0 1px 8px rgba(0,0,0,.7)}',
'.xph-c b{font:400 1.35rem/1.1 var(--display)}.xph-c span{font:400 1.05rem var(--display);color:var(--gold)}.xph-c small{font:400 .72rem var(--body);color:var(--muted)}',
'.xph-x{position:absolute;display:inline-flex;align-items:center;gap:.4rem;padding:.45rem .85rem;border-radius:999px;border:1px solid var(--faint);background:rgba(23,18,11,.72);color:#f4e9c8;font:500 .76rem var(--body);cursor:pointer;pointer-events:auto}',
'.xph-x:hover{border-color:var(--gold)}',
'body.x-photo .top h1,body.x-photo .top .sub,body.x-photo .top .chip,body.x-photo .xm,body.x-photo .xc,body.x-photo .dock,body.x-photo .xr,body.x-photo .xw,body.x-photo .top .other,body.x-photo .arb,body.x-photo .arp,body.x-photo .sun-p{opacity:0!important;visibility:hidden!important;pointer-events:none!important}',
'.xw.xmood,.xw.xphm{min-width:190px}',
'.xw small{display:block;font:400 .68rem var(--body);color:var(--muted)}'
].join('\n');

var ICON = {
  mood: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15.6 12.4A6.3 6.3 0 0 1 7.6 4.4a6.3 6.3 0 1 0 8 8z"/><path d="M14.5 3v2.4M13.3 4.2h2.4"/></svg>',
  photo: '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="2.8" y="4.2" width="14.4" height="11.6" rx="1.2"/><path d="M2.8 13l4-4 3.2 3.2 2.3-2.3 4.9 4.9"/><circle cx="13" cy="7.6" r="1.1"/></svg>',
  drag: '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 4.5 2 8l3.5 3.5M10.5 4.5 14 8l-3.5 3.5"/></svg>'
};

function start(api){
  var T = window.THREE; if (!T || !api.pose || !api.light) return;
  var rail = D.querySelector('.xr'); if (!rail){ setTimeout(function(){ start(api); }, 250); return; }
  if (start.done) return; start.done = true;
  var st = el('style'); st.textContent = CSS; D.head.appendChild(st);
  var scene = api.scene, cam = api.camera, R = api.renderer, C = api.centre || new T.Vector3(-3.4, 5, -.4), PP = api.post;
  var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── тло сторінки за моделлю ── */
  var BG = ['m', 'd', 'n'].map(function(k){ var b = el('div', 'xbg ' + k); D.body.insertBefore(b, D.body.firstChild); return b; });

  /* ── зорі: півсфера над краєм, кожна мерехтить у своєму ритмі ── */
  var stars = (function(){
    var n = 1100, pos = [], ph = [], sz = [], r = 320;
    for (var i = 0; i < n; i++){ var u = Math.random(), th = u*Math.PI*2, y = .015 + Math.pow(Math.random(), 1.7)*.8;          // denser towards the horizon, where the view looks
      var rr = Math.sqrt(1 - y*y); pos.push(C.x + Math.cos(th)*rr*r, y*r, C.z + Math.sin(th)*rr*r); ph.push(Math.random()); sz.push(Math.random() < .07 ? 4.2 : 1.6 + Math.random()*1.8); }
    var g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('ph', new T.Float32BufferAttribute(ph, 1)); g.setAttribute('sz', new T.Float32BufferAttribute(sz, 1));
    var m = new T.ShaderMaterial({uniforms: {uT: {value: 0}, uK: {value: 0}, uPR: {value: R.getPixelRatio()}}, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
      vertexShader: 'attribute float ph, sz; uniform float uT, uK, uPR; varying float vA; void main(){ vA = uK*(.6 + .4*sin(uT*(1.1 + ph*1.7) + ph*40.)); gl_PointSize = sz*uPR; gl_Position = projectionMatrix*modelViewMatrix*vec4(position, 1.); }',
      fragmentShader: 'varying float vA; void main(){ float d = length(gl_PointCoord - .5); float a = smoothstep(.5, 0., d)*vA; gl_FragColor = vec4(vec3(1., .96, .88)*2.2, a); }'});
    var p = new T.Points(g, m); p.frustumCulled = false; p.renderOrder = -2; p.visible = false; scene.add(p); return p;
  })();

  /* ── світлячки над лугом і в парку: дрейфують і спалахують ── */
  var GRD = api.ground || function(){ return 0; };
  var flies = (function(){
    var n = 120, pos = [], ph = [];
    for (var i = 0; i < n; i++){
      var a = Math.random()*Math.PI*2, rr = 12 + Math.random()*17, x = C.x + Math.cos(a)*rr, z = C.z + Math.sin(a)*rr;
      if (Math.random() < .45){ x = 10 + Math.random()*14; z = C.z + (Math.random() - .5)*34; }                    // more over the meadow down to the river
      pos.push(x, GRD(x) + .35 + Math.random()*2.2, z); ph.push(Math.random());
    }
    var g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('ph', new T.Float32BufferAttribute(ph, 1));
    var m = new T.ShaderMaterial({uniforms: {uT: {value: 0}, uK: {value: 0}, uS: {value: 400}}, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
      vertexShader: ['attribute float ph; uniform float uT, uK, uS; varying float vA;',
        'void main(){ vec3 p = position + vec3(sin(uT*.31 + ph*9.)*.9, sin(uT*.53 + ph*17.)*.35, cos(uT*.27 + ph*13.)*.9);',
        '  float bl = pow(max(0., sin(uT*(.7 + ph*.6) + ph*31.)), 5.); vA = uK*(.12 + .88*bl);',
        '  vec4 mv = modelViewMatrix*vec4(p, 1.); gl_PointSize = clamp(.32*uS/-mv.z, 1.5, 22.); gl_Position = projectionMatrix*mv; }'].join('\n'),
      fragmentShader: 'varying float vA; void main(){ float d = length(gl_PointCoord - .5); float a = (smoothstep(.5, .0, d)*.55 + smoothstep(.18, .0, d))*vA; gl_FragColor = vec4(vec3(1., .9, .45)*3., a); }'});
    var p = new T.Points(g, m); p.frustumCulled = false; p.visible = false; scene.add(p); return p;
  })();

  /* ── ліхтар у портику: тепле сяйво навколо скла ── */
  var halo = (function(){
    var c = D.createElement('canvas'); c.width = c.height = 128; var k = c.getContext('2d'), gr = k.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,220,160,1)'); gr.addColorStop(.25, 'rgba(255,180,100,.45)'); gr.addColorStop(1, 'rgba(255,150,70,0)'); k.fillStyle = gr; k.fillRect(0, 0, 128, 128);
    var s = new T.Sprite(new T.SpriteMaterial({map: new T.CanvasTexture(c), color: new T.Color(2.2, 1.8, 1.3), transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending}));
    var L = api.lamp || [-10.2, 7.95, 0]; s.position.set(L[0], L[1], L[2]); s.scale.set(2.2, 2.2, 1); s.visible = false; scene.add(s); return s;
  })();

  /* ── ранковий серпанок: шари, що тримаються землі й повільно сповзають схилом на схід, до Горині ── */
  var mist = (function(){
    var g = new T.Group(), mats = [], LV = [-3.6, -2.7, -1.8, -.9, 0, .7, 1.4];
    var NOISE = 'float hs(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7)))*43758.5453); }' +
      'float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(hs(i), hs(i + vec2(1., 0.)), f.x), mix(hs(i + vec2(0., 1.)), hs(i + vec2(1., 1.)), f.x), f.y); }' +
      'float fbm(vec2 p){ float v = 0., a = .5; for (int i = 0; i < 4; i++){ v += a*vn(p); p = p*2.03 + 7.1; a *= .5; } return v; }';
    LV.forEach(function(y, i){
      var m = new T.ShaderMaterial({uniforms: {uT: {value: 0}, uK: {value: 0}, uC: {value: new T.Color('#e9ece9')}, uY: {value: y}, uI: {value: i}, uO: {value: new T.Vector2(C.x, C.z)}},
        transparent: true, depthWrite: false, side: T.DoubleSide,
        vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }',
        fragmentShader: ['uniform float uT, uK, uY, uI; uniform vec3 uC; uniform vec2 uO; varying vec3 vW;', NOISE,
          'void main(){ float gr = -1.75*smoothstep(-5., 9., vW.x) - 2.2*smoothstep(9.5, 22., vW.x);',
          '  float above = uY - gr; if (above < -.05) discard;',
          '  float hug = 1. - smoothstep(.2, 2.6, above);',                                                    // thick by the ground, thinning upwards
          '  vec2 q = vW.xz*.075 + vec2(-uT*.018, uT*.004) + uI*3.7; float n = fbm(q + fbm(q*1.7 - uT*.01)*.8);',
          '  float r = length(vW.xz - uO); float edge = 1. - smoothstep(22., 30., r);',
          '  float a = uK*hug*edge*smoothstep(.32, .78, n)*.42; gl_FragColor = vec4(uC*a, a); }'].join('\n')});
      m.blending = T.CustomBlending; m.blendSrc = T.OneFactor; m.blendDst = T.OneMinusSrcAlphaFactor; m.blendSrcAlpha = T.OneFactor; m.blendDstAlpha = T.OneMinusSrcAlphaFactor;
      var pl = new T.Mesh(new T.PlaneGeometry(64, 64), m); pl.rotation.x = -Math.PI/2; pl.position.set(C.x, y, C.z); pl.renderOrder = 6; g.add(pl); mats.push(m);
    });
    g.visible = false; scene.add(g); return {g: g, mats: mats};
  })();

  /* ── перехід між настроями ── */
  var cur = interp(MOODS.day, MOODS.day, 0), from = cur, to = MOODS.day, t0 = 0, dur = 2600, moving = false, mood = 'day';
  function mixC(a, b, t){ return '#' + new T.Color(a).lerp(new T.Color(b), t).getHexString(); }
  function mixA(a, b, t){ return a.map(function(v, i){ return lerp(v, b[i], t); }); }
  function interp(A, B, t){
    var o = {}; ['sunI', 'fillI', 'hemiI', 'exposure', 'env', 'lamps', 'mist', 'flies', 'stars'].forEach(function(k){ o[k] = lerp(A[k], B[k], t); });
    ['sunColor', 'fillColor', 'sky', 'ground'].forEach(function(k){ o[k] = mixC(A[k], B[k], t); });
    var d = new T.Vector3().fromArray(A.dir).normalize().lerp(new T.Vector3().fromArray(B.dir).normalize(), t); if (d.y < .03) d.y = .03; o.dir = d.normalize().toArray();
    o.bg = mixA(A.bg, B.bg, t);
    o.pp = {}; ['bloom', 'th', 'sat', 'contrast', 'vig'].forEach(function(k){ o.pp[k] = lerp(A.pp[k], B.pp[k], t); });
    ['lift', 'shT', 'hiT', 'vigC'].forEach(function(k){ o.pp[k] = mixA(A.pp[k], B.pp[k], t); });
    return o;
  }
  function apply(s, final, noLight){
    if (!noLight){ if (final && mood === 'day') api.light(null); else api.light(s); }
    BG.forEach(function(b, i){ b.style.opacity = s.bg[i].toFixed(3); });
    stars.visible = s.stars > .01; stars.material.uniforms.uK.value = s.stars;
    flies.visible = s.flies > .01; flies.material.uniforms.uK.value = s.flies;
    halo.visible = s.lamps > .01; halo.material.opacity = Math.min(1, s.lamps*1.15);
    mist.g.visible = s.mist > .01; mist.mats.forEach(function(m){ m.uniforms.uK.value = s.mist; m.uniforms.uC.value.set(s.mist > .5 ? '#e9ece9' : mixC('#9aa6c8', '#e9ece9', s.mist)); });
    if (PP){ var U = PP.U; U.bloom.value = s.pp.bloom; PP.bright.th.value = s.pp.th; U.sat.value = s.pp.sat; U.contrast.value = s.pp.contrast; U.vig.value = s.pp.vig;
      U.lift.value.fromArray(s.pp.lift); U.shT.value.fromArray(s.pp.shT); U.hiT.value.fromArray(s.pp.hiT); U.vigC.value.fromArray(s.pp.vigC); }
  }
  function setMood(k, instant){
    if (!MOODS[k]) return; mood = k; from = cur; to = MOODS[k]; t0 = performance.now(); moving = true; if (instant || reduced) t0 -= dur;
    menu.querySelectorAll('[data-m]').forEach(function(b){ b.setAttribute('aria-pressed', String(b.dataset.m === k)); });
    bMood.setAttribute('aria-pressed', String(k !== 'day'));
    var sb = D.getElementById('sunBtn'); if (k !== 'day' && sb && sb.getAttribute('aria-pressed') === 'true') sb.click();   // the sun panel and the mood would fight over the light
  }

  /* ── кнопки на панелі праворуч ── */
  function rb(key, label){ var b = el('button', null, ICON[key]); b.type = 'button'; b.dataset.l = label; b.setAttribute('aria-label', label); b.setAttribute('aria-pressed', 'false'); rail.insertBefore(b, rail.children[1] || null); return b; }
  var bPhoto = rb('photo', 'Порівняти зі старими світлинами'), bMood = rb('mood', 'Час доби');
  var menu = el('div', 'xw xmood'); menu.setAttribute('role', 'group'); menu.setAttribute('aria-label', 'Час доби');
  menu.innerHTML = ORDER.map(function(k){ return '<button type="button" data-m="' + k + '" aria-pressed="' + (k === 'day') + '">' + MOODS[k].t + '</button>'; }).join('');
  D.body.appendChild(menu);
  var pmenu = el('div', 'xw xphm'); pmenu.setAttribute('role', 'group'); pmenu.setAttribute('aria-label', 'Старі світлини');
  pmenu.innerHTML = PHOTOS.map(function(p, i){ return '<button type="button" data-p="' + i + '">' + p.t + (p.y ? '<small>' + p.y + '</small>' : '') + '</button>'; }).join('');
  D.body.appendChild(pmenu);
  function closeMenus(except){ [menu, pmenu].forEach(function(m){ if (m !== except) m.classList.remove('open'); }); D.querySelectorAll('.xw.open').forEach(function(m){ if (m !== except && m !== menu && m !== pmenu) m.classList.remove('open'); }); }
  bMood.addEventListener('click', function(){ var o = !menu.classList.contains('open'); closeMenus(menu); menu.classList.toggle('open', o); });
  bPhoto.addEventListener('click', function(){ var o = !pmenu.classList.contains('open'); closeMenus(pmenu); pmenu.classList.toggle('open', o); });
  menu.addEventListener('click', function(e){ var b = e.target.closest('[data-m]'); if (b){ setMood(b.dataset.m); menu.classList.remove('open'); } });
  pmenu.addEventListener('click', function(e){ var b = e.target.closest('[data-p]'); if (b){ pmenu.classList.remove('open'); openPhoto(+b.dataset.p); } });
  D.addEventListener('pointerdown', function(e){ if (!e.target.closest('.xw') && !e.target.closest('.xr')) closeMenus(null); });
  var sbtn = D.getElementById('sunBtn');
  if (sbtn) sbtn.addEventListener('click', function(){ if (sbtn.getAttribute('aria-pressed') === 'true' && mood !== 'day'){   // the sun panel takes over the light
    mood = 'day'; moving = false; cur = interp(MOODS.day, MOODS.day, 0); apply(cur, true, true); bMood.setAttribute('aria-pressed', 'false');
    menu.querySelectorAll('[data-m]').forEach(function(b){ b.setAttribute('aria-pressed', String(b.dataset.m === 'day')); }); } });

  /* ── світлина поверх моделі ── */
  var ph = null, photoK = 0;
  var box = el('div', 'xph'), frame = el('div', 'xph-f'), img = el('img'), handle = el('div', 'xph-h', '<i>' + ICON.drag + '</i>'),
      lab1 = el('span', 'xph-l'), lab2 = el('span', 'xph-l', '3D-модель'), cap = el('div', 'xph-c'), xb = el('button', 'xph-x', '× Повернутися до моделі');
  img.alt = ''; img.draggable = false; xb.type = 'button';
  frame.appendChild(img); frame.appendChild(handle); frame.appendChild(lab1); frame.appendChild(lab2); box.appendChild(frame); box.appendChild(cap); box.appendChild(xb); D.body.appendChild(box);
  var split = .5;
  function setSplit(v){ split = Math.max(0, Math.min(1, v)); img.style.clipPath = 'inset(0 ' + ((1 - split)*100).toFixed(2) + '% 0 0)'; handle.style.left = (split*100).toFixed(2) + '%';
    lab1.style.opacity = split > .12 ? 1 : 0; lab2.style.opacity = split < .88 ? 1 : 0; }
  function layout(anim){
    if (!ph) return;
    var cv = R.domElement, W = cv.clientWidth, H = cv.clientHeight, narrow = W < 700;
    var s = Math.min(W*(narrow ? .94 : .86)/ph.W, H*(narrow ? .56 : .7)/ph.H, ph.W < 800 ? 1.8 : 9);   // a small print is not blown up past what it holds
    var left = W/2 - ph.cx*s, top = H/2 - ph.cy*s;
    frame.style.cssText = 'left:' + left + 'px;top:' + top + 'px;width:' + ph.W*s + 'px;height:' + ph.H*s + 'px';
    img.style.width = (img.naturalWidth || ph.W)*s + 'px';
    lab1.style.left = '10px'; lab2.style.right = '10px';
    cap.style.cssText = 'left:' + left + 'px;top:' + (top + ph.H*s + 12) + 'px;max-width:' + Math.max(260, ph.W*s - 200) + 'px';
    xb.style.cssText = narrow ? 'left:' + left + 'px;top:' + (top + ph.H*s + 74) + 'px' : 'right:' + Math.max(12, W - left - ph.W*s) + 'px;top:' + (top + ph.H*s + 10) + 'px';
    var fov = 2*Math.atan(H/(2*ph.f*s))*180/Math.PI;
    api.pose({pos: ph.pos, fwd: ph.fwd, up: ph.up, fov: fov}, anim ? 2200 : 0);
  }
  function openPhoto(i){
    var p = PHOTOS[i]; if (!p) return; ph = p;
    if (mood !== 'day') setMood('day');
    img.src = p.src; lab1.textContent = p.y || 'світлина';
    cap.innerHTML = '<b>' + p.t + '</b>' + (p.y ? '<span>' + p.y + '</span>' : '') + '<small>Тягніть по знімку, щоб порівняти з моделлю' + (p.k ? ' · ' + p.k : '') + '</small>';
    D.body.classList.add('x-photo'); closeMenus(null);
    var go = function(){ layout(true); setSplit(1); box.classList.remove('on');
      clearTimeout(openPhoto.t); openPhoto.t = setTimeout(function(){ box.classList.add('on'); var a0 = performance.now();
        (function sl(now){ var k = Math.min(1, (now - a0)/1300); setSplit(1 - .5*ease(k)); if (k < 1 && ph) requestAnimationFrame(sl); })(a0); }, reduced ? 0 : 2000); };
    if (img.complete && img.naturalWidth) go(); else img.onload = go;
  }
  function closePhoto(){ if (!ph) return; ph = null; clearTimeout(openPhoto.t); box.classList.remove('on'); D.body.classList.remove('x-photo'); api.pose(null, 1800); }
  xb.addEventListener('click', closePhoto);
  addEventListener('keydown', function(e){ if (e.key === 'Escape') closePhoto(); });
  addEventListener('resize', function(){ if (ph) layout(false); });
  var drag = false;
  function at(e){ var r = frame.getBoundingClientRect(); setSplit((e.clientX - r.left)/r.width); }
  frame.addEventListener('pointerdown', function(e){ drag = true; try { frame.setPointerCapture(e.pointerId); } catch (x) {} at(e); });
  frame.addEventListener('pointermove', function(e){ if (drag) at(e); });
  frame.addEventListener('pointerup', function(){ drag = false; }); frame.addEventListener('pointercancel', function(){ drag = false; });

  /* ── кадр ── */
  (function frameLoop(now){
    requestAnimationFrame(frameLoop);
    var tt = now/1000;
    if (moving){ var k = Math.min(1, (now - t0)/dur), e = ease(k); cur = interp(from, to, e); apply(cur, k >= 1); if (k >= 1) moving = false; }
    stars.material.uniforms.uT.value = tt; flies.material.uniforms.uT.value = tt;
    flies.material.uniforms.uS.value = R.domElement.height/(2*Math.tan(cam.fov*Math.PI/360));
    if (mist.g.visible) mist.mats.forEach(function(m){ m.uniforms.uT.value = tt; });
    if (halo.visible) halo.material.opacity = Math.min(1, cur.lamps*1.15)*(.94 + .06*Math.sin(tt*7.3)*Math.sin(tt*3.1));   // the flame breathes
    photoK += ((ph ? .85 : 0) - photoK)*.06; if (PP) PP.U.photo.value = photoK;
  })(0);
}
if (window.x3dApi) start(window.x3dApi); else D.addEventListener('x3d:ready', function(e){ start(e.detail); });
})();
