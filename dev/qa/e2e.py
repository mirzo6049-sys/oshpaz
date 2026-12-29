#!/usr/bin/env python3
"""Whole journeys through the real interface and a real local Postgres: python3 qa/e2e.py  (starts server.mjs itself)"""
import json, os, subprocess, sys, time, urllib.request, datetime, tempfile, re
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); PORT = 8766; U = f'http://localhost:{PORT}/'; SH = os.path.join(H, 'shots'); os.makedirs(SH, exist_ok=True)
import atexit
srv = subprocess.Popen(['node', os.path.join(H, 'server.mjs'), str(PORT)], stdout=subprocess.PIPE, text=True); srv.stdout.readline(); atexit.register(srv.terminate)
def sql(q, p=()):
    r = json.load(urllib.request.urlopen(urllib.request.Request(U + 'mock/sql', json.dumps({'q': q, 'p': list(p)}).encode(), {'content-type': 'application/json'})))
    if r.get('error'): raise Exception(r['error'])
    return r['rows']
ok = bad = 0; errs = []
def check(name, cond, info=''):
    global ok, bad
    if cond: ok += 1; print('  ok   ' + name)
    else: bad += 1; print('  FAIL', name, info)
PNG = os.path.join(tempfile.gettempdir(), 'photo.png')
from PIL import Image; Image.effect_noise((900, 700), 60).convert('RGB').save(PNG)
PDF = os.path.join(tempfile.gettempdir(), 'паспорт.pdf'); open(PDF, 'wb').write(b'%PDF-1.4\n%test\n')
EXE = os.path.join(tempfile.gettempdir(), 'virus.pdf'); open(EXE, 'wb').write(b'MZ\x90\x00not a pdf')
STUB = {'1758273': '#c8d6d2', '1726547': '#7fa9c4', '1714974': '#b89a80'}
def page(br, w=390, h=844, **k):
    c = br.new_context(viewport={'width': w, 'height': h}, color_scheme=k.pop('scheme', 'light'), **k); p = c.new_page()
    def img(r):
        col = next((v for a, v in STUB.items() if a in r.request.url), '#d9b98a'); r.fulfill(content_type='image/svg+xml', body=f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="640"><rect width="640" height="640" fill="{col}"/></svg>')
    p.route('**/images.unsplash.com/**', img); p.route('**/fonts.g*/**', lambda r: r.abort())
    p.on('pageerror', lambda e: errs.append('pageerror ' + str(e))); p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
    p.goto(U); p.wait_for_selector('.ct'); p.evaluate("document.getElementById('splash')?.remove()"); return p
A = lambda p, a, i=None: p.locator(f'[data-a="{a}"]' + (f'[data-id="{i}"]' if i is not None else '')).first
def click(p, a, i=None):
    if a == 'lang': A(p, 'langs').click(); p.wait_for_timeout(150)
    if a == 'login' and i is None and not A(p, a).is_visible(): A(p, 'tab', 'me').click(); p.wait_for_timeout(120)
    A(p, a, i).click(); p.wait_for_timeout(120)
def toast(p, t): p.wait_for_selector(f'.toast:has-text("{t}")', timeout=8000)
def shot(p, n, full=True): p.wait_for_timeout(350); p.screenshot(path=os.path.join(SH, n + '.png'), full_page=full)
def login(p, mail):
    p.fill('#gm', mail); click(p, 'sendcode'); p.fill('#cd', '12345678'); click(p, 'verify'); p.wait_for_timeout(900)
def signup(p, name, tel):
    p.fill('#nm', name); p.fill('#cp', tel); p.check('#age')
def order(oid=None): return sql('select doc from public.osh_orders order by created_at desc limit 1')[0]['doc']
def today(): return (datetime.datetime.utcnow() + datetime.timedelta(hours=5)).date().isoformat()
def day(oid): sql("with a as materialized (select set_config('osh.sys','1',true)) update public.osh_orders set doc = doc || jsonb_build_object('date', $1::text) from a where id=$2", [today(), oid])
def st(): return order()['st']
def overflow(p): return p.evaluate("(()=>{const s=document.querySelector('.sheet');return document.documentElement.scrollWidth>innerWidth+1||(s&&s.scrollWidth>s.clientWidth+1)})()")

with sync_playwright() as pw:
    br = pw.chromium.launch()
    print('Гость')
    g = page(br)
    check('четыре категории', g.locator('.ct').count() == 4); check('заголовок', 'Какая услуга вам нужна?' in g.inner_text('h1'))
    for c in ('chef', 'clean', 'guide', 'trans'):
        click(g, 'gocat', c); n = g.locator('.sv1').count(); check(f'услуги {c} видны', n >= 5, n); 
        for i in range(n): g.locator('.sv1').nth(i).click(); g.wait_for_selector('.svq li'); click(g, 'closex')
        check(f'каждая услуга {c} открывается по нажатию', True); g.go_back(); g.wait_for_timeout(150); check('кнопка «Назад» возвращает на главную', g.locator('.ct').count() == 4)
    click(g, 'gocat', 'clean'); shot(g, 'guest-cat'); g.go_back()

    print('Иностранный гость: номер другой страны')
    f = page(br); click(f, 'lang', 'en'); click(f, 'login'); f.wait_for_timeout(200)
    if f.locator('[data-a=amode][data-id=gm]').is_visible(): check('подсказка про почту на входе по номеру', 'Sign in with email' in f.inner_text('body')); click(f, 'amode', 'gm')
    shot(f, 'login-mail-en'); f.fill('#gm', 'anna@'); click(f, 'sendcode'); check('неполный адрес почты отклонён', 'Check your email address' in f.inner_text('.err'))
    login(f, 'anna.schmidt@outlook.de'); check('код страны по умолчанию +992, подсказка на английском', f.input_value('#cc') == '+992' and 'Replace +992' in f.inner_text('body')); shot(f, 'reg-foreign')
    f.fill('#cc', '+49'); signup(f, 'Anna Schmidt', '12'); click(f, 'register'); check('короткий номер отклонён, код страны не стёрся', 'Check the country code' in f.inner_text('.err') and f.input_value('#cc') == '+49')
    f.fill('#cp', '0151 23456789'); f.check('#age'); click(f, 'register'); f.wait_for_timeout(900)
    check('немецкий номер сохранён', sql("select doc->>'tel' t from public.osh_accounts where doc->>'name'='Anna Schmidt'")[0]['t'] == '4915123456789')
    T = lambda c, n: f.evaluate('([c,n])=>normTel(c,n)', [c, n])
    check('разбор номеров', [T('+992', '90 123 45 67'), T('+992', '+1 (202) 555-0123'), T('+7', '8 916 123-45-67'), T('+992', '0049 151 23456789'), T('+86', '138 0013 8000'), T('+992', '12345'), T('+39', '06 1234 5678')] == ['992901234567', '12025550123', '79161234567', '4915123456789', '8613800138000', '', '390612345678'])

    print('Специалисты: регистрация во всех четырёх категориях')
    P = {}
    SPEC = {'chef': ('Фирӯз Назаров', lambda p: (click(p, 'sfs', 'chef_national'), p.fill('[data-sf=rate]', '80'), p.fill('[data-sf=menu]', 'Плов, Курутоб'))),
            'clean': ('Мадина Саидова', lambda p: (click(p, 'sfs', 'clean_flat'), p.fill('[data-sfp=clean_flat]', '4.5'), click(p, 'sfs', 'clean_windows'), p.fill('[data-sfp=clean_windows]', '25'))),
            'guide': ('Рустам Каримов', lambda p: (click(p, 'sfs', 'guide_mountain'), p.fill('[data-sfp=guide_mountain]', '150'), click(p, 'sfl', 'ru'), click(p, 'sfl', 'en'))),
            'trans': ('Нигина Рахимова', lambda p: (click(p, 'sfs', 'trans_oral'), p.fill('[data-sfp=trans_oral]', '120'), click(p, 'sfs', 'trans_docs'), p.fill('[data-sfp=trans_docs]', '60'), click(p, 'sfl', 'ru'), click(p, 'sfl', 'en'), click(p, 'sfl', 'tg')))}
    for n, (c, (name, fill)) in enumerate(SPEC.items()):
        p = P[c] = page(br); click(p, 'join'); login(p, f'{c}special@gmail.com')
        check(f'{c}: шаг регистрации', p.locator('[data-a=role].on').inner_text() == 'Я специалист'); signup(p, name, f'90 123 45 0{n}')
        click(p, 'register'); check(f'{c}: без категории не пускает', p.locator('.err').count() == 1)
        click(p, 'sfc', c); click(p, 'register'); check(f'{c}: без услуг не пускает, имя не стёрлось', p.locator('.err').count() == 1 and p.input_value('#nm') == name)
        fill(p); p.fill('[data-sf=bio]', 'Работаю давно <b>и</b> аккуратно')
        if c == 'trans': shot(p, 'reg-trans')
        click(p, 'register'); toast(p, 'Добро пожаловать'); d = sql("select doc from public.osh_chefs where doc->>'name'=$1", [name])[0]['doc']
        check(f'{c}: профиль создан и НЕ проверен', d['ver'] is False and d['cat'] == c, d)
        p.set_input_files('#pa', PNG); toast(p, 'Фото добавлено')
        p.locator('[data-doc=id]').set_input_files(EXE); toast(p, 'Подходят фото'); check(f'{c}: подделка под PDF отклонена', sql('select count(*)::int n from public.osh_docs')[0]['n'] == n)
        p.locator('[data-doc=id]').set_input_files(PDF); toast(p, 'Файл загружен')
        if c == 'chef': p.locator('[data-dish="Плов"]').set_input_files(PNG)
        else: p.locator('[data-work]').set_input_files(PNG)
        p.wait_for_timeout(700); check(f'{c}: фото, документ и работы отмечены', p.locator('.ckl .on').count() == 3, p.locator('.ckl').inner_text()); check(f'{c}: профиль без горизонтальной прокрутки', not overflow(p))
        shot(p, f'prof-{c}')

    print('Прямая ссылка на анкету и низкая цена')
    j = page(br); j.goto(U + '?join=guide'); j.wait_for_selector('#gm'); j.evaluate("document.getElementById('splash')?.remove()")
    check('ссылка сразу открывает вход специалиста', 'Стать специалистом' in j.inner_text('h1') and not j.locator('[data-a=amode]').first.is_visible() and 'Гид' in j.inner_text('.wnt')); shot(j, 'join-link')
    j.fill('#gm', 'joinlink.guide@gmail.com'); click(j, 'sendcode'); click(j, 'verify'); check('пустой код: просим код из письма', 'из письма' in j.inner_text('.err'))
    j.fill('#cd', '12345678'); click(j, 'verify'); j.wait_for_timeout(900); check('после кода открыта анкета гида', j.locator('[data-a=role].on').inner_text() == 'Я специалист' and j.locator('.pkc.on').get_attribute('data-id') == 'guide')
    signup(j, 'Проверка Ссылки', '90 555 00 11'); click(j, 'sfs', 'guide_dushanbe'); click(j, 'sfl', 'ru'); lw = j.locator('.lowp[data-low=guide_dushanbe]'); check('без цены предупреждения нет', not lw.is_visible())
    j.fill('[data-sfp=guide_dushanbe]', '1'); check('цена 1 сомони: предупреждение, поле держит фокус', lw.is_visible() and j.evaluate('document.activeElement.dataset.sfp') == 'guide_dushanbe'); shot(j, 'low-price')
    j.fill('[data-sfp=guide_dushanbe]', '100'); check('цена 100: предупреждение исчезло', not lw.is_visible()); j.fill('[data-sfp=guide_dushanbe]', '1')
    click(j, 'register'); check('с ценой 1 сразу не сохраняет', 'Цена очень низкая' in j.inner_text('.err') and not sql("select 1 from public.osh_accounts where doc->>'name'='Проверка Ссылки'"))
    click(j, 'register'); toast(j, 'Добро пожаловать'); check('второе нажатие сохраняет, ссылка очищена', sql("select doc from public.osh_chefs where doc->>'name'='Проверка Ссылки'")[0]['doc']['prices'] == {'guide_dushanbe': 1} and 'join' not in j.url, j.url)
    j.goto(U + '?join'); j.wait_for_selector('.ckl'); check('готовый специалист по ссылке попадает в свой профиль', 'join' not in j.url)
    j.fill('[data-sfp=guide_dushanbe]', '120'); click(j, 'saveprof'); toast(j, 'Сохранено'); check('новая цена сохранена', sql("select doc from public.osh_chefs where doc->>'name'='Проверка Ссылки'")[0]['doc']['prices']['guide_dushanbe'] == 120)
    sql("delete from public.osh_chefs where doc->>'name'='Проверка Ссылки'"); sql("delete from public.osh_accounts where doc->>'name'='Проверка Ссылки'"); j.context.close()

    print('Клиент: до одобрения никого не видно')
    cl = page(br); click(cl, 'gocat', 'clean'); click(cl, 'svi', 'clean_windows'); shot(cl, 'svc-sheet', False); cl.locator('.sheet [data-a=login]').click(); check('на входе видна выбранная услуга', 'Мытьё окон' in cl.inner_text('.wnt')); shot(cl, 'login'); login(cl, 'alisher.client@gmail.com'); signup(cl, 'Алишер Рахимов', '918 11 22 33'); click(cl, 'register'); toast(cl, 'Добро пожаловать')
    check('после входа открылась выбранная категория', 'Уборка' in cl.inner_text('h1')); check('непроверенных нет', cl.locator('.spc').count() == 0); click(cl, 'svi', 'clean_flat'); check('услуга открывается и после входа', 'набираем' in cl.inner_text('.sheet')); check('WhatsApp с названием услуги', 'wa.me/' in cl.locator('.sheet .nb a').get_attribute('href') and '%D0%A3%D0%B1%D0%BE%D1%80%D0%BA%D0%B0' in cl.locator('.sheet .nb a').get_attribute('href'))
    shot(cl, 'wait-sheet', False); cl.locator('.sheet [data-a=wt]').click(); toast(cl, 'Мы сообщим вам'); w = sql('select doc from public.osh_wait')[0]['doc']; check('лист ожидания записан', (w['cat'], w['svc']) == ('clean', 'clean_flat'), w); check('видно, что вы в списке', cl.locator('.nbk').count() == 1); shot(cl, 'wait')

    print('Админ')
    ad = page(br); click(ad, 'login'); login(ad, 'boss.admin@gmail.com'); signup(ad, 'Мирзо', '900 00 00 01'); click(ad, 'register'); toast(ad, 'Добро пожаловать')
    sql("update public.osh_accounts set adm=true, doc=doc||'{\"adm\":true}' where doc->>'name'='Мирзо'"); ad.reload(); ad.wait_for_timeout(1500); ad.evaluate("document.getElementById('splash')?.remove()"); ad.set_viewport_size({'width': 1200, 'height': 900})
    ad.evaluate("location.hash='admin'"); ad.wait_for_timeout(500); check('ждут проверки четверо', '(4)' in ad.inner_text('#app')); shot(ad, 'adm-ov'); check('админ видит, кто ждёт', 'Алишер Рахимов' in ad.inner_text('#app') and 'Ждут специалиста (1)' in ad.inner_text('#app'))
    click(ad, 'atab', 'ch'); A(ad, 'adok').click(); check('без принятых документов предупреждает', ad.locator('[data-a=adok2]').count() == 1); click(ad, 'closex')
    A(ad, 'fopen').click(); ad.wait_for_selector('.sheet a[download]'); check('документ открывается у админа', True); click(ad, 'closex')
    for i in range(4): A(ad, 'dcok').click(); ad.wait_for_timeout(500)
    for i in range(4): A(ad, 'adok').click(); ad.wait_for_timeout(500)
    check('все одобрены', sql("select count(*)::int n from public.osh_chefs where (doc->>'ver')::boolean")[0]['n'] == 4); shot(ad, 'adm-ch'); check('ждущему отправлено один раз', sql('select doc from public.osh_wait')[0]['doc'].get('sent') == 1)

    print('Клиент: заказ в каждой категории')
    cl.wait_for_selector('.spc'); check('специалист появился без перезагрузки', cl.locator('.spc').count() == 1); shot(cl, 'cat-clean')
    click(cl, 'open'); shot(cl, 'spec-clean', False); check('HTML в описании не исполняется', cl.locator('.bio b').count() == 0); check('цены услуг', '4,5 TJS / м²' in cl.inner_text('.pls'))
    cl.locator('[data-a=book][data-svc=clean_flat]').click(); cl.fill('[data-b=qty]', '60'); check('поле площади держит фокус', cl.evaluate("document.activeElement.dataset.b") == 'qty'); check('итог 270', '270 TJS' in cl.inner_text('.sum'))
    check('без адреса кнопка выключена', A(cl, 'send').is_disabled()); click(cl, 'bst', 'rooms:1'); click(cl, 'bset', 'freq:week'); cl.fill('[data-a=bd]', (datetime.date.fromisoformat(today()) + datetime.timedelta(1)).isoformat()); cl.wait_for_timeout(150); cl.fill('[data-a=ba]', 'Рудаки 10'); cl.fill('[data-a=bn]', 'Есть кошка'); shot(cl, 'book-clean', False); check('форма без горизонтальной прокрутки', not overflow(cl))
    click(cl, 'send'); toast(cl, 'Заявка отправлена'); o = order(); check('уборка в базе', (o['work'], o['qty'], o['rooms'], o['freq'], o['svc'], o['st']) == (270, 60, 3, 'week', 'clean_flat', 0), o); clean = o['id']
    def go(cat):
        click(cl, 'tab', 'home'); click(cl, 'gocat', cat)
    go('guide'); click(cl, 'open'); click(cl, 'book'); click(cl, 'pp'); click(cl, 'hp'); click(cl, 'bset', 'lng:en'); cl.fill('[data-a=bd]', (datetime.date.fromisoformat(today()) + datetime.timedelta(1)).isoformat()); cl.wait_for_timeout(150); cl.fill('[data-a=ba]', 'Площадь Дусти'); shot(cl, 'book-guide', False); click(cl, 'send'); toast(cl, 'Заявка отправлена'); o = order(); check('гид в базе', (o['work'], o['hrs'], o['ppl'], o['lng'], o.get('addr')) == (750, 5, 3, 'en', None), o); cl.wait_for_timeout(300); check('клиент видит своё место встречи', 'Площадь Дусти' in cl.inner_text(f"#o-{o['id']}")); guide = o['id']
    go('trans'); click(cl, 'open'); cl.locator('[data-a=book][data-svc=trans_oral]').click(); cl.select_option('[data-b=lf]', 'en'); check('языки не совпадают', cl.input_value('[data-b=lf]') != cl.input_value('[data-b=lt]')); click(cl, 'bset', 'fmt:online'); check('онлайн: адреса нет', cl.locator('[data-a=ba]').count() == 0); shot(cl, 'book-trans', False); click(cl, 'send'); toast(cl, 'Заявка отправлена'); o = order(); check('переводчик в базе', (o['work'], o['lf'], o['fmt'], o.get('addr')) == (240, 'en', 'online', '') and o['lt'] in ('ru', 'tg'), o)
    go('trans'); click(cl, 'open'); cl.locator('[data-a=book][data-svc=trans_docs]').click(); cl.fill('[data-b=qty]', '7'); click(cl, 'send'); toast(cl, 'Заявка отправлена'); o = order(); check('письменный перевод: 420, без часов', (o['work'], o.get('nos'), o['fmt']) == (420, 1, 'file'), o); doc = o['id']
    cl.locator(f'[data-file="{doc}"]').set_input_files(PDF); toast(cl, 'Файл загружен'); check('документ прикреплён к заказу', sql('select count(*)::int n from public.osh_files')[0]['n'] == 1)
    go('chef'); check('повар в списке как все, ленты блюд нет', cl.locator('.spc').count() == 1 and cl.locator('.ph').count() == 0); shot(cl, 'cat-chef'); click(cl, 'open'); check('каждое загруженное фото блюда в профиле повара', cl.locator('.dwl button').count() == sql("select count(*)::int n from public.osh_dph where cid in (select id from public.osh_chefs where doc->>'cat'='chef') and doc->>'n' !~ '^w[0-9]+$'")[0]['n'] > 0); shot(cl, 'spec-chef', False); cl.locator('.dwl button').first.click(); check('фото открывается на весь экран', cl.locator('.zm img').count() == 1); cl.locator('.zm .x').click(); check('и закрывается', cl.locator('.zm').count() == 0); cl.locator('.dwl button').first.click(); cl.wait_for_timeout(300); shot(cl, 'dish-zoom', False); click(cl, 'dzo'); cl.fill('[data-a=ba]', 'Сино, 5'); click(cl, 'dp'); click(cl, 'g1'); shot(cl, 'book-chef', False); click(cl, 'send'); toast(cl, 'Заявка отправлена'); o = order(); check('повар в базе', (o['work'], o['groc'], o['days'], o['ppl'], o['dishes']) == (480, 360, 2, 4, o['dishes']) and len(o['dishes']) == 1, o); chef = o['id']
    check('пять заказов у клиента', cl.locator('.ol .oc').count() == 5); shot(cl, 'orders-client'); check('заказы без горизонтальной прокрутки', not overflow(cl))

    print('Второй клиент на то же время')
    c2 = page(br); click(c2, 'login'); login(c2, 'second.client@gmail.com'); signup(c2, 'Зарина', '918 11 22 44'); click(c2, 'register'); toast(c2, 'Добро пожаловать'); click(c2, 'gocat', 'clean'); click(c2, 'open'); click(c2, 'book'); od = sql('select doc from public.osh_orders where id=$1', [clean])[0]['doc']
    c2.fill('[data-a=bd]', od['date']); c2.wait_for_timeout(200); hrs = int(od['time'].split(':')[0]); c2.select_option('[data-a=bt]', f"{hrs}:00"); check('занятое время помечено в форме', 'занято' in c2.inner_text('.sheet .err')); click(c2, 'closex'); click(c2, 'tab', 'orders'); check('чужие заказы не видны', c2.locator('.ol .oc').count() == 0)

    print('Обработка заказов')
    s = P['clean']; click(s, 'tab', 'inbox'); s.wait_for_selector('[data-a=acc]'); check('адрес скрыт до принятия, его нет и в данных', 'Рудаки 10' not in s.inner_text('#app') and 'Рудаки 10' not in s.evaluate('JSON.stringify(D)')); shot(s, 'inbox-clean'); click(s, 'acc'); s.wait_for_selector('text=Рудаки 10'); check('адрес открыт после принятия', True)
    cl.wait_for_selector(f'[data-a=dep][data-id="{clean}"]'); click(cl, 'dep', clean); s.wait_for_selector('text=Отметить выполненным можно в день заказа'); check('раньше дня заказа завершить нельзя', s.locator('[data-a=done]').count() == 0); day(clean); od['date'] = today(); s.wait_for_selector('[data-a=done]'); click(s, 'chat'); s.fill('#mt', 'Салом! Буду в 9'); click(s, 'msend'); s.wait_for_timeout(400); click(s, 'closex')
    cl.wait_for_timeout(700); click(cl, 'chat', clean); check('сообщение дошло', 'Салом! Буду в 9' in cl.inner_text('#msgs')); shot(cl, 'chat', False); click(cl, 'closex')
    click(s, 'done'); cl.wait_for_selector(f'[data-a=rvo][data-id="{clean}"]'); click(cl, 'rvo', clean); cl.fill('#rvt', 'Очень чисто'); click(cl, 'rvsend'); cl.wait_for_timeout(700)
    check('кнопка следующей уборки через неделю', 'Следующая уборка' in cl.inner_text(f'#o-{clean}')); click(cl, 'rep', clean); nd = (datetime.date.fromisoformat(od['date']) + datetime.timedelta(7)).isoformat(); check('дата +7 дней и параметры сохранены', cl.input_value('[data-a=bd]') == nd and cl.input_value('[data-b=qty]') == '60'); click(cl, 'closex')
    click(c2, 'tab', 'home'); click(c2, 'gocat', 'clean'); c2.wait_for_timeout(700); check('рейтинг виден другому клиенту', '5 (1)' in c2.inner_text('.spc') and c2.locator('.spc .rtg svg').count() == 1); click(c2, 'open'); check('отзыв виден без фамилии', 'Очень чисто' in c2.inner_text('.sheet') and 'Рахимов' not in c2.inner_text('.sheet')); click(c2, 'closex')
    t = P['trans']; click(t, 'tab', 'inbox'); t.wait_for_selector('[data-a=fopen]'); click(t, 'fopen'); t.wait_for_selector('.sheet a[download]'); check('переводчик открывает документ клиента', True); click(t, 'closex')
    gd = P['guide']; click(gd, 'tab', 'inbox'); click(gd, 'dec'); cl.wait_for_timeout(800); check('отказ гида виден клиенту', 'Специалист отклонил' in cl.inner_text(f'#o-{guide}')); click(cl, 'cx', chef); cl.wait_for_timeout(500); check('клиент отменил повара', sql("select (doc->>'st')::int s from public.osh_orders where id=$1", [chef])[0]['s'] == 8)

    print('Админ: категории, комиссия, отзывы')
    click(ad, 'atab', 'ct'); shot(ad, 'adm-ct'); click(ad, 'cted', 'clean'); ad.fill('#c_fee', '20'); click(ad, 'ctsave'); toast(ad, 'Сохранено'); check('комиссия уборки 20%', sql("select doc->>'fee' f from public.osh_cats where id='clean'")[0]['f'] == '20')
    click(ad, 'svnew', 'clean'); ad.fill('#s_ru', 'Мойка ковров'); ad.fill('#s_tg', 'Шустани қолин'); ad.fill('#s_en', 'Carpet cleaning'); ad.select_option('#s_unit', 'm2'); click(ad, 'svsave'); ad.wait_for_timeout(500); check('услуга добавлена', 'Мойка ковров' in ad.inner_text('#app'))
    sid = sql("select id from public.osh_svcs where doc->>'ru'='Мойка ковров'")[0]['id']; click(s, 'tab', 'me'); s.wait_for_timeout(500); check('новая услуга у специалиста', s.locator(f'[data-a=sfs][data-id="{sid}"]').count() == 1)
    click(s, 'sfs', sid); s.fill(f'[data-sfp="{sid}"]', '12'); click(s, 'saveprof'); toast(s, 'Сохранено'); d = sql("select doc from public.osh_chefs where doc->>'cat'='clean'")[0]['doc']; check('цена сохранена, проверка не слетела', d['prices'][sid] == 12 and d['ver'] is True, d)
    click(ad, 'sved', sid); click(ad, 'svdel', sid); click(ad, 'catok'); ad.wait_for_timeout(600); check('услуга удалена', not sql('select 1 from public.osh_svcs where id=$1', [sid]))
    click(ad, 'cton', 'guide'); click(c2, 'tab', 'home'); c2.wait_for_timeout(900); check('выключенная категория исчезла у клиента', c2.locator('.ct').count() == 3); click(ad, 'cton', 'guide'); c2.wait_for_timeout(900); check('включённая вернулась', c2.locator('.ct').count() == 4)
    click(ad, 'ctnew'); ad.fill('#c_ru', 'Няня'); ad.fill('#c_img', ''); click(ad, 'ctsave'); ad.wait_for_timeout(600); nid = sql("select id from public.osh_cats where doc->>'ru'='Няня'")[0]['id']; c2.wait_for_timeout(700); check('пятая категория на главной', c2.locator('.ct').count() == 5); shot(c2, 'home-5'); click(ad, 'cted', nid); click(ad, 'ctdel', nid); click(ad, 'catok'); ad.wait_for_timeout(500); check('пустая категория удалена', not sql('select 1 from public.osh_cats where id=$1', [nid]))
    click(ad, 'atab', 'or'); shot(ad, 'adm-or'); click(ad, 'atab', 'rv'); click(ad, 'arvh'); c2.wait_for_timeout(900); click(c2, 'gocat', 'clean'); check('скрытый отзыв не влияет на рейтинг', 'Новый' in c2.inner_text('.spc')); click(ad, 'atab', 'us'); click(ad, 'atab', 'ph'); click(ad, 'atab', 'pay'); ad.wait_for_timeout(500); shot(ad, 'adm-pay'); click(ad, 'atab', 'ov'); shot(ad, 'adm-ov2')

    print('Онлайн-оплата: тестовый режим')
    click(ad, 'atab', 'pay'); ad.wait_for_timeout(400); click(ad, 'apm', 'test'); click(ad, 'apmok', 'test'); ad.wait_for_timeout(600)
    sql("update public.osh_settings set value = value || '{\"providers\":{\"alif\":true,\"korti_milli\":true,\"dc\":false}}'::jsonb where key='payments'")
    c2.reload(); c2.wait_for_timeout(1800); c2.evaluate("document.getElementById('splash')?.remove()"); click(c2, 'gocat', 'clean'); click(c2, 'open'); click(c2, 'book'); c2.wait_for_timeout(500); check('обычный клиент тестовую оплату не видит', 'Отправить заявку' in A(c2, 'send').inner_text()); c2.fill('[data-a=ba]', 'Айни 9'); click(c2, 'send'); toast(c2, 'Заявка отправлена'); check('и его заказ не «ждёт оплаты»', order()['st'] == 0)
    py = page(br); click(py, 'login'); login(py, 'boss.admin@gmail.com'); click(py, 'gocat', 'clean')
    click(py, 'open'); click(py, 'book'); py.wait_for_timeout(500); py.fill('[data-a=ba]', 'Айни 3'); check('кнопка «Перейти к оплате»', 'Перейти к оплате' in A(py, 'send').inner_text()); click(py, 'send'); py.wait_for_selector('.pm'); o = order(); check('ждёт оплаты, комиссия 20%', (o['st'], o['fee']) == (10, 20), o); shot(py, 'pay', False)
    click(ad, 'app', 'dc'); toast(ad, 'нужен договор'); check('Душанбе Сити нельзя включить без договора', True); check('специалист не видит неоплаченный заказ', not sql("select 1 from public.osh_msgs where oid=$1", [o['id']]) and s.locator(f"#o-{o['id']}").count() == 0)
    click(py, 'pgo', 'alif'); py.wait_for_timeout(2500); py.evaluate("document.getElementById('splash')?.remove()"); check('возврат от банка сам по себе не даёт «оплачено»', order()['st'] == 10 and not order().get('paid')); ref = sql('select merchant_ref r, amount a from public.osh_payments order by created_at desc limit 1')[0]
    sql("select public.osh_pay_apply($1,'ok','T1',$2::numeric,'TJS','bank','{}')", [ref['r'], ref['a']]); py.wait_for_selector('.pk.ok', timeout=9000); check('после подтверждения банком: оплачено', order()['paid'] == 1 and order()['st'] == 0); s.wait_for_timeout(700); shot(py, 'paid', False)
    click(py, 'pbk'); py.context.close(); click(ad, 'apm', 'off'); click(ad, 'apmok', 'off')

    print('Аккаунты')
    pid = sql("select id from public.osh_chefs where doc->>'cat'='guide'")[0]['id']; click(gd, 'tab', 'me'); click(gd, 'delacc'); click(gd, 'delok'); toast(gd, 'Аккаунт удалён'); check('гид удалён вместе с документами', not sql('select 1 from public.osh_docs where cid=$1', [pid]) and not sql("select 1 from storage.objects where name like $1", [pid + '/%']))
    click(cl, 'tab', 'me'); click(cl, 'logout'); cl.wait_for_selector('.ct'); check('после выхода главная для гостя', cl.locator('nav button').count() == 3); click(cl, 'login'); login(cl, 'alisher.client@gmail.com'); check('повторный вход без регистрации', 'Алишер' in cl.inner_text('.hi'))

    print('Языки, размеры экрана, тёмная тема')
    for lg in ('en', 'tg'):
        for q, steps in ((c2, [('tab', 'home'), ('gocat', 'clean'), ('open', None), ('book', None), ('closex', None), ('tab', 'orders'), ('tab', 'me')]), (P['trans'], [('tab', 'inbox'), ('tab', 'cal'), ('tab', 'me')]), (ad, [('atab', x) for x in ('ov', 'ct', 'ch', 'us', 'or', 'rv', 'pay')])):
            click(q, 'lang', lg)
            for a, i in steps:
                click(q, a, i); q.wait_for_timeout(250)
                left = q.evaluate("""l=>{const R=l==='en'?/[А-Яа-яЁёӣқғӯҳҷ]{2,}/:null,K=new Set(Object.keys(GM)),o=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const e=n.parentElement;if(!e||/SCRIPT|STYLE|TEXTAREA/.test(e.nodeName)||e.closest('[data-nt],.toast,#splash'))continue;const v=n.nodeValue.trim();if(l==='en'&&R.test(v))o.push(v)}return o}""", lg)
                for x in left: errs.append(f'нет перевода [{a}:{i}]: {x[:120]}')
        if lg == 'tg': click(c2, 'tab', 'home'); shot(c2, 'home-tg')
        for q in (c2, P['trans'], ad): click(q, 'lang', 'ru')
    for w, h in ((320, 640), (360, 740), (390, 844), (768, 1024), (1024, 768), (1440, 900)):
        c2.set_viewport_size({'width': w, 'height': h}); r = []
        for a, i in (('tab', 'home'), ('gocat', 'clean'), ('open', None), ('book', None), ('closex', None), ('tab', 'home'), ('gocat', 'chef'), ('tab', 'orders'), ('tab', 'me')):
            click(c2, a, i); c2.wait_for_timeout(120)
            if overflow(c2): r.append(f'{a}:{i}')
            if w in (320, 1440) and (a, i) in (('gocat', 'clean'), ('book', None), ('tab', 'orders')): shot(c2, f'w{w}-{i or a}', a != 'book')
        check(f'{w}px без горизонтальной прокрутки', not r, r)
    c2.set_viewport_size({'width': 390, 'height': 844}); click(c2, 'tab', 'me'); click(c2, 'theme'); click(c2, 'tab', 'home'); shot(c2, 'home-dark'); click(c2, 'gocat', 'clean'); shot(c2, 'cat-dark'); click(c2, 'open'); click(c2, 'book'); shot(c2, 'book-dark', False)
    e = sorted(set(errs)); check('в консоли и переводах ошибок нет', not e, '\n        ' + '\n        '.join(e))
    br.close()
srv.kill(); print(f'\n{ok} ok, {bad} failed'); sys.exit(1 if bad else 0)
