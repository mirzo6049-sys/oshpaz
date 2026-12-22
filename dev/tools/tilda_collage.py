#!/usr/bin/env python3
"""Генерирует коллажную страницу oshpaz для блока T123 в Тильде.
Выход: tilda/oshpaz-collage.html (фрагмент для Тильды) и tilda/collage-preview.html (просмотр)."""
import math, os, random, sys
from urllib.parse import quote

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tilda')
R = random.Random(7)

C = dict(b='#6b1424', b2='#4a0d18', r='#b8242f', c='#f4e7cf', p='#ead9b8', g='#d9a441', t='#1d5c55', i='#26296a')

def uri(svg):
    if 'xmlns' not in svg:
        svg = svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    return 'data:image/svg+xml,' + quote(svg, safe=' =:/,.-')

def f(x):
    return ('%.1f' % x).rstrip('0').rstrip('.')

# ---------- орнаменты ----------
def med_lines(cx, cy, Rr):
    s = [f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(Rr)}"/>', f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(Rr*.8)}"/>']
    for k in range(12):
        s.append(f'<ellipse cx="{f(cx)}" cy="{f(cy-Rr*.52)}" rx="{f(Rr*.12)}" ry="{f(Rr*.24)}" transform="rotate({k*30} {f(cx)} {f(cy)})"/>')
    s.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(Rr*.24)}"/>')
    for k in range(8):
        a = math.radians(k*45)
        s.append(f'<circle cx="{f(cx+Rr*.13*math.cos(a))}" cy="{f(cy+Rr*.13*math.sin(a))}" r="{f(Rr*.035)}"/>')
    return ''.join(s)

def tulip(x, y, s):
    return (f'<path d="M{f(x)},{f(y+s)} C{f(x-s*.7)},{f(y+s*.2)} {f(x-s*.5)},{f(y-s*.6)} {f(x)},{f(y-s*.2)} '
            f'C{f(x+s*.5)},{f(y-s*.6)} {f(x+s*.7)},{f(y+s*.2)} {f(x)},{f(y+s)}Z"/>')

SUZ = uri('<svg viewBox="0 0 200 200" width="200" height="200"><defs><g id="m">' + med_lines(0, 0, 60) + '</g></defs>'
          '<g fill="none" stroke="#000" stroke-width="1.3"><use href="#m" transform="translate(100 100)"/>'
          + ''.join(f'<use href="#m" transform="translate({x} {y}) scale(.633)"/>' for x, y in [(0, 0), (200, 0), (0, 200), (200, 200)])
          + tulip(100, 8, 9) + tulip(100, 192, 9) + tulip(8, 100, 9) + tulip(192, 100, 9) + '</g></svg>')

def medallion_symbol():
    s = ['<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="oszmed" viewBox="-100 -100 200 200">',
         f'<circle r="97" fill="{C["r"]}"/>', f'<circle r="88" fill="none" stroke="{C["c"]}" stroke-width="1.6" stroke-dasharray="1.5 5"/>']
    for k in range(24):
        s.append(f'<ellipse cx="0" cy="-80" rx="4.5" ry="10" fill="{C["t"]}" transform="rotate({k*15})"/>')
    s.append(f'<circle r="70" fill="{C["c"]}"/>')
    for k in range(16):
        s.append(f'<ellipse cx="0" cy="-50" rx="9" ry="18" fill="{C["r"]}" transform="rotate({k*22.5})"/>')
        s.append(f'<circle cx="0" cy="-66" r="2.4" fill="{C["g"]}" transform="rotate({k*22.5+11.25})"/>')
    s.append(f'<circle r="33" fill="{C["b"]}"/>')
    for k in range(8):
        s.append(f'<ellipse cx="0" cy="-20" rx="5.5" ry="11" fill="{C["g"]}" transform="rotate({k*45})"/>')
    s.append(f'<circle r="8" fill="{C["c"]}"/><circle r="3.5" fill="{C["t"]}"/></symbol></svg>')
    return ''.join(s)

def medallion_svg():
    return '<svg class="med" viewBox="-100 -100 200 200" aria-hidden="true"><use href="#oszmed" x="-100" y="-100" width="200" height="200"/></svg>'

BAND = uri(f'<svg viewBox="0 0 48 56" width="48" height="56"><g fill="{C["c"]}">'
           '<rect y="8" width="48" height="40"/><circle cx="12" cy="8" r="7.5"/><circle cx="36" cy="8" r="7.5"/>'
           '<circle cx="12" cy="48" r="7.5"/><circle cx="36" cy="48" r="7.5"/></g>'
           f'<g fill="{C["b"]}"><circle cx="12" cy="6" r="1.8"/><circle cx="36" cy="6" r="1.8"/><circle cx="12" cy="50" r="1.8"/><circle cx="36" cy="50" r="1.8"/>'
           '<circle cx="0" cy="13" r="1.3"/><circle cx="24" cy="13" r="1.3"/><circle cx="48" cy="13" r="1.3"/><circle cx="0" cy="43" r="1.3"/><circle cx="24" cy="43" r="1.3"/><circle cx="48" cy="43" r="1.3"/></g>'
           f'<path d="M24 16 36 28 24 40 12 28Z" fill="{C["r"]}"/><path d="M24 22 30 28 24 34 18 28Z" fill="{C["c"]}"/><circle cx="24" cy="28" r="2" fill="{C["t"]}"/>'
           f'<g fill="{C["t"]}"><circle cx="2" cy="28" r="2.6"/><circle cx="46" cy="28" r="2.6"/></g>'
           f'<g fill="{C["g"]}"><circle cx="6" cy="20" r="1.2"/><circle cx="6" cy="36" r="1.2"/><circle cx="42" cy="20" r="1.2"/><circle cx="42" cy="36" r="1.2"/></g></svg>')

RUG = uri(f'<svg viewBox="0 0 40 40" width="40" height="40"><rect width="40" height="40" fill="#8e1726"/>'
          f'<path d="M20 3 37 20 20 37 3 20Z" fill="#1f2350"/><path d="M20 9 31 20 20 31 9 20Z" fill="{C["c"]}"/>'
          f'<path d="M20 14 26 20 20 26 14 20Z" fill="{C["r"]}"/><circle cx="20" cy="20" r="2" fill="{C["g"]}"/>'
          f'<g fill="{C["g"]}"><path d="M0 -3 3 0 0 3 -3 0Z"/><path d="M40 -3 43 0 40 3 37 0Z"/><path d="M0 37 3 40 0 43 -3 40Z"/><path d="M40 37 43 40 40 43 37 40Z"/></g></svg>')

def ikat():
    rr = random.Random(3)
    def chain(cx, amp, base, col, core):
        L, Rt = [], []
        for y in range(0, 205, 5):
            w = base + amp * (1 - abs(((y % 100) - 50) / 50))
            j = rr.uniform(-2.2, 2.2)
            L += [(cx - w - j, y), (cx - w - j, y + 5)]
            Rt += [(cx + w + j * .7, y), (cx + w + j * .7, y + 5)]
        pts = L + Rt[::-1]
        out = f'<path fill="{col}" d="M' + 'L'.join(f'{f(x)},{f(y)}' for x, y in pts) + 'Z"/>'
        L2, R2 = [], []
        for y in range(0, 205, 5):
            w = max(1.5, (base + amp * (1 - abs(((y % 100) - 50) / 50))) * .38)
            j = rr.uniform(-1.4, 1.4)
            L2 += [(cx - w - j, y), (cx - w - j, y + 5)]
            R2 += [(cx + w + j, y), (cx + w + j, y + 5)]
        out += f'<path fill="{core}" d="M' + 'L'.join(f'{f(x)},{f(y)}' for x, y in L2 + R2[::-1]) + 'Z"/>'
        return out
    s = ('<svg viewBox="0 0 120 200" width="120" height="200"><defs><filter id="b" x="-5%" y="0" width="110%" height="100%">'
         '<feGaussianBlur stdDeviation="1.3 .2"/></filter></defs><rect width="120" height="200" fill="#c41e3a"/><g filter="url(#b)">'
         '<rect x="0" width="7" height="200" fill="#1b2a63"/><rect x="58" width="4" height="200" fill="#f6efe0"/>'
         + chain(30, 18, 4, '#f4c430', '#f6efe0') + chain(90, 18, 4, '#4b2a7b', '#1f8a4c') + '</g></svg>')
    return uri(s)
IKAT = ikat()

GRAIN = uri('<svg width="180" height="180"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
            '<feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .5 0"/></filter><rect width="180" height="180" filter="url(#n)"/></svg>')

# ---------- рваные края ----------
def torn(sides, amp=1.6, n=26):
    pts = []
    def edge(a, b, side):
        out = []
        for k in range(n):
            t = k / n
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t
            if side in sides and 0 < k:
                d = R.uniform(0, amp) * (1 if R.random() > .25 else 1.8)
                if side == 't': y += d
                if side == 'b': y -= d
                if side == 'l': x += d
                if side == 'r': x -= d
            out.append((x, y))
        return out
    pts += edge((0, 0), (100, 0), 't')
    pts += edge((100, 0), (100, 100), 'r')
    pts += edge((100, 100), (0, 100), 'b')
    pts += edge((0, 100), (0, 0), 'l')
    return 'polygon(' + ','.join(f'{f(x)}% {f(y)}%' for x, y in pts) + ')'

TORN = {
    'tA': torn('tblr', 2.2), 'tB': torn('tblr', 1.8), 'tC': torn('tb', 6, 34), 'tD': torn('r', 3.5, 30),
    'tE': torn('tblr', 2.6), 'tF': torn('tb', 9, 40), 'tG': torn('tblr', 1.4),
}

def star(cx, cy, r, rot=-90):
    pts = []
    for k in range(10):
        a = math.radians(rot + k * 36)
        rr = r if k % 2 == 0 else r * .42
        pts.append(f'{f(cx + rr*math.cos(a))},{f(cy + rr*math.sin(a))}')
    return 'M' + 'L'.join(pts) + 'Z'

def flag():
    st = ''.join(f'<path d="{star(140 + 34*math.cos(math.radians(a)), 86 + 34*math.sin(math.radians(a)), 5.2)}"/>'
                 for a in [-150, -130, -110, -90, -70, -50, -30])
    crown = 'M122,82 L158,82 L156,74 L150,78 L146,70 L140,77 L134,70 L130,78 L124,74Z'
    return ('<svg class="flag" viewBox="0 0 280 140" aria-label="Флаг Таджикистана"><rect width="280" height="40" fill="#cc0000"/>'
            '<rect y="40" width="280" height="60" fill="#fff"/><rect y="100" width="280" height="40" fill="#006600"/>'
            f'<g fill="#f8c300"><path d="{crown}"/>{st}</g></svg>')

import os
TJ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tj_outline.txt')).read()

U = 'https://images.unsplash.com/photo-'
def un(i, w, h):
    return f'{U}{i}?w={w}&h={h}&fit=crop&q=72&auto=format'
IMG = dict(
    plov='1671048116414-67585c932b8f', manty='1616895427217-5318221a3e79', samsa='1616895428423-3b19cdbc8943',
    kabob='1663999417474-aaebfcbd3ca0', shurpa='1664741662725-bd131742b7b7',
    hisor='1690191984319-3b8f8ca0dec4', hisor2='1690191985666-9e25f00763c0', somoni='1666562680784-2b76e4e142a1',
    lake='1726547507018-606c37f09b82')
KUR = 'https://oshpaz.pages.dev/kurutob.jpg'
KUR2 = 'https://oshpaz.pages.dev/dish-kurutob.jpg'
SITE = 'https://oshpaz.pages.dev/?source=tilda'
APK = 'https://oshpaz.pages.dev/downloads/oshpaz.apk'
WA = 'https://wa.me/992933933902?text=' + quote('Салом! Пишу с сайта oshpaz.tj')
MAIL = 'mailto:mirzo6049@gmail.com?subject=oshpaz.tj'
LOGO = 'https://oshpaz.pages.dev/icons/icon-192.png'

WA_SVG = ('<svg class="lg" viewBox="0 0 32 32" aria-label="WhatsApp"><circle cx="16" cy="16" r="16" fill="#25D366"/>'
          '<g transform="translate(4 4)" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2c0 1.3.9 2.5 1 2.7.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></g></svg>')
GM_SVG = ('<svg class="lg" viewBox="52 42 88 66" aria-label="Gmail"><path fill="#4285f4" d="M58 108h14V74L52 59v43c0 3.32 2.69 6 6 6"/>'
          '<path fill="#34a853" d="M120 108h14c3.32 0 6-2.69 6-6V59l-20 15"/><path fill="#fbbc04" d="M120 48v26l20-15v-8c0-7.42-8.47-11.65-14.4-7.2"/>'
          '<path fill="#ea4335" d="M72 74V48l24 18 24-18v26L96 92"/><path fill="#c5221f" d="M52 51v8l20 15V48l-5.6-4.2c-5.94-4.45-14.4-.22-14.4 7.2"/></svg>')
WEB_SVG = (f'<svg class="lg" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="{C["b"]}"/><g fill="none" stroke="{C["c"]}" stroke-width="1.6">'
           '<circle cx="16" cy="16" r="9"/><ellipse cx="16" cy="16" rx="4" ry="9"/><path d="M7 16h18M8.5 11.5h15M8.5 20.5h15"/></g></svg>')
AND_SVG = ('<svg class="lg" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#3ddc84"/>'
           '<g fill="#073042"><path d="M9.5 19.5a6.5 6.5 0 0 1 13 0z"/><rect x="9.5" y="20.5" width="13" height="6" rx="1.5"/></g>'
           '<g stroke="#073042" stroke-width="1.4" stroke-linecap="round"><path d="M11.5 13.5l1.4 2.4M20.5 13.5l-1.4 2.4"/></g>'
           '<g fill="#3ddc84"><circle cx="13.3" cy="17.6" r=".9"/><circle cx="18.7" cy="17.6" r=".9"/></g></svg>')

SCRIBBLE = ('<svg class="scr" viewBox="0 0 520 90" aria-hidden="true"><path pathLength="1" d="M6,62 C70,30 120,78 190,52 S300,14 350,40 '
            'C376,54 340,74 318,58 C300,44 360,26 410,34 C450,40 470,22 514,18" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>')

DISHES = [('Курутоб', 'Қурутоб', KUR2, 'Лепёшка, курут и свежие овощи — главное блюдо Таджикистана'),
          ('Плов', 'Оши палав', un(IMG['plov'], 600, 600), 'Рис, морковь, мясо — на свадьбу, туй и праздник'),
          ('Манты', 'Манту', un(IMG['manty'], 600, 600), 'Сочные, на пару, с луком и мясом'),
          ('Самбуса', 'Самбӯса', un(IMG['samsa'], 600, 600), 'Хрустящее тесто, мясо и лук'),
          ('Шурпа', 'Шӯрбо', un(IMG['shurpa'], 600, 600), 'Густой суп с бараниной и овощами'),
          ('Шашлык', 'Кабоб', un(IMG['kabob'], 600, 600), 'На углях, для гостей во дворе')]

HERO_PLATES = [('Плов', 'Оши палав', un(IMG['plov'], 700, 700)), ('Курутоб', 'Қурутоб', KUR2),
               ('Манты', 'Манту', un(IMG['manty'], 700, 700)), ('Самбуса', 'Самбӯса', un(IMG['samsa'], 700, 700)),
               ('Шурпа', 'Шӯрбо', un(IMG['shurpa'], 700, 700)), ('Шашлык', 'Кабоб', un(IMG['kabob'], 700, 700))]

hero_imgs = ''.join(f'<img src="{u}" alt="{n}" data-n="{n}" data-t="{t}"{" class=on" if k == 0 else " loading=lazy"}>'
                    for k, (n, t, u) in enumerate(HERO_PLATES))

dish_cards = ''.join(
    f'<figure class="dish rv" style="--rot:{R.choice([-4,-3,-2,2,3,4])}deg;--d:{k*80}ms"><div class="plate"><img loading="lazy" src="{u}" alt="{n}"></div>'
    f'<figcaption><span class="ov">{n}</span><i>{t}</i><small>{d}</small></figcaption></figure>'
    for k, (n, t, u, d) in enumerate(DISHES))

CSS = r'''
#osz{--suz:url("@SUZ@");--grain:url("@GRAIN@");--b:#6b1424;--b2:#4a0d18;--r:#b8242f;--c:#f4e7cf;--p:#ead9b8;--g:#d9a441;--t:#1d5c55;--ink:#2b0b12;
 position:relative;overflow:hidden;background:var(--b2);color:var(--c);font-family:'Montserrat',system-ui,-apple-system,'Segoe UI',sans-serif;font-size:16px;line-height:1.5;-webkit-font-smoothing:antialiased}
#osz *,#osz *::before,#osz *::after{box-sizing:border-box;margin:0;padding:0}
#osz a{color:inherit;text-decoration:none}
#osz img{display:block;max-width:none}
#osz .bgz,#osz .dast .bgz2,#osz .rug .fld::before{-webkit-mask:var(--suz) 0 0/240px 240px;mask:var(--suz) 0 0/240px 240px}
#osz .bgz{position:absolute;top:0;left:0;right:0;bottom:0;background:var(--c);opacity:.10;pointer-events:none}
#osz .grain,#osz .card::after{content:"";position:absolute;top:0;left:0;right:0;bottom:0;background:var(--grain);opacity:.35;mix-blend-mode:multiply;pointer-events:none}
#osz .wrap{position:relative;max-width:1140px;margin:0 auto;padding:34px 18px 40px;display:flex;flex-direction:column;gap:34px}
#osz .card{position:relative;background:var(--b);border-radius:3px;box-shadow:0 2px 0 rgba(255,255,255,.04) inset,0 22px 50px rgba(0,0,0,.5);overflow:hidden}
#osz .card>*{position:relative;z-index:1}
#osz .card::after{z-index:2;opacity:.28}
#osz .yes{font-family:'Yeseva One',Georgia,serif;font-weight:400;letter-spacing:.01em;line-height:1.02}
#osz .cor{font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-weight:600}
#osz .ghost{position:absolute;font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-weight:700;color:transparent;-webkit-text-stroke:1.2px rgba(244,231,207,.16);white-space:nowrap;pointer-events:none;line-height:.9;z-index:0!important}
#osz .ov{position:relative;display:inline-block;padding:.28em .9em}
#osz .ov::before,#osz .ov::after{content:"";position:absolute;top:-2px;left:-6px;right:-6px;bottom:-2px;border:1.6px solid currentColor;border-radius:50%;transform:rotate(-3deg);opacity:.9}
#osz .ov::after{top:2px;left:-2px;right:-10px;bottom:-4px;transform:rotate(2deg);opacity:.55}
#osz .tA{clip-path:@tA@}#osz .tB{clip-path:@tB@}#osz .tC{clip-path:@tC@}#osz .tD{clip-path:@tD@}#osz .tE{clip-path:@tE@}#osz .tF{clip-path:@tF@}#osz .tG{clip-path:@tG@}
#osz .rim{background:var(--c);padding:7px}
#osz .sh{filter:drop-shadow(0 10px 14px rgba(0,0,0,.45))}
#osz .bw{filter:grayscale(1) contrast(1.08) brightness(.96) sepia(.12)}
#osz .band{height:56px;background:url("@BAND@") 0 0/48px 56px repeat-x}
#osz .ikat{background:url("@IKAT@") 0 0/120px 200px}
#osz .scr{position:absolute;color:var(--c);opacity:.85;pointer-events:none}
#osz .scr path{stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset 2.2s ease}
#osz .in .scr path,#osz .scr.in path{stroke-dashoffset:0}
#osz .btn{display:inline-flex;align-items:center;gap:.6em;padding:15px 26px;border-radius:40px;font-weight:700;font-size:15px;transition:transform .2s,box-shadow .2s,background .2s}
#osz .btn.pri{background:var(--c);color:var(--b);box-shadow:0 8px 0 rgba(0,0,0,.25)}
#osz .btn.sec{border:1.6px solid rgba(244,231,207,.6)}
#osz .btn:hover{transform:translateY(-2px)}
#osz .btn.sec:hover{background:rgba(244,231,207,.1)}
#osz .rv{opacity:0;transform:translateY(26px) rotate(var(--rot,0deg));transition:opacity .8s ease var(--d,0ms),transform .8s cubic-bezier(.2,.8,.2,1) var(--d,0ms)}
#osz .rv.in{opacity:1;transform:translateY(0) rotate(var(--rot,0deg))}
/* HERO */
#osz .hero{display:grid;grid-template-columns:1fr 1.08fr;min-height:640px}
#osz .hero .txt{padding:46px 10px 46px 50px;display:flex;flex-direction:column;justify-content:center;gap:18px;z-index:3}
#osz .brand{display:flex;align-items:center;gap:12px}
#osz .brand img{width:58px;height:58px;border-radius:50%;border:3px solid var(--c);background:var(--c);box-shadow:0 6px 14px rgba(0,0,0,.35)}
#osz .brand b{font-family:'Yeseva One',Georgia,serif;font-weight:400;font-size:30px;letter-spacing:.02em}
#osz .brand b span{color:var(--g)}
#osz .kick{font-size:23px;color:var(--g)}
#osz .hero h1{font-size:60px;font-weight:400}
#osz .hero h1 .cor{display:block;font-size:.82em;color:var(--p);margin-top:.1em;font-weight:600}
#osz .hero p{max-width:470px;font-size:16px;color:rgba(244,231,207,.86)}
#osz .hero p.tj{font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-size:21px;color:var(--p)}
#osz .cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:4px}
#osz .facts{display:flex;gap:26px;margin-top:8px;flex-wrap:wrap}
#osz .facts div{display:flex;flex-direction:column;line-height:1.1}
#osz .facts b{font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-size:44px;color:var(--g);font-weight:700}
#osz .facts span{font-size:12.5px;letter-spacing:.04em;text-transform:uppercase;opacity:.75;max-width:120px}
#osz .col{position:relative;min-height:560px}
#osz .col .band{position:absolute;top:30px;left:-14%;width:128%;transform:rotate(-5deg);z-index:2}
#osz .col .band.b2{top:auto;bottom:196px;left:-2%;width:62%;transform:rotate(5deg);height:56px;z-index:3}
#osz .ph{position:absolute;overflow:hidden}
#osz .ph img{width:100%;height:100%;object-fit:cover}
#osz .col .p1{left:2%;top:96px;width:50%;height:250px;transform:rotate(-3deg);z-index:1}
#osz .col .p2{left:10%;bottom:20px;width:54%;height:190px;transform:rotate(2.5deg);z-index:2}
#osz .col .med{position:absolute;width:440px;right:-150px;bottom:-190px;z-index:0;animation:ospin 120s linear infinite}
#osz .big{position:absolute;right:-30px;top:120px;width:400px;height:400px;z-index:3}
#osz .big .pl{position:absolute;top:0;left:0;right:0;bottom:0;border-radius:50%;background:var(--c);padding:10px;box-shadow:0 22px 40px rgba(0,0,0,.55)}
#osz .big .pl div{position:relative;width:100%;height:100%;border-radius:50%;overflow:hidden}
#osz .big img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.08) rotate(-8deg);transition:opacity .9s ease,transform 2.6s ease}
#osz .big img.on{opacity:1;transform:scale(1) rotate(0)}
#osz .big .lbl{position:absolute;left:-40px;bottom:26px;background:var(--b);color:var(--c);padding:10px 18px;border-radius:40px;box-shadow:0 8px 18px rgba(0,0,0,.4);text-align:center;transform:rotate(-6deg);z-index:4}
#osz .big .lbl b{display:block;font-family:'Yeseva One',Georgia,serif;font-weight:400;font-size:24px;line-height:1.1}
#osz .big .lbl i{font-family:'Cormorant Garamond',Georgia,serif;font-size:18px;color:var(--g)}
#osz .stamp{position:absolute;right:26px;top:70px;width:118px;height:118px;z-index:4;animation:ospin 40s linear infinite;filter:drop-shadow(0 6px 10px rgba(0,0,0,.4))}
#osz .stamp text{font:700 13.5px 'Montserrat',sans-serif;letter-spacing:3px;fill:var(--c)}
#osz .col .scr{left:4%;bottom:12px;width:300px;z-index:5}
@keyframes ospin{to{transform:rotate(360deg)}}
/* STEPS */
#osz .steps{display:grid;grid-template-columns:1fr 1.15fr;padding:56px 50px 0;gap:0}
#osz .steps .l{padding-right:40px;border-right:1.4px solid rgba(244,231,207,.35);padding-bottom:40px}
#osz .steps h2{font-size:66px;line-height:.95}
#osz .steps .l .sub{font-size:25px;color:var(--g);margin:18px 0 10px}
#osz .steps .l p{color:rgba(244,231,207,.82);max-width:380px}
#osz .steps .r{padding-left:44px;padding-bottom:40px}
#osz .steps .r .k{font-size:30px;margin-bottom:12px;color:var(--p)}
#osz .stp{display:flex;align-items:flex-start;gap:18px;margin:16px 0}
#osz .stp:nth-child(3){margin-left:70px}
#osz .stp .n{font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-weight:700;font-size:92px;line-height:.75;color:rgba(244,231,207,.32);min-width:46px}
#osz .stp b{display:block;font-size:18px;margin-bottom:3px}
#osz .stp span{font-size:14.5px;color:rgba(244,231,207,.8)}
#osz .steps .gh1{left:22px;top:6px;font-size:150px}
#osz .ikstrip{grid-column:1/-1;height:150px;margin:0 -50px;position:relative}
#osz .ikstrip .ikat{position:absolute;top:0;left:0;right:0;bottom:0}
#osz .ikstrip .scr{right:6%;top:30px;width:420px;color:var(--c);z-index:3}
#osz .ikstrip .tag{position:absolute;left:50px;top:50%;transform:translateY(-50%) rotate(-3deg);background:var(--c);color:var(--b);padding:10px 22px;font-family:'Yeseva One',Georgia,serif;font-size:22px;box-shadow:0 10px 18px rgba(0,0,0,.35);z-index:3}
/* DASTARKHAN */
#osz .dast{background:var(--p);color:var(--ink);padding:56px 50px 60px}
#osz .dast .bgz2{position:absolute;top:0;left:0;right:0;bottom:0;background:var(--b);opacity:.13;z-index:0}
#osz .dast .hd{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-bottom:34px}
#osz .dast .k{font-size:28px;color:var(--r)}
#osz .dast h2{font-size:54px;color:var(--b)}
#osz .dast .hd p{max-width:360px;font-size:15px;color:#5a2a2a}
#osz .grid{display:grid;grid-template-columns:repeat(3,1fr);gap:40px 30px}
#osz .dish{text-align:center}
#osz .dish .plate{width:78%;aspect-ratio:1/1;margin:0 auto;border-radius:50%;background:#fff;padding:9px;box-shadow:0 16px 28px rgba(60,10,20,.35);transition:transform .5s}
#osz .dish:hover .plate{transform:rotate(12deg) scale(1.04)}
#osz .dish .plate img{width:100%;height:100%;object-fit:cover;border-radius:50%}
#osz .dish figcaption{margin-top:18px;display:flex;flex-direction:column;align-items:center;gap:4px}
#osz .dish .ov{font-family:'Yeseva One',Georgia,serif;font-size:24px;color:var(--b)}
#osz .dish i{font-family:'Cormorant Garamond',Georgia,serif;font-size:20px;color:var(--r);font-weight:600}
#osz .dish small{font-size:13.5px;color:#5a2a2a;max-width:240px}
#osz .dast .band{position:absolute;left:0;right:0;height:56px;z-index:1}
#osz .dast .band.t{top:-26px;filter:hue-rotate(0)}
/* FOR WHOM */
#osz .who{display:grid;grid-template-columns:.9fr 1.1fr;min-height:560px}
#osz .who .pic{position:relative}
#osz .who .pic .p0{top:0;left:0;right:0;bottom:0}
#osz .who .pic .p3{position:absolute;right:-60px;bottom:40px;width:220px;height:300px;z-index:3;transform:rotate(4deg)}
#osz .who .pic .p3 img{mix-blend-mode:multiply}
#osz .who .pic .p3 .rim{height:100%;background:#efe3cd}
#osz .who .txt{padding:50px 50px 50px 90px;position:relative}
#osz .who h2{font-size:56px;line-height:1}
#osz .who .gh2{right:-20px;top:10px;font-size:130px;text-align:right}
#osz .who .gr{margin-top:28px;display:grid;grid-template-columns:1fr 1fr;gap:28px 26px}
#osz .who .gr>div{display:flex;flex-direction:column;gap:12px}
#osz .who .ov{align-self:flex-start;font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-weight:700;font-size:24px;color:var(--g);margin-bottom:6px}
#osz .who ul{list-style:none;display:flex;flex-direction:column;gap:9px}
#osz .who li{font-size:14.5px;color:rgba(244,231,207,.88);padding-left:18px;position:relative}
#osz .who li::before{content:"✦";position:absolute;left:0;top:0;color:var(--g);font-size:11px}
#osz .who .lnk{margin-top:10px;font-weight:700;font-size:14.5px;color:var(--c);border-bottom:1.5px solid var(--g);align-self:flex-start;padding-bottom:2px}
/* MAP */
#osz .rug{background:url("@RUG@") 0 0/40px 40px;padding:22px;border-radius:3px;box-shadow:0 22px 50px rgba(0,0,0,.5);position:relative}
#osz .rug .fld{position:relative;background:#9e1a2b;overflow:hidden;box-shadow:0 0 0 6px var(--c),0 0 0 9px #1f2350}
#osz .rug .fld::before{content:"";position:absolute;top:0;left:0;right:0;bottom:0;background:var(--c);opacity:.2;-webkit-mask-size:190px 190px;mask-size:190px 190px}
#osz .rug .fld::after{content:"";position:absolute;top:0;left:0;right:0;bottom:0;background:var(--grain);opacity:.3;mix-blend-mode:multiply;pointer-events:none}
#osz .map{position:relative;z-index:1;min-height:560px;display:flex;align-items:center;justify-content:center;padding:40px 20px}
#osz .map svg.tj{width:min(760px,92%);height:auto;filter:drop-shadow(0 14px 18px rgba(0,0,0,.45))}
#osz .map .tt{position:absolute;left:50%;top:80%;transform:translate(-50%,-50%);font-size:76px;color:var(--b);white-space:nowrap;text-shadow:0 2px 0 rgba(244,231,207,.6);z-index:2;pointer-events:none}
#osz .map .som{position:absolute;right:3%;bottom:0;width:190px;height:280px;z-index:3;transform:rotate(3deg)}
#osz .map .som .rim{height:100%;background:#f2e6d2}
#osz .map .som img{width:100%;height:100%;object-fit:cover;mix-blend-mode:multiply}
#osz .map .pv{position:absolute;left:4%;bottom:7%;width:190px;height:190px;border-radius:50%;background:var(--c);padding:7px;box-shadow:0 16px 26px rgba(0,0,0,.5);z-index:3}
#osz .map .pv img{width:100%;height:100%;border-radius:50%;object-fit:cover}
#osz .map .kr{position:absolute;right:9%;top:7%;width:140px;height:140px;border-radius:50%;background:var(--c);padding:6px;box-shadow:0 14px 22px rgba(0,0,0,.5);z-index:3}
#osz .map .kr img{width:100%;height:100%;border-radius:50%;object-fit:cover}
#osz .map .cap{position:absolute;left:3%;top:6%;z-index:5;max-width:320px;background:rgba(74,13,24,.9);padding:14px 20px 16px;transform:rotate(-2deg);box-shadow:0 10px 20px rgba(0,0,0,.35);border-left:4px solid var(--g)}
#osz .map .cap .cor{font-size:30px;color:var(--c);line-height:1.1}
#osz .map .cap p{font-size:14.5px;color:rgba(244,231,207,.88);margin-top:8px}
#osz .flag{width:54px;height:27px;box-shadow:0 3px 6px rgba(0,0,0,.4)}
#osz .pin{position:absolute;z-index:4;display:flex;align-items:flex-end;gap:6px;pointer-events:none}
#osz .pin .pole{width:2px;height:46px;background:#3b2a1a}
#osz .pin .fl{position:absolute;left:2px;top:0;animation:owave 3s ease-in-out infinite;transform-origin:left center}
#osz .pin .dot{position:absolute;left:-6px;bottom:-6px;width:14px;height:14px;border-radius:50%;background:var(--g);box-shadow:0 0 0 4px rgba(217,164,65,.35);animation:opulse 2s infinite}
#osz .pin .nm{position:absolute;left:12px;bottom:-30px;background:var(--b);color:var(--c);font-weight:700;font-size:13px;padding:3px 10px;border-radius:20px;white-space:nowrap}
@keyframes owave{50%{transform:skewY(-4deg) scaleX(.94)}}
@keyframes opulse{50%{box-shadow:0 0 0 10px rgba(217,164,65,0)}}
/* THANKS */
#osz .thx{min-height:520px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:60px 24px;gap:14px;position:relative;z-index:1}
#osz .thx .med{position:absolute;width:560px;left:50%;top:50%;margin:-280px 0 0 -280px;opacity:.16;z-index:-1;animation:ospin 160s linear infinite}
#osz .thx h2{font-size:104px;color:var(--c);text-shadow:0 6px 0 rgba(0,0,0,.25)}
#osz .thx .sub{font-size:28px;color:var(--c)}
#osz .thx p{max-width:520px;color:rgba(244,231,207,.9);font-size:15.5px}
#osz .cts{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:18px;width:100%;max-width:900px}
#osz .ct{display:flex;flex-direction:column;align-items:center;gap:8px;background:var(--c);color:var(--ink);padding:18px 12px 16px;transition:transform .25s;box-shadow:0 10px 18px rgba(0,0,0,.35)}
#osz .ct:nth-child(odd){transform:rotate(-2deg)}#osz .ct:nth-child(even){transform:rotate(2deg)}
#osz .ct:hover{transform:translateY(-4px) rotate(0)}
#osz .ct .lg{width:42px;height:42px}
#osz .ct b{font-size:15px}
#osz .ct span{font-size:12.5px;color:#6b3a3a;word-break:break-word}
#osz .foot{display:flex;justify-content:center;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:rgba(244,231,207,.65);padding:4px 0 0}
#osz .foot a{border-bottom:1px solid rgba(244,231,207,.3)}
#osz .pill{align-self:center;display:inline-flex;align-items:center;gap:12px;background:var(--c);color:var(--b);border-radius:60px;padding:10px 26px 10px 12px;font-family:'Cormorant Garamond',Georgia,serif;font-style:italic;font-weight:700;font-size:26px;box-shadow:0 10px 22px rgba(0,0,0,.4)}
#osz .pill .lg{width:40px;height:40px}
/* MOBILE */
@media (max-width:900px){
 #osz .hero h1{font-size:52px}
 #osz .big{width:330px;height:330px}
}
@media (max-width:760px){
 #osz .wrap{padding:16px 10px 28px;gap:22px}
 #osz .hero{grid-template-columns:1fr;min-height:0}
 #osz .hero .txt{padding:30px 22px 8px;gap:14px}
 #osz .hero h1{font-size:42px}
 #osz .kick{font-size:19px}
 #osz .facts{gap:18px}#osz .facts b{font-size:34px}
 #osz .col{min-height:430px;margin-top:6px}
 #osz .col .band{top:6px}
 #osz .col .p1{top:62px;width:58%;height:170px;left:3%}
 #osz .col .p2{width:56%;height:130px;bottom:14px;left:6%}
 #osz .big{width:240px;height:240px;right:-14px;top:110px}
 #osz .big .lbl{left:-26px;bottom:6px;padding:7px 14px}#osz .big .lbl b{font-size:19px}#osz .big .lbl i{font-size:15px}
 #osz .stamp{width:84px;height:84px;right:10px;top:52px}
 #osz .col .scr{width:200px;bottom:4px}
 #osz .col .band.b2{bottom:150px;width:66%}
 #osz .col .med{width:300px;right:-110px;bottom:-130px}
 #osz .steps{grid-template-columns:1fr;padding:34px 22px 0}
 #osz .steps .l{border-right:0;border-bottom:1.4px solid rgba(244,231,207,.35);padding:0 0 22px}
 #osz .steps h2{font-size:46px}
 #osz .steps .gh1{font-size:92px}
 #osz .steps .r{padding:18px 0 26px}
 #osz .stp:nth-child(3){margin-left:30px}
 #osz .stp .n{font-size:70px}
 #osz .ikstrip{margin:0 -22px;height:120px}
 #osz .ikstrip .tag{left:22px;font-size:18px}
 #osz .ikstrip .scr{width:260px;right:-10px}
 #osz .dast{padding:40px 18px 44px}
 #osz .dast h2{font-size:36px}
 #osz .grid{grid-template-columns:1fr 1fr;gap:30px 14px}
 #osz .dish .plate{width:92%}
 #osz .dish .ov{font-size:19px}#osz .dish i{font-size:17px}#osz .dish small{font-size:12.5px}
 #osz .who{grid-template-columns:1fr}
 #osz .who .pic{height:300px}
 #osz .who .pic .p3{width:130px;height:176px;right:14px;bottom:-46px}
 #osz .who .txt{padding:58px 22px 34px}
 #osz .who h2{font-size:40px}
 #osz .who .gh2{font-size:84px}
 #osz .who .gr{grid-template-columns:1fr}
 #osz .rug{padding:12px}
 #osz .map{min-height:0;flex-direction:column;padding:26px 12px 20px}
 #osz .map .cap{position:relative;left:auto;top:auto;max-width:none;text-align:center;margin-bottom:12px;transform:none;border-left:0}
 #osz .map .cap .cor{font-size:25px}
 #osz .map .mw{position:relative;width:100%}
 #osz .map svg.tj{width:100%}
 #osz .map .mw{margin-bottom:54px}
 #osz .map .tt{top:auto;bottom:-50px;transform:translateX(-50%);font-size:38px;text-shadow:none;color:var(--c)}
 #osz .map .som{position:relative;right:auto;bottom:auto;width:140px;height:190px;margin:6px 0 0 8%;align-self:flex-start}
 #osz .map .pv{width:120px;height:120px;left:auto;right:7%;bottom:34px}
 #osz .map .kr{display:none}
 #osz .thx{padding:44px 16px;min-height:0}
 #osz .thx h2{font-size:58px}
 #osz .thx .sub{font-size:22px}
 #osz .thx .med{width:380px;margin:-190px 0 0 -190px}
 #osz .cts{grid-template-columns:1fr 1fr}
 #osz .pill{font-size:20px;padding:8px 18px 8px 10px}
}
@media (prefers-reduced-motion:reduce){#osz *{animation:none!important;transition:none!important}#osz .rv{opacity:1;transform:none}}
'''

css = CSS
for k, v in dict(SUZ=SUZ, GRAIN=GRAIN, BAND=BAND, IKAT=IKAT, RUG=RUG, **TORN).items():
    css = css.replace('@' + k + '@', v)

STAMP = ('<svg class="stamp" viewBox="0 0 120 120" aria-hidden="true"><defs><path id="ozs" d="M60,60 m-44,0 a44,44 0 1,1 88,0 a44,44 0 1,1 -88,0"/></defs>'
         f'<circle cx="60" cy="60" r="58" fill="{C["r"]}"/><circle cx="60" cy="60" r="31" fill="{C["c"]}"/>'
         f'<text><textPath href="#ozs">OSHPAZ.TJ ✦ ОШПАЗ ✦ ПОВАР ✦</textPath></text>'
         f'<g transform="translate(60 60)" fill="{C["r"]}">' + ''.join(f'<ellipse cx="0" cy="-15" rx="4.5" ry="10" transform="rotate({k*45})"/>' for k in range(8))
         + f'<circle r="5" fill="{C["g"]}"/></g></svg>')

# точка Душанбе на карте 600x431
DX, DY = 111.0, 245.3
MAP_SVG = (f'<svg class="tj" viewBox="-10 -10 620 451" aria-label="Карта Таджикистана"><defs><path id="oszTj" d="{TJ}"/></defs><use href="#oszTj" fill="{C["c"]}" stroke="#1f2350" stroke-width="3" stroke-linejoin="round"/>'
           f'<use href="#oszTj" fill="none" stroke="{C["r"]}" stroke-width="1.2" stroke-dasharray="4 5" transform="translate(300 215.5) scale(.965) translate(-300 -215.5)"/></svg>')

HTML = f'''<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Yeseva+One&family=Cormorant+Garamond:ital,wght@1,600;1,700&family=Montserrat:wght@400;500;700&display=swap&subset=cyrillic-ext" rel="stylesheet">
<style>{css}</style>
<div id="osz">
{medallion_symbol()}
<div class="bgz"></div>
<div class="wrap">

<section class="card hero" aria-label="oshpaz.tj">
 <div class="txt">
  <a class="brand" href="{SITE}"><img src="{LOGO}" alt="Логотип Oshpaz" width="58" height="58"><b>Oshpaz<span>.tj</span></b></a>
  <div class="kick cor">Ошпази шахсӣ · Тоҷикистон</div>
  <h1 class="yes">Личный повар<span class="cor">у вас дома</span></h1>
  <p>Плов на свадьбу, курутоб на выходные, шашлык для гостей. Выберите повара, назовите дату — и он приготовит у вас на кухне.</p>
  <p class="tj">Ошпази шахсӣ дар хонаи шумо — интихоб кунед, ошпаз меояд.</p>
  <div class="cta"><a class="btn pri" href="{SITE}">Заказать повара →</a><a class="btn sec" href="{APK}">Скачать приложение</a></div>
  <div class="facts"><div><b>3</b><span>языка: RU · TJ · EN</span></div><div><b>24/7</b><span>заявки онлайн</span></div><div><b>0</b><span>звонков и посредников</span></div></div>
 </div>
 <div class="col" aria-hidden="true">
  {medallion_svg()}
  <div class="band tC"></div>
  <div class="ph p1 sh"><div class="rim tA" style="height:100%"><div class="tA" style="height:100%;overflow:hidden"><img class="bw" src="{un(IMG['hisor'], 900, 640)}" alt=""></div></div></div>
  <div class="ph p2 sh"><div class="rim tB" style="height:100%"><div class="tB" style="height:100%;overflow:hidden"><img src="{un(IMG['lake'], 900, 520)}" alt=""></div></div></div>
  <div class="band b2 tC"></div>
  {SCRIBBLE}
  {STAMP}
  <div class="big"><div class="pl"><div id="oszHs">{hero_imgs}</div></div><div class="lbl"><b id="oszN">Плов</b><i id="oszT">Оши палав</i></div></div>
 </div>
</section>

<section class="card steps rv" aria-label="Как это работает">
 <div class="ghost gh1">Тартиб</div>
 <div class="l">
  <h2 class="cor">Как это<br>работает</h2>
  <div class="sub cor">Три шага до вкусного ужина</div>
  <p>Без звонков и поиска по знакомым. Всё — в одном приложении: повар, дата, меню и чат.</p>
 </div>
 <div class="r">
  <div class="k cor">Се қадам</div>
  <div class="stp"><div class="n">1</div><div><b>Выберите повара</b><span>Меню, цена за час, опыт и отзывы. Укажите дату, время и сколько будет гостей.</span></div></div>
  <div class="stp"><div class="n">2</div><div><b>Повар подтверждает</b><span>Он принимает заявку, вы общаетесь в чате. Скоро — онлайн-оплата картами Корти Милли и Алиф.</span></div></div>
  <div class="stp"><div class="n">3</div><div><b>Готовит у вас дома</b><span>Повар приезжает и готовит на вашей кухне. Вы отдыхаете с гостями, а потом оставляете отзыв.</span></div></div>
 </div>
 <div class="ikstrip" aria-hidden="true"><div class="ikat tF"></div><div class="tag">Атлас · адрас</div>{SCRIBBLE}</div>
</section>

<section class="card dast" aria-label="Меню">
 <div class="bgz2"></div>
 <div class="hd rv">
  <div><div class="k cor">Дастархони тоҷикӣ</div><h2 class="yes">Таджикская кухня,<br>как дома у мамы</h2></div>
  <p>Классика таджикского дастархана. Меню и цену каждый повар указывает в своём профиле.</p>
 </div>
 <div class="grid">{dish_cards}</div>
</section>

<section class="card who" aria-label="Для гостей и поваров">
 <div class="pic">
  <div class="ph p0 tD"><img class="bw" loading="lazy" src="{un(IMG['hisor2'], 900, 1100)}" alt="Крепость Гиссар"></div>
  <div class="ph p3 sh"><div class="rim tG"><img loading="lazy" src="{KUR}" alt="Курутоб"></div></div>
 </div>
 <div class="txt rv">
  <div class="ghost gh2">Барои<br>шумо</div>
  <h2 class="cor">Для гостей<br>и для поваров</h2>
  <div class="gr">
   <div><span class="ov">Для гостей</span><ul><li>Только проверенные повара</li><li>Цена известна заранее: работа и продукты</li><li>Чат с поваром прямо в приложении</li><li>Русский, таджикский и английский</li></ul><a class="lnk" href="{SITE}">Найти повара →</a></div>
   <div><span class="ov">Для поваров</span><ul><li>Сами ставите цену за час и свободные дни</li><li>Заявки приходят уведомлением на телефон</li><li>Понятные дата, время и число гостей</li><li>Ваш номер не виден клиентам</li></ul><a class="lnk" href="{SITE}">Стать поваром →</a></div>
  </div>
 </div>
</section>

<section class="rug rv" aria-label="Таджикистан">
 <div class="fld"><div class="map">
  <div class="cap"><div class="cor">Личный повар<br>в Таджикистане</div><p>Мы из Душанбе. Повар приходит к вам и готовит таджикскую кухню на вашей кухне.</p></div>
  <div class="mw" style="position:relative;display:flex;justify-content:center;width:min(760px,92%)">
   {MAP_SVG}
   <div class="tt yes">ТОҶИКИСТОН</div>
   <div class="pin" style="left:{f((DX+10)/620*100)}%;top:calc({f((DY+10)/451*100)}% - 46px)"><div class="pole"></div><div class="fl">{flag()}</div><div class="dot"></div><div class="nm">Душанбе</div></div>
  </div>
  <div class="som sh"><div class="rim tE"><img loading="lazy" src="{un(IMG['somoni'], 500, 720)}" alt="Памятник Исмоилу Сомони, Душанбе"></div></div>
  <div class="pv"><img loading="lazy" src="{un(IMG['plov'], 400, 400)}" alt="Плов"></div>
  <div class="kr"><img loading="lazy" src="{KUR2}" alt="Курутоб"></div>
 </div></div>
</section>

<section class="rug" aria-label="Контакты" id="contacts">
 <div class="fld"><div class="thx">
  {medallion_svg()}
  <h2 class="yes rv">Ташаккур!</h2>
  <div class="sub cor rv">Напишите нам — ответим быстро</div>
  <p class="rv">Вопросы, сотрудничество, хотите стать поваром или подключить своё кафе — пишите в WhatsApp или на почту.</p>
  <div class="cts">
   <a class="ct" href="{WA}" target="_blank" rel="noopener">{WA_SVG}<b>WhatsApp</b><span>+992 93 393 39 02</span></a>
   <a class="ct" href="{MAIL}">{GM_SVG}<b>Gmail</b><span>mirzo6049@gmail.com</span></a>
   <a class="ct" href="{SITE}">{WEB_SVG}<b>Сайт и заказ</b><span>oshpaz.pages.dev</span></a>
   <a class="ct" href="{APK}">{AND_SVG}<b>Android</b><span>Скачать приложение</span></a>
  </div>
 </div></div>
</section>

<a class="pill" href="{WA}" target="_blank" rel="noopener">{WA_SVG}+992 93 393 39 02</a>
<div class="foot"><span>© 2026 oshpaz.tj · Душанбе, Таджикистан</span><a href="https://oshpaz.pages.dev/privacy.html">Конфиденциальность</a><a href="https://oshpaz.pages.dev/terms.html">Условия</a></div>

</div>
</div>
<script>(function(){{var r=document.getElementById('osz');if(!r)return;
var els=r.querySelectorAll('.rv,.steps,.ikstrip,.col');
if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target)}}}})}},{{threshold:.15}});els.forEach(function(e){{io.observe(e)}})}}else{{els.forEach(function(e){{e.classList.add('in')}})}}
var hs=document.getElementById('oszHs');if(!hs)return;var im=hs.querySelectorAll('img'),n=document.getElementById('oszN'),t=document.getElementById('oszT'),i=0;
im.forEach(function(x){{x.onerror=function(){{x.dataset.bad=1}}}});
if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
setInterval(function(){{if(document.hidden)return;var k=i;do{{k=(k+1)%im.length}}while(im[k].dataset.bad&&k!==i);if(k===i)return;
im[i].classList.remove('on');im[k].classList.add('on');if(im[k].loading)im[k].loading='eager';var kk=k;setTimeout(function(){{n.textContent=im[kk].dataset.n;t.textContent=im[kk].dataset.t}},450);i=k}},2200)}})();</script>
'''

open(f'{OUT}/oshpaz-collage.html', 'w').write(HTML)
open(f'{OUT}/collage-preview.html', 'w').write('<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                                               '<title>oshpaz.tj — личный повар в Таджикистане</title><meta name="robots" content="noindex"><style>body{margin:0}</style></head><body>' + HTML + '</body></html>')
ABOUT_HEAD = ('<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>oshpaz.tj — личный повар в Таджикистане</title>'
    '<meta name="description" content="Личный повар таджикской кухни у вас дома: плов, курутоб, манты, самбуса, шурпа, шашлык. Выберите повара и дату — он приготовит у вас на кухне.">'
    '<link rel="canonical" href="https://oshpaz.pages.dev/about"><meta name="theme-color" content="#4a0d18">'
    '<link rel="icon" href="/icons/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">'
    '<meta property="og:type" content="website"><meta property="og:url" content="https://oshpaz.pages.dev/about">'
    '<meta property="og:title" content="oshpaz.tj — личный повар в Таджикистане">'
    '<meta property="og:description" content="Таджикская кухня у вас дома: выберите повара, назовите дату — он приготовит у вас на кухне.">'
    '<meta property="og:image" content="https://oshpaz.pages.dev/icons/feature-graphic-1024x500.png">'
    '<style>html,body{margin:0;background:#4a0d18}</style></head><body>')
ROOT = os.path.join(OUT, '..')
# /about is no longer made here, see tools/build_about.py
# open(os.path.join(ROOT, 'about.html'), 'w').write(ABOUT_HEAD + HTML.replace('?source=tilda', '?source=about') + '</body></html>')
print(len(HTML))
