#!/usr/bin/env python3
"""src/about.html + the font rules of the app -> /about"""
import os, re
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, '..', 'src')
fonts = ''.join(re.findall(r'@font-face\{[^}]+\}', open(os.path.join(S, 'css/10-theme-base.css'), encoding='utf8').read())).replace('url(assets/fonts/', 'url(/assets/fonts/')
html = open(os.path.join(S, 'about.html'), encoding='utf8').read(); assert html.count('/*@FONTS@*/') == 1
open(os.path.join(H, '../../about.html'), 'w', encoding='utf8').write(html.replace('/*@FONTS@*/', fonts))
