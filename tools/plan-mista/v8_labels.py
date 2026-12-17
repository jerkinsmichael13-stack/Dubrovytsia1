"""v7: label audit. For each view (zoom x centre x period), list label boxes and problems:
overlap between labels, label outside map / under panel or cartouche, label over building or icon, duplicates in view.
usage: python3 v7_labels.py <site_root> <port> <out.csv> [--mobile]"""
import sys, json, subprocess, time, csv, itertools
from playwright.sync_api import sync_playwright
root, port, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
mobile = '--mobile' in sys.argv
CENTRES = [(51.5712, 26.5657), (51.5745, 26.5675), (51.5675, 26.5655), (51.5640, 26.5600), (51.5730, 26.5560),
           (51.5800, 26.5710), (51.5600, 26.5620), (51.5560, 26.5590)]
ZOOMS = [15, 15.5, 16, 16.5, 17, 17.5, 18, 18.5, 19]
PERIODS = ['now', 'pl']
JS = r"""
() => {
  const map = window.PM_MAP, mel = document.getElementById('pm-map'), m = mel.getBoundingClientRect();
  const out = [];
  document.querySelectorAll('.pm-labsvg text').forEach(t => {
    const r = t.getBoundingClientRect();
    out.push({t: t.textContent, cls: t.getAttribute('class'), fs: parseFloat(t.style.fontSize), x0: r.left - m.left, y0: r.top - m.top, x1: r.right - m.left, y1: r.bottom - m.top,
      n: t.getNumberOfChars ? t.getNumberOfChars() : 0, len: t.getComputedTextLength ? t.getComputedTextLength() : 0});
  });
  // per-glyph boxes for path text (rotated text has big bbox)
  out.forEach((o, i) => {
    const t = document.querySelectorAll('.pm-labsvg text')[i]; o.g = [];
    try { const n = t.getNumberOfChars(); for (let k = 0; k < n; k++) { const e = t.getExtentOfChar(k); o.g.push([e.x, e.y, e.x + e.width, e.y + e.height]); } } catch (e) {}
    // glyphs not rendered (beyond path) have zero extent
    o.missing = o.g.filter(b => b[2] - b[0] < 0.01).length;
  });
  const icons = [...document.querySelectorAll('.pm-labsvg .pm-ic')].map(g => { const r = g.getBoundingClientRect(); return [r.left - m.left, r.top - m.top, r.right - m.left, r.bottom - m.top]; });
  const pan = document.getElementById('pmPanel').getBoundingClientRect(), cart = document.querySelector('.pm-cart').getBoundingClientRect();
  // buildings hit test per glyph centre (exclude own building for landmarks)
  out.forEach(o => { o.onb = 0; o.g.forEach(b => { const cx = (b[0] + b[2]) / 2 + m.left, cy = (b[1] + b[3]) / 2 + m.top;
      const els = document.elementsFromPoint(cx, cy); if (els.some(e => e.closest && e.closest('.leaflet-bld-pane') && e.tagName === 'path')) o.onb++; }); });
  return {icons: icons, labels: out, panel: [pan.left - m.left, pan.top - m.top, pan.right - m.left, pan.bottom - m.top], cart: [cart.left - m.left, cart.top - m.top, cart.right - m.left, cart.bottom - m.top], size: [m.width, m.height]};
}
"""
srv = subprocess.Popen(['python3', '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
rows = []
def inter(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844} if mobile else {'width': 1440, 'height': 900}, device_scale_factor=1, is_mobile=mobile, has_touch=mobile)
        ctx.add_init_script("try{localStorage.setItem('dx-consent','no');localStorage.removeItem('pm-period2');localStorage.setItem('pm-cart-min','0')}catch(e){}")
        pg = ctx.new_page()
        pg.route('**/*googletagmanager*', lambda r: r.abort()); pg.route('**/*imgur*', lambda r: r.abort())
        pg.goto(f'http://127.0.0.1:{port}/plan-mista.html', wait_until='networkidle')
        pg.wait_for_function('window.PM_MAP'); pg.evaluate('document.fonts.ready')
        for per in PERIODS:
            pg.evaluate("document.querySelector('#pmPeriods button[data-p=%s]').click()" % per)
            for z in ZOOMS:
                for ci, (la, ln) in enumerate(CENTRES):
                    pg.evaluate(f"window.PM_MAP.setView([{la},{ln}],{z},{{animate:false}}); 0"); pg.wait_for_timeout(60)
                    R = pg.evaluate(JS); L = R['labels']; W_, H_ = R['size']
                    view = f'{per} z{z} c{ci}'
                    for o in L:
                        if o['missing']: rows.append(dict(view=view, label=o['t'], problem=f"обрізано: {o['missing']} з {len(o['g'])} літер не вміщаються в шлях"))
                        if any(g[0] < 0 or g[1] < 0 or g[2] > W_ or g[3] > H_ for g in o['g'] if g[2] - g[0] > 0.01): rows.append(dict(view=view, label=o['t'], problem='виходить за край мапи'))
                        for k, box in (('панель', R['panel']), ('картуш', R['cart'])):
                            if (not mobile and k == 'панель') or k == 'картуш' or (mobile and k == 'панель'):
                                if any(inter(g, box) > 4 for g in o['g']): rows.append(dict(view=view, label=o['t'], problem=f'під {k}ем'))
                        for ic in R['icons']:
                            if any(inter(g, ic) > 6 for g in o['g']) and not (o['cls'] or '').startswith(('pm-pl', 'pm-sq')): rows.append(dict(view=view, label=o['t'], problem='підпис на значку орієнтира'))
                        if o['onb'] and o['g'] and (o['cls'] or '').startswith(('pm-pl', 'pm-sq')):
                            share = o['onb'] / len(o['g'])
                            if share > 0.25: rows.append(dict(view=view, label=o['t'], problem=f"на будинках: {o['onb']} з {len(o['g'])} літер"))
                    for a, c in itertools.combinations(L, 2):
                        s = sum(inter(g, h) for g in a['g'] for h in c['g'])
                        if s > 6: rows.append(dict(view=view, label=a['t'] + ' × ' + c['t'], problem=f'підписи накладаються ({s:.0f} пкс²)'))
                    seen = {}
                    for o in L:
                        seen.setdefault(o['t'], []).append(o)
                    for t, os_ in seen.items():
                        if len(os_) > 1:
                            d = min(((a['x0'] + a['x1'] - c['x0'] - c['x1']) ** 2 + (a['y0'] + a['y1'] - c['y0'] - c['y1']) ** 2) ** .5 / 2 for a, c in itertools.combinations(os_, 2))
                            if d < 500: rows.append(dict(view=view, label=t, problem=f'дубль у вікні: {len(os_)} рази, відстань {d:.0f} пкс'))
                    if per == 'pl' and ci == 0:
                        rows.append(dict(view=view, label='—', problem='підписів: %d; розміри: %s' % (len(L), sorted(set(round(o['fs'], 1) for o in L)))))
        b.close()
finally:
    srv.terminate()
with open(outp, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['view', 'label', 'problem']); w.writeheader(); w.writerows(rows)
from collections import Counter
print(Counter(r['problem'].split(':')[0].split(' (')[0] for r in rows))
