#!/usr/bin/env python3
"""The chef on the map, two phones at once: python3 qa/trip.py [webkit]. Real Postgres, GPS given by the browser, tiles are stubbed."""
import json, os, subprocess, sys, urllib.request, datetime, atexit, math
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); PORT = 8767; U = f'http://localhost:{PORT}/'; SH = os.path.join(H, 'shots'); R = os.path.join(H, '../..'); ENG = sys.argv[1] if len(sys.argv) > 1 else 'chromium'
srv = subprocess.Popen(['node', os.path.join(H, 'server.mjs'), str(PORT)], stdout=subprocess.PIPE, text=True); srv.stdout.readline(); atexit.register(srv.terminate)
def sql(q, p=()):
    r = json.load(urllib.request.urlopen(urllib.request.Request(U + 'mock/sql', json.dumps({'q': q, 'p': list(p)}).encode(), {'content-type': 'application/json'})))
    if r.get('error'): raise Exception(r['error'])
    return r['rows']
ok = bad = 0; errs = []
def check(n, c, info=''):
    global ok, bad
    if c: ok += 1; print('  ok   ' + n)
    else: bad += 1; print('  FAIL', n, info)
def page(br, geo=None, w=390, h=844, **k):
    c = br.new_context(viewport={'width': w, 'height': h}, color_scheme='light', permissions=['geolocation'] if geo else [], geolocation=geo and {'latitude': geo[0], 'longitude': geo[1], 'accuracy': 12}, **k); p = c.new_page()
    p.route('**/images.unsplash.com/**', lambda r: r.fulfill(path=os.path.join(R, 'cat-guide.jpg'))); p.route('**/tiles.openfreemap.org/**', lambda r: r.fulfill(content_type='application/json', body='{"tilejson":"3.0.0","tiles":["https://tiles.openfreemap.org/x/{z}/{x}/{y}.pbf"],"minzoom":0,"maxzoom":14}') if r.request.url.endswith('planet') else r.fulfill(status=200, content_type='application/x-protobuf', body=b''))
    p.on('pageerror', lambda e: 'tick (' in (e.stack or '') or errs.append('pageerror ' + str(e) + (e.stack or '')[:500])); p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not any(x in m.text for x in ('ERR_', 'Failed to load', 'Fetch', 'AJAXError')) else None)
    p.goto(U); p.wait_for_selector('.ct'); p.evaluate("document.getElementById('splash')?.remove()"); return p
A = lambda p, a: p.locator(f'[data-a="{a}"]').locator('visible=true').first
def click(p, a):
    if a in ('login', 'join') and not A(p, a).count(): p.locator('nav [data-id=me]').click(); p.wait_for_timeout(200)
    A(p, a).click(); p.wait_for_timeout(200)
def reg(p, mail, name, tel, chef=0):
    click(p, 'join' if chef else 'login'); p.fill('#gm', mail); click(p, 'sendcode'); p.fill('#cd', '12345678'); click(p, 'verify'); p.wait_for_timeout(900); p.fill('#nm', name); p.fill('#cp', tel); p.check('#age')
    if chef: p.locator('[data-a=sfc][data-id=chef]').click(); p.locator('[data-a=sfs]').first.click(); p.fill('[data-sf=rate]', '80'); p.fill('[data-sf=menu]', 'Плов, Курутоб')
    click(p, 'register'); p.wait_for_selector('nav button')
def geo(p, la, ln, acc=12): p.context.set_geolocation({'latitude': la, 'longitude': ln, 'accuracy': acc})
def shot(p, n): p.wait_for_timeout(500); p.screenshot(path=os.path.join(SH, n + '.png'))
def wait(f, s=15):
    for _ in range(int(s * 4)):
        if f(): return True
        P0.wait_for_timeout(250)
    return False
row = lambda: (sql('select st, lat, lng, spd from public.osh_trip') or [{}])[0]
HOME = (38.5731, 68.7864); START = (38.5480, 68.7600)
with sync_playwright() as pw:
    br = getattr(pw, ENG).launch(**({'args': ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']} if ENG == 'chromium' else {}))
    ch = page(br, START); P0 = ch; reg(ch, 'chefontheroad@gmail.com', 'Фирӯз Назаров', '901112233', 1); ch.set_input_files('#pa', os.path.join(R, 'cat-chef.jpg')) if ch.locator('#pa').count() else (click(ch, 'tab'))
    ch.wait_for_timeout(600)
    ad = page(br); reg(ad, 'boss.admin@gmail.com', 'Админ', '900000001'); sql("update public.osh_accounts set adm=true where doc->>'name'='Админ'"); sql("with a as materialized (select set_config('osh.sys','1',true)) update public.osh_chefs set doc = doc || '{\"ver\":true}' from a"); ad.context.close()
    cl = page(br, HOME); reg(cl, 'alisher.client@gmail.com', 'Алишер Рахимов', '918112233')
    print('Заказ'); cl.locator('[data-a=gocat]').first.click(); cl.wait_for_timeout(600); cl.locator('[data-a=open]').first.click(); shot(cl, 'n-chef'); click(cl, 'book'); cl.fill('[data-a=ba]', 'Рудаки 48, кв. 12'); cl.locator('#sbtn').click(); cl.wait_for_selector('.oc[id]')
    print('Дом на карте'); click(cl, 'mppin'); check('карта открылась', cl.locator('#mp').count() == 1); m = wait(lambda: cl.locator('.maplibregl-canvas').count() == 1); check('движок карты загрузился', m)
    wait(lambda: cl.locator('[data-a=mpsave]').is_enabled()); click(cl, 'mpme'); cl.wait_for_timeout(1500); shot(cl, 't-pin'); click(cl, 'mpsave'); check('карта закрылась', wait(lambda: cl.locator('#mp').count() == 0))
    d = sql('select doc from public.osh_addr')[0]['doc']; check('сохранён именно дом под меткой', abs(d['lat'] - HOME[0]) < .0002 and abs(d['lng'] - HOME[1]) < .0002, d)
    check('до принятия у повара нет кнопки и точки', ch.locator('[data-a=trg]').count() == 0 and '38.57' not in json.dumps(ch.evaluate('TRIPS')))
    print('Поездка'); click(ch, 'tab') if not ch.locator('[data-a=acc]').count() else None; wait(lambda: ch.locator('[data-a=acc]').count() > 0); click(ch, 'acc'); check('после принятия есть «Я выехал»', wait(lambda: ch.locator('[data-a=trg]').count() == 1)); ch.evaluate('tripPull(1)'); ch.wait_for_timeout(500); shot(ch, 't-chef0')
    check('пока повар не включил, на сервере пусто', sql('select count(*)::int n from public.osh_trip')[0]['n'] == 0)
    click(ch, 'trg'); shot(ch, 't-ask'); check('сначала объяснение, геолокация ещё не включена', ch.evaluate('TR') is None and ch.locator('.shl li').count() == 4); click(ch, 'trok')
    check('точка дошла до сервера', wait(lambda: row().get('st') == 'go')); check('у повара видна полоса', ch.locator('#trb').is_visible()); shot(ch, 't-chef')
    cl.evaluate('TRB=0'); check('клиент узнал сам, без перезагрузки', wait(lambda: 'Повар едет к вам' in cl.inner_text('#app'), 40)); shot(cl, 't-card'); click(cl, 'mpsee'); cl.wait_for_timeout(2500); check('на карте повар и дом', cl.locator('.mk.cook').count() == 1 and cl.locator('.mk.home').count() == 1)
    t0 = cl.inner_text('#mpc'); hb = cl.locator('.mk.home').bounding_box(); cb = cl.locator('.mk.cook').bounding_box(); check('дом стоит на своём месте: выше и правее повара', hb['x'] > cb['x'] + 40 and hb['y'] < cb['y'] - 40, (hb, cb)); check('расстояние по прямой верное', '3,6 км' in t0 or '3,7 км' in t0, t0); check('времени нет, пока скорость неизвестна', 'мин' not in t0.replace('мин назад', ''), t0)
    # the chef drives: 9 m/s for a minute, the phone's own clock is moved so the test is short
    pos = lambda: cl.evaluate("(()=>{const r=document.querySelector('.mk.cook').getBoundingClientRect();return MP.to})()")
    a0 = pos(); n = 12
    for i in range(1, n + 1):
        k = i / 24; ch.evaluate('TR.pts.forEach(p=>p[0]-=5200)'); geo(ch, START[0] + (HOME[0] - START[0]) * k, START[1] + (HOME[1] - START[1]) * k); ch.wait_for_timeout(700)
    check('скорость посчитана по пути', wait(lambda: (row().get('spd') or 0) > 10, 20), row()); check('метка у клиента сдвинулась сама', wait(lambda: pos() != a0, 12)); cl.wait_for_timeout(5000)
    t1 = cl.inner_text('#mpc'); check('появилось примерное время', '–' in t1 and 'мин' in t1, t1); shot(cl, 't-map'); check('история не копится', sql('select count(*)::int n from public.osh_trip')[0]['n'] == 1)
    import re
    for l in ('en', 'tg', 'ru'):
        cl.evaluate(f"document.body.insertAdjacentHTML('beforeend','<button id=tl hidden data-a=lang data-id={l}></button>');tl.click();tl.remove()"); click(cl, 'mpx'); click(cl, 'mpsee'); wait(lambda: cl.locator('.mk.cook').count() == 1); cl.wait_for_timeout(700); x = cl.inner_text('#mpc').replace('Рудаки 48, кв. 12', ''); print('   ', l, x.replace(chr(10), ' / '))
        if l == 'en': check('английский без русских слов', not re.search('[а-яё]{3,}', x.replace('Исмоили Сомони', '')), x); shot(cl, 't-en')
    cl.evaluate("document.body.insertAdjacentHTML('beforeend','<button id=tt hidden data-a=theme></button>');tt.click();tt.remove()"); cl.wait_for_timeout(2500); shot(cl, 't-dark'); cl.evaluate("document.body.insertAdjacentHTML('beforeend','<button id=tt hidden data-a=theme></button>');tt.click();tt.remove()")
    print('Без интернета'); ch.context.set_offline(True); geo(ch, 38.5650, 68.7780); ch.wait_for_timeout(6500); check('повар видит, что связи нет', 'Нет интернета' in ch.inner_text('#trb'), ch.inner_text('#trb')); b = row()['lat']; ch.context.set_offline(False); check('связь вернулась, точка ушла', wait(lambda: abs(row()['lat'] - 38.565) < .0001, 15), (b, row()))
    cl.context.set_offline(True); check('клиент видит «Нет связи» и последнюю точку', wait(lambda: 'Нет связи' in cl.inner_text('#mpc'), 14) and cl.locator('.mk.cook').count() == 1); cl.context.set_offline(False); check('у клиента связь вернулась', wait(lambda: 'Нет связи' not in cl.inner_text('#mpc'), 15))
    sql("update public.osh_trip set at = now() - interval '4 minutes'"); ch.evaluate('TR.busy=1'); check('старая точка честно помечена', wait(lambda: '4 мин назад' in cl.inner_text('#mpc') and 'old' in cl.locator('#mp').get_attribute('class'), 10), cl.inner_text('#mpc')); check('по старой точке время не показываем', '–' not in cl.inner_text('#mpc')); shot(cl, 't-old'); ch.evaluate('TR.busy=0')
    print('Остановка'); ch.reload(); ch.wait_for_selector('#trb', timeout=9000); check('после перезагрузки поездка продолжилась, полоса видна', True); click(ch, 'trx'); check('выключил: на сервере координат нет', wait(lambda: row() == {'st': 'off', 'lat': None, 'lng': None, 'spd': None}), row()); check('полосы больше нет', ch.locator('#trb').count() == 0); check('у клиента метка исчезла', wait(lambda: cl.locator('.mk.cook').count() == 0, 12)); g = row(); geo(ch, 38.5700, 68.7800); ch.wait_for_timeout(6000); check('после выключения ничего не передаётся', row() == g, row())
    click(ch, 'trg'); wait(lambda: row().get('st') == 'go'); ch.context.set_offline(True); click(ch, 'trx'); ch.wait_for_timeout(1500); check('выключил без интернета: телефон молчит, сервер ещё не знает', ch.evaluate('TR') is None and row()['st'] == 'go'); ch.context.set_offline(False); check('интернет вернулся: сервер выключил сам', wait(lambda: row()['st'] == 'off', 10), row())
    click(ch, 'trg'); wait(lambda: row().get('st') == 'go'); geo(ch, HOME[0] + .0002, HOME[1]); ch.wait_for_timeout(1200); geo(ch, HOME[0] + .0001, HOME[1]); check('приехал: выключилось само', wait(lambda: row()['st'] == 'here' and row()['lat'] is None, 30), row()); check('клиент видит «Повар на месте»', wait(lambda: 'Повар на месте' in cl.inner_text('#mpc'), 12)); shot(cl, 't-here')
    click(cl, 'mpx'); check('страница под картой жива', cl.locator('.oc[id]').is_visible())
    print('Отмена и запрет'); click(ch, 'trg') if ch.locator('[data-a=trg]').count() else ch.evaluate("trAsk(Object.keys(D.orders)[0])"); geo(ch, *START); wait(lambda: row().get('st') == 'go'); click(cl, 'cx'); check('заказ отменён: у повара всё выключилось', wait(lambda: ch.evaluate('TR') is None and ch.locator('#trb').count() == 0, 15)); check('строка удалена', sql('select count(*)::int n from public.osh_trip')[0]['n'] == 0)
    no = page(br, None, 1280, 800); no.evaluate("TRIPAPI&&(ses='x',D.accounts.x={name:'x',role:'chef'},D.orders.o1={id:'o1',cid:'x',st:1,date:today,days:1,kind:'chef'},ready=true,localStorage.setItem('pctc','1'),trAsk('o1'))"); check('запрет геолокации: подсказка, а не тишина', wait(lambda: 'Геолокация запрещена' in no.inner_text('#ov'), 8) and no.evaluate('TR') is None)
    check('ошибок в консоли нет', not errs, errs[:4]); br.close()
print(f'\n{ENG}: {ok} ok, {bad} failed'); sys.exit(1 if bad else 0)
