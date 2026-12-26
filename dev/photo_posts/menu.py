#!/usr/bin/env python3
"""Carousel "menu": four services served on our plate, close-up below (26.12; the owner liked the breakfast menu of a cafe).
Owner's photos only: kurutob-src.jpg, build/{clean,guide,trans}.jpg + masks -> out/menu-1..5.jpg"""
import os, sys
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D, 'build'); sys.path.insert(0, os.path.join(D, '..', 'reels'))
from lib import CSS, BADGE  # noqa
from playwright.sync_api import sync_playwright
W, H, CY, R, RIM, SPLIT = 1080, 1350, 538, 228, 36, 836; Z = 3
def macro(im, x, y, w, n, k=.5):
    h = round(w * (H - SPLIT) / W); c = cv2.resize(im[y:y + h, x:x + w], (W, H - SPLIT), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(f'{B}/m{n}.jpg', np.clip(cv2.addWeighted(c, 1 + k, cv2.GaussianBlur(c, (0, 0), 2.4), -k, 0), 0, 255), [1, 95])
def plate(im, cx, cy, r, n, mask=None, pop=None):
    """round crop; with a mask, the part of the person above the rim comes out of the plate"""
    s = R * Z / r; P = (R + 130) * Z; M = np.float32([[s, 0, P - cx * s], [0, s, P - cy * s]]); a = cv2.warpAffine(im, M, (2 * P, 2 * P), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    y, x = np.mgrid[:2 * P, :2 * P].astype(np.float32); d = np.hypot(x - P, y - P); al = np.clip(R * Z - d + .5, 0, 1)
    if mask is not None:
        m = cv2.warpAffine(mask, M, (2 * P, 2 * P)).astype(np.float32) / 255; x0, x1 = [(v - cx) * s + P for v in pop]; up = (y < P) & (x > x0) & (x < x1); al = np.maximum(al, np.where(up, np.clip((m - .25) / .6, 0, 1), 0))
    cv2.imwrite(f'{B}/pl{n}.png', np.dstack([a, (al * 255).astype(np.uint8)]))
k = cv2.imread(f'{D}/../src/assets/kurutob-src.jpg'); c, g, t = [cv2.imread(f'{B}/{n}.jpg') for n in ('clean', 'guide', 'trans')]; cm = cv2.imread(f'{B}/clean_isnet-general-use.png', 0); tm = cv2.imread(f'{B}/trans_mask.png', 0)
plate(k, 468, 622, 418, 1); macro(k, 150, 400, 640, 1)
plate(c, 760, 832, 440, 2, cm, (660, 1000)); macro(c, 380, 560, 660, 2)
plate(g, 560, 1120, 430, 3); macro(g, 330, 1130, 640, 3, .15)
plate(t, 500, 800, 400, 4, tm, (330, 640)); macro(t, 330, 690, 640, 4)
CS = CSS + f'''html,body,#v{{width:{W}px;height:{H}px;background:#fff;color:#111}}.t,.s{{position:absolute;left:0;right:0;text-align:center}}.t{{top:64px;font-size:112px;letter-spacing:-.035em;line-height:1}}.s{{top:190px;font-size:37px;color:#333}}
.p{{position:absolute;left:{W//2-R-RIM}px;top:{CY-R-RIM}px;width:{2*(R+RIM)}px;height:{2*(R+RIM)}px;border-radius:50%;background:radial-gradient(circle at 34% 24%,#3b8468,#1f5c45 46%,#123b2c 92%);box-shadow:0 34px 46px -8px rgba(0,0,0,.38),0 8px 14px rgba(0,0,0,.22),inset 0 0 0 3px rgba(255,255,255,.16),inset 0 0 0 {RIM-3}px rgba(255,255,255,.03)}}
.p:after{{content:"";position:absolute;inset:{RIM-5}px;border-radius:50%;box-shadow:0 0 0 5px rgba(9,34,25,.55)}}.i{{position:absolute;left:{W//2-R-130}px;top:{CY-R-130}px;width:{2*(R+130)}px}}.m{{position:absolute;left:0;top:{SPLIT}px;width:{W}px;height:{H-SPLIT}px}}
.b{{position:absolute;left:36px;bottom:32px;display:flex;align-items:center;gap:14px;color:#fff;font-size:34px;text-shadow:0 2px 14px rgba(0,0,0,.7)}}.b img{{width:66px;height:66px;border-radius:50%}}'''
S = [('ОШПАЗ', 'Повар на дом: курутоб, плов, манты, шашлык'), ('ТОЗАГӢ', 'Уборка: квартира, дом, офис, окна'), ('РОҲБАЛАД', 'Гид: Душанбе, горы, история страны'), ('ТАРҶУМОН', 'Переводчик: встречи, поездки, документы')]
h = [f'<div class="t m9">{a}</div><div class="s m6">{b}</div><div class="p"></div><img class="i" src="pl{i}.png"><img class="m" src="m{i}.jpg"><div class="b m8"><img src="{BADGE}">oshpaz.tj</div>' for i, (a, b) in enumerate(S, 1)]
h.append(f'''<div class="t m9">ЧӢ МЕХОҲЕД?</div><div class="s m6">Выберите услугу и напишите нам в Direct</div><div class="p"></div><div style="position:absolute;left:{W//2-R}px;top:{CY-R}px;width:{2*R}px;height:{2*R}px;border-radius:50%;background:radial-gradient(circle at 40% 32%,#fff,#efe9dc 88%);box-shadow:inset 0 10px 26px rgba(0,0,0,.16);display:flex;align-items:center;justify-content:center;font-size:104px" class="m9">ХОЧУ</div>
<div class="m" style="background:#1f5c45;color:#fff;text-align:center"><div class="m9" style="padding-top:84px;font-size:84px;letter-spacing:-.03em">Вы мастер?</div><div class="m6" style="margin-top:22px;font-size:42px">Напишите «МАСТЕР» в Direct.<br>Регистрация бесплатная</div><div style="margin-top:52px;display:flex;justify-content:center;align-items:center;gap:18px;font-size:44px" class="m8"><img src="{BADGE}" style="width:84px;height:84px;border-radius:50%">oshpaz.tj</div></div>''')
with sync_playwright() as p:
    b = p.chromium.launch(); q = b.new_page(viewport={'width': W, 'height': H}); f = f'{B}/p.html'
    for i, x in enumerate(h, 1):
        open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{CS}</style><div id="v">{x}</div>'); q.goto('file://' + f); q.wait_for_timeout(400); q.screenshot(path=f'{D}/out/menu-{i}.jpg', type='jpeg', quality=94)
    b.close()
o = [cv2.resize(cv2.imread(f'{D}/out/menu-{i}.jpg'), (540, 675), interpolation=cv2.INTER_AREA) for i in range(1, 6)]; w = np.full((675, 540, 3), 90, np.uint8); cv2.imwrite('/tmp/menu.jpg', np.vstack([np.hstack(o[:3]), np.hstack(o[3:] + [w])]))
