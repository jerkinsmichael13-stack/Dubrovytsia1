/* Мапа 1929 року — зшиті аркуші WIG 1:100 000 і записи адресних книг 1929–1930 рр.
   Дані: mapa-1929-data.js (window.MAPA_1929). Плитки: mapa-1929/{z}/{x}/{y}.webp */
(function(){
'use strict';
var D = window.MAPA_1929;
if (!D || !window.L) return;
var M = D.map, P = D.places, G = D.groups, byId = {}, gById = {};
P.forEach(function(p){ byId[p.id] = p; });
G.forEach(function(g){ gById[g.id] = g; });

var $ = function(id){ return document.getElementById(id); };
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function fmt(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
function plural(n, a, b, c){ var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14)) ? b : c; }
function km(v){ return String(v).replace('.', ','); }
function villages(n){ return n + ' ' + plural(n, 'село', 'села', 'сіл'); }

/* ── Значки підприємств ── */
var ICON = {
    land:  '<path d="M3.5 10.5 12 4.5l8.5 6"/><path d="M5.8 10.5v8.5M9.6 10.5v8.5M14.4 10.5v8.5M18.2 10.5v8.5"/><path d="M3.5 19.5h17"/>',
    mill:  '<circle cx="12" cy="12" r="7.6"/><circle cx="12" cy="12" r="1.8"/><path d="M12 4.4v5.8M12 13.8v5.8M4.4 12h5.8M13.8 12h5.8M6.6 6.6l4.1 4.1M13.3 13.3l4.1 4.1M17.4 6.6l-4.1 4.1M10.7 13.3l-4.1 4.1"/>',
    wind:  '<path d="M9.4 21v-7.6L12 11.2l2.6 2.2V21z"/><path d="M12 11.2 5.6 4.8M12 11.2l6.4-6.4M12 11.2l-5 5M12 11.2l5 5"/><path d="M5.6 4.8 4.2 6.9l2.3 2.2M18.4 4.8l1.4 2.1-2.3 2.2"/>',
    smith: '<path d="M3 8.3h12.6c0 2.6 2.1 3.6 5.4 3.6v1.6h-7.1l1.3 3.4h2v2.3H6.8v-2.3h2l1.3-3.4H8.2C4.9 13.5 3 11.6 3 8.3z"/>',
    craft: '<path d="m14.2 4.6 5.2 5.2-2.1 2.1-5.2-5.2z"/><path d="m14.6 9.2-9.6 9.6 1.6 1.6 9.6-9.6"/><path d="m12.1 6.7-1.5-1.5 2.1-2.1 1.5 1.5"/>',
    shop:  '<path d="M4 9 5.5 4h13L20 9"/><path d="M4 9a2.67 2.67 0 0 0 5.33 0 2.67 2.67 0 0 0 5.34 0A2.67 2.67 0 0 0 20 9"/><path d="M5.5 11.6V20h13v-8.4"/><path d="M10 20v-4.6h4V20"/>',
    inn:   '<path d="M6 8h9v9.5A2.5 2.5 0 0 1 12.5 20h-4A2.5 2.5 0 0 1 6 17.5z"/><path d="M15 10.5h2a2 2 0 0 1 0 4h-2"/><path d="M9 3.5c0 1.5 1.2 1.5 1.2 3M12.3 3.5c0 1.5 1.2 1.5 1.2 3"/>',
    wood:  '<path d="M12 3 7.2 9.6h2.6L6 15.2h5v5.3h2v-5.3h5l-3.8-5.6h2.6z"/>',
    works: '<path d="M3.5 20.5V12l5 3v-3l5 3v-3l5 3V4h2.6v16.5z"/>',
    cattle:'<path d="M4 6.2c1.2 2 3.2 3.1 5.5 3.1h5c2.3 0 4.3-1.1 5.5-3.1"/><path d="M8 9.3v5.9a4 4 0 0 0 8 0V9.3"/><path d="M10.4 15.6h.01M13.6 15.6h.01"/>',
    fish:  '<path d="M3 12c3-4.5 8.5-5.6 12.6-3L20 5.6v12.8L15.6 15C11.5 17.6 6 16.5 3 12z"/><path d="M8.2 11h.01"/>',
    serv:  '<rect x="4.4" y="4.4" width="15.2" height="15.2" rx="3.2"/><path d="M12 8.2v7.6M8.2 12h7.6"/>'
};
function icon(g, cls){ return '<svg class="' + (cls || 'ic') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICON[g] + '</svg>'; }
var ORDER_G = G.map(function(g){ return g.id; });
function placeGroups(p){ return ORDER_G.filter(function(g){ return p.c && p.c[g]; }); }

var root = document.querySelector('.m');
var isMobile = function(){ return window.matchMedia('(max-width: 900px)').matches; };

/* ── Мапа ── */
var map = L.map('m-map', {
    crs: L.CRS.Simple, zoomControl: false, attributionControl: false,
    zoomSnap: .25, zoomDelta: .5, wheelPxPerZoomLevel: 110,
    minZoom: 0, maxZoom: M.zmax + 1, keyboard: true
});
function ll(x, y){ return map.unproject([x, y], M.zmax); }
function px(latlng){ return map.project(latlng, M.zmax); }
var FULL = L.latLngBounds(ll(0, M.H), ll(M.W, 0));
L.tileLayer('mapa-1929/{z}/{x}/{y}.webp', {
    tileSize: 256, minNativeZoom: M.zmin, maxNativeZoom: M.zmax, minZoom: 0, maxZoom: M.zmax + 1,
    bounds: FULL, noWrap: true, keepBuffer: 3
}).addTo(map);
map.setMaxBounds(FULL.pad(0.18));

D.sheets.forEach(function(s){
    L.polyline([ll(s.x0, s.y0), ll(s.x1, s.y0), ll(s.x1, s.y1), ll(s.x0, s.y1), ll(s.x0, s.y0)], { className: 'm-seam', interactive: false }).addTo(map);
});
var ms = M.missing;
L.rectangle(L.latLngBounds(ll(ms.x0, ms.y1), ll(ms.x1, ms.y0)), { className: 'm-missing', interactive: false }).addTo(map);
L.marker(ll((ms.x0 + ms.x1) / 2, (ms.y0 + ms.y1) / 2), {
    icon: L.divIcon({ className: 'm-note-l', html: '<b>Аркуш «' + esc(ms.uk) + '»</b>' + esc(ms.code) + '. Скану цього аркуша в нас немає.', iconSize: [240, 70], iconAnchor: [120, 35] }),
    interactive: false, keyboard: false
}).addTo(map);
L.marker(ll(byId.vysotsk.x, -36), {
    icon: L.divIcon({ className: 'm-note-l', html: '<b>Вище — аркуш «Городно»</b>Його в нас немає: Тумень і Городище поза мапою.', iconSize: [380, 46], iconAnchor: [190, 46] }),
    interactive: false, keyboard: false
}).addTo(map);

/* ── Позначки з підписами ── */
var TOWNS = { dubrovytsia: 1, vysotsk: 1, berezhnytsia: 1 };
function rank(p){ return TOWNS[p.id] ? 0 : (p.st === 'entry' ? 1 : (p.st === 'mention' ? 2 : 3)); }
function prio(p){ return rank(p) * 100000 - (p.pop || p.h || 0); }
function dotClass(p){ return 'pl-dot st-' + p.st + (TOWNS[p.id] ? ' town' : ''); }

var markers = {};
P.forEach(function(p){
    if (p.x == null) return;
    var gs = placeGroups(p);
    var CAP = 6, shown = gs.length > CAP ? gs.slice(0, CAP - 1) : gs;
    var ics = shown.map(function(g){ return '<i class="g-' + g + '">' + icon(g) + '</i>'; }).join('') +
        (gs.length > shown.length ? '<i class="pl-more">+' + (gs.length - shown.length) + '</i>' : '');
    var html = '<div class="pl r' + rank(p) + '" data-id="' + p.id + '">' +
        '<span class="' + dotClass(p) + '"></span>' +
        '<span class="pl-txt"><b class="pl-n">' + esc(p.id === 'rudnia-berezhnytsia' ? 'Рудня' : p.uk) + '</b>' +
        (ics ? '<span class="pl-ic">' + ics + '</span>' : '') +
        '<span class="pl-badge"></span></span></div>';
    var m = L.marker(ll(p.x, p.y), {
        icon: L.divIcon({ className: 'm-pl', html: html, iconSize: [0, 0], iconAnchor: [0, 0] }),
        keyboard: true, title: p.uk, riseOnHover: true, zIndexOffset: (4 - rank(p)) * 100
    }).addTo(map);
    m.bindTooltip(function(){ return peek(p); }, { direction: 'top', offset: [0, -14], className: 'm-peek', opacity: 1 });
    m.on('click', function(){ select(p.id, { from: 'map' }); });
    m.on('mouseover', function(){ hot(p.id, true); });
    m.on('mouseout', function(){ hot(p.id, false); });
    m.on('keypress', function(e){ if (e.originalEvent.key === 'Enter') select(p.id, { from: 'map' }); });
    markers[p.id] = m;
});
function plEl(id){ var m = markers[id], e = m && m.getElement(); return e && e.querySelector('.pl'); }

function peek(p){
    var line = [];
    if (p.pop) line.push(fmt(p.pop) + ' ' + plural(p.pop, 'мешканець', 'мешканці', 'мешканців'));
    if (p.h) line.push(fmt(p.h) + ' ' + plural(p.h, 'будинок', 'будинки', 'будинків') + ' на мапі');
    var gs = placeGroups(p);
    var rows = gs.map(function(g){ return '<li class="g-' + g + '">' + icon(g) + '<span>' + esc(gById[g].uk) + '</span><b>' + p.c[g] + '</b></li>'; }).join('');
    var st = p.st === 'entry' ? '' : (p.st === 'mention' ? '<p class="pk-st">Згадано в записі гміни</p>' : '<p class="pk-st">У адресних книгах немає</p>');
    return '<div class="pk"><p class="pk-n">' + esc(p.uk) + '</p>' + (line.length ? '<p class="pk-l">' + line.join(', ') + '</p>' : '') + st +
        (rows ? '<ul class="pk-g">' + rows + '</ul>' : '') + '<p class="pk-h">Натисніть, щоб відкрити картку</p></div>';
}

/* межі району */
var raionPts = P.filter(function(p){ return p.x != null && p.raion !== false; }).map(function(p){ return ll(p.x, p.y); });
var RAION = L.latLngBounds(raionPts);
function padFor(){
    if (isMobile()) return { tl: [20, 20], br: [20, 20] };
    var r = root.getBoundingClientRect(), pl = root.querySelector('.m-panel').getBoundingClientRect();
    var left = pl.right - r.left + 24;
    var right = root.classList.contains('has-drawer') ? 430 : 80;
    return { tl: [left, 40], br: [right, 40] };
}
function fit(b, opts){
    var pd = padFor();
    map.fitBounds(b, Object.assign({ paddingTopLeft: pd.tl, paddingBottomRight: pd.br, animate: !!(opts && opts.animate) }, opts || {}));
}
var fitZ = 0;
function setFitZoom(){
    var pd = padFor();
    fitZ = map.getBoundsZoom(RAION, false, L.point(pd.tl[0] + pd.br[0], pd.tl[1] + pd.br[1]));
    map.setMinZoom(Math.max(0, map.getBoundsZoom(FULL, false, L.point(40, 40)) - .5));
}

/* ── Розміщення підписів: без накладань ── */
var zl = 0;
function zoomLevel(){
    var d = map.getZoom() - fitZ;
    zl = d < .45 ? 0 : (d < 1.5 ? 1 : 2);
    root.classList.remove('zl-0', 'zl-1', 'zl-2');
    root.classList.add('zl-' + zl);
}
var raf = 0;
function schedulePlace(){ if (!raf) raf = requestAnimationFrame(function(){ raf = 0; placeLabels(); }); }
function wants(p){
    if (cur === p.id) return true;
    if (filt) return !!(p.c && p.c[filt]);
    if (zl === 0 && isMobile() && rank(p) === 3) return false;
    return true;
}
function placeLabels(){
    var size = map.getSize(), placed = [], dots = [];
    var list_ = P.filter(function(p){ return markers[p.id]; }).map(function(p){
        var pt = map.latLngToContainerPoint(ll(p.x, p.y));
        return { p: p, pt: pt, el: plEl(p.id) };
    }).filter(function(o){ return o.el && o.pt.x > -200 && o.pt.y > -80 && o.pt.x < size.x + 200 && o.pt.y < size.y + 80; });
    list_.forEach(function(o){ var r = o.p.st === 'absent' ? 4 : 7; dots.push({ x0: o.pt.x - r, y0: o.pt.y - r, x1: o.pt.x + r, y1: o.pt.y + r, id: o.p.id, rk: rank(o.p), dim: !!filt && !(o.p.c && o.p.c[filt]) }); });
    list_.sort(function(a, b){
        var sa = (cur === a.p.id ? -1e9 : 0) + (filt && a.p.c[filt] ? -1e6 - a.p.c[filt] * 1000 : 0) + prio(a.p);
        var sb = (cur === b.p.id ? -1e9 : 0) + (filt && b.p.c[filt] ? -1e6 - b.p.c[filt] * 1000 : 0) + prio(b.p);
        return sa - sb;
    });
    function hit(r, own, rk){
        for (var i = 0; i < placed.length; i++) { var q = placed[i]; if (r.x0 < q.x1 && r.x1 > q.x0 && r.y0 < q.y1 && r.y1 > q.y0) return true; }
        for (var j = 0; j < dots.length; j++) {
            var d = dots[j];
            if (d.id === own || d.dim || (d.rk > rk && rk < 2)) continue;
            if (r.x0 < d.x1 && r.x1 > d.x0 && r.y0 < d.y1 && r.y1 > d.y0) return true;
        }
        return false;
    }
    var cr = map.getContainer().getBoundingClientRect();
    map.getContainer().querySelectorAll('.m-note-l').forEach(function(n){
        var r = n.getBoundingClientRect();
        if (r.width) placed.push({ x0: r.left - cr.left, y0: r.top - cr.top, x1: r.right - cr.left, y1: r.bottom - cr.top });
    });
    var TRY = [[1, 0], [-1, 0], [1, -7], [1, 7], [-1, -7], [-1, 7], [1, -13], [1, 13], [-1, -13], [-1, 13]];
    list_.forEach(function(o){
        var el = o.el, txt = el.querySelector('.pl-txt');
        el.classList.remove('lh', 'left');
        txt.style.marginTop = '';
        if (!wants(o.p)) { el.classList.add('lh'); return; }
        var rk = rank(o.p), w = txt.offsetWidth, h = txt.offsetHeight, gap = 10, top = o.pt.y + txt.offsetTop;
        for (var i = 0; i < TRY.length; i++) {
            var side = TRY[i][0], dy = TRY[i][1];
            var box = side > 0
                ? { x0: o.pt.x + gap - 3, y0: top + dy - 2, x1: o.pt.x + gap + w + 3, y1: top + dy + h + 2 }
                : { x0: o.pt.x - gap - w - 3, y0: top + dy - 2, x1: o.pt.x - gap + 3, y1: top + dy + h + 2 };
            if (!hit(box, o.p.id, rk)) {
                placed.push(box);
                if (side < 0) el.classList.add('left');
                if (dy) txt.style.marginTop = dy + 'px';
                return;
            }
        }
        if (cur === o.p.id || rk === 0) placed.push({ x0: o.pt.x + gap - 3, y0: top - 2, x1: o.pt.x + gap + w + 3, y1: top + h + 2 });
        else el.classList.add('lh');
    });
}

function hot(id, on, fromList){
    var e = plEl(id), row = document.querySelectorAll('[data-pid="' + id + '"]');
    if (e) e.classList.toggle('is-hot', on);
    row.forEach(function(r){ r.classList.toggle('is-hot', on); });
    if (on) $('mHint').classList.add('is-off');
    if (fromList && markers[id] && cur !== id) { if (on) markers[id].openTooltip(); else markers[id].closeTooltip(); }
}

/* ── Стара мапа: приглушена / оригінал ── */
var soft = true;
function setSoft(v){
    soft = v; root.classList.toggle('soft', soft);
    var b = root.querySelector('[data-zoom="soft"]');
    if (b) { b.setAttribute('aria-pressed', String(!soft)); b.title = soft ? 'Показати мапу яскравіше' : 'Приглушити мапу'; }
}
setSoft(true);

/* ── Схема аркушів і масштаб ── */
var svg = $('mIndexSvg'), SC = 300 / M.W, NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs, parent){ var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
D.sheets.forEach(function(s){
    var g = el('g', { 'class': 'mi-cell', tabindex: '0', role: 'button', 'aria-label': 'Аркуш «' + s.uk + '», ' + s.year }, svg);
    var x = s.x0 * SC, y = s.y0 * SC, w = (s.x1 - s.x0) * SC, h = (s.y1 - s.y0) * SC;
    el('rect', { x: x + .5, y: y + .5, width: w - 1, height: h - 1, rx: 3 }, g);
    var t = el('text', { x: x + 7, y: y + 20 }, g); t.textContent = s.uk;
    var t2 = el('text', { x: x + 7, y: y + 33, 'class': 'y' }, g); t2.textContent = s.year;
    var go = function(){ fit(L.latLngBounds(ll(s.x0, s.y1), ll(s.x1, s.y0)), { animate: true }); };
    g.addEventListener('click', go);
    g.addEventListener('keydown', function(e){ if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
});
(function(){
    var g = el('g', { 'class': 'mi-miss' }, svg);
    el('rect', { x: ms.x0 * SC + .5, y: ms.y0 * SC + .5, width: (ms.x1 - ms.x0) * SC - 1, height: (ms.y1 - ms.y0) * SC - 1, rx: 3 }, g);
    var t = el('text', { x: ms.x0 * SC + 7, y: ms.y0 * SC + 20 }, g); t.textContent = ms.uk;
    var t2 = el('text', { x: ms.x0 * SC + 7, y: ms.y0 * SC + 33 }, g); t2.textContent = 'скану немає';
})();
var view = el('rect', { 'class': 'mi-view', rx: 2 }, svg);
function updIndex(){
    var b = map.getBounds(), a = px(b.getNorthWest()), c = px(b.getSouthEast());
    var x = Math.max(0, a.x) * SC, y = Math.max(0, a.y) * SC, x2 = Math.min(M.W, c.x) * SC, y2 = Math.min(M.H, c.y) * SC;
    view.setAttribute('x', x); view.setAttribute('y', y);
    view.setAttribute('width', Math.max(2, x2 - x)); view.setAttribute('height', Math.max(2, y2 - y));
    var pxKm = (M.K / 111.2) * Math.pow(2, map.getZoom() - M.zmax);
    var steps = [.25, .5, 1, 2, 5, 10, 20], k = steps[0];
    for (var i = 0; i < steps.length; i++) { if (steps[i] * pxKm <= 110) k = steps[i]; }
    var bar = $('mScale');
    bar.querySelector('i').style.width = Math.round(k * pxKm) + 'px';
    bar.querySelector('span').textContent = (k < 1 ? fmt(k * 1000) + ' м' : k + ' км');
}

/* ── Панель: «Що де було» ── */
var filt = null, cur = null;
var gl = $('mGroups');
function groupStats(g){
    var vs = P.filter(function(p){ return p.c && p.c[g]; }).sort(function(a, b){ return b.c[g] - a.c[g] || a.uk.localeCompare(b.uk, 'uk'); });
    var total = vs.reduce(function(s, p){ return s + p.c[g]; }, 0);
    return { vs: vs, total: total };
}
function renderGroups(){
    gl.innerHTML = G.map(function(g){
        var s = groupStats(g.id), on = filt === g.id;
        var h = '<div class="gr g-' + g.id + (on ? ' is-on' : '') + '">' +
            '<button type="button" class="gr-b" data-g="' + g.id + '" aria-expanded="' + on + '">' +
            '<span class="gr-ic">' + icon(g.id) + '</span>' +
            '<span class="gr-t"><b>' + esc(g.uk) + '</b><small>' + esc(g.sub) + '</small></span>' +
            '<span class="gr-n">' + villages(s.vs.length) + '</span></button>';
        if (on) {
            var max = s.vs.length ? s.vs[0].c[g.id] : 1;
            h += '<div class="gr-list">' + s.vs.map(function(p){
                return '<button type="button" class="gr-v" data-pid="' + p.id + '"><span class="gr-vn">' + esc(p.uk) + (p.off ? ' <em>поза мапою</em>' : '') + '</span>' +
                    '<span class="gr-bar"><i style="width:' + Math.max(6, Math.round(p.c[g.id] / max * 100)) + '%"></i></span><b>' + p.c[g.id] + '</b></button>';
            }).join('') + '</div>';
        }
        return h + '</div>';
    }).join('');
}
gl.addEventListener('click', function(e){
    var v = e.target.closest('.gr-v'); if (v) { select(v.getAttribute('data-pid'), { from: 'list' }); return; }
    var b = e.target.closest('.gr-b'); if (b) setFilter(b.getAttribute('data-g'));
});
gl.addEventListener('mouseover', function(e){ var v = e.target.closest('.gr-v'); if (v) hot(v.getAttribute('data-pid'), true, true); });
gl.addEventListener('mouseout', function(e){ var v = e.target.closest('.gr-v'); if (v) hot(v.getAttribute('data-pid'), false, true); });

function setFilter(id, opts){
    filt = (filt === id && !(opts && opts.force)) ? null : id;
    root.classList.toggle('has-filter', !!filt);
    root.setAttribute('data-filter', filt || '');
    var bounds = [];
    P.forEach(function(p){
        var e = plEl(p.id); if (!e) return;
        var n = filt && p.c ? (p.c[filt] || 0) : 0;
        e.classList.toggle('is-match', !!n);
        e.classList.toggle('is-dim', !!filt && !n);
        var bd = e.querySelector('.pl-badge');
        bd.innerHTML = n ? icon(filt) + '<b>' + n + '</b>' : '';
        bd.className = 'pl-badge' + (n ? ' g-' + filt : '');
        if (n && p.x != null) bounds.push(ll(p.x, p.y));
    });
    var bar = $('mFilter');
    if (filt) {
        $('mHint').classList.add('is-off');
        var s = groupStats(filt);
        $('mFilterIc').innerHTML = icon(filt);
        $('mFilterIc').className = 'mf-ic g-' + filt;
        $('mFilterName').textContent = gById[filt].uk;
        $('mFilterCount').textContent = villages(s.vs.length) + ', ' + s.total + ' ' + plural(s.total, 'запис', 'записи', 'записів');
        bar.classList.add('is-on');
        if (bounds.length > 1 && !(opts && opts.noFit)) fit(L.latLngBounds(bounds), { animate: true, maxZoom: fitZ + 1.25 });
        if (tab !== 'what') setTab('what');
    } else bar.classList.remove('is-on');
    renderGroups(); renderList();
    schedulePlace();
}
$('mFilterOff').addEventListener('click', function(){ if (filt) setFilter(filt); });

/* ── Панель: «Усі села» ── */
var LIST_GROUPS = [
    { id: 'Дубровиця', t: 'Гміна Дубровиця, Сарненський повіт' },
    { id: 'Висоцьк', t: 'Гміна Висоцьк, Столинський повіт' },
    { id: 'Любиковичі', t: 'Гміна Любиковичі, Сарненський повіт' },
    { id: 'other', t: 'Гміни Столин і Вичівка' },
    { id: 'absent', t: 'Яких у книгах немає' }
];
function groupOf(p){
    if (p.st === 'absent') return 'absent';
    if (p.gm === 'Столин' || p.gm === 'Вичівка') return 'other';
    return p.gm;
}
var ORDER = { entry: 0, mention: 1, absent: 2 };
var list = $('mList'), query = '';
function miniIcons(p){
    return placeGroups(p).map(function(g){ return '<i class="g-' + g + '">' + icon(g) + '</i>'; }).join('');
}
function renderList(){
    var q = query.trim().toLowerCase(), html = '', shown = 0;
    LIST_GROUPS.forEach(function(g){
        var items = P.filter(function(p){ return groupOf(p) === g.id && (!q || p.uk.toLowerCase().indexOf(q) !== -1); });
        if (!items.length) return;
        items.sort(function(a, b){ return (ORDER[a.st] - ORDER[b.st]) || ((TOWNS[b.id] ? 1 : 0) - (TOWNS[a.id] ? 1 : 0)) || a.uk.localeCompare(b.uk, 'uk'); });
        html += '<p class="m-group">' + esc(g.t) + '</p>';
        items.forEach(function(p){
            shown++;
            var dim = filt && !(p.c && p.c[filt]);
            var meta = p.off ? 'поза мапою' : (p.st === 'entry' ? (p.pop ? fmt(p.pop) : '') : (p.st === 'mention' ? 'згадано' : (p.h ? p.h + ' буд.' : '')));
            html += '<button type="button" class="m-row st-' + p.st + (dim ? ' is-dim' : '') + (cur === p.id ? ' is-active' : '') + '" data-pid="' + p.id + '">' +
                '<span class="' + dotClass(p) + '"></span><span class="m-row-n">' + esc(p.uk) + '</span>' +
                '<span class="m-row-ic">' + miniIcons(p) + '</span><span class="m-row-m">' + esc(meta) + '</span></button>';
        });
    });
    list.innerHTML = shown ? html : '<p class="m-empty">Такого села в списку немає.</p>';
}
list.addEventListener('click', function(e){ var b = e.target.closest('.m-row'); if (b) select(b.getAttribute('data-pid'), { from: 'list' }); });
list.addEventListener('mouseover', function(e){ var b = e.target.closest('.m-row'); if (b) hot(b.getAttribute('data-pid'), true, true); });
list.addEventListener('mouseout', function(e){ var b = e.target.closest('.m-row'); if (b) hot(b.getAttribute('data-pid'), false, true); });
$('mQuery').addEventListener('input', function(){ query = this.value; if (tab !== 'all') setTab('all'); renderList(); });
document.addEventListener('keydown', function(e){
    if (e.key === '/' && document.activeElement && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); $('mQuery').focus(); }
    if (e.key === 'Escape') { if (cur) close(); else if (filt) setFilter(filt); }
});

/* вкладки */
var tab = 'what';
function setTab(t){
    tab = t;
    root.querySelectorAll('.m-tabs button').forEach(function(b){ b.setAttribute('aria-selected', String(b.getAttribute('data-tab') === t)); });
    $('mGroups').hidden = t !== 'what';
    $('mWhatHint').hidden = t !== 'what';
    $('mList').hidden = t !== 'all';
    $('mLegend').hidden = t !== 'all';
}
root.querySelector('.m-tabs').addEventListener('click', function(e){ var b = e.target.closest('button'); if (b) setTab(b.getAttribute('data-tab')); });

/* ── Картка ── */
var drawer = $('mDrawer'), body = $('dBody'), orig = false;
function figs(p){
    var f = [];
    if (p.pop) f.push([fmt(p.pop), plural(p.pop, 'мешканець', 'мешканці', 'мешканців') + ' за адресною книгою']);
    if (p.h) f.push([fmt(p.h), plural(p.h, 'будинок', 'будинки', 'будинків') + ' на мапі']);
    if (p.km != null && p.stn) f.push([km(p.km), 'км до станції ' + p.stn]);
    if (!f.length) return '';
    return '<dl class="d-figs" style="--n:' + f.length + '">' + f.map(function(x){ return '<div><dd>' + x[0] + '</dd><dt>' + esc(x[1]) + '</dt></div>'; }).join('') + '</dl>';
}
function tiles(p, c){
    var gs = ORDER_G.filter(function(g){ return c[g]; });
    if (!gs.length) return '';
    return '<p class="d-h">Що тут було</p><div class="d-tiles">' + gs.map(function(g){
        return '<button type="button" class="d-tile g-' + g + (filt === g ? ' is-on' : '') + '" data-tile="' + g + '" title="Показати на мапі всі села, де є: ' + esc(gById[g].uk.toLowerCase()) + '">' +
            '<span class="d-tile-ic">' + icon(g) + '</span><b>' + c[g] + '</b><span>' + esc(gById[g].short || gById[g].uk) + '</span></button>';
    }).join('') + '</div>';
}
function then(p){
    var a = p.atlas;
    if (!a) return '';
    var people1798 = a.people || 0, people1929 = p.pop || 0, max = Math.max(people1798, people1929, 1);
    var row = function(year, val, txt, cls){
        return '<div class="d-then-r ' + cls + '"><b>' + year + '</b><span class="d-then-bar"><i style="width:' + (val ? Math.max(4, Math.round(val / max * 100)) : 0) + '%"></i></span><span class="d-then-t">' + txt + '</span></div>';
    };
    var t1 = [];
    if (a.kind === 'folwark' && !a.dvory) t1.push('фільварок');
    if (a.dvory) t1.push(a.dvory + ' ' + plural(a.dvory, 'двір', 'двори', 'дворів'));
    if (a.people) t1.push(fmt(a.people) + ' ' + plural(a.people, 'особа', 'особи', 'осіб'));
    var t2 = [];
    if (p.h) t2.push(fmt(p.h) + ' буд.');
    if (p.pop) t2.push(fmt(p.pop) + ' ' + plural(p.pop, 'мешканець', 'мешканці', 'мешканців'));
    return '<div class="d-then"><p class="d-h">Тоді й тепер: 1798 і 1920-ті</p>' +
        row('1798', people1798, t1.join(', ') || 'є на атласі', 'y1') +
        (t2.length ? row('1929', people1929, t2.join(', '), 'y2') : '') +
        '<div class="d-then-a"><a href="atlas-1798.html#' + esc(a.slug) + '">Атлас 1798 року' + ARROW + '</a>' +
        '<a href="poselennia.html?p=' + esc(a.slug) + '">Сторінка села' + ARROW + '</a></div></div>';
}
var ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>';
function nm(it){ return '<span class="pn" data-uk="' + esc(it.n) + '" data-o="' + esc(it.o) + '" title="' + esc(orig ? it.n : 'У книзі: ' + it.o) + '">' + esc(orig ? it.o : it.n) + '</span>'; }
function owners(list){
    if (!list || !list.length) return '';
    var max = Math.max.apply(null, list.map(function(o){ return o.ha || 0; }).concat([1]));
    return '<section class="d-sec g-land" id="sec-land"><h3 class="d-sec-h"><span class="d-sec-ic">' + icon('land') + '</span>Землевласники<small>' + list.length + '</small></h3>' +
        '<ul class="d-land">' + list.map(function(o){
            var parts = (o.parts || []).filter(function(x){ return x.w; }).map(function(x){ return esc(x.w) + ' — ' + fmt(x.ha); }).join(', ');
            return '<li><div class="d-land-t">' + nm(o) + '<b>' + (o.ha ? fmt(o.ha) + ' га' : '') + '</b></div>' +
                '<span class="d-land-bar"><i style="width:' + (o.ha ? Math.max(2, Math.round(o.ha / max * 100)) : 0) + '%"></i></span>' +
                (parts && (o.parts.length > 1 || o.parts[0].w !== '') ? '<small>' + parts + ' га</small>' : '') + '</li>';
        }).join('') + '</ul></section>';
}
function sections(biz, prefix){
    return (biz || []).map(function(b){
        var g = gById[b.g];
        return '<section class="d-sec g-' + b.g + '" id="' + prefix + b.g + '"><h3 class="d-sec-h"><span class="d-sec-ic">' + icon(b.g) + '</span>' + esc(g.uk) + '<small>' + b.it.length + '</small></h3>' +
            '<ul class="d-ppl">' + b.it.map(function(it){
                return '<li>' + nm(it) + '<span class="d-what">' + esc(it.d) + (it.t ? '<em title="Цей рядок є лише у виданні ' + it.t + ' року">лише ' + it.t + '</em>' : '') + '</span></li>';
            }).join('') + '</ul></section>';
    }).join('');
}
function counts(biz, own){
    var c = {};
    (biz || []).forEach(function(b){ c[b.g] = b.it.length; });
    if (own && own.length) c.land = own.length;
    return c;
}
function sources(p){
    if (!p.src || !p.src.length) return '';
    return '<p class="d-src">Джерело: ' + p.src.map(function(s){
        return 'Адресна книга Польщі ' + s.ed + (s.page ? ', с. ' + s.page : '') + ' (<a href="' + esc(s.url) + '" target="_blank" rel="noopener">скан ' + s.scan + '</a>)';
    }).join('; ') + '.</p>';
}
function edLabel(p){
    var eds = (p.src || []).map(function(s){ return s.ed; });
    if (eds.indexOf(1929) !== -1 && eds.indexOf(1930) !== -1) return 'Адресні книги 1929 і 1930 років';
    if (eds.length) return 'Адресна книга ' + eds[0] + ' року';
    return '';
}
function namesSwitch(){
    return '<div class="d-names" role="group" aria-label="Як писати імена"><span>Імена:</span>' +
        '<button type="button" data-orig="0" aria-pressed="' + !orig + '">українською</button>' +
        '<button type="button" data-orig="1" aria-pressed="' + orig + '">як у книзі</button></div>';
}
function card(p){
    var h = '<h2 class="d-name" tabindex="-1">' + esc(p.uk) + '</h2>';
    var hasPeople = (p.biz && p.biz.length) || (p.own && p.own.length) || (p.village && ((p.village.biz || []).length || (p.village.own || []).length));
    if (p.st === 'entry') {
        h += '<p class="d-adm">' + esc(p.adm) + '</p>';
        if (p.off) h += '<p class="d-off">' + (p.id === 'richytsia'
            ? 'Де саме лежала Річиця, з книги не видно. На наших аркушах її немає, а серед сіл колишнього Дубровицького району вона не значиться.'
            : 'Село лежить на північ від краю наших аркушів, на аркуші «Городно», якого в нас немає.') + '</p>';
        h += figs(p);
        if (p.extra) h += '<p class="d-extra">' + esc(p.extra) + '</p>';
        h += tiles(p, p.c);
        h += then(p);
        if (hasPeople) h += namesSwitch();
        h += owners(p.own) + sections(p.biz, 'sec-');
        if (p.village) {
            var v = p.village;
            h += '<div class="d-village"><h3 class="d-sub">' + esc(v.t) + '</h3>' +
                '<p class="d-subp">' + esc(v.note) + (v.pop ? ' ' + fmt(v.pop) + ' ' + plural(v.pop, 'мешканець', 'мешканці', 'мешканців') + '.' : '') + '</p>' +
                owners(v.own) + sections(v.biz, 'secv-') + '</div>';
        }
        if (p.note) h += '<p class="d-note">' + esc(p.note) + '</p>';
        h += sources(p);
    } else if (p.st === 'mention') {
        h += '<p class="d-adm">Гміна ' + esc(p.gm) + '. Окремого запису в адресних книгах немає.</p>';
        h += figs(p);
        h += '<p class="d-lead">' + esc(p.note) + '</p>';
        h += tiles(p, counts(p.biz));
        h += then(p);
        if (p.biz && p.biz.length) h += namesSwitch() + sections(p.biz, 'sec-');
        var parent = byId[p.gm === 'Висоцьк' ? 'vysotsk' : 'dubrovytsia'];
        h += '<p class="d-src">Джерело: запис ' + (p.gm === 'Висоцьк' ? 'гміни Висоцьк' : 'села й гміни Дубровиця') + ' в адресній книзі 1929 року. <a href="#' + parent.id + '" data-go="' + parent.id + '">Відкрити картку: ' + esc(parent.uk) + '</a></p>';
    } else {
        h += '<p class="d-adm">У адресних книгах 1929–1930 років цього села немає.</p>';
        h += figs(p);
        h += '<p class="d-lead">Книга записувала лише села, де були ремісники, крамниці, млини чи великі маєтки. Про це село в ній нічого немає, але на мапі воно є' + (p.h ? ': ' + p.h + ' ' + plural(p.h, 'будинок', 'будинки', 'будинків') + '.' : '.') + '</p>';
        h += then(p);
    }
    return h;
}
function whereLine(p){
    var t = p.st === 'entry' ? edLabel(p) : (p.st === 'mention' ? 'Згадано в записі гміни' : 'Немає в адресних книгах');
    return '<span class="' + dotClass(p) + '"></span>' + esc(t);
}
body.addEventListener('click', function(e){
    var t = e.target.closest('[data-tile]');
    if (t) {
        var g = t.getAttribute('data-tile');
        var sec = body.querySelector('#sec-' + g) || body.querySelector('#secv-' + g);
        if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
        setFilter(g, { force: true, noFit: true });
        body.querySelectorAll('.d-tile').forEach(function(x){ x.classList.toggle('is-on', x === t); });
        return;
    }
    var o = e.target.closest('[data-orig]');
    if (o) {
        orig = o.getAttribute('data-orig') === '1';
        body.querySelectorAll('.d-names button').forEach(function(b){ b.setAttribute('aria-pressed', String((b.getAttribute('data-orig') === '1') === orig)); });
        body.querySelectorAll('.pn').forEach(function(s){ s.textContent = orig ? s.getAttribute('data-o') : s.getAttribute('data-uk'); s.title = orig ? s.getAttribute('data-uk') : 'У книзі: ' + s.getAttribute('data-o'); });
        return;
    }
    var g2 = e.target.closest('[data-go]');
    if (g2) { e.preventDefault(); select(g2.getAttribute('data-go'), { from: 'card' }); }
});

function flyTo(p){
    if (p.x == null) return;
    var z = Math.max(map.getZoom(), Math.min(fitZ + 1.75, M.zmax - .5));
    var target = map.project(ll(p.x, p.y), z);
    if (!isMobile()) {
        var r = root.getBoundingClientRect(), pl = root.querySelector('.m-panel').getBoundingClientRect();
        var leftEdge = pl.right - r.left, rightEdge = r.width - 430;
        target = target.subtract([(leftEdge + rightEdge) / 2 - r.width / 2, 0]);
    }
    map.flyTo(map.unproject(target, z), z, { duration: .7 });
}
function select(id, opts){
    var p = byId[id];
    if (!p) return;
    if (cur && cur !== id) { var pe = plEl(cur); if (pe) pe.classList.remove('is-sel'); }
    cur = id;
    $('mHint').classList.add('is-off');
    $('dWhere').innerHTML = whereLine(p);
    body.innerHTML = card(p);
    body.scrollTop = 0;
    body.classList.remove('is-in'); void body.offsetWidth; body.classList.add('is-in');
    root.classList.add('has-drawer');
    var e = plEl(id); if (e) e.classList.add('is-sel');
    document.querySelectorAll('[data-pid].is-active').forEach(function(r){ r.classList.remove('is-active'); });
    document.querySelectorAll('[data-pid="' + id + '"]').forEach(function(r){ r.classList.add('is-active'); if (opts && opts.from === 'map') r.scrollIntoView({ block: 'nearest' }); });
    Object.keys(markers).forEach(function(k){ markers[k].closeTooltip(); });
    if (!(opts && opts.noFly)) flyTo(p);
    if (history.replaceState) history.replaceState(null, '', '#' + id);
    if (isMobile() && opts && opts.from !== 'hash') drawer.scrollIntoView({ behavior: 'smooth', block: 'start' });
    else if (opts && opts.from === 'list') { var n = body.querySelector('.d-name'); if (n) n.focus({ preventScroll: true }); }
    schedulePlace();
}
function close(){
    if (!cur) return;
    var e = plEl(cur); if (e) e.classList.remove('is-sel');
    document.querySelectorAll('[data-pid].is-active').forEach(function(r){ r.classList.remove('is-active'); });
    cur = null;
    root.classList.remove('has-drawer');
    if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
    schedulePlace();
}
$('dClose').addEventListener('click', close);

/* ── Інструменти ── */
root.querySelector('.m-zoom').addEventListener('click', function(e){
    var b = e.target.closest('button'); if (!b) return;
    var z = b.getAttribute('data-zoom');
    if (z === 'in') map.zoomIn();
    else if (z === 'out') map.zoomOut();
    else if (z === 'raion') fit(RAION, { animate: true });
    else if (z === 'all') fit(FULL, { animate: true });
    else if (z === 'soft') setSoft(!soft);
});
map.on('movestart', function(){ root.classList.add('is-moving'); });
map.on('moveend', function(){ root.classList.remove('is-moving'); updIndex(); schedulePlace(); });
map.on('zoomend', function(){ zoomLevel(); updIndex(); schedulePlace(); });

/* ── Аркуші в розділі § 1 ── */
var cs = $('cSheets');
if (cs) {
    cs.innerHTML = D.sheets.map(function(s){
        return '<button type="button" class="c-sheet" data-sheet="' + s.id + '"><img src="mapa-1929-arkush-' + s.id + '.jpg" alt="" width="400" height="321" loading="lazy" decoding="async">' +
            '<b>' + esc(s.uk) + '</b><span>' + esc(s.pl) + ', ' + esc(s.code) + '. Видання ' + s.year + ' року.</span></button>';
    }).join('');
    cs.addEventListener('click', function(e){
        var b = e.target.closest('.c-sheet'); if (!b) return;
        var s = D.sheets.filter(function(x){ return x.id === b.getAttribute('data-sheet'); })[0];
        document.getElementById('mapa').scrollIntoView({ behavior: 'smooth' });
        setTimeout(function(){ fit(L.latLngBounds(ll(s.x0, s.y1), ll(s.x1, s.y0)), { animate: true }); }, 400);
    });
}

/* ── Ключ значків у § 3 ── */
var ck = $('cKeys');
if (ck) ck.innerHTML = G.map(function(g){ return '<div class="c-key g-' + g.id + '"><i>' + icon(g.id) + '</i><div><b>' + esc(g.uk) + '</b><span>' + esc(g.sub) + '</span></div></div>'; }).join('');

/* ── Лічильники ── */
var entries = P.filter(function(p){ return p.st === 'entry'; });
$('cEntries').textContent = entries.length;
$('cOnMap').textContent = P.filter(function(p){ return p.x != null; }).length;
var fE = $('fEntries'); if (fE) fE.textContent = entries.length;
var fP = $('fPeople');
if (fP) {
    var n = 0;
    entries.forEach(function(p){
        n += (p.own || []).length + ((p.village || {}).own || []).length;
        (p.biz || []).concat((p.village || {}).biz || []).forEach(function(b){ n += b.it.length; });
    });
    fP.textContent = fmt(n);
}

/* ── Старт ── */
renderGroups();
renderList();
setTab('what');
setFitZoom();
fit(RAION);
zoomLevel();
updIndex();
setTimeout(placeLabels, 60);
window.addEventListener('resize', function(){ setFitZoom(); zoomLevel(); schedulePlace(); });
var h0 = decodeURIComponent(location.hash.replace('#', ''));
if (h0 && byId[h0]) setTimeout(function(){ select(h0, { from: 'hash' }); }, 200);
window.addEventListener('hashchange', function(){
    var k = decodeURIComponent(location.hash.replace('#', ''));
    if (k && byId[k] && k !== cur) select(k, { from: 'hash' });
});
if (document.fonts && document.fonts.ready) document.fonts.ready.then(schedulePlace);
})();
