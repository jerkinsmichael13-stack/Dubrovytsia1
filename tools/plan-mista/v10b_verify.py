"""v10b verification: screenshots at z15-19 for several areas + numeric checks of pins and labels.
 - pin offset: centre of every rendered pin (DOM) vs an independent reference computed here with shapely
   (area centroid of the linked building, or the anchor point stored in the data) projected by Leaflet;
 - label overlaps: glyph boxes (getExtentOfChar) of different labels intersecting each other or a pin;
 - labels over buildings: share of glyph area lying on building footprints.
usage: v10b_verify.py port data.js dod.js outdir [W H]"""
import sys, json, math, os
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v10b_lib import *
from shapely.strtree import STRtree
from playwright.sync_api import sync_playwright
port, dpath, xpath, outdir = sys.argv[1:5]
W, H = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (1901, 1209)
os.makedirs(outdir, exist_ok=True)
h, d, t = load_js(dpath); _, X, _ = load_js(xpath)
BF = {f['properties']['id']: f for f in d['buildings']['features']}
refs = {}
for k, m in X['lm'].items():
    if m.get('b') and m['b'] in BF:
        c = U(BF[m['b']]['geometry']).centroid; lng, lat = utm2ll(c.x, c.y); refs[m['b']] = (lat, lng)
AREAS = {'rynok': (51.57114, 26.56788), 'kladovyshche': (51.5798, 26.5717), 'synagoga': (51.5699, 26.5652), 'zhytlova': (51.5640, 26.5580)}
ZS = [15, 16, 17, 18, 19]
CSS = ".header,.pm-panel,.pm-tog{display:none!important} #pm-map .leaflet-control-container{visibility:visible} #pm-map{position:fixed!important;left:0!important;top:0!important;width:100vw!important;height:100vh!important}"
res = []
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    ctx.add_init_script("try{localStorage.setItem('dx-consent','no');localStorage.removeItem('pm-period2');localStorage.setItem('pm-cart-min','0')}catch(e){}")
    pg = ctx.new_page()
    for pat in ('**/*googletagmanager*', '**/*imgur*', '**/tile.openstreetmap.org/**'): pg.route(pat, lambda r: r.abort())
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(f'http://127.0.0.1:{port}/plan-mista.html', wait_until='networkidle'); pg.wait_for_function('window.PM_MAP'); pg.evaluate('document.fonts.ready')
    pg.add_style_tag(content=CSS); pg.evaluate("PM_MAP.invalidateSize({animate:false})")
    for name, (lat, lng) in AREAS.items():
        for z in ZS:
            # arrive at the zoom the way a user does: from the previous zoom, then pan a little (positions must not change on pan)
            pg.evaluate(f"PM_MAP.setView([{lat},{lng}],{z},{{animate:false}})"); pg.wait_for_timeout(500)
            out = f'{outdir}/{name}_z{z}.png'; pg.screenshot(path=out)
            rep = pg.evaluate("PM_API.labelReport()")
            # independent references -> container px
            pins = []
            for pin in rep['pins']:
                bid = None
                for k, m in X['lm'].items():
                    if k == pin['key'] and m.get('b'): bid = m['b']
                if pin['t'] and pin['t'] in [BF[i]['properties'].get('num') for i in BF if BF[i]['properties'].get('num')]:
                    bid = [i for i in BF if BF[i]['properties'].get('num') == pin['t']][0]
                if bid:
                    la, ln = refs.get(bid) or (lambda c: utm2ll(c.x, c.y)[::-1])(U(BF[bid]['geometry']).centroid)
                    ref = 'centroid ' + bid
                else:
                    la, ln = None, None
                    for m in d['landmarks']:
                        if m['t'] == pin['t']: la, ln = m['lat'], m['lng']
                    for f in (d.get('cem_points') or {}).get('features', []):
                        if (f['properties']['kind'] == 'gate') == (pin['t'] == 'Брама') and pin['key'] in ('cem_gate', 'cem_photo'): ln, la = f['geometry']['coordinates']
                    ref = 'anchor'
                cp = pg.evaluate(f"(()=>{{const q=PM_MAP.latLngToContainerPoint([{la},{ln}]);return [q.x,q.y]}})()")
                off = math.hypot(pin['x'] - cp[0], pin['y'] - cp[1])
                if 0 <= pin['x'] <= W and 0 <= pin['y'] <= H: pins.append(dict(t=pin['t'], ref=ref, off_px=round(off, 2)))
            # pan by 300 px and check that label positions (in map coordinates) did not change
            before = pg.evaluate("[...document.querySelectorAll('.pm-labs text')].map(t=>{const r=t.getBoundingClientRect();const l=PM_MAP.containerPointToLatLng([r.left,r.top]);return [t.textContent,l.lat.toFixed(7),l.lng.toFixed(7),r.left>320&&r.top>220&&r.right<innerWidth-320&&r.bottom<innerHeight-220]})")
            pg.evaluate("PM_MAP.panBy([300,200],{animate:false})"); pg.wait_for_timeout(350)
            after = pg.evaluate("[...document.querySelectorAll('.pm-labs text')].map(t=>{const r=t.getBoundingClientRect();const l=PM_MAP.containerPointToLatLng([r.left,r.top]);return [t.textContent,l.lat.toFixed(7),l.lng.toFixed(7)]})")
            pg.evaluate("PM_MAP.panBy([-300,-200],{animate:false})"); pg.wait_for_timeout(350)
            # jump far away and back (Leaflet moves the layer origin): labels must come back to the same map positions
            pg.evaluate(f"PM_MAP.setView([51.548,26.53],{z},{{animate:false}})"); pg.wait_for_timeout(300)
            pg.evaluate(f"PM_MAP.setView([{lat},{lng}],{z},{{animate:false}})"); pg.wait_for_timeout(400)
            after2 = pg.evaluate("[...document.querySelectorAll('.pm-labs text')].map(t=>{const r=t.getBoundingClientRect();const l=PM_MAP.containerPointToLatLng([r.left,r.top]);return [t.textContent,l.lat.toFixed(7),l.lng.toFixed(7)]})")
            a2 = {(a, round(float(x), 6), round(float(y), 6)) for a, x, y in after2}
            moved_jump = sorted({a for a, x, y, vis in before if vis and (a, round(float(x), 6), round(float(y), 6)) not in a2})
            aset = {(a, round(float(x), 6), round(float(y), 6)) for a, x, y in after}
            moved = sorted({a for a, x, y, vis in before if vis and (a, round(float(x), 6), round(float(y), 6)) not in aset})
            # overlaps between labels (glyph boxes) and with pins
            gl = []
            rep['labels'] = [l for l in rep['labels'] if not (l.get('cls') or '').startswith('pm-numt')]
            for i, lab in enumerate(rep['labels']):
                for bx in lab['boxes']:
                    if bx[2] - bx[0] > 0.5 and bx[3] - bx[1] > 0.5: gl.append((i, box(bx[0] + 0.8, bx[1] + 0.8, bx[2] - 0.8, bx[3] - 0.8)))
            tr = STRtree([g for _, g in gl]); pairs = set()
            for a, (i, g) in enumerate(gl):
                for k in tr.query(g):
                    j = gl[k][0]
                    if j != i and gl[k][1].intersects(g) and gl[k][1].intersection(g).area > 1.0: pairs.add(tuple(sorted((rep['labels'][i]['t'], rep['labels'][j]['t']))))
            pinb = [Point(q['x'], q['y']).buffer(7) for q in rep['pins']]
            lab_pin = set()
            for i, g in gl:
                for pb in pinb:
                    if g.intersection(pb).area > 1.0: lab_pin.add(rep['labels'][i]['t'])
            # glyph area on buildings
            bounds = pg.evaluate("(()=>{const b=PM_MAP.getBounds();return [b.getSouth(),b.getWest(),b.getNorth(),b.getEast()]})()")
            rings = []
            for f in d['buildings']['features'] + d['halls']['features']:
                g = shape(f['geometry'])
                if g.intersects(box(bounds[1], bounds[0], bounds[3], bounds[2])): rings.append(list(g.exterior.coords))
            pxs = pg.evaluate("(R)=>R.map(r=>r.map(c=>{const q=PM_MAP.latLngToContainerPoint([c[1],c[0]]);return [q.x,q.y]}))", rings)
            bpolys = [Polygon(px).buffer(0) for px in pxs]
            btr = STRtree(bpolys) if bpolys else None
            ga = sum(g.area for _, g in gl) or 1
            on_b = sum(bpolys[k].intersection(g).area for _, g in gl for k in (btr.query(g) if btr is not None else []))
            r = dict(area=name, z=z, png=os.path.basename(out), pins=len(pins), pin_max_off_px=max([q['off_px'] for q in pins], default=0), pin_offsets=pins,
                     labels=len(rep['labels']), label_label_overlaps=sorted(pairs), label_pin_overlaps=sorted(lab_pin), glyph_on_buildings_pct=round(100 * on_b / ga, 1),
                     moved_on_pan=moved, moved_on_jump=moved_jump, errors=[e for e in errs if 'Failed to load' not in e][-3:])
            res.append(r)
            print(name, z, 'pins', len(pins), 'maxoff %.2f' % r['pin_max_off_px'], 'labels', r['labels'], 'overlaps', len(pairs), 'lab-pin', len(lab_pin), 'on bld %.1f%%' % r['glyph_on_buildings_pct'], 'moved', moved[:3], 'jump', moved_jump[:3])
    b.close()
json.dump(res, open(outdir + '/checks.json', 'w'), ensure_ascii=False, indent=1)
