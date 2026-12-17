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
    L.geoJSON(D.frame_inner, { pane: 'neat', renderer: R.neat, interactive: false, style: { color: '#4a3a28', weight: 0.9, fill: false } }),
    L.geoJSON(D.frame_ticks, { pane: 'neat', renderer: R.neat, interactive: false, style: { stroke: false, fillColor: '#3a2c1c', fillOpacity: 0.85 } })
]).addTo(map);

function gj(data, opt) { return L.geoJSON(data, opt); }

/* ── шари ── */
var LAY = {};
LAY.fields = gj(D.fields, { pane: 'ground', renderer: R.ground, interactive: false,
    style: function (f) { return { fillColor: furrowPattern(f.properties.furrow), fillOpacity: 1, color: '#b49a62', weight: 0.6, opacity: 0.8 }; } });
LAY.meadows = gj(D.meadows, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: 'url(#pmMeadow)', fillOpacity: 0.95, stroke: false } });
var ownPlots = gj(D.plots, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: '#f1e8d4', fillOpacity: 0.85, color: '#9a8662', weight: 0.7, opacity: 0.9 } });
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
    onEachFeature: function (f, l) { l.on('click', function (e) { L.DomEvent.stop(e); openCard('Місце', '<h2>' + esc(f.properties.name) + '</h2>' + (f.properties.note ? '<p>' + esc(f.properties.note[0].toUpperCase() + f.properties.note.slice(1)) + '.</p>' : '') + '<p>Контур — з плану власника сайту, накресленого за аерофотознімком.</p>'); }); }
});
var water = gj(D.water, { pane: 'ground', renderer: R.ground, interactive: false,
    style: { fillColor: '#a7bfc9', fillOpacity: 1, color: '#4b7084', weight: 1.2 } });
var ripples = gj(D.ripples, { pane: 'ground', renderer: R.ground, interactive: false,
    style: function (f) { return { color: '#6c91a4', weight: 0.6, opacity: [0.75, 0.5, 0.3][f.properties.k] || 0.3, fill: false }; } });
var bridges = L.layerGroup([gj(D.bridges, { pane: 'rail', renderer: R.rail, interactive: false, style: { fillColor: '#e3cf97', fillOpacity: 1, stroke: false } }),
    gj(D.parapets, { pane: 'rail', renderer: R.rail, interactive: false, style: { color: '#3d2e1e', weight: 2, lineCap: 'butt' } })]);
LAY.water = L.layerGroup([water, ripples, bridges]);
var mound = gj(D.mound, { pane: 'ground', renderer: R.ground, interactive: false,
    style: function (f) { return f.geometry.type === 'Polygon' ? { fillColor: 'url(#pmHill)', fillOpacity: 1, color: '#5d4529', weight: 1.4 } : { color: '#7a5f3c', weight: 0.8, opacity: 0.75 - f.properties.ring * 0.18, fill: false, dashArray: '2 2.5' }; } });
LAY.water.addLayer(mound);
LAY.trees = gj(D.deco, { pane: 'decor', renderer: R.decor, interactive: false,
    style: function (f) { return { stroke: false, fillColor: f.properties.c, fillOpacity: 1 }; } });
/* порядок у шарі «ground» — як у файлі власника: луки внизу, над ними поля, далі ділянки, храми й кладовища, вода, гора.
   Leaflet ставить шар нагору щоразу, коли його вмикають, тож після кожного перемикання порядок відновлюється. */
var GROUND_ORDER = [LAY.meadows, LAY.fields, ownPlots, masses, gardens, parcels, null, water, ripples, mound];
function restack() {
    GROUND_ORDER.forEach(function (l) { if (l && map.hasLayer(l)) l.bringToFront(); });
}

/* вулиці: одне об'єднане тіло — обвідка з обох боків і чисті перехрестя; польові дороги — тонші, під вулицями */
var roads = L.layerGroup([
    L.geoJSON(D.fieldpaths, { pane: 'roads', renderer: R.roads, interactive: false, style: { color: '#a38d66', weight: 0.8, fillColor: '#f3e9d0', fillOpacity: 1, lineJoin: 'round' } }),
    L.geoJSON(D.streets, { pane: 'roads', renderer: R.roads, interactive: false, style: { color: '#4a3826', weight: 1.4, fillColor: '#fcf7ea', fillOpacity: 1, lineJoin: 'round' } }),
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
    return { fillColor: '#b9694d', fillOpacity: 1, color: markPhoto && photo ? '#e6c35c' : '#4a2618', weight: markPhoto && photo ? 1.6 : 0.7, dashArray: markPhoto && photo ? '3 2' : null };
}
var bShadow = gj(D.buildings, { pane: 'bshadow', renderer: R.bshadow, interactive: false, style: { stroke: false, fillColor: '#3b2614', fillOpacity: 0.28 } });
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

/* ══ Підписи: текст уздовж згладженої осі вулиці (SVG textPath), без зіткнень ══ */
var labHost = L.DomUtil.create('div', 'pm-labs', map.getPane('labels'));
var mcv = document.createElement('canvas').getContext('2d');
function cleanName(n) { return n.replace(/^вул\.\s*/, '').replace(/\s*\(.*\)$/, '').replace(/ вулиця$/, ''); }
function baseFs(z) { return z < 14.5 ? 0 : z < 15.25 ? 9.5 : z < 16 ? 10.5 : z < 16.75 ? 12 : z < 17.5 ? 13.5 : z < 18.25 ? 16 : 19; }
var CLS_K = { main: 1.18, ordinary: 1.0, lane: 0.9, road: 0.95 };
var CLS_MIN = { main: 11, ordinary: 10, lane: 9.5, road: 9.5 };   // Cormorant дрібніше ~10 пкс уже погано читається
function textW(t, fs, ls, italic) { mcv.font = (italic ? 'italic ' : '') + '600 ' + fs + 'px "Cormorant Garamond", Georgia, serif'; return mcv.measureText(t).width + ls * fs * (t.length - 1); }
function chaikinPts(p) { if (p.length < 3) return p; var q = [p[0]]; for (var i = 0; i < p.length - 1; i++) { q.push(p[i].multiplyBy(0.75).add(p[i + 1].multiplyBy(0.25)), p[i].multiplyBy(0.25).add(p[i + 1].multiplyBy(0.75))); } q.push(p[p.length - 1]); return q; }
function cum(p) { var c = [0]; for (var i = 1; i < p.length; i++) c.push(c[i - 1] + p[i].distanceTo(p[i - 1])); return c; }
function at(p, c, s) { for (var i = 1; i < p.length; i++) if (c[i] >= s) { var t = (s - c[i - 1]) / ((c[i] - c[i - 1]) || 1); return p[i - 1].add(p[i].subtract(p[i - 1]).multiplyBy(t)); } return p[p.length - 1]; }
function sub(p, c, s0, s1) { var out = [at(p, c, s0)]; for (var i = 1; i < p.length - 1; i++) if (c[i] > s0 && c[i] < s1) out.push(p[i]); out.push(at(p, c, s1)); return out; }
function maxTurn(pts) { var m = 0, a0 = null; for (var i = 1; i < pts.length; i++) { var d = pts[i].subtract(pts[i - 1]); if (d.x * d.x + d.y * d.y < 1) continue; var a = Math.atan2(d.y, d.x); if (a0 !== null) { var t = Math.abs(((a - a0 + 3 * Math.PI) % (2 * Math.PI)) - Math.PI); m = Math.max(m, t); } else a0 = a; } return m; }
function pathD(pts) { return 'M' + pts.map(function (q) { return q.x.toFixed(1) + ' ' + q.y.toFixed(1); }).join('L'); }
var placedBoxes = [];
function hits(samples, r) { return samples.some(function (s) { return placedBoxes.some(function (b) { return Math.abs(s.x - b.x) < r + b.r && Math.abs(s.y - b.y) < r + b.r; }); }); }
function pathLabel(pts, text, fs, ls, cls, rect, maxTurnRad, repeatGap, out, idp, italic) {
    var p = chaikinPts(chaikinPts(pts)), c = cum(p), L = c[c.length - 1];
    var need = textW(text, fs, ls, italic) + fs * 1.2; if (L < need) return 0;
    var vis = [];
    for (var s = need / 2; s <= L - need / 2; s += Math.max(8, fs)) {
        var w = sub(p, c, s - need / 2, s + need / 2);
        if (!w.every(function (q) { return q.x > rect[0] && q.x < rect[2] && q.y > rect[1] && q.y < rect[3]; })) continue;
        if (maxTurn(w) > maxTurnRad) continue;
        vis.push({ s: s, w: w });
    }
    if (!vis.length) return 0;
    var mid = (vis[0].s + vis[vis.length - 1].s) / 2;
    vis.sort(function (a, b) { return Math.abs(a.s - mid) - Math.abs(b.s - mid); });
    var used = [], n = 0;
    for (var k = 0; k < vis.length; k++) {
        var v = vis[k];
        if (used.some(function (u) { return Math.abs(u - v.s) < repeatGap; })) continue;
        var samp = [], cc = cum(v.w), tl = cc[cc.length - 1];
        for (var t = 0; t <= tl; t += fs * 0.6) samp.push(at(v.w, cc, t));
        if (hits(samp, fs * 0.6)) continue;
        samp.forEach(function (q) { placedBoxes.push({ x: q.x, y: q.y, r: fs * 0.55 }); });
        var w2 = v.w; if (w2[w2.length - 1].x < w2[0].x) w2 = w2.slice().reverse();
        var id = idp + '_' + out.n++;
        out.s += '<path id="' + id + '" d="' + pathD(w2) + '"/>' +
            '<text class="' + cls + '" style="font-size:' + fs.toFixed(1) + 'px;letter-spacing:' + (ls * fs).toFixed(2) + 'px" dy="' + (fs * 0.34).toFixed(1) + '"><textPath href="#' + id + '" startOffset="50%" text-anchor="middle">' + esc(text) + '</textPath></text>';
        used.push(v.s); n++;
        if (!repeatGap) break;
    }
    return n;
}
var bldBoxes = [];
function collectBldBoxes(rect) {
    bldBoxes = [];
    var b = map.getBounds().pad(0.1);
    (D.buildings.features || []).concat(D.halls.features || [], D.bridges.features || []).forEach(function (f) {
        var bb = f._bb; if (!bb) { bb = f._bb = L.geoJSON(f).getBounds(); }
        if (!b.intersects(bb)) return;
        var a = map.latLngToContainerPoint(bb.getNorthWest()), c = map.latLngToContainerPoint(bb.getSouthEast());
        bldBoxes.push([a.x, a.y, c.x, c.y]);
    });
}
function bldOverlap(x0, y0, x1, y1) {
    var s = 0;
    for (var i = 0; i < bldBoxes.length; i++) { var q = bldBoxes[i]; var w = Math.min(x1, q[2]) - Math.max(x0, q[0]), h = Math.min(y1, q[3]) - Math.max(y0, q[1]); if (w > 0 && h > 0) s += w * h; }
    return s;
}
function pointLabel(pt0, text, fs, cls, rect, out, italic, ls, beside) {
    var w = textW(text, fs, ls || 0, italic), h = fs;
    // кандидати: на місці, а для підписів будівель — також поруч (над, під, праворуч, ліворуч), щоб не лягати на дах
    var cands = [[0, 0]];
    if (beside === 'sq') { var dy0 = h * 0.9, dx0 = w * 0.22; cands = [[0, 0], [dx0, 0], [-dx0, 0], [0, -dy0], [0, dy0], [dx0, -dy0], [dx0, dy0], [-dx0, -dy0], [-dx0, dy0], [0, -2 * dy0], [0, 2 * dy0]]; }
    else if (beside) { var dy = h * 1.25 + 4, dx = w / 2 + 10; cands = [[0, 0], [0, -dy], [0, dy], [dx, 0], [-dx, 0], [dx * 0.8, -dy], [-dx * 0.8, -dy], [dx * 0.8, dy], [-dx * 0.8, dy], [0, -2 * dy], [0, 2 * dy],
        [dx * 1.3, 0], [-dx * 1.3, 0], [dx * 0.5, -1.6 * dy], [-dx * 0.5, -1.6 * dy], [dx * 0.5, 1.6 * dy], [-dx * 0.5, 1.6 * dy], [0, -3 * dy], [0, 3 * dy]]; }
    var best = null;
    for (var k = 0; k < cands.length; k++) {
        var pt = L.point(pt0.x + cands[k][0], pt0.y + cands[k][1]);
        if (pt.x - w / 2 < rect[0] || pt.x + w / 2 > rect[2] || pt.y - h < rect[1] || pt.y + h > rect[3]) continue;
        var smp = []; for (var x = -w / 2; x <= w / 2; x += fs * 0.7) smp.push(L.point(pt.x + x, pt.y));
        if (hits(smp, fs * 0.6)) continue;
        var sc = beside ? bldOverlap(pt.x - w / 2 - 2, pt.y - h * 0.55, pt.x + w / 2 + 2, pt.y + h * 0.45) + k * 2 : 0;
        if (!best || sc < best.sc) best = { sc: sc, pt: pt, samp: smp };
        if (sc === 0) break;
    }
    if (!best) return;
    var pt = best.pt, samp = best.samp;
    samp.forEach(function (q) { placedBoxes.push({ x: q.x, y: q.y, r: fs * 0.6 }); });
    out.s += '<text class="' + cls + '" x="' + pt.x.toFixed(1) + '" y="' + pt.y.toFixed(1) + '" text-anchor="middle" dy="' + (fs * 0.34).toFixed(1) + '" style="font-size:' + fs.toFixed(1) + 'px' + (ls ? ';letter-spacing:' + (ls * fs).toFixed(2) + 'px' : '') + '">' + esc(text) + '</text>';
}
var LM_MINZ = { square: 16, rel: 15.75, mound: 15.25, cem: 15.5, bld: 16.25 };
function placeLabels() {
    var z = map.getZoom(), size = map.getSize(), fs0 = baseFs(z);
    var tl = map.containerPointToLayerPoint([0, 0]); L.DomUtil.setPosition(labHost, tl);
    var padL = 14, panel = $('pmPanel');
    if (panel && window.innerWidth > 860) padL = panel.getBoundingClientRect().right - mapEl.getBoundingClientRect().left + 10;
    var padB = 12;
    if (panel && window.innerWidth <= 860) padB = Math.max(12, mapEl.getBoundingClientRect().bottom - panel.getBoundingClientRect().top + 8);   // нижня шторка на телефоні
    var rect = [padL, 12, size.x - (window.innerWidth <= 860 ? 12 : 70), size.y - padB];
    var cart = document.querySelector('.pm-cart');
    placedBoxes = [];
    if (cart) { var r = cart.getBoundingClientRect(), m = mapEl.getBoundingClientRect(); for (var x = r.left; x < r.right; x += 20) for (var y = r.top; y < r.bottom; y += 20) placedBoxes.push({ x: x - m.left, y: y - m.top, r: 12 }); }
    collectBldBoxes(rect);
    var out = { s: '', n: 0 };
    // 1) місця й орієнтири (курсив)
    (D.landmarks || []).forEach(function (m) {
        if (z < (LM_MINZ[m.k] || 16)) return;
        var big = m.k === 'square' ? 1.5 : m.k === 'rel' || m.k === 'cem' || m.k === 'bld' ? 1.12 : 1.15;
        var pt = map.latLngToContainerPoint([m.lat, m.lng]);
        pointLabel(pt, m.t, Math.max(12, (fs0 || 11) * big), 'pm-pl' + (m.k === 'square' ? ' pm-pl-sq' : ''), rect, out, true, m.k === 'square' ? 0.3 : 0.02, m.k === 'square' ? 'sq' : m.k !== 'mound');
    });
    // 2) річка — уздовж русла, не на мостах
    (D.bridges.features || []).forEach(function (f) {
        var cs = f.geometry.coordinates[0], a = map.latLngToContainerPoint([cs[0][1], cs[0][0]]), b = map.latLngToContainerPoint([cs[1][1], cs[1][0]]);
        var c = map.latLngToContainerPoint([cs[2][1], cs[2][0]]), d = map.latLngToContainerPoint([cs[3][1], cs[3][0]]);
        var p0 = a.add(d).divideBy(2), p1 = b.add(c).divideBy(2), n = Math.max(2, Math.ceil(p0.distanceTo(p1) / 10)), r = Math.max(8, a.distanceTo(d) / 2 + 6);
        for (var i = 0; i <= n; i++) placedBoxes.push({ x: p0.x + (p1.x - p0.x) * i / n, y: p0.y + (p1.y - p0.y) * i / n, r: r });
    });
    if (z >= 13.75) (D.river_line.features || []).forEach(function (f) {
        var pts = f.geometry.coordinates.map(function (c) { return map.latLngToContainerPoint([c[1], c[0]]); });
        pathLabel(pts, 'Горинь', Math.max(15, (fs0 || 12) * 1.55), 0.42, 'pm-river', rect, 0.6, 900, out, 'rv', true);
    });
    // 3) вулиці — одна назва на вигляд, на довгих — повтор
    if (fs0) {
        var groups = {};
        (D.street_lines.features || []).forEach(function (f) {
            if (z < 15.25 && f.properties.cls !== 'main') return;
            var n = nameIn(f.properties, state.period); if (!n) return; n = cleanName(n);
            (groups[n] = groups[n] || { cls: f.properties.cls, lines: [] }).lines.push(f.geometry.coordinates);
            if (f.properties.cls === 'main') groups[n].cls = 'main';
        });
        Object.keys(groups).sort(function (a, b) { var o = { main: 0, ordinary: 1, road: 2, lane: 3 }; return (o[groups[a].cls] || 4) - (o[groups[b].cls] || 4); }).forEach(function (n) {
            var g = groups[n], fs = Math.max((CLS_MIN[g.cls] || 10) / 0.82, fs0 * (CLS_K[g.cls] || 1)), txt = n.toUpperCase();
            var lines = g.lines.map(function (cs) { return cs.map(function (c) { return map.latLngToContainerPoint([c[1], c[0]]); }); });
            lines.sort(function (a, b) { return cum(b).pop() - cum(a).pop(); });
            var placed = 0, gap = Math.max(700, fs * 45), before = placedBoxes.length;
            for (var i = 0; i < lines.length && placed < 2; i++) {
                var mark = out.s.length, nb = placedBoxes.length;
                var got = pathLabel(lines[i], txt, fs * 0.82, 0.16, 'pm-st pm-st-' + g.cls, rect, 0.42, gap, out, 'st' + i + n.length, false);
                if (got && placed) {   // друга мітка тієї самої назви — лише далеко від першої
                    var p0 = placedBoxes[before], p1 = placedBoxes[nb];
                    if (p0 && p1 && Math.hypot(p0.x - p1.x, p0.y - p1.y) < gap) { out.s = out.s.slice(0, mark); placedBoxes.length = nb; got = 0; }
                }
                placed += got;
            }
        });
    }
    labHost.innerHTML = '<svg class="pm-labsvg" width="' + size.x + '" height="' + size.y + '"><defs></defs>' + out.s + '</svg>';
}
function buildLabels() { placeLabels(); }
map.on('moveend zoomend resize', placeLabels);
map.on('zoomstart', function () { labHost.style.visibility = 'hidden'; });
map.on('zoomend', function () { labHost.style.visibility = ''; });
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
function openCard(kind, html) { $('pmCardK').textContent = kind; $('pmCardB').innerHTML = html; card.classList.add('is-open'); card.setAttribute('aria-hidden', 'false'); card.inert = false; }
function closeCard() { card.classList.remove('is-open'); card.setAttribute('aria-hidden', 'true'); card.inert = true; }   // прихована картка не ловить фокус клавіатури
card.inert = true;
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
    openCard(p.special ? (/(Костел|церква|Церква|синагога|каплиця)/.test(p.special) ? 'Храм' : 'Будівля') : 'Будинок', h);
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
    buildings: LAY.buildings, plots: LAY.plots, fields: L.layerGroup([LAY.meadows, LAY.fields, LAY.trees]), water: LAY.water,
    rail: LAY.rail, memory: LAY.memory, ghetto: LAY.ghetto, religious: rel
};
GROUND_ORDER[6] = rel;
document.querySelectorAll('[data-lay]').forEach(function (inp) {
    var k = inp.dataset.lay;
    function apply() {
        if (k === 'labels') { mapEl.classList.toggle('no-labels', !inp.checked); return; }
        if (k === 'photo') { if (inp.checked) photo.addTo(map); else map.removeLayer(photo); $('pmPhotoR').hidden = !inp.checked; return; }
        if (k === 'osm') { if (inp.checked) osm.addTo(map); else map.removeLayer(osm); return; }
        if (k === 'markphoto') { markPhoto = inp.checked; bLayer.setStyle(bStyle); return; }
        var lay = TOG[k]; if (!lay) return;
        if (inp.checked) lay.addTo(map); else map.removeLayer(lay);
        restack();
    }
    inp.addEventListener('change', apply); apply();
});
$('pmPhotoOp').addEventListener('input', function () { photo.setOpacity(this.value / 100); $('pmPhotoV').textContent = this.value + '%'; });

/* мобільна панель */
var panel = $('pmPanel');
$('pmTog').addEventListener('click', function () { var o = panel.classList.toggle('is-open'); this.setAttribute('aria-expanded', o ? 'true' : 'false'); });

/* ── старт ── */
(function () {
    var pr = panel && window.innerWidth > 860 ? panel.getBoundingClientRect().right - mapEl.getBoundingClientRect().left : 0;
    map.fitBounds([[51.5626, 26.5585], [51.5812, 26.5755]], { paddingTopLeft: [pr, 0], paddingBottomRight: [0, window.innerWidth <= 860 ? 110 : 0] });
})();
restack();   // шари додано до появи мапи, тож порядок виставляємо вже після першого вигляду
setPeriod(state.period);
onZoom();
window.PM_MAP = map;
})();
