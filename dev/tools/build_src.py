#!/usr/bin/env python3
"""Assembles the single-file app (private-chef2.html) from dev/src.
usage: build_src.py [out.html]   (default: dev/build/private-chef2.html)"""
import sys, os, json, base64
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'build', 'private-chef2.html')

def rd(p, mode='r'):
    return open(os.path.join(SRC, p), mode, **({} if 'b' in mode else {'encoding': 'utf8'})).read()

mods = json.load(open(os.path.join(SRC, 'modules.json')))
css = '\n'.join(rd(p) for p in mods['css'])
js = '\n'.join(rd(p) for p in mods['js'])
dishes = json.load(open(os.path.join(SRC, 'assets', 'dishes', 'dishes.json'), encoding='utf8'))
built = {}
for d in dishes:
    b = open(os.path.join(SRC, 'assets', 'dishes', d['file']), 'rb').read()
    built[d['name']] = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    for al in d.get('alias', []):
        built[al] = built[d['name']]
js = js.replace('/*@BUILT@*/', json.dumps(built, ensure_ascii=False), 1)
cat = json.load(open(os.path.join(SRC, 'assets', 'catalog.json'), encoding='utf8'))
assert js.count('/*@CATALOG@*/') == 1
js = js.replace('/*@CATALOG@*/', json.dumps(cat, ensure_ascii=False, separators=(',', ':')), 1)
sys.path.insert(0, os.path.join(HERE, '..', 'brand')); import mark
splash = '<svg class="spm" viewBox="0 0 318 209">' + mark.stack() + '</svg>'
html = rd('index.template.html')
for tok, val in (('/*@CSS@*/', css), ('/*@JS@*/', js), ('/*@SPLASH@*/', splash)):
    assert html.count(tok) == 1, tok
    html = html.replace(tok, val)
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'w', encoding='utf8').write(html)
print('built', OUT, len(html))
