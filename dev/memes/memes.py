#!/usr/bin/env python3
"""Meme carousel for @oshpaztj from the owner's images: 1080x1350 slides, tweet-style caption band + photo."""
import os, sys
from PIL import Image
sys.path.insert(0, '/home/claude/oshpaz/dev/reels')
from lib import CSS, C, medallion_svg, ikat_band, BADGE  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

D = os.path.dirname(os.path.abspath(__file__))  # src/: картинки владельца (в репозиторий не кладём)
OUT = os.path.join(D, 'out'); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350

# hamster: crop the app icon in the bottom-right corner
im = Image.open(os.path.join(D, 'src/4-hamster.jpg'))
im.crop((0, 0, im.width - 40, im.height - 90)).save(os.path.join(D, 'src/4-hamster-c.jpg'), quality=95)

SLIDES = [
    ('6-fire.jpg', 'Я: «Да что там сложного, сам приготовлю плов на&nbsp;15&nbsp;гостей»', '50% 40%'),
    ('2-dog.jpg', 'Мама: «Присмотри за казаном, я&nbsp;на&nbsp;5&nbsp;минут»', '50% 35%'),
    ('4-hamster-c.jpg', 'Ошпаз «по знакомству» от брата соседа двоюродной тёти', '60% 50%'),
    ('3-kitten.jpg', 'Я после одного видео про зирвак: «Всё, я&nbsp;ошпаз»', '50% 50%'),
    ('1-noodles.jpg', 'Заказал «плов на всю семью» в&nbsp;доставке. Привезли:', '50% 35%'),
    ('5-monkey.jpg', 'Гости после плова от&nbsp;ошпаза:', '50% 30%'),
]

HEAD = f"""<div style="display:flex;align-items:center;gap:18px">
<div style="width:68px;height:68px;border-radius:50%;overflow:hidden;background:{C['cr']};box-shadow:0 0 0 2px {C['g']}"><img src="{BADGE}" style="width:100%;height:100%;object-fit:cover"></div>
<div><div class="m8" style="font-size:30px;color:{C['ink']}">Oshpaz.tj</div><div class="m5" style="font-size:26px;color:#7a6a6a">@oshpaztj</div></div></div>"""


def meme(img, text, pos):
    src = 'file://' + os.path.join(D, 'src', img)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
html,body,#v{{width:{W}px;height:{H}px}}</style></head><body>
<div id="v" style="background:#fff;display:flex;flex-direction:column">
 <div style="padding:44px 56px 34px">{HEAD}
  <div class="m6" style="font-size:52px;line-height:1.22;color:#111;margin-top:26px">{text}</div></div>
 <div style="flex:1;position:relative;overflow:hidden;margin:0 0 0 0">
  <img src="{src}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{pos}"></div>
</div></body></html>"""


CTA = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
html,body,#v{{width:{W}px;height:{H}px}}</style></head><body>
<div id="v" style="background:radial-gradient(circle at 50% 40%,{C['b']},{C['bd']} 75%)">
<div class="a" style="left:{W/2-420}px;top:170px">{medallion_svg(840, .8, C['g'], .3)}</div>
<div class="a" style="left:{W/2-110}px;top:200px;width:220px;height:220px;border-radius:50%;overflow:hidden;background:{C['cr']};box-shadow:0 0 0 6px {C['g']}"><img src="{BADGE}" style="width:100%;height:100%;object-fit:cover"></div>
<div class="a c sr cream" style="top:500px;font-size:104px;line-height:1.02">Праздник —<br><span class="gold">без пожара</span></div>
<div class="a c m6 cream" style="top:760px;font-size:44px;padding:0 110px;line-height:1.3">Проверенный ошпаз приготовит у&nbsp;вас дома, а вы будете с гостями</div>
<div class="a c si gold" style="top:930px;font-size:52px">Ошпази боэътимод ба хонаи шумо</div>
<div class="a c" style="top:1060px"><span class="chip m8" style="font-size:40px;color:{C['ink']};background:{C['g']};border-color:{C['g']}">Подпишитесь — скоро запуск</span></div>
<div class="ikat">{ikat_band(W, 30)}</div></div></body></html>"""

if __name__ == '__main__':
    pages = [meme(*s) for s in SLIDES] + [CTA]
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={'width': W, 'height': H})
        for i, html in enumerate(pages, 1):
            hp = os.path.join(OUT, f'{i}.html')
            open(hp, 'w').write(html)
            pg.goto('file://' + hp)
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(OUT, f'oshpaz-mem-{i}.jpg'), type='jpeg', quality=90)
            os.remove(hp)
        br.close()
    print('ok', len(pages))
