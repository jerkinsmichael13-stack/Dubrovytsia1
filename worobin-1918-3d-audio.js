/* Облога Воробина · звук.
   Записи (Freesound): постріл здалеку, ракетниця, граната, затвор, залп — w18-audio/*.mp3.
   Музика — п'єси для бандури в ладі думи, синтезовані для цієї сторінки (w18-audio/intro.mp3, final.mp3).
   Вітер, мряка, вогонь, гомін натовпу, сурма, черга кулемета й обвал даху генеруються тут же, у браузері. */
(function(){
'use strict';
var AC = window.AudioContext || window.webkitAudioContext;
var A = window.W18A = {on: true, started: false, shot: nop, boom: nop, step: nop, volley: nop, frame: nop, start: nop, toggle: nop};
function nop(){}
try { if (localStorage.getItem('w18-sound') === 'off') A.on = false; } catch (e){}
if (!AC){ A.on = false; return; }

var ctx, master, sfx, amb, verbIn, buf = {}, L = {}, voices = 0, lastShot = 0, duck = 1, roofWas = [0, 0, 0], camP = [0, 0, 0], camR = [1, 0, 0];
var FILES = ['shot', 'flare', 'grenade', 'bolt', 'volley', 'intro', 'final'], mus, musBus, musWant = null, musCur = null;
var clamp = function(v, a, b){ return v < a ? a : v > b ? b : v; };

/* ── генерація буферів ── */
function loopBuf(sec, fill, ch){                    // безшовна петля: кінець плавно переходить у початок
  var sr = ctx.sampleRate, n = (sec*sr)|0, f = (sr*.25)|0, b = ctx.createBuffer(ch || 1, n, sr);
  for (var c = 0; c < (ch || 1); c++){ var a = new Float32Array(n + f); fill(a, sr); var d = b.getChannelData(c);
    for (var i = 0; i < n; i++) d[i] = i < f ? a[i]*(i/f) + a[n + i]*(1 - i/f) : a[i]; }
  return b; }
function white(a){ for (var i = 0; i < a.length; i++) a[i] = Math.random()*2 - 1; }
function brown(a){ var l = 0; for (var i = 0; i < a.length; i++){ l = (l + .02*(Math.random()*2 - 1))/1.02; a[i] = l*3.5; } }
function crackle(a, sr){                               // тріск: короткі сплески шуму різної сили
  for (var i = 0; i < a.length; i++) a[i] = 0;
  var t = 0; while (t < a.length){ t += (sr/(18 + Math.random()*40))|0; var len = (sr*(.001 + Math.random()*.006))|0, amp = Math.pow(Math.random(), 2.2)*(Math.random() < .06 ? 1 : .45);
    for (var k = 0; k < len && t + k < a.length; k++) a[t + k] += (Math.random()*2 - 1)*amp*Math.exp(-k/(len*.3)); } }
function babble(a, sr){                                // гомін: кілька голосів — імпульси голосових зв'язок крізь форманти голосних, склад за складом
  var VOW = [[730, 1090], [570, 840], [300, 870], [530, 1840], [270, 2290], [400, 1600], [640, 1190]], i, v;
  for (i = 0; i < a.length; i++) a[i] = 0;
  for (v = 0; v < 7; v++){
    var f0 = 95 + Math.random()*115, ph = 0, t = Math.random()*sr*.8|0, y1 = 0, y2 = 0, z1 = 0, z2 = 0, w1 = 0, w2 = 0, pv = 0, shout = v === 0;
    while (t < a.length){
      var nSyl = 2 + (Math.random()*7|0), base = f0*(shout && Math.random() < .5 ? 1.5 : 1)*(.92 + Math.random()*.16), loud = shout ? .9 + Math.random()*.4 : .35 + Math.random()*.45;
      for (var s = 0; s < nSyl && t < a.length; s++){
        var len = (sr*(.11 + Math.random()*.17))|0, Vw = VOW[(Math.random()*VOW.length)|0], cons = (sr*.025)|0;
        var F1 = Vw[0]*(.9 + Math.random()*.2), F2 = Vw[1]*(.9 + Math.random()*.2), fp = base*(1 - .12*s/nSyl);
        var r1 = Math.exp(-Math.PI*90/sr), r2 = Math.exp(-Math.PI*130/sr), r3 = Math.exp(-Math.PI*200/sr), c1 = 2*r1*Math.cos(2*Math.PI*F1/sr), c2 = 2*r2*Math.cos(2*Math.PI*F2/sr), c3 = 2*r3*Math.cos(2*Math.PI*2550/sr);
        for (var k = 0; k < len && t + k < a.length; k++){
          var u = k/len, env = Math.min(1, k/(sr*.018))*Math.min(1, (len - k)/(sr*.04)), src;
          ph += (fp*(1 + .03*Math.sin(u*3)))/sr; if (ph >= 1) ph -= 1;
          var pu = ph < .4 ? Math.sin(Math.PI*ph/.4) : 0; src = k < cons ? (Math.random()*2 - 1)*.35 : (pu - pv)*6 + (Math.random()*2 - 1)*.05; pv = pu;   // приголосний — шум, далі голос (похідна імпульсу: яскравіший тембр)
          var o1 = src + c1*y1 - r1*r1*y2; y2 = y1; y1 = o1;
          var o2 = src + c2*z1 - r2*r2*z2; z2 = z1; z1 = o2;
          var o3 = src + c3*w1 - r3*r3*w2; w2 = w1; w1 = o3;
          a[t + k] += (o1*.012 + o2*.028 + o3*.012)*env*loud; }
        t += len + (sr*Math.random()*.05|0); }
      t += (sr*(.25 + Math.random()*(shout ? 2.5 : 1.1)))|0; } }
  var m = 0; for (i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i])); for (i = 0; i < a.length; i++) a[i] /= m*1.1; }
function drops(a, sr){                                 // мряка: дрібні краплі на листі й даху й тихий шелест
  var b = 0; for (var i = 0; i < a.length; i++){ b = .96*b + .04*(Math.random()*2 - 1); a[i] = b*.6; }
  var t = 0; while (t < a.length){ t += (sr/(90 + Math.random()*120))|0; var f = 1800 + Math.random()*3500, len = (sr*(.004 + Math.random()*.01))|0, amp = Math.pow(Math.random(), 3)*.5;
    for (var k = 0; k < len && t + k < a.length; k++) a[t + k] += Math.sin(2*Math.PI*f*k/sr)*amp*Math.exp(-k/(len*.25)); } }
function thumpBuf(){                                   // низький удар вибуху під записом гранати
  var sr = ctx.sampleRate, n = (sr*1.2)|0, b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0), ph = 0, l = 0;
  for (var i = 0; i < n; i++){ var t = i/sr, f = 30 + 34*Math.exp(-t*7); ph += f/sr; l = (l + .05*(Math.random()*2 - 1))/1.05;
    d[i] = (Math.sin(2*Math.PI*ph)*.8 + l*2.5)*Math.min(1, t/.004)*Math.exp(-t*4.2); }
  return b; }
function impulse(sec){                                // відлуння поля й лісу
  var sr = ctx.sampleRate, n = (sec*sr)|0, b = ctx.createBuffer(2, n, sr);
  for (var c = 0; c < 2; c++){ var d = b.getChannelData(c), lp = 0; for (var i = 0; i < n; i++){ var t = i/n; lp += ((Math.random()*2 - 1) - lp)*(.5 - .42*t); d[i] = lp*Math.pow(1 - t, 3.2)*(i < sr*.03 ? i/(sr*.03) : 1); } }
  return b; }
function rumbleBuf(){ var sr = ctx.sampleRate, n = (sr*2.6)|0, b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0), l = 0;
  for (var i = 0; i < n; i++){ var t = i/sr; l = (l + .03*(Math.random()*2 - 1))/1.03; var pop = Math.random() < .0009 ? (Math.random()*2 - 1)*.8 : 0; d[i] = (l*6 + pop)*(t < .05 ? t/.05 : Math.exp(-(t - .05)*1.6)); }
  return b; }

/* ── вузли ── */
function filt(type, f, q){ var n = ctx.createBiquadFilter(); n.type = type; n.frequency.value = f; if (q != null) n.Q.value = q; return n; }
function gain(v){ var g = ctx.createGain(); g.gain.value = v; return g; }
function pan(){ return ctx.createStereoPanner ? ctx.createStereoPanner() : null; }
function chain(nodes){ for (var i = 0; i < nodes.length - 1; i++) nodes[i].connect(nodes[i + 1]); return nodes[0]; }
function loop(b, rate){ var s = ctx.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = Math.random()*b.duration*.5; s.playbackRate.value = rate || 1; s.start(0, Math.random()*b.duration); return s; }
function set(p, v, tc){ p.setTargetAtTime(v, ctx.currentTime, tc || .4); }

/* положення джерела відносно камери: гучність, приглушення й панорама */
function place(x, y, z){
  var dx = x - camP[0], dy = y - camP[1], dz = z - camP[2], d = Math.sqrt(dx*dx + dy*dy + dz*dz) || 1;
  return {d: d, g: 1/(1 + Math.pow(d/90, 1.3)), lp: clamp(16000*Math.exp(-d/230), 700, 16000), pan: clamp((dx*camR[0] + dy*camR[1] + dz*camR[2])/d, -1, 1)*.75}; }

function oneShot(name, x, y, z, o){
  o = o || {}; var b = buf[name]; if (!b || voices > 16) return null;
  var P = place(x, y, z), t = ctx.currentTime + (o.at || 0) + P.d/340*.35;                    // трохи затримки: звук іде повільніше за світло
  var s = ctx.createBufferSource(); s.buffer = b; s.playbackRate.value = (o.rate || 1)*(.92 + Math.random()*.16);
  var lp = filt('lowpass', Math.min(P.lp, o.lp || 16000)), g = gain(0), pn = pan(), sv = gain(clamp(P.d/400, .12, .7)*(o.verb == null ? 1 : o.verb));
  var v = (o.vol || 1)*P.g; g.gain.setValueAtTime(v, t);
  if (o.cut){ g.gain.setValueAtTime(v, t + o.cut); g.gain.exponentialRampToValueAtTime(.0001, t + o.cut + .06); }
  if (pn) pn.pan.value = P.pan;
  s.connect(lp); lp.connect(g); if (pn){ g.connect(pn); pn.connect(sfx); } else g.connect(sfx); lp.connect(sv); sv.connect(verbIn);
  voices++; s.onended = function(){ voices--; try { s.disconnect(); g.disconnect(); sv.disconnect(); } catch (e){} };
  if (o.cut) s.start(t, 0, o.cut + .08); else s.start(t); return s; }

/* сурма: «тривога» на натуральних звуках (соль — до — мі — соль); спектр мідного духового, підтягування тону й подих на початку ноти */
var brassWave = null;
function bugle(x, y, z, at){
  if (!brassWave){ var H = [0, 1, .95, .8, .66, .52, .4, .3, .22, .16, .11, .08, .05, .035, .02], re = new Float32Array(H.length), im = new Float32Array(H.length);
    for (var h = 1; h < H.length; h++) im[h] = H[h]; brassWave = ctx.createPeriodicWave(re, im); }
  var P = place(x, y, z), t0 = ctx.currentTime + (at || 0), out = gain(.8*Math.max(P.g, .4)), lp = filt('lowpass', Math.min(3200, P.lp)), pn = pan(), sv = gain(.7);
  if (pn) pn.pan.value = P.pan; out.connect(lp); if (pn){ lp.connect(pn); pn.connect(sfx); } else lp.connect(sfx); lp.connect(sv); sv.connect(verbIn);
  var N = [[392, .16], [523, .16], [659, .16], [784, .55], [659, .16], [784, .16], [659, .16], [784, .16], [523, .75]], t = t0;
  N.forEach(function(n, j){
    var o = ctx.createOscillator(), f = filt('lowpass', 700, 1.2), g = gain(0), vib = ctx.createOscillator(), vg = gain(n[1] > .4 ? n[0]*.006 : 0), d = n[1];
    o.setPeriodicWave(brassWave); o.frequency.setValueAtTime(n[0]*.965, t); o.frequency.exponentialRampToValueAtTime(n[0], t + .045);
    vib.frequency.value = 5.4; vib.connect(vg); vg.connect(o.frequency);
    o.connect(f); f.connect(g); g.connect(out);
    f.frequency.setValueAtTime(700, t); f.frequency.linearRampToValueAtTime(3400, t + .04); f.frequency.setTargetAtTime(2200, t + .06, .12); f.frequency.setTargetAtTime(900, t + d - .04, .03);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.3, t + .02); g.gain.setTargetAtTime(.22, t + .04, .1); g.gain.setTargetAtTime(0, t + d - .02, .025);
    o.start(t); vib.start(t); o.stop(t + d + .25); vib.stop(t + d + .25);
    if (buf.breath){ var bs = ctx.createBufferSource(), bg = gain(.05); bs.buffer = buf.breath; bs.connect(filt('bandpass', 1800, .8)).connect(bg); bg.connect(out); bs.start(t, Math.random()*.5, .05); }
    t += d + (j === 3 ? .06 : .03); }); }

/* черга кулемета, а потім затвор: кулемет заклинило */
function mgBurst(x, y, z, at, n){
  for (var k = 0; k < n; k++) oneShot('shot', x, y, z, {at: at + k*.092 + Math.random()*.01, rate: 1.22, cut: k < n - 1 ? .11 : 0, vol: .95, verb: .6});
  oneShot('bolt', x, y, z, {at: at + n*.092 + .45, vol: 1.6, verb: .2});
  oneShot('bolt', x, y, z, {at: at + n*.092 + 1.3, vol: 1.3, rate: .95, verb: .2}); }

/* ── запуск ── */
function load(name){ return fetch('w18-audio/' + name + '.mp3').then(function(r){ return r.arrayBuffer(); })
  .then(function(ab){ return new Promise(function(ok, no){ ctx.decodeAudioData(ab, ok, no); }); })
  .then(function(b){ buf[name] = b; if (name === musWant && !musCur) music(musWant, .3); }).catch(function(){}); }
/* музика: вступ на огляді маєтку, тиха кода на кроці «Після» */
function music(name, delay){
  musWant = name;
  if (musCur && musCur.name !== name){ var o = musCur; o.g.gain.setTargetAtTime(0, ctx.currentTime, .9); setTimeout(function(){ try { o.s.stop(); } catch (e){} }, 4500); musCur = null; }
  if (!name || musCur || !buf[name]) return;
  var s = ctx.createBufferSource(), g = gain(0), t0 = ctx.currentTime + (delay || 0); s.buffer = buf[name]; s.connect(g); g.connect(musBus);
  g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(1, t0 + 1.5); s.start(t0);
  var me = musCur = {name: name, s: s, g: g}; s.onended = function(){ if (musCur === me) musCur = null; }; }
function musFor(k){ return k === 0 ? 'intro' : k === 11 ? 'final' : null; }

function build(){
  ctx = new AC(); master = gain(0);
  var lim = ctx.createDynamicsCompressor(); lim.threshold.value = -4; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = .002; lim.release.value = .1; master.connect(lim); lim.connect(ctx.destination);
  var comp = ctx.createDynamicsCompressor(); comp.threshold.value = -20; comp.ratio.value = 3; comp.attack.value = .006; comp.release.value = .35;
  musBus = gain(.42); musBus.connect(master);
  sfx = gain(.9); amb = gain(1); sfx.connect(comp); amb.connect(comp); comp.connect(master);
  var cv = ctx.createConvolver(); cv.buffer = impulse(1.8); verbIn = gain(1); var vo = gain(.28); verbIn.connect(cv); cv.connect(vo); vo.connect(comp);
  buf.rumble = rumbleBuf(); buf.thump = thumpBuf(); buf.breath = loopBuf(1, white);
  // вітер
  var wb = loopBuf(9, brown);
  L.windLp = filt('lowpass', 420, .6); L.wind = gain(0); chain([loop(wb), L.windLp, L.wind, amb]);
  L.windHi = gain(0); chain([loop(loopBuf(7, white)), filt('bandpass', 2600, .5), L.windHi, amb]);
  // мряка
  L.rain = gain(0); chain([loop(loopBuf(6, drops)), filt('highpass', 250), filt('lowpass', 6000), L.rain, amb]);
  // пожежа: тріск і гул, звідти, де горить
  var cb = loopBuf(5, crackle), rb = loopBuf(8, brown);
  L.fire = [0, 1, 2].map(function(){ var pn = pan(), g = gain(0), lp = filt('lowpass', 8000);
    chain([loop(cb, .9 + Math.random()*.2), filt('bandpass', 1700, .6), gain(2.4), lp]); chain([loop(rb, .8 + Math.random()*.3), filt('lowpass', 200), gain(.45), lp]);
    lp.connect(g); if (pn){ g.connect(pn); pn.connect(amb); } else g.connect(amb); return {g: g, pn: pn, lp: lp}; });
  // гомін натовпу
  var BB = [loopBuf(9, babble), loopBuf(9, babble)];
  L.crowd = [0, 1, 2].map(function(k){ var pn = pan(), g = gain(0), lp = filt('lowpass', 2000);
    chain([loop(BB[k % 2], .97 + k*.03), filt('highpass', 140), lp, g]); if (pn){ g.connect(pn); pn.connect(amb); } else g.connect(amb); return {g: g, pn: pn, lp: lp}; });
  FILES.forEach(load);
}
A.start = function(){
  if (!A.on) return;
  if (!ctx){ try { build(); } catch (e){ A.on = false; return; } }
  if (ctx.state !== 'running') ctx.resume();
  A.started = true; set(master.gain, .6, .8);
  if (!musCur && window.W18S) music(musFor(W18S.step()), 1.2); };
A.toggle = function(){
  A.on = !A.on; try { localStorage.setItem('w18-sound', A.on ? 'on' : 'off'); } catch (e){}
  if (A.on) A.start(); else if (ctx) set(master.gain, 0, .15);
  return A.on; };
document.addEventListener('visibilitychange', function(){ if (!ctx) return; if (document.hidden) ctx.suspend(); else if (A.on) ctx.resume(); });

function live(){ return ctx && A.on && A.started && ctx.state === 'running'; }

/* ── події зі сцени ── */
A.shot = function(p, out){
  if (!live()) return; var now = ctx.currentTime; if (now - lastShot < .16 || Math.random() < .3) return; lastShot = now;
  oneShot('shot', p[0], p[1], p[2], {vol: out ? .6 : .75, rate: out ? 1.08 : 1, verb: .6}); };
A.boom = function(x, y, z){ if (!live()) return; oneShot('grenade', x, y, z, {vol: 1, verb: .7}); oneShot('thump', x, y, z, {vol: .75, verb: .3}); };
A.volley = function(x, y, z){
  if (!live()) return; oneShot('volley', x, y, z, {vol: 1.3, verb: 1.2});
  duck = 0; setTimeout(function(){ duck = 1; }, 5200); };                     // після залпу — тиша
A.step = function(k, prev, P){
  if (!live()) return;
  if (k !== prev) music(musFor(k), k === 11 ? 4 : 1.2);
  if (k === 2) bugle(P.bugle[0], P.bugle[1], P.bugle[2], 2.2);
  if (k === 3 && prev !== 3){ oneShot('flare', P.rocket[0], P.rocket[1], P.rocket[2], {vol: 1.4, verb: .8}); mgBurst(P.mg[0], P.mg[1], P.mg[2], 1.9, 12); } };

/* щокадру: камера, вогонь, мряка, натовпи */
var lastF = 0;
A.frame = function(S){
  if (!live()) return; var nowT = ctx.currentTime; if (nowT - lastF < .1) return; lastF = nowT;
  var e = S.cam.matrixWorld.elements; camP = [e[12], e[13], e[14]]; camR = [e[0], e[1], e[2]];
  var hgt = clamp((camP[1] - 20)/300, 0, 1), dk = duck, k, mq = musCur ? .5 : 1;
  set(L.wind.gain, (.06 + .08*hgt + .03*S.day)*(dk ? 1 : .55)*mq, 1.2); set(L.windLp.frequency, 300 + 260*hgt + 120*Math.sin(S.t*.13) + 90*Math.sin(S.t*.37), 1);
  set(L.windHi.gain, .0015*hgt*(.6 + .4*Math.sin(S.t*.21))*mq, 1.5);
  set(L.rain.gain, S.rain*.05*dk*mq, 1);
  for (k = 0; k < 3; k++){ var c = S.parts[k], P = place(c[0], c[1], c[2]), F = L.fire[k];
    set(F.g.gain, S.fire[k]*Math.max(P.g, .08)*.2*(dk ? 1 : .3)*mq, .6); set(F.lp.frequency, Math.min(P.lp, 3500), .3); if (F.pn) set(F.pn.pan, P.pan, .2);
    if ((S.step === 8 || S.step === 9) && S.roof[k] > .5 && roofWas[k] <= .5) oneShot('rumble', c[0], c[1], c[2], {vol: 2.4, verb: .8});      // обвалюється дах
    roofWas[k] = S.roof[k]; }
  var G = S.crowds.map(function(q){ return q.concat([q[3]*place(q[0], q[1], q[2]).g]); }).sort(function(a, b){ return b[4] - a[4]; });
  for (k = 0; k < 3; k++){ var cr = L.crowd[k], q = G[k];
    if (!q){ set(cr.g.gain, 0, .8); continue; }
    var P2 = place(q[0], q[1], q[2]); set(cr.g.gain, (k < 2 ? 1 : 0)*Math.min(1, q[3]/22)*P2.g*.55*S.loud*dk*mq, .8); set(cr.lp.frequency, Math.min(2200, P2.lp), .5); if (cr.pn) set(cr.pn.pan, P2.pan, .3); } };
if (/audiotest/.test(location.search)) A._t = {get ctx(){ return ctx; }, buf: buf, L: L, oneShot: oneShot, bugle: bugle, mgBurst: mgBurst, music: music, setCam: function(p, r){ camP = p; camR = r; }, amb: function(){ return amb; }, sfx: function(){ return sfx; }};
})();
