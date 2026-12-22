"""Textures drawn as HTML: the staff badge and the ikat ribbon."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'reels'))
from lib import CSS, C, ikat_band, BADGE  # noqa
from playwright.sync_api import sync_playwright
def shot(pg, html, w, h, out):
    f = os.path.join(D, 'build', 't.html'); open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{CSS}html,body,#v{{width:{w}px;height:{h}px}}</style><div id="v">{html}</div>'); pg.set_viewport_size({'width': w, 'height': h}); pg.goto('file://' + f); pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(D, 'build', out))
INK = '#2b2320'
badge = f"""<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:0;right:0;top:150px;display:flex;align-items:center;justify-content:center;gap:28px"><img src="{BADGE}" style="width:176px;height:176px;border-radius:50%;object-fit:cover"><span class="m8" style="font-size:78px;color:{INK}">oshpaz.tj</span></div>
<div style="position:absolute;left:250px;top:390px;width:500px;height:540px;border-radius:44px;background:#f0eeea;overflow:hidden"><svg viewBox="0 0 500 540" width="500" height="540"><g fill="#d5d1ca"><circle cx="250" cy="215" r="112"/><path d="M28 560c0-150 96-212 222-212s222 62 222 212z"/></g></svg></div>
<div class="m9" style="position:absolute;left:0;right:0;top:986px;text-align:center;font-size:122px;color:{INK};letter-spacing:-.03em">Ин шумоед?</div>
<div class="m6" style="position:absolute;left:60px;right:60px;top:1156px;text-align:center;font-size:50px;color:#6d655f;line-height:1.42">Ошпаз · Тозакунӣ<br>Роҳбалад · Тарҷумон</div>"""
ribbon = '<div style="position:absolute;inset:0;background:#fff"></div>' + ''.join(f'<img src="{BADGE}" style="position:absolute;left:{i*225+66}px;top:14px;width:92px;height:92px;border-radius:50%;object-fit:cover;transform:rotate(90deg)">' for i in range(8))
logo = f'<div style="position:absolute;inset:0;background:#fff"></div><img src="{BADGE}" style="position:absolute;left:60px;top:50px;width:400px;height:400px;border-radius:50%;object-fit:cover">'
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page()
        shot(g, badge, 1000, 1420, 'tex_badge.png'); shot(g, ribbon, 1800, 120, 'tex_ribbon.png'); shot(g, logo, 520, 500, 'tex_logo.png'); b.close()
