"""v9: screenshot of the plan page map area (header and side panel hidden, map fills the window).
usage: shot.py out.png lat lng zoom [plan|photo] [W H] [--js file]"""
import sys
from playwright.sync_api import sync_playwright
a=[x for x in sys.argv[1:] if not x.startswith('--')]
out,lat,lng,z=a[0],float(a[1]),float(a[2]),float(a[3]); mode=a[4] if len(a)>4 else 'plan'
W,H=(int(a[5]),int(a[6])) if len(a)>6 else (2004,1280)
CSS=".header,.pm-panel,.pm-tog{display:none!important} #pm-map{position:fixed!important;left:0!important;top:0!important;width:100vw!important;height:100vh!important}"
def render(pg):
    pg.goto('http://127.0.0.1:8799/plan-mista.html',wait_until='networkidle'); pg.wait_for_function('window.PM_MAP'); pg.evaluate('document.fonts.ready')
    pg.add_style_tag(content=CSS); pg.evaluate("PM_MAP.invalidateSize({animate:false})")
    pg.evaluate(f"PM_MAP.setView([{lat},{lng}],{z},{{animate:false}})"); pg.wait_for_timeout(900)
    if mode=='photo': pg.evaluate("(()=>{const i=document.querySelector('[data-lay=photo]'); if(!i.checked){i.checked=true;i.dispatchEvent(new Event('change'))}; window.PM_MAP&&0})()"); pg.evaluate("(()=>{const o=document.getElementById('pmPhotoOp'); o.value=100; o.dispatchEvent(new Event('input'))})()"); pg.wait_for_timeout(2500)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':W,'height':H},device_scale_factor=1)
    ctx.add_init_script("try{localStorage.setItem('dx-consent','no');localStorage.removeItem('pm-period2')}catch(e){}")
    pg=ctx.new_page()
    for pat in ('**/*googletagmanager*','**/*imgur*','**/tile.openstreetmap.org/**'): pg.route(pat,lambda r:r.abort())
    render(pg)
    r=pg.evaluate("(()=>{const r=document.getElementById('pm-map').getBoundingClientRect();return [r.left,r.top,r.width,r.height,PM_MAP.getZoom(),PM_MAP.getCenter().lat,PM_MAP.getCenter().lng]})()")
    print(r); pg.screenshot(path=out); b.close()
