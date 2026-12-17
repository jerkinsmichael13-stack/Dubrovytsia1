"""v6: render views of plan-mista.html with Playwright.
usage: python3 v6_render.py <site_root> <port> <views.json> <outdir> [--clean] [--mobile]
views.json: [{"name":..., "lat":..., "lng":..., "z":..., "w":1100, "h":720}]
--clean hides panel/cartouche/zoom controls (for audit squares)."""
import sys, json, subprocess, time, os
from playwright.sync_api import sync_playwright
root, port, vf, outdir = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
clean = '--clean' in sys.argv; mobile = '--mobile' in sys.argv
views = json.load(open(vf)); os.makedirs(outdir, exist_ok=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
CLEAN = '.pm-panel,.pm-cart,.leaflet-control-container,header,.site-header{display:none!important}'
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        w0 = views[0].get('w', 1100); h0 = views[0].get('h', 720)
        ctx = b.new_context(viewport={'width': 390, 'height': 844} if mobile else {'width': w0, 'height': h0},
                            device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile)
        ctx.add_init_script("try{localStorage.setItem('dx-consent','no')}catch(e){}")
        pg = ctx.new_page()
        pg.route('**/*googletagmanager*', lambda r: r.abort())
        pg.route('**/tile.openstreetmap.org/**', lambda r: r.abort())
        pg.goto(f'http://127.0.0.1:{port}/plan-mista.html', wait_until='networkidle', timeout=60000)
        pg.wait_for_function('window.PM_MAP', timeout=30000)
        pg.evaluate('document.fonts.ready')
        if clean: pg.add_style_tag(content=CLEAN)
        for v in views:
            if not mobile and (v.get('w', w0), v.get('h', h0)) != (pg.viewport_size['width'], pg.viewport_size['height']):
                pg.set_viewport_size({'width': v.get('w', w0), 'height': v.get('h', h0)})
                pg.evaluate('window.PM_MAP.invalidateSize(false); 0')
            if v.get('fit'):
                pg.evaluate('window.PM_MAP.fitBounds([[51.5626, 26.5585], [51.5812, 26.5755]], {animate:false}); 0')
            else:
                pg.evaluate(f"window.PM_MAP.setView([{v['lat']},{v['lng']}],{v['z']},{{animate:false}}); 0")
            if v.get('photo'):
                pg.evaluate("(function(){var i=document.querySelector('[data-lay=photo]'); if(!i.checked){i.checked=true;i.dispatchEvent(new Event('change'));}})()")
            pg.wait_for_timeout(250)
            if v.get('photo'):
                try: pg.wait_for_load_state('networkidle', timeout=8000)
                except Exception: pass
                pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(outdir, v['name'] + '.png'))
            if v.get('photo'):
                pg.evaluate("(function(){var i=document.querySelector('[data-lay=photo]'); if(i.checked){i.checked=false;i.dispatchEvent(new Event('change'));}})()")
        b.close()
finally:
    srv.terminate()
