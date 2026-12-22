#!/usr/bin/env python3
"""Text and logo over the renders -> out/*.jpg (1080x1350)"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'reels'))
from lib import CSS, BADGE  # noqa
from playwright.sync_api import sync_playwright
os.makedirs(os.path.join(D, 'out'), exist_ok=True); INK = '#2b2320'
LOGO = f'<div class="a c" style="bottom:58px;display:flex;justify-content:center;align-items:center;gap:18px"><img src="{BADGE}" style="width:84px;height:84px;border-radius:50%;object-fit:cover"><span class="m8" style="font-size:44px;color:{INK}">oshpaz.tj</span></div>'
P = {'badge': '', 'four': f'<div class="a c m9" style="top:84px;font-size:88px;line-height:1.08;letter-spacing:-.03em;color:{INK}">Чор хизмат.<br>Як сомона.</div>' + LOGO}
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1080, 'height': 1350})
    for n, h in P.items():
        f = os.path.join(D, 'build', 'c.html'); open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{CSS}html,body,#v{{width:1080px;height:1350px}}</style><div id="v"><img src="r_{n}.png" style="position:absolute;inset:0;width:100%;height:100%">{h}</div>'); g.goto('file://' + f); g.wait_for_timeout(400); g.screenshot(path=os.path.join(D, 'out', f'oshpaz-3d-{n}.jpg'), type='jpeg', quality=94)
    b.close()
