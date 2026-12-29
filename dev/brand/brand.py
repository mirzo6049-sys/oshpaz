#!/usr/bin/env python3
"""ELVORA logo (letters drawn in mark.py) -> every picture that carries it: icons/, assets/logo.png, assets/img/og.jpg, splash, SVG masters.
Run: python3 dev/brand/brand.py"""
import os, sys
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '../..')); sys.path.insert(0, H)
import mark
from mark import K, Y, W, line
def tile(r=0, pad=0): return mark.tile(r=r, m=48 + pad)  # pad: safe zone of maskable icons
if __name__ == '__main__':
    for n, s in (('elvora-tile', tile(90)), ('elvora-line-dark', line(Y, W)), ('elvora-line-black', line(K, K))): open(f'{H}/{n}.svg', 'w').write(s)
    fonts = ''.join(f"@font-face{{font-family:M;src:url(file://{R}/assets/fonts/montserrat-{a}-wght-normal.woff2);font-weight:100 900;unicode-range:{u}}}" for a, u in (('cyrillic', 'U+0400-045F'), ('latin', 'U+0-FF')))
    with sync_playwright() as p:
        b = p.chromium.launch()
        def shot(html, w, h, path, **k):
            g = b.new_page(viewport={'width': w, 'height': h}); f = f'{H}/_t.html'
            open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{fonts}body{{margin:0;font-family:M;overflow:hidden}}svg{{display:block}}</style>{html}'); g.goto('file://' + f); g.wait_for_timeout(300)
            g.screenshot(path=os.path.join(R, path), **k); g.close(); os.remove(f)
        for size, name, r, pad in ((192, 'icons/icon-192.png', 0, 0), (512, 'icons/icon-512.png', 0, 0), (180, 'icons/apple-touch-icon.png', 0, 0), (32, 'icons/favicon-32.png', 0, 0), (192, 'icons/icon-maskable-192.png', 0, 40), (512, 'icons/icon-maskable-512.png', 0, 40), (112, 'assets/logo.png', 0, 0)):
            shot(f'<div style="width:{size}px">{tile(r, pad)}</div>', size, size, name)
        shot(f'<div style="width:720px;height:720px;background:{K};display:grid;place-items:center"><div style="width:600px">{tile(0)}</div></div>', 720, 720, 'dev/src/assets/splash.jpg', type='jpeg', quality=92)
        sv = 'Повар · Уборка · Гид · Переводчик'
        shot(f'<div style="width:1200px;height:630px;background:{K};color:{W};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:40px"><div style="width:900px">{line(Y, W)}</div><div style="font-weight:700;font-size:44px">{sv}</div><div style="font-weight:600;font-size:28px;opacity:.7">Таджикистан</div></div>', 1200, 630, 'assets/img/og.jpg', type='jpeg', quality=90)
        shot(f'<div style="width:1024px;height:500px;background:{K};color:{W};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px"><div style="width:720px">{line(Y, W)}</div><div style="font-weight:700;font-size:36px">{sv}</div></div>', 1024, 500, 'icons/feature-graphic-1024x500.png')
        os.makedirs(f'{H}/out', exist_ok=True)
        shot(f'<div style="width:1080px;height:1080px;background:{K};display:grid;place-items:center"><div style="width:700px">{tile(0)}</div></div>', 1080, 1080, 'dev/brand/out/avatar.png')
        shot(f'<div style="width:2560px;height:1440px;background:{K};color:{W};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:44px"><div style="width:940px">{line(Y, W)}</div><div style="font-weight:700;font-size:48px">{sv}</div></div>', 2560, 1440, 'dev/brand/out/youtube-cover.png')
        b.close()
