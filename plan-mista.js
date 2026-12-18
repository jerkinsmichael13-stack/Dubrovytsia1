/* План міста Дубровиці 1930-х років — інтерактивна мапа.
   Дані: plan-mista-data.js (window.PLAN_MISTA) і plan-mista-dod.js (window.PLAN_MISTA_DOD: адреси, картки, пошук),
   згенеровано скриптами tools/plan-mista. */
(function () {
'use strict';
var D = window.PLAN_MISTA;
if (!D || !window.L) return;
var X = window.PLAN_MISTA_DOD || { jx: {}, streets: {}, market: {}, unplaced: [], lm: {}, search: [] };

function $(id) { return document.getElementById(id); }
function esc(s) { var d = document.createElement('div'); d.textContent = s == null ? '' : String(s); return d.innerHTML; }
var HOVER = window.matchMedia && window.matchMedia('(hover: hover)').matches;

var PERIODS = { pre1919: 'до 1919', pl: 'польський період', ussr: 'радянський період', now: 'сучасна назва' };
var PER_IN = { pre1919: 'до 1919 року', pl: 'у польський період', ussr: 'у радянський період', now: 'сьогодні' };
var state = { period: 'now', street: null, lm: null };
try { var sp = localStorage.getItem('pm-period2'); if (sp && PERIODS[sp]) state.period = sp; } catch (e) {}

/* ── мапа й шари-панелі ── */
var fb = D.bounds;
var map = L.map('pm-map', {
    zoomControl: false, attributionControl: true, minZoom: 13, maxZoom: 19, zoomSnap: 0.25, zoomDelta: 0.5,
    maxBounds: L.latLngBounds([fb[0][0] - 0.02, fb[0][1] - 0.03], [fb[1][0] + 0.02, fb[1][1] + 0.03]),
    maxBoundsViscosity: 0.8, preferCanvas: false, wheelPxPerZoomLevel: 90
});
map.attributionControl.setPrefix(false);
L.control.zoom({ position: 'topright', zoomInTitle: 'Наблизити', zoomOutTitle: 'Віддалити' }).addTo(map);

var PANES = [['sheet', 300], ['ground', 310], ['roads', 330], ['hl', 335], ['rail', 340], ['memory', 345], ['bshadow', 350], ['bld', 360], ['decor', 370],
    ['photo', 380], ['osm', 385], ['mpts', 400], ['hit', 420], ['neat', 430], ['labels', 450], ['addr', 460]];
var R = {};
PANES.forEach(function (p) {
    var el = map.createPane(p[0]); el.style.zIndex = p[1];
    if (['photo', 'osm', 'labels', 'mpts', 'addr'].indexOf(p[0]) < 0) R[p[0]] = L.svg({ pane: p[0], padding: 0.6 });
});
map.getPane('sheet').style.pointerEvents = 'none';
map.getPane('neat').style.pointerEvents = 'none';
map.getPane('hl').style.pointerEvents = 'none';
var mapEl = $('pm-map');

/* ── візерунки ── */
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

/* ── аркуш ── */
L.geoJSON(D.outside, { pane: 'neat', renderer: R.neat, interactive: false, style: { stroke: false, fillColor: '#231b12', fillOpacity: 1 } }).addTo(map);
L.layerGroup([
    L.geoJSON(D.frame, { pane: 'neat', renderer: R.neat, interactive: false, style: { color: '#3a2c1c', weight: 3.2, fill: false } }),
    L.geoJSON(D.frame_inner, { pane: 'neat', renderer: R.neat, interactive: false, style: { color: '#4a3a28', weight: 0.9, fill: false } }),
    L.geoJSON(D.frame_ticks, { pane: 'neat', renderer: R.neat, interactive: false, style: { stroke: false, fillColor: '#3a2c1c', fillOpacity: 0.85 } })
]).addTo(map);
function gj(data, opt) { return L.geoJSON(data, opt); }

/* ── шари ── */
var LAY = {};
LAY.fields = gj(D.fields, { pane: 'ground', renderer: R.ground, interactive: false,
    style: function (f) { return { fillColor: furrowPattern(f.properties.furrow), fillOpacity: 1, color: '#b49a62', weight: 0.6, opacity: 0.8 }; } });
LAY.meadows = gj(D.meadows, { pane: 'ground', renderer: R.ground, interactive: false, style: { fillColor: 'url(#pmMeadow)', fillOpacity: 0.95, stroke: false } });
var ownPlots = gj(D.plots, { pane: 'ground', renderer: R.ground, interactive: false, style: { fillColor: '#f6efe0', fillOpacity: 0.85, color: '#9a8662', weight: 0.7, opacity: 0.9 } });
var masses = gj(D.masses, { pane: 'ground', renderer: R.ground, interactive: false, style: { fillColor: '#ebe1cb', fillOpacity: 0.55, color: '#9b8460', weight: 0.8, dashArray: '4 3', opacity: 0.8 } });
var parcels = gj(D.parcels, { pane: 'ground', renderer: R.ground, interactive: false, style: { color: '#8f7b58', weight: 0.7, opacity: 0.6 } });
var gardens = gj(D.gardens, { pane: 'ground', renderer: R.ground, interactive: false, style: { fillColor: 'url(#pmOrchard)', fillOpacity: 1, color: '#8c9a62', weight: 0.5, opacity: 0.6 } });
LAY.plots = L.layerGroup([ownPlots, masses, gardens, parcels]);
/* хрестики — лише на кладовищах; подвір'я храмів — рівна світла заливка */
function relStyle(f) {
    var k = f.properties.kind;
    if (k === 'jewish_cemetery') return { fillColor: 'url(#pmMatzevot)', fillOpacity: 1, color: '#5d5141', weight: 1, dashArray: '3 2' };
    if (k === 'christian_cemetery') return { fillColor: 'url(#pmCrosses)', fillOpacity: 1, color: '#4f3d29', weight: 1.1, dashArray: '3 2' };
    return { fillColor: 'url(#pmChurchGround)', fillOpacity: 1, color: '#8a7350', weight: 0.9 };
}
var rel = gj(D.religious, { pane: 'ground', renderer: R.ground, style: relStyle,
    onEachFeature: function (f, l) {
        l.on('click', function (e) { L.DomEvent.stop(e); showPlace(f.properties); });
        if (HOVER) { l.on('mouseover', function () { l.setStyle({ color: '#b8891f', weight: 2.2 }); }); l.on('mouseout', function () { rel.resetStyle(l); }); }
    } });
var water = gj(D.water, { pane: 'ground', renderer: R.ground, interactive: false, style: { fillColor: '#a7bfc9', fillOpacity: 1, color: '#4b7084', weight: 1.2 } });
var ripples = gj(D.ripples, { pane: 'ground', renderer: R.ground, interactive: false, style: { color: '#6c91a4', weight: 0.6, fill: false } });
var bridgeLayer = gj(D.bridges, { pane: 'rail', renderer: R.rail, style: { fillColor: '#e3cf97', fillOpacity: 1, stroke: false },
    onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); showLandmark(f.properties.id === 'path5' ? 'zaliznytsia' : 'mist'); }); } });
var bridges = L.layerGroup([bridgeLayer, gj(D.parapets, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#3d2e1e', weight: 2, lineCap: 'butt' } })]);
LAY.water = L.layerGroup([water, ripples, bridges]);
var mound = gj(D.mound, { pane: 'ground', renderer: R.ground,
    style: function (f) { return f.geometry.type === 'Polygon' ? { fillColor: 'url(#pmHill)', fillOpacity: 1, color: '#5d4529', weight: 1.4 } : { color: '#7a5f3c', weight: 0.8, opacity: 0.75 - f.properties.ring * 0.18, fill: false, dashArray: '2 2.5' }; },
    onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); showLandmark('zamkova'); }); } });
LAY.water.addLayer(mound);
LAY.trees = gj(D.deco, { pane: 'decor', renderer: R.decor, interactive: false, style: function (f) { return { stroke: false, fillColor: f.properties.c, fillOpacity: 1 }; } });
var GROUND_ORDER = [LAY.meadows, LAY.fields, ownPlots, masses, gardens, parcels, rel, water, ripples, mound];
function restack() { GROUND_ORDER.forEach(function (l) { if (l && map.hasLayer(l)) l.bringToFront(); }); }

var roads = L.layerGroup([
    L.geoJSON(D.fieldpaths, { pane: 'roads', renderer: R.roads, interactive: false, style: { color: '#a38d66', weight: 0.8, fillColor: '#f3e9d0', fillOpacity: 1, lineJoin: 'round' } }),
    L.geoJSON(D.streets, { pane: 'roads', renderer: R.roads, interactive: false, style: { color: '#4a3826', weight: 1.4, fillColor: '#fcf7ea', fillOpacity: 1, lineJoin: 'round' } }),
    L.geoJSON(D.market, { pane: 'roads', renderer: R.roads, style: { color: '#4f3d29', weight: 1.2, fillColor: 'url(#pmCobble)', fillOpacity: 1 },
        onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); showLandmark('rynok'); }); } })
]).addTo(map);
function railClick(e) { L.DomEvent.stop(e); showLandmark('zaliznytsia'); }
LAY.rail = L.layerGroup([
    gj(D.rail_main, { pane: 'rail', renderer: R.rail, style: { color: '#1f1912', weight: 4.4, lineCap: 'butt' }, onEachFeature: function (f, l) { l.on('click', railClick); } }),
    gj(D.rail_main, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#fbf6ea', weight: 2.4, dashArray: '9 9', lineCap: 'butt' } }),
    gj(D.rail_narrow, { pane: 'rail', renderer: R.rail, style: { color: '#1f1912', weight: 2.8, lineCap: 'butt' }, onEachFeature: function (f, l) { l.on('click', railClick); } }),
    gj(D.rail_narrow, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#fbf6ea', weight: 1.3, dashArray: '5 5', lineCap: 'butt' } })
]);

/* ── будинки: храми, костел і синагога — окремий тон; решта (і «знищені будівлі») — як звичайні будинки ── */
var ORIGIN = {
    'план власника': 'як на плані власника сайту',
    'план власника (велика будівля)': 'обведений на плані (велика будівля)',
    'план власника (особлива будівля)': 'як на плані власника сайту',
    'за аерофото (шаблон)': 'додано за аерофото (ряд будинків уздовж вулиці)',
    'за аерофото': 'додано за аерофото (дах, видимий на знімку)',
    'ескіз власника': 'домальовано за ескізом власника сайту на аерофото (18.12.2026)'
};
var REL_RX = /(Костел|церква|Церква|синагога|каплиця)/;
var REL_STYLE = { fillColor: '#56636c', color: '#1e2529', weight: 0.9 };    // див. звіт v8: обрано з трьох варіантів
var markPhoto = false;
function bStyle(f) {
    var p = f.properties, photo = p.origin.indexOf('за аерофото') === 0;
    if (p.special && REL_RX.test(p.special)) return { fillColor: REL_STYLE.fillColor, fillOpacity: 1, color: REL_STYLE.color, weight: REL_STYLE.weight, dashArray: null };
    return { fillColor: '#b9694d', fillOpacity: 1, color: markPhoto && photo ? '#e6c35c' : '#4a2618', weight: markPhoto && photo ? 1.6 : 0.7, dashArray: markPhoto && photo ? '3 2' : null };
}
var BLD = {};
var bShadow = gj(D.buildings, { pane: 'bshadow', renderer: R.bshadow, interactive: false, style: { stroke: false, fillColor: '#3b2614', fillOpacity: 0.28 } });
var bLayer = gj(D.buildings, { pane: 'bld', renderer: R.bld, style: bStyle, onEachFeature: function (f, l) {
    BLD[f.properties.id] = l;
    l.on('click', function (e) { L.DomEvent.stop(e); var k = lmOfBuilding(f.properties.id); if (k) showLandmark(k); else showBuilding(f.properties); });
    if (HOVER) {
        l.on('mouseover', function () { l.setStyle({ color: '#c9a227', weight: 2.2 }); l.bringToFront(); hoverLandmark(lmOfBuilding(f.properties.id), true); });
        l.on('mouseout', function () { bLayer.resetStyle(l); hoverLandmark(lmOfBuilding(f.properties.id), false); });
        if (f.properties.special) l.bindTooltip(esc(f.properties.special), { sticky: true, className: 'pm-tip', direction: 'top', offset: [0, -8] });
    }
} });
var stalls = gj(D.halls, { pane: 'bld', renderer: R.bld, style: { fillColor: '#e2c27a', fillOpacity: 1, color: '#5a4020', weight: 1, dashArray: '3 2' },
    onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); showLandmark('rynok'); }); } });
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

/* ══ Вулиці: групи за сучасною назвою, назви за періодами ══ */
function nameIn(p, per) { return (p[per] || '').trim(); }
var STREET = {}, GROUP = {}, LINES = {};
(D.street_lines.features || []).forEach(function (f) {
    var p = f.properties; STREET[p.id] = p; LINES[p.id] = f;
    var k = p.now || p.id;
    (GROUP[k] = GROUP[k] || { key: k, ids: [], cls: p.cls, p: p }).ids.push(p.id);
    if (p.cls === 'main') GROUP[k].cls = 'main';
});
function groupOf(id) { var p = STREET[id]; return GROUP[p.now || p.id]; }
function cleanName(n) { return n.replace(/^вул\.\s*/, '').replace(/\s*\((.*)\)$/, '').replace(/ вулиця$/, ''); }
function streetTitle(p, per) {
    var n = nameIn(p, per);
    if (n) return { t: cleanName(n), known: true };
    var now = nameIn(p, 'now');
    return { t: now ? cleanName(now) : 'Вулиця без назви', known: false };
}
function namesLine(p) {
    var parts = [];
    ['pre1919', 'pl', 'ussr', 'now'].forEach(function (k) { var n = nameIn(p, k); if (n) parts.push('<span class="pm-tip-p">' + { pre1919: 'до 1919', pl: 'польськ.', ussr: 'радянськ.', now: 'сьогодні' }[k] + '</span> ' + esc(cleanName(n))); });
    return parts.join(' · ');
}
function tipHtml(p) {
    var t = streetTitle(p, state.period), h = '<b>' + esc(t.t) + '</b>';
    if (!t.known) h = '<b class="is-unk">' + esc(t.t) + '</b> <i>(назва ' + (state.period === 'now' ? 'невідома' : PER_IN[state.period] + ' невідома') + ')</i>';
    var nl = namesLine(p); if (nl) h += '<br><small>' + nl + '</small>';
    return h;
}

/* підсвічування групи вулиць */
var hl = L.layerGroup().addTo(map), hlSel = L.layerGroup().addTo(map), hlKey = null, selKey = null;
var WM = { main: 12, ordinary: 9, lane: 6, road: 7 };
function mpp() { var c = map.getCenter(); return 40075016.686 * Math.cos(c.lat * Math.PI / 180) / (256 * Math.pow(2, map.getZoom())); }
function drawGroup(layer, key, color, op) {
    layer.clearLayers(); var G = GROUP[key]; if (!G) return;
    G.ids.forEach(function (id) {
        var f = LINES[id], w = (WM[f.properties.cls] || 8) / mpp() + 8;
        layer.addLayer(L.geoJSON(f, { pane: 'hl', renderer: R.hl, interactive: false, style: { color: color, weight: Math.max(6, w), opacity: op, lineCap: 'round', lineJoin: 'round' } }));
    });
}
function hoverStreet(key) { if (key === hlKey) return; hlKey = key; if (key && key !== selKey) drawGroup(hl, key, '#d9b44a', 0.38); else hl.clearLayers(); }
function selectStreet(key) { selKey = key; if (key) { drawGroup(hlSel, key, '#b8891f', 0.5); hl.clearLayers(); } else hlSel.clearLayers(); }
map.on('zoomend', function () { if (selKey) drawGroup(hlSel, selKey, '#b8891f', 0.5); if (hlKey && hlKey !== selKey) drawGroup(hl, hlKey, '#d9b44a', 0.38); });

var hit = gj(D.street_lines, { pane: 'hit', renderer: R.hit, style: { color: '#000', opacity: 0, weight: 18 },
    onEachFeature: function (f, l) {
        var p = f.properties;
        if (HOVER) {
            l.bindTooltip(function () { return tipHtml(p); }, { sticky: true, className: 'pm-tip pm-tip-st', direction: 'top', offset: [0, -10] });
            l.on('mouseover', function () { hoverStreet(groupOf(p.id).key); });
            l.on('mouseout', function () { hoverStreet(null); });
        }
        l.on('click', function (e) { L.DomEvent.stop(e); openStreet(groupOf(p.id).key, false); });
    } }).addTo(map);

/* ══ Підписи ══ */
var labHost = L.DomUtil.create('div', 'pm-labs', map.getPane('labels'));
var mcv = document.createElement('canvas').getContext('2d');
var CLS_BASE = { main: 14.5, ordinary: 12.5, road: 11.5, lane: 11 };
var CLS_MINZ = { main: 14.75, ordinary: 15.5, road: 16.25, lane: 16.25 };
function stFs(cls, z) { var b = CLS_BASE[cls] || 11; return Math.max(b - 3, Math.min(b + 5, b * Math.pow(2, (z - 17) * 0.38))); }
function textW(t, fs, ls, font) { mcv.font = font; return mcv.measureText(t).width + ls * (t.length - 1); }
function chaikinPts(p) { if (p.length < 3) return p; var q = [p[0]]; for (var i = 0; i < p.length - 1; i++) { q.push(p[i].multiplyBy(0.75).add(p[i + 1].multiplyBy(0.25)), p[i].multiplyBy(0.25).add(p[i + 1].multiplyBy(0.75))); } q.push(p[p.length - 1]); return q; }
function cum(p) { var c = [0]; for (var i = 1; i < p.length; i++) c.push(c[i - 1] + p[i].distanceTo(p[i - 1])); return c; }
function at(p, c, s) { for (var i = 1; i < p.length; i++) if (c[i] >= s) { var t = (s - c[i - 1]) / ((c[i] - c[i - 1]) || 1); return p[i - 1].add(p[i].subtract(p[i - 1]).multiplyBy(t)); } return p[p.length - 1]; }
function sub(p, c, s0, s1) { var out = [at(p, c, s0)]; for (var i = 1; i < p.length - 1; i++) if (c[i] > s0 && c[i] < s1) out.push(p[i]); out.push(at(p, c, s1)); return out; }
function maxTurn(pts) { var m = 0, a0 = null; for (var i = 1; i < pts.length; i++) { var d = pts[i].subtract(pts[i - 1]); if (d.x * d.x + d.y * d.y < 1) continue; var a = Math.atan2(d.y, d.x); if (a0 !== null) { var t = Math.abs(((a - a0 + 3 * Math.PI) % (2 * Math.PI)) - Math.PI); m = Math.max(m, t); } a0 = a; } return m; }
function pathD(pts) { return 'M' + pts.map(function (q) { return q.x.toFixed(1) + ' ' + q.y.toFixed(1); }).join('L'); }
var placed = [];   // прямокутники {x0,y0,x1,y1}
function boxHit(b) { for (var i = 0; i < placed.length; i++) { var q = placed[i]; if (b.x0 < q.x1 && b.x1 > q.x0 && b.y0 < q.y1 && b.y1 > q.y0) return true; } return false; }
function samplesHit(samp, r) { for (var k = 0; k < samp.length; k++) if (boxHit({ x0: samp[k].x - r, y0: samp[k].y - r, x1: samp[k].x + r, y1: samp[k].y + r })) return true; return false; }
function addSamples(samp, r) { samp.forEach(function (s) { placed.push({ x0: s.x - r, y0: s.y - r, x1: s.x + r, y1: s.y + r }); }); }
function inRect(q, rect) { return q.x > rect[0] && q.x < rect[2] && q.y > rect[1] && q.y < rect[3]; }

/* будинки на екрані (для підписів орієнтирів: не лягати на дахи й ряди) */
var bldBoxes = [];
function collectBld() {
    bldBoxes = []; var b = map.getBounds().pad(0.1);
    (D.buildings.features || []).concat(D.halls.features || []).forEach(function (f) {
        var bb = f._bb || (f._bb = L.geoJSON(f).getBounds()); if (!b.intersects(bb)) return;
        var a = map.latLngToContainerPoint(bb.getNorthWest()), c = map.latLngToContainerPoint(bb.getSouthEast());
        bldBoxes.push([a.x, a.y, c.x, c.y, f.properties && f.properties.id]);
    });
}
function bldOverlap(x0, y0, x1, y1) {
    var s = 0;
    for (var i = 0; i < bldBoxes.length; i++) { var q = bldBoxes[i]; var w = Math.min(x1, q[2]) - Math.max(x0, q[0]), h = Math.min(y1, q[3]) - Math.max(y0, q[1]); if (w > 0 && h > 0) s += w * h; }
    return s;
}

/* значки орієнтирів (16×16) */
var ICON = {
    cross: '<path d="M8 2.5v11M4.6 6h6.8" stroke-width="1.5"/>',
    syn: '<path d="M3 13.5V7.2L8 3.2l5 4v6.3z" stroke-width="1.2"/><path d="M6.6 13.5v-3a1.4 1.4 0 0 1 2.8 0v3" stroke-width="1.1"/>',
    book: '<path d="M2.5 4.6c1.9-.9 3.7-.9 5.5.5 1.8-1.4 3.6-1.4 5.5-.5v7.6c-1.9-.9-3.7-.9-5.5.5-1.8-1.4-3.6-1.4-5.5-.5z" stroke-width="1.1"/><path d="M8 5.1v7.6" stroke-width="1"/>',
    market: '<path d="M2.6 7h10.8l-1.3-3.2H3.9z" stroke-width="1.1"/><path d="M4 7v6.2h8V7M6.8 13.2v-3.2h2.4v3.2" stroke-width="1.1"/>',
    stone: '<path d="M5 13.4V7.6a3 3 0 0 1 6 0v5.8z" stroke-width="1.2"/><path d="M3 13.6h10" stroke-width="1"/>',
    ccem: '<path d="M8 2.8v9M5.4 5.6h5.2" stroke-width="1.3"/><path d="M3 13.6h10" stroke-width="1"/>',
    mound: '<path d="M2 12.6 8 4.6l6 8z" stroke-width="1.2"/><path d="M5 12.6l1.4-2M8 12.6V10M11 12.6l-1.4-2" stroke-width=".9"/>'
};
function iconSvg(k, x, y, s) {
    return '<g class="pm-ic" transform="translate(' + (x - s / 2).toFixed(1) + ' ' + (y - s / 2).toFixed(1) + ') scale(' + (s / 16).toFixed(3) + ')">' +
        '<circle cx="8" cy="8" r="7.6" class="pm-ic-bg"/>' + ICON[k] + '</g>';
}

/* орієнтири: ключ картки → що показувати */
var LMK_BY_NAME = { 'Костел': 'kostel', 'Церква Різдва Богородиці': 'rizdva', 'Миколаївська церква': 'mykolai', 'Велика синагога': 'synagoga', 'Школа № 1': 'shkola', 'Ринок': 'rynok', 'Замкова гора': 'zamkova' };
var LM_ICON = { kostel: 'cross', rizdva: 'cross', mykolai: 'cross', synagoga: 'syn', shkola: 'book', rynok: 'market', zamkova: 'mound' };
var BLD_LM = {};
Object.keys(X.lm || {}).forEach(function (k) { if (X.lm[k].b) BLD_LM[X.lm[k].b] = k; });
function lmOfBuilding(id) { return BLD_LM[id] || null; }
var MARKET_POLY = (D.market.features || [])[0];
function hoverLandmark(k, on) { if (!k) return; var el = labHost.querySelector('[data-lm="' + k + '"]'); if (el) el.classList.toggle('is-hot', !!on); }

function landmarkList() {
    var out = [];
    (D.landmarks || []).forEach(function (m) {
        var key = LMK_BY_NAME[m.t] || null, ic = key ? LM_ICON[key] : null, minz = 16;
        if (m.k === 'rel' && key) minz = key === 'synagoga' || key === 'kostel' ? 15.25 : 15.5;
        if (/кладовище/.test(m.t)) { ic = /єврейськ/.test(m.t) ? 'stone' : 'ccem'; minz = 15.75; }
        if (m.k === 'mound') minz = 15.5;
        if (m.k === 'square') minz = 15.5;
        if (m.t === 'Дім священника') { ic = null; minz = 17; }
        out.push({ t: m.t, key: key, ic: ic, lat: m.lat, lng: m.lng, k: m.k, minz: minz, bid: key && X.lm[key] ? X.lm[key].b : null, rel: m.t });
    });
    return out;
}
var LMKS = landmarkList();
function insideMarket(bx) {
    if (!MARKET_POLY) return true;
    var ring = MARKET_POLY.geometry.coordinates[0].map(function (c) { return map.latLngToContainerPoint([c[1], c[0]]); });
    function inside(x, y) { var c = false; for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) { var a = ring[i], b = ring[j]; if (((a.y > y) !== (b.y > y)) && (x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x)) c = !c; } return c; }
    return inside(bx.x0, bx.y0) && inside(bx.x1, bx.y0) && inside(bx.x0, bx.y1) && inside(bx.x1, bx.y1);
}
function placeLandmark(m, z, rect, out) {
    var sq = m.k === 'square';
    var fs = sq ? Math.max(13, Math.min(21, 15 * Math.pow(2, (z - 17) * 0.4))) : Math.max(11.5, Math.min(17, 13 * Math.pow(2, (z - 17) * 0.3)));
    var font = (sq ? '600 ' : 'italic 600 ') + fs + 'px "Cormorant Garamond", Georgia, serif';
    var ls = sq ? fs * 0.12 : 0, txt = sq ? m.t.toUpperCase() : m.t;
    var w = textW(txt, fs, ls, font), h = fs * 1.05, isz = m.ic ? Math.round(fs * 1.25) : 0, gap = m.ic ? 4 : 0, W = w + isz + gap;
    var b0, f = m.bid && BLD[m.bid] ? BLD[m.bid].feature : null;
    if (f) { var bb = f._bb || (f._bb = L.geoJSON(f).getBounds()); var a = map.latLngToContainerPoint(bb.getNorthWest()), c = map.latLngToContainerPoint(bb.getSouthEast()); b0 = [a.x, a.y, c.x, c.y]; }
    else { var p = map.latLngToContainerPoint([m.lat, m.lng]); b0 = [p.x, p.y, p.x, p.y]; }
    var cx = (b0[0] + b0[2]) / 2, cy = (b0[1] + b0[3]) / 2, hw = (b0[2] - b0[0]) / 2, hh = (b0[3] - b0[1]) / 2, C = [];
    if (sq && MARKET_POLY) {
        var mb = MARKET_POLY._bb || (MARKET_POLY._bb = L.geoJSON(MARKET_POLY).getBounds());
        var A = map.latLngToContainerPoint(mb.getNorthWest()), Bp = map.latLngToContainerPoint(mb.getSouthEast()), mc = map.latLngToContainerPoint(mb.getCenter());
        for (var gx = 0; gx <= 10; gx++) for (var gy = 0; gy <= 10; gy++) C.push([A.x + (Bp.x - A.x) * gx / 10, A.y + (Bp.y - A.y) * gy / 10]);
        C.sort(function (u, v) { return Math.hypot(u[0] - mc.x, u[1] - mc.y) - Math.hypot(v[0] - mc.x, v[1] - mc.y); });
    } else if (f) {
        var dx = hw + W / 2 + 6, dy = hh + h / 2 + 5;
        // кільця позицій довкола будівлі: спершу впритул, далі ширше; обирається перша, що не лягає на дахи
        [1, 1.35, 1.75, 2.2].forEach(function (sc) { for (var a = 0; a < 12; a++) { var t = a * Math.PI / 6; C.push([cx + Math.cos(t) * dx * sc, cy + Math.sin(t) * dy * sc]); } });
    } else C = [[cx, cy], [cx, cy - h * 1.3], [cx, cy + h * 1.3], [cx + W * 0.4, cy], [cx - W * 0.4, cy], [cx + W * 0.6, cy - h * 1.3], [cx - W * 0.6, cy + h * 1.3]];
    var best = null;
    for (var k = 0; k < C.length; k++) {
        var mg = sq ? 4 : 2, x0 = C[k][0] - W / 2, y0 = C[k][1] - h / 2;
        // на великому масштабі будівля займає пів екрана: позицію притискаємо до краю видимої частини, а не відкидаємо
        x0 = Math.max(rect[0] + mg + 1, Math.min(rect[2] - W - mg - 1, x0)); y0 = Math.max(rect[1] + mg, Math.min(rect[3] - h - mg, y0));
        var bx = { x0: x0 - mg, y0: y0 - mg / 2, x1: x0 + W + mg, y1: y0 + h + mg / 2 };
        if (bx.x0 < rect[0] || bx.x1 > rect[2] || bx.y0 < rect[1] || bx.y1 > rect[3]) continue;
        if (Math.hypot(x0 + W / 2 - cx, y0 + h / 2 - cy) > Math.max(220, hw + hh + W)) continue;   // не відносити підпис далеко від свого об'єкта
        if (boxHit(bx)) continue;
        var ov = bldOverlap(bx.x0, bx.y0, bx.x1, bx.y1);
        if (sq && !insideMarket(bx)) ov += 1e5;
        var sc = ov * 10 + k * (sq ? 0.2 : 1);
        if (!best || sc < best.sc) best = { sc: sc, x0: x0, y0: y0, bx: bx };
        if (ov === 0) break;
    }
    if (!best) return;
    placed.push(best.bx);
    var tx = best.x0 + isz + gap, ty = best.y0 + h / 2;
    out.s += '<g class="pm-lmk' + (m.key ? ' is-link' : '') + '"' + (m.key ? ' data-lm="' + m.key + '"' : '') + '>' +
        (m.ic ? iconSvg(m.ic, best.x0 + isz / 2, ty, isz) : '') +
        '<text class="' + (sq ? 'pm-sq' : 'pm-pl') + '" x="' + tx.toFixed(1) + '" y="' + ty.toFixed(1) + '" dy="' + (fs * 0.33).toFixed(1) + '" style="font-size:' + fs.toFixed(1) + 'px' + (ls ? ';letter-spacing:' + ls.toFixed(2) + 'px' : '') + '">' + esc(txt) + '</text></g>';
}

/* підпис уздовж лінії: лише між перехрестями, не через вулицю, ніколи не догори дриґом */
function lineLabel(pts, jx, text, fs, ls, font, cls, rect, gapRepeat, out, used) {
    var p = chaikinPts(chaikinPts(pts)), c = cum(p), Lp = c[c.length - 1];
    var need = textW(text, fs, ls, font) + fs * 0.9; if (Lp < need + 4) return 0;
    var scale = jx ? Lp / jx[0] : 1, forb = [];
    if (jx) jx[1].forEach(function (j) { if (!j[2] && j[1] < 6) return; var s = j[0] * scale, r = (j[1] + 3) * scale + fs * 0.3; forb.push([s - r, s + r]); });   // перехрестя блокують завжди; Т-примикання збоку — лише головної вулиці
    forb.push([-1e9, fs * 0.4]); forb.push([Lp - fs * 0.4, 1e9]);
    forb.sort(function (a, b) { return a[0] - b[0]; });
    var segs = [], reach = -1e9;
    for (var i = 0; i < forb.length; i++) { if (i && forb[i][0] - reach >= need) segs.push([reach, forb[i][0]]); reach = Math.max(reach, forb[i][1]); }
    segs.sort(function (u, v) { return (v[1] - v[0]) - (u[1] - u[0]); });
    var n = 0;
    for (var q = 0; q < segs.length; q++) {
        var s0 = segs[q][0], s1 = segs[q][1], mid = (s0 + s1) / 2, cand = [mid];
        for (var d = fs; d < (s1 - s0 - need) / 2; d += fs) cand.push(mid - d, mid + d);
        var midPt = at(p, c, mid);
        if (used.some(function (u) { return Math.hypot(u.x - midPt.x, u.y - midPt.y) < gapRepeat; })) continue;
        for (var k = 0; k < cand.length; k++) {
            var s = cand[k], a0 = s - need / 2, a1 = s + need / 2;
            if (a0 < s0 || a1 > s1) continue;
            var w = sub(p, c, a0, a1);
            if (!w.every(function (pt) { return inRect(pt, rect); })) continue;
            if (maxTurn(w) > 0.45) continue;
            var cc = cum(w), tl = cc[cc.length - 1], samp = [];
            for (var t = 0; t <= tl; t += fs * 0.55) samp.push(at(w, cc, t));
            if (samplesHit(samp, fs * 0.5)) continue;
            addSamples(samp, fs * 0.5);
            var dx = w[w.length - 1].x - w[0].x, dy = w[w.length - 1].y - w[0].y, ang = Math.atan2(dy, dx) * 180 / Math.PI;
            if (dx < 0 || (ang > 78 && ang <= 90)) w = w.slice().reverse();
            var id = 'lp' + out.n++;
            out.s += '<path id="' + id + '" d="' + pathD(w) + '"/><text class="' + cls + '" style="font-size:' + fs.toFixed(1) + 'px;letter-spacing:' + ls.toFixed(2) + 'px" dy="' + (fs * 0.33).toFixed(1) + '"><textPath href="#' + id + '" startOffset="50%" text-anchor="middle">' + esc(text) + '</textPath></text>';
            used.push(at(p, c, s)); n++;
            break;
        }
    }
    return n;
}
function labelRect() {
    var size = map.getSize(), padL = 12, panel = $('pmPanel'), r = mapEl.getBoundingClientRect(), padB = 12, padR = 12;
    if (panel && !panel.offsetWidth) panel = null;
    if (panel && window.innerWidth > 860) padL = panel.getBoundingClientRect().right - r.left + 10;
    if (panel && window.innerWidth <= 860) padB = Math.max(12, r.bottom - panel.getBoundingClientRect().top + 8);
    if (window.innerWidth > 860) padR = 64;
    return [padL, 10, size.x - padR, size.y - padB];
}
function linePts(f) { return f.geometry.coordinates.map(function (c) { return map.latLngToContainerPoint([c[1], c[0]]); }); }
function placeLabels() {
    if (!map._loaded) return;
    var z = map.getZoom(), size = map.getSize(), rect = labelRect(), mr = mapEl.getBoundingClientRect();
    L.DomUtil.setPosition(labHost, map.containerPointToLayerPoint([0, 0]));
    placed = [];
    ['.pm-cart', '.pm-card.is-open'].forEach(function (sel) {
        var el = document.querySelector(sel); if (!el || !el.offsetWidth) return;
        var r = el.getBoundingClientRect(); placed.push({ x0: r.left - mr.left - 6, y0: r.top - mr.top - 6, x1: r.right - mr.left + 6, y1: r.bottom - mr.top + 6 });
    });
    if (map.hasLayer(addrLayer)) [].forEach.call(document.querySelectorAll('.pm-adr span'), function (el) { var r = el.getBoundingClientRect(); placed.push({ x0: r.left - mr.left - 3, y0: r.top - mr.top - 3, x1: r.right - mr.left + 3, y1: r.bottom - mr.top + 3 }); });
    collectBld();
    var out = { s: '', n: 0 };
    if (!mapEl.classList.contains('no-labels')) {
        // 1) орієнтири зі значками
        LMKS.forEach(function (m) { if (z >= m.minz) placeLandmark(m, z, rect, out); });
        // 2) мости — щоб назва річки не лягала на них
        (D.bridges.features || []).forEach(function (f) {
            var cs = linePts({ geometry: { coordinates: f.geometry.coordinates[0] } }), xs = cs.map(function (q) { return q.x; }), ys = cs.map(function (q) { return q.y; });
            placed.push({ x0: Math.min.apply(0, xs) - 4, y0: Math.min.apply(0, ys) - 4, x1: Math.max.apply(0, xs) + 4, y1: Math.max.apply(0, ys) + 4 });
        });
        // 3) вулиці: між перехрестями, від головних до провулків
        var groups = {};
        (D.street_lines.features || []).forEach(function (f) {
            var p = f.properties, n = nameIn(p, state.period); if (!n) return;
            if (z < (CLS_MINZ[p.cls] || 16)) return;
            n = cleanName(n);
            var g = groups[n] || (groups[n] = { cls: p.cls, lines: [] });
            if (p.cls === 'main') g.cls = 'main';
            g.lines.push(f);
        });
        var order = { main: 0, ordinary: 1, road: 2, lane: 3 };
        Object.keys(groups).sort(function (a, b) { return (order[groups[a].cls] || 4) - (order[groups[b].cls] || 4); }).forEach(function (n) {
            var g = groups[n], fs = stFs(g.cls, z), isMain = g.cls === 'main';
            var txt = isMain ? n.toUpperCase() : n, ls = isMain ? fs * 0.05 : 0;
            var font = (isMain ? '700 ' : '600 ') + fs + 'px "Cormorant Garamond", Georgia, serif';
            var lines = g.lines.map(function (f) { var pts = linePts(f); return { f: f, pts: pts, len: cum(pts).pop() }; });
            lines.sort(function (a, b) { return b.len - a.len; });
            var used = [], gap = Math.max(430, fs * 32), got = 0;
            lines.forEach(function (l) { if (l.len > 20) got += lineLabel(l.pts, X.jx[l.f.properties.id], txt, fs, ls, font, 'pm-st pm-st-' + g.cls, rect, gap, out, used); });
            // у щільній сітці відрізки між перехрестями короткі: далі — рядковими літерами, потім трохи дрібніше
            [[n, fs, 0], [n, Math.max(10, fs * 0.86), 0]].forEach(function (v) {
                if (got) return;
                var f2 = font.replace(/[\d.]+px/, v[1] + 'px');
                lines.forEach(function (l) { if (l.len > 20) got += lineLabel(l.pts, X.jx[l.f.properties.id], v[0], v[1], v[2], f2, 'pm-st pm-st-' + g.cls, rect, gap, out, used); });
            });
        });
        // 4) річка й залізниці
        if (z >= 13.75) (D.river_line.features || []).forEach(function (f) {
            var fs = Math.max(15, Math.min(26, 17 * Math.pow(2, (z - 16) * 0.35)));
            lineLabel(linePts(f), null, 'Горинь', fs, fs * 0.3, 'italic 500 ' + fs + 'px "Cormorant Garamond", Georgia, serif', 'pm-river', rect, 900, out, []);
        });
        if (z >= 15.5) {
            var fsr = Math.max(11, Math.min(15, 12 * Math.pow(2, (z - 17) * 0.3))), fnt = 'italic 600 ' + fsr + 'px "Cormorant Garamond", Georgia, serif';
            (D.rail_narrow.features || []).forEach(function (f) { lineLabel(linePts(f), null, 'вузькоколійка', fsr, 0.3, fnt, 'pm-rl', rect, 700, out, []); });
            (D.rail_main.features || []).forEach(function (f) { lineLabel(linePts(f), null, 'залізниця Сарни — Лунінець', fsr, 0.3, fnt, 'pm-rl', rect, 900, out, []); });
        }
    }
    labHost.innerHTML = '<svg class="pm-labsvg" width="' + size.x + '" height="' + size.y + '"><defs></defs>' + out.s + '</svg>';
}
labHost.addEventListener('click', function (e) { var g = e.target.closest('[data-lm]'); if (g) { L.DomEvent.stop(e); showLandmark(g.getAttribute('data-lm')); } });
labHost.addEventListener('mouseover', function (e) { var g = e.target.closest('[data-lm]'); if (!g) return; g.classList.add('is-hot'); var b = X.lm[g.getAttribute('data-lm')]; if (b && b.b && BLD[b.b]) BLD[b.b].setStyle({ color: '#c9a227', weight: 2.4 }); });
labHost.addEventListener('mouseout', function (e) { var g = e.target.closest('[data-lm]'); if (!g) return; g.classList.remove('is-hot'); var b = X.lm[g.getAttribute('data-lm')]; if (b && b.b && BLD[b.b]) bLayer.resetStyle(BLD[b.b]); });
map.on('moveend zoomend resize', placeLabels);
map.on('zoomstart', function () { labHost.style.visibility = 'hidden'; });
map.on('zoomend', function () { labHost.style.visibility = ''; });
function countNamed(per) { var s = {}; (D.street_lines.features || []).forEach(function (f) { var n = nameIn(f.properties, per); if (n) s[n] = 1; }); return Object.keys(s).length; }

/* ── картуш: масштабна лінійка, згортання ── */
function updateScale() {
    if (!map._loaded) return;
    var el = $('pmScale'); if (!el) return;
    var m = mpp(), maxPx = window.innerWidth < 860 ? 80 : 120, nice = [10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000], len = nice[0];
    nice.forEach(function (n) { if (n / m <= maxPx) len = n; });
    var w = len / m, seg = 4, h = 5, s = '';
    for (var i = 0; i < seg; i++) s += '<rect x="' + (i * w / seg).toFixed(1) + '" y="0" width="' + (w / seg).toFixed(1) + '" height="' + h + '" fill="' + (i % 2 ? '#f6eedb' : '#3a2c1c') + '" stroke="#3a2c1c" stroke-width=".8"/>';
    el.innerHTML = '<p class="pm-scale-l">0 — ' + (len >= 1000 ? (len / 1000) + ' км' : len + ' м') + '</p><svg width="' + (w + 2).toFixed(0) + '" height="' + (h + 2) + '" viewBox="-1 -1 ' + (w + 2).toFixed(1) + ' ' + (h + 2) + '">' + s + '</svg>';
}
map.on('zoomend moveend', updateScale);
var cart = document.querySelector('.pm-cart');
function setCart(min) { cart.classList.toggle('is-min', min); $('pmCartT').setAttribute('aria-expanded', min ? 'false' : 'true'); $('pmCartT').setAttribute('aria-label', min ? 'Розгорнути картуш' : 'Згорнути картуш'); try { localStorage.setItem('pm-cart-min', min ? '1' : '0'); } catch (e) {} placeLabels(); }
$('pmCartT').addEventListener('click', function () { setCart(!cart.classList.contains('is-min')); });
(function () { var v = null; try { v = localStorage.getItem('pm-cart-min'); } catch (e) {} var mn = v ? v === '1' : (window.innerWidth <= 860 || window.innerHeight < 760); cart.classList.toggle('is-min', mn); $('pmCartT').setAttribute('aria-expanded', mn ? 'false' : 'true'); $('pmCartT').setAttribute('aria-label', mn ? 'Розгорнути картуш' : 'Згорнути картуш'); })();

/* ── картка ── */
var card = $('pmCard');
function openCard(kind, html) { $('pmCardK').textContent = kind; $('pmCardB').innerHTML = html; $('pmCardB').scrollTop = 0; card.classList.add('is-open'); card.setAttribute('aria-hidden', 'false'); card.inert = false; placeLabels(); }
function closeCard() { if (!card.classList.contains('is-open')) return; card.classList.remove('is-open'); card.setAttribute('aria-hidden', 'true'); card.inert = true; state.street = null; state.lm = null; selectStreet(null); writeURL(); placeLabels(); }
card.inert = true;
$('pmCardX').addEventListener('click', closeCard);
map.on('click', closeCard);
document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeCard(); });
$('pmCardB').addEventListener('click', function (e) {
    var a = e.target.closest('[data-street]'); if (a) { e.preventDefault(); openStreet(a.getAttribute('data-street'), true); return; }
    var u = e.target.closest('[data-unpl]'); if (u) { e.preventDefault(); showUnplaced(+u.getAttribute('data-unpl')); return; }
    var m = e.target.closest('[data-lmk]'); if (m) { e.preventDefault(); showLandmark(m.getAttribute('data-lmk'), true); }
});

function namesDl(p) {
    var rows = '';
    ['pre1919', 'pl', 'ussr', 'now'].forEach(function (k) {
        var n = nameIn(p, k);
        rows += '<dt>' + PERIODS[k][0].toUpperCase() + PERIODS[k].slice(1) + '</dt><dd' + (n ? '' : ' class="is-unk"') + '>' + (n ? esc(n) : 'назва невідома') + '</dd>';
    });
    if (p.jewish) rows += '<dt>План з пам\'яті</dt><dd>' + esc(p.jewish) + '</dd>';
    return '<dl>' + rows + '</dl>';
}
var CAT_ICON = {
    shop: '<path d="M2.6 6.6h10.8l-1.3-3H3.9zM4 6.6v6.6h8V6.6"/>', meat: '<path d="M4 11.5c-2-2-1-6 2.5-7s6.5 1 6 4-3.5 4.5-6 4.5L5 14z"/>',
    food: '<path d="M4 2.5v4.5a1.6 1.6 0 0 0 3.2 0V2.5M5.6 2.5v11M11 2.5c-1.5 1-2 3-2 5h2v6"/>', ind: '<path d="M2.5 13.5V8l3.5-2v2l3.5-2v2l3.5-2v7.5z"/>',
    pharm: '<path d="M8 3.5v9M3.5 8h9"/>', med: '<path d="M8 4.5v7M4.5 8h7"/><circle cx="8" cy="8" r="6"/>', inst: '<path d="M2.5 13.5h11M3.5 6.5h9L8 3zM4.5 6.5v6M8 6.5v6M11.5 6.5v6"/>',
    vot: '<circle cx="8" cy="5.5" r="2.4"/><path d="M3.5 13.5c.6-3 2.4-4.3 4.5-4.3s3.9 1.3 4.5 4.3"/>', list: '<path d="M5.5 4.5h8M5.5 8h8M5.5 11.5h8M2.5 4.5h.5M2.5 8h.5M2.5 11.5h.5"/>'
};
function catIc(k) { return '<svg class="pm-cic" viewBox="0 0 16 16" aria-hidden="true">' + (CAT_ICON[k] || CAT_ICON.shop) + '</svg>'; }
function houseNo(a) { var m = /(\d+)/.exec(a || ''); return m ? +m[1] : 9999; }
function addrLists(A) {
    if (!A) return '';
    var h = '', firm = (A.firm || []).concat(A.inst || []);
    firm.sort(function (a, b) { return houseNo(a.a) - houseNo(b.a) || String(a.y).localeCompare(String(b.y)); });
    if (firm.length) {
        h += '<details class="pm-det" open><summary>Фірми й установи 1920–1930-х <b>' + firm.length + '</b></summary><ul class="pm-addr">' + firm.map(function (r) {
            return '<li>' + catIc(r.c) + '<div><b>' + esc(r.n) + '</b><span>' + esc(r.w) + '</span><span class="pm-a">' + esc(r.a) + ' · ' + esc(r.y) + '</span>' +
                (r.x ? '<span class="pm-a">' + esc(r.x) + '</span>' : '') + (r.u ? '<a href="' + esc(r.u) + '" target="_blank" rel="noopener">' + esc(r.s || 'джерело') + '</a>' : '<span class="pm-a">' + esc(r.s || '') + '</span>') + '</div></li>';
        }).join('') + '</ul></details>';
    }
    var V = (A.vot || []).slice();
    if (V.length) {
        V.sort(function (a, b) { return houseNo(a[4]) - houseNo(b[4]) || a[0].localeCompare(b[0]); });
        var profs = {}; V.forEach(function (v) { if (v[3]) profs[v[3]] = (profs[v[3]] || 0) + 1; });
        var top = Object.keys(profs).sort(function (a, b) { return profs[b] - profs[a]; }).slice(0, 5).map(function (k) { return esc(k) + ' — ' + profs[k]; }).join(', ');
        var vl = 'vyborchi-1938.html?village=' + encodeURIComponent('Дубровиця');
        h += '<details class="pm-det"><summary>Виборці 1938 року <b>' + V.length + '</b></summary>' + (top ? '<p class="pm-small">Найчастіші заняття: ' + top + '.</p>' : '') +
            '<ul class="pm-vot">' + V.map(function (v) {
                return '<li><span class="pm-a">' + esc(v[4]) + '</span> <a href="' + vl + '&q=' + encodeURIComponent(v[0]) + '">' + esc(v[0] + ' ' + v[1]) + '</a>' + (v[2] ? ' <span class="pm-a">' + esc(v[2]) + '</span>' : '') + (v[3] ? ' · ' + esc(v[3]) : '') + '</li>';
            }).join('') + '</ul><p class="pm-small">Список виборців до міської ради, 1938: <a href="' + vl + '">усі виборці Дубровиці →</a></p></details>';
    }
    return h;
}
function pressList(P, R) {
    if (!((P && P.length) || (R && R.length))) return '';
    var h = '<p class="pm-h2">У пресі й рапортах</p><ul class="pm-links">';
    (P || []).forEach(function (p) { h += '<li><a href="presa.html?id=' + encodeURIComponent(p.id) + '">' + esc(p.h) + '</a> <span class="pm-a">' + esc(p.d) + '</span></li>'; });
    (R || []).forEach(function (r) { h += '<li><a href="raporty.html#' + encodeURIComponent(r.id) + '">' + esc(r.h) + '</a></li>'; });
    return h + '</ul>';
}
var HOW = { o: 'за таблицею назв власника', s: 'за джерелом на сайті', n: 'за збігом назви — не перевірено' };
function openStreet(key, fly) {
    var G = GROUP[key]; if (!G) return;
    var p = G.p, S = X.streets[key] || {}, t = streetTitle(p, state.period);
    state.street = key; state.lm = null; selectStreet(key);
    if (fly) { var b = L.latLngBounds([]); G.ids.forEach(function (id) { b.extend(L.geoJSON(LINES[id]).getBounds()); }); map.flyToBounds(b, { padding: [70, 70], maxZoom: 17.5, duration: 0.8 }); }
    var h = '<h2>' + esc(t.t) + '</h2>';
    if (!t.known) h += '<p class="pm-unk">Назва ' + PER_IN[state.period] + ' невідома; показано ' + (nameIn(p, 'now') ? 'сучасну' : 'без назви') + '.</p>';
    h += namesDl(p);
    var len = S.len || 0;
    if (len) h += '<dl class="pm-dl2"><dt>Довжина на плані</dt><dd>≈ ' + len.toLocaleString('uk-UA') + ' м</dd></dl>';
    var F = S.forms || {}, fk = Object.keys(F);
    if (fk.length) h += '<p class="pm-h2">Так вулицю записано в джерелах 1920–1930-х</p><ul class="pm-forms">' + fk.map(function (k) { return '<li><b>' + esc(k) + '</b> <span class="pm-how pm-how-' + F[k][0] + '">' + HOW[F[k][0]] + '</span><span class="pm-a">' + esc(F[k][1]) + '</span></li>'; }).join('') + '</ul>';
    if (S.note) h += '<p class="pm-note2">' + esc(S.note) + '</p>';
    h += addrLists(S);
    h += pressList(S.press, S.rap);
    if (!fk.length && !(S.firm || []).length && !(S.vot || []).length && !(S.press || []).length) h += '<p>Про цю вулицю на сайті поки немає ні адрес 1920–1930-х, ні згадок у пресі.</p>';
    if (p.old_note) h += '<p>' + esc(p.old_note[0].toUpperCase() + p.old_note.slice(1)) + '.</p>';
    if (p.jewish_note) h += '<p>План з пам\'яті: ' + esc(p.jewish_note) + '.</p>';
    h += '<p class="pm-small">Назви за періодами заповнено лише там, де їх відомо. Сучасну назву визначено за збігом з OpenStreetMap. Адреси на плані не ставимо в точку: номерів будинків 1930-х на плані немає, тому їх показано списком.</p>';
    openCard('Вулиця', h); writeURL();
}
function showBuilding(p) {
    var st = p.street && STREET[p.street];
    var h = '<h2>' + esc(p.special ? p.special : 'Будинок') + '</h2><dl>' +
        '<dt>Розмір</dt><dd>' + String(p.length_m).replace('.', ',') + ' × ' + String(p.width_m).replace('.', ',') + ' м</dd>' +
        '<dt>Площа</dt><dd>' + Math.round(p.area_m2) + ' м²</dd>' +
        '<dt>Походження</dt><dd>' + esc(ORIGIN[p.origin] || p.origin) + '</dd>';
    if (p.origin.indexOf('за аерофото') === 0 && p.confidence) {
        var m = /([\d.]+)\s*$/.exec(p.confidence || ''), v = m ? m[1].replace('.', ',') : '';
        h += '<dt>Перевірка</dt><dd>ймовірність даху: ' + esc(v) + '</dd>';
    }
    h += '</dl>';
    if (st && (st.now || st.pl || st.pre1919 || st.ussr)) h += '<p class="pm-h2">Вулиця поруч</p><p><a href="#" data-street="' + esc(st.now || st.id) + '">' + esc(streetTitle(st, state.period).t) + ' →</a></p>';
    if (p.origin.indexOf('за аерофото') === 0) h += '<p>Цей будинок не обведено на плані: його знайдено на аерофотознімку автоматично. Розмір і положення приблизні.</p>';
    if (p.origin === 'ескіз власника') h += '<p>Будинок або господарську будівлю позначено власником сайту на аерофотознімку. Розмір і положення приблизні.</p>';
    openCard(p.special ? (REL_RX.test(p.special) ? 'Храм' : 'Будівля') : 'Будинок', h);
}
function lmBody(k) {
    var M = X.lm[k] || {}, h = '';
    (M.facts || []).forEach(function (f) { h += '<p>' + esc(f.t) + (f.u ? ' <a class="pm-src" href="' + esc(f.u) + '" target="_blank" rel="noopener">' + esc(f.s || 'джерело') + '</a>' : '') + '</p>'; });
    if ((M.photos || []).length) h += '<p class="pm-h2">Фото в архіві сайту</p><div class="pm-ph">' + M.photos.map(function (p) {
        return '<a href="photo-archive.html?photo=' + encodeURIComponent(p.id) + '" title="' + esc(p.t) + '"><img src="' + esc(p.im) + '" alt="' + esc(p.t) + '" loading="lazy" width="96" height="72"><span>' + esc(p.t) + (p.d && !/^20/.test(p.d) && p.t.indexOf(p.d) < 0 ? ', ' + esc(p.d) : '') + '</span></a>'; }).join('') + '</div>';
    h += pressList(M.press, []);
    var links = (M.links || []).slice(); if (M.mapa) links.push(['Дубровиця на мапі «Міжвоєнний період»', M.mapa]);
    if (links.length) h += '<p class="pm-h2">На сайті</p><ul class="pm-links">' + links.map(function (l) { return '<li><a href="' + esc(l[1]) + '">' + esc(l[0]) + ' →</a></li>'; }).join('') + '</ul>';
    return h;
}
function showLandmark(k, fly) {
    var M = X.lm[k]; if (!M) return;
    state.lm = k; state.street = null; selectStreet(null);
    var h = '<h2>' + esc(M.t) + '</h2>';
    if (M.b && BLD[M.b]) { var p = BLD[M.b].feature.properties; h += '<dl><dt>На плані</dt><dd>' + Math.round(p.area_m2) + ' м², контур — з плану власника сайту</dd></dl>'; if (fly) map.flyTo(BLD[M.b].getBounds().getCenter(), Math.max(map.getZoom(), 17), { duration: 0.7 }); }
    if (k === 'rynok') h += lmBody(k) + addrLists(X.market || {}) + '<p class="pm-small">Адреси «Rynek, №» не ставимо в точку: як ішла нумерація довкола площі, невідомо.</p>';
    else h += lmBody(k);
    if (k === 'mist') h += '<p class="pm-small">На плані власника міст має 420 × 20 м. Торги 1937 року описують міст завдовжки 407,58 м з проїжджою частиною 6 м і двома тротуарами по 1 м.</p>';
    openCard(k === 'rynok' ? 'Площа' : (k === 'mist' || k === 'zaliznytsia') ? 'Об\'єкт' : 'Місце', h); writeURL();
}
function showPlace(p) {
    var nm = p.name || '';
    var k = /Костел/.test(nm) ? 'kostel' : /Різдва/.test(nm) ? 'rizdva' : /Миколаїв/.test(nm) ? 'mykolai' : null;
    if (k) { showLandmark(k); return; }
    openCard('Місце', '<h2>' + esc(nm) + '</h2>' + (p.note ? '<p>' + esc(p.note[0].toUpperCase() + p.note.slice(1)) + '.</p>' : '') + '<p>Контур — з плану власника сайту, накресленого за аерофотознімком.</p>' +
        (/єврейськ/.test(nm) ? '<p class="pm-h2">На сайті</p><ul class="pm-links"><li><a href="jewish-history.html">Єврейська спадщина →</a></li><li><a href="holokost.html">Голокост у Дубровиці →</a></li></ul>' : ''));
}
function showMemory(p) {
    openCard('План з пам\'яті', '<h2>' + esc(p.name) + '</h2><dl><dt>Довіра</dt><dd><span class="pm-conf">' + esc(p.confidence) + '</span></dd><dt>Джерело</dt><dd>' + esc(p.source) + '</dd></dl>' +
        (p.note ? '<p>' + esc(p.note[0].toUpperCase() + p.note.slice(1)) + '.</p>' : '') +
        '<p>План з пам\'яті схематичний і не має масштабу. Положення перенесено за розташуванням кварталів і перехресть, тому воно орієнтовне.</p>');
}
function showUnplaced(i) {
    var U = X.unplaced || [];
    if (i >= 0 && U[i]) {
        var u = U[i];
        openCard('Адреси', '<h2>' + esc(u.t) + '</h2><p class="pm-unk">Цієї вулиці на плані ще не знайдено: на сайті немає джерела, яке пов\'язало б її з теперішньою вулицею.</p>' +
            '<p class="pm-small">Як записано: ' + u.forms.map(esc).join('; ') + '</p>' + (u.note ? '<p class="pm-note2">' + esc(u.note) + '</p>' : '') + addrLists(u) + pressList(u.press, u.rap) +
            '<p><a href="#" data-unpl="-1">← усі вулиці без прив\'язки</a></p>');
        return;
    }
    openCard('Адреси', '<h2>Вулиці 1920–1930-х, яких ще немає на плані</h2><p>Ці назви трапляються в адресах торговельного реєстру, довідників і списку виборців 1938 року, але жодне джерело на сайті не каже, котра це вулиця сьогодні.</p><ul class="pm-links">' +
        U.map(function (u, j) { var n = (u.firm || []).length + (u.inst || []).length + (u.vot || []).length; return '<li><a href="#" data-unpl="' + j + '">' + esc(u.t) + '</a> <span class="pm-a">' + n + ' адрес</span></li>'; }).join('') + '</ul>');
}

/* ── шар «Адреси 1920–1930-х»: значок зі списком на кожній вулиці, без вигаданих точок ── */
var addrLayer = L.layerGroup();
function addrMarker(ll, n, title, fn) {
    var m = L.marker(ll, { pane: 'addr', keyboard: true, title: title + ': адрес — ' + n, icon: L.divIcon({ className: 'pm-adr', iconSize: [0, 0], html: '<span>' + catIc('list') + '<b>' + n + '</b></span>' }) });
    m.on('click', function (e) { L.DomEvent.stop(e); fn(); });
    if (HOVER) m.on('mouseover', function () { if (GROUP[title === 'Ринок' ? '' : m._key]) hoverStreet(m._key); }).on('mouseout', function () { hoverStreet(null); });
    return m;
}
(function buildAddr() {
    Object.keys(X.streets || {}).forEach(function (k) {
        var S = X.streets[k], n = (S.firm || []).length + (S.inst || []).length + (S.vot || []).length; if (!n || !GROUP[k]) return;
        var best = null;
        GROUP[k].ids.forEach(function (id) { var ll = L.GeoJSON.coordsToLatLngs(LINES[id].geometry.coordinates), len = 0; for (var i = 1; i < ll.length; i++) len += ll[i - 1].distanceTo(ll[i]); if (!best || len > best.len) best = { len: len, ll: ll }; });
        var c = best.ll, target = best.len * 0.3, acc = 0, pt = c[0];
        for (var i = 1; i < c.length; i++) { var d = c[i - 1].distanceTo(c[i]); if (acc + d >= target) { var t = (target - acc) / d; pt = L.latLng(c[i - 1].lat + (c[i].lat - c[i - 1].lat) * t, c[i - 1].lng + (c[i].lng - c[i - 1].lng) * t); break; } acc += d; }
        var m = addrMarker(pt, n, cleanName(k), function () { openStreet(k, false); }); m._key = k; addrLayer.addLayer(m);
    });
    var M = X.market || {}, nm = (M.firm || []).length + (M.inst || []).length + (M.vot || []).length;
    if (nm && MARKET_POLY) { var mb = L.geoJSON(MARKET_POLY).getBounds(); addrLayer.addLayer(addrMarker(L.latLng(mb.getNorth() - (mb.getNorth() - mb.getSouth()) * 0.18, mb.getCenter().lng), nm, 'Ринок', function () { showLandmark('rynok'); })); }
})();

/* ── пошук вулиці ── */
function norm(s) { return String(s || '').toLowerCase().replace(/^(вул\.|ul\.|пров\.|zauł\.)\s*/, '').replace(/[’'ʼ]/g, '').replace(/ł/g, 'l').normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
var IDX = [];
(X.search || []).forEach(function (s) { s[1].forEach(function (a) { IDX.push({ k: s[0], a: a, n: norm(a) }); }); });
Object.keys(GROUP).forEach(function (k) { var p = GROUP[k].p; ['pre1919', 'pl', 'ussr', 'now'].forEach(function (per) { var n = nameIn(p, per); if (n) { IDX.push({ k: k, a: n, n: norm(n) }); var pl = /\(([^)]+)\)$/.exec(n); if (pl) IDX.push({ k: k, a: pl[1], n: norm(pl[1]) }); } }); });
var sIn = $('pmSearch'), sList = $('pmSearchL'), sAct = -1, sRes = [];
function renderSearch() {
    var q = norm(sIn.value.trim()); sAct = -1;
    if (q.length < 2) { sList.hidden = true; sIn.setAttribute('aria-expanded', 'false'); return; }
    var seen = {};
    IDX.forEach(function (x) { if (!GROUP[x.k]) return; var i = x.n.indexOf(q); if (i < 0) return; var sc = (i === 0 ? 0 : 1) + (norm(x.k) === x.n ? 0 : 0.5); if (!seen[x.k] || seen[x.k].sc > sc) seen[x.k] = { k: x.k, a: x.a, sc: sc }; });
    sRes = Object.keys(seen).map(function (k) { return seen[k]; }).sort(function (a, b) { return a.sc - b.sc || a.k.localeCompare(b.k, 'uk'); }).slice(0, 8);
    sList.innerHTML = sRes.length ? sRes.map(function (r, i) { return '<li role="option" id="pmS' + i + '" data-i="' + i + '"><b>' + esc(cleanName(r.k)) + '</b>' + (norm(r.a) !== norm(r.k) ? '<span>' + esc(r.a) + '</span>' : '') + '</li>'; }).join('') : '<li class="is-none">Нічого не знайдено</li>';
    sList.hidden = false; sIn.setAttribute('aria-expanded', 'true');
}
function pickSearch(i) {
    var r = sRes[i]; if (!r) return;
    sIn.value = cleanName(r.k); sList.hidden = true; sIn.setAttribute('aria-expanded', 'false'); sIn.blur();
    if (window.innerWidth <= 860) { panel.classList.remove('is-open'); $('pmTog').setAttribute('aria-expanded', 'false'); }
    openStreet(r.k, true);
}
sIn.addEventListener('input', renderSearch);
sIn.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (!sRes.length) return; sAct = (sAct + (e.key === 'ArrowDown' ? 1 : -1) + sRes.length) % sRes.length; [].forEach.call(sList.children, function (li, i) { li.classList.toggle('is-act', i === sAct); }); sIn.setAttribute('aria-activedescendant', 'pmS' + sAct); }
    else if (e.key === 'Enter') { e.preventDefault(); pickSearch(sAct >= 0 ? sAct : 0); }
    else if (e.key === 'Escape') { sList.hidden = true; }
});
sList.addEventListener('mousedown', function (e) { var li = e.target.closest('[data-i]'); if (li) { e.preventDefault(); pickSearch(+li.getAttribute('data-i')); } });
sList.addEventListener('touchend', function (e) { var li = e.target.closest('[data-i]'); if (li) { e.preventDefault(); pickSearch(+li.getAttribute('data-i')); } });
sIn.addEventListener('blur', function () { setTimeout(function () { sList.hidden = true; }, 200); });

/* ── панель: періоди назв ── */
var seg = $('pmPeriods');
function setPeriod(per, store) {
    state.period = per;
    if (store) try { localStorage.setItem('pm-period2', per); } catch (e) {}
    seg.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.p === per ? 'true' : 'false'); });
    var n = countNamed(per), all = countNamed('now');
    $('pmPerNote').textContent = per === 'now' ? 'Сучасні назви ' + n + ' вулиць, що є на плані.' : 'Відомо ' + n + ' з ' + all + ' назв. Інші вулиці на мапі без підпису; сучасну назву видно при наведенні й у картці.';
    placeLabels();
    if (state.street && store) openStreet(state.street, false);
}
seg.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) setPeriod(b.dataset.p, true); });

/* мобільна панель */
var panel = $('pmPanel');
$('pmTog').addEventListener('click', function () { var o = panel.classList.toggle('is-open'); this.setAttribute('aria-expanded', o ? 'true' : 'false'); });

/* ── порівняння зі знімком: шторка ── */
var swipeEl = $('pmSwipe'), swipeOn = false, swipeX = 0.5;
function clipPhoto() {
    if (!map._loaded) return;
    var pane = map.getPane('photo'); if (!swipeOn) { pane.style.clip = ''; return; }
    var size = map.getSize(), nw = map.containerPointToLayerPoint([0, 0]), se = map.containerPointToLayerPoint(size), x = map.containerPointToLayerPoint([size.x * swipeX, 0]).x;
    pane.style.clip = 'rect(' + nw.y + 'px,' + se.x + 'px,' + se.y + 'px,' + x + 'px)';
    swipeEl.style.left = (size.x * swipeX) + 'px';
}
function swipeMin() { var pn = $('pmPanel'); if (!pn || window.innerWidth <= 860) return 0.03; return Math.min(0.6, (pn.getBoundingClientRect().right - mapEl.getBoundingClientRect().left + 24) / mapEl.clientWidth); }
function setSwipe(on) {
    if (on && !swipeOn) swipeX = (swipeMin() + 0.97) / 2;
    swipeOn = on; $('pmSwipeT').checked = on; swipeEl.hidden = !on; mapEl.classList.toggle('is-swipe', on);
    if (on) { if (!map.hasLayer(photo)) { var i = document.querySelector('[data-lay=photo]'); i.checked = true; i.dispatchEvent(new Event('change')); } photo.setOpacity(1); }
    else photo.setOpacity($('pmPhotoOp').value / 100);
    clipPhoto();
}

/* ── панель: шари ── */
var TOG = { buildings: LAY.buildings, plots: LAY.plots, fields: L.layerGroup([LAY.meadows, LAY.fields, LAY.trees]), water: LAY.water,
    rail: LAY.rail, memory: LAY.memory, ghetto: LAY.ghetto, religious: rel, addr: addrLayer };
document.querySelectorAll('[data-lay]').forEach(function (inp) {
    var k = inp.dataset.lay;
    function apply() {
        if (k === 'labels') { mapEl.classList.toggle('no-labels', !inp.checked); placeLabels(); return; }
        if (k === 'photo') { if (inp.checked) photo.addTo(map); else { map.removeLayer(photo); if (swipeOn) setSwipe(false); } $('pmPhotoR').hidden = !inp.checked; return; }
        if (k === 'osm') { if (inp.checked) osm.addTo(map); else map.removeLayer(osm); return; }
        if (k === 'markphoto') { markPhoto = inp.checked; bLayer.setStyle(bStyle); return; }
        var lay = TOG[k]; if (!lay) return;
        if (inp.checked) lay.addTo(map); else map.removeLayer(lay);
        restack();
        if (k === 'addr') placeLabels();
    }
    inp.addEventListener('change', apply); apply();
});
$('pmPhotoOp').addEventListener('input', function () { if (!swipeOn) photo.setOpacity(this.value / 100); $('pmPhotoV').textContent = this.value + '%'; });
$('pmUnpl').addEventListener('click', function () { showUnplaced(-1); if (window.innerWidth <= 860) { panel.classList.remove('is-open'); $('pmTog').setAttribute('aria-expanded', 'false'); } });
$('pmSwipeT').addEventListener('change', function () { setSwipe(this.checked); });
map.on('move zoom resize viewreset zoomend', clipPhoto);
(function () {
    var drag = false;
    function mv(e) { if (!drag) return; var r = mapEl.getBoundingClientRect(), x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left; swipeX = Math.max(swipeMin(), Math.min(0.97, x / r.width)); clipPhoto(); if (e.cancelable) e.preventDefault(); }
    function up() { if (drag) { drag = false; map.dragging.enable(); } }
    swipeEl.addEventListener('mousedown', function (e) { drag = true; map.dragging.disable(); e.stopPropagation(); e.preventDefault(); });
    swipeEl.addEventListener('touchstart', function (e) { drag = true; map.dragging.disable(); e.stopPropagation(); }, { passive: true });
    document.addEventListener('mousemove', mv); document.addEventListener('touchmove', mv, { passive: false });
    document.addEventListener('mouseup', up); document.addEventListener('touchend', up);
    swipeEl.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { swipeX = Math.max(swipeMin(), Math.min(0.97, swipeX + (e.key === 'ArrowLeft' ? -0.03 : 0.03))); clipPhoto(); e.preventDefault(); } });
    L.DomEvent.disableClickPropagation(swipeEl);
})();

/* ── стан в адресі сторінки: ?street=…, ?lm=…, ?z=&lat=&lng= ── */
var urlTimer = null, urlReady = false;
function writeURL() {
    if (!history.replaceState || !urlReady) return;
    clearTimeout(urlTimer);
    urlTimer = setTimeout(function () {
        var q = new URLSearchParams(location.search), c = map.getCenter();
        q.set('z', map.getZoom()); q.set('lat', c.lat.toFixed(5)); q.set('lng', c.lng.toFixed(5));
        if (state.street) q.set('street', state.street); else q.delete('street');
        if (state.lm) q.set('lm', state.lm); else q.delete('lm');
        history.replaceState(null, '', location.pathname + '?' + q.toString() + location.hash);
    }, 250);
}
map.on('moveend', writeURL);

/* ── старт ── */
var Q = new URLSearchParams(location.search);
(function () {
    var z = parseFloat(Q.get('z')), la = parseFloat(Q.get('lat')), ln = parseFloat(Q.get('lng'));
    if (isFinite(z) && isFinite(la) && isFinite(ln)) { map.setView([la, ln], Math.max(13, Math.min(19, z))); return; }
    var pr = panel && window.innerWidth > 860 ? panel.getBoundingClientRect().right - mapEl.getBoundingClientRect().left : 0;
    map.fitBounds([[51.5626, 26.5585], [51.5812, 26.5755]], { paddingTopLeft: [pr, 0], paddingBottomRight: [0, window.innerWidth <= 860 ? 110 : 0] });
})();
restack();
setPeriod(state.period, false);
updateScale();
(function () {
    var st = Q.get('street'), lm = Q.get('lm'), hasView = !!Q.get('z');
    if (st && GROUP[st]) openStreet(st, !hasView);
    else if (st) { var n = norm(st), h = IDX.filter(function (x) { return x.n === n && GROUP[x.k]; })[0]; if (h) openStreet(h.k, !hasView); }
    else if (lm && X.lm[lm]) showLandmark(lm, !hasView);
    urlReady = true;
})();
window.PM_MAP = map;
window.PM_API = { layers: { ownPlots: ownPlots, masses: masses, bLayer: bLayer }, setRelStyle: function (f, c, w) { REL_STYLE = { fillColor: f, color: c, weight: w }; bLayer.setStyle(bStyle); }, openStreet: openStreet, showLandmark: showLandmark, setSwipe: setSwipe, hoverStreet: hoverStreet, placeLabels: placeLabels, showUnplaced: showUnplaced };
})();
