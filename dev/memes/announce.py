#!/usr/bin/env python3
"""Announcement carousel for @oshpaztj, 22.12.2026: four services + we are looking for specialists. 1080x1350, out/oshpaz-news-N.jpg"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reels'))
from lib import CSS, C, medallion_svg, ikat_band, BADGE  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, 'out'); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
js = open(os.path.join(D, '../src/js/05-catalog.js'), encoding='utf8').read()
ICO = dict(re.findall(r"^ (chef|clean|guide|trans):'(.*?)'", js, re.M))
def icon(k, s, c): return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">{ICO[k]}</svg>'
BG = f"background:radial-gradient(circle at 50% 35%,{C['b']},{C['bd']} 78%)"
def doc(b, bg=BG): return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}html,body,#v{{width:{W}px;height:{H}px}}</style></head><body><div id="v" style="{bg}">{b}</div></body></html>'
MARK = f"""<div class="a" style="left:64px;top:56px;display:flex;align-items:center;gap:18px"><div style="width:72px;height:72px;border-radius:50%;overflow:hidden;background:{C['cr']};box-shadow:0 0 0 3px {C['g']}"><img src="{BADGE}" style="width:100%;height:100%;object-fit:cover"></div><span class="m8 cream" style="font-size:34px">oshpaz.tj</span></div>"""
BAND = f'<div class="ikat">{ikat_band(W, 30)}</div>'
def tile(k, ru, tg): return f"""<div style="background:{C['cr']};border-radius:226px 226px 40px 40px;height:372px;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:34px"><div style="width:150px;height:150px;border-radius:50%;background:{C['g']};display:grid;place-items:center;margin-bottom:24px">{icon(k, 96, C['ink'])}</div><div class="m9" style="font-size:46px;color:{C['b']}">{ru}</div><div class="m6" style="font-size:29px;color:#7d5a55;margin-top:6px">{tg}</div></div>"""
S1 = MARK + f"""<div class="a" style="left:64px;top:186px;right:64px"><div class="m9 cream" style="font-size:92px">Теперь<br>не только <span class="gold">ошпаз</span></div></div>
<div class="a" style="left:64px;right:64px;top:438px;display:grid;grid-template-columns:1fr 1fr;gap:28px">{tile('chef', 'Повар', 'Ошпаз')}{tile('clean', 'Уборка', 'Тозакунӣ')}{tile('guide', 'Гид', 'Роҳбалад')}{tile('trans', 'Переводчик', 'Тарҷумон')}</div>
<div class="a c m8 gold" style="top:1240px;font-size:36px">Ищем специалистов. Листайте →</div>""" + BAND
S2 = f"""<div style="height:100%;display:flex;flex-direction:column"><div style="padding:44px 56px 34px"><div style="display:flex;align-items:center;gap:18px"><div style="width:68px;height:68px;border-radius:50%;overflow:hidden;background:{C['cr']};box-shadow:0 0 0 2px {C['g']}"><img src="{BADGE}" style="width:100%;height:100%;object-fit:cover"></div><div><div class="m8" style="font-size:30px;color:{C['ink']}">Oshpaz.tj</div><div class="m5" style="font-size:26px;color:#7a6a6a">@oshpaztj</div></div></div>
<div class="m6" style="font-size:52px;line-height:1.22;color:#111;margin-top:26px">Когда узнал, что oshpaz.tj теперь ищет ещё и&nbsp;уборщиков, гидов и&nbsp;переводчиков</div></div><div style="flex:1;position:relative;overflow:hidden"><img src="file://{D}/src/5-monkey.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 20%"></div></div>"""
def step(n, t, d): return f"""<div style="display:flex;gap:32px;align-items:flex-start"><div class="m9" style="flex:none;width:92px;height:92px;border-radius:50%;background:{C['g']};color:{C['ink']};display:grid;place-items:center;font-size:46px">{n}</div><div><div class="m8 cream" style="font-size:46px">{t}</div><div class="m5 cream" style="font-size:33px;opacity:.86;margin-top:10px">{d}</div></div></div>"""
S3 = MARK + f"""<div class="a m9 cream" style="left:64px;right:64px;top:186px;font-size:80px">Умеете работать?<br><span class="gold">Станьте специалистом</span></div>
<div class="a" style="left:64px;right:64px;top:480px;display:grid;gap:72px">{step(1, 'Создайте профиль', 'Услуги, фото работ, свой график и своя цена')}{step(2, 'Отправьте документ', 'Его увидит только администратор')}{step(3, 'Пройдите проверку', 'После неё вас увидят клиенты')}</div>
<div class="a m6 cream" style="left:64px;right:64px;top:1062px;font-size:34px;padding:34px 40px;border-radius:40px;border:2px solid {C['g']}">Нужны повара, уборщики, гиды и&nbsp;переводчики в&nbsp;Душанбе и&nbsp;других городах Таджикистана</div>""" + BAND
def cta(w, t, d): return f"""<div style="background:{C['cr']};border-radius:48px;padding:40px 44px"><div class="m6" style="font-size:34px;color:#7d5a55">{t}</div><div class="m9" style="font-size:78px;color:{C['b']};margin-top:8px">«{w}»</div><div class="m5" style="font-size:33px;color:{C['ink']};margin-top:12px">{d}</div></div>"""
S4 = f"""<div class="a" style="left:{W/2-430}px;top:-60px">{medallion_svg(860, .8, C['g'], .22)}</div>""" + MARK + f"""<div class="a m9 cream" style="left:64px;right:64px;top:186px;font-size:88px">Напишите нам<br><span class="gold">в Direct</span></div>
<div class="a" style="left:64px;right:64px;top:440px;display:grid;gap:30px">{cta('МАСТЕР', 'Вы специалист?', 'Поможем создать профиль и ответим на вопросы')}{cta('ХОЧУ', 'Нужна услуга?', 'Сообщим первыми, когда появятся проверенные специалисты')}</div>
<div class="a c" style="top:1130px"><span class="m8" style="display:inline-block;padding:24px 48px;border-radius:99px;background:{C['g']};color:{C['ink']};font-size:42px">oshpaz.pages.dev</span></div>
<div class="a c m5 cream" style="top:1250px;font-size:30px;opacity:.86">Ба Direct нависед: «МАСТЕР» ё «ХОЧУ»</div>""" + BAND
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={'width': W, 'height': H})
        for i, h in enumerate([doc(S1), doc(S2, 'background:#fff'), doc(S3), doc(S4)], 1):
            f = os.path.join(OUT, f'{i}.html'); open(f, 'w').write(h); g.goto('file://' + f); g.wait_for_timeout(400)
            g.screenshot(path=os.path.join(OUT, f'oshpaz-news-{i}.jpg'), type='jpeg', quality=92); os.remove(f)
        b.close()
