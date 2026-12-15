/* Мапа 1929 року — зшиті аркуші WIG 1:100 000 і записи адресних книг 1929–1930 рр.
   Дані: mapa-1929-data.js (window.MAPA_1929). Плитки: mapa-1929/{z}/{x}/{y}.webp */
(function(){
'use strict';
var D = window.MAPA_1929;
if (!D || !window.L) return;
var M = D.map, P = D.places, byId = {};
P.forEach(function(p){ byId[p.id] = p; });

var $ = function(id){ return document.getElementById(id); };
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function fmt(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
function plural(n, a, b, c){ var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14)) ? b : c; }
function km(v){ return String(v).replace('.', ','); }
var ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>';
var EXT = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 3h4v4M13 3 7 9M12 9.5V13H3V4h3.5"/></svg>';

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
    bounds: FULL, noWrap: true, keepBuffer: 3, className: 'm-tiles'
}).addTo(map);
map.setMaxBounds(FULL.pad(0.18));

/* межі аркушів і аркуш, якого немає */
D.sheets.forEach(function(s){
    L.polyline([ll(s.x0, s.y0), ll(s.x1, s.y0), ll(s.x1, s.y1), ll(s.x0, s.y1), ll(s.x0, s.y0)], { className: 'm-seam', interactive: false }).addTo(map);
});
var ms = M.missing;
L.rectangle(L.latLngBounds(ll(ms.x0, ms.y1), ll(ms.x1, ms.y0)), { className: 'm-missing', interactive: false }).addTo(map);
L.marker(ll((ms.x0 + ms.x1) / 2, (ms.y0 + ms.y1) / 2), {
    icon: L.divIcon({ className: 'm-note-l', html: '<b>Аркуш «' + esc(ms.uk) + '»</b>' + esc(ms.code) + '. Скану цього аркуша в нас немає.', iconSize: [240, 70], iconAnchor: [120, 35] }),
    interactive: false, keyboard: false
}).addTo(map);
var dab = D.sheets.filter(function(s){ return s.id === 'dabrowica'; })[0];
L.marker(ll(byId.vysotsk.x, -36), {
    icon: L.divIcon({ className: 'm-note-l', html: '<b>Вище — аркуш «Городно»</b>Його в нас немає: Тумень і Городище поза мапою.', iconSize: [380, 46], iconAnchor: [190, 46] }),
    interactive: false, keyboard: false
}).addTo(map);

/* ── Позначки ── */
var TOWNS = { dubrovytsia: 1, vysotsk: 1, berezhnytsia: 1 };
/* підписи, які ставимо ліворуч від позначки, щоб не наїжджали на сусідів */
var LEFT = { liutynsk: 1, 'rudnia-berezhnytsia': 1, berestia: 1, krupove: 1, bile: 1 };
var SHORT = { 'rudnia-berezhnytsia': 'Рудня' };
function dotSize(p){
    if (p.st !== 'entry' || !p.pop) return p.st === 'mention' ? 11 : 9;
    var s = Math.sqrt(p.pop);
    return Math.round(Math.max(10, Math.min(22, 10 + (s - 24) * .36)));
}
function dotClass(p){ return 'm-dot st-' + p.st + (TOWNS[p.id] ? ' town' : ''); }
function rank(p){ return TOWNS[p.id] ? 0 : (p.st === 'entry' ? 1 : 2); }

var markers = {};
P.forEach(function(p){
    if (p.x == null) return;
    var s = dotSize(p), box = s + 14;
    var m = L.marker(ll(p.x, p.y), {
        icon: L.divIcon({ className: 'm-pin', html: '<span class="' + dotClass(p) + '" style="--s:' + s + 'px"></span>', iconSize: [box, box], iconAnchor: [box / 2, box / 2] }),
        keyboard: true, title: p.uk, riseOnHover: true, zIndexOffset: (2 - rank(p)) * 100
    }).addTo(map);
    var left = !!LEFT[p.id];
    m.bindTooltip(esc(SHORT[p.id] || p.uk), { permanent: true, direction: left ? 'left' : 'right', offset: [left ? -(s / 2 + 3) : s / 2 + 3, 0], className: 'm-lbl r-' + rank(p), interactive: false });
    m.on('click', function(){ select(p.id, { from: 'map' }); });
    m.on('mouseover', function(){ hot(p.id, true); });
    m.on('mouseout', function(){ hot(p.id, false); });
    m.on('keypress', function(e){ if (e.originalEvent.key === 'Enter') select(p.id, { from: 'map' }); });
    markers[p.id] = m;
});
function pinEl(id){ var m = markers[id]; return m && m.getElement(); }
function lblEl(id){ var m = markers[id], t = m && m.getTooltip(); return t && t.getElement(); }

/* межа району: усі села з записами + згадані */
var raionPts = P.filter(function(p){ return p.x != null && p.raion !== false; }).map(function(p){ return ll(p.x, p.y); });
var RAION = L.latLngBounds(raionPts);

function padFor(){
    if (isMobile()) return { tl: [20, 20], br: [20, 20] };
    var left = root.querySelector('.m-panel').getBoundingClientRect().right - root.getBoundingClientRect().left + 24;
    var right = root.classList.contains('has-drawer') ? 420 : 80;
    return { tl: [left, 30], br: [right, 30] };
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

/* видимість підписів залежно від масштабу */
function labelLevel(){
    var z = map.getZoom(), d = z - fitZ;
    var lvl = d < -.3 ? 0 : (d < 1.2 ? 1 : 2);
    root.classList.remove('zl-0', 'zl-1', 'zl-2');
    root.classList.add('zl-' + lvl);
}

/* ── Схема аркушів і масштаб ── */
var svg = $('mIndexSvg'), SC = 300 / M.W, NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs, parent){ var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
D.sheets.forEach(function(s){
    var g = el('g', { 'class': 'mi-cell', tabindex: '0', role: 'button', 'aria-label': 'Аркуш «' + s.uk + '», ' + s.year }, svg);
    var x = s.x0 * SC, y = s.y0 * SC, w = (s.x1 - s.x0) * SC, h = (s.y1 - s.y0) * SC;
    el('rect', { x: x + .5, y: y + .5, width: w - 1, height: h - 1, rx: 3 }, g);
    var t = el('text', { x: x + 7, y: y + 20 }, g); t.textContent = s.short || s.uk;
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
    // масштаб
    var pxKm = (M.K / 111.2) * Math.pow(2, map.getZoom() - M.zmax);
    var steps = [.25, .5, 1, 2, 5, 10, 20], km_ = steps[0];
    for (var i = 0; i < steps.length; i++) { if (steps[i] * pxKm <= 120) km_ = steps[i]; }
    var bar = $('mScale');
    bar.querySelector('i').style.width = Math.round(km_ * pxKm) + 'px';
    bar.querySelector('span').textContent = (km_ < 1 ? fmt(km_ * 1000) + ' м' : km_ + ' км');
}

/* ── Список ── */
var GROUPS = [
    { id: 'Дубровиця', t: 'Гміна Дубровиця, Сарненський повіт' },
    { id: 'Висоцьк', t: 'Гміна Висоцьк, Столинський повіт' },
    { id: 'Любиковичі', t: 'Гміна Любиковичі, Сарненський повіт' },
    { id: 'other', t: 'Гміни Столин і Вичівка' },
    { id: 'absent', t: 'Інші села на мапі' }
];
function groupOf(p){
    if (p.st === 'absent') return 'absent';
    if (p.gm === 'Столин' || p.gm === 'Вичівка') return 'other';
    return p.gm;
}
function rowMeta(p){
    if (p.off) return 'поза мапою';
    if (p.st === 'entry') return p.pop ? fmt(p.pop) : '';
    if (p.st === 'mention') return 'у записі гміни';
    return p.h ? p.h + ' буд.' : '';
}
var ORDER = { entry: 0, mention: 1, absent: 2 };
var list = $('mList'), query = '', filt = null;
function renderList(){
    var q = query.trim().toLowerCase(), html = '', shown = 0;
    GROUPS.forEach(function(g){
        var items = P.filter(function(p){ return groupOf(p) === g.id && (!q || p.uk.toLowerCase().indexOf(q) !== -1); });
        if (!items.length) return;
        items.sort(function(a, b){ return (ORDER[a.st] - ORDER[b.st]) || (TOWNS[b.id] ? 1 : 0) - (TOWNS[a.id] ? 1 : 0) || a.uk.localeCompare(b.uk, 'uk'); });
        html += '<div class="m-group"><span>' + esc(g.t) + '</span><span>' + (g.id === 'absent' ? 'будинків' : 'мешканців') + '</span></div>';
        items.forEach(function(p){
            shown++;
            var dim = filt && p.f.indexOf(filt) === -1;
            html += '<button type="button" class="m-row st-' + p.st + (dim ? ' is-dim' : '') + (cur === p.id ? ' is-active' : '') + '" data-id="' + p.id + '">' +
                '<span class="' + dotClass(p) + '"></span><span class="m-row-n">' + esc(p.uk) + '</span><span class="m-row-m">' + esc(rowMeta(p)) + '</span></button>';
        });
    });
    list.innerHTML = shown ? html : '<p class="m-empty">Такого села в списку немає.</p>';
}
list.addEventListener('click', function(e){ var b = e.target.closest('.m-row'); if (b) select(b.getAttribute('data-id'), { from: 'list' }); });
list.addEventListener('mouseover', function(e){ var b = e.target.closest('.m-row'); if (b) hot(b.getAttribute('data-id'), true); });
list.addEventListener('mouseout', function(e){ var b = e.target.closest('.m-row'); if (b) hot(b.getAttribute('data-id'), false); });
$('mQuery').addEventListener('input', function(){ query = this.value; renderList(); });
document.addEventListener('keydown', function(e){
    if (e.key === '/' && document.activeElement && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); $('mQuery').focus(); }
    if (e.key === 'Escape' && cur) close();
});

function hot(id, on){
    var pe = pinEl(id), le = lblEl(id), row = list.querySelector('[data-id="' + id + '"]');
    if (pe) pe.classList.toggle('is-hot', on);
    if (le) le.classList.toggle('is-hot', on);
    if (row) row.classList.toggle('is-hot', on);
}

/* ── Фільтри ── */
var chips = $('mChips');
(function(){
    var html = '<p>Показати села, де є:</p>';
    D.filters.forEach(function(f){
        var n = P.filter(function(p){ return p.f.indexOf(f.id) !== -1; }).length;
        html += '<button type="button" class="m-chip" data-f="' + f.id + '" aria-pressed="false">' + esc(f.uk) + '<small>' + n + '</small></button>';
    });
    chips.innerHTML = html;
})();
function setFilter(id){
    filt = (filt === id) ? null : id;
    chips.querySelectorAll('.m-chip').forEach(function(c){ c.setAttribute('aria-pressed', String(c.getAttribute('data-f') === filt)); });
    root.classList.toggle('has-filter', !!filt);
    var n = 0, bounds = [];
    P.forEach(function(p){
        var on = !filt || p.f.indexOf(filt) !== -1;
        if (filt && on) { n++; if (p.x != null) bounds.push(ll(p.x, p.y)); }
        var pe = pinEl(p.id), le = lblEl(p.id);
        if (pe) { pe.classList.toggle('is-dim', !on); pe.classList.toggle('is-match', !!filt && on); }
        if (le) le.classList.toggle('is-dim', !on);
    });
    var bar = $('mFilter');
    if (filt) {
        var f = D.filters.filter(function(x){ return x.id === filt; })[0];
        $('mFilterName').textContent = f.uk.toLowerCase();
        $('mFilterCount').textContent = n + ' ' + plural(n, 'село', 'села', 'сіл');
        bar.classList.add('is-on');
        if (bounds.length > 1 && !cur) fit(L.latLngBounds(bounds), { animate: true, maxZoom: fitZ + 1 });
    } else bar.classList.remove('is-on');
    renderList();
}
chips.addEventListener('click', function(e){ var c = e.target.closest('.m-chip'); if (c) setFilter(c.getAttribute('data-f')); });
$('mFilterOff').addEventListener('click', function(){ if (filt) setFilter(filt); });

/* ── Картка ── */
var cur = null, drawer = $('mDrawer'), body = $('dBody');
function figs(p){
    var f = [];
    if (p.pop) f.push([fmt(p.pop), 'мешканців за адресною книгою']);
    if (p.h) f.push([fmt(p.h), 'будинків на мапі']);
    if (p.km != null && p.st_name) f.push([km(p.km), 'км до станції ' + p.st_name]);
    if (!f.length) return '';
    return '<dl class="d-figs" style="--n:' + f.length + '">' + f.map(function(x){ return '<div><dd>' + x[0] + '</dd><dt>' + esc(x[1]) + '</dt></div>'; }).join('') + '</dl>';
}
function thenBlock(p){
    var a = p.atlas;
    if (!a) return '';
    var r1 = [];
    if (a.dvory) r1.push(a.dvory + ' ' + plural(a.dvory, 'двір', 'двори', 'дворів'));
    if (a.people) r1.push(fmt(a.people) + ' ' + plural(a.people, 'особа', 'особи', 'осіб'));
    if (a.kind === 'folwark' && !a.dvory) r1.unshift('фільварок');
    var r2 = [];
    if (p.h) r2.push(fmt(p.h) + ' ' + plural(p.h, 'будинок', 'будинки', 'будинків') + ' на мапі');
    if (p.pop) r2.push(fmt(p.pop) + ' ' + plural(p.pop, 'мешканець', 'мешканці', 'мешканців'));
    return '<div class="d-then">' +
        '<div class="d-then-r"><b>1798</b><span>' + (r1.join(', ') || 'є в атласі') + '</span></div>' +
        (r2.length ? '<div class="d-then-r"><b>1920-ті</b><span>' + r2.join(', ') + '</span></div>' : '') +
        '<div class="d-then-a"><a href="atlas-1798.html#' + esc(a.slug) + '">Картка в атласі 1798 року ' + ARROW + '</a>' +
        '<a href="poselennia.html?p=' + esc(a.slug) + '">Сторінка села ' + ARROW + '</a></div></div>';
}
function owners(list){
    if (!list || !list.length) return '';
    return '<p class="d-h">Землевласники</p><ul class="d-own">' + list.map(function(o){
        return '<li><span>' + esc(o.n) + '</span>' + (o.a ? '<b>' + esc(o.a) + '</b>' : '') + '</li>';
    }).join('') + '</ul>';
}
function trades(list, title, limit){
    if (!list || !list.length) return '';
    var rows = list.map(function(t, i){
        return '<div' + (limit && i >= limit ? ' hidden' : '') + '><dt>' + esc(t.c) + '</dt><dd>' + t.i.map(function(x){
            return esc(x.n) + (x.t ? '<sup title="лише у виданні ' + x.t + ' року">' + x.t + '</sup>' : '');
        }).join(', ') + '</dd></div>';
    }).join('');
    var more = limit && list.length > limit ? '<button type="button" class="d-tr-more" data-more>Показати всі ' + list.length + ' ' + plural(list.length, 'рубрику', 'рубрики', 'рубрик') + '</button>' : '';
    return '<p class="d-h">' + esc(title) + '</p><dl class="d-tr">' + rows + '</dl>' + more;
}
function sources(p){
    if (!p.src || !p.src.length) return '';
    return '<p class="d-src">Джерело: ' + p.src.map(function(s){
        return 'Адресна книга Польщі ' + s.ed + (s.page ? ', с. ' + s.page : '') + ' (<a href="' + esc(s.url) + '" target="_blank" rel="noopener">скан ' + s.scan + '</a>)';
    }).join('; ') + '.</p>';
}
function edLabel(p){
    var eds = (p.src || []).map(function(s){ return s.ed; });
    if (eds.indexOf(1929) !== -1 && eds.indexOf(1930) !== -1) return 'Запис в адресних книгах 1929 і 1930 років';
    if (eds.length) return 'Запис в адресній книзі ' + eds[0] + ' року';
    return '';
}
function card(p){
    var h = '<h2 class="d-name" tabindex="-1">' + esc(p.uk) + '</h2>';
    if (p.st === 'entry') {
        h += '<p class="d-adm">' + esc(p.adm) + '</p>';
        if (p.off) h += '<p class="d-off">' + (p.id === 'richytsia'
            ? 'Де саме лежала Річиця, з книги не видно. На наших аркушах її немає, а серед сіл колишнього Дубровицького району вона не значиться.'
            : 'Село лежить на північ від краю наших аркушів, на аркуші «Городно», якого в нас немає. Тому на мапі його не видно.') + '</p>';
        if (p.raion === false && !p.off && p.id !== 'rudnia-berezhnytsia') h += '<p class="d-off">Тепер це село не належить до колишнього Дубровицького району.</p>';
        h += figs(p);
        if (p.extra) h += '<p class="d-extra">' + esc(p.extra) + '</p>';
        h += thenBlock(p);
        h += owners(p.own);
        h += trades(p.tr, 'Ремесла й торгівля', p.id === 'dubrovytsia' ? 14 : 0);
        if (p.village) {
            h += '<h3 class="d-sub">' + (p.id === 'dubrovytsia' ? 'Село й гміна Дубровиця' : 'Сільська гміна Висоцьк') + '</h3>';
            h += '<p class="d-subp">' + esc(p.village.note) + (p.village.pop ? ' ' + fmt(p.village.pop) + ' мешканців.' : '') + '</p>';
            h += owners(p.village.own) + trades(p.village.tr, 'Ремесла й торгівля в гміні');
        }
        (p.notes || []).forEach(function(n){ h += '<p class="d-note">' + esc(n) + '</p>'; });
        h += sources(p);
    } else if (p.st === 'mention') {
        h += '<p class="d-adm">Гміна ' + esc(p.gm) + '. Окремого запису в адресних книгах немає.</p>';
        h += figs(p);
        h += '<p class="d-lead">' + esc(p.note) + '</p>';
        h += thenBlock(p);
        if (p.tr && p.tr.length) h += trades(p.tr, 'У записі гміни з позначкою цього місця');
        var parent = byId[p.gm === 'Висоцьк' ? 'vysotsk' : 'dubrovytsia'];
        h += '<p class="d-src">Джерело: запис ' + (p.gm === 'Висоцьк' ? 'гміни Висоцьк' : 'села й гміни Дубровиця') + ' в адресній книзі. <a href="#' + parent.id + '" data-go="' + parent.id + '">Відкрити картку ' + esc(parent.uk) + '</a>.</p>';
    } else {
        h += '<p class="d-adm">У книгах 1929–1930 років цього села немає.</p>';
        h += figs(p);
        h += '<p class="d-lead">Адресна книга подавала лише села, де були ремесла, крамниці, млини чи великі маєтки. Про це село в ній нічого не записано.</p>';
        h += thenBlock(p);
    }
    return h;
}
function whereLine(p){
    var t = p.st === 'entry' ? edLabel(p) : (p.st === 'mention' ? 'Згадано в записі гміни' : 'Немає в адресних книгах');
    return '<span class="' + dotClass(p) + '" style="--s:10px"></span>' + esc(t);
}
body.addEventListener('click', function(e){
    var m = e.target.closest('[data-more]');
    if (m) { m.parentNode.querySelectorAll('.d-tr div[hidden]').forEach(function(d){ d.hidden = false; }); m.remove(); return; }
    var g = e.target.closest('[data-go]');
    if (g) { e.preventDefault(); select(g.getAttribute('data-go'), { from: 'card' }); }
});

function flyTo(p){
    if (p.x == null) return;
    var z = Math.max(map.getZoom(), Math.min(fitZ + 1.75, M.zmax - .5));
    var target = map.project(ll(p.x, p.y), z);
    if (!isMobile()) {
        var r = root.getBoundingClientRect(), pl = root.querySelector('.m-panel').getBoundingClientRect();
        var leftEdge = pl.right - r.left, rightEdge = r.width - 420;
        var visibleCenter = (leftEdge + rightEdge) / 2;
        target = target.subtract([visibleCenter - r.width / 2, 0]);
    }
    map.flyTo(map.unproject(target, z), z, { duration: .7 });
}
function select(id, opts){
    var p = byId[id];
    if (!p) return;
    if (cur && cur !== id) unmark(cur);
    cur = id;
    $('mHint').classList.add('is-off');
    $('dWhere').innerHTML = whereLine(p);
    body.innerHTML = card(p);
    body.scrollTop = 0;
    body.classList.remove('is-in'); void body.offsetWidth; body.classList.add('is-in');
    root.classList.add('has-drawer');
    var pe = pinEl(id), le = lblEl(id);
    if (pe) pe.classList.add('is-active');
    if (le) le.classList.add('is-sel');
    list.querySelectorAll('.m-row.is-active').forEach(function(r){ r.classList.remove('is-active'); });
    var row = list.querySelector('[data-id="' + id + '"]');
    if (row) { row.classList.add('is-active'); if (opts && opts.from === 'map') row.scrollIntoView({ block: 'nearest' }); }
    if (!(opts && opts.noFly)) flyTo(p);
    if (history.replaceState) history.replaceState(null, '', '#' + id);
    if (isMobile() && opts && opts.from !== 'hash') drawer.scrollIntoView({ behavior: 'smooth', block: 'start' });
    else if (opts && opts.from === 'list') { var n = body.querySelector('.d-name'); if (n) n.focus({ preventScroll: true }); }
}
function unmark(id){
    var pe = pinEl(id), le = lblEl(id);
    if (pe) pe.classList.remove('is-active');
    if (le) le.classList.remove('is-sel');
}
function close(){
    if (!cur) return;
    unmark(cur);
    var row = list.querySelector('[data-id="' + cur + '"]');
    if (row) row.classList.remove('is-active');
    cur = null;
    root.classList.remove('has-drawer');
    if (history.replaceState) history.replaceState(null, '', location.pathname + location.search);
}
$('dClose').addEventListener('click', close);

/* ── Інструменти ── */
root.querySelector('.m-zoom').addEventListener('click', function(e){
    var b = e.target.closest('button');
    if (!b) return;
    var z = b.getAttribute('data-zoom');
    if (z === 'in') map.zoomIn();
    else if (z === 'out') map.zoomOut();
    else if (z === 'raion') fit(RAION, { animate: true });
    else if (z === 'all') fit(FULL, { animate: true });
});
map.on('movestart', function(){ root.classList.add('is-moving'); });
map.on('moveend', function(){ root.classList.remove('is-moving'); updIndex(); });
map.on('zoomend', function(){ labelLevel(); updIndex(); });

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

/* ── Лічильники ── */
var entries = P.filter(function(p){ return p.st === 'entry'; });
$('cEntries').textContent = entries.length;
$('cOnMap').textContent = P.filter(function(p){ return p.x != null; }).length;
var fE = $('fEntries'); if (fE) fE.textContent = entries.length;
var fP = $('fPeople');
if (fP) {
    var n = 0;
    entries.forEach(function(p){
        (p.own || []).forEach(function(){ n++; });
        (p.tr || []).forEach(function(t){ n += t.i.length; });
        if (p.village) { (p.village.own || []).forEach(function(){ n++; }); (p.village.tr || []).forEach(function(t){ n += t.i.length; }); }
    });
    fP.textContent = fmt(n);
}

/* ── Старт ── */
renderList();
setFitZoom();
fit(RAION);
labelLevel();
updIndex();
window.addEventListener('resize', function(){ setFitZoom(); labelLevel(); });
var h = decodeURIComponent(location.hash.replace('#', ''));
if (h && byId[h]) setTimeout(function(){ select(h, { from: 'hash' }); }, 200);
window.addEventListener('hashchange', function(){
    var k = decodeURIComponent(location.hash.replace('#', ''));
    if (k && byId[k] && k !== cur) select(k, { from: 'hash' });
});
})();
