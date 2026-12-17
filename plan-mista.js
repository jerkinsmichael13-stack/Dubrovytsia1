/* План міста Дубровиці 1930-х років — інтерактивна мапа.
   Дані: plan-mista-data.js (window.PLAN_MISTA), згенеровано скриптами tools/plan-mista. */
(function () {
'use strict';
var D = window.PLAN_MISTA;
if (!D || !window.L) return;

function $(id) { return document.getElementById(id); }
function esc(s) { var d = document.createElement('div'); d.textContent = s == null ? '' : String(s); return d.innerHTML; }

var PERIODS = { pre1919: 'до 1919', pl: 'польський період', ussr: 'радянський період', now: 'сучасна назва' };
var state = { period: 'pl' };
try { var sp = localStorage.getItem('pm-period'); if (sp && PERIODS[sp]) state.period = sp; } catch (e) {}

/* ── мапа й шари-панелі ── */
var fb = D.bounds;
var map = L.map('pm-map', {
    zoomControl: false, attributionControl: true, minZoom: 13, maxZoom: 19, zoomSnap: 0.25, zoomDelta: 0.5,
    maxBounds: L.latLngBounds([fb[0][0] - 0.02, fb[0][1] - 0.03], [fb[1][0] + 0.02, fb[1][1] + 0.03]),
    maxBoundsViscosity: 0.8, preferCanvas: false, wheelPxPerZoomLevel: 90
});
map.attributionControl.setPrefix(false);
L.control.zoom({ position: 'topright', zoomInTitle: 'Наблизити', zoomOutTitle: 'Віддалити' }).addTo(map);

var PANES = [['sheet', 300], ['ground', 310], ['roads', 330], ['rail', 340], ['memory', 345], ['bshadow', 350], ['bld', 360], ['decor', 370],
    ['photo', 380], ['osm', 385], ['mpts', 400], ['hit', 420], ['neat', 430], ['labels', 450]];
var R = {};
PANES.forEach(function (p) {
    var el = map.createPane(p[0]); el.style.zIndex = p[1];
    if (p[0] !== 'photo' && p[0] !== 'osm' && p[0] !== 'labels' && p[0] !== 'mpts') R[p[0]] = L.svg({ pane: p[0], padding: 0.6 });
});
map.getPane('labels').style.pointerEvents = 'none';
map.getPane('sheet').style.pointerEvents = 'none';
map.getPane('neat').style.pointerEvents = 'none';

/* ── візерунки (SVG defs у документі; url(#id) працює в усіх шарах) ── */
var defs = document.querySelector('#pmDefs defs');
var furrowDone = {};
function furrowPattern(b) {
    var a = Math.round(b / 5) * 5 % 180, id = 'pmF' + a;
    if (!furrowDone[id]) {
        furrowDone[id] = 1;
        defs.insertAdjacentHTML('beforeend',
            '<pattern id="' + id + '" patternUnits="userSpaceOnUse" width="40" height="5" patternTransform="rotate(' + (a - 90) + ')">' +
            '<rect width="40" height="5" fill="#ead8a9"/><path d="M0 2.5H40" stroke="#bc9f5e" stroke-width=".75" opacity=".85"/>' +
            '<path d="M7 .4H21M26 4.6H35" stroke="#d9c38c" stroke-width=".5" opacity=".7"/></pattern>');
    }
    return 'url(#' + id + ')';
}

/* ── аркуш: пергамент — фон контейнера (CSS, без швів); поза аркушем — темна маска; рамка ── */
L.geoJSON(D.outside, { pane: 'neat', renderer: R.neat, interactive: false, style: { stroke: false, fillColor: '#231b12', fillOpacity: 1 } }).addTo(map);
var neat = L.layerGroup([
    L.geoJSON(D.frame, { pane: 'neat', renderer: R.neat, interactive: false, style: { color: '#3a2c1c', weight: 3.2, fill: false } }),
    L.geoJSON(D.frame_inner, { pane: 'neat', renderer: R.neat, interactive: false, style: { color: '#4a3a28', weight: 0.9, fill: false } })
]).addTo(map);

function gj(data, opt) { return L.geoJSON(data, opt); }

/* ── шари ── */
var LAY = {};
LAY.fields = gj(D.fields, { pane: 'ground', renderer: R.ground, interactive: false,
    style: function (f) { return { fillColor: furrowPattern(f.properties.furrow), fillOpacity: 1, color: '#b49a62', weight: 0.6, opacity: 0.8 }; } });
LAY.meadows = gj(D.meadows, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: 'url(#pmMeadow)', fillOpacity: 0.95, stroke: false } });
var ownPlots = gj(D.plots, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: '#efe6d3', fillOpacity: 0.9, color: '#8a7656', weight: 0.8, opacity: 0.85 } });
var masses = gj(D.masses, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: '#e9ddc4', fillOpacity: 0.55, color: '#9b8460', weight: 0.8, dashArray: '4 3', opacity: 0.8 } });
var parcels = gj(D.parcels, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { color: '#8f7b58', weight: 0.7, opacity: 0.6 } });
var gardens = gj(D.gardens, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: 'url(#pmOrchard)', fillOpacity: 1, color: '#8c9a62', weight: 0.5, opacity: 0.6 } });
LAY.plots = L.layerGroup([ownPlots, masses, gardens, parcels]);
var rel = gj(D.religious, { pane: 'ground', renderer: R.ground,
    style: function (f) {
        var k = f.properties.kind;
        if (k === 'jewish_cemetery') return { fillColor: 'url(#pmMatzevot)', fillOpacity: 1, color: '#5d5141', weight: 1, dashArray: '3 2' };
        if (k === 'christian_cemetery') return { fillColor: 'url(#pmCrosses)', fillOpacity: 1, color: '#4f3d29', weight: 1.1, dashArray: '3 2' };
        return { fillColor: 'url(#pmChurchGround)', fillOpacity: 1, color: '#8e5a48', weight: 0.9 };
    },
    onEachFeature: function (f, l) { l.on('click', function () { openCard('Місце', '<h2>' + esc(f.properties.name) + '</h2>' + (f.properties.note ? '<p>' + esc(f.properties.note[0].toUpperCase() + f.properties.note.slice(1)) + '.</p>' : '') + '<p>Контур — з плану власника сайту, накресленого за аерофотознімком.</p>'); }); }
});
var water = gj(D.water, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: '#a9c1cc', fillOpacity: 1, color: '#55798d', weight: 1 } });
var ripples = gj(D.ripples, { pane: 'ground', renderer: R.ground, interactive: false,
    style: function (f) { return { color: '#6c91a4', weight: 0.6, opacity: [0.75, 0.5, 0.3][f.properties.k] || 0.3, fill: false }; } });
var bridges = gj(D.bridges, { pane: 'rail', renderer: R.rail, interactive: false,
    style: { fillColor: '#d8bf73', fillOpacity: 1, color: '#4a3a28', weight: 1 } });
LAY.water = L.layerGroup([water, ripples, bridges]);
var mound = gj(D.mound, { pane: 'ground', renderer: R.ground, interactive: false,
    style: function (f) { return f.geometry.type === 'Polygon' ? { fillColor: 'url(#pmHill)', fillOpacity: 1, color: '#5d4529', weight: 1.4 } : { color: '#7a5f3c', weight: 0.8, opacity: 0.75 - f.properties.ring * 0.18, fill: false, dashArray: '2 2.5' }; } });
LAY.water.addLayer(mound);
LAY.trees = gj(D.deco, { pane: 'decor', renderer: R.decor, interactive: false,
    style: function (f) { return { stroke: false, fillColor: f.properties.c, fillOpacity: 1 }; } });

/* вулиці: одне об'єднане тіло — обвідка з обох боків і чисті перехрестя; польові дороги — тонші, під вулицями */
var roads = L.layerGroup([
    L.geoJSON(D.fieldpaths, { pane: 'roads', renderer: R.roads, interactive: false, style: { color: '#a8936c', weight: 0.9, fillColor: '#f2e8cf', fillOpacity: 1, lineJoin: 'round' } }),
    L.geoJSON(D.streets, { pane: 'roads', renderer: R.roads, interactive: false, style: { color: '#4f3d29', weight: 1.7, fillColor: '#fffaf0', fillOpacity: 1, lineJoin: 'round' } }),
    L.geoJSON(D.market, { pane: 'roads', renderer: R.roads, interactive: false, style: { color: '#4f3d29', weight: 1.2, fillColor: 'url(#pmCobble)', fillOpacity: 1 } })
]).addTo(map);

/* залізниці: класичний чорно-білий пунктир */
LAY.rail = L.layerGroup([
    gj(D.rail_main, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#1f1912', weight: 4.4, lineCap: 'butt' } }),
    gj(D.rail_main, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#fbf6ea', weight: 2.4, dashArray: '9 9', lineCap: 'butt' } }),
    gj(D.rail_narrow, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#1f1912', weight: 2.8, lineCap: 'butt' } }),
    gj(D.rail_narrow, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#fbf6ea', weight: 1.3, dashArray: '5 5', lineCap: 'butt' } })
]);

/* будинки з м'якою тінню */
var ORIGIN = {
    'план власника': 'як на плані власника сайту',
    'план власника (велика будівля)': 'обведений на плані (велика будівля)',
    'план власника (особлива будівля)': 'як на плані власника сайту',
    'за аерофото (шаблон)': 'додано за аерофото (ряд будинків уздовж вулиці)',
    'за аерофото': 'додано за аерофото (дах, видимий на знімку)'
};
var markPhoto = false;
function bStyle(f) {
    var p = f.properties, sp = !!p.special && /(Костел|церква|Церква|синагога)/.test(p.special);
    var photo = p.origin.indexOf('за аерофото') === 0;
    if (sp) return { fillColor: '#7a2622', fillOpacity: 1, color: '#c9a227', weight: 1.3 };
    if (p.special) return { fillColor: '#9e3d2c', fillOpacity: 1, color: '#c9a227', weight: 1.1 };
    return { fillColor: '#c17a5e', fillOpacity: 1, color: markPhoto && photo ? '#e6c35c' : '#3d2418', weight: markPhoto && photo ? 1.6 : 0.6, dashArray: markPhoto && photo ? '3 2' : null };
}
var bShadow = gj(D.buildings, { pane: 'bshadow', renderer: R.bshadow, interactive: false, style: { stroke: false, fillColor: '#3b2614', fillOpacity: 0.38 } });
var bLayer = gj(D.buildings, { pane: 'bld', renderer: R.bld, style: bStyle, onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); showBuilding(f.properties); }); } });
var stalls = gj(D.halls, { pane: 'bld', renderer: R.bld, style: { fillColor: '#e2c27a', fillOpacity: 1, color: '#5a4020', weight: 1, dashArray: '3 2' },
    onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); openCard('Ринок', '<h2>Торгові ряди</h2><p>Два довгі ряди видно на аерофотознімку посеред площі. План з пам\'яті (Sefer Dombrovitsa) теж показує на ринку ряди крамниць. Розміри приблизні; ряди позначено окремо від будинків, обведених на плані.</p>'); }); } });
LAY.buildings = L.layerGroup([bShadow, bLayer, stalls]);

/* план з пам'яті й межа гетто */
var MKIND = { 'ринок': ['#ecd79c', 0.55], 'крамниця': ['#7a5230', 0.85], 'сквер': ['#a3b783', 0.32], 'сад': ['#8fa96a', 0.16], 'будівля': ['#7d8cbd', 0.4] };
LAY.memory = L.layerGroup([
    gj(D.memory_polys, { pane: 'memory', renderer: R.memory,
        style: function (f) { var k = MKIND[f.properties.kind] || ['#999', 0.4]; return { fillColor: k[0], fillOpacity: k[1], color: '#34406b', weight: 1.1, dashArray: '4 3' }; },
        onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); showMemory(f.properties); }); } })
]);
(D.memory_pts.features || []).forEach(function (f) {
    var p = f.properties, c = f.geometry.coordinates;
    var short = p.name.replace(/ \(.*$/, '').replace('Будівля ', '').replace(' (легенда до номерів не надана)', '');
    var m = L.marker([c[1], c[0]], { pane: 'mpts', icon: L.divIcon({ className: 'pm-mp', html: '<i></i><b>' + esc(short) + '</b>', iconSize: [0, 0] }), keyboard: false });
    m.on('click', function () { showMemory(p); });
    LAY.memory.addLayer(m);
});
LAY.ghetto = gj(D.ghetto, { pane: 'memory', renderer: R.memory, style: { color: '#8b1e1e', weight: 2.6, dashArray: '9 4 2 4', opacity: 0.9 },
    onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); showMemory(f.properties); }); } });

/* аерофото й сучасна мапа */
var photo = L.tileLayer('plan-mista/foto/{z}/{x}/{y}.webp', { pane: 'photo', minZoom: 13, maxNativeZoom: 17, maxZoom: 19, opacity: 0.7,
    bounds: L.latLngBounds(fb), attribution: 'Аерофото: кадр GX140-A SK 111' });
var osm = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { pane: 'osm', maxZoom: 19, opacity: 0.55,
    attribution: '© учасники <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap</a> (ODbL)' });

/* ── вулиці: невидимий шар для наведення й клацання, підписи ── */
function nameIn(p, per) { return (p[per] || '').trim(); }
var hit = gj(D.street_lines, { pane: 'hit', renderer: R.hit, style: { color: '#000', opacity: 0, weight: 16 },
    onEachFeature: function (f, l) {
        l.bindTooltip(function () { var n = nameIn(f.properties, state.period); return n ? esc(n) : '<i>назва невідома</i>'; }, { sticky: true, className: 'pm-tip', direction: 'top', offset: [0, -8] });
        l.on('click', function (e) { L.DomEvent.stop(e); showStreet(f.properties); });
    } }).addTo(map);
var STREET = {};
(D.street_lines.features || []).forEach(function (f) { STREET[f.properties.id] = f.properties; });

var labels = L.layerGroup().addTo(map), lmLayer = L.layerGroup().addTo(map);
function rot(b) { var a = b - 90; while (a > 90) a -= 180; while (a <= -90) a += 180; return a; }
function cleanName(n) { return n.replace(/^вул\.\s*/, '').replace(/\s*\(.*\)$/, ''); }
/* підписи вулиць: для кожної назви — кандидат, що повністю вміщається у видиму частину й найближчий до центру */
function placeLabels() {
    labels.clearLayers();
    var z = map.getZoom(); if (z < 15.5) return;
    var size = map.getSize(), fs = parseFloat(getComputedStyle(mapEl).getPropertyValue('--pm-fs')) || 12;
    var panel = $('pmPanel'), padL = 16;
    if (panel && window.innerWidth > 860) padL = panel.getBoundingClientRect().right - mapEl.getBoundingClientRect().left + 12;
    var groups = {};
    (D.street_lines.features || []).forEach(function (f) {
        var n = nameIn(f.properties, state.period); if (!n) return; n = cleanName(n);
        (groups[n] = groups[n] || []).push.apply(groups[n], f.properties.anchors || []);
    });
    var placed = [];
    Object.keys(groups).forEach(function (n) {
        var half = n.length * fs * 0.47 + 10, cands = [];
        groups[n].forEach(function (a) {
            var p = map.latLngToContainerPoint([a[0], a[1]]);
            if (p.x - half < padL || p.x + half > size.x - 16 || p.y - half < 16 || p.y + half > size.y - 16) return;
            cands.push({ a: a, p: p, d: p.distanceTo(L.point(size.x / 2, size.y / 2)) });
        });
        cands.sort(function (x, y) { return x.d - y.d; });
        var mine = [];
        cands.forEach(function (c) {
            if (mine.length >= 3) return;
            if (mine.some(function (m) { return m.p.distanceTo(c.p) < Math.max(520, half * 3); })) return;
            if (placed.some(function (m) { return m.distanceTo(c.p) < half * 0.9; })) return;
            mine.push(c); placed.push(c.p);
        });
        mine.forEach(function (c) {
            var html = '<span style="transform:rotate(' + rot(c.a[2]).toFixed(1) + 'deg) translate(-50%,-50%)">' + esc(n) + '</span>';
            labels.addLayer(L.marker([c.a[0], c.a[1]], { pane: 'labels', interactive: false, keyboard: false, icon: L.divIcon({ className: 'pm-sl', html: html, iconSize: [0, 0] }) }));
        });
    });
}
function buildLabels() {
    lmLayer.clearLayers();
    var lmSeen = {};
    (D.landmarks || []).forEach(function (m) {
        if (m.k !== 'river' && lmSeen[m.t]) return; lmSeen[m.t] = 1;
        lmLayer.addLayer(L.marker([m.lat, m.lng], { pane: 'labels', interactive: false, keyboard: false,
            icon: L.divIcon({ className: 'pm-lm' + (m.k === 'river' ? ' is-river' : m.k === 'mound' ? ' is-mound' : m.k === 'square' ? ' is-square' : m.k === 'cem' ? ' is-cem' : m.k === 'bld' ? ' is-bld' : ''), html: '<span>' + esc(m.t) + '</span>', iconSize: [0, 0] }) }));
    });
    placeLabels();
}
map.on('moveend', placeLabels);
function countNamed(per) { var s = {}; (D.street_lines.features || []).forEach(function (f) { var n = nameIn(f.properties, per); if (n) s[n] = 1; }); return Object.keys(s).length; }

/* розмір шрифту підписів і видимість залежно від масштабу */
var mapEl = $('pm-map');
function onZoom() {
    var z = map.getZoom();
    var fs = z < 15 ? 10 : Math.round(11 + (z - 15) * 2.5);
    mapEl.style.setProperty('--pm-fs', fs + 'px');
    mapEl.classList.toggle('z-lo', z < 15.5);
    mapEl.classList.toggle('z-mid', z < 16.25);
    updateScale();
}
map.on('zoomend', onZoom);
map.on('moveend', updateScale);

/* ── картуш: масштабна лінійка ── */
function updateScale() {
    var el = $('pmScale'); if (!el) return;
    var c = map.getCenter(), z = map.getZoom();
    var mpp = 40075016.686 * Math.cos(c.lat * Math.PI / 180) / (256 * Math.pow(2, z));
    var maxPx = window.innerWidth < 860 ? 90 : 150, nice = [20, 25, 50, 100, 200, 250, 500, 1000, 2000], len = nice[0];
    nice.forEach(function (n) { if (n / mpp <= maxPx) len = n; });
    var w = len / mpp, seg = 4, h = 6, s = '';
    for (var i = 0; i < seg; i++) s += '<rect x="' + (i * w / seg).toFixed(1) + '" y="0" width="' + (w / seg).toFixed(1) + '" height="' + h + '" fill="' + (i % 2 ? '#f6eedb' : '#3a2c1c') + '" stroke="#3a2c1c" stroke-width=".8"/>';
    var lab = len >= 1000 ? (len / 1000) + ' км' : len + ' м';
    el.innerHTML = '<p class="pm-scale-l">0 — ' + lab + '</p><svg width="' + (w + 2).toFixed(0) + '" height="' + (h + 2) + '" viewBox="-1 -1 ' + (w + 2).toFixed(1) + ' ' + (h + 2) + '">' + s + '</svg>';
}

/* ── картка ── */
var card = $('pmCard');
function openCard(kind, html) { $('pmCardK').textContent = kind; $('pmCardB').innerHTML = html; card.classList.add('is-open'); card.setAttribute('aria-hidden', 'false'); }
function closeCard() { card.classList.remove('is-open'); card.setAttribute('aria-hidden', 'true'); }
$('pmCardX').addEventListener('click', closeCard);
map.on('click', closeCard);
document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeCard(); });

function namesDl(p) {
    var rows = '';
    ['pre1919', 'pl', 'ussr', 'now'].forEach(function (k) {
        var n = nameIn(p, k);
        rows += '<dt>' + PERIODS[k][0].toUpperCase() + PERIODS[k].slice(1) + '</dt><dd' + (n ? '' : ' class="is-unk"') + '>' + (n ? esc(n) : 'назва невідома') + '</dd>';
    });
    if (p.jewish) rows += '<dt>План з пам\'яті</dt><dd>' + esc(p.jewish) + '</dd>';
    return '<dl>' + rows + '</dl>';
}
function showStreet(p) {
    var n = nameIn(p, state.period) || nameIn(p, 'now') || 'Вулиця';
    var notes = [];
    if (p.old_note) notes.push(p.old_note[0].toUpperCase() + p.old_note.slice(1) + '.');
    if (p.jewish_note) notes.push('План з пам\'яті: ' + p.jewish_note + '.');
    openCard('Вулиця', '<h2>' + esc(n) + '</h2>' + namesDl(p) + notes.map(function (t) { return '<p>' + esc(t) + '</p>'; }).join('') +
        '<p>Назви за періодами заповнено лише там, де їх відомо. Сучасну назву визначено за збігом з OpenStreetMap.</p>');
}
function showBuilding(p) {
    var st = p.street && STREET[p.street];
    var h = '<h2>' + esc(p.special ? p.special : 'Будинок') + '</h2><dl>' +
        '<dt>Розмір</dt><dd>' + String(p.length_m).replace('.', ',') + ' × ' + String(p.width_m).replace('.', ',') + ' м</dd>' +
        '<dt>Площа</dt><dd>' + Math.round(p.area_m2) + ' м²</dd>' +
        '<dt>Походження</dt><dd>' + esc(ORIGIN[p.origin] || p.origin) + '</dd>';
    if (p.origin.indexOf('за аерофото') === 0 && p.confidence) {
        var m = /([\d.]+)\s*$/.exec(p.confidence || ''), v = m ? m[1].replace('.', ',') : '';
        h += '<dt>Перевірка</dt><dd>' + (p.origin.indexOf('шаблон') > 0 ? 'схожість на типовий будинок: ' : 'ймовірність даху: ') + esc(v) + '</dd>';
    }
    h += '</dl>';
    if (st && ['pre1919', 'pl', 'ussr', 'now'].some(function (k) { return nameIn(st, k); })) h += '<p style="margin-top:1rem"><b>Вулиця поруч</b></p>' + namesDl(st);
    if (p.origin.indexOf('за аерофото') === 0) h += '<p>Цей будинок не обведено на плані: його знайдено на аерофотознімку автоматично. Розмір і положення приблизні.</p>';
    openCard('Будинок', h);
}
function showMemory(p) {
    openCard('План з пам\'яті', '<h2>' + esc(p.name) + '</h2><dl><dt>Довіра</dt><dd><span class="pm-conf">' + esc(p.confidence) + '</span></dd><dt>Джерело</dt><dd>' + esc(p.source) + '</dd></dl>' +
        (p.note ? '<p>' + esc(p.note[0].toUpperCase() + p.note.slice(1)) + '.</p>' : '') +
        '<p>План з пам\'яті схематичний і не має масштабу. Положення перенесено за розташуванням кварталів і перехресть, тому воно орієнтовне.</p>');
}

/* ── панель: періоди назв ── */
var seg = $('pmPeriods');
function setPeriod(per) {
    state.period = per;
    try { localStorage.setItem('pm-period', per); } catch (e) {}
    seg.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.p === per ? 'true' : 'false'); });
    var n = countNamed(per), all = countNamed('now');
    $('pmPerNote').textContent = per === 'now' ? 'Сучасні назви ' + n + ' вулиць, що є на плані.' : 'Відомо ' + n + ' з ' + all + ' назв. Решта вулиць — без підпису; при наведенні: «назва невідома».';
    buildLabels();
}
seg.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) setPeriod(b.dataset.p); });

/* ── панель: шари ── */
var TOG = {
    buildings: LAY.buildings, plots: LAY.plots, fields: L.layerGroup([LAY.fields, LAY.meadows, LAY.trees]), water: LAY.water,
    rail: LAY.rail, memory: LAY.memory, ghetto: LAY.ghetto, religious: rel
};
document.querySelectorAll('[data-lay]').forEach(function (inp) {
    var k = inp.dataset.lay;
    function apply() {
        if (k === 'labels') { mapEl.classList.toggle('no-labels', !inp.checked); return; }
        if (k === 'photo') { if (inp.checked) photo.addTo(map); else map.removeLayer(photo); $('pmPhotoR').hidden = !inp.checked; return; }
        if (k === 'osm') { if (inp.checked) osm.addTo(map); else map.removeLayer(osm); return; }
        if (k === 'markphoto') { markPhoto = inp.checked; bLayer.setStyle(bStyle); return; }
        var lay = TOG[k]; if (!lay) return;
        if (inp.checked) lay.addTo(map); else map.removeLayer(lay);
    }
    inp.addEventListener('change', apply); apply();
});
$('pmPhotoOp').addEventListener('input', function () { photo.setOpacity(this.value / 100); $('pmPhotoV').textContent = this.value + '%'; });

/* мобільна панель */
var panel = $('pmPanel');
$('pmTog').addEventListener('click', function () { var o = panel.classList.toggle('is-open'); this.setAttribute('aria-expanded', o ? 'true' : 'false'); });

/* ── старт ── */
map.fitBounds([[51.5626, 26.5585], [51.5812, 26.5755]]);
setPeriod(state.period);
onZoom();
window.PM_MAP = map;
})();
