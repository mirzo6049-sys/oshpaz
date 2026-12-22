#!/usr/bin/env python3
"""HELLO: recruiting guides and translators (23.12). build/trans.jpg (Unsplash photo from catalog.json, 1080x1350) -> out/oshpaz-photo-4-hello.jpg"""
import os, sys
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D, 'build'); sys.path.insert(0, os.path.join(D, '..', 'reels'))
from lib import CSS, BADGE  # noqa
from playwright.sync_api import sync_playwright
W, H = 1080, 1350; a = cv2.imread(f'{B}/trans.jpg'); mp = f'{B}/trans_mask.png'
if not os.path.exists(mp):
    from PIL import Image; from rembg import remove, new_session
    s = new_session('isnet-general-use'); f = lambda i: np.array(remove(Image.fromarray(cv2.cvtColor(i, cv2.COLOR_BGR2RGB)), session=s, only_mask=True))
    m = f(a); l = f(cv2.copyMakeBorder(a[200:900, :235], 0, 0, 465, 0, cv2.BORDER_REPLICATE))[:, 465:]; l[:, 165:] = 0
    m[200:900, :235] = np.maximum(m[200:900, :235], l); cv2.imwrite(mp, m)
m = cv2.imread(mp, 0)
al = np.clip((m.astype(np.float32) / 255 - .12) / .7, 0, 1)
low = np.interp(np.arange(H), [640, 860], [0, 1]).astype(np.float32)[:, None]; keep = np.maximum(al, low)          # below the shoulders the photo is dark enough already
e = cv2.GaussianBlur((cv2.dilate(m, np.ones((13, 13))) - cv2.erode(m, np.ones((13, 13)))).astype(np.float32) / 255, (0, 0), 2)[..., None]; e[860:] = 0; e[:, 800:] = 0; gr = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32)
cool = (a[..., 1:2].astype(np.float32) > a[..., 2:3]).astype(np.float32); a = a * (1 - e * cool) + np.minimum(gr, a.min(2, keepdims=True).astype(np.float32) + 6) * e * cool   # green/teal lens fringe on the jacket
k = np.interp(np.arange(H), [0, 420, 860], [.36, .46, .8]).astype(np.float32)[:, None]; g = (k * (1 - keep) + keep)[..., None]
s = np.clip(a * g * (g + (1 - g) * np.array([.86, .97, 1.04], np.float32)), 0, 255).astype(np.uint8); cv2.imwrite(f'{B}/trans_bg.png', s)
er = cv2.erode(m, np.ones((3, 3), np.uint8)); fa = (np.clip((er.astype(np.float32) / 255 - .2) / .7, 0, 1) * 255).astype(np.uint8); cv2.imwrite(f'{B}/trans_fg.png', np.dstack([s, fa]))
CS = CSS + f'html,body,#v{{width:{W}px;height:{H}px}}.f{{position:absolute;inset:0;width:100%;height:100%}}.w{{position:absolute;left:0;right:0;text-align:center;color:#fff;line-height:1;letter-spacing:-.045em;white-space:nowrap}}.s{{position:absolute;left:0;right:0;text-align:center;color:#fff}}'
h = f'''<img class="f" src="trans_bg.png"><div class="w m9" style="top:108px;font-size:300px;left:-13px">HELLO</div><img class="f" src="trans_fg.png">
<div style="position:absolute;left:0;right:0;bottom:0;height:560px;background:linear-gradient(to top,rgba(0,0,0,.86),rgba(0,0,0,.6) 55%,rgba(0,0,0,0))"></div>
<div class="s m8" style="bottom:246px;font-size:58px;letter-spacing:-.02em">Ищем гидов и переводчиков</div><div class="s m6" style="bottom:176px;font-size:40px">Напишите «МАСТЕР» в Direct</div>
<div class="s" style="bottom:48px;display:flex;justify-content:center;align-items:center;gap:18px"><img src="{BADGE}" style="width:84px;height:84px;border-radius:50%;object-fit:cover"><span class="m8" style="font-size:44px">oshpaz.tj</span></div>'''
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': W, 'height': H}); f = f'{B}/p.html'
    open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{CS}</style><div id="v" style="position:relative;overflow:hidden">{h}</div>'); g.goto('file://' + f); g.wait_for_timeout(500)
    g.screenshot(path=f'{D}/out/oshpaz-photo-4-hello.jpg', type='jpeg', quality=94); b.close()
