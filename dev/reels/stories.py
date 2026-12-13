#!/usr/bin/env python3
"""Stories (1080x1920) and Highlight covers for @oshpaztj -> build/stories/*.jpg
Stickers (poll, quiz, question, link) are added in the Instagram app on the dashed areas."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from lib import CSS, C, W, H, medallion_svg, ikat_band, BADGE, KURUTOB  # noqa: E402
from build import icon  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = os.path.join(D, 'build', 'stories')
os.makedirs(OUT, exist_ok=True)


def slot(top, h, label, dark=True):
    """Empty area for an Instagram sticker; what goes there is listed in the publishing guide (label kept for reference)."""
    return ''


def shell(body, bg, dark=True):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="v" style="background:{bg}">{body}
<div class="a c cap" style="top:150px;color:{C['g']}">oshpaz.tj</div>
<div class="ikat">{ikat_band(W, 30)}</div></div></body></html>"""


S = {}
BD = f"radial-gradient(circle at 50% 35%,{C['b']},{C['bd']} 75%)"

S['s1-hello'] = shell(f"""
<div class="a" style="left:{W/2-440}px;top:260px">{medallion_svg(880, .8, C['g'], .3)}</div>
<div class="a" style="left:{W/2-150}px;top:390px;width:300px;height:300px;border-radius:50%;overflow:hidden;background:{C['cr']};box-shadow:0 0 0 6px {C['g']}"><img src="{BADGE}" style="width:100%;height:100%;object-fit:cover"></div>
<div class="a c sr cream" style="top:800px;font-size:110px">Салом!<br>Мы — <span class="gold">Oshpaz</span></div>
<div class="a c m6 cream" style="top:1090px;font-size:46px;padding:0 110px;line-height:1.35">Сервис, где можно найти ошпаза и заказать его к себе домой — на семейный ужин, оши нахор или приём гостей</div>
<div class="a c si gold" style="top:1420px;font-size:56px">Ошпази боэътимод ба хонаи шумо</div>
""", BD)

S['s2-poll'] = shell(f"""
<div class="a c cap gold" style="top:330px">опрос</div>
<div class="a c sr cream" style="top:420px;font-size:112px;padding:0 70px">Кто у вас<br>готовит плов<br>на праздник?</div>
<div class="a c si cream" style="top:860px;font-size:56px;opacity:.8">Дар ҷашн оши палавро кӣ мепазад?</div>
{slot(1020, 360, 'сюда — стикер «Опрос»: Мама · Папа · Ошпаз · Я сам(а)')}
""", BD)

S['s3-quiz'] = shell(f"""
<div class="a" style="left:{W/2-440}px;top:300px">{medallion_svg(880, .8, C['g'], .35)}</div>
<div class="a c cap" style="top:330px;color:{C['g2']}">викторина</div>
<div class="a c sr bord" style="top:420px;font-size:104px;padding:0 70px">Сколько продуктов<br>«зашифровано»<br>в слове «палов ош»?</div>
<div class="a c m6 ink" style="top:850px;font-size:40px;opacity:.7;padding:0 120px">По одной из легенд — ответ в нашем новом Reels</div>
{slot(1000, 400, 'сюда — стикер «Викторина»: 5 · 7 (верный) · 9', dark=False)}
""", C['cr'], dark=False)

S['s4-chefs'] = shell(f"""
<div class="a c m9 gold" style="top:360px;font-size:150px">ОШПАЗ</div>
<div class="a c m9 cream" style="top:530px;font-size:92px">ҲАСТЕД?</div>
<div class="a c m6 cream" style="top:670px;font-size:42px;opacity:.75">Вы ошпаз или домашний повар?</div>
<div class="a" style="left:120px;top:800px;width:840px;display:flex;flex-direction:column;gap:34px">
 <div style="display:flex;gap:30px;align-items:center">{icon('bell', 80)}<div class="m6 cream" style="font-size:42px">Заявки — уведомлением на телефон</div></div>
 <div style="display:flex;gap:30px;align-items:center">{icon('price', 80)}<div class="m6 cream" style="font-size:42px">Цену и свободные дни ставите сами</div></div>
 <div style="display:flex;gap:30px;align-items:center">{icon('lock', 80)}<div class="m6 cream" style="font-size:42px">Ваш номер клиентам не виден</div></div>
</div>
<div class="a c m6 cream" style="top:1250px;font-size:44px">Напишите нам в Direct слово</div>
<div class="a c" style="top:1340px"><span class="chip m9" style="font-size:96px;color:{C['ink']};background:{C['g']};border-color:{C['g']};padding:24px 60px">ОШПАЗ</span></div>
""", BD)

S['s5-ask'] = shell(f"""
<div class="a" style="left:0;top:0;width:{W}px;height:1000px;overflow:hidden"><img src="{KURUTOB}" style="width:100%;height:100%;object-fit:cover;object-position:50% 40%">
<div class="full" style="position:absolute;top:0;height:1000px;background:linear-gradient(180deg,rgba(20,4,8,.45),rgba(20,4,8,0) 30%,rgba(75,15,28,0) 60%,{C['bd']} 100%)"></div></div>
<div class="a c sr cream" style="top:900px;font-size:96px;padding:0 60px">Какое блюдо вы бы<br>заказали <span class="gold">первым?</span></div>
{slot(1180, 330, 'сюда — стикер «Вопросы»')}
""", C['bd'])

S['s6-link'] = shell(f"""
<div class="a" style="left:{W/2-440}px;top:300px">{medallion_svg(880, .8, C['g'], .3)}</div>
<div class="a c cap gold" style="top:420px">приложение и сайт</div>
<div class="a c sr cream" style="top:520px;font-size:120px">Всё — в одном<br><span class="gold">месте</span></div>
<div class="a" style="left:160px;top:850px;width:760px;display:flex;flex-direction:column;gap:30px">
 <div style="display:flex;gap:28px;align-items:center">{icon('check', 70)}<div class="m6 cream" style="font-size:42px">Повара с анкетой и фото блюд</div></div>
 <div style="display:flex;gap:28px;align-items:center">{icon('chat', 70)}<div class="m6 cream" style="font-size:42px">Чат с поваром по каждому заказу</div></div>
 <div style="display:flex;gap:28px;align-items:center">{icon('globe', 70)}<div class="m6 cream" style="font-size:42px">Тоҷикӣ · Русский · English</div></div>
</div>
{slot(1250, 200, 'сюда — стикер «Ссылка»: oshpaz.pages.dev/?src=ig_story')}
""", BD)

# Highlight covers: Instagram shows the centre circle, so the icon sits in the middle third
HL = [('hl-order', 'check', 'Заказ'), ('hl-chefs', 'chat', 'Повара'), ('hl-join', 'bell', 'Стать поваром'),
      ('hl-pay', 'lock', 'Оплата'), ('hl-faq', 'globe', 'Вопросы')]
for name, ic, _ in HL:
    S[name] = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="v" style="background:{C['b']}"><div class="a" style="left:{W/2-300}px;top:{H/2-300}px">{medallion_svg(600, 1.0, C['g'], .45)}</div>
<div class="a" style="left:{W/2-150}px;top:{H/2-150}px">{icon(ic, 300, C['cr'])}</div></div></body></html>"""

if __name__ == '__main__':
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={'width': W, 'height': H})
        for name, html in S.items():
            hp = os.path.join(OUT, name + '.html')
            open(hp, 'w').write(html)
            pg.goto('file://' + hp)
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(OUT, name + '.jpg'), type='jpeg', quality=93)
            os.remove(hp)
        br.close()
    print('stories:', len(S))
