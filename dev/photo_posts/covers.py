#!/usr/bin/env python3
"""Covers and avatar for YouTube (2560x1440, safe area 1546x423 in the middle), Facebook (1640x720) and Telegram -> out/brand/"""
import os
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); f = os.path.join(R, 'dev/photo_posts/build/cover.html'); O = os.path.join(R, 'dev/photo_posts/out/brand'); os.makedirs(O, exist_ok=True)
W = lambda n: f'file://{R}/{n}'
F = f'''@font-face{{font-family:M;src:url({W("assets/fonts/montserrat-cyrillic-wght-normal.woff2")});font-weight:100 900;unicode-range:U+0400-045F}}@font-face{{font-family:M;src:url({W("assets/fonts/montserrat-cyrillic-ext-wght-normal.woff2")});font-weight:100 900;unicode-range:U+0460-052F}}@font-face{{font-family:M;src:url({W("assets/fonts/montserrat-latin-wght-normal.woff2")});font-weight:100 900;unicode-range:U+0-FF}}'''
def cover(w, h, top, wt, ws, tt, ts, gt):
    ih = w * 1.25
    return f'''<!doctype html><meta charset="utf-8"><style>{F}body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;position:relative;font-family:M;color:#fff;background:#0b1214}}.l{{position:absolute;left:0;top:{top}px;width:{w}px;height:{ih}px}}.w,.t{{position:absolute;left:0;right:0;text-align:center;line-height:1}}</style>
<img class="l" src="{W("assets/img/hero.webp")}"><div class="w" style="top:{wt}px;font-weight:900;font-size:{ws}px;letter-spacing:-.05em">OSHPAZ</div><img class="l" src="{W("assets/img/hero-front.webp")}"><div style="position:absolute;left:0;right:0;top:{gt}px;bottom:0;background:linear-gradient(to bottom,rgba(8,12,14,0),rgba(8,12,14,.6) {ts*3}px,rgba(8,12,14,.8))"></div>
<div class="t" style="top:{tt}px"><div style="font-weight:800;font-size:{ts}px;letter-spacing:-.03em">Чор хизмат. Як сомона.</div><div style="font-weight:600;font-size:{ts*.58}px;margin-top:{ts*.36}px">Повар · Уборка · Гид · Переводчик</div></div>'''
with sync_playwright() as p:
    b = p.chromium.launch()
    for n, w, h, a in [('youtube', 2560, 1440, (-800, 510, 244, 772, 58, 725)), ('facebook', 1640, 720, (-640, 110, 270, 500, 60, 385))]:
        g = b.new_page(viewport={'width': w, 'height': h}); open(f, 'w').write(cover(w, h, *a)); g.goto('file://' + f); g.wait_for_timeout(500); g.screenshot(path=f'{O}/{n}.jpg', type='jpeg', quality=90)
    g = b.new_page(viewport={'width': 800, 'height': 800}); open(f, 'w').write(f'<body style="margin:0;background:#fff"><img src="{W("icons/icon-512.png")}" style="width:800px;height:800px;display:block">'); g.goto('file://' + f); g.wait_for_timeout(300); g.screenshot(path=f'{O}/avatar.jpg', type='jpeg', quality=93); b.close()
