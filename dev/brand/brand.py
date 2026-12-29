#!/usr/bin/env python3
"""ELVORA logo -> every picture that carries it: icons/, assets/logo.png, assets/img/og.jpg, splash, SVG masters.
Font: Bowlby One (OFL, licence next to this file). Run: python3 dev/brand/brand.py"""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '../..'))
K, Y, W = '#17120f', '#ffb612', '#fff6e6'
F = TTFont(os.path.join(H, 'bowlby-one-latin-400-normal.woff2')); G = F.getGlyphSet(); C = F.getBestCmap()
def word(cx, y, s, size, fill, width):
    adv, o = 0, ''
    for ch in s:
        n = C[ord(ch)]; p = SVGPathPen(G, ntos=lambda v: str(round(v))); G[n].draw(p); d = p.getCommands()
        if ch == 'E': d = d.replace('L125 -30H126Q116 -20 107 -11V24', 'Q107 -32 107 -11V24')
        o += f'<path transform="translate({adv} 0)" d="{d}"/>'; adv += G[n].width
    return f'<g transform="translate({cx - width / 2:g} {y}) scale({width / adv:.5f} {-size / 2048:.5f})" {fill}>{o}</g>'
fl = lambda c: f'fill="{c}"'
def tile(r=66, pad=0):  # pad: safe zone of maskable icons
    v = f'{-pad} {-pad} {284 + 2 * pad} {284 + 2 * pad}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}"><rect x="{-pad}" y="{-pad}" width="{284 + 2 * pad}" height="{284 + 2 * pad}" rx="{r}" fill="{K}"/>{word(142, 134, "ELV", 118, fl(Y), 228)}{word(142, 246, "ORA", 118, fl(W), 228)}</svg>'
def line(a, b, cls=False):
    f = (lambda c: f'class="{c}"') if cls else fl
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="4 6 462 92">{word(118, 95, "ELV", 118, f(a), 226)}{word(352, 95, "ORA", 118, f(b), 226)}</svg>'
if __name__ == '__main__':
    for n, s in (('elvora-tile', tile()), ('elvora-line-dark', line(Y, W)), ('elvora-line-black', line(K, K))): open(f'{H}/{n}.svg', 'w').write(s)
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
