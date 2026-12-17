"""v8: screenshots of interactions (hover, click street, address card, search, swipe, landmark, URL state) — desktop and mobile.
usage: python3 v8_interact.py <site root> <port> <outdir> [--mobile]"""
import sys, subprocess, time, os
from playwright.sync_api import sync_playwright
root, port, outd = sys.argv[1], sys.argv[2], sys.argv[3]; mobile = '--mobile' in sys.argv
os.makedirs(outd, exist_ok=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', port, '--bind', '127.0.0.1'], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
errs = []
P = 'm_' if mobile else 'd_'
def pt_of_street(pg, name, frac=0.5):
    return pg.evaluate("""(n => { const m = window.PM_MAP, D = window.PLAN_MISTA; let best = null;
      D.street_lines.features.forEach(f => { if (f.properties.now !== n) return; const c = f.geometry.coordinates; if (!best || c.length > best.length) best = c; });
      const c = best[Math.floor(best.length * %s)]; const p = m.latLngToContainerPoint([c[1], c[0]]); const r = document.getElementById('pm-map').getBoundingClientRect(); return [r.left + p.x, r.top + p.y]; })""" % frac, name)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844} if mobile else {'width': 1440, 'height': 900}, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile)
        ctx.add_init_script("try{localStorage.setItem('dx-consent','no');localStorage.removeItem('pm-period2');localStorage.removeItem('pm-cart-min')}catch(e){}")
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type == 'error' and 'TUNNEL' not in m.text and 'imgur' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.route('**/*googletagmanager*', lambda r: r.abort()); pg.route('**/*imgur*', lambda r: r.abort())
        pg.goto(f'http://127.0.0.1:{port}/plan-mista.html', wait_until='networkidle'); pg.wait_for_function('window.PM_MAP'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
        shot = lambda n: pg.screenshot(path=f'{outd}/{P}{n}.png')
        shot('01_start')
        pg.evaluate("PM_MAP.setView([51.5703, 26.5640], 17, {animate:false})"); pg.wait_for_timeout(400)
        x, y = pt_of_street(pg, 'Макарівська', 0.75)
        if not mobile:
            pg.mouse.move(x, y); pg.wait_for_timeout(500); shot('02_hover_vulytsia')
            # building hover
            bx = pg.evaluate("(()=>{const l=Object.values(PM_MAP._layers).find(l=>l.feature&&l.feature.properties&&l.feature.properties.id==='path150');return null})()")
            pg.mouse.click(x, y); pg.wait_for_timeout(700); shot('03_klik_vulytsia_kartka')
        else:
            pg.touchscreen.tap(x, y); pg.wait_for_timeout(800); shot('03_tap_vulytsia_kartka')
        # card with addresses: open the voters list
        pg.evaluate("PM_API.openStreet('Спортивна', true)"); pg.wait_for_timeout(1200)
        pg.evaluate("(()=>{document.querySelectorAll('#pmCardB details').forEach(d=>d.open=true); const b=document.getElementById('pmCardB'); b.scrollTop=380;})()"); pg.wait_for_timeout(300)
        shot('04_kartka_adresy_sportyvna')
        pg.evaluate("document.getElementById('pmCardX').click()"); pg.wait_for_timeout(400)
        # address layer
        pg.evaluate("(()=>{var i=document.querySelector('[data-lay=addr]'); i.checked=true; i.dispatchEvent(new Event('change'));})()")
        pg.evaluate("PM_MAP.setView([51.5705, 26.5650], 16, {animate:false})"); pg.wait_for_timeout(500)
        shot('05_shar_adres')
        mk = pg.evaluate("(()=>{const m=[...document.querySelectorAll('.pm-adr')].find(d=>/^Ринок/.test(d.title)); const r=m.querySelector('span').getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2];})()")
        if mk:
            if mobile: pg.touchscreen.tap(mk[0], mk[1])
            else: pg.mouse.click(mk[0], mk[1])
            pg.wait_for_timeout(800); shot('06_kartka_adres_rynok')
            pg.evaluate("document.getElementById('pmCardX').click()"); pg.wait_for_timeout(300)
        pg.evaluate("(()=>{var i=document.querySelector('[data-lay=addr]'); i.checked=false; i.dispatchEvent(new Event('change'));})()")
        # unplaced list
        pg.evaluate("PM_API.showUnplaced(-1)"); pg.wait_for_timeout(500); shot('07_vulytsi_bez_pryviazky')
        pg.evaluate("PM_API.showUnplaced(0)"); pg.wait_for_timeout(400); shot('07b_vulytsia_bez_pryviazky_bereststska')
        pg.evaluate("document.getElementById('pmCardX').click()"); pg.wait_for_timeout(300)
        # search
        if mobile: pg.evaluate("document.getElementById('pmTog').click()"); pg.wait_for_timeout(500)
        pg.click('#pmSearch'); pg.keyboard.type('Jerozol', delay=40); pg.wait_for_timeout(400); shot('08_poshuk_pidkazky')
        pg.keyboard.press('Enter'); pg.wait_for_timeout(1600); shot('09_poshuk_vybrano')
        pg.evaluate("document.getElementById('pmCardX').click()"); pg.wait_for_timeout(300)
        pg.fill('#pmSearch', ''); pg.click('#pmSearch'); pg.keyboard.type('Міцкев', delay=40); pg.wait_for_timeout(300); shot('08b_poshuk_mitskevycha')
        pg.keyboard.press('Escape'); pg.evaluate("document.getElementById('pmSearch').blur()")
        if mobile and pg.evaluate("document.getElementById('pmPanel').classList.contains('is-open')"): pg.evaluate("document.getElementById('pmTog').click()"); pg.wait_for_timeout(400)
        pg.evaluate("document.getElementById('pmPanel').classList.remove('is-open')"); pg.wait_for_timeout(400)
        # landmark card
        pg.evaluate("PM_MAP.setView([51.5709, 26.5683], 17.5, {animate:false})"); pg.wait_for_timeout(500)
        lm = pg.evaluate("(()=>{const g=document.querySelector('[data-lm=kostel]'); if(!g) return null; const r=g.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2];})()")
        if lm:
            if not mobile: pg.mouse.move(lm[0], lm[1]); pg.wait_for_timeout(300); shot('10_hover_orientyr_kostel')
            if mobile: pg.touchscreen.tap(lm[0], lm[1])
            else: pg.mouse.click(lm[0], lm[1])
            pg.wait_for_timeout(800); shot('11_kartka_kostel')
            pg.evaluate("document.getElementById('pmCardB').scrollTop=600"); pg.wait_for_timeout(200); shot('11b_kartka_kostel_dali')
            pg.evaluate("document.getElementById('pmCardX').click()"); pg.wait_for_timeout(300)
        pg.evaluate("PM_API.showLandmark('mist', true)"); pg.wait_for_timeout(1200); shot('12_kartka_mist')
        pg.evaluate("document.getElementById('pmCardX').click()"); pg.wait_for_timeout(300)
        # swipe
        pg.evaluate("PM_MAP.setView([51.5705, 26.5655], 16.5, {animate:false})"); pg.wait_for_timeout(300)
        pg.evaluate("PM_API.setSwipe(true)"); pg.wait_for_timeout(300)
        try: pg.wait_for_load_state('networkidle', timeout=6000)
        except Exception: pass
        pg.wait_for_timeout(500); shot('13_shtorka_50')
        h = pg.evaluate("(()=>{const r=document.querySelector('#pmSwipe span').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2];})()")
        if mobile:
            pg.evaluate("""(([x,y])=>{const el=document.querySelector('#pmSwipe'); const t=(type,xx)=>{const tt=new Touch({identifier:1,target:el,clientX:xx,clientY:y}); const ev=new TouchEvent(type,{touches:type==='touchend'?[]:[tt],changedTouches:[tt],bubbles:true,cancelable:true}); (type==='touchstart'?el:document).dispatchEvent(ev);}; t('touchstart',x); t('touchmove',x-110); t('touchend',x-110);})""", h)
        else:
            pg.mouse.move(h[0], h[1]); pg.mouse.down(); pg.mouse.move(h[0] - 260, h[1], steps=8); pg.mouse.up()
        pg.wait_for_timeout(500); shot('14_shtorka_zsunuta')
        pg.evaluate("PM_API.setSwipe(false)")
        # URL state
        url = pg.evaluate("location.href"); open(f'{outd}/{P}url.txt', 'w').write(url)
        pg.goto(f'http://127.0.0.1:{port}/plan-mista.html?street=' + 'Нова', wait_until='networkidle'); pg.wait_for_function('window.PM_MAP'); pg.wait_for_timeout(1500); shot('15_posylannia_street_Nova')
        open(f'{outd}/{P}url2.txt', 'w').write(pg.evaluate("location.href"))
        # period switch: Polish names, hover on a street without Polish name
        pg.goto(f'http://127.0.0.1:{port}/plan-mista.html?z=17&lat=51.5708&lng=26.5650', wait_until='networkidle'); pg.wait_for_function('window.PM_MAP'); pg.wait_for_timeout(600)
        if mobile: pg.evaluate("document.getElementById('pmTog').click()"); pg.wait_for_timeout(400)
        pg.click('#pmPeriods button[data-p=pl]'); pg.wait_for_timeout(300)
        if mobile: pg.evaluate("document.getElementById('pmTog').click()"); pg.wait_for_timeout(400)
        if not mobile:
            x, y = pt_of_street(pg, 'Воробинська', 0.5); pg.mouse.move(x, y); pg.wait_for_timeout(500)
        shot('16_polski_nazvy_hover_nevidoma')
        b.close()
finally:
    srv.terminate()
print('errors:', errs)
