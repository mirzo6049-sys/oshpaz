#!/usr/bin/env python3
"""Picture for links in WhatsApp, Telegram and Instagram Direct -> assets/img/og.jpg (1200x630)"""
import os
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); f = os.path.join(R, 'dev/photo_posts/build/og.html')
W = lambda n: f'file://{R}/{n}'
open(f, 'w').write(f'''<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:M;src:url({W("assets/fonts/montserrat-cyrillic-wght-normal.woff2")});font-weight:100 900;unicode-range:U+0400-045F}}@font-face{{font-family:M;src:url({W("assets/fonts/montserrat-latin-wght-normal.woff2")});font-weight:100 900;unicode-range:U+0-FF}}
body{{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;font-family:M;color:#fff}}.l{{position:absolute;left:0;top:-440px;width:1200px;height:1500px}}.w{{position:absolute;left:0;right:0;top:84px;text-align:center;font-weight:900;font-size:246px;line-height:1;letter-spacing:-.05em}}.g{{position:absolute;inset:auto 0 0;height:300px;background:linear-gradient(to top,rgba(8,12,14,.9),rgba(8,12,14,0))}}.t{{position:absolute;left:0;right:0;bottom:44px;text-align:center}}</style>
<img class="l" src="{W("assets/img/hero.webp")}"><div class="w">OSHPAZ</div><img class="l" src="{W("assets/img/hero-front.webp")}"><div class="g"></div><div class="t"><div style="font-weight:800;font-size:54px;letter-spacing:-.03em">Чор хизмат. Як сомона.</div><div style="font-weight:600;font-size:30px;margin-top:10px">Повар · Уборка · Гид · Переводчик</div></div>''')
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1200, 'height': 630}); g.goto('file://' + f); g.wait_for_timeout(500); g.screenshot(path=os.path.join(R, 'assets/img/og.jpg'), type='jpeg', quality=86)
