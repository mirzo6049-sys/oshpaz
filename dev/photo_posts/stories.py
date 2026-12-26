#!/usr/bin/env python3
"""Instagram stories 1080x1920 (26.12): 1) we need cooks (owner's cat photo), 2) sign-up works only by e-mail (real screen of /join/chef).
Needs dev/qa (npm i) for the live screen. -> out/story-1-cook.jpg, out/story-2-gmail.jpg"""
import os, sys, subprocess, atexit
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D, 'build'); sys.path.insert(0, os.path.join(D, '..', 'reels'))
from lib import CSS, BADGE  # noqa
from playwright.sync_api import sync_playwright
W, H = 1080, 1920
# 1: the cat fills the width, the floor fades to black under the text
a = cv2.resize(cv2.imread(f'{B}/cat.jpg'), (W, 1620), interpolation=cv2.INTER_LANCZOS4); a = cv2.addWeighted(a, 1.25, cv2.GaussianBlur(a, (0, 0), 2.2), -.25, 0)
c = np.zeros((H, W, 3), np.uint8); c[:1620] = a; cv2.imwrite(f'{B}/s1.png', c)
# 2: kitchen out of focus
c = cv2.imread(f'{B}/chef.jpg'); cv2.imwrite(f'{B}/s2.png', np.clip(cv2.GaussianBlur(c, (0, 0), 16) * .5, 0, 255).astype(np.uint8))
CS = CSS + '''.f{position:absolute;left:0;top:0;width:100%;height:100%}.w,.s{position:absolute;left:0;right:0;text-align:center;color:#fff}.w{line-height:1;letter-spacing:-.045em;white-space:nowrap}
.p{display:inline-block;background:#fff;color:#13211b;border-radius:60px;padding:26px 48px;font-size:44px}'''
LOGO = lambda y: f'<div class="s" style="top:{y}px;display:flex;justify-content:center;align-items:center;gap:18px"><img src="{BADGE}" style="width:84px;height:84px;border-radius:50%;object-fit:cover"><span class="m8" style="font-size:44px">oshpaz.tj</span></div>'
S = {'story-1-cook': f'''<img class="f" src="s1.png"><div style="position:absolute;left:0;right:0;bottom:0;height:1010px;background:linear-gradient(to top,#000 34%,rgba(0,0,0,.72) 62%,rgba(0,0,0,0))"></div>
<div class="w m9" style="top:1176px;font-size:248px">ОШПАЗ</div><div class="s m8" style="top:1430px;font-size:60px;letter-spacing:-.02em">Ба мо ошпаз лозим аст</div><div class="s m6" style="top:1504px;font-size:42px">Ищем поваров в Душанбе</div>
<div class="s" style="top:1598px"><span class="p m8">Напишите «МАСТЕР» в Direct</span></div>{LOGO(1768)}''',
'story-2-gmail': f'''<img class="f" src="s2.png"><div class="w m9" style="top:236px;font-size:286px">GMAIL</div>
<div style="position:absolute;left:215px;top:474px;width:650px;height:900px;border-radius:78px;background:#0b0f0d;padding:16px;box-shadow:0 40px 90px rgba(0,0,0,.55)"><div style="width:618px;height:868px;border-radius:62px;overflow:hidden;background:#fff"><img src="join.png" style="width:618px;display:block"></div></div>
<div class="s m8" style="top:1424px;font-size:56px;letter-spacing:-.02em">Сабти ном ҳоло танҳо бо почта</div><div class="s m6" style="top:1500px;font-size:40px">Регистрация пока только по почте.<br>Код придёт на Gmail, не по SMS</div>
<div class="s" style="top:1634px"><span class="p m8">oshpaz.pages.dev/join</span></div>{LOGO(1790)}'''}
srv = subprocess.Popen(['node', os.path.join(D, '../qa/server.mjs'), '8769'], stdout=subprocess.PIPE, text=True); srv.stdout.readline(); atexit.register(srv.terminate)
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_context(viewport={'width': 390, 'height': 548}, device_scale_factor=3, color_scheme='light').new_page(); g.route('**/images.unsplash.com/**', lambda r: r.abort()); g.route('**/fonts.g*/**', lambda r: r.abort())
    g.goto('http://localhost:8769/?join=chef'); g.wait_for_selector('#gm'); g.evaluate("document.getElementById('splash')?.remove()"); g.locator('[data-a=lang][data-id=tg]').click(); g.wait_for_timeout(300); g.fill('#gm', 'nom@gmail.com'); g.evaluate("document.activeElement.blur();document.querySelector('[data-a=sendcode]').nextElementSibling.style.visibility='hidden';scrollTo(0,0)"); g.wait_for_timeout(400); g.screenshot(path=f'{B}/join.png')
    g = b.new_page(viewport={'width': W, 'height': H}); f = f'{B}/p.html'
    for n, h in S.items():
        open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{CS}</style><div id="v">{h}</div>'); g.goto('file://' + f); g.wait_for_timeout(500); g.screenshot(path=f'{D}/out/{n}.jpg', type='jpeg', quality=94)
    b.close()
