"""v10b: several screenshots of the plan page in one browser session.
usage: v10b_shot.py port shots.json      (list of {out, lat, lng, z, W?, H?, mode?: plan|photo|overlay, js?, metrics?: true})
With metrics=true the page's PM_API.labelReport() (pins/labels in container px) is written next to the png as .json."""
import sys, json
from playwright.sync_api import sync_playwright
port, spec = sys.argv[1], json.load(open(sys.argv[2]))
CSS = ".header,.pm-panel,.pm-tog{display:none!important} #pm-map{position:fixed!important;left:0!important;top:0!important;width:100vw!important;height:100vh!important}"
with sync_playwright() as p:
    b = p.chromium.launch()
    cur = None; pg = None
    for s in spec:
        W, H, dsf = s.get('W', 1901), s.get('H', 1209), s.get('dsf', 1.0606)
        if cur != (W, H, dsf):
            if pg: pg.context.close()
            ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=dsf)
            ctx.add_init_script("try{localStorage.setItem('dx-consent','no');localStorage.removeItem('pm-period2');localStorage.setItem('pm-cart-min','0')}catch(e){}")
            pg = ctx.new_page()
            for pat in ('**/*googletagmanager*', '**/*imgur*', '**/tile.openstreetmap.org/**'): pg.route(pat, lambda r: r.abort())
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(f'http://127.0.0.1:{port}/plan-mista.html', wait_until='networkidle'); pg.wait_for_function('window.PM_MAP'); pg.evaluate('document.fonts.ready')
            pg.add_style_tag(content=CSS); pg.evaluate("PM_MAP.invalidateSize({animate:false})"); cur = (W, H, dsf); photo = False
        mode = s.get('mode', 'plan')
        want = mode in ('photo', 'overlay')
        if want != photo:
            pg.evaluate("(on)=>{const i=document.querySelector('[data-lay=photo]'); if(i.checked!==on){i.checked=on;i.dispatchEvent(new Event('change'))}}", want); photo = want
        if want:
            pg.evaluate(f"(()=>{{const o=document.getElementById('pmPhotoOp'); o.value={100 if mode == 'photo' else 55}; o.dispatchEvent(new Event('input'))}})()")
        pg.evaluate(f"PM_MAP.setView([{s['lat']},{s['lng']}],{s['z']},{{animate:false}})")
        pg.wait_for_timeout(2500 if want else 700)
        pg.evaluate("(h)=>{const c=document.querySelector('.pm-cart'); if(c) c.style.display=h?'none':''}", bool(s.get('nocart')))
        if s.get('js'): pg.evaluate(s['js']); pg.wait_for_timeout(700)
        pg.screenshot(path=s['out'])
        if s.get('metrics'):
            m = pg.evaluate("window.PM_API && PM_API.labelReport ? PM_API.labelReport() : null")
            json.dump(m, open(s['out'][:-4] + '.json', 'w'), ensure_ascii=False)
        print(s['out'], 'errors:', errs[-3:] if errs else [])
    b.close()
