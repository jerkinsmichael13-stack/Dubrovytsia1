// ── Google Analytics 4 і згода на cookies ──────
// Сам лічильник підключено в <head> кожної сторінки з Consent Mode:
// поки відвідувач не дозволив, GA працює без cookies. Тут — лише вибір.
(function(){
    window.dataLayer = window.dataLayer || [];
    if (!window.gtag) window.gtag = function(){ dataLayer.push(arguments); };
    var K = 'dx-consent';
    function get(){ try { return localStorage.getItem(K); } catch (e) { return 'no'; } }
    function set(v){
        try { localStorage.setItem(K, v); } catch (e) {}
        gtag('consent', 'update', { analytics_storage: v === 'yes' ? 'granted' : 'denied' });
    }
    var CSS = '.dxc{position:fixed;left:1rem;bottom:1rem;z-index:950;max-width:min(380px,calc(100vw - 2rem));padding:1rem 1.1rem 1rem;border-radius:14px;border:1px solid rgba(224,189,90,.32);background:#1c1710;color:#efe6d4;box-shadow:0 18px 44px rgba(0,0,0,.35);font:400 .86rem/1.55 var(--font-body,"Manrope",sans-serif);transform:translateY(12px);opacity:0;transition:opacity .35s,transform .45s cubic-bezier(.16,1,.3,1)}' +
        '.dxc.on{transform:none;opacity:1}.dxc p{margin:0 0 .8rem}.dxc a{color:#e0bd5a}.dxc-b{display:flex;gap:.5rem;flex-wrap:wrap}' +
        '.dxc button{flex:1 1 auto;padding:.6rem .9rem;border-radius:10px;border:1px solid rgba(239,230,212,.22);background:none;color:#efe6d4;font:600 .8rem var(--font-body,"Manrope",sans-serif);cursor:pointer}' +
        '.dxc button.y{background:#d9b44a;border-color:#d9b44a;color:#1c1712}.dxc button:focus-visible{outline:2px solid #e0bd5a;outline-offset:2px}' +
        '@media(max-width:760px){html.has-dock .dxc{bottom:calc(5.4rem + env(safe-area-inset-bottom))}}' +
        '.dxc-link{background:none;border:0;padding:0;color:inherit;font:inherit;text-decoration:underline;text-underline-offset:2px;cursor:pointer;opacity:.8}';
    var box = null;
    function show(){
        if (box) { box.classList.add('on'); return; }
        var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
        box = document.createElement('div'); box.className = 'dxc'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Згода на cookies аналітики');
        box.innerHTML = '<p>Ми рахуємо відвідування через Google Analytics, щоб розуміти, які сторінки читають. Дозволите cookies аналітики? Без них сайт працює так само.</p>' +
            '<div class="dxc-b"><button type="button" class="y">Дозволити</button><button type="button" class="n">Ні, дякую</button></div>';
        document.body.appendChild(box);
        box.querySelector('.y').onclick = function(){ set('yes'); hide(); };
        box.querySelector('.n').onclick = function(){ set('no'); hide(); };
        requestAnimationFrame(function(){ requestAnimationFrame(function(){ box.classList.add('on'); }); });
    }
    function hide(){ if (box) box.classList.remove('on'); }
    window.dxConsent = show;
    function init(){
        var c = get();
        if (c !== 'yes' && c !== 'no') setTimeout(show, 1200);
        var ft = document.querySelector('.ft-copy') || document.querySelector('.footer');
        if (ft && !document.querySelector('.dxc-link')) {
            var b = document.createElement('button'); b.type = 'button'; b.className = 'dxc-link'; b.textContent = 'Налаштування cookies';
            b.style.cssText = 'background:none;border:0;padding:0;color:inherit;font:inherit;text-decoration:underline;text-underline-offset:2px;cursor:pointer';
            b.onclick = show; var w = document.createElement('span'); w.appendChild(document.createTextNode(' · ')); w.appendChild(b); ft.appendChild(w);
        }
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

// ⚡ Застосувати тему ДО рендеру — без блимання
(function(){
    var t = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', t);
})();

// ================================================
// ДУБРОВИЦЯ — app.js v11
// ================================================

const GITHUB_RAW = 'https://raw.githubusercontent.com/jerkinsmichael13-stack/Dubrovytsia1/main/';
/* дані беремо з самого сайту: no-cache щоразу звіряє файл із сервером (дешева відповідь 304, якщо не змінився);
   якщо сайт не віддав файл — запасний шлях через GitHub, як було раніше */
function dxGet(file) {
    return fetch(file, { cache: 'no-cache' })
        .then(r => { if (!r.ok) throw new Error(r.status); return r; })
        .catch(() => fetch(GITHUB_RAW + file + '?v=' + Date.now()));
}

// ─── Дані ─────────────────────────────────────
let ALL_PHOTOS   = [];
let ALL_BOOKS    = [];
let ALL_METRICS  = [];

let currentFilter       = 'all';
let currentCategory     = 'all';
let filteredPhotos       = [];
let currentPhotoIndex   = 0;
let currentGalleryPage  = 1;
const PHOTOS_PER_PAGE   = 12;
let activeBookFilter    = 'all';
let activeMetricConfession = 'all';
let activeMetricType    = 'all';

// ─── Словники ──────────────────────────────────
const PERIOD_NAMES = {
    'before-1900': 'До 1900',
    '1900-1939':   '1900—1939',
    '1939-1945':   '1939—1945',
    '1945-1991':   '1945—1991',
    'after-1991':  'Після 1991'
};
const CATEGORY_NAMES = {
    'churches':     'Церкви',
    'streets':      'Вулиці',
    'people':       'Люди',
    'architecture': 'Архітектура',
    'aerial':       'Аерофото',
    'drawings':     'Малюнки',
    'events':       'Події'
};
const CONFESSION_MAP = {
    'orthodox':       'Православна',
    'catholic':       'Римо-католицька',
    'greek-catholic': 'Греко-католицька',
    'jewish':         'Іудаїзм',
    'civil':          'Всі конфесії',
    'protestant':     'Протестантська'
};
const RECORD_TYPE_MAP = {
    'birth':      'Народження',
    'marriage':   'Шлюби',
    'death':      'Смерті',
    'confession': 'Сповідні'
};

// ================================================
// БАЗОВІ ФУНКЦІЇ
// ================================================

function initTheme() {
    const btn = document.getElementById('themeToggle');
    if (!btn) return;
    btn.addEventListener('click', () => {
        const cur = document.documentElement.getAttribute('data-theme');
        const next = cur === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
    });
}

function initMobileNav() {
    const header = document.querySelector('.header');
    const nav    = document.getElementById('mainNav') || document.querySelector('.nav');
    const toggle = document.getElementById('mobileToggle') || document.querySelector('.mobile-toggle');
    if (!nav) return;
    const compact = window.matchMedia('(max-width: 1080px)');
    const canHover = window.matchMedia('(hover: hover) and (pointer: fine)');
    const items = [...nav.querySelectorAll('.nav-item.has-menu')];

    const setItem = (item, open) => {
        if (!open) delete item.dataset.pinned;
        item.classList.toggle('is-open', open);
        const btn = item.querySelector('.nav-caret');
        if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    };
    const closeItems = except => items.forEach(i => { if (i !== except) setItem(i, false); });

    const setMenu = open => {
        if (!toggle) return;
        nav.classList.toggle('active', open);
        toggle.classList.toggle('active', open);
        header && header.classList.toggle('menu-open', open);
        document.body.classList.toggle('menu-open', open);
        toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        toggle.setAttribute('aria-label', open ? 'Закрити меню' : 'Відкрити меню');
        if (!open) closeItems();
    };

    toggle && toggle.addEventListener('click', () => setMenu(!nav.classList.contains('active')));

    items.forEach(item => {
        const btn = item.querySelector('.nav-caret');
        btn && btn.addEventListener('click', e => {
            e.stopPropagation();
            // меню, відкрите наведенням, клік по стрілці закріплює, а не закриває
            const open = !(item.classList.contains('is-open') && (item.dataset.pinned || compact.matches));
            closeItems(item);
            setItem(item, open);
            if (open && !compact.matches) item.dataset.pinned = '1';
        });
        // Десктоп: відкриття при наведенні з невеликою затримкою на закриття
        let t;
        item.addEventListener('mouseenter', () => {
            if (compact.matches || !canHover.matches) return;
            clearTimeout(t);
            closeItems(item);
            setItem(item, true);
        });
        item.addEventListener('mouseleave', () => {
            if (compact.matches || !canHover.matches || item.dataset.pinned) return;
            clearTimeout(t);
            t = setTimeout(() => setItem(item, false), 180);
        });
        item.addEventListener('focusout', e => {
            if (!compact.matches && !item.contains(e.relatedTarget)) setItem(item, false);
        });
    });

    document.addEventListener('click', e => {
        if (!compact.matches && !e.target.closest('.nav-item.has-menu')) closeItems();
    });
    document.addEventListener('keydown', e => {
        if (e.key !== 'Escape') return;
        const openItem = items.find(i => i.classList.contains('is-open'));
        if (openItem && !compact.matches) {
            setItem(openItem, false);
            const btn = openItem.querySelector('.nav-caret');
            btn && btn.focus();
        } else if (nav.classList.contains('active')) {
            setMenu(false);
            toggle && toggle.focus();
        }
    });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
        if (nav.classList.contains('active')) setMenu(false);
        closeItems();
    }));
    const onChange = () => { if (!compact.matches) setMenu(false); closeItems(); };
    compact.addEventListener ? compact.addEventListener('change', onChange) : compact.addListener(onChange);
}

function initScrollAnimations() {
    const obs = new IntersectionObserver(entries => {
        entries.forEach(e => {
            if (e.isIntersecting) { e.target.classList.add('visible'); obs.unobserve(e.target); }
        });
    }, { threshold: 0.05 });
    document.querySelectorAll('.fade-in-up').forEach(el => {
        el.getBoundingClientRect().top < window.innerHeight
            ? el.classList.add('visible')
            : obs.observe(el);
    });
}

function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(a => {
        a.addEventListener('click', e => {
            const id = a.getAttribute('href');
            if (id === '#') return;
            const t = document.querySelector(id);
            if (t) { e.preventDefault(); t.scrollIntoView({ behavior: 'smooth' }); }
        });
    });
}

function initHeaderScroll() {
    const header = document.querySelector('.header');
    if (!header) return;
    let ticking = false;
    const update = () => {
        header.classList.toggle('scrolled', window.pageYOffset > 8);
        ticking = false;
    };
    window.addEventListener('scroll', () => {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(update);
    }, { passive: true });
    update();
}

function initCounters() {
    document.querySelectorAll('[data-target]').forEach(el => {
        const target = parseInt(el.getAttribute('data-target'));
        let cur = 0;
        const step = target / 60;
        const obs = new IntersectionObserver(entries => {
            if (!entries[0].isIntersecting || cur > 0) return;
            obs.unobserve(el);
            const tick = () => {
                if (cur < target) { cur += step; el.textContent = Math.floor(cur).toLocaleString('uk-UA'); requestAnimationFrame(tick); }
                else el.textContent = target.toLocaleString('uk-UA');
            };
            tick();
        });
        obs.observe(el);
    });
}

function initScrollProgress() {
    const bar = document.createElement('div');
    bar.className = 'scroll-progress';
    document.body.prepend(bar);
    let ticking = false;
    window.addEventListener('scroll', () => {
        if (ticking) return; ticking = true;
        requestAnimationFrame(() => {
            const max = document.body.scrollHeight - window.innerHeight;
            bar.style.width = (max > 0 ? window.scrollY / max * 100 : 0) + '%';
            ticking = false;
        });
    }, { passive: true });
}

function initHeroParticles() {
    const bg = document.querySelector('.hero-bg');
    if (!bg) return;
    for (let i = 0; i < 4; i++) {
        const p = document.createElement('div');
        p.className = 'hero-particle';
        bg.appendChild(p);
    }
}

// ================================================
// HERO: паралакс + scroll hint
// ================================================

function initHeroEnhancements() {
    const bg   = document.querySelector('.hero-bg');
    const hero = document.querySelector('.hero');
    if (!bg) return;

    // Fade-in при завантаженні
    requestAnimationFrame(() => bg.classList.add('loaded'));

    // Паралакс — вимкнено
    // (прибрано анімацію руху фото при скролі)

    // Scroll hint
    if (hero && !hero.querySelector('.hero-scroll-hint')) {
        const hint = document.createElement('div');
        hint.className = 'hero-scroll-hint';
        hint.innerHTML = '<span>Гортати</span><div class="scroll-line"></div>';
        hero.appendChild(hint);
    }
}

// ================================================
// ДЕКОР: орнаменти під заголовками
// ================================================

function injectSectionOrnaments() {
    document.querySelectorAll('.section-title').forEach(title => {
        if (title.nextElementSibling?.classList.contains('section-ornament')) return;
        const orn = document.createElement('div');
        orn.className = 'section-ornament';
        orn.innerHTML = `<div class="section-ornament-icon"></div>`;
        title.insertAdjacentElement('afterend', orn);
    });
}

// ================================================
// ЗОБРАЖЕННЯ: плавна поява при завантаженні
// ================================================

function initImageReveal() {
    document.querySelectorAll('img[loading="lazy"]').forEach(img => {
        img.style.opacity = img.complete ? '1' : '0';
        img.style.transition = 'opacity 0.6s ease';
        if (!img.complete) img.addEventListener('load', () => { img.style.opacity = '1'; });
    });
}

// ================================================
// КАРТКИ: плавний hover (без mousemove — не лагає)
// ================================================

function initMagneticCards() {
    // Навмисно порожньо — 3D-нахил через mousemove
    // спричиняв лаг на сторінках з великою кількістю карток
    // Hover-ефекти реалізовані через CSS
}

// ================================================
// КАТАЛОГ: плавна поява елементів
// ================================================

function initCatalogStagger() {
    document.querySelectorAll('.catalog-item').forEach((item, i) => {
        item.style.opacity = '0';
        item.style.transform = 'translateY(24px)';
        item.style.transition = 'opacity 0.6s cubic-bezier(0.22,1,0.36,1), transform 0.6s cubic-bezier(0.22,1,0.36,1)';
        const obs = new IntersectionObserver(([e]) => {
            if (!e.isIntersecting) return;
            setTimeout(() => { item.style.opacity = '1'; item.style.transform = 'translateY(0)'; }, i * 60);
            obs.unobserve(item);
        }, { threshold: 0.1 });
        obs.observe(item);
    });
}

// ================================================
// TOOLTIPS
// ================================================

function initTooltips() {
    document.querySelectorAll('[data-tooltip]').forEach(el => {
        el.addEventListener('mouseenter', () => {
            const tip = document.createElement('div');
            tip.textContent = el.dataset.tooltip;
            tip.className = 'tooltip-popup';
            document.body.appendChild(tip);
            const r = el.getBoundingClientRect();
            tip.style.top  = (r.top - tip.offsetHeight - 8) + 'px';
            tip.style.left = (r.left + r.width / 2 - tip.offsetWidth / 2) + 'px';
            el._tip = tip;
        });
        el.addEventListener('mouseleave', () => { el._tip?.remove(); delete el._tip; });
    });
}

// ================================================
// ФОТОГАЛЕРЕЯ
// ================================================

function imgurThumb(url) {
    if (!url) return url;
    if (url.includes('i.imgur.com')) return url.replace(/\.(jpe?g|png|gif|webp)$/i, 'l.$1');
    return url;
}

async function initPhotoGallery() {
    const gallery = document.getElementById('photoGallery');
    if (!gallery) return;
    gallery.innerHTML = '<p class="loading-msg">⏳ Завантаження...</p>';
    try {
        const r = await dxGet('photos.json');
        if (r.ok) ALL_PHOTOS = await r.json(); else throw new Error();
    } catch {
        gallery.innerHTML = '<p class="loading-msg">Фотоархів порожній. Додайте фото через <a href="admin.html">адмін-панель</a>.</p>';
    }
    displayPhotos();
    initGalleryFilters();
    initLightbox();
}

function displayPhotos(resetPage) {
    const gallery = document.getElementById('photoGallery');
    if (!gallery) return;
    if (resetPage) currentGalleryPage = 1;
    filteredPhotos = ALL_PHOTOS.filter(p =>
        (currentFilter === 'all' || p.period === currentFilter) &&
        (currentCategory === 'all' || p.category === currentCategory)
    );
    if (!filteredPhotos.length) {
        gallery.style.cssText = 'display:flex;justify-content:center;align-items:center;min-height:300px;column-count:unset';
        gallery.innerHTML = '<p style="font-family:var(--font-display);font-size:1.3rem;color:var(--color-text-secondary);text-align:center">За обраними фільтрами нічого не знайдено</p>';
        renderPagination(0);
        return;
    }
    const totalPages = Math.ceil(filteredPhotos.length / PHOTOS_PER_PAGE);
    if (currentGalleryPage > totalPages) currentGalleryPage = totalPages;
    const start = (currentGalleryPage - 1) * PHOTOS_PER_PAGE;
    const pagePhotos = filteredPhotos.slice(start, start + PHOTOS_PER_PAGE);
    gallery.style.cssText = '';
    gallery.innerHTML = pagePhotos.map((p, i) => {
        const meta = [
            p.date || '',
            CATEGORY_NAMES[p.category] || p.category || ''
        ].filter(Boolean).join(' · ');
        return `
        <div class="photo-card" onclick="openLightbox(${start + i})">
            <img src="${imgurThumb(p.imageUrl)}" alt="${p.title}" loading="lazy" decoding="async">
            <div class="photo-overlay">
                <div class="photo-info">
                    <h3>${p.title}</h3>
                    ${meta ? `<p class="photo-meta">${meta}</p>` : ''}
                    ${p.originalUrl ? '<span class="photo-orig">📥 Оригінал</span>' : ''}
                </div>
            </div>
        </div>`;
    }).join('');
    enhancePhotoCards();
    initImageReveal();
    renderPagination(totalPages);
}

function renderPagination(totalPages) {
    let pg = document.getElementById('galleryPagination');
    if (!pg) {
        pg = document.createElement('div');
        pg.id = 'galleryPagination';
        const section = document.querySelector('.gallery-section .container');
        if (section) section.appendChild(pg);
    }
    if (totalPages <= 1) { pg.innerHTML = ''; return; }
    let html = '<div class="gallery-pagination">';
    // Prev
    html += `<button class="pg-btn${currentGalleryPage === 1 ? ' pg-disabled' : ''}" onclick="goToGalleryPage(${currentGalleryPage - 1})">‹</button>`;
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || Math.abs(i - currentGalleryPage) <= 1) {
            html += `<button class="pg-btn${i === currentGalleryPage ? ' pg-active' : ''}" onclick="goToGalleryPage(${i})">${i}</button>`;
        } else if (Math.abs(i - currentGalleryPage) === 2) {
            html += `<span class="pg-ellipsis">…</span>`;
        }
    }
    // Next
    html += `<button class="pg-btn${currentGalleryPage === totalPages ? ' pg-disabled' : ''}" onclick="goToGalleryPage(${currentGalleryPage + 1})">›</button>`;
    html += '</div>';
    pg.innerHTML = html;
}

function goToGalleryPage(page) {
    const totalPages = Math.ceil(filteredPhotos.length / PHOTOS_PER_PAGE);
    if (page < 1 || page > totalPages) return;
    currentGalleryPage = page;
    displayPhotos(false);
    // Scroll to gallery top
    const galSection = document.querySelector('.gallery-section');
    if (galSection) galSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function initGalleryFilters() {
    function attachFilter() {
        document.querySelectorAll('.filter-btn').forEach(b => {
            // Remove old listeners by cloning
            const nb = b.cloneNode(true);
            b.parentNode.replaceChild(nb, b);
            nb.addEventListener('click', function() {
                document.querySelectorAll('.filter-btn').forEach(x => x.classList.remove('active'));
                this.classList.add('active');
                currentFilter = this.dataset.filter;
                displayPhotos(true);
            });
        });
        document.querySelectorAll('.category-btn').forEach(b => {
            const nb = b.cloneNode(true);
            b.parentNode.replaceChild(nb, b);
            nb.addEventListener('click', function() {
                document.querySelectorAll('.category-btn').forEach(x => x.classList.remove('active'));
                this.classList.add('active');
                currentCategory = this.dataset.category;
                displayPhotos(true);
            });
        });
    }
    attachFilter();
}

// ── Lightbox → ULB ──
function openLightbox(index) {
    currentPhotoIndex = index;
    const p = filteredPhotos[index];
    if (!p) return;
    const cap  = document.getElementById('lightboxCaption');
    const meta = document.getElementById('lightboxMeta');
    if (cap)  cap.textContent  = p.title || '';
    if (meta) meta.textContent = [PERIOD_NAMES[p.period]||p.period, CATEGORY_NAMES[p.category]||p.category, p.date||''].filter(Boolean).join(' · ');

    // Кнопка завантаження в ULB-BAR
    const dlBtn = document.getElementById('ULB-DL-BTN');
    if (dlBtn) {
        const url = p.originalUrl || p.imageUrl;
        if (url) {
            dlBtn.dataset.url   = url;
            dlBtn.dataset.title = p.title || 'photo';
            dlBtn.style.display = 'flex';
        } else {
            dlBtn.style.display = 'none';
        }
    }

    const arr = filteredPhotos.map(ph => ({ src: ph.imageUrl, cap: ph.title || '' }));
    ULB.open(arr, index);
    buildFilmstrip(filteredPhotos, index);
}
function navigateLightbox(dir) {
    if (!filteredPhotos.length) return;
    currentPhotoIndex = dir === 'next'
        ? (currentPhotoIndex + 1) % filteredPhotos.length
        : (currentPhotoIndex - 1 + filteredPhotos.length) % filteredPhotos.length;
    openLightbox(currentPhotoIndex);
}
function closeLightbox() { ULB.close(); }
function initLightbox() {
    // Захист від правого кліку на фото
    document.addEventListener('contextmenu', e => {
        if (e.target.closest('.photo-card') || e.target.closest('#ULB')) {
            e.preventDefault();
        }
    });
}

// ================================================
// ЗАВАНТАЖЕННЯ З ВОТЕРМАРКОЮ
// ================================================

async function downloadWithWatermark(imageUrl, title) {
    const WATERMARK = 'dubrovytsia.site';

    const btn   = document.getElementById('ULB-DL-BTN');
    const label = document.getElementById('ULB-DL-LABEL');
    if (btn)   btn.disabled    = true;
    if (label) label.textContent = '⏳ Завантаження...';

    try {
        const img = new Image();
        img.crossOrigin = 'anonymous';

        await new Promise((resolve, reject) => {
            img.onload  = resolve;
            img.onerror = reject;
            img.src = imageUrl + (imageUrl.includes('?') ? '&' : '?') + '_cb=' + Date.now();
        });

        const W = img.naturalWidth  || img.width;
        const H = img.naturalHeight || img.height;

        const canvas = document.createElement('canvas');
        canvas.width  = W;
        canvas.height = H;
        const ctx = canvas.getContext('2d');

        // 1. Оригінальне фото
        ctx.drawImage(img, 0, 0, W, H);

        // 2. Параметри тексту
        const fontSize   = Math.max(18, Math.round(W * 0.028));
        const fontFamily = '"Manrope", Arial, sans-serif';
        ctx.font         = `600 ${fontSize}px ${fontFamily}`;

        const textW  = ctx.measureText(WATERMARK).width;
        const textH  = fontSize;
        const padX   = Math.round(fontSize * 0.75);
        const padY   = Math.round(fontSize * 0.55);
        const boxW   = textW + padX * 2;
        const boxH   = textH + padY * 2;
        const margin = Math.round(Math.min(W, H) * 0.022);
        const bx     = W - boxW - margin;
        const by     = H - boxH - margin;
        const radius = Math.round(fontSize * 0.3);

        // 3. Напівпрозорий фон
        ctx.globalAlpha = 0.55;
        ctx.fillStyle   = '#000000';
        ctx.beginPath();
        ctx.roundRect(bx, by, boxW, boxH, radius);
        ctx.fill();

        // 4. Текст вотермарки
        ctx.globalAlpha  = 0.85;
        ctx.fillStyle    = '#ffffff';
        ctx.textBaseline = 'middle';
        ctx.textAlign    = 'left';
        ctx.fillText(WATERMARK, bx + padX, by + boxH / 2);
        ctx.globalAlpha = 1;

        // 5. Скачати як PNG
        canvas.toBlob(blob => {
            const url  = URL.createObjectURL(blob);
            const a    = document.createElement('a');
            a.href     = url;
            a.download = (title || 'photo').replace(/[<>:"/\\|?*]/g, '_').trim() + '.png';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            setTimeout(() => URL.revokeObjectURL(url), 5000);
            if (btn)   btn.disabled     = false;
            if (label) label.textContent = 'Завантажити';
        }, 'image/png');

    } catch (err) {
        console.warn('Watermark error:', err);
        window.open(imageUrl, '_blank');
        if (btn)   btn.disabled     = false;
        if (label) label.textContent = 'Завантажити';
    }
}


// FILMSTRIP для lightbox
function buildFilmstrip(photos, cur) {
    const lb = document.getElementById('lightbox');
    if (!lb) return;
    let strip = lb.querySelector('.lightbox-filmstrip');
    if (!strip) {
        strip = document.createElement('div');
        strip.className = 'lightbox-filmstrip';
        lb.querySelector('.lightbox-content')?.appendChild(strip);
    }
    if (photos.length > 20 || photos.length <= 1) { strip.style.display = 'none'; return; }
    strip.style.display = 'flex';
    strip.innerHTML = photos.map((p, i) => `
        <div class="filmstrip-thumb${i === cur ? ' active' : ''}" data-index="${i}">
            <img src="${p.imageUrl.replace(/\.(jpe?g|png|gif|webp)$/i, 'm.$1')}"
                 onerror="this.src='${p.imageUrl}'" loading="lazy" alt="">
        </div>
    `).join('');
    strip.querySelectorAll('.filmstrip-thumb').forEach(t =>
        t.addEventListener('click', e => { e.stopPropagation(); openLightbox(+t.dataset.index); })
    );
    strip.querySelector('.filmstrip-thumb.active')?.scrollIntoView({ inline: 'center', behavior: 'smooth', block: 'nearest' });
}

// Іконка лупи на photo-card
function enhancePhotoCards() {
    document.querySelectorAll('.photo-card').forEach(card => {
        if (card.querySelector('.zoom-icon')) return;
        const z = document.createElement('div');
        z.className = 'zoom-icon'; z.innerHTML = '⊕';
        card.appendChild(z);
        card.addEventListener('mouseenter', () => { z.style.transform = 'translate(-50%,-50%) scale(1)'; });
        card.addEventListener('mouseleave', () => { z.style.transform = 'translate(-50%,-50%) scale(0)'; });
    });
}

// ================================================
// КНИГИ
// ================================================

async function initBooksPage() {
    const grid = document.getElementById('booksGrid');
    if (!grid) return;
    grid.innerHTML = '<p class="loading-msg" style="grid-column:1/-1">⏳ Завантаження...</p>';
    try {
        const r = await dxGet('books.json');
        if (r.ok) ALL_BOOKS = await r.json(); else throw new Error();
    } catch { ALL_BOOKS = []; }
    renderBooks();
    initBookFilters();
}

function renderBooks() {
    const grid = document.getElementById('booksGrid');
    const empty = document.getElementById('booksEmptyMsg');
    if (!grid) return;
    const list = ALL_BOOKS.filter(b => activeBookFilter === 'all' || b.category === activeBookFilter);
    if (!list.length) {
        grid.innerHTML = '';
        if (empty) empty.style.display = 'block';
        return;
    }
    if (empty) empty.style.display = 'none';

    const CATEGORY_LABELS = {
        history: 'Історія',
        culture: 'Культура',
        war: 'Друга світова',
        religion: 'Релігія',
        people: 'Постаті',
        documents: 'Документи',
        folklore: 'Фольклор'
    };

    const bookSVG = `<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" opacity="0.3"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>`;
    const linkSVG = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>`;

    grid.innerHTML = list.map((b, idx) => {
        const catLabel = CATEGORY_LABELS[b.category] || '';
        const coverHtml = b.coverUrl
            ? `<img src="${b.coverUrl}" alt="${b.title}" class="bk-cover-img" loading="lazy">`
            : `<div class="bk-cover-placeholder">${bookSVG}<span>Обкладинка</span></div>`;

        const locationHtml = b.location
            ? `<div class="bk-location">
                 <a href="${b.location}" target="_blank" rel="noopener">
                   ${linkSVG} Читати / переглянути →
                 </a>
               </div>`
            : (b.downloadUrl
                ? `<div class="bk-location">
                     <a href="${b.downloadUrl}" target="_blank" rel="noopener">
                       ${linkSVG} Завантажити →
                     </a>
                   </div>`
                : '');

        // short desc (≤ 300 chars) never needs toggle; longer ones get expand button
        const needsToggle = b.description && b.description.length > 300;
        const descId = `bk-desc-${idx}`;
        const readMoreBtn = needsToggle
            ? `<button class="bk-read-more" onclick="bkToggleDesc('${descId}',this)" aria-expanded="false">
                 Читати далі <span>↓</span>
               </button>`
            : '';

        return `
        <div class="bk-card fade-in-up">
            <div class="bk-cover-col">
                ${coverHtml}
                ${catLabel ? `<span class="bk-badge">${catLabel}</span>` : ''}
            </div>
            <div class="bk-info">
                <div class="bk-num">${String(idx + 1).padStart(2, '0')}</div>
                <h3 class="bk-title">${b.title}</h3>
                <div class="bk-author-row">
                    <span class="bk-author-line"></span>
                    <span class="bk-author">${b.author}</span>
                    ${b.year ? `<span class="bk-year">· ${b.year}</span>` : ''}
                </div>
                <p class="bk-desc" id="${descId}">${b.description || ''}</p>
                ${readMoreBtn}
                ${locationHtml}
            </div>
        </div>`;
    }).join('');

    initScrollAnimations();
}

function bkToggleDesc(id, btn) {
    const el = document.getElementById(id);
    if (!el) return;
    const expanded = btn.getAttribute('aria-expanded') === 'true';
    if (expanded) {
        // Collapse: restore webkit-box clamp
        el.classList.remove('bk-desc-full');
        el.style.display = '';
    } else {
        // Expand: switch to block so height grows naturally
        el.classList.add('bk-desc-full');
        el.style.display = 'block';
    }
    btn.setAttribute('aria-expanded', String(!expanded));
    btn.innerHTML = expanded ? 'Читати далі <span>↓</span>' : 'Згорнути <span>↑</span>';
}

function initBookFilters() {
    document.querySelectorAll('[data-book-filter]').forEach(b => {
        b.addEventListener('click', function() {
            document.querySelectorAll('[data-book-filter]').forEach(x => x.classList.remove('active'));
            this.classList.add('active');
            activeBookFilter = this.dataset.bookFilter;
            renderBooks();
        });
    });
}

// ================================================
// МЕТРИЧНІ КНИГИ
// ================================================

async function initMetricsPage() {
    const grid = document.getElementById('metricsGrid');
    if (!grid) return;
    grid.innerHTML = '<p class="loading-msg" style="grid-column:1/-1">⏳ Завантаження...</p>';
    try {
        const r = await dxGet('metrics.json');
        if (r.ok) ALL_METRICS = await r.json(); else throw new Error();
    } catch { ALL_METRICS = []; }
    renderMetrics();
    initMetricFilters();
}

function renderMetrics() {
    const grid = document.getElementById('metricsGrid');
    const empty = document.getElementById('metricsEmptyMsg');
    if (!grid) return;
    const list = ALL_METRICS.filter(m => {
        const confOk = activeMetricConfession === 'all' ||
            m.confession === CONFESSION_MAP[activeMetricConfession] ||
            m.confession === activeMetricConfession;
        const typeKey = RECORD_TYPE_MAP[activeMetricType];
        const typeOk  = activeMetricType === 'all' || (m.recordTypes && m.recordTypes.includes(typeKey));
        return confOk && typeOk;
    });
    if (!list.length) {
        grid.innerHTML = '';
        if (empty) empty.style.display = 'block';
        return;
    }
    if (empty) empty.style.display = 'none';
    grid.innerHTML = list.map(m => `
        <div class="catalog-item fade-in-up">
            <h3>${m.parish}</h3>
            <p><strong>Роки:</strong> ${m.years}</p>
            ${m.recordTypes ? `<p><strong>Тип записів:</strong> ${m.recordTypes}</p>` : ''}
            <p><strong>Конфесія:</strong> ${m.confession}</p>
            ${m.villages ? `<p><strong>Населені пункти:</strong> ${m.villages}</p>` : ''}
            ${m.archive   ? `<p><strong>Архів:</strong> ${m.archive}</p>` : ''}
            ${m.scanUrl   ? `<a href="${m.scanUrl}" target="_blank" rel="noopener" class="catalog-link">📥 Переглянути скан →</a>` : ''}
        </div>
    `).join('');
    initScrollAnimations();
}

function initMetricFilters() {
    const bind = (sel, prop) => document.querySelectorAll(sel).forEach(b => {
        b.addEventListener('click', function() {
            document.querySelectorAll(sel).forEach(x => x.classList.remove('active'));
            this.classList.add('active');
            window[prop] = this.dataset[sel === '[data-metric-filter]' ? 'metricFilter' : 'metricType'];
            renderMetrics();
        });
    });
    bind('[data-metric-filter]', 'activeMetricConfession');
    bind('[data-metric-type]',   'activeMetricType');
}

// ================================================
// АДМІН
// ================================================

const ADMIN_PASSWORD = 'admin2026';

function initAdmin() {
    const btn = document.getElementById('adminLoginBtn');
    const pwd = document.getElementById('adminPassword');
    if (!btn || !pwd) return;
    const login = () => {
        if (pwd.value === ADMIN_PASSWORD) {
            document.getElementById('loginSection').style.display = 'none';
            document.getElementById('adminContent').style.display = 'block';
        } else {
            alert('❌ Невірний пароль!');
            pwd.value = '';
        }
    };
    btn.addEventListener('click', login);
    pwd.addEventListener('keypress', e => { if (e.key === 'Enter') login(); });
}

// ================================================
// AERIAL MAP — інтерактивна карта
// ================================================

function initAerialMap() {
    const container = document.getElementById('aerialMap');
    if (!container) return;
    const photo = document.getElementById('aerialPhoto');
    const zoomIn  = document.getElementById('zoomIn');
    const zoomOut = document.getElementById('zoomOut');
    const reset   = document.getElementById('resetView');

    let scale = 1, ox = 0, oy = 0, lx = 0, ly = 0;
    let dragging = false, sx, sy, lastDist = 0;
    const MIN = 1, MAX = 4;

    function apply(anim = false) {
        const r = container.getBoundingClientRect();
        const mx = r.width  * (scale - 1) / 2;
        const my = r.height * (scale - 1) / 2;
        ox = Math.min(mx, Math.max(-mx, ox));
        oy = Math.min(my, Math.max(-my, oy));
        photo.style.transition = anim ? 'transform 0.35s cubic-bezier(0.25,0.46,0.45,0.94)' : '';
        photo.style.transform  = `translate(${ox}px,${oy}px) scale(${scale})`;
    }

    function zoom(d, cx, cy) {
        const r = container.getBoundingClientRect();
        const old = scale;
        scale = Math.min(MAX, Math.max(MIN, scale + d));
        if (scale === old) return;
        const mx = (cx ?? r.left + r.width / 2)  - r.left - r.width / 2;
        const my = (cy ?? r.top  + r.height / 2) - r.top  - r.height / 2;
        ox += mx * (1 - scale / old);
        oy += my * (1 - scale / old);
        apply(true);
    }

    zoomIn?.addEventListener('click',  () => zoom(0.5));
    zoomOut?.addEventListener('click', () => zoom(-0.5));
    reset?.addEventListener('click', () => {
        scale = 1; ox = 0; oy = 0; apply(true);
        container.querySelectorAll('.aerial-marker,.legend-item').forEach(el => el.classList.remove('active'));
    });

    container.addEventListener('wheel', e => { e.preventDefault(); zoom(e.deltaY < 0 ? 0.3 : -0.3, e.clientX, e.clientY); }, { passive: false });

    container.addEventListener('mousedown', e => {
        if (e.button) return; dragging = true;
        sx = e.clientX - lx; sy = e.clientY - ly; container.style.cursor = 'grabbing';
    });
    document.addEventListener('mousemove', e => {
        if (!dragging) return;
        lx = e.clientX - sx; ly = e.clientY - sy; ox = lx; oy = ly; apply();
    });
    document.addEventListener('mouseup', () => {
        dragging = false; lx = ox; ly = oy; container.style.cursor = 'grab';
    });

    container.addEventListener('touchstart', e => {
        if (e.touches.length === 1) { dragging = true; sx = e.touches[0].clientX - lx; sy = e.touches[0].clientY - ly; }
        else if (e.touches.length === 2) { dragging = false; lastDist = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY); }
    }, { passive: true });
    container.addEventListener('touchmove', e => {
        e.preventDefault();
        if (e.touches.length === 1 && dragging) {
            lx = e.touches[0].clientX - sx; ly = e.touches[0].clientY - sy; ox = lx; oy = ly; apply();
        } else if (e.touches.length === 2) {
            const d = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
            zoom((d - lastDist) * 0.01); lastDist = d;
        }
    }, { passive: false });
    container.addEventListener('touchend', () => { dragging = false; lx = ox; ly = oy; });

    const markers = container.querySelectorAll('.aerial-marker');
    const legends = container.querySelectorAll('.legend-item');

    function activate(id, fromLegend) {
        markers.forEach(m => m.classList.remove('active'));
        legends.forEach(l => l.classList.remove('active'));
        const m = container.querySelector(`.aerial-marker[data-id="${id}"]`);
        const l = container.querySelector(`.legend-item[data-target="${id}"]`);
        m?.classList.add('active'); l?.classList.add('active');
        if (fromLegend && m) {
            const r = container.getBoundingClientRect();
            ox = (0.5 - parseFloat(m.style.left) / 100) * r.width  * scale;
            oy = (0.5 - parseFloat(m.style.top)  / 100) * r.height * scale;
            lx = ox; ly = oy;
            if (scale < 1.6) scale = 1.8;
            apply(true);
        }
    }

    markers.forEach(m => m.addEventListener('click', e => {
        e.stopPropagation();
        m.classList.contains('active') ? (markers.forEach(x => x.classList.remove('active')), legends.forEach(x => x.classList.remove('active'))) : activate(m.dataset.id, false);
    }));
    legends.forEach(l => l.addEventListener('click', () => activate(l.dataset.target, true)));
    container.addEventListener('click', e => {
        if (!e.target.closest('.aerial-marker')) {
            markers.forEach(m => m.classList.remove('active'));
            legends.forEach(l => l.classList.remove('active'));
        }
    });
}

// ================================================
// КНОПКА "ВГОРУ" — Back to Top
// ================================================

function initBackToTop() {
    const btn = document.createElement('button');
    btn.className = 'back-to-top';
    btn.setAttribute('aria-label', 'На початок сторінки');
    btn.title = 'На початок сторінки';
    btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="18 15 12 9 6 15"></polyline></svg>';
    document.body.appendChild(btn);

    let ticking = false, lastY = window.pageYOffset, up = false;
    const phone = matchMedia('(max-width: 768px)');
    window.addEventListener('scroll', () => {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(() => {
            const y = window.pageYOffset, d = y - lastY;
            if (Math.abs(d) > 6) { up = d < 0; lastY = y; }
            btn.classList.toggle('visible', y > 450 && (up || !phone.matches));
            ticking = false;
        });
    }, { passive: true });

    btn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

// ================================================
// ГЛОБАЛЬНИЙ ПОШУК (архівні справи + персоналії)
// ================================================

let SEARCH_DOCS       = [];
let SEARCH_PERSONALIA = [];
let SEARCH_PRESS      = [];
let SEARCH_BOOKS      = [];
let SEARCH_METRICS    = [];

async function initArchiveSearch() {
    const container = document.getElementById('archiveSearchWrap');
    if (!container) return;

    // Load all data sources in parallel
    const [docsRes, personRes, pressRes, booksRes] = await Promise.allSettled([
        dxGet('docs-data.json').then(r => r.ok ? r.json() : []),
        dxGet('personalia.json').then(r => r.ok ? r.json() : []),
        dxGet('press-index.json').then(r => r.ok ? r.json() : []),
        dxGet('books.json').then(r => r.ok ? r.json() : []),
    ]);

    SEARCH_DOCS       = docsRes.status === 'fulfilled'   ? docsRes.value   : [];
    SEARCH_PERSONALIA = personRes.status === 'fulfilled' ? personRes.value : [];
    SEARCH_PRESS      = pressRes.status === 'fulfilled'  ? pressRes.value  : [];
    SEARCH_BOOKS      = booksRes.status === 'fulfilled'  ? booksRes.value  : [];

    renderArchiveSearch('');

    const input = document.getElementById('archiveSearchInput');
    const clear = document.getElementById('archiveSearchClear');
    if (!input) return;

    input.addEventListener('input', () => {
        const q = input.value.trim();
        clear && (clear.style.display = q ? 'flex' : 'none');
        renderArchiveSearch(q);
    });
    clear && clear.addEventListener('click', () => {
        input.value = '';
        clear.style.display = 'none';
        input.focus();
        renderArchiveSearch('');
    });
}

function archiveSearchMatch(q, ...fields) {
    if (!q) return true;
    const ql = q.toLowerCase();
    return fields.some(f => f && String(f).toLowerCase().includes(ql));
}

function renderArchiveSearch(q) {
    const list = document.getElementById('archiveSearchResults');
    if (!list) return;

    const results = [];

    // 1. Personalia — people
    SEARCH_PERSONALIA.forEach(p => {
        if (archiveSearchMatch(q, p.name, p.role, p.description, p.period,
                               ...(p.keywords || []), ...(p.tags || []))) {
            results.push({
                type:    'person',
                icon:    '👤',
                label:   'Персоналія',
                title:   p.name,
                sub:     p.role + (p.years ? ' · ' + p.years : ''),
                desc:    p.description,
                url:     p.sourceUrl || '#',
                urlText: p.sourceTitle || 'Джерело',
                score:   q && p.name.toLowerCase().includes(q.toLowerCase()) ? 2 : 1,
            });
        }
    });

    // 2. Archival docs
    SEARCH_DOCS.forEach(d => {
        if (archiveSearchMatch(q, d.title, d.subtitle, d.summary, d.type, d.archive,
                               ...(d.keywords || []))) {
            results.push({
                type:    'doc',
                icon:    '📜',
                label:   d.type || 'Документ',
                title:   d.title,
                sub:     d.year + (d.archive ? ' · ' + d.archive : ''),
                desc:    d.summary,
                url:     d.url || '#',
                urlText: 'Читати документ',
                score:   1,
            });
        }
    });

    // 3. Press index
    SEARCH_PRESS.forEach(p => {
        if (archiveSearchMatch(q, p.headline, p.source, String(p.year),
                               ...(p.tags || []))) {
            results.push({
                type:    'press',
                icon:    '📰',
                label:   p.source + ' · ' + p.year,
                title:   p.headline,
                sub:     p.date ? p.date.split('-').reverse().join('.') : p.year,
                desc:    (p.tags || []).join(', '),
                url:     'presa.html?id=' + p.id,
                urlText: 'Читати статтю',
                score:   1,
            });
        }
    });

    // 4. Books
    SEARCH_BOOKS.forEach(b => {
        if (archiveSearchMatch(q, b.title, b.author, b.description)) {
            results.push({
                type:    'book',
                icon:    '📚',
                label:   'Книга · ' + (b.year || ''),
                title:   b.title,
                sub:     b.author || '',
                desc:    (b.description || '').slice(0, 120) + '…',
                url:     b.location || b.downloadUrl || 'metrychni-knyhy.html#booksCatalog',
                urlText: 'Переглянути',
                score:   1,
            });
        }
    });

    // Sort: exact name matches first
    results.sort((a, b) => b.score - a.score);

    const el = document.getElementById('archiveSearchCount');
    if (el) el.textContent = q
        ? `Знайдено: ${results.length}`
        : `Всього в індексі: ${SEARCH_DOCS.length + SEARCH_PERSONALIA.length + SEARCH_PRESS.length + SEARCH_BOOKS.length}`;

    if (!results.length) {
        list.innerHTML = `<div class="asrch-empty">
            <span style="font-size:2rem">🔍</span>
            <p>За запитом <strong>«${q}»</strong> нічого не знайдено.<br>
            Спробуйте інше написання або ключове слово.</p>
        </div>`;
        return;
    }

    const typeOrder = { person: 0, doc: 1, press: 2, book: 3 };
    const grouped = {};
    results.forEach(r => {
        (grouped[r.type] = grouped[r.type] || []).push(r);
    });

    const typeLabels = {
        person: '👤 Персоналії',
        doc:    '📜 Архівні документи',
        press:  '📰 Преса',
        book:   '📚 Книги та дослідження',
    };

    let html = '';
    Object.keys(typeOrder).forEach(type => {
        const items = grouped[type];
        if (!items || !items.length) return;
        html += `<div class="asrch-group">
            <div class="asrch-group-hd">${typeLabels[type] || type}</div>
            ${items.map(r => `
            <a href="${r.url}" class="asrch-card asrch-card--${r.type}" ${r.url.startsWith('http') ? 'target="_blank" rel="noopener"' : ''}>
                <div class="asrch-card-icon">${r.icon}</div>
                <div class="asrch-card-body">
                    <div class="asrch-card-label">${r.label}</div>
                    <div class="asrch-card-title">${r.title}</div>
                    ${r.sub ? `<div class="asrch-card-sub">${r.sub}</div>` : ''}
                    ${r.desc ? `<div class="asrch-card-desc">${r.desc}</div>` : ''}
                </div>
                <div class="asrch-card-cta">${r.urlText} →</div>
            </a>`).join('')}
        </div>`;
    });

    list.innerHTML = html;
}

// ================================================
// ІНІЦІАЛІЗАЦІЯ
// ================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('🏛️ Дубровиця — app.js v11');

    // Базові функції (всі сторінки)
    initTheme();
    initMobileNav();
    initScrollAnimations();
    initSmoothScroll();
    initHeaderScroll();
    initCounters();
    initScrollProgress();
    initHeroEnhancements();
    initHeroParticles();
    injectSectionOrnaments();
    initImageReveal();
    initTooltips();
    initMagneticCards();
    initBackToTop();

    // Сторінково-специфічні
    if (document.getElementById('photoGallery'))  initPhotoGallery();
    if (document.getElementById('booksGrid'))     initBooksPage();
    if (document.getElementById('metricsGrid'))   initMetricsPage();
    if (document.getElementById('adminLoginBtn')) initAdmin();
    if (document.getElementById('aerialMap'))     initAerialMap();
    if (document.getElementById('archiveSearchWrap')) initArchiveSearch();

    // Динамічний лічильник фото на головній — завжди анімує до реального числа
    const stat = document.getElementById('photoCountStat');
    const heroNum = document.getElementById('heroLiveNum');
    if (stat) stat.textContent = '0';
    if (stat || heroNum) {
        dxGet('photos.json')
            .then(r => r.ok ? r.json() : null)
            .then(d => {
                if (!d?.length) return;
                const realCount = d.length;
                // Update hero badge immediately
                if (heroNum) heroNum.textContent = realCount;
                // Animate main stat counter from 0
                if (stat) {
                    let cur = 0;
                    const step = Math.max(1, realCount / 55);
                    const tick = () => {
                        if (cur < realCount) {
                            cur += step;
                            stat.textContent = Math.floor(Math.min(cur, realCount)).toLocaleString('uk-UA');
                            requestAnimationFrame(tick);
                        } else {
                            stat.textContent = realCount.toLocaleString('uk-UA');
                        }
                    };
                    tick();
                }
            })
            .catch(() => { if (stat) stat.textContent = '157'; });
    }

    // Repeat after dynamic loads
    setTimeout(() => {
        enhancePhotoCards();
        initCatalogStagger();
        initMagneticCards();
    }, 1500);
});

window.addEventListener('error', e => console.error('❌', e.message));

// ================================================
// КЛЮЧ ПРІЗВИЩА — те саме, що surnames.py: зводить українське, російське й польське написання
// (Красько = Краско = Kraśko), щоб пошук знаходив людину в будь-якому списку
// ================================================
(function () {
    if (window.dxName) return;
    var UA = {'а':'a','б':'b','в':'v','г':'h','ґ':'g','д':'d','е':'e','є':'ie','ж':'zh','з':'z','и':'y','і':'i','ї':'i','й':'i','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'shch','ь':'','ю':'iu','я':'ia','ы':'y','э':'e','ъ':'','ё':'io',"'":'','’':'','ʼ':''};
    var PL = [['szcz','shch'],['sz','sh'],['cz','ch'],['rz','zh'],['ch','kh'],['ż','zh'],['ź','z'],['ł','l'],['w','v'],['ó','o'],['ą','o'],['ę','e'],['ś','s'],['ć','ts'],['ń','n'],['c','ts'],['j','i'],['x','ks']];
    var SUF = [['skaia','ski'],['tskaia','tski'],['ska','ski'],['tska','tski'],['owna','ov'],['ovna','ov'],['evna','ev'],['ova','ov'],['eva','ev'],['ina','in'],['aia','i']];
    function key(name) {
        var s = String(name || '').replace(/\(.*?\)/g, '').trim().toLowerCase(), w = s.split(/\s+/); s = w[0] || s;
        if (/[а-яіїєґё]/.test(s)) s = s.split('').map(function (ch) { return UA.hasOwnProperty(ch) ? UA[ch] : ch; }).join('');
        else { var out = '', i = 0; while (i < s.length) { var hit = false; for (var j = 0; j < PL.length; j++) if (s.substr(i, PL[j][0].length) === PL[j][0]) { out += PL[j][1]; i += PL[j][0].length; hit = true; break; } if (!hit) { out += s[i]; i++; } } s = out; }
        s = s.replace(/g/g, 'h').replace(/([bcdfhklmnprstvz])i(?=[aeou])/g, '$1').replace(/y/g, 'i').replace(/ii/g, 'i').replace(/([a-z])\1/g, '$1');
        for (var k = 0; k < SUF.length; k++) { var a = SUF[k][0]; if (s.length > a.length + 2 && s.slice(-a.length) === a) { s = s.slice(0, -a.length) + SUF[k][1]; break; } }
        return s.replace(/[^a-z\-]/g, '');
    }
    var meta = null;
    /* alias: варіант → основний ключ; names: ключ → основне написання */
    function load() {
        return meta || (meta = Promise.all([fetch('surnames-alias.json').then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }),
            fetch('surnames-index.json').then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; })]).then(function (a) {
            var names = {}; a[1].forEach(function (x) { names[x[0]] = x[1]; }); return { alias: a[0], names: names };
        }));
    }
    function canon(k, m) { return m && m.alias[k] ? m.alias[k] : k; }
    /* чи збігається прізвище з запитом: за ключем (будь-яка мова), за зведеним варіантом або за початком слова */
    function match(q, surname, m) {
        var qk = key(q); if (qk.length < 2) return false;
        var sk = key(surname); if (sk.indexOf(qk) === 0) return true;
        if (!m) return false;
        var qc = canon(qk, m), sc = canon(sk, m);
        return qk.length >= 4 && (sc === qc || sc.indexOf(qc) === 0);
    }
    /* чи записав писар прізвище з помилкою: інший ключ (Красоко) або інше написання тих самих звуків (Краско, Кряско замість Красько);
       російська й польська форма того самого прізвища (Пинчук, Красовский, Kraśko) помилкою не вважається */
    function lite(s) { return String(s || '').toLowerCase().replace(/[іїi]/g, 'и').replace(/[єё]/g, 'е').replace(/ъ/g, '').replace(/ы/g, 'и').replace(/['’ʼ]/g, '').replace(/тск/g, 'цк').replace(/(с|ц)ьк(?=(ий|ій|а|е|и|ого)$)/, '$1к').replace(/ой$/, 'ий').replace(/ць/g, 'ц').replace(/рь$/, 'р'); }
    function wrong(orig, right) {
        if (!orig || !right) return false;
        var cy = /[а-яіїєґё]/i, both = cy.test(orig) && cy.test(right), a = lite(orig), b = lite(right);
        if (both && a === b) return false;
        if (key(orig) !== key(right)) return true;
        if (!both) return false;
        return a !== b && a.replace(/ь/g, '').replace(/я/g, 'а') === b.replace(/ь/g, '').replace(/я/g, 'а');
    }
    function fix(orig, m) { if (!m || !orig) return null; var c = canon(key(orig), m), n = m.names[c]; return n && wrong(orig, n) ? n : null; }
    window.dxName = { key: key, load: load, canon: canon, match: match, wrong: wrong, fix: fix };
})();

// ================================================
// ПОШУК НА ВЕСЬ САЙТ · Ctrl+K / ⌘K
// ================================================
(function () {
    'use strict';
    if (window.__dxPalette) return; window.__dxPalette = true;
    window.dxOpenSearch = function () { show(); };
    var IMG = {}, IDX = null, loading = null, open = false, sel = 0, flat = [], FT = null, ftLoading = null, NM = null, FLT = 'all', PH = null, lastWords = [], lastQ = '';
    var TYPES = {
        place:   ['Поселення', '<path d="M12 21s-6-5.3-6-10a6 6 0 1 1 12 0c0 4.7-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/>'],
        press:   ['Преса', '<path d="M5 5h11v14H6a1 1 0 0 1-1-1V5z"/><path d="M16 8h3v10a1 1 0 0 1-1 1h-2"/><path d="M8 9h5M8 12h5M8 15h3"/>'],
        person:  ['Люди', '<circle cx="12" cy="8" r="3.2"/><path d="M5.5 19c.8-3.3 3.4-5 6.5-5s5.7 1.7 6.5 5"/>'],
        surname: ['Прізвища й родини', '<path d="M6 4h9l3 3v13H6z"/><path d="M9 10h6M9 13h6M9 16h4"/>'],
        photo:   ['Фото', '<rect x="4" y="6" width="16" height="12" rx="1.5"/><circle cx="12" cy="12" r="3"/><path d="M9 6l1-2h4l1 2"/>'],
        doc:     ['Документи', '<path d="M7 4h7l4 4v12H7z"/><path d="M14 4v4h4"/>'],
        page:    ['Розділи сайту', '<path d="M4 6h16M4 12h16M4 18h10"/>'],
        text:    ['Згадки в текстах', '<path d="M5 4h10l4 4v12H5z"/><path d="M8 11h8M8 14h8M8 17h5"/><circle cx="17.5" cy="17.5" r="2.5"/>']
    };
    var ORDER = ['place', 'surname', 'person', 'doc', 'press', 'photo', 'page', 'text'];
    /* слова, які в джерелах пишуть по-різному */
    var SYN = { 'бурштин': ['янтар', 'bursztyn'], 'янтар': ['бурштин'], 'жид': ['євре'], 'євре': ['жид', 'żyd'], 'костел': ['костьол', 'kości'], 'плятер': ['plater', 'платер'], 'радзивіл': ['radziwi', 'радивил'],
        'дубровиц': ['домбровиц', 'dąbrowic', 'dombrowi'], 'домбровиц': ['дубровиц', 'dąbrowic'], 'воробин': ['worobin', 'воробін'], 'лясковец': ['лясківц', 'laskowie'], 'пирішк': ['пиришк', 'piryszk', 'perisz'] };
    function syn(w) { for (var k in SYN) if (w.indexOf(k) === 0 || k.indexOf(w) === 0 && w.length >= 4) return [w].concat(SYN[k]); return [w]; }
    function norm(s) { return String(s || '').toLowerCase().replace(/[’'ʼ`]/g, '').replace(/ї/g, 'і').replace(/є/g, 'е').replace(/ґ/g, 'г'); }
    function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    var css = '.dxk-btn{display:inline-flex;align-items:center;gap:.45rem;height:38px;padding:0 .75rem;margin-right:.5rem;border-radius:999px;border:1px solid var(--color-border,rgba(90,74,46,.25));background:transparent;color:var(--color-text-secondary,#5a4a2e);font:500 .78rem var(--font-body,sans-serif);cursor:pointer;transition:border-color .2s,color .2s}' +
        '.dxk-btn:hover{border-color:var(--color-accent,#a9822f);color:var(--color-text,#2b2418)}.dxk-btn svg{width:16px;height:16px}.dxk-btn kbd{font:600 .66rem var(--font-body,sans-serif);padding:.1rem .35rem;border-radius:5px;background:var(--color-bg-alt,rgba(90,74,46,.08));color:inherit}' +
        '@media(max-width:1480px){.dxk-btn span{display:none}.dxk-btn{padding:0 .6rem}}' +
        '@media(max-width:1400px){.dxk-btn kbd{display:none}.dxk-btn{width:38px;padding:0;justify-content:center}}' +
        '.dxk{position:fixed;inset:0;z-index:3000;display:none;align-items:flex-start;justify-content:center;padding:12vh 1rem 1rem;background:rgba(15,11,6,.55);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}' +
        '.dxk.on{display:flex;animation:dxkIn .18s ease}@keyframes dxkIn{from{opacity:0}to{opacity:1}}' +
        '.dxk-box{width:min(680px,100%);max-height:72vh;display:flex;flex-direction:column;border-radius:16px;background:var(--color-bg,#faf6ec);box-shadow:0 30px 80px rgba(0,0,0,.45);overflow:hidden;animation:dxkUp .25s cubic-bezier(.16,1,.3,1)}@keyframes dxkUp{from{transform:translateY(12px) scale(.98)}to{transform:none}}' +
        '.dxk-in{display:flex;align-items:center;gap:.7rem;padding:1rem 1.1rem;border-bottom:1px solid var(--color-border-light,rgba(90,74,46,.12))}.dxk-in svg{width:20px;height:20px;flex:0 0 auto;color:var(--color-text-light,#8a7a5c)}' +
        '.dxk-in input{flex:1;border:0;outline:0;background:none;font:400 1.15rem var(--font-body,sans-serif);color:var(--color-text,#2b2418)}' +
        '.dxk-in input::-webkit-search-cancel-button{display:none}' +
        '.dxk-in kbd{font:600 .66rem var(--font-body,sans-serif);padding:.15rem .4rem;border-radius:5px;background:var(--color-bg-alt,rgba(90,74,46,.08));color:var(--color-text-light,#8a7a5c)}' +
        '.dxk-res{overflow-y:auto;overscroll-behavior:contain;padding:.4rem 0 .6rem}' +
        '.dxk-g{padding:.75rem 1.1rem .3rem;font:600 .68rem var(--font-body,sans-serif);color:var(--color-accent,#a9822f)}' +
        '.dxk-i{display:flex;align-items:center;gap:.85rem;margin:0 .45rem;padding:.6rem .7rem;border-radius:10px;color:inherit;text-decoration:none;cursor:pointer}' +
        '.dxk-i svg{width:18px;height:18px;flex:0 0 auto;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;color:var(--color-text-light,#8a7a5c)}' +
        '.dxk-i b{display:block;font:500 1.02rem var(--font-display,serif);color:var(--color-text,#2b2418);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.dxk-i small{display:block;font:400 .74rem var(--font-body,sans-serif);color:var(--color-text-light,#8a7a5c);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.dxk-i span{min-width:0;flex:1}.dxk-i mark{background:rgba(212,178,90,.38);color:inherit;border-radius:2px}' +
        '.dxk-i.on{background:var(--color-bg-alt,rgba(169,130,47,.1))}.dxk-i.on svg{color:var(--color-accent,#a9822f)}' +
        '.dxk-empty{padding:2rem 1.2rem;text-align:center;font:400 .9rem var(--font-body,sans-serif);color:var(--color-text-light,#8a7a5c)}' +
        '.dxk-ft{display:flex;gap:1rem;flex-wrap:wrap;padding:.6rem 1.1rem;border-top:1px solid var(--color-border-light,rgba(90,74,46,.12));font:400 .7rem var(--font-body,sans-serif);color:var(--color-text-light,#8a7a5c)}.dxk-ft kbd{font-weight:600;padding:.05rem .3rem;border-radius:4px;background:var(--color-bg-alt,rgba(90,74,46,.08))}' +
        '.dxk-box{width:min(1020px,100%);max-height:80vh}' +
        '.dxk-chips{display:flex;gap:.35rem;padding:.55rem 1rem;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid var(--color-border-light,rgba(90,74,46,.12))}.dxk-chips::-webkit-scrollbar{display:none}' +
        '.dxk-chip{flex:none;display:inline-flex;align-items:center;gap:.35rem;padding:.32rem .7rem;border:1px solid var(--color-border-light,rgba(90,74,46,.16));border-radius:999px;background:none;color:var(--color-text-secondary,#5a4a2e);font:500 .74rem var(--font-body,sans-serif);cursor:pointer;white-space:nowrap}' +
        '.dxk-chip i{font-style:normal;font-size:.66rem;color:var(--color-text-light,#8a7a5c);font-variant-numeric:tabular-nums}' +
        '.dxk-chip[aria-pressed="true"]{background:var(--color-text,#2b2418);border-color:var(--color-text,#2b2418);color:var(--color-bg,#faf6ec)}.dxk-chip[aria-pressed="true"] i{color:inherit;opacity:.7}.dxk-chip:disabled{opacity:.35;cursor:default}' +
        '.dxk-main{flex:1;min-height:0;display:grid;grid-template-columns:minmax(0,1fr) 300px}' +
        '.dxk-main .dxk-res{min-height:0}' +
        '.dxk-pv mark{background:rgba(212,178,90,.38);color:inherit;border-radius:2px}' +
        '@media(max-width:820px){.dxk-ft{display:none}}' +
        '.dxk-pv{border-left:1px solid var(--color-border-light,rgba(90,74,46,.12));background:var(--color-bg-alt,rgba(169,130,47,.05));padding:1.1rem 1.1rem 1.2rem;overflow-y:auto}' +
        '.dxk-pv-k{display:flex;align-items:center;gap:.4rem;font:700 .62rem var(--font-body,sans-serif);letter-spacing:.14em;text-transform:uppercase;color:var(--color-accent,#a9822f)}.dxk-pv-k svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:1.8}' +
        '.dxk-pv h3{margin:.45rem 0 .3rem;font:500 1.35rem/1.2 var(--font-display,serif);color:var(--color-text,#2b2418)}.dxk-pv p{margin:0 0 .8rem;font:400 .8rem/1.5 var(--font-body,sans-serif);color:var(--color-text-light,#8a7a5c)}' +
        '.dxk-pv-img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:6px;margin:.2rem 0 .9rem;background:rgba(90,74,46,.1);filter:sepia(.12)}' +
        '.dxk-pv-por{display:block;width:132px;aspect-ratio:3/4;object-fit:cover;object-position:50% 20%;border-radius:6px;margin:.35rem 0 .9rem;background:rgba(90,74,46,.1);box-shadow:0 8px 20px rgba(28,22,12,.14)}' +
        '.dxk-av{width:30px;height:30px;flex:0 0 auto;margin:-6px;border-radius:50%;object-fit:cover;object-position:50% 22%;background:rgba(90,74,46,.1);filter:sepia(.1)}' +
        '.dxk-pv-go{display:inline-flex;align-items:center;gap:.4rem;padding:.5rem .9rem;border-radius:999px;background:var(--color-text,#2b2418);color:var(--color-bg,#faf6ec);font:600 .76rem var(--font-body,sans-serif);text-decoration:none}' +
        '.dxk-pv-hint{margin-top:1.1rem;font:400 .72rem/1.5 var(--font-body,sans-serif);color:var(--color-text-light,#8a7a5c)}' +
        '.dxk-ph{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.45rem;margin:.2rem .9rem .4rem}.dxk-ph a{position:relative;display:block;border-radius:6px;overflow:hidden;aspect-ratio:1;background:rgba(90,74,46,.1);outline-offset:2px}.dxk-ph a.on{outline:2px solid var(--color-accent,#a9822f)}' +
        '.dxk-ph img{width:100%;height:100%;object-fit:cover;filter:sepia(.12);transition:transform .3s}.dxk-ph a:hover img{transform:scale(1.05)}.dxk-ph span{position:absolute;left:0;right:0;bottom:0;padding:.9rem .4rem .3rem;background:linear-gradient(transparent,rgba(12,9,6,.8));color:#f3ead8;font:500 .64rem/1.25 var(--font-body,sans-serif);overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}' +
        '.dxk-more{display:block;margin:.1rem 1.1rem .3rem;padding:0;border:0;background:none;color:var(--color-accent,#a9822f);font:600 .72rem var(--font-body,sans-serif);cursor:pointer;text-align:left}' +
        '.dxk-try{display:flex;flex-wrap:wrap;gap:.35rem;padding:.2rem 1.1rem .8rem}.dxk-try button{padding:.3rem .65rem;border-radius:999px;border:1px dashed var(--color-border,rgba(90,74,46,.3));background:none;color:var(--color-text-secondary,#5a4a2e);font:500 .76rem var(--font-body,sans-serif);cursor:pointer}' +
        '@media(max-width:820px){.dxk-main{grid-template-columns:1fr}.dxk-pv{display:none}.dxk-ph{grid-template-columns:repeat(3,minmax(0,1fr))}}' +
        '@media(max-width:600px){.dxk{padding:0}.dxk-box{max-height:100vh;height:100%;border-radius:0}}';
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    var isMac = /Mac|iPhone|iPad/.test(navigator.platform);
    var ov = document.createElement('div'); ov.className = 'dxk'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Пошук по сайту');
    ov.innerHTML = '<div class="dxk-box"><div class="dxk-in"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>' +
        '<input type="search" id="dxkQ" placeholder="Село, прізвище, стаття, світлина…" autocomplete="off" aria-label="Пошук по сайту"><kbd>Esc</kbd></div>' +
        '<div class="dxk-chips" id="dxkChips" role="group" aria-label="Що шукати"></div><div class="dxk-main"><div class="dxk-res" id="dxkRes"></div><aside class="dxk-pv" id="dxkPv" aria-live="polite"></aside></div><div class="dxk-ft"><span><kbd>↑</kbd> <kbd>↓</kbd> вибір</span><span><kbd>Enter</kbd> відкрити</span><span><kbd>' + (isMac ? '⌘' : 'Ctrl') + '</kbd> <kbd>K</kbd> пошук з будь-якої сторінки</span></div></div>';
    function mount() {
        document.body.appendChild(ov);
        var acts = document.querySelector('.header-actions');
        if (acts && !acts.querySelector('.dxk-btn')) {
            var b = document.createElement('button'); b.type = 'button'; b.className = 'dxk-btn'; b.setAttribute('aria-label', 'Пошук по сайту');
            b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><span>Пошук</span><kbd>' + (isMac ? '⌘K' : 'Ctrl K') + '</kbd>';
            b.addEventListener('click', show); acts.insertBefore(b, acts.firstChild);
        }
        ov.addEventListener('click', function (e) { if (e.target === ov) hide(); });
        var inp = document.getElementById('dxkQ');
        inp.addEventListener('input', function () { sel = 0; render(this.value); });
        inp.addEventListener('keydown', function (e) {
            if (e.key === 'ArrowDown') { e.preventDefault(); move(1); } else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
            else if (e.key === 'Enter') { e.preventDefault(); var it = flat[sel]; if (it) go(it.u); }
        });
        document.getElementById('dxkRes').addEventListener('mousemove', function (e) { var a = e.target.closest('.dxk-i'); if (a && sel !== +a.dataset.i) { sel = +a.dataset.i; mark(true); } });
        document.getElementById('dxkRes').addEventListener('click', function (e) {
            var m = e.target.closest('.dxk-more'); if (m) { setFlt(m.dataset.t); return; }
            var t = e.target.closest('.dxk-try button'); if (t) { var inp = document.getElementById('dxkQ'); inp.value = t.textContent; sel = 0; render(inp.value); inp.focus(); }
        });
        document.getElementById('dxkChips').addEventListener('click', function (e) { var c = e.target.closest('.dxk-chip'); if (c && !c.disabled) setFlt(c.dataset.t); });
    }
    function load() {
        if (IDX) return Promise.resolve(IDX);
        if (!loading) loading = fetch('search-index.json').then(function (r) { return r.json(); }).then(function (d) { IDX = d; d.forEach(function (x) { x._n = norm(x.n); x._s = norm(x.s); if (x.i) IMG[x.u] = x.i; }); loadMore(); return d; });
        return loading;
    }
    /* повний текст статей і документів та зведені написання прізвищ — підвантажуються слідом, не затримуючи першого результату */
    function loadPh() {
        if (PH) return; PH = {};
        fetch('photos.json').then(function (r) { return r.json(); }).then(function (d) { d.forEach(function (x) { var m = /imgur\.com\/([A-Za-z0-9]+)\.(\w+)/.exec(x.imageUrl || ''); if (m) PH[m[1]] = 'https://i.imgur.com/' + m[1] + 'm.' + m[2]; }); rerender(); }).catch(function () {});
    }
    function phSrc(u) { var m = /photo=([A-Za-z0-9]+)/.exec(u || ''); return m && PH && PH[m[1]] ? PH[m[1]] : ''; }
    function setFlt(t) { FLT = t; sel = 0; var inp = document.getElementById('dxkQ'); render(inp.value); inp.focus(); }
    function loadMore() {
        loadPh();
        if (window.dxName && !NM) window.dxName.load().then(function (m) { NM = m; rerender(); });
        if (!ftLoading) ftLoading = fetch('search-text.json').then(function (r) { return r.ok ? r.json() : []; }).then(function (d) { FT = d.map(function (x) { return { t: 'text', n: x[0], s: x[1], u: x[2], kind: x[3], w: ' ' + x[4], i: IMG[x[2]] }; }); rerender(); }).catch(function () { FT = []; });
    }
    function rerender() { var inp = document.getElementById('dxkQ'); if (open && inp && inp.value.trim()) render(inp.value); }
    function show() {
        if (open) return; open = true; FLT = 'all'; ov.classList.add('on'); document.body.style.overflow = 'hidden'; loadPh();
        var inp = document.getElementById('dxkQ'); inp.value = ''; setTimeout(function () { inp.focus(); }, 30);
        document.getElementById('dxkRes').innerHTML = '<div class="dxk-empty">Завантаження індексу…</div>';
        load().then(function () { render(''); }).catch(function () { document.getElementById('dxkRes').innerHTML = '<div class="dxk-empty">Не вдалося завантажити пошук.</div>'; });
    }
    function hide() { open = false; ov.classList.remove('on'); document.body.style.overflow = ''; }
    window.dxSearch = function (q) { show(); var inp = document.getElementById('dxkQ'); load().then(function () { inp.value = q || ''; sel = 0; render(inp.value); inp.focus(); }); };
    function go(u) { if (!u) return; hide(); if (/^https?:/.test(u) && u.indexOf(location.host) < 0) window.open(u, '_blank', 'noopener'); else location.href = u; }
    function hl(s, words) {
        s = String(s || ''); if (!words.length) return esc(s);
        var n = norm(s), out = '', p = 0, marks = [];
        words.forEach(function (w) { var i = n.indexOf(w); if (i >= 0) marks.push([i, i + w.length]); });
        marks.sort(function (a, b) { return a[0] - b[0]; });
        marks.forEach(function (m) { if (m[0] < p) return; out += esc(s.slice(p, m[0])) + '<mark>' + esc(s.slice(m[0], m[1])) + '</mark>'; p = m[1]; });
        return out + esc(s.slice(p));
    }
    function score(x, words, q) {
        var sc = 0, ns = 0;
        for (var i = 0; i < words.length; i++) {
            var w = words[i], inN = x._n.indexOf(w);
            if (inN === 0) sc += 30; else if (inN > 0 && /[\s«(\-]/.test(x._n[inN - 1])) sc += 20; else if (inN > 0) sc += 10;
            else if (x._s.indexOf(w) >= 0) sc += 5;
            else if (x.sk && words.length <= 2 && (ns = nameScore(w, x.sk))) sc += ns;
            else if (x.k && x.k.indexOf(w) >= 0) sc += 3;
            else return 0;
            if (inN >= 0 && !/[a-zа-яіё]/.test(x._n.charAt(inN + w.length) || ' ')) sc += 8;   /* слово збіглося цілком, а не лише початком довшого */
            if (x.sk && inN !== 0 && words.length <= 2) { var ns2 = nameScore(w, x.sk); if (ns2 > 14) sc += ns2; }
        }
        if (x._n === q) sc += 50;
        if (x.b) sc += x.b;
        if (x.t === 'place') sc += 8;
        return sc;
    }
    /* прізвище за ключем: «Красько» знаходить Kraśko, Краско й Красоко */
    function nameScore(w, sk) {
        if (!window.dxName || w.length < 3) return 0;
        var qk = window.dxName.key(w); if (qk.length < 3) return 0;
        if (sk === qk) return 40;
        if (NM && qk.length >= 4 && window.dxName.canon(qk, NM) === sk) return 36;
        if (sk.indexOf(qk) === 0) return 14;
        return 0;
    }
    function ftHits(words, seen) {
        if (!FT) return [];
        /* основа слова: для довгих слів відкидаємо закінчення, щоб «Корюківка» знаходила «Корюківці», а «Лясковець» — «Лясковця» */
        var qs = words.filter(function (w) { return w.length >= 3; }).map(function (w) { return syn(w.slice(0, Math.min(8, w.length >= 7 ? w.length - 2 : w.length))); });
        if (!qs.length) return [];
        var out = [];
        FT.forEach(function (x) {
            if (seen[x.u]) return;
            for (var i = 0; i < qs.length; i++) { var ok = false; for (var j = 0; j < qs[i].length; j++) if (x.w.indexOf(' ' + qs[i][j]) >= 0) { ok = true; break; } if (!ok) return; }
            out.push([x.kind === 'doc' || x.kind === 'person' ? 3 : x.kind === 'page' ? 2 : 1, x]);
        });
        return out;
    }
    var SUGGEST = [['place', ['poselennia.html', 'Усі поселення Дубровиччини', 'Атлас 1798, інвентар, преса, фото']], ['page', ['presa.html', 'Преса', 'Статті 1823–1991 в оригіналі й перекладі']],
        ['page', ['povstantsi-1918.html', 'Учасники повстання 1918', 'Біографії, джерела окремо, долі після 1925 року']], ['page', ['prizvyshcha.html', 'Прізвища Дубровиччини', 'Пошук предків у всіх джерелах архіву']], ['page', ['inventar-naselennia.html', 'Люди Домбровиці', 'Поіменно за інвентарем Плятера']], ['page', ['atlas-1798.html', 'Атлас 1798', 'Інтерактивна мапа']], ['page', ['doslidnyk.html', 'Дослідникам', 'Хронологія й постаті']]];
    var TRY = ['Плятер', 'Воробин', 'Лясковець', 'Кулик', 'костел', 'Велюнь', '1918', 'бурштин', 'синагога'];
    function chips(groups) {
        var all = 0; ORDER.forEach(function (t) { all += groups[t] ? groups[t].length : 0; });
        var h = '<button type="button" class="dxk-chip" data-t="all" aria-pressed="' + (FLT === 'all') + '">Усе' + (all ? ' <i>' + all + '</i>' : '') + '</button>';
        ORDER.forEach(function (t) { var n = groups[t] ? groups[t].length : 0; h += '<button type="button" class="dxk-chip" data-t="' + t + '" aria-pressed="' + (FLT === t) + '"' + (n || FLT === t ? '' : ' disabled') + '>' + TYPES[t][0] + (n ? ' <i>' + n + '</i>' : '') + '</button>'; });
        document.getElementById('dxkChips').innerHTML = h;
    }
    function render(q) {
        var res = document.getElementById('dxkRes'); q = norm(q.trim()); lastQ = q;
        flat = [];
        if (!q) {
            FLT = 'all'; chips({}); lastWords = [];
            flat = SUGGEST.map(function (s) { return { t: s[0], u: s[1][0], n: s[1][1], s: s[1][2] }; });
            res.innerHTML = '<div class="dxk-g">Спробуйте</div><div class="dxk-try">' + TRY.map(function (w) { return '<button type="button">' + w + '</button>'; }).join('') + '</div>' +
                '<div class="dxk-g">Почніть звідси</div>' + flat.map(item.bind(null, [])).join('');
            mark(); return;
        }
        var words = q.split(/\s+/).filter(Boolean), groups = {}; lastWords = words;
        IDX.forEach(function (x) { var s = score(x, words, q); if (s) (groups[x.t] = groups[x.t] || []).push([s, x]); });
        var seen = {}; Object.keys(groups).forEach(function (t) { groups[t].forEach(function (e) { seen[e[1].u] = 1; }); });
        var th = ftHits(words, seen); if (th.length) groups.text = th;
        if (FLT !== 'all' && !groups[FLT]) FLT = 'all';
        chips(groups);
        var html = '';
        ORDER.forEach(function (t) {
            var g = groups[t]; if (!g || (FLT !== 'all' && FLT !== t)) return;
            g.sort(function (a, b) { return b[0] - a[0] || a[1].n.localeCompare(b[1].n, 'uk'); });
            var lim = FLT === t ? 80 : t === 'photo' ? 8 : t === 'place' || t === 'person' || t === 'surname' ? 5 : t === 'text' ? 6 : 4;
            html += '<div class="dxk-g">' + TYPES[t][0] + (g.length > lim ? ' · ' + lim + ' з ' + g.length : g.length > 1 ? ' · ' + g.length : '') + '</div>';
            if (t === 'photo') {
                html += '<div class="dxk-ph">' + g.slice(0, lim).map(function (e) { var x = e[1], src = phSrc(x.u); flat.push(x);
                    return '<a class="dxk-i dxk-pi" href="' + esc(x.u) + '">' + (src ? '<img src="' + esc(src) + '" alt="" loading="lazy">' : '') + '<span>' + esc(x.n) + '</span></a>'; }).join('') + '</div>';
            } else g.slice(0, lim).forEach(function (e) { html += item(words, e[1]); flat.push(e[1]); });
            if (FLT === 'all' && g.length > lim) html += '<button type="button" class="dxk-more" data-t="' + t + '">Показати всі: ' + g.length + ' →</button>';
        });
        if (!FT && ftLoading) html += '<div class="dxk-empty" style="padding:.9rem">Шукаємо ще й у текстах статей і документів…</div>';
        res.innerHTML = html || '<div class="dxk-empty">Нічого не знайдено. Спробуйте іншу форму слова або лише початок прізвища.</div>';
        res.querySelectorAll('.dxk-i').forEach(function (a, i) { a.dataset.i = i; });
        if (sel >= flat.length) sel = 0; mark();
    }
    function preview() {
        var pv = document.getElementById('dxkPv'); if (!pv) return;
        var x = flat[sel];
        if (!x) { pv.innerHTML = '<p class="dxk-pv-hint">Наведіть на результат, щоб побачити його тут. Фільтри вгорі показують усі знахідки одного виду.</p>'; return; }
        var t = TYPES[x.t] || TYPES.page, src = x.t === 'photo' ? phSrc(x.u).replace(/m\.(\w+)$/, 'l.$1') : '';
        var w18 = /^povstantsi-1918\.html/.test(x.u);
        var hint = { place: 'Сторінка поселення: атлас 1798 року, інвентар, преса й світлини.', surname: 'Картка прізвища: усі джерела, де воно трапляється, і варіанти написання.',
            person: w18 ? 'Біографія в реєстрі учасників повстання: що пишуть про людину польська справа, Степанов, газети й архівні довідки.' : /^presa\.html/.test(x.u) ? 'Усі згадки в газетному архіві.' : 'Постать в архіві.',
            press: 'Стаття в оригіналі, перекладі й з коментарем.', photo: 'Відкриється у фотоархіві у повному розмірі.', doc: /^worobin-1918\.html#doc-/.test(x.u) ? 'Документ справи про напад на Воробин: скани й переклад.' : 'Документ зі сканами й перекладом.',
            page: 'Розділ сайту.', text: x.kind === 'person' ? 'Слово трапляється в біографії.' : 'Слово трапляється в тексті цієї сторінки.' }[x.t] || '';
        pv.innerHTML = '<div class="dxk-pv-k"><svg viewBox="0 0 24 24">' + t[1] + '</svg>' + t[0] + '</div>' + (src ? '<img class="dxk-pv-img" src="' + esc(src) + '" alt="">' : x.i ? '<img class="dxk-pv-por" src="' + esc(x.i) + '" alt="">' : '') +
            '<h3>' + hl(x.n, lastWords) + '</h3><p>' + hl(x.s || '', lastWords) + '</p><a class="dxk-pv-go" href="' + esc(x.u) + '">Відкрити →</a><p class="dxk-pv-hint">' + hint + '</p>';
    }
    function item(words, x) {
        var sub = x.t === 'text' ? x.s + ' · слово є в тексті' : x.s;
        var ico = x.i ? '<img class="dxk-av" src="' + esc(x.i) + '" alt="" loading="lazy" decoding="async">' : '<svg viewBox="0 0 24 24">' + TYPES[x.t][1] + '</svg>';
        return '<a class="dxk-i" href="' + esc(x.u) + '"' + (/^https?:/.test(x.u) ? ' target="_blank" rel="noopener"' : '') + '>' + ico + '<span><b>' + hl(x.n, words) + '</b><small>' + hl(sub, words) + '</small></span></a>';
    }
    function mark() {
        var els = document.querySelectorAll('#dxkRes .dxk-i');
        els.forEach(function (a, i) { a.dataset.i = i; a.classList.toggle('on', i === sel); });
        var on = els[sel]; if (on && !arguments[0]) on.scrollIntoView({ block: 'nearest' });
        preview();
    }
    function move(d) { if (!flat.length) return; sel = (sel + d + flat.length) % flat.length; mark(); }
    document.addEventListener('keydown', function (e) {
        if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K' || e.key === 'л' || e.key === 'Л')) { e.preventDefault(); open ? hide() : show(); }
        else if (e.key === 'Escape' && open) hide();
    });
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();

// ================================================
// ЕТАП 2 · нижня панель на телефоні
// ================================================
(function () {
    'use strict';
    if (window.__dxDock || document.querySelector('.a-page, .w3d-page')) return; window.__dxDock = true;
    var here = (location.pathname.split('/').pop() || 'index.html').replace(/\?.*$/, '');
    var ARCH = /^(metrychni|sumariusz|zhaloba|akty|rejestr|inventar|atlas|sela|vyborchi|persha|plater|radzyvil|worobin|prizvyshcha|poselennia)/;
    var I = {
        home: '<path d="M4 11.5 12 5l8 6.5V20a1 1 0 0 1-1 1h-4.5v-6h-5v6H5a1 1 0 0 1-1-1z"/>',
        hist: '<path d="M5 4h10l4 4v12H5z"/><path d="M15 4v4h4M8.5 12h7M8.5 15.5h7"/>',
        arch: '<rect x="3.5" y="4" width="17" height="5" rx="1"/><path d="M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9M10 13h4"/>',
        foto: '<rect x="3.5" y="6" width="17" height="13" rx="1.5"/><circle cx="12" cy="12.5" r="3.2"/><path d="M8.5 6 10 4h4l1.5 2"/>',
        find: '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4-4"/>'
    };
    var items = [
        ['index.html', 'Головна', 'home', here === 'index.html' || here === ''],
        ['history.html', 'Історія', 'hist', here === 'history.html'],
        ['metrychni-knyhy.html', 'Архів', 'arch', ARCH.test(here)],
        ['photo-archive.html', 'Фото', 'foto', here === 'photo-archive.html'],
        [null, 'Пошук', 'find', false]
    ];
    function build() {
        var nav = document.createElement('nav');
        nav.className = 'dock'; nav.setAttribute('aria-label', 'Швидкі розділи');
        nav.innerHTML = items.map(function (it) {
            var ic = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + I[it[2]] + '</svg>';
            return it[0] ? '<a href="' + it[0] + '"' + (it[3] ? ' class="on" aria-current="page"' : '') + '>' + ic + '<span>' + it[1] + '</span></a>'
                         : '<button type="button" class="dock-find">' + ic + '<span>' + it[1] + '</span></button>';
        }).join('');
        document.body.appendChild(nav);
        document.documentElement.classList.add('has-dock');
        nav.querySelector('.dock-find').addEventListener('click', function () {
            if (window.dxOpenSearch) window.dxOpenSearch();
            else { var b = document.querySelector('.dxk-btn'); if (b) b.click(); }
        });
        var last = scrollY, tick = false;
        addEventListener('scroll', function () {
            if (tick) return; tick = true;
            requestAnimationFrame(function () {
                var y = scrollY, d = y - last;
                if (Math.abs(d) > 6) { nav.classList.toggle('hide', d > 0 && y > 160); last = y; }
                tick = false;
            });
        }, { passive: true });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();

// ================================================
// ЕТАП 2 · лупа на аркушах документів
// ================================================
(function () {
    'use strict';
    if (!matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    var Z = 2.6, R = 95, lp = null;
    function attach(img) {
        if (img.__lp) return; img.__lp = true;
        var host = img.parentElement;
        host.style.position = host.style.position || 'relative';
        img.addEventListener('mouseenter', function () {
            if (!lp) { lp = document.createElement('div'); lp.className = 'loupe'; }
            host.appendChild(lp); lp.style.backgroundImage = 'url("' + (img.currentSrc || img.src) + '")'; lp.classList.add('on');
        });
        img.addEventListener('mouseleave', function () { if (lp) lp.classList.remove('on'); });
        img.addEventListener('mousemove', function (e) {
            if (!lp || !img.naturalWidth) return;
            var r = img.getBoundingClientRect(), hr = host.getBoundingClientRect();
            var nw = img.naturalWidth, nh = img.naturalHeight;
            var fit = getComputedStyle(img).objectFit, s = fit === 'cover' ? Math.max(r.width / nw, r.height / nh) : Math.min(r.width / nw, r.height / nh);
            var dw = nw * s, dh = nh * s, ox = (r.width - dw) / 2, oy = /top/.test(getComputedStyle(img).objectPosition.split(' ')[1] || '') || getComputedStyle(img).objectPosition.split(' ')[1] === '0%' ? 0 : (r.height - dh) / 2;
            var x = e.clientX - r.left, y = e.clientY - r.top;
            lp.style.left = (e.clientX - hr.left - R) + 'px'; lp.style.top = (e.clientY - hr.top - R) + 'px';
            lp.style.backgroundSize = (dw * Z) + 'px ' + (dh * Z) + 'px';
            lp.style.backgroundPosition = (-((x - ox) * Z - R)) + 'px ' + (-((y - oy) * Z - R)) + 'px';
        });
    }
    function scan() { document.querySelectorAll('.cover-sheet img, .hero-doc .sheet img').forEach(attach); }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', scan); else scan();
})();

// ================================================
// Фото без стрибків: місце під знімок і ескіз, поки він вантажиться
// Пропорції беремо з крихітної мініатюри imgur (~4 КБ) і пам'ятаємо
// в браузері, тож при наступному відвідуванні місце є одразу.
// ================================================
(function () {
    'use strict';
    var KEY = 'dx-dims', C = {}, dirty = false;
    try { C = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { C = {}; }
    function save() {
        if (dirty) return; dirty = true;
        setTimeout(function () {
            dirty = false;
            try { var k = Object.keys(C); if (k.length > 1500) k.slice(0, k.length - 1500).forEach(function (x) { delete C[x]; }); localStorage.setItem(KEY, JSON.stringify(C)); } catch (e) {}
        }, 800);
    }
    var RE = /i\.imgur\.com\/([A-Za-z0-9]{7})[A-Za-z]?\.(?:jpe?g|png|webp)/;
    function idOf(img) { var m = RE.exec(img.getAttribute('src') || ''); return m && m[1]; }
    function setAR(img, w, h) { if (w > 0 && h > 0) img.style.aspectRatio = w + ' / ' + h; }
    function done(img, id) {
        img.classList.add('dx-in'); img.classList.remove('dx-sk'); img.style.backgroundImage = '';
        if (img.naturalWidth && !/[sb]\.(jpe?g|png)/.test(img.src.slice(-6))) { C[id] = [img.naturalWidth, img.naturalHeight]; save(); }
    }
    function prep(img) {
        if (img.__dx) return; img.__dx = 1;
        var id = idOf(img); if (!id) return;
        if (img.closest('header,nav,.footer,.dock,.dxr,#ULB')) return;
        if (img.hasAttribute('width') && img.hasAttribute('height')) return;
        if (img.complete && img.naturalWidth) { C[id] = C[id] || [img.naturalWidth, img.naturalHeight]; return; }
        var cs = getComputedStyle(img);
        if (cs.position === 'absolute' || cs.position === 'fixed' || cs.display === 'none') return;
        if (img.getBoundingClientRect().height >= 30) return;          /* висоту вже задає контейнер */
        img.classList.add('dx-fi');
        img.addEventListener('load', function () { done(img, id); }, { once: true });
        img.addEventListener('error', function () { img.classList.add('dx-in'); img.classList.remove('dx-sk'); }, { once: true });
        if (C[id]) { setAR(img, C[id][0], C[id][1]); return; }
        var t = new Image();
        t.onload = function () {
            if (img.classList.contains('dx-in')) return;
            setAR(img, t.naturalWidth, t.naturalHeight);
            img.style.backgroundImage = 'url("' + t.src + '")'; img.classList.add('dx-sk');
        };
        t.src = 'https://i.imgur.com/' + id + 't.jpg';
    }
    function scan(root) { (root || document).querySelectorAll('img[src*="i.imgur.com"]').forEach(prep); }
    function start() {
        scan();
        if ('MutationObserver' in window) new MutationObserver(function (ms) {
            ms.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.nodeType !== 1) return; if (n.tagName === 'IMG') prep(n); else if (n.querySelector) scan(n); }); });
        }).observe(document.body, { childList: true, subtree: true });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

// ================================================
// Горизонтальні смуги (вкладки, фільтри, зміст) гортаються й мишкою:
// по краях стоять стрілки, коліщатко гортає смугу вбік, поки є куди, а смугу можна перетягнути.
// На сенсорних екранах нічого не змінюється.
// ================================================
(function () {
    'use strict';
    if (!window.matchMedia || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    var SEL = '.an-nav .an-wrap,.tl-rail,.px-cats,.px-eras,.px-periods,.lb-strip,.ps-seg,.ps-row2,.dh-tabs,.dx-chips,.ivn-in,.sn-list,.iv-filt,.ar-jump-inner,.rj-tabs,.rj-part-nav,.smr-tabs,.vbr-tabs,.filter-group,[data-hscroll]';
    function over(el) { var s = getComputedStyle(el).overflowX; return (s === 'auto' || s === 'scroll') && el.scrollWidth > el.clientWidth + 2; }
    var cur = null, sx = 0, sl = 0, moved = false;
    function bind(el) {
        if (el.__hs) return; el.__hs = 1;
        el.addEventListener('wheel', function (e) {
            if (e.ctrlKey || Math.abs(e.deltaY) <= Math.abs(e.deltaX) || !over(el)) return;
            var m = el.scrollWidth - el.clientWidth;
            if ((e.deltaY < 0 && el.scrollLeft <= 0) || (e.deltaY > 0 && el.scrollLeft >= m - 1)) return;
            e.preventDefault();
            el.scrollLeft += e.deltaY * (e.deltaMode === 1 ? 32 : 1);
        }, { passive: false });
        el.addEventListener('pointerdown', function (e) {
            if (e.pointerType !== 'mouse' || e.button !== 0 || !over(el)) return;
            if (e.target.closest && e.target.closest('input,select,textarea,[contenteditable]')) return;
            cur = el; sx = e.clientX; sl = el.scrollLeft; moved = false;
        });
        el.addEventListener('click', function (e) {
            if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; }
        }, true);
        el.addEventListener('dragstart', function (e) { if (over(el)) e.preventDefault(); });
        el.addEventListener('mouseenter', function () { el.classList.toggle('hs-on', over(el)); });
    }
    window.addEventListener('pointermove', function (e) {
        if (!cur) return;
        var dx = e.clientX - sx;
        if (!moved && Math.abs(dx) > 5) { moved = true; cur.classList.add('hs-drag'); }
        if (moved) cur.scrollLeft = sl - dx;
    });
    window.addEventListener('pointerup', function () {
        if (!cur) return;
        cur.classList.remove('hs-drag'); cur = null;
        setTimeout(function () { moved = false; }, 0);
    });
    // стрілки по краях смуги, коли вона не вміщається
    function strilky(el) {
        if (el.__st || el.matches('.lb-strip')) return; var host = el.offsetParent; if (!host) return;
        if (/sticky|fixed|absolute/.test(getComputedStyle(el).position)) return;
        el.__st = 1;
        var B = [-1, 1].map(function (k) {
            var b = document.createElement('button'); b.type = 'button'; b.tabIndex = -1; b.className = 'hs-b hs-' + (k < 0 ? 'l' : 'r'); b.title = k < 0 ? 'Гортати ліворуч' : 'Гортати праворуч'; b.setAttribute('aria-hidden', 'true');
            b.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22"><path d="' + (k < 0 ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7') + '" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
            b.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); el.scrollBy({ left: k * Math.max(160, el.clientWidth * .7), behavior: 'smooth' }); });
            b.hidden = true; host.appendChild(b); return b;
        });
        function onov() {
            var m = el.scrollWidth - el.clientWidth, on = over(el) && el.offsetHeight > 0, h = el.offsetHeight, vys = h > 90, f = el, c = '';
            while (f && f.nodeType === 1) { c = getComputedStyle(f).backgroundColor; if (c && !/, 0\)|transparent/.test(c)) break; f = f.parentNode; }
            B.forEach(function (b, n) {
                b.hidden = !on || (n ? el.scrollLeft >= m - 2 : el.scrollLeft <= 2); if (b.hidden) return;
                b.classList.toggle('hs-v', vys); b.style.setProperty('--hs', c || '#fff'); b.style.color = getComputedStyle(el).color;
                b.style.top = el.offsetTop + (vys ? h / 2 - 24 : 0) + 'px'; b.style.height = vys ? '48px' : h + 'px';
                b.style.left = el.offsetLeft + (n ? el.offsetWidth - 48 : 0) + 'px';
            });
        }
        el.addEventListener('scroll', onov, { passive: true }); addEventListener('resize', onov); addEventListener('load', onov);
        if ('ResizeObserver' in window) new ResizeObserver(onov).observe(el);
        new MutationObserver(onov).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
        onov();
    }
    function scan(root) { (root || document).querySelectorAll(SEL).forEach(function (el) { bind(el); strilky(el); }); }
    var st = document.createElement('style');
    st.textContent = '.hs-b{position:absolute;z-index:6;display:grid;place-items:center;width:48px;margin:0;padding:0;border:0;border-radius:0;background:var(--hs);cursor:pointer}.hs-b[hidden]{display:none}.hs-b:before{content:"";position:absolute;top:0;bottom:0;width:28px;pointer-events:none}.hs-l:before{left:100%;background:linear-gradient(90deg,var(--hs),transparent)}.hs-r:before{right:100%;background:linear-gradient(270deg,var(--hs),transparent)}.hs-l{box-shadow:-5px 0 0 var(--hs)}.hs-r{box-shadow:5px 0 0 var(--hs)}.hs-b.hs-v{border-radius:50%;box-shadow:0 2px 12px rgba(0,0,0,.28)}.hs-v:before{display:none}.hs-b:hover svg{transform:scale(1.25)}.hs-on{cursor:grab}.hs-drag{cursor:grabbing!important;user-select:none;scroll-behavior:auto!important;scroll-snap-type:none!important}.hs-drag *{pointer-events:none}';
    function start() {
        document.head.appendChild(st); scan();
        if ('MutationObserver' in window) {
            var t = 0;
            new MutationObserver(function () { clearTimeout(t); t = setTimeout(scan, 300); }).observe(document.body, { childList: true, subtree: true });
        }
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

// ================================================
// «Назад» на телефоні спершу закриває відкрите вікно: меню, пошук, світлину, скан, картку
// ================================================
(function () {
    'use strict';
    if (!window.history || !history.pushState || !matchMedia('(max-width: 1024px), (pointer: coarse)').matches) return;
    var BTN = '#ULB-CLOSE,#SFS-CLOSE,[data-lb-close],.smr-lb-close,#ZHLB-CLOSE,#akLbClose,#RJLB-CLOSE,#lbClose,#pmClose,#dClose,#ww1MapLbClose,.ww1-prof-close,.w18-dv-x,#MFS-CLOSE,#TPFSC,#prX,.dxr-close';
    var armed = false, touched = false, wait = null;
    function seen(e) {
        var r = e.getBoundingClientRect();
        if (!r.width || !r.height || r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) return false;
        for (; e && e.nodeType === 1; e = e.parentElement) {
            var s = getComputedStyle(e);
            if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05) return false;
        }
        return true;
    }
    // повертає дію, що закриває верхнє відкрите вікно, або null
    function top() {
        var d = document.querySelector('dialog[open]'); if (d) return function () { d.close(); };
        var s = document.querySelector('.dxk.on'); if (s) return function () { s.click(); };
        var t = document.getElementById('mobileToggle');
        if (t && document.body.classList.contains('menu-open')) return function () { t.click(); };
        var b = [].filter.call(document.querySelectorAll(BTN), seen).pop(); if (b) return function () { b.click(); };
        if (document.querySelector('[data-pop]:not([hidden])')) return function () { document.body.dispatchEvent(new Event('pointerdown', { bubbles: true })); };
        var f = document.getElementById('ak-fs');
        if (f && document.documentElement.classList.contains('ak-lock')) return function () { f.click(); };
        return null;
    }
    function check() {
        wait = null;
        if (armed || !touched || !top()) return;
        try {
            history.scrollRestoration = 'manual';
            history.replaceState({ dxBase: 1 }, '');
            history.pushState({ dxOv: 1 }, '');
            armed = true;
        } catch (e) {}
    }
    function later() { if (!wait) wait = setTimeout(check, 420); }
    addEventListener('pointerdown', function () { touched = true; }, true);
    addEventListener('click', later, true);
    addEventListener('pagehide', function () { history.scrollRestoration = 'auto'; });
    addEventListener('popstate', function (e) {
        var st = e.state || {};
        if (!armed) { if (st.dxOv) armed = true; return; }
        armed = false;
        if (!st.dxBase) return; // перехід за якорем на тій самій сторінці
        history.scrollRestoration = 'auto';
        var close = top();
        if (close) { close(); later(); } else history.back();
    });
    function watch() {
        new MutationObserver(later).observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ['class', 'hidden', 'open'] });
    }
    if (document.body) watch(); else document.addEventListener('DOMContentLoaded', watch);
})();
