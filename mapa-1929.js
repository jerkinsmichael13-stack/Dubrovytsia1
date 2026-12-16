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
var NB = ' ';
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function fmt(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, NB); }
function plural(n, a, b, c){ var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14)) ? b : c; }
function km(v){ return String(v).replace('.', ','); }
function villages(n){ return n + NB + plural(n, 'село', 'села', 'сіл'); }
function records(n){ return fmt(n) + NB + plural(n, 'запис', 'записи', 'записів'); }
function people(n){ return fmt(n) + NB + plural(n, 'мешканець', 'мешканці', 'мешканців'); }
function cap(s){ return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
var TR = { 'а': 'a', 'б': 'b', 'в': 'w', 'г': 'h', 'ґ': 'g', 'д': 'd', 'е': 'e', 'є': 'je', 'ж': 'z', 'з': 'z', 'и': 'y', 'і': 'i', 'ї': 'ji', 'й': 'j', 'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'ch', 'ц': 'c', 'ч': 'cz', 'ш': 'sz', 'щ': 'szcz', 'ь': '', 'ю': 'ju', 'я': 'ja', 'ы': 'y', 'э': 'e', 'ё': 'jo' };
function latin(s){ return String(s || '').toLowerCase().replace(/[а-яіїєґё]/g, function(ch){ return TR[ch] != null ? TR[ch] : ch; }); }
function norm(s){ return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ł/g, 'l').replace(/[’'ʼ]/g, ''); }
var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var COARSE = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
var collator = window.Intl && Intl.Collator ? new Intl.Collator('uk') : null;
function cmp(a, b){ return collator ? collator.compare(a, b) : a.localeCompare(b, 'uk'); }

/* ── Значки занять ── */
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
    serv:  '<rect x="4.4" y="4.4" width="15.2" height="15.2" rx="3.2"/><path d="M12 8.2v7.6M8.2 12h7.6"/>',
    /* шари міжвоєнного періоду */
    census:'<circle cx="8.5" cy="7.5" r="2.8"/><path d="M3.5 19v-1.6a4.4 4.4 0 0 1 4.4-4.4h1.2a4.4 4.4 0 0 1 4.4 4.4V19"/><circle cx="16.6" cy="8.6" r="2.3"/><path d="M15.2 13.2h1.6a3.8 3.8 0 0 1 3.8 3.8V19"/>',
    schools:'<path d="M3 9.5 12 5l9 4.5-9 4.5z"/><path d="M6.8 11.4v4.4c1.4 1.5 3.2 2.2 5.2 2.2s3.8-.7 5.2-2.2v-4.4"/><path d="M21 9.5v5"/>',
    firms: '<path d="M6 3.5h9l3.5 3.5v13.5H6z"/><path d="M14.5 3.5V7.5h4"/><path d="M9 11.5h6.5M9 14.5h6.5M9 17.5h4"/>',
    polls: '<path d="M4.5 11.5h15v9h-15z"/><path d="M8.5 11.5V5.2l6-1.7 1.5 8"/><path d="M8.5 15.5h7"/>',
    books: '<path d="M4.5 5.5c2.8-1 5.3-.8 7.5.8v13c-2.2-1.6-4.7-1.8-7.5-.8z"/><path d="M19.5 5.5c-2.8-1-5.3-.8-7.5.8v13c2.2-1.6 4.7-1.8 7.5-.8z"/>',
    voters:'<path d="M5 4.5h14v15H5z"/><path d="M8.5 8.5h7M8.5 12h7M8.5 15.5h4.5"/>',
    press: '<path d="M4 5.5h12.5v13.2a1.8 1.8 0 0 0 1.8 1.8H6a2 2 0 0 1-2-2z"/><path d="M16.5 9h3.5v9.7a1.8 1.8 0 0 1-3.6 0"/><path d="M7 9h6.5M7 12.2h6.5M7 15.4h4"/>',
    photo: '<path d="M4 8.2h3.2l1.6-2.4h6.4l1.6 2.4H20v10.5H4z"/><circle cx="12" cy="13.1" r="3.1"/>',
    event: '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>',
    guide: '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><path d="M9.5 10h5"/>'
};
function icon(g, cls){ return '<svg class="' + (cls || 'ic') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICON[g] + '</svg>'; }
var ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>';
var ORDER_G = G.map(function(g){ return g.id; });
function placeGroups(p){ return ORDER_G.filter(function(g){ return p.c && p.c[g]; }); }
function byCount(p){ return placeGroups(p).sort(function(a, b){ return p.c[b] - p.c[a] || ORDER_G.indexOf(a) - ORDER_G.indexOf(b); }); }
function popYear(p){ var e = (p.src || []).map(function(s){ return s.ed; }); return e.indexOf(1929) !== -1 || !e.length ? 1929 : 1930; }

/* ══ Шари міжвоєнного періоду (mapa-1929-layers.js) ══ */
var LY = window.MAPA_LAYERS || {};
['census', 'schools', 'firms', 'voters', 'press', 'photos'].forEach(function(k){ LY[k] = LY[k] || {}; LY[k].p = LY[k].p || {}; });
LY.polls = LY.polls || { d: [] }; LY.events = LY.events || []; LY.guide = LY.guide || {}; LY.notes = LY.notes || {}; LY.parish = LY.parish || { p: {} };
LY.voters.sur = LY.voters.sur || {};
var Y0 = 1921, Y1 = 1939;
var REL = [['римо-католики', 'c-rk'], ['православні', 'c-pr'], ['євангелісти', 'c-ot'], ['інші християни', 'c-ot'], ['юдеї', 'c-jd'], ['інші віри', 'c-ot'], ['не вказано', 'c-ot']];
var NAT = [['польська', 'c-rk'], ['білоруська', 'c-by'], ['русинська', 'c-pr'], ['тутешня', 'c-tu'], ['німецька', 'c-ot'], ['єврейська', 'c-jd'], ['інша', 'c-ot'], ['не вказано', 'c-ot']];
var LAYERS = [
    { id: 'census', y: '1921', t: 'Перепис', long: 'Перепис 1921 року', sub: 'Скільки людей жило в селі й якої вони були віри.', u: ['мешканець', 'мешканці', 'мешканців'], max: 3000, R: 22 },
    { id: 'schools', y: '1925', t: 'Школи', long: 'Загальні школи 1925 року', sub: 'Де були школи і скільки дітей до них записали.', u: ['учень', 'учні', 'учнів'], max: 452, R: 17 },
    { id: 'firms', y: '1926–39', t: 'Реєстр фірм', long: 'Торговельний реєстр 1926–1939', sub: 'Крамниці, млини, тартаки й промисли, вписані до реєстру суду.', u: ['запис', 'записи', 'записів'], max: 240, R: 19 },
    { id: 'polls', y: '1928', t: 'Вибори', long: 'Вибори до Сейму 1928 року', sub: 'Виборчі обводи Сарненського повіту: де голосували села.', u: ['обвід', 'обводи', 'обводів'] },
    { id: 'books', y: '1929', t: 'Адресні книги', long: 'Адресні книги 1929–1930', sub: 'Землевласники, ремісники, крамниці й млини в довідниках.', u: ['запис', 'записи', 'записів'] },
    { id: 'voters', y: '1938', t: 'Виборці', long: 'Списки виборців 1938 року', sub: 'Дорослі мешканці поіменно: рік народження, заняття, адреса.', u: ['виборець', 'виборці', 'виборців'], max: 3000, R: 22 },
    { id: 'press', y: '1921–39', t: 'Преса й фото', long: 'Преса й фото 1921–1939', sub: 'Статті з газет і світлини з архіву, прив’язані до місць.', u: ['матеріал', 'матеріали', 'матеріалів'], max: 150, R: 19 }
];
var lyById = {}; LAYERS.forEach(function(l){ lyById[l.id] = l; });
var layer = 'census', YEAR = null;

function cen(p){ return LY.census.p[p.id] || null; }
/* село Дубровиця — окреме поселення біля містечка: на мапі рахуємо тільки містечко */
function cenMain(p){
    var c = cen(p); if (!c) return null;
    var T = 0, rel = [0, 0, 0, 0, 0, 0, 0], ok = true;
    c.rows.forEach(function(r){
        if (r.lab === 'Село Дубровиця') return;
        T += r.T;
        if (r.rel) r.rel.forEach(function(v, i){ rel[i] += v; }); else ok = false;
    });
    return { T: T, rel: ok ? rel : null };
}
function pollsOf(p){ return LY.polls.d.filter(function(d){ return d.seat === p.id || d.v.indexOf(p.id) !== -1; }); }
function seatOf(p){ return LY.polls.d.filter(function(d){ return d.seat === p.id; }); }
function firmsOf(p, y){ var f = LY.firms.p[p.id] || []; return y ? f.filter(function(x){ return x.y === y; }) : f; }
function pressOf(p, y){ var f = LY.press.p[p.id] || []; return y ? f.filter(function(x){ return x.y === y; }) : f; }
function photosOf(p, y){ var f = LY.photos.p[p.id] || []; return y ? f.filter(function(x){ return x.yy === y; }) : f; }
function eventsOf(p){ return LY.events.filter(function(e){ return e.p.indexOf(p.id) !== -1; }); }
function val(p, id){
    id = id || layer;
    if (id === 'census') { var c = cenMain(p); return c && c.T ? c.T : null; }
    if (id === 'schools') { var s = LY.schools.p[p.id]; return s ? s.pupils : null; }
    if (id === 'firms') { var n = firmsOf(p, YEAR).length; return n || null; }
    if (id === 'polls') { return pollsOf(p).length ? 1 : null; }
    if (id === 'books') { return p.st !== 'absent' ? (p.n || 0) : null; }
    if (id === 'voters') { var v = LY.voters.p[p.id]; return v ? v.n : null; }
    if (id === 'press') { var k = pressOf(p, YEAR).length + photosOf(p, YEAR).length; return k || null; }
    return null;
}
function hasData(p){
    if (p.st !== 'absent') return true;
    return LAYERS.some(function(l){ return l.id !== 'books' && val(p, l.id) != null; }) || !!(LY.guide[p.id] || LY.parish.p[p.id] || eventsOf(p).length);
}
/* кола трохи менші, коли мапа віддалена, і трохи більші при наближенні */
function zk(){ return Math.max(.62, Math.min(1.3, Math.pow(2, (map.getZoom() - 2.97) * .6))); }
function vizR(p){
    var l = lyById[layer], v = val(p);
    if (v == null || !l.max) return 0;
    return Math.max(4.5, l.R * zk() * Math.sqrt(Math.min(v, l.max * 1.6) / l.max));
}
/* кільце з частками віри для перепису */
function donut(r, parts, total){
    var w = Math.max(3, r * .5), rm = r - w / 2, C = 2 * Math.PI * rm, acc = 0, s = '';
    parts.forEach(function(x, i){
        if (!x) return;
        var f = x / total;
        s += '<circle class="' + REL[i][1] + '" r="' + rm.toFixed(2) + '" cx="0" cy="0" stroke-width="' + w.toFixed(2) + '" stroke-dasharray="' + (f * C).toFixed(2) + ' ' + C.toFixed(2) + '" stroke-dashoffset="' + (-acc * C).toFixed(2) + '"/>';
        acc += f;
    });
    var d = (r + 2) * 2;
    return '<svg class="pl-donut" width="' + d + '" height="' + d + '" viewBox="' + (-r - 2) + ' ' + (-r - 2) + ' ' + d + ' ' + d + '" aria-hidden="true"><circle class="pl-donut-bg" r="' + (r + .6).toFixed(2) + '"/><g transform="rotate(-90)">' + s + '</g></svg>';
}
function vizHtml(p){
    var r = vizR(p);
    if (layer === 'polls') {
        if (seatOf(p).length) return '<span class="pl-seat">' + icon('polls') + '</span>';
        return pollsOf(p).length ? '<span class="pl-memb"></span>' : '';
    }
    if (!r) return '';
    if (layer === 'census') {
        var c = cenMain(p);
        if (c.rel) return donut(r, c.rel, c.T);
    }
    return '<span class="pl-circ" style="--d:' + (r * 2).toFixed(1) + 'px"></span>';
}
function badgeFor(p){
    var v = val(p);
    if (v == null) return '';
    if (layer === 'polls') {
        var ss = seatOf(p);
        return ss.length ? '№' + NB + ss.map(function(d){ return d.no; }).join(', ') : '';
    }
    return fmt(v);
}
function nWord(n, id){ var l = lyById[id || layer]; return fmt(n) + NB + plural(n, l.u[0], l.u[1], l.u[2]); }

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
L.marker(ll(ms.x0 + 60, ms.y0 + 60), {
    icon: L.divIcon({ className: 'm-note-l tl', html: '<b>Аркуш «' + esc(ms.uk) + '»</b>' + esc(ms.code) + '. Скану цього аркуша в нас немає.', iconSize: [230, 70], iconAnchor: [0, 0] }),
    interactive: false, keyboard: false
}).addTo(map);
var noteN = L.marker(ll(byId.vysotsk.x, -36), {
    icon: L.divIcon({ className: 'm-note-l ct m-note-go', html: '<b>Вище — аркуш «Городно»</b>Його в нас немає: <a href="#tumen" data-go="tumen">↑ Тумень</a> і <a href="#horodyshche" data-go="horodyshche">↑ Городище</a> поза мапою.', iconSize: [380, 46], iconAnchor: [190, 46] }),
    interactive: true, keyboard: false
}).addTo(map);
function noteGo(){ var el = noteN.getElement(); if (el) el.addEventListener('click', function(e){ var a = e.target.closest('[data-go]'); if (a) { e.preventDefault(); e.stopPropagation(); select(a.getAttribute('data-go'), { from: 'list' }); } }); }
if (noteN.getElement()) noteGo(); else noteN.once('add', noteGo);

/* ── Позначки з підписами ── */
var TOWNS = { dubrovytsia: 1, vysotsk: 1, berezhnytsia: 1 };
function rank(p){ return TOWNS[p.id] ? 0 : (p.st === 'entry' ? 1 : (p.st === 'mention' ? 2 : 3)); }
function prio(p){ return rank(p) * 100000 - (p.n || 0) * 10 - (p.pop || 0) / 1000; }
function dotClass(p){ return 'pl-dot st-' + p.st + (TOWNS[p.id] ? ' town' : ''); }
/* розмір позначки залежить від кількості записів у книзі */
function dotSize(p){
    if (p.st === 'absent') return 7;
    var s = 5 + 1.7 * Math.log2((p.n || 0) + 1);
    if (p.st === 'mention') s = Math.max(9, s);
    if (TOWNS[p.id]) s = Math.max(15, s);
    return Math.round(Math.max(7, s));
}
function stWord(p){ return TOWNS[p.id] ? 'містечко' : 'село'; }

var markers = {};
P.forEach(function(p){
    if (p.x == null) return;
    var gs = byCount(p);
    var CAP = 6, shown = gs.length > CAP ? gs.slice(0, CAP - 1) : gs;
    var ics = shown.map(function(g){ return '<i class="g-' + g + '">' + icon(g) + '</i>'; }).join('') +
        (gs.length > shown.length ? '<i class="pl-more">+' + (gs.length - shown.length) + '</i>' : '');
    var s = dotSize(p);
    var html = '<div class="pl r' + rank(p) + '" data-id="' + p.id + '" style="--r:' + (s / 2) + 'px">' +
        '<span class="pl-viz"></span>' +
        '<span class="' + dotClass(p) + '" style="--s:' + s + 'px"></span>' +
        '<span class="pl-txt"><b class="pl-n">' + esc(p.uk) + '</b>' +
        (ics ? '<span class="pl-ic">' + ics + '</span>' : '') +
        '<span class="pl-badge"></span></span></div>';
    var m = L.marker(ll(p.x, p.y), {
        icon: L.divIcon({ className: 'm-pl', html: html, iconSize: [0, 0], iconAnchor: [0, 0] }),
        keyboard: false, riseOnHover: true, zIndexOffset: (4 - rank(p)) * 100
    }).addTo(map);
    var el = m.getElement();
    if (el) el.setAttribute('aria-label', p.uk + ', ' + stWord(p) + (p.n ? ', ' + records(p.n) : ''));
    m.bindTooltip(function(){ return peek(p); }, { direction: 'top', offset: [0, -14], className: 'm-peek', opacity: 1 });
    m.on('click', function(){ select(p.id, { from: 'map' }); });
    m.on('mouseover', function(){ aimTip(p.id); hot(p.id, true); });
    m.on('mouseout', function(){ hot(p.id, false); });
    markers[p.id] = m;
});
function plEl(id){ var m = markers[id], e = m && m.getElement(); return e && e.querySelector('.pl'); }
function onTop(id, on){ var m = markers[id], e = m && m.getElement(); if (e) e.classList.toggle('on-top', on); }

/* підказка не повинна ховатися за верхнім краєм мапи */
function aimTip(id){
    var m = markers[id]; if (!m) return;
    var t = m.getTooltip(), pt = map.latLngToContainerPoint(m.getLatLng());
    var right = Math.min(drawerLeft(), map.getSize().x) - (isMobile() ? 0 : 170);
    if (pt.x > right - 150) { t.options.direction = 'left'; t.options.offset = [-14, 0]; }
    else if (pt.x < panelRight() + 150) { t.options.direction = 'right'; t.options.offset = [14, 0]; }
    else if (pt.y < 300) { t.options.direction = 'bottom'; t.options.offset = [0, 14]; }
    else { t.options.direction = 'top'; t.options.offset = [0, -14]; }
    if (m.isTooltipOpen()) t.update();
}

function landHa(p){ return p.ha ? fmt(p.ha) + NB + 'га' : ''; }
function bookPeek(p){
    var lines = [];
    if (p.pop) lines.push(people(p.pop) + ' — число перепису 1921 року, повторене в книзі');
    var st = p.st === 'entry' ? '' : (p.st === 'mention' ? '<p class="pk-st">Згадано в записі гміни</p>' : '<p class="pk-st">В адресних книгах немає</p>');
    var gs = byCount(p), top = gs.slice(0, 5);
    var rows = top.map(function(g){
        var v = g === 'land' && p.ha ? landHa(p) : p.c[g];
        return '<li class="g-' + g + '">' + icon(g) + '<span>' + esc(gById[g].uk) + '</span><b>' + v + '</b></li>';
    }).join('');
    var more = gs.length > top.length ? '<p class="pk-more">ще ' + (gs.length - top.length) + NB + plural(gs.length - top.length, 'група', 'групи', 'груп') + ' — у картці</p>' : '';
    return (lines.length ? '<p class="pk-l">' + lines.join('<br>') + '</p>' : '') + st +
        (rows ? '<p class="pk-k">Записів у книзі</p><ul class="pk-g">' + rows + '</ul>' + more : '');
}
function relBar(rel, T, cls){
    var PAL = cls === 'nat' ? NAT : REL;
    return '<span class="pk-bar">' + rel.map(function(v, i){ return v ? '<i class="' + PAL[i][1] + '" style="width:' + (v / T * 100).toFixed(2) + '%"></i>' : ''; }).join('') + '</span>';
}
function topParts(arr, T, PAL, k){
    return arr.map(function(v, i){ return [v, i]; }).filter(function(x){ return x[0]; }).sort(function(a, b){ return b[0] - a[0]; }).slice(0, k || 3)
        .map(function(x){ return '<li><i class="sw ' + PAL[x[1]][1] + '"></i><span>' + PAL[x[1]][0] + '</span><b>' + fmt(x[0]) + '</b></li>'; }).join('');
}
function layerPeek(p){
    var v = val(p), h = '';
    if (v == null) return '<p class="pk-st">' + ({ census: 'У переписі 1921 року окремого рядка немає', schools: 'Школи в переліку 1925 року немає', firms: YEAR ? 'Записів за ' + YEAR + ' рік немає' : 'У реєстрі записів немає', polls: 'Даних про обвід немає', voters: 'У збережених списках немає', press: YEAR ? 'За ' + YEAR + ' рік нічого немає' : 'Статей і фото поки немає' }[layer] || '') + '</p>';
    if (layer === 'census') {
        var c = cenMain(p);
        h += '<p class="pk-big"><b>' + fmt(c.T) + '</b> ' + plural(c.T, 'мешканець', 'мешканці', 'мешканців') + '</p>';
        if (c.rel) h += relBar(c.rel, c.T) + '<ul class="pk-s">' + topParts(c.rel, c.T, REL, 3) + '</ul>';
        var all = cen(p);
        if (all && p.id === 'dubrovytsia') h += '<p class="pk-more">І ще ' + fmt(all.rows[1].T) + ' — у селі Дубровиця</p>';
        else if (all && all.rows.length > 1) h += '<p class="pk-more">' + all.rows.map(function(r){ return esc(cap(r.t)) + ' — ' + fmt(r.T); }).join(', ') + '</p>';
    } else if (layer === 'schools') {
        var s = LY.schools.p[p.id];
        h += '<p class="pk-big"><b>' + fmt(s.pupils) + '</b> ' + plural(s.pupils, 'учень', 'учні', 'учнів') + '</p>' +
            (s.teachers ? '<p class="pk-l">' + s.teachers + NB + plural(s.teachers, 'учитель', 'учителі', 'учителів') + '</p>' : '');
    } else if (layer === 'firms') {
        var f = firmsOf(p, YEAR), by = {};
        f.forEach(function(x){ var k = x.k === 'x' ? 'викреслено з реєстру' : (x.w.split(':')[0] || 'інше'); by[k] = (by[k] || 0) + 1; });
        h += '<p class="pk-big"><b>' + fmt(f.length) + '</b> ' + plural(f.length, 'запис', 'записи', 'записів') + (YEAR ? ' за ' + YEAR : '') + '</p>';
        h += '<ul class="pk-s">' + Object.keys(by).sort(function(a, b){ return by[b] - by[a]; }).slice(0, 4).map(function(k){ return '<li><span>' + esc(cap(k)) + '</span><b>' + by[k] + '</b></li>'; }).join('') + '</ul>';
    } else if (layer === 'polls') {
        pollsOf(p).forEach(function(d){
            h += '<p class="pk-l"><b>Обвід №' + NB + d.no + '.</b> Голосували: ' + esc(d.at) + '.</p>';
        });
    } else if (layer === 'voters') {
        var vv = LY.voters.p[p.id];
        h += '<p class="pk-big"><b>' + fmt(vv.n) + '</b> ' + plural(vv.n, 'особа', 'особи', 'осіб') + ' у списках</p>';
        h += '<p class="pk-k">Найчастіші прізвища</p><p class="pk-l">' + vv.top.slice(0, 5).map(function(x){ return esc(x[0]) + NB + '(' + x[1] + ')'; }).join(', ') + '</p>';
    } else if (layer === 'press') {
        var a = pressOf(p, YEAR), ph = photosOf(p, YEAR);
        h += '<p class="pk-big"><b>' + fmt(a.length) + '</b> ' + plural(a.length, 'стаття', 'статті', 'статей') + (ph.length ? ', <b>' + fmt(ph.length) + '</b> фото' : '') + '</p>';
        if (a.length) h += '<p class="pk-l">' + esc(a[a.length - 1].h) + '</p>';
    }
    return h;
}
function peek(p){
    var body = layer === 'books' ? bookPeek(p) : layerPeek(p);
    var hint = hasData(p) ? 'Натисніть, щоб відкрити картку' : (p.atlas ? 'Натисніть, щоб побачити 1798 рік' : 'Натисніть, щоб дізнатися більше');
    return '<div class="pk"><p class="pk-n">' + esc(p.uk) + '</p>' + body + '<p class="pk-h">' + hint + '</p></div>';
}

/* межі району */
var raionPts = P.filter(function(p){ return p.x != null && p.raion !== false; }).map(function(p){ return ll(p.x, p.y); });
var RAION = L.latLngBounds(raionPts);
function panelRight(){
    if (isMobile()) return 0;
    var r = root.getBoundingClientRect(), pl = root.querySelector('.m-panel').getBoundingClientRect();
    return pl.right - r.left;
}
function drawerLeft(){
    var r = root.getBoundingClientRect();
    if (isMobile() || !root.classList.contains('has-drawer')) return r.width;
    return $('mDrawer').getBoundingClientRect().left - r.left;
}
function padFor(){
    if (isMobile()) {
        var sheet = root.classList.contains('has-drawer') ? Math.min($('mDrawer').getBoundingClientRect().height, map.getSize().y * .6) : 0;
        return { tl: [12, 12], br: [12, 12 + sheet] };
    }
    var r = root.getBoundingClientRect(), t = $('mTime'), tb = t ? t.getBoundingClientRect().height + 30 : 40;
    var tools = root.querySelector('.m-tools'), tw = tools ? tools.getBoundingClientRect().width + 30 : 70;
    return { tl: [panelRight() + 24, 40], br: [r.width - drawerLeft() + tw, tb] };
}
function fit(b, opts){
    var pd = padFor();
    map.fitBounds(b, Object.assign({ paddingTopLeft: pd.tl, paddingBottomRight: pd.br, animate: !RM && !!(opts && opts.animate) }, opts || {}, RM ? { animate: false } : {}));
}
var fitZ = 0;
function setFitZoom(){
    var pd = padFor();
    fitZ = map.getBoundsZoom(RAION, false, L.point(pd.tl[0] + pd.br[0], pd.tl[1] + pd.br[1]));
    if (isMobile()) {
        /* на телефоні мапа заповнює екран без темних полів */
        map.setMaxBounds(FULL);
        map.options.maxBoundsViscosity = 1;
        map.setMinZoom(Math.max(0, map.getBoundsZoom(FULL, true)));
    } else {
        map.setMaxBounds(FULL.pad(0.18));
        map.options.maxBoundsViscosity = 0;
        map.setMinZoom(Math.max(0, map.getBoundsZoom(FULL, false, L.point(40, 40)) - .5));
    }
}

/* ── Розміщення підписів: без накладань ── */
var zl = 0;
function zoomLevel(){
    var d = map.getZoom() - fitZ;
    zl = d < .45 ? 0 : (d < 1.5 ? 1 : 2);
    root.classList.remove('zl-0', 'zl-1', 'zl-2');
    root.classList.add('zl-' + zl);
}
var raf = 0, labelsOn = true;
function schedulePlace(){ if (!raf) raf = requestAnimationFrame(function(){ raf = 0; placeLabels(); }); }
/* у режимі шару «збіг» — село має дані цього джерела */
function lyOn(){ return layer !== 'books'; }
function isMatch(p){ return lyOn() ? val(p) != null : !!(filt && p.c && p.c[filt]); }
function dimMode(){ return lyOn() || !!filt; }
function matchScore(p){ if (!isMatch(p)) return 0; return lyOn() ? (layer === 'polls' ? (seatOf(p).length ? 2 : 1) : val(p)) : p.c[filt]; }
function markR(p){ return lyOn() ? Math.max(vizR(p), layer === 'polls' && seatOf(p).length ? 11 : 0, isMatch(p) ? 4 : dotSize(p) / 2 * .7) : dotSize(p) / 2; }
function wants(p){
    if (cur === p.id) return true;
    if (!labelsOn) return false;
    if (dimMode()) return isMatch(p) || (lyOn() && rank(p) === 0);
    if (zl === 0 && isMobile() && rank(p) === 3) return false;
    return true;
}
function placeLabels(){
    var size = map.getSize(), placed = [], dots = [];
    var list_ = P.filter(function(p){ return markers[p.id]; }).map(function(p){
        var pt = map.latLngToContainerPoint(ll(p.x, p.y));
        return { p: p, pt: pt, el: plEl(p.id) };
    }).filter(function(o){ return o.el && o.pt.x > -200 && o.pt.y > -80 && o.pt.x < size.x + 200 && o.pt.y < size.y + 80; });
    list_.forEach(function(o){
        var r = markR(o.p) + 2;
        dots.push({ x: o.pt.x, y: o.pt.y, r: r, id: o.p.id, rk: lyOn() && isMatch(o.p) ? 1 : rank(o.p), dim: dimMode() && !isMatch(o.p) });
    });
    list_.sort(function(a, b){
        var sa = (cur === a.p.id ? -1e9 : 0) + (isMatch(a.p) ? -1e6 - matchScore(a.p) * 10 : 0) + prio(a.p);
        var sb = (cur === b.p.id ? -1e9 : 0) + (isMatch(b.p) ? -1e6 - matchScore(b.p) * 10 : 0) + prio(b.p);
        return sa - sb;
    });
    function hit(r, own, rk){
        for (var i = 0; i < placed.length; i++) { var q = placed[i]; if (r.x0 < q.x1 && r.x1 > q.x0 && r.y0 < q.y1 && r.y1 > q.y0) return true; }
        for (var j = 0; j < dots.length; j++) {
            var d = dots[j];
            if (d.id === own || d.dim) continue;
            /* позначки сіл із записом не перекриваємо ніколи; малі — тільки назвою містечка й так, щоб центр лишався відкритим */
            var rr = d.rk <= 1 ? d.r : (rk === 0 ? 3 : d.r);
            if (r.x0 < d.x + rr && r.x1 > d.x - rr && r.y0 < d.y + rr && r.y1 > d.y - rr) return true;
        }
        return false;
    }
    var cr = map.getContainer().getBoundingClientRect();
    /* підписи не заходять під примітки, кнопки й панелі поверх мапи */
    var obst = [].slice.call(map.getContainer().querySelectorAll('.m-note-l'))
        .concat([].slice.call(root.querySelectorAll('.m-tools > .m-zoom, .m-tools > .m-pill, .m-scale, .m-filter.is-on, .m-off:not([hidden]) > *, .m-time, .m-evc:not([hidden])')));
    if (!isMobile()) { obst.push(root.querySelector('.m-panel')); if (root.classList.contains('has-drawer')) obst.push($('mDrawer')); }
    obst.forEach(function(n){
        var r = n.getBoundingClientRect();
        if (r.width) placed.push({ x0: r.left - cr.left - 4, y0: r.top - cr.top - 4, x1: r.right - cr.left + 4, y1: r.bottom - cr.top + 4 });
    });
    var TRY = [[1, 0], [-1, 0], [1, -7], [1, 7], [-1, -7], [-1, 7], [1, -13], [1, 13], [-1, -13], [-1, 13]];
    function attempt(o, txt, rk){
        var w = txt.offsetWidth, h = txt.offsetHeight, gap = Math.max(10, markR(o.p) + 5), top = o.pt.y + txt.offsetTop;
        o.el.style.setProperty('--lr', gap + 'px');
        for (var i = 0; i < TRY.length; i++) {
            var side = TRY[i][0], dy = TRY[i][1];
            var box = side > 0
                ? { x0: o.pt.x + gap - 3, y0: top + dy - 2, x1: o.pt.x + gap + w + 3, y1: top + dy + h + 2 }
                : { x0: o.pt.x - gap - w - 3, y0: top + dy - 2, x1: o.pt.x - gap + 3, y1: top + dy + h + 2 };
            if (box.x0 >= 2 && box.x1 <= size.x - 2 && !hit(box, o.p.id, rk)) {
                placed.push(box);
                if (side < 0) o.el.classList.add('left');
                if (dy) txt.style.marginTop = dy + 'px';
                return true;
            }
        }
        return false;
    }
    list_.forEach(function(o){
        var el = o.el, txt = el.querySelector('.pl-txt'), rk = rank(o.p), match = isMatch(o.p);
        el.classList.remove('lh', 'left', 'sm', 'bo', 'nb');
        txt.style.marginTop = '';
        if (!wants(o.p)) { el.classList.add('lh'); return; }
        if (attempt(o, txt, rk)) return;
        /* спершу зменшуємо назву, а не ховаємо її */
        if (rk <= 1 || match) { el.classList.add('sm'); if (attempt(o, txt, rk)) return; }
        if (match && rk > 0 && cur !== o.p.id && lyOn()) {
            /* у режимі джерела: спершу назва без числа, а без місця — ховаємо */
            el.classList.add('nb'); if (attempt(o, txt, rk)) return;
            el.classList.remove('nb', 'sm'); el.classList.add('lh'); return;
        }
        if (match && rk > 0 && cur !== o.p.id) {
            /* у режимі фільтра село без місця лишається з самим числом */
            el.classList.remove('sm'); el.classList.add('bo');
            if (attempt(o, txt, rk)) return;
            /* у режимі джерела число без місця ховаємо, щоб не налазило на сусідів */
            if (lyOn()) { el.classList.remove('bo'); el.classList.add('lh'); return; }
            var w = txt.offsetWidth, h = txt.offsetHeight, top = o.pt.y + txt.offsetTop;
            placed.push({ x0: o.pt.x + 7, y0: top - 2, x1: o.pt.x + 13 + w, y1: top + h + 2 });
            return;
        }
        el.classList.remove('sm');
        if (cur === o.p.id || rk === 0) {
            var w2 = txt.offsetWidth, h2 = txt.offsetHeight, top2 = o.pt.y + txt.offsetTop;
            placed.push({ x0: o.pt.x + 7, y0: top2 - 2, x1: o.pt.x + 13 + w2, y1: top2 + h2 + 2 });
        } else el.classList.add('lh');
    });
}

function hot(id, on, fromList){
    var e = plEl(id), row = document.querySelectorAll('[data-pid="' + id + '"]');
    if (e) e.classList.toggle('is-hot', on);
    onTop(id, on || cur === id);
    row.forEach(function(r){ r.classList.toggle('is-hot', on); });
    if (on) $('mHint').classList.add('is-off');
    if (fromList && markers[id] && cur !== id) { if (on) { aimTip(id); markers[id].openTooltip(); } else markers[id].closeTooltip(); }
}

/* ── Інструменти: приглушення, підписи, аркуші ── */
var soft = true;
function pill(act){ return root.querySelector('.m-pill[data-act="' + act + '"]'); }
function setSoft(v){
    soft = v; root.classList.toggle('soft', soft);
    var b = pill('soft');
    if (b) b.setAttribute('aria-pressed', String(soft));
}
setSoft(true);
function setLabels(v){
    labelsOn = v; root.classList.toggle('no-lbl', !v);
    var b = pill('labels'); if (b) b.setAttribute('aria-pressed', String(v));
    schedulePlace();
}
function toggleSheets(force){
    var box = $('mSheets'), b = pill('sheets'), on = force != null ? force : box.hidden;
    box.hidden = !on; b.setAttribute('aria-expanded', String(on));
    if (on) { box.style.top = (b.offsetTop + b.offsetHeight + 8) + 'px'; updIndex(); }
}

/* ── Схема аркушів і масштаб ── */
var svg = $('mIndexSvg'), SC = 300 / M.W, NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs, parent){ var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function showSheet(s){ fit(L.latLngBounds(ll(s.x0, s.y1), ll(s.x1, s.y0)), { animate: true }); }
D.sheets.forEach(function(s){
    var g = el('g', { 'class': 'mi-cell', tabindex: '0', role: 'button', 'aria-label': 'Аркуш «' + s.uk + '», ' + s.year }, svg);
    var x = s.x0 * SC, y = s.y0 * SC, w = (s.x1 - s.x0) * SC, h = (s.y1 - s.y0) * SC;
    el('rect', { x: x + .5, y: y + .5, width: w - 1, height: h - 1, rx: 3 }, g);
    var t = el('text', { x: x + 8, y: y + 25 }, g); t.textContent = s.uk;
    var t2 = el('text', { x: x + 8, y: y + 43, 'class': 'y' }, g); t2.textContent = s.year;
    g.addEventListener('click', function(){ showSheet(s); });
    g.addEventListener('keydown', function(e){ if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showSheet(s); } });
});
(function(){
    var g = el('g', { 'class': 'mi-miss' }, svg);
    el('rect', { x: ms.x0 * SC + .5, y: ms.y0 * SC + .5, width: (ms.x1 - ms.x0) * SC - 1, height: (ms.y1 - ms.y0) * SC - 1, rx: 3 }, g);
    var t = el('text', { x: ms.x0 * SC + 8, y: ms.y0 * SC + 25 }, g); t.textContent = ms.uk;
    var t2 = el('text', { x: ms.x0 * SC + 8, y: ms.y0 * SC + 43 }, g); t2.textContent = 'скану немає';
})();
var view = el('rect', { 'class': 'mi-view', rx: 2 }, svg);
function updIndex(){
    var b = map.getBounds(), a = px(b.getNorthWest()), c = px(b.getSouthEast());
    var x = Math.max(0, a.x) * SC, y = Math.max(0, a.y) * SC, x2 = Math.min(M.W, c.x) * SC, y2 = Math.min(M.H, c.y) * SC;
    view.setAttribute('x', x); view.setAttribute('y', y);
    view.setAttribute('width', Math.max(2, x2 - x)); view.setAttribute('height', Math.max(2, y2 - y));
    var pxKm = (M.K / 111.2) * Math.pow(2, map.getZoom() - M.zmax);
    var maxBar = isMobile() ? 70 : 110;
    var steps = [.25, .5, 1, 2, 5, 10, 20], k = steps[0];
    for (var i = 0; i < steps.length; i++) { if (steps[i] * pxKm <= maxBar) k = steps[i]; }
    var bar = $('mScale');
    bar.querySelector('i').style.width = Math.round(k * pxKm) + 'px';
    bar.querySelector('span').textContent = (k < 1 ? fmt(k * 1000) + NB + 'м' : String(k).replace('.', ',') + NB + 'км');
}

/* ── Панель: «Що де було» ── */
var filt = null, cur = null;
var gl = $('mGroups');
function groupStats(g){
    var vs = P.filter(function(p){ return p.c && p.c[g]; }).sort(function(a, b){ return b.c[g] - a.c[g] || cmp(a.uk, b.uk); });
    var total = vs.reduce(function(s, p){ return s + p.c[g]; }, 0);
    return { vs: vs, total: total };
}
function badgeText(p, g){
    if (g === 'land' && p.village && (p.village.own || []).length) {
        var a = (p.own || []).length, b = p.village.own.length;
        return (a ? a + ' + ' : '') + b + ' у гміні';
    }
    return String(p.c[g]);
}
function renderGroups(focusG){
    gl.innerHTML = G.map(function(g){
        var s = groupStats(g.id), on = filt === g.id;
        var h = '<div class="gr g-' + g.id + (on ? ' is-on' : '') + '">' +
            '<button type="button" class="gr-b" data-g="' + g.id + '" aria-expanded="' + on + '">' +
            '<span class="gr-ic">' + icon(g.id) + '</span>' +
            '<span class="gr-t"><b>' + esc(g.uk) + '</b>' + (g.sub ? '<small>' + esc(g.sub) + '</small>' : '') + '</span>' +
            '<span class="gr-n">' + villages(s.vs.length) + '</span></button>';
        if (on) {
            var max = s.vs.length ? s.vs[0].c[g.id] : 1;
            h += '<div class="gr-list">' + s.vs.map(function(p){
                return '<button type="button" class="gr-v" data-pid="' + p.id + '"><span class="gr-vn">' + esc(p.uk) + (p.off ? ' <em>поза мапою</em>' : '') + '</span>' +
                    '<span class="gr-bar"><i style="width:' + Math.max(6, Math.round(p.c[g.id] / max * 100)) + '%"></i></span><b>' + esc(badgeText(p, g.id)) + '</b></button>';
            }).join('') + '</div>';
        }
        return h + '</div>';
    }).join('');
    if (focusG) { var b = gl.querySelector('[data-g="' + focusG + '"]'); if (b) b.focus({ preventScroll: true }); }
}
gl.addEventListener('click', function(e){
    var v = e.target.closest('.gr-v'); if (v) { select(v.getAttribute('data-pid'), { from: 'list' }); return; }
    var b = e.target.closest('.gr-b'); if (b) { setFilter(b.getAttribute('data-g'), { focus: true }); if (isMobile() && filt) scrollToMap(); }
});
gl.addEventListener('mouseover', function(e){ var v = e.target.closest('.gr-v'); if (v) hot(v.getAttribute('data-pid'), true, true); });
gl.addEventListener('mouseout', function(e){ var v = e.target.closest('.gr-v'); if (v) hot(v.getAttribute('data-pid'), false, true); });

function scrollToMap(){
    var top = root.querySelector('.m-mapwrap').getBoundingClientRect().top + window.pageYOffset - (parseInt(getComputedStyle(document.documentElement).getPropertyValue('--ds-hdr'), 10) || 68);
    window.scrollTo({ top: Math.max(0, top), behavior: RM ? 'auto' : 'smooth' });
}

function paintBooks(){
    var bounds = [];
    P.forEach(function(p){
        var e = plEl(p.id); if (!e) return;
        var n = filt && p.c ? (p.c[filt] || 0) : 0;
        e.querySelector('.pl-viz').innerHTML = '';
        e.classList.toggle('is-match', !!n);
        e.classList.toggle('is-dim', !!filt && !n);
        var bd = e.querySelector('.pl-badge');
        bd.innerHTML = n ? icon(filt) + '<b>' + esc(badgeText(p, filt)) + '</b>' : '';
        bd.className = 'pl-badge' + (n ? ' g-' + filt : '');
        if (n && p.x != null) bounds.push(ll(p.x, p.y));
    });
    return bounds;
}
function setFilter(id, opts){
    opts = opts || {};
    if (layer !== 'books') setLayer('books', { quiet: true });
    filt = (filt === id && !opts.force) ? null : id;
    root.classList.toggle('has-filter', !!filt);
    root.setAttribute('data-filter', filt || '');
    var bounds = paintBooks();
    var bar = $('mFilter'), off = $('mOff');
    if (filt) {
        $('mHint').classList.add('is-off');
        var s = groupStats(filt);
        $('mFilterIc').innerHTML = icon(filt);
        $('mFilterIc').className = 'mf-ic g-' + filt;
        $('mFilterName').textContent = gById[filt].uk;
        $('mFilterCount').textContent = villages(s.vs.length) + ', ' + records(s.total);
        bar.classList.add('is-on');
        var outs = s.vs.filter(function(p){ return p.off; });
        off.hidden = !outs.length;
        off.innerHTML = outs.length ? '<span>Поза аркушами:</span>' + outs.map(function(p){
            return '<button type="button" class="g-' + filt + '" data-pid="' + p.id + '">' + esc(p.uk) + ' <b>' + esc(badgeText(p, filt)) + '</b></button>';
        }).join('') : '';
        if (bounds.length > 1 && !opts.noFit) fit(L.latLngBounds(bounds), { animate: true, maxZoom: fitZ + 1.25 });
        if (tab !== 'what') setTab('what');
    } else { bar.classList.remove('is-on'); off.hidden = true; off.innerHTML = ''; }
    renderGroups(opts.focus ? id : null); renderList();
    writeHash();
    schedulePlace();
}

/* ── Шари: перемикання ── */
var spokes = L.layerGroup();
function drawSpokes(){
    spokes.clearLayers();
    if (layer !== 'polls') { map.removeLayer(spokes); return; }
    LY.polls.d.forEach(function(d){
        var s = byId[d.seat]; if (!s || s.x == null) return;
        d.v.forEach(function(v){
            var q = byId[v]; if (!q || q.x == null || v === d.seat) return;
            L.polyline([ll(s.x, s.y), ll(q.x, q.y)], { className: 'm-spoke', interactive: false }).addTo(spokes);
        });
    });
    spokes.addTo(map);
}
function paint(){
    P.forEach(function(p){ if (markers[p.id]) markers[p.id].setZIndexOffset(lyOn() ? 1000 - Math.round(vizR(p)) * 12 : (4 - rank(p)) * 100); });
    if (!lyOn()) { paintBooks(); return; }
    P.forEach(function(p){
        var e = plEl(p.id); if (!e) return;
        var m = val(p) != null;
        e.classList.toggle('is-match', m);
        e.classList.toggle('is-dim', !m);
        e.querySelector('.pl-viz').innerHTML = m ? vizHtml(p) : '';
        var bt = m ? badgeFor(p) : '', bd = e.querySelector('.pl-badge');
        bd.innerHTML = bt ? '<b>' + esc(bt) + '</b>' : '';
        bd.className = 'pl-badge lyb-' + layer + (bt ? '' : ' is-empty');
        e.classList.toggle('is-partial', layer === 'voters' && m && val(p) < 40);
    });
}
function setLayer(id, opts){
    opts = opts || {};
    if (!lyById[id]) return;
    if (id !== 'books' && filt) {
        filt = null; root.classList.remove('has-filter'); root.setAttribute('data-filter', '');
        $('mFilter').classList.remove('is-on'); $('mOff').hidden = true; $('mOff').innerHTML = '';
    }
    layer = id;
    LAYERS.forEach(function(l){ root.classList.remove('ly-' + l.id); });
    root.classList.add('ly-' + id);
    root.classList.toggle('has-layer', id !== 'books');
    if (id !== layer || (id !== 'firms' && id !== 'press')) YEAR = null;
    if (!opts.quiet) $('mHint').classList.add('is-off');
    if (evOpen != null) closeEvent();
    paint(); drawSpokes();
    renderLayers(); renderLyBody(); renderGroups(); renderList(); renderTime();
    if (cur && !opts.keepCard) refreshCard(); else if (cur) $('dWhere').innerHTML = whereLine(byId[cur]);
    if (!opts.quiet && !cur) fitLayer();
    if (!opts.quiet) writeHash();
    updNav();
    schedulePlace();
}
function fitLayer(){
    var pts = (lyOn() ? P.filter(function(p){ return val(p) != null; }) : P.filter(function(p){ return p.raion !== false; }))
        .filter(function(p){ return p.x != null; }).map(function(p){ return ll(p.x, p.y); });
    if (pts.length > 1) fit(L.latLngBounds(pts), { animate: true, maxZoom: fitZ + 1.25 });
}
function setYear(y){
    YEAR = YEAR === y ? null : y;
    paint(); renderLyBody(); renderList(); renderTime();
    if (cur) refreshCard(true);
    writeHash();
    schedulePlace();
}
function writeHash(){
    if (!history.replaceState) return;
    var tail = (layer !== 'census' && !filt ? 'l=' + layer : '') + (YEAR ? (layer !== 'census' && !filt ? '&' : '') + 'y=' + YEAR : '');
    var h = cur ? '#' + cur + (tail ? '&' + tail : '') : (filt ? '#f=' + filt : (tail ? '#' + tail : ''));
    history.replaceState(null, '', h || location.pathname + location.search);
}

/* ── Панель: плитки джерел і опис вибраного ── */
function renderLayers(){
    $('mLayers').innerHTML = LAYERS.map(function(l){
        var on = l.id === layer;
        return '<button type="button" role="radio" aria-checked="' + on + '" class="ly-t lyc-' + l.id + (on ? ' is-on' : '') + '" data-ly="' + l.id + '">' +
            '<span class="ly-ic">' + icon(l.id) + '</span><span class="ly-y">' + l.y + '</span><span class="ly-n">' + esc(l.t) + '</span></button>';
    }).join('');
}
function ranked(){
    return P.filter(function(p){ return val(p) != null; }).sort(function(a, b){ return val(b) - val(a) || cmp(a.uk, b.uk); });
}
function legend(){
    if (layer === 'census') {
        return '<div class="lyb-leg">' + [[1, 'православні'], [4, 'юдеї'], [0, 'римо-католики'], [2, 'інші']].map(function(x){
            return '<span><i class="sw ' + REL[x[0]][1] + '"></i>' + x[1] + '</span>';
        }).join('') + '</div><p class="lyb-n">Кільце — частки за вірою, як їх записав перепис. Що більше кільце, то більше мешканців.</p>';
    }
    if (layer === 'polls') return '<div class="lyb-leg"><span><i class="sw-seat">' + icon('polls') + '</i>тут голосували</span><span><i class="sw-line"></i>село належало до обводу</span></div><p class="lyb-n">Обводи відомі тільки для сіл Сарненського повіту. Села Висоцької гміни належали до Столинського повіту.</p>';
    if (layer === 'firms') return '<p class="lyb-n">Коло показує, скільки записів про село є в оголошеннях торговельного реєстру. На шкалі внизу можна вибрати рік.</p>';
    if (layer === 'press') return '<p class="lyb-n">Коло показує, скільки статей і світлин стосуються села. На шкалі внизу можна вибрати рік.</p>';
    if (layer === 'schools') return '<p class="lyb-n">Коло показує, скільки дітей записали до школи станом на 1 грудня 1925 року.</p>';
    if (layer === 'voters') return '<p class="lyb-n">Коло показує, скільки осіб є в збережених списках. Списки є не для всіх сіл.</p>';
    return '';
}
function renderLyBody(){
    var l = lyById[layer], b = $('mLyBody');
    var h = '<div class="lyb lyc-' + layer + '"><h2 class="lyb-h">' + esc(l.long) + '</h2><p class="lyb-s">' + esc(l.sub) + '</p>';
    if (layer === 'books') {
        h += '<p class="lyb-n">Виберіть заняття — на мапі залишаться тільки села, де воно є в книзі, з числом записів.</p></div>';
        b.innerHTML = h; $('mGroups').hidden = false; return;
    }
    $('mGroups').hidden = true;
    h += legend();
    if (YEAR) h += '<p class="lyb-year"><span>Показано ' + YEAR + ' рік</span><button type="button" data-year="0">Усі роки</button></p>';
    var rs = ranked();
    if (layer === 'polls') {
        h += '<div class="lyb-list">' + LY.polls.d.map(function(d){
            var s = byId[d.seat];
            var vs = d.v.filter(function(v){ return v !== d.seat; }).map(function(v){ return byId[v].uk; });
            return '<button type="button" class="lyb-d" data-pid="' + d.seat + '"><b>№' + NB + d.no + '</b><span><em>' + esc(s.uk) + '</em>' +
                (vs.length ? ' · ' + esc(vs.join(', ')) : '') + '</span></button>';
        }).join('') + '</div>';
    } else if (rs.length) {
        var max = val(rs[0]) || 1;
        h += '<div class="lyb-list">' + rs.map(function(p){
            var v = val(p);
            return '<button type="button" class="gr-v" data-pid="' + p.id + '"><span class="gr-vn">' + esc(p.uk) + (p.off ? ' <em>поза мапою</em>' : '') + '</span>' +
                '<span class="gr-bar"><i style="width:' + Math.max(2, Math.round(v / max * 100)) + '%"></i></span><b>' + fmt(v) + '</b></button>';
        }).join('') + '</div>';
    } else h += '<p class="lyb-n">За цей рік записів немає.</p>';
    var src = { census: LY.census, schools: LY.schools, polls: LY.polls, voters: LY.voters }[layer];
    if (src && src.s) h += '<p class="lyb-src">Джерело: ' + (src.u ? '<a href="' + esc(src.u) + '" target="_blank" rel="noopener">' + esc(src.s) + '</a>' : esc(src.s)) + '</p>';
    if (layer === 'voters') h += '<p class="lyb-src"><a href="vyborchi-1938.html">Усі списки поіменно' + ARROW + '</a></p>';
    b.innerHTML = h + '</div>';
}
$('mLayers').addEventListener('click', function(e){ var b = e.target.closest('[data-ly]'); if (b) setLayer(b.getAttribute('data-ly')); });
$('mLayers').addEventListener('keydown', function(e){
    if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].indexOf(e.key) === -1) return;
    e.preventDefault();
    var i = LAYERS.map(function(l){ return l.id; }).indexOf(layer), d = e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 1;
    var n = LAYERS[(i + d + LAYERS.length) % LAYERS.length].id;
    setLayer(n); var b = $('mLayers').querySelector('[data-ly="' + n + '"]'); if (b) b.focus();
});
$('mLyBody').addEventListener('click', function(e){
    var y = e.target.closest('[data-year]'); if (y) { setYear(YEAR); return; }
    var v = e.target.closest('[data-pid]'); if (v) select(v.getAttribute('data-pid'), { from: 'list' });
});
$('mLyBody').addEventListener('mouseover', function(e){ var v = e.target.closest('[data-pid]'); if (v) hot(v.getAttribute('data-pid'), true, true); });
$('mLyBody').addEventListener('mouseout', function(e){ var v = e.target.closest('[data-pid]'); if (v) hot(v.getAttribute('data-pid'), false, true); });
$('mFilterOff').addEventListener('click', function(){ if (filt) setFilter(filt); });
$('mOff').addEventListener('click', function(e){ var b = e.target.closest('[data-pid]'); if (b) select(b.getAttribute('data-pid'), { from: 'list' }); });

/* ── Панель: «Усі села» і пошук ── */
var LIST_GROUPS = [
    { id: 'Дубровиця', t: 'Гміна Дубровиця, Сарненський повіт' },
    { id: 'Висоцьк', t: 'Гміна Висоцьк, Столинський повіт' },
    { id: 'Любиковичі', t: 'Гміна Любиковичі, Сарненський повіт' },
    { id: 'other', t: 'Гміни Столин і Вичівка' },
    { id: 'absent', t: 'Села, яких немає в адресних книгах' }
];
function groupOf(p){
    if (p.st === 'absent') return 'absent';
    if (p.gm === 'Столин' || p.gm === 'Вичівка') return 'other';
    return p.gm;
}
var ORDER = { entry: 0, mention: 1, absent: 2 };
function listOrder(){
    var out = [];
    LIST_GROUPS.forEach(function(g){
        P.filter(function(p){ return groupOf(p) === g.id; })
            .sort(function(a, b){ return (ORDER[a.st] - ORDER[b.st]) || ((TOWNS[b.id] ? 1 : 0) - (TOWNS[a.id] ? 1 : 0)) || cmp(a.uk, b.uk); })
            .forEach(function(p){ out.push(p); });
    });
    return out;
}
/* усі люди й фірми для пошуку за прізвищем */
var PEOPLE = [];
P.forEach(function(p){
    function add(it, d){ PEOPLE.push({ pid: p.id, n: it.n, o: it.o, d: d, k: norm(it.n) + ' ' + norm(it.o) }); }
    (p.own || []).forEach(function(o){ add(o, 'маєток' + (o.ha ? ', ' + fmt(o.ha) + NB + 'га' : '')); });
    (p.biz || []).forEach(function(b){ b.it.forEach(function(it){ add(it, it.d); }); });
    var v = p.village || {};
    (v.own || []).forEach(function(o){ add(o, 'маєток' + (o.ha ? ', ' + fmt(o.ha) + NB + 'га' : '')); });
    (v.biz || []).forEach(function(b){ b.it.forEach(function(it){ add(it, it.d); }); });
    firmsOf(p).forEach(function(f){
        if (f.k === 'x' || !f.o) return;
        PEOPLE.push({ pid: p.id, n: f.o, o: f.op, d: 'реєстр фірм ' + f.y + (f.w ? ': ' + f.w.charAt(0).toLowerCase() + f.w.slice(1) : ''), k: norm(f.o) + ' ' + norm(f.op), r: 1 });
    });
});
var SURK = Object.keys(LY.voters.sur).map(function(k){ return { n: k, k: norm(k) }; });
var list = $('mList'), query = '';
function colHead(){
    return { census: 'мешканців, 1921', schools: 'учнів, 1925', firms: YEAR ? 'записів, ' + YEAR : 'записів у реєстрі', polls: 'обвід, 1928', books: 'мешканців', voters: 'виборців, 1938', press: YEAR ? 'матеріалів, ' + YEAR : 'статей і фото' }[layer];
}
function listMeta(p){
    if (layer === 'books') return p.st === 'entry' ? (p.pop ? fmt(p.pop) : '—') : (p.st === 'mention' ? 'у записі гміни' : '—');
    if (layer === 'polls') { var d = pollsOf(p); return d.length ? '№' + NB + d.map(function(x){ return x.no; }).join(', ') : '—'; }
    var v = val(p); return v == null ? '—' : fmt(v);
}
function placeMatch(p, q){ return norm(p.uk).indexOf(q) !== -1 || norm(p.pl).indexOf(q) !== -1; }
function renderList(){
    var q = norm(query.trim()), html = '', shown = 0;
    if (!q) html += '<p class="m-colh"><span>Село</span><span>' + colHead() + '</span></p>';
    LIST_GROUPS.forEach(function(g){
        var items = listOrder().filter(function(p){ return groupOf(p) === g.id && (!q || placeMatch(p, q)); });
        if (!items.length) return;
        html += '<p class="m-group">' + esc(g.t) + '</p>';
        items.forEach(function(p){
            shown++;
            var dim = dimMode() && !isMatch(p);
            var meta = listMeta(p);
            var plHit = q && norm(p.uk).indexOf(q) === -1 && p.pl ? ' <em>' + esc(p.pl) + '</em>' : '';
            html += '<button type="button" class="m-row st-' + p.st + (dim ? ' is-dim' : '') + (cur === p.id ? ' is-active' : '') + '" data-pid="' + p.id + '">' +
                '<span class="' + dotClass(p) + '"></span><span class="m-row-n">' + esc(p.uk) + (p.off ? ' <em>поза мапою</em>' : '') + plHit + '</span>' +
                '<span class="m-row-m">' + esc(meta) + '</span></button>';
        });
    });
    if (q.length >= 3) {
        var ppl = PEOPLE.filter(function(x){ return x.k.indexOf(q) !== -1; });
        if (ppl.length) {
            html += '<p class="m-group">Люди й фірми · ' + ppl.length + '</p>';
            ppl.sort(function(a, b){ return cmp(a.n, b.n); }).slice(0, 80).forEach(function(x){
                shown++;
                html += '<button type="button" class="m-ppl" data-pid="' + x.pid + '" data-who="' + esc(x.o) + '"><b>' + esc(x.n) + '</b>' +
                    '<span>' + esc(byId[x.pid].uk) + ': ' + esc(x.d) + (norm(x.n).indexOf(q) === -1 ? (x.r ? ' · у реєстрі: ' : ' · у книзі: ') + esc(x.o) : '') + '</span></button>';
            });
        }
        /* кирилицю пробуємо прочитати так, як прізвища записано в польських списках: Кулик → Kulik, Іванюк → Iwaniuk */
        var ql = norm(latin(query.trim())), QV = [q];
        if (ql !== q) [ql, ql.replace(/ja/g, 'ia').replace(/ju/g, 'iu').replace(/je/g, 'ie')].forEach(function(v){ [v, v.replace(/y/g, 'i')].forEach(function(w){ if (QV.indexOf(w) === -1) QV.push(w); }); });
        var sur = SURK.filter(function(x){ return QV.some(function(v){ return x.k.indexOf(v) !== -1; }); });
        if (sur.length) {
            html += '<p class="m-group">Прізвища в списках виборців 1938 · ' + sur.length + '</p>';
            var st0 = function(x){ return QV.some(function(v){ return x.k.indexOf(v) === 0; }) ? 0 : 1; };
            sur.sort(function(a, b){ return st0(a) - st0(b) || cmp(a.n, b.n); }).slice(0, 60).forEach(function(x){
                shown++;
                var where = LY.voters.sur[x.n];
                html += '<div class="m-sur"><b>' + esc(x.n) + '</b><span>' + where.map(function(w){
                    return '<button type="button" data-pid="' + w[0] + '" data-sur="' + esc(x.n) + '">' + esc(byId[w[0]].uk) + ' <i>' + w[1] + '</i></button>';
                }).join('') + '</span></div>';
            });
        }
    }
    list.innerHTML = shown ? html : '<p class="m-empty">Нічого не знайдено. Спробуйте польську назву села. Прізвища в списках виборців записано латиницею, наприклад Kulik.</p>';
}
list.addEventListener('click', function(e){
    var b = e.target.closest('[data-pid]'); if (!b) return;
    select(b.getAttribute('data-pid'), { from: 'list', who: b.getAttribute('data-who'), sur: b.getAttribute('data-sur') });
});
list.addEventListener('mouseover', function(e){ var b = e.target.closest('.m-row'); if (b) hot(b.getAttribute('data-pid'), true, true); });
list.addEventListener('mouseout', function(e){ var b = e.target.closest('.m-row'); if (b) hot(b.getAttribute('data-pid'), false, true); });
$('mQuery').addEventListener('input', function(){ query = this.value; var ex = $('mSearchEx'); if (ex) ex.hidden = !!query.trim(); if (tab !== 'all') setTab('all'); renderList(); });
document.addEventListener('keydown', function(e){
    if (e.key === '/' && document.activeElement && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); $('mQuery').focus(); }
    if (e.key === 'Escape') { if (evOpen != null) closeEvent(); else if (cur) close(); else if (!$('mSheets').hidden) toggleSheets(false); else if (filt) setFilter(filt); }
});

/* вкладки */
var tab = 'what';
var tabs = [].slice.call(root.querySelectorAll('.m-tabs [role="tab"]'));
function setTab(t, focus){
    tab = t;
    tabs.forEach(function(b){
        var on = b.getAttribute('data-tab') === t;
        b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1;
        if (on && focus) b.focus();
    });
    $('pWhat').hidden = t !== 'what';
    $('pAll').hidden = t !== 'all';
}
root.querySelector('.m-tabs').addEventListener('click', function(e){ var b = e.target.closest('[role="tab"]'); if (b) setTab(b.getAttribute('data-tab')); });
root.querySelector('.m-tabs').addEventListener('keydown', function(e){
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight' && e.key !== 'Home' && e.key !== 'End') return;
    e.preventDefault();
    setTab(tab === 'what' ? 'all' : 'what', true);
});
$('mSkip').addEventListener('click', function(e){ e.preventDefault(); setTab('all'); $('mList').focus(); });

/* ── Картка ── */
var drawer = $('mDrawer'), body = $('dBody'), orig = false, opener = null;
function figs(p){
    var f = [];
    if (p.pop) f.push([fmt(p.pop), plural(p.pop, 'мешканець', 'мешканці', 'мешканців') + ', ' + popYear(p)]);
    if (p.km != null && p.stn) f.push([km(p.km), 'км до станції ' + p.stn]);
    if (!f.length) return '';
    return '<dl class="d-figs" style="--n:' + f.length + '">' + f.map(function(x){ return '<div><dd>' + x[0] + '</dd><dt>' + esc(x[1]) + '</dt></div>'; }).join('') + '</dl>';
}
function chips(c){
    var gs = ORDER_G.filter(function(g){ return c[g]; });
    if (!gs.length) return '';
    return '<p class="d-h">Що тут було</p><div class="d-chips">' + gs.map(function(g){
        return '<button type="button" class="d-chip g-' + g + '" data-jump="' + g + '"><i>' + icon(g) + '</i>' + esc(gById[g].uk) + ' <b>' + c[g] + '</b></button>';
    }).join('') + '</div>';
}
function then(p){
    var a = p.atlas;
    if (!a) return '';
    var y = 1921, p1 = a.people || 0, p2 = p.pop || 0, max = Math.max(p1, p2, 1);
    var row = function(year, val, txt, cls){
        return '<div class="d-then-r ' + cls + '"><b>' + year + '</b><span class="d-then-bar"><i style="width:' + (val ? Math.max(4, Math.round(val / max * 100)) : 0) + '%"></i></span><span class="d-then-t">' + txt + '</span></div>';
    };
    var t1 = a.people ? people(a.people) : (a.kind === 'folwark' ? 'фільварок, без чисел' : 'на атласі, без чисел');
    return '<div class="d-then"><p class="d-h">' + (p2 ? '1798 і 1921 (перепис, повторений в адресній книзі)' : 'Село на атласі 1798 року') + '</p>' +
        row('1798', p1, t1, 'y1') +
        (p2 ? row(String(y), p2, people(p2), 'y2') : '') +
        '<div class="d-then-a"><a href="atlas-1798.html#' + esc(a.slug) + '">Атлас 1798 року' + ARROW + '</a>' +
        '<a href="poselennia.html?p=' + esc(a.slug) + '">Сторінка села' + ARROW + '</a></div></div>';
}
function shown(it){ return orig ? it.o : it.n; }
function nmText(s){ return esc(s).replace(/…/g, '[…]'); }
function nm(it){
    var gap = /…/.test(it.n) ? ' Частину слова в скані не прочитано.' : '';
    return '<span class="pn"' + (orig ? ' lang="pl"' : '') + ' data-uk="' + esc(it.n) + '" data-o="' + esc(it.o) + '" title="' + esc((orig ? it.n : 'У книзі: ' + it.o) + gap) + '">' + nmText(shown(it)) + '</span>' +
        (it.t ? '<sup class="d-ed" title="Цей рядок є лише у виданні ' + it.t + ' року">' + it.t + '</sup>' : '');
}
function owners(list_, mention){
    if (!list_ || !list_.length) return '';
    var max = Math.max.apply(null, list_.map(function(o){ return o.ha || 0; }).concat([1]));
    return '<ul class="d-land">' + list_.map(function(o){
        var parts = (o.parts || []).filter(function(x){ return x.w; }).map(function(x){ return esc(x.w) + ' — ' + fmt(x.ha); }).join(', ');
        var sub = '';
        if (parts && (o.parts.length > 1 || o.parts[0].w !== '')) sub = '<small>' + parts + NB + 'га</small>';
        if (mention && o.of && o.of !== o.ha) sub = '<small>частина маєтку площею ' + fmt(o.of) + NB + 'га</small>';
        return '<li><div class="d-land-t">' + nm(o) + '<b>' + (o.ha ? fmt(o.ha) + NB + 'га' : '') + '</b></div>' +
            '<span class="d-land-bar"><i style="width:' + (o.ha ? Math.max(2, Math.round(o.ha / max * 100)) : 0) + '%"></i></span>' + sub + '</li>';
    }).join('') + '</ul>';
}
function secHead(g, n){
    return '<h3 class="d-sec-h"><span class="d-sec-ic">' + icon(g) + '</span>' + esc(gById[g].uk) + '<small>' + n + '</small>' +
        '<button type="button" class="d-show" data-show="' + g + '" title="Показати на мапі всі села, де є: ' + esc(gById[g].uk.toLowerCase()) + '">на мапі' + ARROW + '</button></h3>';
}
var DEFAULT_D = { 'млин': 1, 'вітряк': 1, 'коваль': 1 };
var SHOP_KIND = { 'продукти': 'Продуктові', 'тютюн': 'Тютюнові вироби', 'хліб': 'Хлібні', 'книгарня': 'Книгарні' };
function kindLabel(d, g){ return g === 'shop' && SHOP_KIND[d] ? SHOP_KIND[d] : cap(d); }
function landSec(list_, id, note, mention){
    if (!list_ || !list_.length) return '';
    return '<section class="d-sec g-land" id="' + id + '">' + secHead('land', list_.length) + (note ? '<p class="d-land-n">' + esc(note) + '</p>' : '') + owners(list_, mention) + '</section>';
}
function sections(biz, prefix){
    return (biz || []).map(function(b){
        var by = {}, order = [];
        b.it.forEach(function(it){ if (!by[it.d]) { by[it.d] = []; order.push(it.d); } by[it.d].push(it); });
        order.sort(function(x, y){ return by[y].length - by[x].length || cmp(x, y); });
        var single = order.length === 1 && DEFAULT_D[order[0]];
        var LIM = 3, html = '';
        order.forEach(function(d, i){
            var its = by[d].slice().sort(function(x, y){ return cmp(x.n, y.n); });
            html += '<div class="d-kind"' + (i >= LIM && order.length > LIM + 1 ? ' hidden' : '') + '>' +
                (single ? '' : '<h4>' + esc(kindLabel(d, b.g)) + ' <span>' + its.length + '</span></h4>') +
                '<p>' + its.map(nm).join(', ') + '</p></div>';
        });
        if (order.length > LIM + 1) html += '<button type="button" class="d-more" data-more="1">Усі ' + records(b.it.length) + '</button>';
        return '<section class="d-sec g-' + b.g + '" id="' + prefix + b.g + '">' + secHead(b.g, b.it.length) + html + '</section>';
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
        return 'Адресна книга Польщі ' + s.ed + (s.page ? ', с.' + NB + s.page : '') + ' (<a href="' + esc(s.url) + '" target="_blank" rel="noopener">скан ' + s.scan + '</a>)';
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
var GM_NOTE = {
    dubrovytsia: 'Частину цих ділянок показано й окремо на мапі: Воробин, Мочулище, Нивецьк, Адольфів.',
    vysotsk: 'Маєтки записано для всієї сільської гміни; до окремих сіл на мапі вони не прив’язані, крім Заморочення.'
};
/* ── Розділи картки за джерелами ── */
var SEC = { census: 'Перепис 1921', schools: 'Школа 1925', firms: 'Реєстр фірм', polls: 'Вибори 1928', books: 'Адресні книги', voters: 'Виборці 1938', events: 'Події', guide: 'Інші джерела', press: 'Преса', photos: 'Фото' };
var SEC_IC = { events: 'event', guide: 'guide', photos: 'photo' };
function lyHead(id, title, n, showLy){
    return '<h3 class="d-sec-h"><span class="d-sec-ic">' + icon(SEC_IC[id] || id) + '</span>' + esc(title) + (n != null && n !== '' ? '<small>' + n + '</small>' : '') +
        (showLy && layer !== showLy ? '<button type="button" class="d-show" data-ly="' + showLy + '" title="Показати це джерело на мапі">на мапі' + ARROW + '</button>' : '') + '</h3>';
}
function src(t, u){ return '<p class="d-src">Джерело: ' + (u ? '<a href="' + esc(u) + '" target="_blank" rel="noopener">' + esc(t) + '</a>' : esc(t)) + '.</p>'; }
function partList(arr, PAL, T){
    return '<span class="cz-bar">' + arr.map(function(v, i){ return v ? '<i class="' + PAL[i][1] + '" style="width:' + (v / T * 100).toFixed(2) + '%"></i>' : ''; }).join('') + '</span>' +
        '<ul class="cz-l">' + arr.map(function(v, i){ return [v, i]; }).filter(function(x){ return x[0]; }).sort(function(a, b){ return b[0] - a[0]; })
            .map(function(x){ return '<li><i class="sw ' + PAL[x[1]][1] + '"></i><span>' + PAL[x[1]][0] + '</span><b>' + fmt(x[0]) + '</b></li>'; }).join('') + '</ul>';
}
var TUT = 'Графа «тутешня» в переписі об’єднує тих, хто назвав свою національність тутешньою, місцевою, поліською або руською.';
function secCensus(p){
    var c = cen(p);
    if (!c) return LY.notes[p.id] ? '<section class="d-sec lys lyc-census" id="sec-L-census">' + lyHead('census', 'Перепис 1921 року', '', 'census') + '<p class="d-lead2">' + esc(LY.notes[p.id]) + '</p></section>' : '';
    var h = '', many = c.rows.length > 1, ru = false, notes = [];
    c.rows.forEach(function(r){
        h += '<div class="cz">' + (many ? '<p class="cz-h"><b>' + esc(r.lab || cap(r.t)) + '</b><span>' + fmt(r.T) + '</span></p>' : '') +
            '<p class="cz-mf">' + fmt(r.m) + NB + plural(r.m, 'чоловік', 'чоловіки', 'чоловіків') + ', ' + fmt(r.k) + NB + plural(r.k, 'жінка', 'жінки', 'жінок') + '</p>';
        if (r.rel) h += '<p class="cz-k">Віра</p>' + partList(r.rel, REL, r.T);
        if (r.nat) { h += '<p class="cz-k">Національність, як її записав перепис</p>' + partList(r.nat, NAT, r.T); if (r.nat[2]) ru = true; }
        else if (r.rel) h += '<p class="cz-note">У рядку про національність суми не сходяться із загальним числом, тому її не показуємо.</p>';
        if (r.nat && r.rel && r.nat[0] > 50 && r.nat[0] > r.rel[0] * 3) notes.push('Перепис записав ' + fmt(r.nat[0]) + NB + plural(r.nat[0], 'особу', 'особи', 'осіб') + ' польської національності' + (many ? ' (' + (r.lab || r.t) + ')' : '') + ', хоча римо-католиків там ' + (r.rel[0] ? 'лише ' + fmt(r.rel[0]) : 'не записано') + '.');
        if (r.nat && r.nat[3] && notes.indexOf(TUT) === -1) notes.push(TUT);
        h += '</div>';
    });
    if (ru) notes.unshift('Русинською перепис 1921 року називав українську національність.');
    if (notes.length) h += '<p class="cz-note">' + notes.map(esc).join(' ') + '</p>';
    if (LY.notes[p.id]) h += '<p class="cz-note">' + esc(LY.notes[p.id]) + '</p>';
    var pgs = c.rows.map(function(r){ return r.pg; }).filter(function(x, i, a){ return a.indexOf(x) === i; });
    var links = pgs.map(function(pg){ return '<a href="https://polona.pl/item-view/33bc9d9c-79f4-43db-b37d-de0392b76861?page=' + pg + '" target="_blank" rel="noopener">' + (pg >= 77 ? 'с.' + NB + (pg - 19) : 'скан') + '</a>'; }).join(', ');
    return '<section class="d-sec lys lyc-census" id="sec-L-census">' + lyHead('census', 'Перепис 1921 року', many ? '' : fmt(c.T), 'census') + h +
        '<p class="d-src">Джерело: Skorowidz miejscowości RP, т. 8: Województwo poleskie (1924), ' + links + '.</p></section>';
}
function secSchool(p){
    var sc = LY.schools.p[p.id]; if (!sc) return '';
    return '<section class="d-sec lys lyc-schools" id="sec-L-schools">' + lyHead('schools', 'Школа, 1925 рік', '', 'schools') +
        '<p class="d-big"><b>' + fmt(sc.pupils) + '</b> ' + plural(sc.pupils, 'дитину', 'дитини', 'дітей') + ' записали до загальної школи' + (sc.teachers ? (sc.teachers === 1 ? ', учив 1' + NB + 'учитель' : ', учили ' + sc.teachers + NB + plural(sc.teachers, 'учитель', 'учителі', 'учителів')) : '') + '.</p>' +
        (sc.addr ? '<p class="d-lead2">Адреса: ' + esc(sc.addr) + '.</p>' : '') +
        '<p class="d-lead2">Стан на 1 грудня 1925 року.</p>' +
        src('Szkoły powszechne w RP w roku szkolnym 1925/26 (1927)', sc.u) +
        (sc.plan ? '<p class="d-lead2"><a href="' + esc(sc.plan.u) + '">' + esc(sc.plan.t) + '</a> — скани й переклад, ДАВО, ф.' + NB + '46.</p>' : '') + '</section>';
}
function placeLink(id){ var q = byId[id]; return '<a href="#' + id + '" data-go="' + id + '">' + esc(q.uk) + '</a>'; }
function secPolls(p){
    var ds = pollsOf(p); if (!ds.length) return '';
    var h = ds.map(function(d){
        var vs = d.v.filter(function(v){ return v !== p.id || d.seat !== p.id; });
        var others = d.v.filter(function(v){ return v !== p.id; });
        return '<div class="pv"><p class="pv-h"><b>Обвід №' + NB + d.no + '</b><span>' + esc(cap(d.at)) + '</span></p>' +
            '<p class="d-lead2">' + (others.length ? 'Разом голосували: ' + others.map(placeLink).join(', ') + (d.x ? '; а також ' + esc(d.x) : '') + '.' : (d.x ? 'До обводу належали: ' + esc(d.x) + '.' : '')) +
            (d.seat !== p.id ? ' Голосували: ' + esc(d.at) + ' (' + placeLink(d.seat) + ').' : '') + '</p>' +
            (d.n ? '<p class="cz-note">' + esc(d.n) + '</p>' : '') + '</div>';
    }).join('');
    return '<section class="d-sec lys lyc-polls" id="sec-L-polls">' + lyHead('polls', 'Вибори до Сейму, 1928', '', 'polls') +
        '<p class="d-lead2">Вибори до Сейму й Сенату відбулися в березні 1928 року. Для них повіт поділили на виборчі обводи.</p>' + h +
        src('Оголошення про поділ Сарненського повіту на виборчі обводи, грудень 1927', ds[0].u) + '</section>';
}
function secBooks(p){
    var allC = p.c || {};
    var hasPeople = (p.biz && p.biz.length) || (p.own && p.own.length) || (p.village && ((p.village.biz || []).length || (p.village.own || []).length));
    var h = '';
    if (p.st === 'entry') {
        if (p.extra) h += '<p class="d-extra">' + esc(p.extra) + '</p>';
        h += chips(allC);
        h += then(p);
        if (hasPeople) h += namesSwitch();
        h += landSec(p.own, 'sec-land') + sections(p.biz, 'sec-');
        if (p.village) {
            var v = p.village;
            h += '<div class="d-village"><h3 class="d-sub">' + esc(v.t) + '</h3>' +
                '<p class="d-subp">' + esc(v.note) + (v.pop ? ' ' + people(v.pop) + '.' : '') + '</p>' +
                landSec(v.own, (p.own && p.own.length) ? 'secv-land' : 'sec-land', GM_NOTE[p.id]) + sections(v.biz, 'secv-') + '</div>';
        }
        if (p.note) h += '<p class="d-note">' + esc(p.note) + '</p>';
        h += sources(p);
    } else if (p.st === 'mention') {
        h += '<p class="d-lead2">Окремого запису в адресних книгах немає. Село згадано в записі гміни.</p>';
        if (p.note) h += '<p class="d-lead">' + esc(p.note) + '</p>';
        h += chips(counts(p.biz, p.own));
        h += then(p);
        if (hasPeople) h += namesSwitch();
        h += landSec(p.own, 'sec-land', '', true) + sections(p.biz, 'sec-');
        var parent = byId[p.gm === 'Висоцьк' ? 'vysotsk' : 'dubrovytsia'];
        h += '<p class="d-src">Джерело: запис ' + (p.gm === 'Висоцьк' ? 'гміни Висоцьк' : 'села й гміни Дубровиця') + ' в адресній книзі 1929 року. <a href="#' + parent.id + '" data-go="' + parent.id + '">Відкрити картку: ' + esc(parent.uk) + '</a></p>';
    } else {
        h += '<p class="d-lead2">В адресних книгах 1929–1930 років цього села немає. До книги потрапляли лише села, де були ремісники, крамниці, млини або великі маєтки.</p>' + then(p);
    }
    return '<section class="d-sec lys lyc-books" id="sec-L-books">' + lyHead('books', p.st === 'entry' ? edLabel(p) : 'Адресні книги 1929–1930', '', 'books') + h + '</section>';
}
function firmLine(f, hid){
    var what = f.w || (f.f ? '«' + f.f + '»' : '');
    var meta = [];
    if (f.s) meta.push('з ' + f.s);
    if (f.a) meta.push(f.a);
    if (f.n && f.k !== 'x') meta.push(f.n);
    var date = f.d.split('-').reverse().join('.');
    return '<li' + (hid ? ' hidden data-more-item' : '') + (YEAR && f.y === YEAR ? ' class="is-y"' : '') + '><span class="fl-n"><span class="pn"' + (orig ? ' lang="pl"' : '') + ' data-uk="' + esc(f.o) + '" data-o="' + esc(f.op) + '">' + esc(orig ? f.op : f.o) + '</span>' +
        (what ? ' — ' + esc(f.k === 'x' ? 'викреслено' : what.charAt(0).toLowerCase() + what.slice(1)) : '') + '</span>' +
        '<small>' + (meta.length ? esc(meta.join(' · ')) + ' · ' : '') + '<a href="' + esc(f.u) + '" target="_blank" rel="noopener" title="' + esc(f.st) + '">' + date + '</a></small></li>';
}
function secFirms(p){
    var fs = firmsOf(p); if (!fs.length) return '';
    var reg = fs.filter(function(f){ return f.k !== 'x'; }), del = fs.filter(function(f){ return f.k === 'x'; });
    var yf = function(f){ return YEAR && f.y === YEAR ? 0 : 1; };
    reg.sort(function(a, b){ return yf(a) - yf(b) || (parseInt(a.s, 10) || a.y) - (parseInt(b.s, 10) || b.y) || cmp(a.o, b.o); });
    del.sort(function(a, b){ return yf(a) - yf(b) || (a.d < b.d ? -1 : 1); });
    var ny = YEAR ? fs.filter(function(f){ return f.y === YEAR; }).length : 0;
    var LIM = Math.max(8, ny), h = '';
    h += '<p class="d-lead2">Оголошення окружного суду про фірми, вписані до торговельного реєстру. Рік після «з» указав сам власник: відколи діяла справа. Адреси подано, як у джерелі.</p>';
    if (ny) h += '<p class="lyb-year d-year"><span>' + records(ny) + ' за ' + YEAR + ' рік — угорі списку</span></p>';
    if (reg.length) h += '<ul class="fl">' + reg.map(function(f, i){ return firmLine(f, i >= LIM && !(YEAR && f.y === YEAR)); }).join('') + '</ul>';
    if (del.length) h += '<h4 class="fl-h">Викреслені з реєстру</h4><ul class="fl">' + del.map(function(f, i){ return firmLine(f, i >= 4 && !(YEAR && f.y === YEAR)); }).join('') + '</ul>';
    if (reg.length > LIM || del.length > 4) h += '<button type="button" class="d-more" data-more="1">Усі ' + records(fs.length) + '</button>';
    return '<section class="d-sec lys lyc-firms" id="sec-L-firms">' + lyHead('firms', 'Торговельний реєстр', ny ? ny + ' за ' + YEAR + ' · ' + fmt(fs.length) + ' усього' : fmt(fs.length), 'firms') + h +
        '<p class="d-src">Джерело: Obwieszczenia Publiczne і Monitor Polski, 1926–1939. Дата біля запису веде на скан оголошення.</p></section>';
}
function secVoters(p, opts){
    var v = LY.voters.p[p.id]; if (!v) return '';
    var h = '';
    if (opts && opts.sur) {
        var hit = (LY.voters.sur[opts.sur] || []).filter(function(x){ return x[0] === p.id; })[0];
        if (hit) h += '<p class="vt-hit">Прізвище <b>' + esc(opts.sur) + '</b>: ' + hit[1] + NB + plural(hit[1], 'особа', 'особи', 'осіб') + ' у списку. <a href="vyborchi-1938.html?village=' + encodeURIComponent(v.q) + '&amp;q=' + encodeURIComponent(opts.sur) + '">Показати поіменно' + ARROW + '</a></p>';
    }
    var nat = v.n ? Math.round(v.native / v.n * 100) : 0, part = v.n < 40;
    if (part) h += '<p class="d-big"><b>' + fmt(v.n) + '</b> ' + plural(v.n, 'особа', 'особи', 'осіб') + '</p><p class="d-lead2">Окремого списку цього села в нас немає: у списках, які є, записано лише ' + fmt(v.n) + NB + plural(v.n, 'особу', 'особи', 'осіб') + ' звідси.</p>';
    else h += '<dl class="d-figs" style="--n:2"><div><dd>' + fmt(v.n) + '</dd><dt>' + plural(v.n, 'особа', 'особи', 'осіб') + ' у списках</dt></div><div><dd>' + nat + '%</dd><dt>жили тут від народження</dt></div></dl>';
    if (v.sub.length) h += '<p class="d-lead2">З них: ' + v.sub.map(function(x){ return esc(x[0]) + ' — ' + fmt(x[1]); }).join(', ') + '.</p>';
    var cc = cen(p);
    if (cc && p.id === 'dubrovytsia') h += '<p class="d-lead2">Для порівняння: перепис 1921 року записав у містечку й селі Дубровиця разом ' + fmt(cc.T) + NB + plural(cc.T, 'особу', 'особи', 'осіб') + ', дорослих і дітей.</p>';
    else if (cc && cc.rows.length === 1 && cc.rows[0].t !== 'село' && v.n > cc.T) h += '<p class="d-lead2">Перепис 1921 року записав тут ' + esc(cc.rows[0].t) + ' з ' + fmt(cc.T) + NB + plural(cc.T, 'мешканцем', 'мешканцями', 'мешканцями') + '.</p>';
    if (v.arr.length && !part) {
        var max = Math.max.apply(null, v.arr.map(function(x){ return x[1]; }));
        var byY = {}; v.arr.forEach(function(x){ byY[x[0]] = x[1]; });
        var cols = '';
        for (var y = 1900; y <= 1938; y++) cols += '<i style="height:' + (byY[y] ? Math.max(8, Math.round(byY[y] / max * 100)) : 0) + '%" title="' + y + ': ' + (byY[y] || 0) + '"></i>';
        var moved = v.arr.reduce(function(s, x){ return s + x[1]; }, 0) + v.arr0;
        h += '<p class="cz-k">Коли оселилися ті, хто жив тут не від народження (' + fmt(moved) + NB + plural(moved, 'особа', 'особи', 'осіб') + ')</p><div class="vt-h" aria-hidden="true">' + cols + '</div><p class="vt-ax"><span>1900</span><span>1920</span><span>1938</span></p>';
    }
    h += '<p class="cz-k">Найчастіші прізвища</p><div class="vt-sur">' + v.top.map(function(x){
        return '<a href="vyborchi-1938.html?village=' + encodeURIComponent(v.q) + '&amp;q=' + encodeURIComponent(x[0]) + '"' + (opts && opts.sur === x[0] ? ' class="is-flash"' : '') + '>' + esc(x[0]) + ' <i>' + x[1] + '</i></a>';
    }).join('') + '</div>';
    h += '<p class="vt-note">Прізвища подано, як у списку, латиницею.</p>';
    if (v.prof.length && !part) h += '<p class="cz-k">Заняття</p><p class="d-lead2">' + v.prof.map(function(x){ return esc(x[0]) + ' — ' + fmt(x[1]); }).join(', ') + '.</p>';
    h += '<p class="d-acts"><a class="d-act" href="vyborchi-1938.html?village=' + encodeURIComponent(v.q) + '">Список поіменно' + ARROW + '</a></p>';
    return '<section class="d-sec lys lyc-voters" id="sec-L-voters">' + lyHead('voters', 'Списки виборців 1938', fmt(v.n), 'voters') + h +
        '<p class="d-src">Джерело: списки виборців 1938 року, ДАРО, фонд 263.</p></section>';
}
function evDate(d){
    var m = ['січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня', 'вересня', 'жовтня', 'листопада', 'грудня'];
    var a = d.split('-');
    if (a.length < 3) return a.length === 2 ? cap(['січень', 'лютий', 'березень', 'квітень', 'травень', 'червень', 'липень', 'серпень', 'вересень', 'жовтень', 'листопад', 'грудень'][+a[1] - 1]) + ' ' + a[0] : a[0];
    return (+a[2]) + NB + m[+a[1] - 1] + ' ' + a[0];
}
function evImg(e, cls){
    if (!e.img) return '';
    return '<a class="' + cls + '" href="' + esc(e.img.f) + '" target="_blank" rel="noopener"><img src="' + esc(e.img.t) + '" alt="' + esc(e.img.c) + '" loading="lazy" decoding="async"><span>' + esc(e.img.c) + '</span></a>';
}
function secEvents(p){
    var es = eventsOf(p); if (!es.length) return '';
    return '<section class="d-sec lys lyc-events" id="sec-L-events">' + lyHead('events', 'Події', es.length) + '<ul class="ev-l">' + es.map(function(e){
        var srcs = [[e.s, e.u]].concat(e.more || []);
        return '<li><p class="ev-d">' + e.y + '</p><div><b>' + esc(e.t) + '</b><p>' + esc(e.x) + '</p>' + evImg(e, 'ev-img') + '<small>' + srcs.map(function(x){ return x[1] ? '<a href="' + esc(x[1]) + '" target="_blank" rel="noopener">' + esc(x[0]) + '</a>' : esc(x[0]); }).join('; ') + '</small></div></li>';
    }).join('') + '</ul></section>';
}
function secGuide(p){
    var g = LY.guide[p.id] || [], par = LY.parish.p[p.id], h = '';
    if (par) h += '<p class="d-lead2">У католицькому довіднику Луцької дієцезії 1932 року ' + esc(p.uk) + ' значиться серед місцевостей римо-католицької парафії в <a href="#' + par + '" data-go="' + par + '">' + (par === 'dubrovytsia' ? 'Дубровиці' : 'Бережниці') + '</a>. <small class="gd-s"><a href="' + esc(LY.parish.u) + '" target="_blank" rel="noopener">' + esc(LY.parish.s) + '</a></small></p>';
    h += g.map(function(x){
        return '<p class="d-lead2">' + esc(x.t) + ' <small class="gd-s"><a href="' + esc(x.u) + '" target="_blank" rel="noopener">' + esc(x.s) + '</a></small></p>';
    }).join('');
    if (!h) return '';
    return '<section class="d-sec lys lyc-guide" id="sec-L-guide">' + lyHead('guide', 'Що ще пишуть джерела', '') + h + '</section>';
}
function secPress(p){
    var a = pressOf(p); if (!a.length) return '';
    var LIM = 6;
    var srt = a.slice().sort(function(x, y){ return (YEAR ? (y.y === YEAR) - (x.y === YEAR) : 0) || (x.d < y.d ? -1 : 1); });
    return '<section class="d-sec lys lyc-press" id="sec-L-press">' + lyHead('press', 'Преса 1921–1939', a.length, 'press') + '<ul class="pr-l">' + srt.map(function(x, i){
        return '<li' + (i >= LIM ? ' hidden data-more-item' : '') + (YEAR && x.y === YEAR ? ' class="is-y"' : '') + '><a href="presa.html?id=' + encodeURIComponent(x.id) + '"><small>' + esc(evDate(x.d)) + '</small><span>' + esc(x.h) + '</span></a></li>';
    }).join('') + '</ul>' + (a.length > LIM ? '<button type="button" class="d-more" data-more="1">Усі ' + a.length + NB + plural(a.length, 'стаття', 'статті', 'статей') + '</button>' : '') + '</section>';
}
function secPhotos(p){
    var a = photosOf(p); if (!a.length) return '';
    var LIM = 9;
    var srt = YEAR ? a.slice().sort(function(x, y){ return (y.yy === YEAR) - (x.yy === YEAR); }) : a;
    return '<section class="d-sec lys lyc-press" id="sec-L-photos">' + lyHead('photos', 'Фото 1921–1939', a.length) + '<div class="ph-g">' + srt.map(function(x, i){
        return '<a href="photo-archive.html?photo=' + encodeURIComponent(x.i) + '"' + (i >= LIM ? ' hidden data-more-item' : '') + ' title="' + esc(x.t + ', ' + x.y) + '"><img src="' + esc(x.u) + '" alt="' + esc(x.t) + '" loading="lazy" decoding="async"><span>' + esc(x.y) + '</span></a>';
    }).join('') + '</div>' + (a.length > LIM ? '<button type="button" class="d-more" data-more="1">Усі ' + a.length + NB + 'фото</button>' : '') + '</section>';
}
var SEC_FN = { census: secCensus, schools: secSchool, firms: secFirms, polls: secPolls, books: secBooks, voters: secVoters, events: secEvents, guide: secGuide, press: secPress, photos: secPhotos };
var SEC_ORDER = ['census', 'schools', 'firms', 'polls', 'books', 'voters', 'events', 'guide', 'press', 'photos'];
function card(p, opts){
    var h = '<h2 class="d-name" tabindex="-1">' + esc(p.uk) + '</h2>';
    var c = cen(p), cm = cenMain(p), adm = '';
    if (p.st === 'entry') adm = p.adm;
    else if (c && c.gm) adm = 'Перепис 1921 року: ' + c.rows[0].t + ' гміни ' + c.gm + (p.gm && p.gm !== c.gm ? '; адресна книга 1929 року — гміна ' + p.gm : '');
    else if (p.gm) adm = 'Гміна ' + p.gm;
    if (adm) h += '<p class="d-adm">' + esc(adm) + '</p>';
    if (p.off) h += '<p class="d-off">' + (p.id === 'richytsia'
        ? 'Де саме лежала Річиця, з книги не видно. На наших аркушах її немає, а серед сіл колишнього Дубровицького району вона не значиться.'
        : 'Село лежить на північ від краю наших аркушів, на аркуші «Городно», якого в нас немає.') + '</p>';
    var f = [];
    var WITH = { 'фільварок': 'з фільварком', 'колонія': 'з колонією', 'залізнична станція': 'зі станцією', 'цегельня': 'з цегельнею', 'осада': 'з осадою' };
    if (cm && cm.T) {
        var extra = c.rows.filter(function(r){ return r.lab !== 'Село Дубровиця' && r !== c.rows[0]; }).map(function(r){ return WITH[r.t] || ''; }).filter(Boolean);
        f.push([fmt(cm.T), plural(cm.T, 'мешканець', 'мешканці', 'мешканців') + ' у 1921' + (p.id === 'dubrovytsia' ? ', містечко' : (extra.length ? ', разом ' + extra.join(' й ') : ''))]);
    } else if (p.pop) f.push([fmt(p.pop), plural(p.pop, 'мешканець', 'мешканці', 'мешканців') + ' за переписом 1921 року']);
    if (p.km != null && p.stn) f.push([km(p.km), 'км до станції ' + p.stn]);
    else if (LY.voters.p[p.id]) { var vn = LY.voters.p[p.id].n; f.push([fmt(vn), plural(vn, 'виборець', 'виборці', 'виборців') + ' у 1938']); }
    if (f.length) h += '<dl class="d-figs" style="--n:' + f.length + '">' + f.map(function(x){ return '<div><dd>' + x[0] + '</dd><dt>' + esc(x[1]) + '</dt></div>'; }).join('') + '</dl>';
    /* розділ вибраного джерела йде першим */
    var first = layer === 'press' ? ['press', 'photos'] : [layer];
    var order = first.concat(SEC_ORDER.filter(function(k){ return first.indexOf(k) === -1; }));
    var secs = order.map(function(k){ var x = SEC_FN[k](p, opts); return x ? [k, x] : null; }).filter(Boolean);
    var toc = secs.filter(function(x){ return !(x[0] === 'books' && p.st === 'absent'); });
    if (toc.length > 1) h += '<nav class="d-toc" aria-label="Розділи картки">' + toc.map(function(x){
        return '<button type="button" class="d-tc lyc-' + (x[0] === 'photos' ? 'press' : x[0]) + '" data-jump="L-' + x[0] + '"><i>' + icon(SEC_IC[x[0]] || x[0]) + '</i>' + SEC[x[0]] + '</button>';
    }).join('') + '</nav>';
    h += secs.map(function(x){ return x[1]; }).join('');
    return h;
}
function refreshCard(keep){
    if (!cur) return;
    var st = body.scrollTop;
    body.innerHTML = card(byId[cur]);
    $('dWhere').innerHTML = whereLine(byId[cur]);
    body.scrollTop = keep ? st : 0;
    updNav();
}
function whereLine(p){
    var l = lyById[layer];
    return '<span class="dw-ic lyc-' + layer + '">' + icon(layer) + '</span><span>На мапі: ' + esc(l.long.charAt(0).toLowerCase() + l.long.slice(1)) + '</span><span class="dw-pos"></span>';
}
function bodyScrollTo(sec){
    var scroller = body;
    var top = sec.offsetTop - 8;
    if (scroller.scrollTo) scroller.scrollTo({ top: top, behavior: RM ? 'auto' : 'smooth' }); else scroller.scrollTop = top;
}
body.addEventListener('click', function(e){
    var j = e.target.closest('[data-jump]');
    if (j) {
        var g = j.getAttribute('data-jump');
        var sec = body.querySelector('#sec-' + g) || body.querySelector('#secv-' + g);
        if (sec) bodyScrollTo(sec);
        if (isMobile() && !drawer.classList.contains('is-full')) setSheet(true);
        return;
    }
    var s = e.target.closest('[data-show]');
    if (s) { setFilter(s.getAttribute('data-show'), { force: true }); return; }
    var mo = e.target.closest('[data-more]');
    if (mo) { var secm = mo.closest('.d-sec'); secm.querySelectorAll('.d-kind[hidden], [data-more-item][hidden]').forEach(function(k){ k.hidden = false; }); mo.remove(); return; }
    var dl = e.target.closest('[data-ly]');
    if (dl) { setLayer(dl.getAttribute('data-ly'), { keepCard: true }); return; }
    var o = e.target.closest('[data-orig]');
    if (o) {
        orig = o.getAttribute('data-orig') === '1';
        body.querySelectorAll('.d-names button').forEach(function(b){ b.setAttribute('aria-pressed', String((b.getAttribute('data-orig') === '1') === orig)); });
        body.querySelectorAll('.pn').forEach(function(sp){
            var uk = sp.getAttribute('data-uk'), ob = sp.getAttribute('data-o');
            sp.innerHTML = nmText(orig ? ob : uk);
            sp.title = (orig ? uk : 'У книзі: ' + ob) + (/…/.test(uk) ? ' Частину слова в скані не прочитано.' : '');
            if (orig) sp.setAttribute('lang', 'pl'); else sp.removeAttribute('lang');
        });
        return;
    }
    var g2 = e.target.closest('[data-go]');
    if (g2) { e.preventDefault(); select(g2.getAttribute('data-go'), { from: 'card' }); }
});

/* навігація «попереднє / наступне» в межах поточного списку */
function sequence(){
    if (lyOn()) return layer === 'polls' ? listOrder().filter(function(p){ return pollsOf(p).length; }) : ranked();
    var seq = filt ? groupStats(filt).vs : listOrder();
    return seq.filter(hasData);
}
function step(d){
    var seq = sequence(), i = seq.map(function(p){ return p.id; }).indexOf(cur);
    var n = seq[i + d]; if (n) select(n.id, { from: 'nav' });
}
var ORDER_WORD = { census: 'за кількістю мешканців', schools: 'за кількістю учнів', firms: 'за кількістю записів', polls: 'за списком сіл', books: 'за списком сіл', voters: 'за кількістю виборців', press: 'за кількістю статей і фото' };
function updNav(){
    var seq = sequence(), i = seq.map(function(p){ return p.id; }).indexOf(cur);
    $('dPrev').disabled = i <= 0; $('dNext').disabled = i === -1 || i >= seq.length - 1;
    var w = filt ? 'за кількістю записів' : ORDER_WORD[layer];
    $('dPrev').title = 'Попереднє село ' + w; $('dNext').title = 'Наступне село ' + w;
    $('dPrev').setAttribute('aria-label', $('dPrev').title); $('dNext').setAttribute('aria-label', $('dNext').title);
    var pos = $('dWhere').querySelector('.dw-pos'); if (pos) pos.textContent = i >= 0 ? (i + 1) + ' / ' + seq.length : '';
}
$('dPrev').addEventListener('click', function(){ step(-1); });
$('dNext').addEventListener('click', function(){ step(1); });

/* ── Спливна картка для сіл, яких немає в книгах ── */
var popup = L.popup({ className: 'm-pop', maxWidth: 260, minWidth: 250, autoPanPadding: [30, 30], closeButton: true });
map.on('popupclose', function(){ if (!cur) writeHash(); });
function openAbsent(p){
    var a = p.atlas;
    var h = '<div class="pp"><h3>' + esc(p.uk) + '</h3><p>У джерелах 1921–1939 років, зібраних на цій мапі, окремих даних про це село немає.</p>';
    if (a) h += '<p>1798: ' + (a.people ? people(a.people) : 'на атласі, без чисел') + '.</p><div class="pp-a"><a href="atlas-1798.html#' + esc(a.slug) + '">Атлас 1798 року' + ARROW + '</a><a href="poselennia.html?p=' + esc(a.slug) + '">Сторінка села' + ARROW + '</a></div>';
    h += '</div>';
    Object.keys(markers).forEach(function(k){ markers[k].closeTooltip(); });
    popup.setLatLng(ll(p.x, p.y)).setContent(h).openOn(map);
}

function setSheet(full){ drawer.classList.toggle('is-full', !!full); }
function flyTo(p){
    if (p.x == null) return;
    var z = Math.max(map.getZoom(), Math.min(fitZ + 1.75, M.zmax - .5));
    var target = map.project(ll(p.x, p.y), z);
    var size = map.getSize();
    if (!isMobile()) {
        var leftEdge = panelRight(), rightEdge = root.getBoundingClientRect().width - ($('mDrawer').getBoundingClientRect().width + 36);
        target = target.subtract([(leftEdge + rightEdge) / 2 - size.x / 2, 0]);
    } else {
        /* село має бути видно над шторкою */
        var visible = size.y - Math.min(drawer.getBoundingClientRect().height, size.y * .6);
        target = target.add([0, size.y / 2 - visible / 2]);
    }
    var c = map.unproject(target, z);
    if (RM) map.setView(c, z, { animate: false }); else map.flyTo(c, z, { duration: .7 });
}
function updRail(){
    var narrow = !isMobile() && window.innerWidth < 1440;
    root.classList.toggle('rail', narrow && root.classList.contains('has-drawer') && !railOpen);
}
var railOpen = false;
$('mRail').addEventListener('click', function(){ railOpen = true; updRail(); var q = $('mQuery'); if (q) q.focus({ preventScroll: true }); });
function select(id, opts){
    opts = opts || {};
    var p = byId[id];
    if (!p) return;
    if (!hasData(p)) {
        if (cur) close(true);
        if (!opts.noFly) flyTo(p);
        setTimeout(function(){ openAbsent(p); }, opts.noFly || RM ? 0 : 500);
        if (history.replaceState) history.replaceState(null, '', '#' + id);
        return;
    }
    map.closePopup();
    if (evOpen != null) closeEvent();
    if (p.x == null && p.off && p.id !== 'richytsia' && !opts.noFly) {
        var v = byId.vysotsk; fit(L.latLngBounds(ll(v.x - 1800, 1400), ll(v.x + 1800, -300)), { animate: true });
    }
    if (!cur) opener = document.activeElement;
    if (cur && cur !== id) { var pe = plEl(cur); if (pe) pe.classList.remove('is-sel'); onTop(cur, false); }
    cur = id;
    $('mHint').classList.add('is-off');
    $('dWhere').innerHTML = whereLine(p);
    body.innerHTML = card(p, opts);
    body.scrollTop = 0;
    if (!RM) { body.classList.remove('is-in'); void body.offsetWidth; body.classList.add('is-in'); }
    var wasOpen = root.classList.contains('has-drawer');
    root.classList.add('has-drawer');
    if (opts.from !== 'rail-keep') railOpen = false;
    updRail();
    if (isMobile() && !wasOpen) setSheet(false);
    var e = plEl(id); if (e) e.classList.add('is-sel');
    onTop(id, true);
    document.querySelectorAll('[data-pid].is-active').forEach(function(r){ r.classList.remove('is-active'); });
    document.querySelectorAll('.m-row[data-pid="' + id + '"], .gr-v[data-pid="' + id + '"], .lyb-d[data-pid="' + id + '"]').forEach(function(r){ r.classList.add('is-active'); if (opts.from === 'map') r.scrollIntoView({ block: 'nearest' }); });
    Object.keys(markers).forEach(function(k){ markers[k].closeTooltip(); });
    updNav();
    writeHash();
    if (isMobile() && opts.from !== 'hash' && opts.from !== 'nav') scrollToMap();
    if (!opts.noFly) setTimeout(function(){ flyTo(p); }, isMobile() ? 60 : 0);
    if (opts.who) {
        var hitEl = [].slice.call(body.querySelectorAll('.pn')).filter(function(sp){ return sp.getAttribute('data-o') === opts.who; })[0];
        if (hitEl) {
            var hp = hitEl.closest('[hidden]'); if (hp) hp.hidden = false;
            hitEl.classList.add('is-flash'); setTimeout(function(){ var sec = hitEl.closest('.d-sec'); if (sec) bodyScrollTo(sec); if (isMobile()) setSheet(true); }, 80);
        }
    } else if (opts.sur) {
        var vs = body.querySelector('#sec-L-voters'); if (vs) setTimeout(function(){ bodyScrollTo(vs); if (isMobile()) setSheet(true); }, 80);
    } else if (opts.from === 'list' || opts.from === 'nav') { var n = body.querySelector('.d-name'); if (n) n.focus({ preventScroll: true }); }
    schedulePlace();
}
function close(keepHash){
    if (!cur) return;
    var e = plEl(cur); if (e) e.classList.remove('is-sel');
    onTop(cur, false);
    document.querySelectorAll('[data-pid].is-active').forEach(function(r){ r.classList.remove('is-active'); });
    cur = null;
    root.classList.remove('has-drawer');
    railOpen = false; updRail(); setSheet(false);
    if (!keepHash) writeHash();
    if (opener && document.body.contains(opener) && opener.offsetParent && opener.focus) opener.focus({ preventScroll: true });
    else map.getContainer().focus({ preventScroll: true });
    opener = null;
    schedulePlace();
}
$('dClose').addEventListener('click', function(){ close(); });

/* шторка на телефоні: тягнути за ручку або натиснути на неї */
(function(){
    var h = $('dHandle'), y0 = null, moved = 0;
    h.addEventListener('click', function(){ if (Math.abs(moved) < 6) setSheet(!drawer.classList.contains('is-full')); moved = 0; });
    h.addEventListener('pointerdown', function(e){ y0 = e.clientY; moved = 0; h.setPointerCapture && h.setPointerCapture(e.pointerId); });
    h.addEventListener('pointermove', function(e){ if (y0 != null) moved = e.clientY - y0; });
    h.addEventListener('pointerup', function(){
        if (y0 == null) return;
        if (moved < -40) setSheet(true);
        else if (moved > 60) { if (drawer.classList.contains('is-full')) setSheet(false); else close(); }
        y0 = null;
    });
})();

/* ── Інструменти ── */
function zoomBy(d){
    var size = map.getSize(), left = panelRight(), right = drawerLeft();
    var cx = isMobile() ? size.x / 2 : (left + Math.min(right, size.x)) / 2;
    var z = Math.max(map.getMinZoom(), Math.min(map.getMaxZoom(), map.getZoom() + d));
    map.setZoomAround(L.point(cx, size.y / 2), z, { animate: !RM });
}
root.querySelector('.m-zoom').addEventListener('click', function(e){
    var b = e.target.closest('button'); if (!b) return;
    zoomBy(b.getAttribute('data-zoom') === 'in' ? .5 : -.5);
});
root.querySelector('.m-tools').addEventListener('click', function(e){
    var b = e.target.closest('.m-pill'); if (!b) return;
    var a = b.getAttribute('data-act');
    if (a === 'raion') fit(RAION, { animate: true });
    else if (a === 'all') fit(FULL, { animate: true });
    else if (a === 'soft') setSoft(!soft);
    else if (a === 'labels') setLabels(!labelsOn);
    else if (a === 'sheets') toggleSheets();
});
map.on('movestart', function(){ root.classList.add('is-moving'); });
map.on('moveend', function(){ root.classList.remove('is-moving'); updIndex(); schedulePlace(); });
var lastZk = 0;
map.on('zoomend', function(){ zoomLevel(); updIndex(); var z = zk(); if (lyOn() && Math.abs(z - lastZk) > .04) { lastZk = z; paint(); } schedulePlace(); });

/* на сенсорному телефоні мапу пересувають двома пальцями, а одним гортають сторінку */
if (COARSE && isMobile()) {
    map.dragging.disable();
    var tip = $('m2f'), tt = 0;
    map.getContainer().addEventListener('touchmove', function(e){
        if (e.touches.length === 1) { tip.classList.add('is-on'); clearTimeout(tt); tt = setTimeout(function(){ tip.classList.remove('is-on'); }, 1100); }
    }, { passive: true });
}

/* ── Аркуші в розділі § 1 ── */
var cs = $('cSheets');
if (cs) {
    cs.innerHTML = D.sheets.map(function(s){
        return '<button type="button" class="c-sheet" data-sheet="' + s.id + '"><img src="mapa-1929-arkush-' + s.id + '.webp" alt="" width="480" height="300" loading="lazy" decoding="async">' +
            '<b>' + esc(s.uk) + '</b><span>' + esc(s.pl) + ', ' + esc(s.code) + '. Видання ' + s.year + NB + 'року.</span></button>';
    }).join('');
    cs.addEventListener('click', function(e){
        var b = e.target.closest('.c-sheet'); if (!b) return;
        var s = D.sheets.filter(function(x){ return x.id === b.getAttribute('data-sheet'); })[0];
        document.getElementById('mapa').scrollIntoView({ behavior: RM ? 'auto' : 'smooth' });
        setTimeout(function(){ showSheet(s); }, RM ? 0 : 400);
    });
}

/* ── Ключ значків у § 3 ── */
var ck = $('cKeys');
if (ck) ck.innerHTML = G.map(function(g){ return '<div class="c-key g-' + g.id + '"><i>' + icon(g.id) + '</i><div><b>' + esc(g.uk) + '</b>' + (g.sub ? '<span>' + esc(g.sub) + '</span>' : '') + '</div></div>'; }).join('');

/* ── Шкала 1921–1939: події, джерела, рік для реєстру й преси ── */
var tl = $('mTime'), evc = $('mEvc'), evOpen = null;
var NY = Y1 - Y0 + 1;
function xOf(y, f){ return ((y - Y0) + (f == null ? .5 : f)) / NY * 100; }
function evFrac(d){ var a = d.split('-'); return a.length > 1 ? ((+a[1] - 1) + (a[2] ? (+a[2] - 1) / 31 : .5)) / 12 : .5; }
function yearCounts(){
    var c = {}, seen = {};
    for (var y = Y0; y <= Y1; y++) c[y] = 0;
    if (layer === 'firms') Object.keys(LY.firms.p).forEach(function(k){ LY.firms.p[k].forEach(function(f){ if (c[f.y] != null) c[f.y]++; }); });
    else if (layer === 'press') {
        Object.keys(LY.press.p).forEach(function(k){ LY.press.p[k].forEach(function(a){ if (!seen[a.id] && c[a.y] != null) { seen[a.id] = 1; c[a.y]++; } }); });
        Object.keys(LY.photos.p).forEach(function(k){ LY.photos.p[k].forEach(function(a){ if (!seen[a.i] && c[a.yy] != null) { seen[a.i] = 1; c[a.yy]++; } }); });
    } else return null;
    return c;
}
var SRC_Y = [['census', 1921, .5, 'Перепис'], ['schools', 1925, .9, 'Школи'], ['polls', 1928, .2, 'Вибори'], ['books', 1929, 1, 'Адресні книги'], ['voters', 1938, .5, 'Виборці']];
/* події, що на шкалі ближчі за третину року, показуємо однією точкою з числом */
function evGroups(){
    var list = LY.events.map(function(e, i){ return { i: i, x: xOf(e.y, evFrac(e.d)) }; }).filter(function(o){ return !LY.events[o.i].L; })
        .sort(function(a, b){ return a.x - b.x; });
    var gs = [], gap = 100 / NY * .34;
    list.forEach(function(o){ var g = gs[gs.length - 1]; if (g && o.x - g.x1 < gap) { g.ids.push(o.i); g.x1 = o.x; } else gs.push({ ids: [o.i], x0: o.x, x1: o.x }); });
    gs.forEach(function(g){ g.x = (g.x0 + g.x1) / 2; });
    return gs;
}
function renderTime(){
    if (!tl) return;
    var c = yearCounts(), max = 1, y;
    if (c) for (y = Y0; y <= Y1; y++) max = Math.max(max, c[y]);
    var pick = !!c, gs = evGroups(), nEv = LY.events.filter(function(e){ return !e.L; }).length;
    var h = '<div class="mt-cap"><b>1921–1939</b><span>' + (pick
        ? (layer === 'firms' ? 'Стовпчики — записи реєстру за роками. Натисніть рік, щоб показати тільки його.' : 'Стовпчики — статті й фото за роками. Натисніть рік, щоб показати тільки його.')
        : 'Угорі — джерела, унизу — ' + nEv + NB + plural(nEv, 'подія', 'події', 'подій') + '. Натисніть точку, щоб прочитати, звідки це відомо.') + '</span>' +
        (YEAR ? '<button type="button" class="mt-all" data-y="' + YEAR + '">Усі роки</button>' : '') + '</div>';
    h += '<div class="mt-sc"><div class="mt-in' + (pick ? ' can-pick' : '') + '"><div class="mt-lanes" aria-hidden="true"><span>джерела</span><span>' + (pick ? 'роки' : '') + '</span><span>події</span></div><div class="mt-tr">';
    var band = { census: [1921, 1921], schools: [1925, 1925], polls: [1928, 1928], books: [1929, 1930], voters: [1938, 1938], firms: [1926, 1939], press: [1921, 1939] }[layer];
    h += '<span class="mt-band lyc-' + layer + '" style="left:' + xOf(band[0], 0) + '%;width:' + ((band[1] - band[0] + 1) / NY * 100) + '%"></span>';
    for (y = Y0; y <= Y1; y++) {
        var v = c ? c[y] : 0;
        h += '<button type="button" class="mt-y' + (YEAR === y ? ' is-on' : '') + '" data-y="' + y + '" style="left:' + xOf(y, 0) + '%;width:' + (100 / NY) + '%"' +
            (pick ? ' aria-pressed="' + (YEAR === y) + '" aria-label="' + y + ': ' + v + '" title="' + y + ': ' + v + '"' : ' tabindex="-1" aria-hidden="true"') + '>' +
            (c ? '<i style="height:' + (v ? Math.max(3, Math.round(Math.sqrt(v / max) * 22)) : 0) + 'px"></i>' : '') + '<span>' + (y % 2 ? y : '') + '</span></button>';
    }
    h += '<span class="mt-axis"></span>';
    SRC_Y.forEach(function(sy){
        h += '<button type="button" class="mt-src lyc-' + sy[0] + (layer === sy[0] ? ' is-on' : '') + '" data-src="' + sy[0] + '" style="left:' + xOf(sy[1], sy[2]) + '%" title="Показати на мапі: ' + esc(lyById[sy[0]].long) + '" aria-label="' + esc(lyById[sy[0]].long) + '"><i>' + icon(sy[0]) + '</i><span>' + esc(sy[3]) + '</span></button>';
    });
    gs.forEach(function(g){
        var one = g.ids.length === 1, e = LY.events[g.ids[0]];
        var t = g.ids.map(function(i){ return LY.events[i].y + ': ' + LY.events[i].t; }).join('\n');
        var on = g.ids.indexOf(evOpen) !== -1 || (evOpen === 'g' + g.ids.join('-'));
        h += '<button type="button" class="mt-e' + (one ? '' : ' is-many') + (on ? ' is-on' : '') + '" data-e="' + g.ids.join('-') + '" style="left:' + g.x + '%" title="' + esc(t) + '" aria-label="' + esc(t.replace(/\n/g, '; ')) + '">' + (one ? '' : g.ids.length) + '</button>';
    });
    h += '</div></div></div>';
    tl.innerHTML = h;
}
function placeEvc(){
    if (isMobile()) { evc.style.left = ''; return; }
    var r = root.getBoundingClientRect(), left = panelRight() + parseFloat(getComputedStyle(root).getPropertyValue('--gap') || 18);
    evc.style.left = left + 'px';
    evc.style.bottom = (r.bottom - tl.getBoundingClientRect().top + 10) + 'px';
}
function evHtml(e){
    var srcs = [[e.s, e.u]].concat(e.more || []);
    return '<p class="evc-d">' + esc(evDate(e.d)) + '</p><h3>' + esc(e.t) + '</h3><p>' + esc(e.x) + '</p>' + evImg(e, 'evc-img') +
        '<p class="evc-s">' + (srcs.length > 1 ? 'Джерела: ' : 'Джерело: ') + srcs.map(function(x){ return x[1] ? '<a href="' + esc(x[1]) + '" target="_blank" rel="noopener">' + esc(x[0]) + '</a>' : esc(x[0]); }).join('; ') + '</p>' +
        (e.p.length ? '<div class="evc-p">' + e.p.map(function(id){ return '<button type="button" data-pid="' + id + '">' + esc(byId[id].uk) + ARROW + '</button>'; }).join('') + '</div>' : '');
}
function openEvent(key){
    var ids = String(key).split('-').map(Number), x = '<button type="button" class="evc-x" aria-label="Закрити"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>';
    if (ids.length > 1) {
        evOpen = 'g' + ids.join('-');
        evc.innerHTML = x + '<p class="evc-d">' + ids.length + NB + plural(ids.length, 'подія', 'події', 'подій') + '</p><ul class="evc-list">' + ids.map(function(i){
            var e = LY.events[i]; return '<li><button type="button" data-ev="' + i + '"><small>' + esc(evDate(e.d)) + '</small>' + esc(e.t) + '</button></li>';
        }).join('') + '</ul>';
        evc.hidden = false; root.classList.add('has-evc'); placeEvc(); renderTime(); return;
    }
    var i = ids[0], e = LY.events[i]; if (!e) return;
    evOpen = i;
    evc.innerHTML = x + evHtml(e) + (isMobile() && e.p.length ? '<button type="button" class="evc-show">Показати на мапі</button>' : '');
    evc.hidden = false; root.classList.add('has-evc'); placeEvc();
    renderTime();
    root.querySelectorAll('.pl.is-ev').forEach(function(q){ q.classList.remove('is-ev'); });
    e.p.forEach(function(id){ var pe = plEl(id); if (pe) pe.classList.add('is-ev'); });
    if (!isMobile()) evFit(e);
    schedulePlace();
}
function evFit(e){
    var pts = e.p.map(function(id){ return byId[id]; }).filter(function(q){ return q.x != null; }).map(function(q){ return ll(q.x, q.y); });
    if (!pts.length) return;
    var pd = padFor(), left = isMobile() ? pd.tl[0] : Math.max(pd.tl[0], panelRight() + evc.offsetWidth + 40);
    var bottom = isMobile() ? pd.br[1] : root.getBoundingClientRect().bottom - evc.getBoundingClientRect().top + 30;
    map.fitBounds(L.latLngBounds(pts), { paddingTopLeft: [left, 60], paddingBottomRight: [pd.br[0], bottom], maxZoom: Math.max(map.getZoom(), fitZ + .5), animate: !RM });
}
function closeEvent(){
    if (evOpen == null) return;
    evOpen = null; evc.hidden = true; evc.innerHTML = ''; root.classList.remove('has-evc');
    root.querySelectorAll('.pl.is-ev').forEach(function(x){ x.classList.remove('is-ev'); });
    renderTime(); schedulePlace();
}
if (tl) {
    tl.addEventListener('click', function(e){
        var ev = e.target.closest('[data-e]');
        if (ev) { var key = ev.getAttribute('data-e'); var same = (evOpen === (key.indexOf('-') !== -1 ? 'g' + key : +key)); closeEvent(); if (!same) openEvent(key); return; }
        var sr = e.target.closest('[data-src]'); if (sr) { setLayer(sr.getAttribute('data-src')); return; }
        var y = e.target.closest('[data-y]');
        if (y && (tl.querySelector('.can-pick') || y.classList.contains('mt-all'))) setYear(+y.getAttribute('data-y'));
    });
    evc.addEventListener('click', function(e){
        if (e.target.closest('.evc-x')) { closeEvent(); return; }
        var li = e.target.closest('[data-ev]'); if (li) { var n = li.getAttribute('data-ev'); closeEvent(); openEvent(n); return; }
        if (e.target.closest('.evc-show')) { var ev = LY.events[evOpen]; scrollToMap(); setTimeout(function(){ evFit(ev); }, RM ? 0 : 350); return; }
        var b = e.target.closest('[data-pid]'); if (b) select(b.getAttribute('data-pid'), { from: 'list' });
    });
    window.addEventListener('resize', function(){ if (evOpen != null) placeEvc(); });
}

/* ── Лічильники й тексти ── */
var entries = P.filter(function(p){ return p.st === 'entry'; });
var onMap = P.filter(function(p){ return p.x != null; }).length;
$('cEntries').textContent = LAYERS.length;
$('cEntriesW').textContent = 'джерел про ці роки';
$('cOnMap').textContent = onMap;
$('cOnMapW').textContent = plural(onMap, 'місце', 'місця', 'місць') + ' на мапі';
var fE = $('fEntries'); if (fE) fE.textContent = entries.length;
/* ділянки маєтків у згаданих селах — це ті самі рядки, що в записі гміни, тому їх не рахуємо вдруге */
var rows = PEOPLE.filter(function(x){ var p = byId[x.pid]; return !x.r && !(p.st === 'mention' && /^маєток/.test(x.d)); }).length;
var fP = $('fPeople'); if (fP) fP.textContent = fmt(rows);
var how = $('cHow');
if (how) {
    var only30 = entries.filter(function(p){ var e = (p.src || []).map(function(s){ return s.ed; }); return e.length && e.indexOf(1929) === -1 && p.id !== 'kolky'; }).map(function(p){ return p.uk; });
    how.textContent += ' Запис про Колки взято з видання 1930 року, бо в цифровій копії книги 1929 року бракує сторінок 1083–1086.' +
        (only30.length ? ' З видання 1930 року взято також записи сіл ' + only30.join(', ').replace(/, ([^,]*)$/, ' й $1') + '.' : '');
}

/* ── На телефоні заголовок стоїть над мапою, а опис — під нею ── */
(function(){
    var t = root.querySelector('.m-title'), mw = root.querySelector('.m-mapwrap'), pnl = root.querySelector('.m-panel'),
        ab = $('mAbout'), abm = $('mAboutM');
    function place(){
        if (isMobile()) {
            if (t.parentNode !== root) root.insertBefore(t, pnl);
            if (ab.parentNode !== abm) abm.appendChild(ab);
        } else {
            if (t.parentNode !== pnl) pnl.insertBefore(t, $('mAboutM'));
            if (ab.parentNode !== t) t.appendChild(ab);
        }
    }
    place();
    var mq = window.matchMedia('(max-width: 900px)');
    if (mq.addEventListener) mq.addEventListener('change', function(){ place(); setTimeout(function(){ map.invalidateSize(); onResize(); }, 50); });
})();

/* ── Старт ── */
renderTime();
setTab('what');
setFitZoom();
fit(RAION);
/* позначки з’являються лише після того, як мапа має вигляд, тому шар ставимо після fit */
setLayer(/^#(f=|l=books)/.test(location.hash) ? 'books' : 'census', { quiet: true });
zoomLevel();
updIndex();
setTimeout(placeLabels, 60);
function onResize(){ setFitZoom(); zoomLevel(); updRail(); updIndex(); schedulePlace(); }
window.addEventListener('resize', onResize);
function fromHash(){
    var h = decodeURIComponent(location.hash.replace('#', ''));
    if (!h) return;
    var parts = h.split('&'), q = {}, id = null;
    parts.forEach(function(x){ var m = /^(l|f|y)=(.+)$/.exec(x); if (m) q[m[1]] = m[2]; else if (x) id = x; });
    if (q.f) { if (gById[q.f] && filt !== q.f) setFilter(q.f, { force: true }); }
    else if (q.l && lyById[q.l] && q.l !== layer) setLayer(q.l, id ? { quiet: true, keepCard: true } : {});
    if (q.y && /^\d{4}$/.test(q.y) && (layer === 'firms' || layer === 'press') && +q.y !== YEAR) setYear(+q.y);
    if (id && byId[id] && id !== cur) select(id, { from: 'hash' });
}
setTimeout(fromHash, 200);
window.addEventListener('hashchange', fromHash);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(schedulePlace);
})();
