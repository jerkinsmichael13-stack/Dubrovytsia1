"""v9: before/after screenshots of the owner's three views (plan layer) and overlays of his sketch on the new plan.
The page is rendered at the same view as his screenshots: the zoom of our registration rendering and device scale 1/0.9428 ≈ 1.061
(his screenshots are at that scale), centred on the registered centre of his screenshot.
usage: python3 v9_preview.py <before site root> <after site root> <out dir>"""
import sys, os, subprocess, time, json, numpy as np, cv2
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v9_lib import sketch, utm_to_px, SK, VC
from playwright.sync_api import sync_playwright
before, after, outd = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outd, exist_ok=True)
S = sketch()
CSS = ".header,.pm-panel,.pm-tog{display:none!important} .pm{position:fixed!important;inset:0!important;height:100vh!important} #pm-map{position:fixed!important;left:0!important;top:0!important;width:100vw!important;height:100vh!important}"
srv = [subprocess.Popen(['python3', '-m', 'http.server', str(p), '--bind', '127.0.0.1'], cwd=r, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
       for p, r in ((8801, before), (8802, after))]
time.sleep(1.5)
NAME = {'v1': 'view1', 'v2': 'view2', 'v3': 'view3'}
def shoot(port, vk, path, photo=False):
    V = S['views'][vk]; W, H = V['owner_size']
    zr = np.floor(V['equiv_zoom'] * 4) / 4; dpr = 2 ** (V['equiv_zoom'] - zr)     # his page: zoom on the 0.25 grid, device scale ≈ 1.061
    with sync_playwright() as p:
        b = p.chromium.launch(); ctx = b.new_context(viewport={'width': round(W / dpr), 'height': round(H / dpr)}, device_scale_factor=dpr)
        ctx.add_init_script("try{localStorage.setItem('dx-consent','no');localStorage.removeItem('pm-period2')}catch(e){}")
        ctx.add_init_script("(()=>{const s=document.createElement('style');s.textContent=%s;document.documentElement.appendChild(s)})()" % json.dumps(CSS))   # map full-window from the start (no paper band)
        pg = ctx.new_page()
        for pat in ('**/*googletagmanager*', '**/*imgur*', '**/tile.openstreetmap.org/**'): pg.route(pat, lambda r: r.abort())
        pg.goto(f'http://127.0.0.1:{port}/plan-mista.html', wait_until='networkidle'); pg.wait_for_function('window.PM_MAP'); pg.evaluate('document.fonts.ready')
        pg.add_style_tag(content=CSS); pg.evaluate("PM_MAP.invalidateSize({animate:false})")
        pg.evaluate(f"PM_MAP.setView([{V['centre_lat']},{V['centre_lng']}],{zr},{{animate:false}})"); pg.wait_for_timeout(1200)
        pg.screenshot(path=path); b.close()
    im = cv2.imread(path)
    if im.shape[1] != W or im.shape[0] != H: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); cv2.imwrite(path, im)
    return im
def bmask(im): return np.linalg.norm(im.astype(float) - np.array([77, 105, 185]), axis=2) < 40
NS = json.load(open(SK + 'new_streets.json'))['lines']
SB = json.load(open(SK + 'sketch_buildings.json'))
report = {}
try:
    for vk in ('v1', 'v2', 'v3'):
        n = NAME[vk]
        bef = shoot(8801, vk, f'{outd}/{n}_before.png'); aft = shoot(8802, vk, f'{outd}/{n}_after.png')
        own = cv2.imread(SK + f'{vk}_owner_plan.png')
        # how well our 'before' matches his plan screenshot (building edges), outside the UI corners
        e1 = cv2.Canny(bmask(own).astype(np.uint8) * 255, 50, 150) > 0; e2 = cv2.Canny(bmask(bef).astype(np.uint8) * 255, 50, 150) > 0
        H, W = e1.shape; e1[:150, W - 120:] = 0; e1[H - 290:, W - 450:] = 0
        dt = cv2.distanceTransform((~e2).astype(np.uint8), cv2.DIST_L2, 3); d = dt[e1]; d = d[d < 8]
        report[vk] = dict(before_vs_owner_edge_px_median=round(float(np.median(d)), 2), p90=round(float(np.percentile(d, 90)), 2))
        ov = aft.copy()
        for r in S['rects']:
            if r['view'] != vk: continue
            x, y, w, h = r['px']; cv2.rectangle(ov, (x, y), (x + w - 1, y + h - 1), (0, 0, 230), 2)
        for s in S['street_lines']:
            if s['view'] == vk: cv2.line(ov, tuple(map(int, s['px'][0])), tuple(map(int, s['px'][1])), (0, 0, 230), 2)
        for o in NS:
            if o['view'] == vk and 'px' in o: cv2.polylines(ov, [np.array(o['px'], np.int32)], False, (0, 200, 255), 2)
        # new houses: thin blue outline so they can be told apart in the overlay only
        for x in SB['buildings']:
            p = utm_to_px(vk, x['utm']).round().astype(np.int32)
            if (p[:, 0].max() < 0) or (p[:, 1].max() < 0) or p[:, 0].min() > W or p[:, 1].min() > H: continue
            cv2.polylines(ov, [p], True, (200, 90, 0), 1)
        cv2.imwrite(f'{outd}/{n}_overlay.png', ov)
        # zoomed crops (2×) of the busiest parts
        pts = np.array([[r['px'][0] + r['px'][2] / 2, r['px'][1] + r['px'][3] / 2] for r in S['rects'] if r['view'] == vk])
        cw, ch = 700, 450
        for k, (cx, cy) in enumerate(cv2.kmeans(pts.astype(np.float32), 2, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.5), 5, cv2.KMEANS_PP_CENTERS)[2]):
            x0 = int(np.clip(cx - cw / 2, 0, W - cw)); y0 = int(np.clip(cy - ch / 2, 0, H - ch))
            z = np.hstack([cv2.resize(bef[y0:y0 + ch, x0:x0 + cw], None, fx=1.4, fy=1.4), np.full((int(ch * 1.4), 8, 3), 255, np.uint8),
                           cv2.resize(ov[y0:y0 + ch, x0:x0 + cw], None, fx=1.4, fy=1.4)])
            cv2.imwrite(f'{outd}/{n}_zoom{k + 1}_before_vs_overlay.png', z)
finally:
    for s in srv: s.terminate()
json.dump(report, open(f'{outd}/registration_check.json', 'w'), indent=1)
print(report)
