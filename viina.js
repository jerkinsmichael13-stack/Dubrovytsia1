/* Війна на карті: Дубровиччина 1941–1945.
   Дані — viina-data.js (window.VIINA), тексти розділів — у самій сторінці. */
(function () {
'use strict';

var D = window.VIINA || {};
var $ = function (id) { return document.getElementById(id); };
var reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
var narrow = window.matchMedia('(max-width: 900px)');

/* ───────── дати ───────── */
var DAY = 864e5, T0 = Date.UTC(1941, 5, 22), LAST = Math.round((Date.UTC(1945, 4, 9) - T0) / DAY), WINDOW = 30;
var MG = ['січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня', 'вересня', 'жовтня', 'листопада', 'грудня'];
var MN = ['січень', 'лютий', 'березень', 'квітень', 'травень', 'червень', 'липень', 'серпень', 'вересень', 'жовтень', 'листопад', 'грудень'];
function idx(iso) { var p = String(iso).split('-'); return Math.round((Date.UTC(+p[0], +p[1] - 1, +(p[2] || 1)) - T0) / DAY); }
function dateOf(n) { return new Date(T0 + n * DAY); }
function iso(n) { return dateOf(n).toISOString().slice(0, 10); }
function p2(n) { return (n < 10 ? '0' : '') + n; }
function dm(n) { var d = dateOf(n); return p2(d.getUTCDate()) + '.' + p2(d.getUTCMonth() + 1) + '.' + d.getUTCFullYear(); }
function long(n) { var d = dateOf(n); return d.getUTCDate() + ' ' + MG[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); }
function monthEnd(n) { var d = dateOf(n); return Math.round((Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 1) - T0) / DAY) - 1; }
function clamp(n, a, b) { return Math.max(a, Math.min(b, n)); }
function plural(n, a, b, c) { var m = n % 10, h = n % 100; return m === 1 && h !== 11 ? a : (m > 1 && m < 5 && (h < 12 || h > 14) ? b : c); }
function records(n) { return n + ' ' + plural(n, 'запис', 'записи', 'записів'); }
function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

/* ───────── словники ───────── */
var TYPES = {
  front: ['Фронт', '#8f3326'], battle: ['Бій', '#b93a22'], air: ['Авіація', '#33688f'],
  partisan: ['Партизани', '#bd5a18'], upa: ['УПА', '#46672b'], repression: ['Репресії', '#66436f'],
  holocaust: ['Голокост', '#1f1c18'], occupation: ['Окупаційна влада', '#4a5563'], life: ['Життя людей', '#8a6a1c']
};
var SIDES = {
  german: 'німецький', soviet: 'радянський', partisan: 'партизанський', upa: 'повстанський (УПА)',
  polish: 'польський', jewish: 'єврейський', research: 'дослідження'
};
var UNIT_SIDES = {
  german: ['Німці та союзники', '#2b4a73'], hungarian: ['Угорці', '#8f6a0c'], soviet: ['Червона армія', '#ab2f27'],
  partisan: ['Радянські партизани', '#c4581a'], upa: ['УПА', '#3f6128'], police: ['Місцева поліція', '#6b5480'], polish: ['Польські партизани', '#8a3560'], other: ['Інші', '#555048']
};
var KINDS = { army: 'військова частина', hq: 'штаб', garrison: 'гарнізон, пост', partisan: 'партизанський загін', upa: 'загін УПА', police: 'поліція, загороджувальний загін', airfield: 'аеродром' };
function unitSide(f) {
  if (f.kind === 'police' && f.side === 'german' && /місцев|поліц/i.test(f.name)) return 'police';
  return UNIT_SIDES[f.side] ? f.side : 'other';
}

/* ───────── дані ───────── */
var EV = (D.events || []).map(function (e) {
  var s = idx(e.date), t = e.end ? idx(e.end) : (e.prec === 'month' ? monthEnd(s) : s);
  e.s = s; e.e = Math.max(s, t);
  e.q = norm([e.title, e.text, e.place, e.src].concat((e.also || []).map(function (a) { return [a.title, a.text, a.place, a.src].join(' '); })).join(' '));
  return e;
}).filter(function (e) { return e.e >= 0 && e.s <= LAST; });
EV.forEach(function (e) { e.s = Math.max(0, e.s); e.e = Math.min(LAST, e.e); });
/* запис про проміжок понад 60 днів («за всю окупацію») — не подія дня: окремо в стрічці, приглушено на карті */
EV.forEach(function (e) { e.long = e.e - e.s > 60; });
EV.sort(function (a, b) { return a.s - b.s || b.weight - a.weight; });
var BYID = {}; EV.forEach(function (e) { BYID[e.id] = e; });
function norm(s) { return String(s || '').toLowerCase().replace(/[’ʼ'`]/g, ''); }

var FORCES = (D.forces || []).map(function (f) {
  f.positions.forEach(function (p) { p.s = idx(p.from); p.e = idx(p.to); });
  return f;
});

var FRONT = (D.front || []).map(function (s) {
  var line = s.line;
  if (line && s.german === 'left') line = line.slice().reverse();
  return { day: idx(s.date), line: line ? resample(smooth(line), 96) : null, doc: s.certainty === 'documented', label: s.label, note: s.note, url: s.url };
}).sort(function (a, b) { return a.day - b.day; });

/* ───────── лінія фронту ───────── */
function smooth(p) {
  if (p.length < 3) return p;
  var out = [];
  for (var i = 0; i < p.length - 1; i++) {
    var a = p[i - 1] || p[i], b = p[i], c = p[i + 1], d = p[i + 2] || p[i + 1];
    for (var k = 0; k < 8; k++) {
      var t = k / 8, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map(function (j) {
        return 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3);
      }));
    }
  }
  out.push(p[p.length - 1]);
  return out;
}
function dist(a, b) { var k = Math.cos(a[0] * Math.PI / 180); return Math.hypot(a[0] - b[0], (a[1] - b[1]) * k) * 111.2; }
function resample(p, n) {
  var acc = [0], i;
  for (i = 1; i < p.length; i++) acc[i] = acc[i - 1] + dist(p[i - 1], p[i]);
  var total = acc[acc.length - 1] || 1, out = [], j = 1;
  for (i = 0; i < n; i++) {
    var d = total * i / (n - 1);
    while (j < p.length - 1 && acc[j] < d) j++;
    var seg = acc[j] - acc[j - 1], f = seg ? (d - acc[j - 1]) / seg : 0;
    out.push([p[j - 1][0] + (p[j][0] - p[j - 1][0]) * f, p[j - 1][1] + (p[j][1] - p[j - 1][1]) * f]);
  }
  return out;
}
function frontAt(t) {
  var i = -1;
  while (i + 1 < FRONT.length && FRONT[i + 1].day <= t) i++;
  if (i < 0) return { line: null, state: 'unknown' };
  var a = FRONT[i], b = FRONT[i + 1];
  if (!a.line) return { line: null, state: 'none', snap: a };
  var gap = b ? b.day - a.day : Infinity;
  if (gap > 150) return t - a.day > 45 ? { line: null, state: 'unknown' } : { line: a.line, state: 'hold', snap: a, doc: a.doc && t - a.day <= 1 };
  if (!b.line) return { line: a.line, state: 'hold', snap: a, doc: a.doc && t - a.day <= 1 };
  var f = (t - a.day) / gap;
  var line = f === 0 ? a.line : a.line.map(function (p, k) { return [p[0] + (b.line[k][0] - p[0]) * f, p[1] + (b.line[k][1] - p[1]) * f]; });
  var still = a.doc && b.doc && a.line.every(function (p, k) { return dist(p, b.line[k]) < 1.5; });
  var doc = still || (a.doc && t - a.day <= 1) || (b.doc && b.day - t <= 1);
  return { line: line, state: f === 0 ? 'snap' : (still ? 'snap' : 'between'), snap: a, next: b, doc: doc };
}

/* ───────── стан ───────── */
var S = {
  day: 0, win: null, q: '', sel: null, tab: 'feed', playing: false, speed: 1, limit: 80,
  offT: {}, offS: {}, offF: {}, front: true, sat: false
};
var SPEEDS = [2, 6, 20];

/* ───────── розділи ───────── */
var CHAPS = [].map.call(document.querySelectorAll('.vk-chap'), function (b) {
  var v = b.dataset.view.split(',').map(Number);
  return { el: b, id: b.dataset.id, from: clamp(idx(b.dataset.from), 0, LAST), to: clamp(idx(b.dataset.to), 0, LAST), date: clamp(idx(b.dataset.date), 0, LAST),
    center: [v[1], v[0]], zoom: v[2], title: b.querySelector('b').textContent, period: b.querySelector('small').textContent, text: b.querySelector('span').textContent };
});
function chapAt(t) {
  var best = -1;
  CHAPS.forEach(function (c, i) { if (t >= c.from && t <= c.to && (best < 0 || c.to - c.from < CHAPS[best].to - CHAPS[best].from)) best = i; });
  return best;
}
function chapById(id) { for (var i = 0; i < CHAPS.length; i++) if (CHAPS[i].id === id) return i; return -1; }

/* ───────── вибірка подій ───────── */
function passes(e) { return !S.offT[e.type] && !S.offS[e.side]; }
function range() { return S.win != null ? [CHAPS[S.win].from, CHAPS[S.win].to] : [S.day - WINDOW, S.day]; }
function inRange(long) {
  var r = range();
  return EV.filter(function (e) { return e.long === long && passes(e) && e.s <= r[1] && e.e >= r[0]; });
}
/* те, що відбувається «зараз»; за пошуку — усі знайдені за всю війну */
function shown() {
  if (S.q) return EV.filter(function (e) { return passes(e) && e.q.indexOf(S.q) >= 0; });
  return inRange(false);
}
function longShown() { return S.q ? [] : inRange(true); }
function years(e) {
  var a = dateOf(e.s), b = dateOf(e.e);
  if (a.getUTCFullYear() !== b.getUTCFullYear()) return a.getUTCFullYear() + '–' + b.getUTCFullYear();
  return MN[a.getUTCMonth()] + ' – ' + MN[b.getUTCMonth()] + ' ' + a.getUTCFullYear();
}

/* ═════════ значки подій ═════════ */
var GLYPH = {
  front: 'M3 8l3.500 3 3.500-3 3.500 3 3.500-3M3 13.500l3.500 3 3.500-3 3.500 3 3.500-3',
  battle: 'M5 5l10 10M15 5 5 15', air: 'M10 3v14M10 8l-7 4M10 8l7 4M10 15l-3 2M10 15l3 2',
  partisan: 'M10 4 16.500 15.500h-13z', upa: 'M10 3.500 16.500 10 10 16.500 3.500 10z',
  repression: 'M5.500 4.500v11M10 4.500v11M14.500 4.500v11M3.500 8h13',
  holocaust: 'M8 10h4v7H8zM10 2.500c2 2.500 2 4.500 0 5.500-2-1-2-3 0-5.500z', occupation: 'M5.500 17V3.500M5.500 4.500h10l-2.500 3.500 2.500 3.500h-10',
  life: 'M3.500 10 10 4l6.500 6M5.500 9v7h9V9'
};
function evCanvas(type, approx) {
  var c = document.createElement('canvas'), R = 3; c.width = c.height = 26 * R;
  var x = c.getContext('2d'), col = (TYPES[type] || TYPES.life)[1];
  x.scale(R, R);
  x.beginPath(); x.arc(13, 13, 11.4, 0, 7); x.fillStyle = approx ? '#f7f2e3' : col; x.fill();
  x.lineWidth = approx ? 2 : 1.6; x.strokeStyle = approx ? col : '#fffaf0';
  if (approx) x.setLineDash([3.6, 2.57]);
  x.stroke(); x.setLineDash([]);
  x.translate(13, 13); x.scale(0.82, 0.82); x.translate(-10, -10);
  x.lineWidth = 2; x.lineCap = x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = approx ? col : '#fffaf0';
  var path = new Path2D(GLYPH[type] || GLYPH.life);
  if (type === 'partisan' || type === 'upa') x.fill(path);
  if (type === 'holocaust') { x.fillStyle = approx ? col : '#f0c455'; x.strokeStyle = x.fillStyle; x.fill(path); }
  x.stroke(path);
  return c;
}
var ICONS = {};
Object.keys(TYPES).forEach(function (t) { ICONS[t] = evCanvas(t, false).toDataURL(); ICONS[t + '~'] = evCanvas(t, true).toDataURL(); });
function iconOf(e) { return ICONS[(TYPES[e.type] ? e.type : 'life') + (e.loc === 'approx' ? '~' : '')]; }

/* ═════════ умовні знаки сил ═════════ */
function symbol(f, approx) {
  var side = unitSide(f), c = UNIT_SIDES[side][1], n = norm(f.name), k = f.kind;
  var st = ' stroke="#fffaf0" stroke-width="1.6"' + (approx ? ' stroke-dasharray="3 2"' : '');
  var w = ' fill="none" stroke="#fffaf0" stroke-width="1.6" stroke-linecap="round"';
  var body;
  if (k === 'hq') body = '<path d="M7 27V3" stroke="#27231a" stroke-width="2"/><path d="M8 3h22v14H8z" fill="' + c + '"' + st + '/><path d="M13 10h12"' + w + '/>';
  else if (k === 'partisan') body = '<path d="M17 2 32 26H2z" fill="' + c + '"' + st + ' stroke-linejoin="round"/><path d="M17 12v8"' + w + '/>';
  else if (k === 'upa') body = '<path d="M17 1 31 14 17 27 3 14z" fill="' + c + '"' + st + '/><path d="M10 14h14"' + w + '/>';
  else if (k === 'police') body = '<path d="M7 3h20v12c0 6-5 9-10 11C12 24 7 21 7 15z" fill="' + c + '"' + st + '/><path d="M12 10h10M12 15h10"' + w + '/>';
  else if (k === 'garrison') body = '<path d="M5 3h24v22H5z" fill="' + c + '"' + st + '/><path d="M12 10h10v8H12z"' + w + '/>';
  else if (k === 'airfield') body = '<circle cx="17" cy="14" r="12.5" fill="' + c + '"' + st + '/><path d="M9 20 25 8M10 9l14 10"' + w + ' style="stroke-width:2.6"/>';
  else {
    body = '<path d="M3 5h28v18H3z" fill="' + c + '"' + st + '/>';
    if (/авіа|повітрян|бомбардув|винищув/.test(n)) body += '<path d="M9 14c3-4 6-2 8 0 2-2 5-4 8 0-3 4-6 2-8 0-2 2-5 4-8 0z" fill="#fffaf0"/>';
    else if (/танк/.test(n)) body += '<rect x="9" y="10" width="16" height="8" rx="4"' + w + '/>';
    else if (/кавал|кінн|кінно|козач/.test(n)) body += '<path d="M4 22 30 6"' + w + '/>';
    else if (/артил|гармат|гауб|міномет|зенітн/.test(n)) body += '<circle cx="17" cy="14" r="4" fill="#fffaf0"/>';
    else body += '<path d="M4 6 30 22M30 6 4 22"' + w + '/>';
  }
  /* приблизне місце — той самий знак «навиворіт»: світле поле, пунктирний контур кольору сторони */
  if (approx) body = body.split('#fffaf0').join('@').split('fill="' + c + '"').join('fill="#f7f2e3"').split('stroke="@" stroke-width="1.6" stroke-dasharray="3 2"').join('stroke="' + c + '" stroke-width="2" stroke-dasharray="4 2.2"').split('@').join(c);
  return '<svg viewBox="0 0 34 28" aria-hidden="true">' + body + '</svg>';
}

/* ═════════ карта ═════════ */
var map = null, mapOK = false;
var PAL = {
  light: { land: '#e9e4d1', wood: '#c3cda6', grass: '#dbdebd', wet: '#d2ddc8', tuft: '#5f857c', water: '#a5c2c6', river: '#4f8096', town: '#ddd2b9', road: '#c5b393', road2: '#d3c6aa', rail: '#575043', border: '#8d7f92', label: '#383224', label2: '#655c46', wlabel: '#2f6076', halo: '#ece7d5', shade: '#5d4c2c', high: '#fffdf2' },
  dark: { land: '#181710', wood: '#202819', grass: '#1c1f14', wet: '#19221d', tuft: '#41665b', water: '#1d3642', river: '#4d8299', town: '#2a251b', road: '#453d2e', road2: '#342f23', rail: '#938870', border: '#776a80', label: '#e3d8ba', label2: '#ada181', wlabel: '#86b7ca', halo: '#141309', shade: '#000000', high: '#6d6448' },
  sat: { land: '#20241c', wood: '#000000', grass: '#000000', wet: '#000000', tuft: '#000000', water: '#35596b', river: '#8ccbe0', town: '#000000', road: '#d8d0ba', road2: '#d8d0ba', rail: '#f2ead4', border: '#f0dcf6', label: '#fffaf0', label2: '#f0e9d6', wlabel: '#cdefff', halo: '#14140f', shade: '#000000', high: '#ffffff' }
};
var BIGRIVERS = ['Горинь', 'Случ', 'Ствига', 'Ствіга', 'Льва', 'Припʼять', 'Прип’ять', 'Прип\'ять', 'Стир', 'Гарынь', 'Случь', 'Прыпяць', 'Стыр', 'Ствіга'];
var NAME = ['coalesce', ['get', 'name:uk'], ['get', 'name']];
function theme() { return S.sat ? 'sat' : (document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light'); }

function baseLayers(P) {
  var z = function (a) { return ['interpolate', ['linear'], ['zoom']].concat(a); };
  var big = ['in', NAME, ['literal', BIGRIVERS]];
  var vis = function (v) { return v && S.sat ? 'none' : 'visible'; };
  var fill = function (id, sl, filter, paint) { return { id: id, type: 'fill', source: 'omt', 'source-layer': sl, filter: filter, layout: { visibility: vis(true) }, paint: paint }; };
  var line = function (id, sl, filter, paint, extra) {
    var l = { id: id, type: 'line', source: 'omt', 'source-layer': sl, filter: filter, layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: paint };
    for (var k in extra || {}) l[k] = extra[k];
    return l;
  };
  var label = function (id, sl, filter, layout, paint, extra) {
    var l = { id: id, type: 'symbol', source: 'omt', 'source-layer': sl, filter: filter, layout: layout, paint: paint };
    for (var k in extra || {}) l[k] = extra[k];
    return l;
  };
  var halo = function (c) { return { 'text-color': c, 'text-halo-color': P.halo, 'text-halo-width': 1.4 }; };
  var cls = function (a) { return ['in', ['get', 'class'], ['literal', a]]; };
  return [
    { id: 'bg', type: 'background', paint: { 'background-color': P.land } },
    { id: 'sat', type: 'raster', source: 'sat', layout: { visibility: S.sat ? 'visible' : 'none' }, paint: { 'raster-saturation': -0.25, 'raster-brightness-max': 0.9 } },
    fill('grass', 'landcover', cls(['grass']), { 'fill-color': P.grass }),
    fill('wood', 'landcover', cls(['wood']), { 'fill-color': P.wood, 'fill-opacity': 0.92 }),
    fill('wet', 'landcover', cls(['wetland']), { 'fill-color': P.wet }),
    fill('wet-p', 'landcover', cls(['wetland']), { 'fill-pattern': 'tuft', 'fill-opacity': 0.72 }),
    fill('town', 'landuse', cls(['residential', 'suburb', 'neighbourhood']), { 'fill-color': P.town }),
    { id: 'hill', type: 'hillshade', source: 'dem', layout: { visibility: vis(true) }, paint: { 'hillshade-exaggeration': 0.28, 'hillshade-shadow-color': P.shade, 'hillshade-highlight-color': P.high, 'hillshade-accent-color': P.shade } },
    fill('water', 'water', ['all'], { 'fill-color': P.water }),
    line('stream', 'waterway', ['all', ['!', big], ['!=', ['get', 'class'], 'river']], { 'line-color': P.river, 'line-opacity': 0.5, 'line-width': z([9, 0.3, 13, 1.4]) }, { minzoom: 9.5 }),
    line('river', 'waterway', ['all', ['!', big], ['==', ['get', 'class'], 'river']], { 'line-color': P.river, 'line-opacity': 0.8, 'line-width': z([7, 0.6, 10, 1.4, 13, 3]) }),
    line('bigriver', 'waterway', big, { 'line-color': P.river, 'line-width': z([7, 2.2, 9, 3.8, 11, 5.6, 14, 10]) }),
    line('road2', 'transportation', cls(['minor', 'tertiary']), { 'line-color': P.road2, 'line-width': z([11, 0.4, 15, 2.4]), 'line-opacity': S.sat ? 0.25 : 0.75 }, { minzoom: 11 }),
    line('road', 'transportation', cls(['motorway', 'trunk', 'primary', 'secondary']), { 'line-color': P.road, 'line-width': z([7, 0.4, 11, 1.1, 15, 3]), 'line-opacity': S.sat ? 0.35 : 0.7 }),
    line('rail', 'transportation', ['==', ['get', 'class'], 'rail'], { 'line-color': P.rail, 'line-width': z([7, 1.3, 11, 2.4, 14, 3.6]) }),
    line('rail-t', 'transportation', ['==', ['get', 'class'], 'rail'], { 'line-color': P.halo, 'line-width': z([7, 0.5, 11, 1.2, 14, 2]), 'line-dasharray': [4, 4] }, { minzoom: 8.5 }),
    line('border', 'boundary', ['all', ['==', ['get', 'admin_level'], 2], ['!=', ['get', 'maritime'], 1]], { 'line-color': P.border, 'line-width': z([7, 1, 12, 2]), 'line-dasharray': [5, 2, 1, 2], 'line-opacity': 0.8 }),
    label('river-n', 'waterway', ['any', big, ['==', ['get', 'class'], 'river']], { 'symbol-placement': 'line', 'text-field': NAME, 'text-font': ['Noto Sans Italic'], 'text-size': z([8, 11, 13, 15]), 'text-letter-spacing': 0.16, 'symbol-spacing': 320 }, halo(P.wlabel)),
    label('water-n', 'water_name', ['==', ['geometry-type'], 'Point'], { 'text-field': NAME, 'text-font': ['Noto Sans Italic'], 'text-size': 11 }, halo(P.wlabel), { minzoom: 10 }),
    label('hamlet', 'place', cls(['hamlet', 'isolated_dwelling', 'neighbourhood']), { 'text-field': NAME, 'text-font': ['Noto Sans Regular'], 'text-size': 10.5, 'text-padding': 4 }, halo(P.label2), { minzoom: 11.5 }),
    { id: 'gz-n', type: 'symbol', source: 'gz', minzoom: 7.8, maxzoom: 11, layout: { 'text-field': ['get', 'n'], 'text-font': ['Noto Sans Regular'], 'text-size': z([8, 10.5, 11, 12.5]), 'text-padding': 3, 'text-variable-anchor': ['top', 'bottom', 'left', 'right'], 'text-radial-offset': 0.6, 'symbol-sort-key': ['get', 'r'] }, paint: halo(P.label) },
    label('village', 'place', cls(['village']), { 'text-field': NAME, 'text-font': ['Noto Sans Regular'], 'text-size': z([8, 10.5, 12, 13.5]), 'text-padding': 3, 'text-variable-anchor': ['top', 'bottom', 'left', 'right'], 'text-radial-offset': 0.95 }, halo(P.label), { minzoom: 11 }),
    label('town-n', 'place', cls(['city', 'town']), { 'text-field': NAME, 'text-font': ['Noto Sans Bold'], 'text-size': ['interpolate', ['linear'], ['zoom'], 7, ['match', NAME, 'Дубровиця', 14, 11], 12, ['match', NAME, 'Дубровиця', 21, 16]],
      'text-transform': 'uppercase', 'text-letter-spacing': 0.08, 'text-variable-anchor': ['top', 'bottom'], 'text-radial-offset': ['match', NAME, 'Дубровиця', 1.25, 0.9], 'symbol-sort-key': ['match', NAME, 'Дубровиця', 0, 1] }, halo(P.label))
  ];
}

/* наші села: основа на малому збільшенні показує лише частину з них */
function villagePoints() {
  var towns = { 'Дубровиця': 1, 'Столін': 1, 'Сарни': 1, 'Пінськ': 1 }, near = [51.62, 26.6];
  return { type: 'FeatureCollection', features: (D.places || []).map(function (p) {
    return { type: 'Feature', geometry: { type: 'Point', coordinates: [p[1], p[0]] }, properties: { n: String(p[2]).replace(/\s*\(.*\)$/, ''), r: Math.hypot(p[0] - near[0], (p[1] - near[1]) * 0.62) } };
  }).filter(function (f) { return !towns[f.properties.n]; }) };
}

var EMPTY = { type: 'FeatureCollection', features: [] };
function dataLayers() {
  var w = ['get', 'w'];
  var front = [];
  [['g', 1, '#2b4a73'], ['s', -1, '#ab2f27']].forEach(function (s) {
    var k = s[0], dir = s[1], col = s[2];
    front.push({ id: 'fr-sh-' + k, type: 'line', source: 'front', layout: { 'line-join': 'round' }, paint: { 'line-color': col, 'line-width': ['interpolate', ['linear'], ['zoom'], 7, 14, 12, 46], 'line-offset': ['interpolate', ['linear'], ['zoom'], 7, dir * 8, 12, dir * 25], 'line-blur': ['interpolate', ['linear'], ['zoom'], 7, 8, 12, 26], 'line-opacity': 0.3 } });
  });
  front.push({ id: 'fr-case', type: 'line', source: 'front', layout: { 'line-join': 'round' }, paint: { 'line-color': '#fffaf0', 'line-width': 9, 'line-opacity': 0.55 } });
  [['g', 1, '#2b4a73'], ['s', -1, '#ab2f27']].forEach(function (s) {
    var k = s[0], dir = s[1], col = s[2];
    ['d', 'a'].forEach(function (c) {
      var p = { 'line-color': col, 'line-width': 3.4, 'line-offset': dir * 1.7 };
      if (c === 'a') p['line-dasharray'] = [2.6, 1.3];
      front.push({ id: 'fr-' + k + c, type: 'line', source: 'front', filter: ['==', ['get', 'c'], c], layout: { 'line-join': 'round' }, paint: p });
    });
    front.push({ id: 'fr-t-' + k, type: 'symbol', source: 'front', layout: { 'symbol-placement': 'line', 'symbol-spacing': 24, 'icon-image': 'tooth-' + k, 'icon-allow-overlap': true, 'icon-ignore-placement': true, 'icon-rotation-alignment': 'map', 'icon-keep-upright': false, 'icon-offset': [0, dir * 6] } });
  });
  var size = ['interpolate', ['linear'], ['zoom'], 7, ['match', w, 3, 1, 2, 0.74, 0.56], 11, ['match', w, 3, 1.34, 2, 1.02, 0.84]];
  return [
    { id: 'trail', type: 'line', source: 'trail', filter: ['==', ['geometry-type'], 'LineString'], paint: { 'line-color': ['get', 'col'], 'line-width': 2.5, 'line-dasharray': [1.5, 1.5] } },
    { id: 'trail-p', type: 'circle', source: 'trail', filter: ['==', ['geometry-type'], 'Point'], paint: { 'circle-radius': 4.5, 'circle-color': '#fffaf0', 'circle-stroke-color': ['get', 'col'], 'circle-stroke-width': 2.5 } }
  ].concat(front, [
    { id: 'ev-long', type: 'symbol', source: 'evl', layout: { 'icon-image': ['get', 'i'], 'icon-size': ['interpolate', ['linear'], ['zoom'], 7, 0.5, 11, 0.74], 'icon-allow-overlap': true, 'icon-ignore-placement': true, 'icon-offset': [15, 15] }, paint: { 'icon-opacity': 0.4 } },
    { id: 'ev-halo', type: 'circle', source: 'ev', filter: ['all', ['!', ['has', 'point_count']], ['==', w, 3]], paint: { 'circle-radius': ['interpolate', ['linear'], ['zoom'], 7, 17, 11, 23], 'circle-color': 'rgba(224,180,70,.34)', 'circle-stroke-color': '#c59a2c', 'circle-stroke-width': 2, 'circle-opacity': ['get', 'o'], 'circle-stroke-opacity': ['get', 'o'] } },
    { id: 'ev-pt', type: 'symbol', source: 'ev', filter: ['!', ['has', 'point_count']], layout: { 'icon-image': ['get', 'i'], 'icon-size': size, 'icon-allow-overlap': true, 'icon-ignore-placement': true, 'symbol-sort-key': w }, paint: { 'icon-opacity': ['get', 'o'] } },
    { id: 'ev-cl', type: 'symbol', source: 'ev', filter: ['has', 'point_count'], layout: { 'icon-image': ['concat', 'cl-', ['to-string', ['get', 'point_count']], '-', ['to-string', ['get', 'maxw']]], 'icon-allow-overlap': true, 'icon-ignore-placement': true } }
  ]);
}

function canvasData(c) { return c.getContext('2d').getImageData(0, 0, c.width, c.height); }
function makeImage(id) {
  var c = document.createElement('canvas'), x, m;
  if (id === 'tuft') {
    c.width = c.height = 48; x = c.getContext('2d'); x.strokeStyle = PAL[theme()].tuft; x.lineWidth = 2; x.lineCap = 'round';
    [[11, 14], [35, 37]].forEach(function (p) {
      x.beginPath(); x.moveTo(p[0] - 9, p[1]); x.lineTo(p[0] + 9, p[1]);
      x.moveTo(p[0], p[1] - 2); x.lineTo(p[0], p[1] - 8); x.moveTo(p[0] - 3, p[1] - 2); x.lineTo(p[0] - 6, p[1] - 6); x.moveTo(p[0] + 3, p[1] - 2); x.lineTo(p[0] + 6, p[1] - 6); x.stroke();
    });
    return canvasData(c);
  }
  if ((m = /^tooth-([gs])$/.exec(id))) {
    c.width = c.height = 16; x = c.getContext('2d'); x.fillStyle = m[1] === 'g' ? '#2b4a73' : '#ab2f27';
    x.beginPath();
    if (m[1] === 'g') { x.moveTo(3, 4); x.lineTo(13, 4); x.lineTo(8, 14); } else { x.moveTo(3, 12); x.lineTo(13, 12); x.lineTo(8, 2); }
    x.fill(); return canvasData(c);
  }
  if ((m = /^ev-(\w+?)(~?)$/.exec(id))) return canvasData(evCanvas(m[1], !!m[2]));
  if ((m = /^cl-(\d+)-(\d)$/.exec(id))) {
    var n = +m[1], r = Math.min(20, 12 + Math.sqrt(n) * 1.5), S3 = Math.ceil((r + 4) * 2);
    c.width = c.height = S3 * 2; x = c.getContext('2d'); x.scale(2, 2); x.translate(S3 / 2, S3 / 2);
    if (m[2] === '3') { x.beginPath(); x.arc(0, 0, r + 2.6, 0, 7); x.fillStyle = '#c59a2c'; x.fill(); }
    x.beginPath(); x.arc(0, 0, r, 0, 7); x.fillStyle = '#27231a'; x.fill(); x.lineWidth = 1.6; x.strokeStyle = '#fffaf0'; x.stroke();
    x.fillStyle = '#fffaf0'; x.font = '700 ' + (n > 99 ? 11 : 12.5) + 'px Manrope, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(n, 0, 0.5);
    return canvasData(c);
  }
  return null;
}
var RATIO = { tuft: 2, tooth: 1.4, ev: 3, cl: 2 };
function addImg(id) {
  if (map.hasImage(id)) return;
  var d = makeImage(id);
  if (d) map.addImage(id, d, { pixelRatio: RATIO[id.split('-')[0]] });
}

function initMap() {
  if (!window.maplibregl) return failMap('Карта не завантажилась. Стрічка й шкала часу працюють.');
  try {
    map = new maplibregl.Map({
      container: 'vkMap',
      style: {
        version: 8,
        glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
        sources: {
          omt: { type: 'vector', url: 'https://tiles.openfreemap.org/planet', attribution: '<a href="https://openfreemap.org">OpenFreeMap</a> © OpenMapTiles, © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' },
          dem: { type: 'raster-dem', tiles: ['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'], encoding: 'terrarium', tileSize: 256, maxzoom: 13 },
          sat: { type: 'raster', tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'], tileSize: 256, maxzoom: 17, attribution: 'Супутник: Esri, Maxar, Earthstar Geographics' },
          gz: { type: 'geojson', data: villagePoints() },
          front: { type: 'geojson', data: EMPTY, tolerance: 0.2 },
          trail: { type: 'geojson', data: EMPTY },
          evl: { type: 'geojson', data: EMPTY },
          ev: { type: 'geojson', data: EMPTY, cluster: true, clusterRadius: narrow.matches ? 34 : 24, clusterMaxZoom: 17, maxzoom: 19, clusterProperties: { maxw: ['max', ['get', 'w']] } }
        },
        layers: baseLayers(PAL[theme()]).concat(dataLayers())
      },
      center: [26.6, 51.62], zoom: 8.8, minZoom: 6, maxZoom: 16, maxBounds: [[21.5, 49.4], [31.5, 53.6]],
      attributionControl: false, dragRotate: false, pitchWithRotate: false, touchPitch: false
    });
  } catch (err) { map = null; return failMap('Браузер не зміг показати карту (потрібен WebGL). Стрічка й шкала часу працюють.'); }
  map.touchZoomRotate.disableRotation();
  map.addControl(new maplibregl.AttributionControl({ compact: true }), 'bottom-right');
  map.addControl(new maplibregl.ScaleControl({ unit: 'metric', maxWidth: 110 }), 'bottom-left');
  map.on('styleimagemissing', function (e) { addImg(e.id); });
  map.on('style.load', function () {
    ['tuft', 'tooth-g', 'tooth-s'].forEach(addImg);
    mapOK = true; restyle(); fit(false); renderAll();
  });
  var baseSeen = false;
  map.on('data', function (e) { if (e.sourceId === 'omt' && e.tile) { baseSeen = true; noBase(false); } });
  map.on('error', function (e) { if (!baseSeen && (e.sourceId === 'omt' || /openfreemap\.org\/planet/.test((e.error && (e.error.url || e.error.message)) || ''))) noBase(true); });
  setTimeout(function () { if (!baseSeen) noBase(true); }, 7000);
  map.on('load', function () {
    var a = document.querySelector('.vk-map .maplibregl-ctrl-attrib');
    if (a && narrow.matches) { a.classList.remove('maplibregl-compact-show'); a.removeAttribute('open'); }
  });
  map.on('click', onMapClick);
  map.on('move', placeSideLabels);
  map.on('moveend', function () { layoutUnits(); layoutPlaces(); placeSideLabels(); });
  map.on('zoom', function () { $('vkMap').classList.toggle('near', map.getZoom() >= 10.6); });
  var tip = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 16, className: 'vk-pop' });
  ['ev-pt', 'ev-long'].forEach(function (layer) {
  map.on('mousemove', layer, function (e) {
    var ev = BYID[e.features[0].properties.id]; if (!ev || narrow.matches) return;
    map.getCanvas().style.cursor = 'pointer';
    tip.setLngLat([ev.lon, ev.lat]).setHTML('<small>' + esc(when(ev)) + ', ' + esc(ev.place) + '</small>' + esc(ev.title)).addTo(map);
  });
  map.on('mouseleave', layer, function () { map.getCanvas().style.cursor = ''; tip.remove(); });
  });
  map.on('mouseenter', 'ev-cl', function () { map.getCanvas().style.cursor = 'pointer'; });
  map.on('mouseleave', 'ev-cl', function () { map.getCanvas().style.cursor = ''; });
  if (window.ResizeObserver) new ResizeObserver(function () { map.resize(); }).observe($('vkMap'));
}
function failMap(msg) { var n = $('vkNoBase'); n.textContent = msg; n.hidden = false; }

function restyle() {
  if (!mapOK) return;
  baseLayers(PAL[theme()]).forEach(function (l) {
    for (var k in l.paint) if (k !== 'fill-pattern') map.setPaintProperty(l.id, k, l.paint[k]);
    if (l.layout && l.layout.visibility) map.setLayoutProperty(l.id, 'visibility', l.layout.visibility);
  });
  if (map.hasImage('tuft')) map.updateImage('tuft', makeImage('tuft'));
}

/* початковий вигляд: уся округа, штамп карти не закриває місто */
function homePadding() {
  var h = $('vkMap').clientHeight, w = $('vkMap').clientWidth;
  if (narrow.matches) return { top: Math.min(120, h * 0.22), bottom: 10, left: 8, right: 8 };
  return { top: 10, bottom: 10, left: Math.min(300, w * 0.3), right: 10 };
}
function fit(animate) {
  if (!mapOK) return;
  map.fitBounds(narrow.matches ? [[26.15, 51.38], [27.05, 51.95]] : [[26.02, 51.32], [27.18, 51.98]], { padding: homePadding(), duration: animate && !reduced.matches ? 900 : 0 });
}
function sheetOverlap() {
  if (!narrow.matches) return 0;
  var st = $('vkMap').getBoundingClientRect(), p = $('vkPanel');
  var target = p.classList.contains('half') ? $('vkApp').clientHeight * 0.62 : p.classList.contains('open') ? $('vkApp').clientHeight - 8 : 0;
  return target ? clamp(st.bottom - ($('vkApp').getBoundingClientRect().bottom - target), 0, st.height * 0.6) : 0;
}
function fly(center, zoom) {
  if (!mapOK) return;
  var o = { center: center, zoom: zoom, padding: { top: narrow.matches ? 90 : 0, left: narrow.matches ? 0 : 200, right: 0, bottom: sheetOverlap() } };
  if (reduced.matches) map.jumpTo(o); else map.flyTo(Object.assign(o, { speed: 1.1, curve: 1.3, essential: true }));
}

/* ───────── шари даних ───────── */
var curFront = { line: null }, sideG, sideS;
function renderFront() {
  var f = frontAt(S.day); curFront = f;
  var el = $('vkFront');
  var t;
  if (f.state === 'unknown') t = FRONT.length ? 'Лінії фронту в районі на цю дату в нас нема.' : '';
  else if (f.state === 'none') t = esc(f.snap.label && !/^фронту в районі нема$/i.test(f.snap.label) ? f.snap.label : 'Фронту в районі нема') + '.';
  else if (f.state === 'between') t = 'Фронт між ' + dm(f.snap.day) + ' і ' + dm(f.next.day) + '<span class="more">: положення проміжне, приблизне</span>.';
  else t = (f.doc ? 'Фронт за документами' : 'Фронт, приблизно') + ', ' + dm(f.snap.day) + (f.snap.label ? '<span class="more">: ' + esc(f.snap.label) + '</span>' : '') + '.';
  el.innerHTML = t; el.classList.toggle('on', !!f.line);
  if (!mapOK) return;
  var on = f.line && S.front;
  map.getSource('front').setData(on ? { type: 'Feature', properties: { c: f.doc ? 'd' : 'a' }, geometry: { type: 'LineString', coordinates: f.line.map(function (p) { return [p[1], p[0]]; }) } } : EMPTY);
  placeSideLabels();
}
function placeSideLabels() {
  if (!mapOK) return;
  if (!sideG) {
    var mk = function (cls, text) { var d = document.createElement('div'); d.className = 'vk-sidelbl ' + cls; d.textContent = text; return new maplibregl.Marker({ element: d }); };
    sideG = mk('g', 'німецький бік'); sideS = mk('s', 'радянський бік');
  }
  var f = curFront;
  if (!f || !f.line || !S.front || map.getContainer().clientHeight < 380) { sideG.remove(); sideS.remove(); return; }
  var cv = map.getContainer(), box0 = cv.getBoundingClientRect(), keep = [document.querySelector('.vk-plate'), document.querySelector('.vk-tools')].map(function (n) { var r = n.getBoundingClientRect(); return [r.left - box0.left - 70, r.top - box0.top - 30, r.right - box0.left + 70, r.bottom - box0.top + 30]; });
  var cx = cv.clientWidth * (narrow.matches ? 0.5 : 0.6), cy = cv.clientHeight * 0.55, best = null, bd = 1e9;
  for (var i = 8; i < f.line.length - 8; i += 2) {
    var p = map.project([f.line[i][1], f.line[i][0]]);
    if (p.x < 60 || p.y < 40 || p.x > cv.clientWidth - 90 || p.y > cv.clientHeight - 50) continue;
    if (keep.some(function (k) { return p.x > k[0] && p.x < k[2] && p.y > k[1] && p.y < k[3]; })) continue;
    var d = Math.hypot(p.x - cx, p.y - cy);
    unitBoxes.forEach(function (b) { if (Math.hypot(b.x - p.x, b.y - p.y) < 90) d += 400; });
    if (d < bd) { bd = d; best = i; }
  }
  if (best == null) { sideG.remove(); sideS.remove(); return; }
  var a = map.project([f.line[best - 4][1], f.line[best - 4][0]]), b = map.project([f.line[best + 4][1], f.line[best + 4][0]]), c = map.project([f.line[best][1], f.line[best][0]]);
  var hx = b.x - a.x, hy = b.y - a.y, len = Math.hypot(hx, hy) || 1, nx = -hy / len, ny = hx / len;
  var off = 30 + Math.abs(nx) * 34;
  sideG.setLngLat(map.unproject([c.x + nx * off, c.y + ny * off])).addTo(map);
  sideS.setLngLat(map.unproject([c.x - nx * off, c.y - ny * off])).addTo(map);
}

function iconId(e) { return 'ev-' + (TYPES[e.type] ? e.type : 'life') + (e.loc === 'approx' ? '~' : ''); }
function renderEvents() {
  if (!mapOK) return;
  var full = !!S.q || S.win != null;
  var fc = function (list, props) {
    return { type: 'FeatureCollection', features: list.filter(function (e) { return e.lat != null; }).map(function (e) {
      return { type: 'Feature', geometry: { type: 'Point', coordinates: [e.lon, e.lat] }, properties: props(e) };
    }) };
  };
  map.getSource('ev').setData(fc(shown(), function (e) {
    var age = Math.max(0, S.day - e.e), o = full || age <= 3 ? 1 : Math.max(0.5, 1 - (age - 3) / WINDOW * 0.55);
    return { id: e.id, w: e.weight, i: iconId(e), o: o };
  }));
  map.getSource('evl').setData(fc(longShown(), function (e) { return { id: e.id, i: iconId(e) }; }));
}

var UNITS = {};
var KORDER = { army: 0, hq: 1, airfield: 2, garrison: 3, partisan: 4, upa: 4, police: 5 };
function activePos(f, t) { for (var i = f.positions.length - 1; i >= 0; i--) { var p = f.positions[i]; if (t >= p.s && t <= p.e) return p; } return null; }
function renderUnits() {
  if (!mapOK) return;
  FORCES.forEach(function (f) {
    var p = !S.offF[unitSide(f)] && activePos(f, S.day), u = UNITS[f.id];
    if (!p) { if (u) { cancelAnimationFrame(u.raf); u.marker.remove(); delete UNITS[f.id]; } return; }
    var approx = p.certainty !== 'documented';
    if (!u) {
      var el = document.createElement('button'); el.type = 'button'; el.className = 'vk-unit';
      el.innerHTML = symbol(f, approx) + '<i></i><span></span>';
      u = UNITS[f.id] = { f: f, el: el, pos: p, approx: approx, group: [], marker: new maplibregl.Marker({ element: el }).setLngLat([p.lon, p.lat]).addTo(map) };
      el.addEventListener('click', clickUnit(u));
    } else if (u.pos !== p) {
      var from = u.marker.getLngLat(), moved = from.lng !== p.lon || from.lat !== p.lat;
      cancelAnimationFrame(u.raf);
      if (moved && !reduced.matches && Math.abs(p.s - u.pos.e) <= 14) glide(u, from, p); else u.marker.setLngLat([p.lon, p.lat]);
      if (u.approx !== approx) u.el.firstChild.outerHTML = symbol(f, approx);
      u.pos = p; u.approx = approx;
    }
    u.el.classList.toggle('approx', approx);
  });
  layoutUnits();
}
function clickUnit(u) {
  return function (ev) { ev.stopPropagation(); if (u.group.length > 1) openUnits(u.group); else openForce(u.f); };
}
function glide(u, from, p) {
  var t0 = performance.now();
  (function step(now) {
    var k = clamp((now - t0) / 800, 0, 1), s = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    u.marker.setLngLat([from.lng + (p.lon - from.lng) * s, from.lat + (p.lat - from.lat) * s]);
    if (k < 1) u.raf = requestAnimationFrame(step); else layoutUnits();
  })(t0);
}
/* частини однієї сторони, що стоять поруч, складаються в один значок із числом;
   значки стають біля точки, не закриваючи події й одна одну */
var SPOTS = [[0, -27], [32, -14], [-32, -14], [0, 29], [33, 17], [-33, 17], [0, -56], [34, -44], [-34, -44], [64, -14], [-64, -14], [0, 58], [0, -85], [66, -44], [-66, -44], [66, 17], [-66, 17], [34, 46], [-34, 46], [0, 87]];
var unitBoxes = [];
function layoutUnits() {
  if (!mapOK) return;
  var z = map.getZoom(), merge = z >= 11.3 ? 0 : (z >= 10 ? 26 : 40);
  if (narrow.matches) merge *= 1.45;
  var dots = shown().filter(function (e) { return e.lat != null; }).map(function (e) { var p = map.project([e.lon, e.lat]); return { x: p.x, y: p.y }; });
  var list = Object.keys(UNITS).map(function (k) { return UNITS[k]; }).sort(function (a, b) {
    return (KORDER[a.f.kind] - KORDER[b.f.kind]) || (a.f.id < b.f.id ? -1 : 1);
  });
  var groups = [];
  list.forEach(function (u) {
    var pt = map.project([u.pos.lon, u.pos.lat]), side = unitSide(u.f);
    var g = merge && groups.filter(function (g) { return g.side === side && Math.hypot(g.x - pt.x, g.y - pt.y) < merge; })[0];
    if (g) g.items.push(u); else groups.push({ side: side, x: pt.x, y: pt.y, items: [u] });
  });
  unitBoxes = [];
  groups.forEach(function (g) {
    var u = g.items[0], n = g.items.length, best = null, bs = 1e9;
    for (var i = 0; i < SPOTS.length; i++) {
      var x = g.x + SPOTS[i][0], y = g.y + SPOTS[i][1], score = i * 0.4;
      unitBoxes.forEach(function (b) { score += Math.max(0, 36 - Math.abs(b.x - x)) * Math.max(0, 29 - Math.abs(b.y - y)) / 6; });
      dots.forEach(function (d) { if (Math.abs(d.x - x) < 27 && Math.abs(d.y - y) < 23) score += 14; });
      if (score < bs) { bs = score; best = { x: x, y: y, o: SPOTS[i] }; }
      if (score <= i * 0.4) break;
    }
    unitBoxes.push(best);
    var title = n > 1 ? n + ' ' + plural(n, 'частина', 'частини', 'частин') + ': ' + UNIT_SIDES[g.side][0] : u.f.name;
    u.group = g.items.map(function (x) { return x.f; });
    u.marker.setOffset(best.o);
    u.el.classList.remove('hid');
    u.el.classList.toggle('many', n > 1);
    u.el.classList.toggle('sel', !!(S.sel && S.sel.force && u.group.indexOf(S.sel.force) >= 0));
    u.el.children[1].textContent = n > 1 ? n : '';
    u.el.children[2].textContent = title;
    u.el.setAttribute('aria-label', title + ', ' + u.pos.place);
    g.items.slice(1).forEach(function (x) { x.group = []; x.el.classList.add('hid'); });
  });
  var solo = groups.length <= 6;
  groups.forEach(function (g) { g.items[0].el.classList.toggle('solo', solo && g.items.length === 1); });
}

/* підписи опорних сіл — лише коли основа не завантажилась */
var placeMarks = null;
function noBase(on) {
  $('vkNoBase').hidden = !on;
  if (!map) return;
  if (on && !placeMarks) {
    var big = { 'Дубровиця': 1, 'Столін': 2, 'Сарни': 3, 'Пінськ': 4 };
    placeMarks = (D.places || []).map(function (p) {
      var d = document.createElement('div'), name = p[2];
      d.className = 'vk-place' + (big[name] ? ' big' : ''); d.textContent = name;
      return { el: d, rank: big[name] || 10, ll: [p[1], p[0]], m: new maplibregl.Marker({ element: d, anchor: 'top', offset: [0, 7] }).setLngLat([p[1], p[0]]) };
    }).sort(function (a, b) { return a.rank - b.rank; });
    layoutPlaces();
  } else if (!on && placeMarks) { placeMarks.forEach(function (p) { p.m.remove(); }); placeMarks = null; }
}
function layoutPlaces() {
  if (!placeMarks) return;
  var used = [];
  placeMarks.forEach(function (p) {
    var pt = map.project(p.ll), w = p.el.textContent.length * (p.rank < 10 ? 10 : 6.5) + 8;
    var box = [pt.x - w / 2, pt.y + 6, pt.x + w / 2, pt.y + 30];
    var hit = used.some(function (u) { return box[0] < u[2] && box[2] > u[0] && box[1] < u[3] && box[3] > u[1]; });
    if (hit) p.m.remove(); else { used.push(box); p.m.addTo(map); }
  });
}

var selMark = null;
function renderSel() {
  if (!mapOK) return;
  if (selMark) { selMark.remove(); selMark = null; }
  if (S.sel && S.sel.ev && S.sel.ev.lat != null) {
    var d = document.createElement('div'); d.className = 'vk-selmark';
    selMark = new maplibregl.Marker({ element: d }).setLngLat([S.sel.ev.lon, S.sel.ev.lat]).addTo(map);
  }
  var tr = EMPTY;
  if (S.sel && S.sel.force) {
    var f = S.sel.force, col = UNIT_SIDES[unitSide(f)][1];
    var pts = f.positions.map(function (p) { return [p.lon, p.lat]; }).filter(function (p, i, a) { return !i || p[0] !== a[i - 1][0] || p[1] !== a[i - 1][1]; });
    var feats = pts.map(function (p) { return { type: 'Feature', properties: { col: col }, geometry: { type: 'Point', coordinates: p } }; });
    if (pts.length > 1) feats.push({ type: 'Feature', properties: { col: col }, geometry: { type: 'LineString', coordinates: pts } });
    tr = { type: 'FeatureCollection', features: feats };
  }
  map.getSource('trail').setData(tr);
}

/* ═════════ журнал ═════════ */
function when(e) {
  if (e.long) return years(e);
  if (e.prec === 'month') { var d = dateOf(e.s); return MN[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); }
  if (e.e > e.s) return dm(e.s) + ' – ' + dm(e.e);
  return dm(e.s);
}
function item(e) {
  return '<li><button type="button" class="vk-item w' + e.weight + '" data-id="' + esc(e.id) + '"><img src="' + iconOf(e) + '" alt="' + esc((TYPES[e.type] || TYPES.life)[0]) + '">' +
    '<span><small>' + esc(when(e)) + (e.place ? ', ' + esc(e.place) : '') + '</small><b>' + esc(e.title) + '</b></span></button></li>';
}
var nowKey = '';
function renderNow() {
  var i = S.win != null ? S.win : chapAt(S.day), el = $('vkNow');
  CHAPS.forEach(function (c, k) { c.el.setAttribute('aria-current', k === i ? 'true' : 'false'); });
  var key = S.q ? 'q' : i + '|' + (S.win != null);
  if (key === nowKey) return;
  nowKey = key;
  el.hidden = !!S.q || i < 0;
  el.classList.remove('open');
  if (el.hidden) return;
  var c = CHAPS[i];
  el.innerHTML = '<h2>' + esc(c.title) + '</h2><p class="per">Розділ ' + (i + 1) + ' з ' + CHAPS.length + ', ' + esc(c.period) + '</p><p class="tx">' + esc(c.text) + '</p>' +
    '<div class="acts">' + (S.win != null ? '' : '<button type="button" class="vk-btn pri" data-chap="' + i + '">На карті</button>') +
    '<button type="button" class="vk-btn" data-act="more" aria-expanded="false">Читати все</button><span class="gap"></span>' +
    '<button type="button" class="vk-btn arr" data-chap="' + (i - 1) + '"' + (i ? '' : ' disabled') + ' aria-label="Попередній розділ" title="Попередній розділ">‹</button>' +
    '<button type="button" class="vk-btn arr" data-chap="' + (i + 1) + '"' + (i < CHAPS.length - 1 ? '' : ' disabled') + ' aria-label="Наступний розділ" title="Наступний розділ">›</button></div>';
  requestAnimationFrame(function () {
    var tx = el.querySelector('p.tx'), m = el.querySelector('[data-act="more"]');
    if (tx && m && tx.offsetParent && tx.scrollHeight <= tx.clientHeight + 2) m.hidden = true;
  });
}
var feedKey = '', feedAt = 0, longOpen = false, longKey = '';
function renderLong(list) {
  var box = $('vkLong');
  var key = list.map(function (e) { return e.id; }).join();
  if (key === longKey) return;
  longKey = key;
  box.hidden = !list.length;
  if (!list.length) { box.innerHTML = ''; return; }
  var y0 = Math.min.apply(null, list.map(function (e) { return dateOf(e.s).getUTCFullYear(); }));
  var y1 = Math.max.apply(null, list.map(function (e) { return dateOf(e.e).getUTCFullYear(); }));
  box.innerHTML = '<details' + (longOpen ? ' open' : '') + '><summary><b>За весь цей період</b><small>' + (y0 === y1 ? y0 : y0 + '–' + y1) + ', ' + records(list.length) + '</small></summary>' +
    '<p>Записи про тривалі проміжки, без однієї дати.</p><ol class="vk-feed">' + list.map(item).join('') + '</ol></details>';
  box.firstChild.addEventListener('toggle', function () { longOpen = this.open; });
}
function renderFeed(force) {
  renderNow();
  /* під час відтворення стрічку переписуємо не частіше ніж двічі на секунду */
  if (S.playing && !force) { if (performance.now() - feedAt < 500) return; feedAt = performance.now(); }
  var list = shown(), head;
  renderLong(longShown());
  /* запис із точністю до місяця стає в кінці свого місяця, щоб не випереджати денні */
  var back = !S.q && S.win == null;
  var key0 = function (e) { return e.prec !== 'month' ? e.s : back ? Math.min(e.e, S.day - 0.5) : e.e; };
  list = list.slice().sort(function (a, b) { return (back ? key0(b) - key0(a) : key0(a) - key0(b)) || b.weight - a.weight; });
  var key = list.map(function (e) { return e.id; }).join() + '|' + S.q + '|' + S.win + '|' + S.limit + (list.length ? '' : '|' + S.day);
  if (S.q) head = 'Знайдено за всю війну: ' + records(list.length) + '.';
  else if (S.win != null) head = 'Усі записи розділу: ' + list.length + '. <button type="button" class="vk-btn" data-act="unwin">Лише 30 днів</button>';
  else head = '30 днів до ' + dm(S.day) + ': ' + records(list.length) + '.';
  $('vkFHead').innerHTML = head;
  if (key === feedKey && !force) return;
  feedKey = key;
  var ol = $('vkFeed');
  if (!list.length) {
    var h;
    if (S.q) h = '<p>Нічого не знайдено. Спробуйте коротшу частину назви, наприклад «Залуж».</p>';
    else {
      var prev = neighbour(-1), next = neighbour(1);
      h = '<p>За ' + (S.win != null ? 'цей розділ' : 'ці 30 днів') + (longShown().length ? ' записів із датою в нас нема.' : ' записів у нас нема.') + '</p><div class="acts">' +
        (prev ? '<button type="button" class="vk-btn" data-go="' + prev.s + '">Раніший: ' + dm(prev.s) + '</button>' : '') +
        (next ? '<button type="button" class="vk-btn" data-go="' + next.s + '">Наступний: ' + dm(next.s) + '</button>' : '') + '</div>';
    }
    ol.innerHTML = '<li class="vk-empty">' + h + '</li>';
    return;
  }
  ol.innerHTML = list.slice(0, S.limit).map(item).join('') +
    (list.length > S.limit ? '<li><button type="button" class="vk-btn vk-more" data-act="moreitems">Показати ще ' + Math.min(80, list.length - S.limit) + '</button></li>' : '');
}
function neighbour(dir) {
  var i;
  if (dir > 0) { for (i = 0; i < EV.length; i++) if (!EV[i].long && EV[i].s > S.day && passes(EV[i])) return EV[i]; }
  else { for (i = EV.length - 1; i >= 0; i--) if (!EV[i].long && EV[i].s < S.day && passes(EV[i])) return EV[i]; }
  return null;
}

/* ───────── картки ───────── */
var BACK = '<button type="button" class="vk-back" data-act="close"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg>До стрічки</button>';
function linkBtn(url, label, pri) {
  if (!url) return '';
  var ext = /^https?:/.test(url);
  return '<a class="vk-btn' + (pri ? ' pri' : '') + '" href="' + esc(url) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' + label + '</a>';
}
function showCard(html, keepSheet) {
  var c = $('paneCard');
  c.innerHTML = BACK + html; c.hidden = false; c.scrollTop = 0;
  ['paneFeed', 'paneChap', 'paneKey'].forEach(function (p) { $(p).hidden = true; });
  if (narrow.matches && !keepSheet && !$('vkPanel').classList.contains('open')) sheet('half');
}
function closeCard() {
  S.sel = null; renderSel(); renderUnits(); setTab(S.tab); writeHash();
}
function openEvent(e, opts) {
  opts = opts || {};
  stop();
  if (S.win != null && !(e.s <= CHAPS[S.win].to && e.e >= CHAPS[S.win].from)) S.win = null;
  S.sel = { ev: e };
  if (!opts.keepDay && !(e.long && S.day >= e.s && S.day <= e.e)) S.day = e.s;
  var t = TYPES[e.type] || TYPES.life;
  var locTxt = e.lat == null ? 'точку на карті не визначено' : e.loc === 'exact' ? 'точне місце' : e.loc === 'village' ? 'позначено за селом' : 'місце приблизне';
  var rows = '<div><dt>Чий запис</dt><dd>' + esc(SIDES[e.side] || e.side) + '</dd></div><div><dt>Тип</dt><dd>' + esc(t[0]) + '</dd></div>';
  if (e.src) rows += '<div><dt>Джерело</dt><dd>' + esc(e.src) + '</dd></div>';
  var more = (e.also || []).map(function (a) {
    var src = a.url ? '<a href="' + esc(a.url) + '">' + esc(a.src || 'документ') + '</a>' : esc(a.src || '');
    return '<div class="vk-also"><p class="body">' + esc(a.text || a.title || '') + '</p><p class="where">' + (a.side ? esc(SIDES[a.side] || a.side) + ' запис' : '') + (src ? '. <i>' + src + '</i>' : '') + '</p></div>';
  }).join('');
  var same = EV.filter(function (x) { return x !== e && e.place && x.place === e.place; })
    .sort(function (a, b) { return Math.abs(a.s - e.s) - Math.abs(b.s - e.s); }).slice(0, 6).sort(function (a, b) { return a.s - b.s; });
  var ext = e.url && /^https?:/.test(e.url);
  showCard('<p class="when">' + (e.prec === 'day' && e.e === e.s ? long(e.s) : esc(when(e))) + '</p><h2>' + esc(e.title) + '</h2>' +
    '<p class="where">' + esc(e.place) + ' <i>— ' + locTxt + '</i></p>' + (e.text ? '<p class="body">' + esc(e.text) + '</p>' : '') + '<dl>' + rows + '</dl>' +
    '<div class="go">' + linkBtn(e.url, ext ? 'Відкрити джерело' : 'Читати документ на сайті', true) + '<button type="button" class="vk-btn" data-act="share">Копіювати посилання</button></div>' +
    (more ? '<h3>Ще про це</h3>' + more : '') +
    (same.length ? '<h3>Інші записи: ' + esc(e.place) + '</h3><ol class="vk-feed">' + same.map(item).join('') + '</ol>' : ''));
  render();
  if (opts.fly && e.lat != null && mapOK) fly([e.lon, e.lat], Math.max(map.getZoom(), 11));
}
function openList(list) {
  stop();
  list.sort(function (a, b) { return a.s - b.s; });
  var places = list.map(function (e) { return e.place; }).filter(function (p, i, a) { return p && a.indexOf(p) === i; });
  S.sel = null; renderSel();
  showCard('<h2>' + esc(places.slice(0, 3).join(', ') || 'Записи') + (places.length > 3 ? ' та інші' : '') + '</h2><p class="where">' + records(list.length) + ' у цій точці</p><ol class="vk-feed">' + list.map(item).join('') + '</ol>');
}
function openUnits(list) {
  stop(); S.sel = null; renderSel();
  showCard('<h2>' + esc(UNIT_SIDES[unitSide(list[0])][0]) + '</h2><p class="where">' + list.length + ' ' + plural(list.length, 'частина', 'частини', 'частин') + ' поруч, ' + dm(S.day) + '</p><ol class="vk-feed">' + list.map(function (f) {
    var p = activePos(f, S.day) || {};
    return '<li><button type="button" class="vk-item" data-force="' + esc(f.id) + '"><span class="vk-mini">' + symbol(f, p.certainty !== 'documented') + '</span><span><small>' + esc(KINDS[f.kind]) + ', ' + esc(p.place || '') + '</small><b>' + esc(f.name) + '</b></span></button></li>';
  }).join('') + '</ol>');
}
function openForce(f) {
  stop();
  S.sel = { force: f };
  var p = activePos(f, S.day), col = UNIT_SIDES[unitSide(f)];
  var hist = f.positions.map(function (x) {
    return '<li><button type="button" class="vk-item" data-go="' + x.s + '" data-keep="1"><span></span><span><small>' + dm(x.s) + (x.e > x.s ? ' – ' + dm(x.e) : '') + (x.certainty === 'documented' ? '' : ', приблизно') + '</small><b>' + esc(x.place || 'без назви місця') + '</b></span></button></li>';
  }).join('');
  var rows = '<div><dt>Сторона</dt><dd>' + col[0] + '</dd></div><div><dt>Що це</dt><dd>' + KINDS[f.kind] + '</dd></div>';
  if (p) {
    rows += '<div><dt>Місце</dt><dd>' + esc(p.place) + (p.certainty === 'documented' ? '' : ' (приблизно)') + '</dd></div>';
    if (p.src) rows += '<div><dt>Джерело</dt><dd>' + esc(p.src) + '</dd></div>';
  }
  showCard('<p class="when">' + symbol(f, false).replace('<svg ', '<svg width="44" height="36" ') + '</p><h2>' + esc(f.name) + '</h2>' + (f.note ? '<p class="body">' + esc(f.note) + '</p>' : '') +
    '<dl>' + rows + '</dl>' + (p ? '<div class="go">' + linkBtn(p.url, 'Читати документ', true) + '</div>' : '') + '<h3>Де й коли відомо про цю частину</h3><ol class="vk-feed">' + hist + '</ol>');
  renderSel(); renderUnits();
}
function openFront() {
  var f = curFront; if (!f || !f.line) return;
  stop(); S.sel = null; renderSel();
  var s = f.snap, rows = '<div><dt>Знімок</dt><dd>' + dm(s.day) + (s.doc ? ', за документами' : ', приблизний') + '</dd></div>';
  if (f.state === 'between') rows += '<div><dt>Наступний</dt><dd>' + dm(f.next.day) + (f.next.label ? ': ' + esc(f.next.label) : '') + '</dd></div>';
  if (s.note) rows += '<div><dt>Звідки лінія</dt><dd>' + esc(s.note) + '</dd></div>';
  showCard('<p class="when">' + long(S.day) + '</p><h2>' + esc(s.label || 'Лінія фронту') + '</h2>' +
    (f.doc ? '' : '<p class="where">Положення на цю дату приблизне.</p>') + '<dl>' + rows + '</dl><div class="go">' + linkBtn(s.url, 'Читати документ', true) + '</div>');
}
function onMapClick(e) {
  var p = e.point, box = [[p.x - 8, p.y - 8], [p.x + 8, p.y + 8]];
  var hits = map.queryRenderedFeatures(box, { layers: ['ev-cl', 'ev-pt'] });
  if (!hits.length) hits = map.queryRenderedFeatures(box, { layers: ['ev-long'] });
  if (hits.length) {
    var cl = hits.filter(function (h) { return h.properties.cluster; })[0];
    if (cl) {
      var src = map.getSource('ev');
      src.getClusterLeaves(cl.properties.cluster_id, 500, 0).then(function (leaves) {
        var list = leaves.map(function (l) { return BYID[l.properties.id]; }).filter(Boolean);
        var one = list.every(function (x) { return Math.abs(x.lat - list[0].lat) < 0.004 && Math.abs(x.lon - list[0].lon) < 0.006; });
        if (one || map.getZoom() >= 12.5) openList(list);
        else src.getClusterExpansionZoom(cl.properties.cluster_id).then(function (z) { map.easeTo({ center: cl.geometry.coordinates, zoom: Math.min(z + 0.3, 13) }); });
      });
      return;
    }
    var seen = {}, list = hits.map(function (h) { return BYID[h.properties.id]; }).filter(function (x) { return x && !seen[x.id] && (seen[x.id] = 1); });
    if (list.length > 1) openList(list); else if (list.length) openEvent(list[0], { keepDay: true });
    return;
  }
  if (map.queryRenderedFeatures(box, { layers: ['fr-case'] }).length) return openFront();
  if (!$('paneCard').hidden) closeCard();
}

/* ═════════ шкала часу ═════════ */
var MONTHS = [];
for (var y = 1941; y <= 1945; y++) for (var m = 0; m < 12; m++) {
  var a = Math.round((Date.UTC(y, m, 1) - T0) / DAY), b = Math.round((Date.UTC(y, m + 1, 1) - T0) / DAY) - 1;
  if (b >= 0 && a <= LAST) MONTHS.push({ y: y, m: m, a: Math.max(0, a), b: Math.min(LAST, b), any: EV.some(function (e) { return !e.long && e.s <= b && e.e >= a; }) });
}
var FRONTSPANS = [];
(function () {
  var start = null;
  for (var t = 0; t <= LAST + 1; t++) {
    var on = t <= LAST && !!frontAt(t).line;
    if (on && start == null) start = t;
    if (!on && start != null) { FRONTSPANS.push([start, t]); start = null; }
  }
})();
var G = {};
function drawChart() {
  var svg = $('vkChart'), W = svg.clientWidth, H = svg.clientHeight;
  if (!W) return;
  var x = function (d) { return d / (LAST + 1) * W; };
  var top = 19, base = H - 21, bh = base - top;
  var counts = MONTHS.map(function (mo) { var n = 0, big = 0; EV.forEach(function (e) { if (!e.long && passes(e) && e.s >= mo.a && e.s <= mo.b) { n++; if (e.weight === 3) big++; } }); mo.n = n; mo.big = big; return n; });
  var max = Math.max.apply(null, counts.concat(1));
  var h = '<defs><pattern id="vkHatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="1.2" height="5" style="fill:var(--ink-3);opacity:.45"/></pattern></defs>';
  h += '<rect id="vkWin" y="' + top + '" height="' + (bh + 8) + '" style="fill:var(--gold-hi);opacity:.24"/>';
  MONTHS.forEach(function (mo) {
    var x0 = x(mo.a), w = x(mo.b + 1) - x0;
    if (!mo.any) h += '<rect x="' + x0.toFixed(1) + '" y="' + top + '" width="' + w.toFixed(1) + '" height="' + bh + '" fill="url(#vkHatch)"/>';
    if (mo.n) {
      var hh = Math.max(3, Math.sqrt(mo.n / max) * (bh - 2));
      h += '<rect x="' + (x0 + 0.6).toFixed(1) + '" y="' + (base - hh).toFixed(1) + '" width="' + Math.max(1, w - 1.2).toFixed(1) + '" height="' + hh.toFixed(1) + '" style="fill:var(--ink-2)"/>';
      if (mo.big) h += '<rect x="' + (x0 + 0.6).toFixed(1) + '" y="' + (base - hh).toFixed(1) + '" width="' + Math.max(1, w - 1.2).toFixed(1) + '" height="' + Math.min(hh, 4) + '" style="fill:var(--gold-hi)"/>';
    }
  });
  h += '<path d="M0 ' + (base + 0.5) + 'H' + W + '" style="stroke:var(--ink);stroke-width:1"/>';
  FRONTSPANS.forEach(function (s) {
    var x0 = x(s[0]), w = Math.max(2, x(s[1]) - x0);
    h += '<rect x="' + x0 + '" y="' + (base + 2) + '" width="' + w + '" height="3" style="fill:var(--blue)"/><rect x="' + x0 + '" y="' + (base + 5) + '" width="' + w + '" height="3" style="fill:var(--red)"/>';
  });
  for (var yr = 1941; yr <= 1945; yr++) {
    var d = Math.max(0, idx(yr + '-01-01'));
    h += '<path d="M' + x(d).toFixed(1) + ' ' + top + 'V' + (H - 4) + '" style="stroke:var(--line);stroke-width:1"/><text class="yr" x="' + (x(d) + 4).toFixed(1) + '" y="' + (H - 1) + '">' + yr + '</text>';
  }
  var last = -20, flags = CHAPS.map(function (c) { var p = Math.max(x(c.from), last + 16); last = p; return p; });
  for (var i = flags.length - 1, lim = W - 14; i >= 0; i--) { flags[i] = Math.min(flags[i], lim); lim = flags[i] - 16; }
  CHAPS.forEach(function (c, i) {
    h += '<g class="vk-flag" data-chap="' + i + '" style="cursor:pointer"><title>' + esc(c.title) + '</title><path d="M' + x(c.from).toFixed(1) + ' ' + top + 'L' + (flags[i] + 6.5).toFixed(1) + ' 14" style="stroke:var(--ink-3);stroke-width:.8"/>' +
      '<rect x="' + flags[i].toFixed(1) + '" y="0" width="13.5" height="14" style="fill:var(--paper);stroke:var(--ink-2);stroke-width:1"/><text x="' + (flags[i] + 6.75).toFixed(1) + '" y="10.5" text-anchor="middle">' + (i + 1) + '</text></g>';
  });
  h += '<g id="vkHead"><path d="M0 ' + (top - 3) + 'V' + (base + 8) + '" style="stroke:var(--red);stroke-width:2"/><rect x="-33" y="' + (base + 8) + '" width="66" height="14" style="fill:var(--ink)"/><text class="dl" y="' + (base + 18.5) + '" text-anchor="middle"></text></g>';
  svg.innerHTML = h;
  G = { x: x, W: W, svg: svg };
  moveHead();
}
function moveHead() {
  if (!G.x) return;
  var head = G.svg.querySelector('#vkHead'), win = G.svg.querySelector('#vkWin'), px = G.x(S.day + 0.5), bx = clamp(px, 33, G.W - 33);
  head.setAttribute('transform', 'translate(' + px.toFixed(1) + ',0)');
  head.querySelector('rect').setAttribute('x', (bx - px - 33).toFixed(1));
  var t = head.querySelector('text'); t.setAttribute('x', (bx - px).toFixed(1)); t.textContent = dm(S.day);
  var r = range();
  var x0 = G.x(Math.max(0, r[0])), x1 = G.x(Math.min(LAST, r[1]) + 1);
  win.setAttribute('x', x0.toFixed(1)); win.setAttribute('width', S.q ? 0 : Math.max(2, x1 - x0).toFixed(1));
}

/* ═════════ загальне оновлення ═════════ */
function renderPlate() {
  var d = dateOf(S.day);
  $('vkDate').innerHTML = '<span class="vk-d">' + d.getUTCDate() + ' ' + MG[d.getUTCMonth()] + '</span> <span class="vk-y">' + d.getUTCFullYear() + '</span>';
  var r = $('vkRange'); r.value = S.day; r.setAttribute('aria-valuetext', long(S.day));
}
function render() { renderPlate(); renderEvents(); renderUnits(); renderFront(); renderSel(); renderFeed(); moveHead(); writeHash(); }
function renderAll() { drawChart(); render(); }

var hashT = 0, lastHash = '';
function writeHash() {
  clearTimeout(hashT);
  hashT = setTimeout(function () {
    var h = '#d=' + iso(S.day) + (S.win != null ? '&r=' + CHAPS[S.win].id : '') + (S.sel && S.sel.ev ? '&e=' + encodeURIComponent(S.sel.ev.id) : '');
    if (h !== location.hash) { lastHash = h; try { history.replaceState(null, '', h); } catch (e) {} }
  }, S.playing ? 500 : 120);
}
function readHash() {
  var p = {};
  location.hash.slice(1).split('&').forEach(function (kv) { var i = kv.indexOf('='); if (i > 0) { try { p[kv.slice(0, i)] = decodeURIComponent(kv.slice(i + 1)); } catch (e) {} } });
  return p;
}
function applyHash(first) {
  var p = readHash();
  var has = /^\d{4}-\d\d-\d\d$/.test(p.d || '');
  if (!has && !p.r && !p.e) return false;
  if (p.r && chapById(p.r) >= 0) { S.win = chapById(p.r); S.day = CHAPS[S.win].date; } else S.win = null;
  if (has) S.day = clamp(idx(p.d), 0, LAST);
  if (p.e && BYID[p.e]) { openEvent(BYID[p.e], { keepDay: has, fly: !first }); if (first) pendingFly = BYID[p.e]; }
  else {
    S.sel = null; setTab(S.tab); render();
    if (S.win != null) { if (first) pendingChap = CHAPS[S.win]; else fly(CHAPS[S.win].center, narrow.matches ? CHAPS[S.win].zoom - 0.7 : CHAPS[S.win].zoom); }
  }
  return true;
}
var pendingFly = null, pendingChap = null;

function setDay(d, o) {
  o = o || {};
  S.day = clamp(Math.round(d), 0, LAST);
  if (!o.keepWin) S.win = null;
  S.limit = 80;
  render();
}
function goChapter(i) {
  if (i < 0 || i >= CHAPS.length) return;
  stop();
  var c = CHAPS[i];
  S.win = i; S.day = c.date; S.sel = null; S.limit = 80;
  if (S.q) { S.q = ''; $('vkQ').value = ''; }
  setTab('feed');
  if (narrow.matches) sheet('peek');
  render();
  $('paneFeed').scrollTop = 0;
  fly(c.center, narrow.matches ? c.zoom - 0.7 : c.zoom);
}

/* ───────── відтворення ───────── */
var raf = 0, acc = 0, prevT = 0, holdUntil = 0, toastT = 0;
function play() {
  if (S.playing) return stop();
  if (S.day >= LAST) S.day = 0;
  if (S.win != null) S.day = CHAPS[S.win].from;
  S.win = null; S.sel = null; S.playing = true; acc = 0; prevT = 0; holdUntil = 0;
  if (!$('paneCard').hidden) setTab('feed');
  $('vkPlay').setAttribute('aria-pressed', 'true'); $('vkPlay').setAttribute('aria-label', 'Зупинити');
  render(); announce(S.day - 1, S.day);
  raf = requestAnimationFrame(tick);
}
function stop() {
  if (!S.playing) return;
  S.playing = false; cancelAnimationFrame(raf);
  $('vkPlay').setAttribute('aria-pressed', 'false'); $('vkPlay').setAttribute('aria-label', 'Відтворити');
  $('vkToast').hidden = true; renderFeed(true); writeHash();
}
function tick(now) {
  if (!S.playing) return;
  var dt = prevT ? Math.min(0.1, (now - prevT) / 1000) : 0; prevT = now;
  if (now >= holdUntil) {
    var n = neighbour(1);
    var empty = !curFront.line && (!n || n.s - S.day > 20);
    acc += dt * SPEEDS[S.speed] * (empty ? 5 : 1);
    if (acc >= 1) {
      var old = S.day, step = Math.floor(acc); acc -= step;
      if (empty && n) step = Math.min(step, Math.max(1, n.s - old - 3));
      S.day = Math.min(LAST, old + step);
      render();
      if (announce(old, S.day)) holdUntil = now + 1500;
    }
  }
  if (S.day >= LAST) return stop();
  raf = requestAnimationFrame(tick);
}
function announce(a, b) {
  var list = EV.filter(function (e) { return !e.long && passes(e) && e.s > a && e.s <= b; }).sort(function (x, y) { return y.weight - x.weight; });
  if (!list.length) return false;
  if (mapOK && !reduced.matches) list.slice(0, 10).forEach(function (e) {
    if (e.lat == null) return;
    var d = document.createElement('div'); d.className = 'vk-ripple' + (e.weight === 3 ? ' w3' : ''); d.innerHTML = '<i></i><i></i>';
    d.style.setProperty('--c', e.weight === 3 ? '#c59a2c' : (TYPES[e.type] || TYPES.life)[1]);
    var mk = new maplibregl.Marker({ element: d }).setLngLat([e.lon, e.lat]).addTo(map);
    setTimeout(function () { mk.remove(); }, 2000);
  });
  var top = list[0];
  if (top.weight >= 2) {
    var t = $('vkToast');
    t.innerHTML = '<small>' + esc(when(top)) + ', ' + esc(top.place) + '</small>' + esc(top.title); t.hidden = false;
    clearTimeout(toastT); toastT = setTimeout(function () { t.hidden = true; }, 3200);
  }
  return top.weight === 3;
}

/* ───────── панель, вкладки, шухляда ───────── */
function setTab(t) {
  S.tab = t;
  [['feed', 'Feed'], ['chap', 'Chap'], ['key', 'Key']].forEach(function (x) {
    var on = x[0] === t, b = $('tab' + x[1]);
    b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
    $('pane' + x[1]).hidden = !on;
  });
  $('paneCard').hidden = true;
}
function sheet(state) {
  var p = $('vkPanel');
  p.classList.toggle('half', state === 'half'); p.classList.toggle('open', state === 'open');
  var g = $('vkGrip'); g.setAttribute('aria-expanded', state !== 'peek'); g.querySelector('span').textContent = state === 'open' ? 'Згорнути стрічку' : 'Розгорнути стрічку';
  if (state === 'peek') [].forEach.call(p.querySelectorAll('.vk-pane'), function (x) { x.scrollTop = 0; });
}
function sheetState() { var p = $('vkPanel'); return p.classList.contains('open') ? 'open' : p.classList.contains('half') ? 'half' : 'peek'; }

function initUI() {
  $('vkPlay').addEventListener('click', play);
  $('vkSpeed').addEventListener('click', function () { S.speed = (S.speed + 1) % SPEEDS.length; this.textContent = SPEEDS[S.speed] + ' ' + plural(SPEEDS[S.speed], 'день', 'дні', 'днів') + '/с'; });
  $('vkRange').max = LAST;
  $('vkRange').addEventListener('input', function () { stop(); if (!$('paneCard').hidden) { S.sel = null; setTab(S.tab); } S.sel = null; setDay(+this.value); tipAt(null); });
  var tipEl = $('vkTip'), scale = $('vkScale');
  function tipAt(e) {
    if (!e) { tipEl.hidden = true; return; }
    var r = scale.getBoundingClientRect(), d = clamp(Math.floor((e.clientX - r.left) / r.width * (LAST + 1)), 0, LAST);
    var mo = MONTHS.filter(function (m) { return d >= m.a && d <= m.b; })[0];
    tipEl.textContent = MN[mo.m] + ' ' + mo.y + ': ' + (mo.n ? records(mo.n) : (mo.any ? 'приховано фільтром' : 'записів нема'));
    tipEl.style.left = clamp(e.clientX - r.left, 70, r.width - 70) + 'px'; tipEl.hidden = false;
  }
  $('vkRange').addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') tipAt(e); });
  $('vkRange').addEventListener('pointerleave', function () { tipAt(null); });
  $('vkChart').addEventListener('click', function (e) { var g = e.target.closest('.vk-flag'); if (g) goChapter(+g.dataset.chap); });
  $('vkPrev').addEventListener('click', function () { var e = neighbour(-1); if (e) { stop(); openEvent(e, { fly: false }); ensureVisible(e); } });
  $('vkNext').addEventListener('click', function () { var e = neighbour(1); if (e) { stop(); openEvent(e, { fly: false }); ensureVisible(e); } });

  $('vkZin').addEventListener('click', function () { if (map) map.zoomIn(); });
  $('vkZout').addEventListener('click', function () { if (map) map.zoomOut(); });
  $('vkHome').addEventListener('click', function () { fit(true); });
  $('vkSat').addEventListener('click', function () { S.sat = !S.sat; this.setAttribute('aria-pressed', S.sat); restyle(); });
  var app = $('vkApp'), full = $('vkFull');
  function fakeFull(on) { app.classList.toggle('vk-full', on); document.documentElement.classList.toggle('vk-lock', on); full.setAttribute('aria-pressed', on); }
  full.addEventListener('click', function () {
    if (document.fullscreenElement) document.exitFullscreen();
    else if (app.classList.contains('vk-full')) fakeFull(false);
    else if (app.requestFullscreen) app.requestFullscreen().catch(function () { fakeFull(true); });
    else fakeFull(true);
  });
  document.addEventListener('fullscreenchange', function () { full.setAttribute('aria-pressed', !!document.fullscreenElement); });

  var tabs = ['feed', 'chap', 'key'];
  [].forEach.call(document.querySelectorAll('.vk-tabs button'), function (b, i) {
    b.addEventListener('click', function () { S.sel = null; setTab(tabs[i]); renderSel(); renderUnits(); if (narrow.matches && sheetState() === 'peek') sheet('half'); });
    b.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
      e.preventDefault(); e.stopPropagation(); var j = (i + d + 3) % 3; setTab(tabs[j]); document.querySelectorAll('.vk-tabs button')[j].focus();
    });
  });
  var qT = 0;
  $('vkQ').addEventListener('input', function () {
    var v = this.value; clearTimeout(qT);
    qT = setTimeout(function () { stop(); S.q = norm(v).trim(); S.limit = 80; nowKey = ''; render(); }, 160);
  });
  $('vkQ').addEventListener('focus', function () { if (narrow.matches) sheet('open'); });

  $('vkPanel').addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b || b.disabled) return;
    if (b.classList.contains('vk-chap')) return goChapter(chapById(b.dataset.id));
    if (b.dataset.chap != null) return goChapter(+b.dataset.chap);
    if (b.dataset.id) return openEvent(BYID[b.dataset.id], { fly: true });
    if (b.dataset.force) return openForce(FORCES.filter(function (f) { return f.id === b.dataset.force; })[0]);
    if (b.dataset.go != null) {
      if (b.dataset.keep) { var f = S.sel && S.sel.force; stop(); setDay(+b.dataset.go); if (f) { openForce(f); var p = activePos(f, S.day); if (p) fly([p.lon, p.lat], Math.max(map ? map.getZoom() : 10, 10)); } return; }
      return setDay(+b.dataset.go);
    }
    var a = b.dataset.act;
    if (a === 'close') closeCard();
    else if (a === 'unwin') { S.win = null; nowKey = ''; render(); }
    else if (a === 'moreitems') { S.limit += 80; renderFeed(true); }
    else if (a === 'more') { var open = $('vkNow').classList.toggle('open'); b.textContent = open ? 'Згорнути' : 'Читати все'; b.setAttribute('aria-expanded', open); }
    else if (a === 'share') {
      var url = location.origin + location.pathname + '#d=' + iso(S.day) + (S.sel && S.sel.ev ? '&e=' + encodeURIComponent(S.sel.ev.id) : '');
      var done = function () { b.textContent = 'Посилання скопійовано'; };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { window.prompt('Посилання на запис', url); });
      else window.prompt('Посилання на запис', url);
    }
  });

  var g = $('vkGrip'), y0 = null, moved = false;
  g.addEventListener('pointerdown', function (e) { y0 = e.clientY; moved = false; g.setPointerCapture(e.pointerId); });
  g.addEventListener('pointerup', function (e) {
    if (y0 == null) return;
    var dy = e.clientY - y0, s = sheetState(), order = ['peek', 'half', 'open'], i = order.indexOf(s); y0 = null;
    if (Math.abs(dy) > 30) { moved = true; sheet(order[clamp(i + (dy < 0 ? 1 : -1) * (Math.abs(dy) > 260 ? 2 : 1), 0, 2)]); }
  });
  g.addEventListener('click', function () { if (moved) { moved = false; return; } var s = sheetState(); sheet(s === 'peek' ? 'half' : s === 'half' ? 'open' : 'peek'); });

  document.addEventListener('keydown', function (e) {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target;
    if (e.key === 'Escape') {
      if (app.classList.contains('vk-full')) return fakeFull(false);
      if (!$('paneCard').hidden) return closeCard();
      if (narrow.matches && sheetState() !== 'peek') return sheet('peek');
      return;
    }
    if (t.closest && t.closest('input,textarea,select,.header,.footer,.maplibregl-canvas-container,.dxc,[role="tab"]')) return;
    if (t.classList && t.classList.contains('maplibregl-canvas')) return;
    var r = app.getBoundingClientRect(); if (r.bottom < 200) return;
    var d = e.key === 'ArrowRight' ? (e.shiftKey ? 30 : 1) : e.key === 'ArrowLeft' ? (e.shiftKey ? -30 : -1) : 0;
    if (d) { e.preventDefault(); stop(); setDay(S.day + d); }
    else if (e.key === ' ' && !(t.closest && t.closest('button,a,summary'))) { e.preventDefault(); play(); }
  });

  buildKey();
  var mo = new MutationObserver(restyle);
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  window.addEventListener('hashchange', function () { if (location.hash !== lastHash && /^#[der]=/.test(location.hash)) applyHash(false); });
  var rz = 0;
  if (window.ResizeObserver) new ResizeObserver(function () { clearTimeout(rz); rz = setTimeout(drawChart, 60); }).observe(scale);
  else window.addEventListener('resize', drawChart);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawChart);
}
function ensureVisible(e) {
  if (!mapOK || e.lat == null) return;
  if (!map.getBounds().contains([e.lon, e.lat])) map.easeTo({ center: [e.lon, e.lat], duration: reduced.matches ? 0 : 700 });
}

function buildKey() {
  var check = function (group, key, label, mark, n) {
    return '<label><input type="checkbox" checked data-g="' + group + '" data-k="' + key + '">' + mark + '<span>' + label + (n != null ? ' <small>' + n + '</small>' : '') + '</span></label>';
  };
  var count = function (k, v) { return EV.filter(function (e) { return e[k] === v; }).length; };
  $('vkTypes').innerHTML = Object.keys(TYPES).map(function (t) { return check('offT', t, TYPES[t][0], '<img src="' + ICONS[t] + '" alt="">', count('type', t)); }).join('');
  $('vkSides').innerHTML = Object.keys(SIDES).filter(function (s) { return count('side', s); }).map(function (s) { return check('offS', s, SIDES[s], '', count('side', s)); }).join('');
  var sample = { german: 'army', soviet: 'army', partisan: 'partisan', upa: 'upa', police: 'police', polish: 'partisan', hungarian: 'army', other: 'army' };
  var have = {}; FORCES.forEach(function (f) { have[unitSide(f)] = 1; });
  var h = check('front', 'front', 'Лінія фронту', '<span class="sym"><i class="vk-l-solid"></i></span>');
  h += Object.keys(UNIT_SIDES).filter(function (s) { return have[s]; }).map(function (s) {
    return check('offF', s, UNIT_SIDES[s][0], '<span class="sym">' + symbol({ side: s, kind: sample[s], name: s === 'police' ? 'місцева поліція' : '' }, false).replace('#555048', UNIT_SIDES[s][1]) + '</span>');
  }).join('');
  var kinds = {}; FORCES.forEach(function (f) { kinds[f.kind] = 1; });
  var extra = ['hq', 'garrison', 'airfield'].filter(function (k) { return kinds[k]; });
  $('vkForces').innerHTML = h + extra.map(function (k) { return '<label style="cursor:default"><span style="width:15px"></span><span class="sym">' + symbol({ side: 'other', kind: k, name: '' }, false) + '</span><span>' + KINDS[k] + '</span></label>'; }).join('');
  $('paneKey').addEventListener('change', function (e) {
    var i = e.target, g = i.dataset.g; if (!g) return;
    if (g === 'front') S.front = i.checked; else S[g][i.dataset.k] = !i.checked;
    feedKey = ''; renderAll();
  });
  var months = MONTHS.filter(function (m) { return m.any; }).length;
  $('vkTotals').textContent = EV.length ? 'Зараз тут ' + records(EV.length) + ', ' + FRONT.filter(function (s) { return s.line; }).length + ' ' + plural(FRONT.filter(function (s) { return s.line; }).length, 'положення', 'положення', 'положень') + ' фронту й ' + FORCES.length + ' ' + plural(FORCES.length, 'частина чи пост', 'частини й пости', 'частин і постів') + '. Записи є за ' + months + ' з ' + MONTHS.length + ' місяців.' : 'Дані ще не завантажені.';
}

/* ═════════ старт ═════════ */
initUI();
var start = idx('1944-02-24');
S.day = start;
var fromHash = applyHash(true);
initMap();
if (map) map.once('style.load', function () {
  if (pendingFly && pendingFly.lat != null) map.jumpTo({ center: [pendingFly.lon, pendingFly.lat], zoom: 11 });
  else if (pendingChap) map.jumpTo({ center: pendingChap.center, zoom: narrow.matches ? pendingChap.zoom - 0.7 : pendingChap.zoom, padding: { top: 0, right: 0, bottom: 0, left: narrow.matches ? 0 : 200 } });
});
if (!fromHash) render();
drawChart();
})();
