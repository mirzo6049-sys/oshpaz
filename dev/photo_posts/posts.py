#!/usr/bin/env python3
"""Full-frame photo posts: one big white word inside the scene + our icon. build/<n>.jpg + mask -> out/*.jpg"""
import os, sys
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D, 'build'); sys.path.insert(0, os.path.join(D, '..', 'reels'))
from lib import CSS, BADGE  # noqa
from playwright.sync_api import sync_playwright
os.makedirs(os.path.join(D, 'out'), exist_ok=True); W, H = 1080, 1350
def crop(n, y0, src_h, x0=0, src_w=None):
    a = cv2.imread(f'{B}/{n}.jpg'); m = cv2.imread(f'{B}/{n}_isnet-general-use.png', 0); src_w = src_w or a.shape[1]
    f = lambda i: cv2.resize(i[y0:y0+src_h, x0:x0+src_w], (W, H), interpolation=cv2.INTER_LANCZOS4)
    return f(a), f(m)
def cut(n, a, m): cv2.imwrite(f'{B}/{n}_fg.png', np.dstack([a, m]))
def shade(a, m, top, bot, tint=(1, 1, 1)):
    """darken only what is behind the people"""
    k = np.interp(np.arange(H), [y for y, _ in top], [v for _, v in top]).astype(np.float32)[:, None]; al = m.astype(np.float32) / 255 * bot
    k = (k * (1 - al) + al)[..., None]; t = np.array(tint, np.float32); return np.clip(a * (k * (k + (1 - k) * t)), 0, 255).astype(np.uint8)
# guide: everything under the ridge line is in front of the word
a, m = crop('guide', 0, 1500); r = np.array([np.argmax(m[:, x] > 26) for x in range(W)], np.float32); r = cv2.medianBlur(r[None].astype(np.float32), 5)[0]
fg = np.clip((np.arange(H)[:, None] - r[None] + 1) * 128, 0, 255).astype(np.uint8); cv2.imwrite(f'{B}/guide_bg.png', a); cut('guide', a, fg)
# clean: the wall goes deeper, the people stay bright
a, m = crop('clean', 0, 1100, 320, 880); m = np.where(m > 200, 255, np.clip(m.astype(np.int16) * 1.2, 0, 255)).astype(np.uint8)
s = shade(a, cv2.GaussianBlur(m, (0, 0), 1.2), [(0, .50), (400, .62), (720, 1), (H, 1)], 1, (1.0, .94, .86)); cv2.imwrite(f'{B}/clean_bg.png', s); cut('clean', a, m)
# chef: remove the stranger's name from the jacket
c = cv2.imread(f'{B}/chef.jpg'); k = np.zeros(c.shape[:2], np.uint8); k[868:945, 950:1072] = 255; g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); bl = cv2.GaussianBlur(g, (0, 0), 14); k[(g > bl - 14)] = 0
k = cv2.dilate(k, np.ones((9, 9), np.uint8)); c = cv2.inpaint(c, k, 7, cv2.INPAINT_TELEA); cv2.imwrite(f'{B}/chef_bg.png', c[150:150 + H])
CS = CSS + f'html,body,#v{{width:{W}px;height:{H}px}}.f{{position:absolute;inset:0;width:100%;height:100%}}.w{{position:absolute;left:0;right:0;text-align:center;color:#fff;line-height:1;letter-spacing:-.045em;white-space:nowrap}}.s{{position:absolute;left:0;right:0;text-align:center;color:#fff}}'
def logo(b=58): return f'<div class="s" style="bottom:{b}px;display:flex;justify-content:center;align-items:center;gap:18px"><img src="{BADGE}" style="width:84px;height:84px;border-radius:50%;object-fit:cover"><span class="m8" style="font-size:44px">oshpaz.tj</span></div>'
def grad(h, o): return f'<div style="position:absolute;left:0;right:0;bottom:0;height:{h}px;background:linear-gradient(to top,rgba(0,0,0,{o}),rgba(0,0,0,0))"></div>'
P = {
 '1-guide': f'<img class="f" src="guide_bg.png"><div class="w m9" style="top:492px;font-size:214px">РАФТЕМ</div><img class="f" src="guide_fg.png">{grad(420,.55)}<div class="s m6" style="top:420px;font-size:46px">Роҳбалад ҳамроҳи шумо</div>{logo(34)}',
 '2-chef': f'<img class="f" src="chef_bg.png">{grad(760,.82)}<div class="w m9" style="bottom:232px;font-size:262px">ТАЙЁР</div><div class="s m6" style="bottom:186px;font-size:46px">Ошпаз ба хонаи шумо меояд</div>{logo(50)}',
 '3-clean': f'<img class="f" src="clean_bg.png"><div class="w m9" style="top:74px;font-size:346px">ТОЗА</div><img class="f" src="clean_fg.png">{grad(420,.62)}<div class="s m6" style="bottom:186px;font-size:46px">Тозакунии хона</div>{logo(50)}'}
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': W, 'height': H})
    for n, h in P.items():
        f = f'{B}/p.html'; open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{CS}</style><div id="v" style="position:relative;overflow:hidden">{h}</div>'); g.goto('file://' + f); g.wait_for_timeout(500); g.screenshot(path=f'{D}/out/oshpaz-photo-{n}.jpg', type='jpeg', quality=94)
    b.close()
