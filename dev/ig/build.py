#!/usr/bin/env python3
"""Oshpaz Instagram launch set: 6 posts, 10 slides, 1080x1350 (rendered at 2x and downsampled)."""
import math, os, random, sys
import qrcode

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, 'slides'); os.makedirs(OUT, exist_ok=True)

C = dict(bd='#4B0F1C', b='#6E1626', b2='#5C1220', cr='#F4EADB', iv='#FBF6EE', g='#C8A15A', g2='#B08A44',
         ink='#22090F', sf='#E3B23C', tl='#1F5C57')

# ---------- ornaments ----------
def f(x): return ('%.2f' % x).rstrip('0').rstrip('.')

def almond(cx, cy, l, w, rot):
    # pointed leaf / almond shape along y axis, centred at cx,cy
    return (f'<path d="M0,{f(-l/2)} C{f(w)},{f(-l/4)} {f(w)},{f(l/4)} 0,{f(l/2)} C{f(-w)},{f(l/4)} {f(-w)},{f(-l/4)} 0,{f(-l/2)}Z" '
            f'transform="translate({f(cx)} {f(cy)}) rotate({f(rot)})"/>')

def medallion(R=100, sw=1.1, color=None, fill=None):
    """Line-drawn suzani medallion in a 2R x 2R box centred at 0,0."""
    col = color or C['g']
    s = [f'<g fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">']
    s.append(f'<circle r="{f(R)}"/><circle r="{f(R*.93)}"/>')
    # outer ring of 32 small leaves
    for k in range(32):
        a = k * 360 / 32
        x, y = R*.965*math.sin(math.radians(a)), -R*.965*math.cos(math.radians(a))
    for k in range(24):
        a = k * 15
        r = R * .84
        x, y = r*math.sin(math.radians(a)), -r*math.cos(math.radians(a))
        s.append(almond(x, y, R*.13, R*.035, a))
    s.append(f'<circle r="{f(R*.74)}" stroke-dasharray="{f(R*.012)} {f(R*.045)}"/>')
    # 12 big petals with inner vein
    for k in range(12):
        a = k * 30
        r = R * .52
        x, y = r*math.sin(math.radians(a)), -r*math.cos(math.radians(a))
        s.append(almond(x, y, R*.36, R*.1, a))
        s.append(almond(x, y, R*.2, R*.035, a))
    # small buds between petals
    for k in range(12):
        a = k * 30 + 15
        r = R * .62
        x, y = r*math.sin(math.radians(a)), -r*math.cos(math.radians(a))
        s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R*.028)}"/>')
    s.append(f'<circle r="{f(R*.3)}"/>')
    for k in range(8):
        a = k * 45
        r = R * .19
        x, y = r*math.sin(math.radians(a)), -r*math.cos(math.radians(a))
        s.append(almond(x, y, R*.16, R*.055, a))
    s.append(f'<circle r="{f(R*.06)}"/>')
    s.append('</g>')
    if fill:
        s.insert(0, f'<circle r="{f(R)}" fill="{fill}"/>')
    return ''.join(s)

def medallion_svg(size, sw=1.1, color=None, op=1, cls='', style=''):
    R = 100
    return (f'<svg class="{cls}" style="{style}" width="{size}" height="{size}" viewBox="-102 -102 204 204" aria-hidden="true">'
            f'<g opacity="{op}">{medallion(R, sw, color)}</g></svg>')

def ikat_band(w, h, seed=4):
    """Refined ikat (adras) strip: diamond chain with feathered edges."""
    rr = random.Random(seed)
    unit = h * 1.15
    n = int(w / unit) + 2
    parts = [f'<rect width="{w}" height="{h}" fill="{C["b"]}"/>']
    for i in range(n):
        cx = i * unit + unit / 2
        for (scale, col) in [(1.0, C['sf']), (.72, C['cr']), (.46, C['tl']), (.2, C['bd'])]:
            hw, hh = unit * .5 * scale, h * .5 * scale
            pts = []
            steps = 10
            for k in range(steps + 1):  # left half, stair-stepped edge
                t = k / steps
                y = -hh + 2 * hh * t
                xw = hw * (1 - abs(1 - 2 * t))
                j = rr.uniform(-.06, .06) * unit * scale
                pts.append((cx - xw - j, h / 2 + y))
            for k in range(steps, -1, -1):
                t = k / steps
                y = -hh + 2 * hh * t
                xw = hw * (1 - abs(1 - 2 * t))
                j = rr.uniform(-.06, .06) * unit * scale
                pts.append((cx + xw + j, h / 2 + y))
            parts.append(f'<path fill="{col}" d="M' + 'L'.join(f'{f(x)},{f(y)}' for x, y in pts) + 'Z"/>')
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true"><defs><filter id="ik{seed}" x="-2%" y="0" width="104%" height="100%">'
            f'<feGaussianBlur stdDeviation="1.1 0.2"/></filter></defs><g filter="url(#ik{seed})">{"".join(parts)}</g>'
            f'<rect y="0" width="{w}" height="2" fill="{C["g"]}" opacity=".9"/><rect y="{h-2}" width="{w}" height="2" fill="{C["g"]}" opacity=".9"/></svg>')

def qr_svg(url, size, fg, bg='none'):
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    m = q.get_matrix(); n = len(m)
    rects = ''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>' for y in range(n) for x in range(n) if m[y][x])
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 {n} {n}" shape-rendering="crispEdges">'
            f'<rect width="{n}" height="{n}" fill="{bg}"/><g fill="{fg}">{rects}</g></svg>')

TJ = open(os.path.join(D, 'tj_outline.txt')).read()

ICONS = {
    'check': '<path d="M8 25.5 19 36 40 13"/><circle cx="24" cy="24" r="21"/>',
    'price': '<path d="M6 24 24 6h16v16L22 40Z"/><circle cx="32" cy="14" r="3"/>',
    'chat': '<path d="M7 10h34v22H22l-9 8v-8H7Z"/><path d="M15 19h18M15 25h11"/>',
    'lock': '<rect x="10" y="21" width="28" height="20" rx="3"/><path d="M16 21v-6a8 8 0 0 1 16 0v6"/><circle cx="24" cy="31" r="2.5"/>',
    'bell': '<path d="M12 33V22a12 12 0 0 1 24 0v11l3 4H9Z"/><path d="M20 41a4 4 0 0 0 8 0"/>',
    'globe': '<circle cx="24" cy="24" r="18"/><ellipse cx="24" cy="24" rx="8" ry="18"/><path d="M6 24h36M9 15h30M9 33h30"/>',
}
def icon(name, size=56, color=None):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" stroke="{color or C["g"]}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')

# ---------- base page ----------
BASE_CSS = """
@font-face{font-family:'Cormorant';src:url('../fonts/CormorantGaramond.ttf') format('truetype');font-weight:300 700;font-style:normal}
@font-face{font-family:'Cormorant';src:url('../fonts/CormorantGaramond-Italic.ttf') format('truetype');font-weight:300 700;font-style:italic}
@font-face{font-family:'Montserrat';src:url('../fonts/Montserrat.ttf') format('truetype');font-weight:100 900}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:'Montserrat',sans-serif;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision;font-feature-settings:'kern','liga'}
.s{position:relative;width:1080px;height:1350px;overflow:hidden}
.dark{background:%(b)s;color:%(cr)s}
.light{background:%(cr)s;color:%(ink)s}
.grain{position:absolute;inset:0;pointer-events:none;mix-blend-mode:multiply;opacity:.07;
 background-image:url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%%3E%%3Cfilter id='n'%%3E%%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/%%3E%%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .9 0'/%%3E%%3C/filter%%3E%%3Crect width='300' height='300' filter='url(%%23n)'/%%3E%%3C/svg%%3E")}
.dark .grain{opacity:.16}
.vig{position:absolute;inset:0;pointer-events:none;background:radial-gradient(120%% 90%% at 50%% 40%%,transparent 55%%,rgba(20,3,8,.35) 100%%)}
.serif{font-family:'Cormorant',serif;font-weight:500;letter-spacing:-.005em}
.it{font-family:'Cormorant',serif;font-style:italic;font-weight:500}
.lab{font-family:'Montserrat';font-weight:600;font-size:16px;letter-spacing:.28em;text-transform:uppercase}
.gold{color:%(g)s}
.bar{position:absolute;left:72px;right:72px;display:flex;justify-content:space-between;align-items:center}
.bar.top{top:64px}.bar.bot{bottom:60px}
.rule{height:1px;background:currentColor;opacity:.35}
.dia{display:flex;align-items:center;gap:18px;color:%(g)s}
.dia i{flex:1;height:1px;background:%(g)s;opacity:.8}
.dia b{width:9px;height:9px;transform:rotate(45deg);background:%(g)s;display:block}
.badge{border-radius:50%%;background:%(iv)s;display:flex;align-items:center;justify-content:center;overflow:hidden;box-shadow:0 0 0 1.5px %(g)s,0 0 0 8px rgba(200,161,90,.0)}
.badge img{width:86%%;height:auto;display:block;transform:translateY(2%%)}
.word{font-family:'Cormorant';font-weight:600;letter-spacing:.02em}
.word span{font-style:italic;color:%(g)s;font-weight:500}
""" % C

def page(body, cls):
    return f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body><div class="s {cls}">{body}<div class="grain"></div></div></body></html>'

def topbar(n, total, dark):
    col = C['cr'] if dark else C['ink']
    return (f'<div class="bar top" style="color:{col}"><div class="lab" style="opacity:.85">Oshpaz<span style="color:{C["g"]}">.</span>tj</div>'
            f'<div class="lab" style="opacity:.6;letter-spacing:.2em">{n:02d} / {total:02d}</div></div>')

def badge(size):
    return f'<div class="badge" style="width:{size}px;height:{size}px"><img src="../logo_badge_src.png" alt=""></div>'

SLIDES = {}

# ===== POST 1 · slide 1 — cover (light) =====
SLIDES['p1-1'] = page(f"""
{topbar(1,3,False)}
<div style="position:absolute;left:0;right:0;top:150px;display:flex;justify-content:center">
  <img src="../logo_keyed.png" style="width:470px;height:auto;display:block">
</div>
<div style="position:absolute;left:0;right:0;top:668px;text-align:center">
  <div class="lab gold" style="margin-bottom:30px">Ошпази шахсӣ · Тоҷикистон</div>
  <div class="serif" style="font-size:118px;line-height:.92;color:{C['bd']}">Личный повар</div>
  <div class="it" style="font-size:112px;line-height:1.02;color:{C['b']}">у вас дома</div>
  <div class="dia" style="width:300px;margin:40px auto 34px"><i></i><b></b><i></i></div>
  <div style="font-size:24px;line-height:1.5;color:{C['ink']};opacity:.82;max-width:640px;margin:0 auto">
    Таджикская кухня на вашей кухне: выберите повара и дату — остальное он возьмёт на себя.</div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0">{ikat_band(1080, 34, 1)}</div>
<div class="bar bot" style="bottom:72px;color:{C['ink']}"><div class="lab" style="opacity:.6">oshpaz.pages.dev</div><div class="lab" style="opacity:.6">Листайте →</div></div>
""", 'light')

# ===== POST 1 · slide 2 — how it works (dark) =====
steps = [('Выберите повара', 'Меню, цена за час и отзывы. Укажите дату, время и число гостей.'),
         ('Повар подтверждает', 'Он принимает заявку — детали обсуждаете в чате приложения.'),
         ('Готовит у вас дома', 'Повар приезжает и готовит на вашей кухне. Вы — с гостями.')]
st = ''.join(f"""
<div style="display:grid;grid-template-columns:160px 1fr;align-items:start;padding:44px 0;border-top:1px solid rgba(200,161,90,.45)">
  <div class="it" style="font-size:108px;line-height:.78;color:{C['g']}">{i+1:02d}</div>
  <div><div style="font-size:38px;font-weight:600;letter-spacing:.005em;margin-bottom:14px">{t}</div>
  <div style="font-size:26px;line-height:1.5;opacity:.8;max-width:660px">{d}</div></div>
</div>""" for i, (t, d) in enumerate(steps))
SLIDES['p1-2'] = page(f"""
<div style="position:absolute;right:-250px;top:-250px;opacity:.16">{medallion_svg(760, .9)}</div>
{topbar(2,3,True)}
<div style="position:absolute;left:96px;right:96px;top:190px">
  <div class="lab gold" style="margin-bottom:28px">Как это работает</div>
  <div class="serif" style="font-size:112px;line-height:.92">Три шага</div>
  <div class="it" style="font-size:108px;line-height:1.02;color:{C['g']};margin-bottom:64px">до ужина</div>
  {st}
  <div style="border-top:1px solid rgba(200,161,90,.45)"></div>
</div>
<div class="bar bot" style="color:{C['cr']}"><div class="lab" style="opacity:.6">Се қадам</div><div class="lab" style="opacity:.6">oshpaz.pages.dev</div></div>
""", 'dark')

# ===== POST 1 · slide 3 — CTA with QR (light) =====
SLIDES['p1-3'] = page(f"""
{topbar(3,3,False)}
<div style="position:absolute;left:96px;right:96px;top:190px">
  <div class="lab gold" style="margin-bottom:28px">Заказ за минуту</div>
  <div class="serif" style="font-size:118px;line-height:.92;color:{C['bd']}">Закажите</div>
  <div class="it" style="font-size:114px;line-height:1.02;color:{C['b']}">повара</div>
</div>
<div style="position:absolute;left:96px;top:560px;width:430px;height:430px;padding:34px;background:{C['iv']};box-shadow:0 0 0 1.5px {C['g']},0 30px 60px rgba(75,15,28,.18)">
  {qr_svg('https://oshpaz.pages.dev/?source=instagram', 362, C['bd'])}
</div>
<div style="position:absolute;left:580px;right:96px;top:570px">
  <div class="lab" style="opacity:.55;margin-bottom:16px">Наведите камеру</div>
  <div style="font-size:25px;line-height:1.5;opacity:.82;margin-bottom:36px">или откройте сайт — приложение работает в браузере и на Android.</div>
  <div class="dia" style="margin-bottom:34px"><i></i><b></b><i></i></div>
  <div class="lab" style="opacity:.55;margin-bottom:12px">Языки</div>
  <div class="it" style="font-size:42px;line-height:1.12;color:{C['b']}">Русский<br>Тоҷикӣ<br>English</div>
</div>
<div style="position:absolute;left:96px;right:96px;top:1066px;display:flex;align-items:center;justify-content:space-between">
  <div class="serif" style="font-size:64px;color:{C['bd']};letter-spacing:.005em">oshpaz<span class="it" style="color:{C['g']}">.pages.dev</span></div>
  {badge(112)}
</div>
<div style="position:absolute;left:0;right:0;bottom:0">{ikat_band(1080, 34, 2)}</div>
""", 'light')

# ===== POST 2 — Kurutob hero (dark) =====
SLIDES['p2-1'] = page(f"""
<div style="position:absolute;left:50%;top:420px;width:1240px;height:1240px;margin-left:-620px;opacity:.13">{medallion_svg(1240, .7)}</div>
<div class="bar top" style="color:{C['cr']}"><div class="lab" style="opacity:.85">Oshpaz<span style="color:{C['g']}">.</span>tj</div><div class="lab" style="opacity:.6">Дастархони тоҷикӣ</div></div>
<div style="position:absolute;left:0;right:0;top:160px;text-align:center">
  <div class="lab gold" style="margin-bottom:22px">Национальное блюдо Таджикистана</div>
  <div class="it" style="font-size:178px;line-height:.86">Қурутоб</div>
</div>
<div style="position:absolute;left:50%;top:470px;width:700px;height:700px;margin-left:-350px;border-radius:50%;box-shadow:0 0 0 2px {C['g']},0 0 0 22px {C['b']},0 0 0 23.5px rgba(200,161,90,.55),0 40px 80px rgba(10,0,3,.55)">
  <div style="width:100%;height:100%;border-radius:50%;background:url('../kurutob.jpg') no-repeat;background-size:715px auto;background-position:-7.4px -108px"></div>
</div>
<div style="position:absolute;left:0;right:0;top:1214px;text-align:center">
  <div style="font-size:25px;line-height:1.4;opacity:.86">Лепёшка, курут, свежая зелень и овощи</div>
  <div class="it" style="font-size:34px;line-height:1.3;color:{C['g']}">закажите у повара Oshpaz</div></div>
""", 'dark')

# ===== POST 3 · slide 1 — menu card (light) =====
menu = [('Курутоб', 'Қурутоб', 'лепёшка, курут, зелень, овощи'),
        ('Плов', 'Оши палав', 'рис, морковь, мясо — для тоя и праздника'),
        ('Манты', 'Манту', 'на пару, с мясом и луком'),
        ('Самбуса', 'Самбӯса', 'хрустящее тесто, мясо и лук'),
        ('Шурпа', 'Шӯрбо', 'густой суп с бараниной и овощами'),
        ('Шашлык', 'Кабоб', 'на углях, для гостей во дворе')]
mrows = ''.join(f"""
<div style="display:grid;grid-template-columns:1fr auto;align-items:baseline;padding:22px 0;border-bottom:1px solid rgba(110,22,38,.22)">
  <div><span class="serif" style="font-size:52px;color:{C['bd']};font-weight:600">{ru}</span>
  <span class="it" style="font-size:36px;color:{C['g2']};margin-left:16px">{tj}</span></div>
  <div style="font-size:21px;opacity:.72;text-align:right;max-width:340px;line-height:1.35">{d}</div>
</div>""" for ru, tj, d in menu)
SLIDES['p3-1'] = page(f"""
<div style="position:absolute;left:56px;top:56px;right:56px;bottom:56px;border:1.5px solid {C['g']}"></div>
<div style="position:absolute;left:68px;top:68px;right:68px;bottom:68px;border:1px solid rgba(200,161,90,.55)"></div>
<div style="position:absolute;left:0;right:0;top:122px;display:flex;justify-content:center">{medallion_svg(150, 1.4, C['b'])}</div>
<div style="position:absolute;left:0;right:0;top:300px;text-align:center">
  <div class="lab gold" style="margin-bottom:20px">Меню · 01 / 02</div>
  <div class="it" style="font-size:104px;line-height:.92;color:{C['b']}">Дастархони тоҷикӣ</div>
</div>
<div style="position:absolute;left:130px;right:130px;top:486px">{mrows}</div>
<div style="position:absolute;left:0;right:0;bottom:118px;text-align:center;font-size:19px;opacity:.62;letter-spacing:.02em">
  Меню и цену каждый повар указывает в своём профиле</div>
""", 'light')

# ===== POST 3 · slide 2 — anatomy of kurutob (dark) =====
S32 = 640/(2*470); CX, CY = 430, 740
def kp(sx, sy): return (CX-320-6.8+S32*sx, CY-320-98.7+S32*sy)
items = [('Свежая зелень', 'кабудӣ', kp(480,430), 560), ('Острый перец', 'қаламфури сурх', kp(680,530), 690),
         ('Помидоры', 'помидор', kp(860,700), 820), ('Мясо', 'гӯшт', kp(520,740), 950)]
lines = ''
labs = ''
for lab, tj, (px, py), ry in items:
    lines += (f'<polyline points="{f(px)},{f(py)} 780,{f(py)} 800,{ry} 816,{ry}" fill="none" stroke="{C["g"]}" stroke-width="1.4"/>'
              f'<circle cx="{f(px)}" cy="{f(py)}" r="13" fill="rgba(200,161,90,.28)"/><circle cx="{f(px)}" cy="{f(py)}" r="5.5" fill="{C["cr"]}" stroke="{C["g"]}" stroke-width="2"/>')
    labs += (f'<div style="position:absolute;left:828px;top:{ry-34}px;width:200px"><div style="font-size:24px;font-weight:600;line-height:1.15">{lab}</div>'
             f'<div class="it" style="font-size:27px;color:{C["g"]};line-height:1.15">{tj}</div></div>')
SLIDES['p3-2'] = page(f"""
<div class="bar top" style="color:{C['cr']}"><div class="lab" style="opacity:.85">Oshpaz<span style="color:{C['g']}">.</span>tj</div><div class="lab" style="opacity:.6">Меню · 02 / 02</div></div>
<div style="position:absolute;left:96px;top:160px"><div class="lab gold" style="margin-bottom:18px">Из чего курутоб</div>
<div class="serif" style="font-size:96px;line-height:.95">Анатомия <span class="it" style="color:{C['g']}">вкуса</span></div></div>
<div style="position:absolute;left:{CX-320}px;top:{CY-320}px;width:640px;height:640px;border-radius:50%;box-shadow:0 0 0 2px {C['g']},0 0 0 16px {C['b']},0 0 0 17.5px rgba(200,161,90,.5),0 40px 80px rgba(10,0,3,.55)">
  <div style="width:100%;height:100%;border-radius:50%;background:url('../kurutob.jpg') no-repeat;background-size:{f(960*S32)}px auto;background-position:-6.8px -98.7px"></div>
</div>
<svg style="position:absolute;left:0;top:0" width="1080" height="1350">{lines}</svg>
{labs}
<div style="position:absolute;left:96px;right:96px;top:1128px">
  <div class="dia" style="margin-bottom:28px"><i></i><b></b><i></i></div>
  <div style="font-size:26px;line-height:1.5;opacity:.88;text-align:center">А под ними — <span class="it" style="font-size:33px;color:{C['g']}">лепёшка в соусе из курута</span>.<br>Едят руками, все вместе, из одного табака.</div>
</div>
""", 'dark')

# ===== POST 4 — chefs recruitment (dark) =====
perks = ['Своя цена за час и свободные дни', 'Заявки приходят уведомлением на телефон',
         'Ваш номер не виден клиентам', 'Анкету проверяет администратор']
pk = ''.join(f'<div style="display:flex;gap:22px;align-items:center;padding:20px 0;border-top:1px solid rgba(200,161,90,.35)">'
             f'<b style="width:10px;height:10px;transform:rotate(45deg);background:{C["g"]};flex:none"></b>'
             f'<span style="font-size:28px">{p}</span></div>' for p in perks)
SLIDES['p4-1'] = page(f"""
<div style="position:absolute;left:50%;top:118px;margin-left:-180px">{medallion_svg(360, 1.15)}</div>
<div class="bar top" style="color:{C['cr']}"><div class="lab" style="opacity:.85">Oshpaz<span style="color:{C['g']}">.</span>tj</div><div class="lab" style="opacity:.6">Для поваров</div></div>
<div style="position:absolute;left:0;right:0;top:530px;text-align:center">
  <div class="lab gold" style="margin-bottom:24px">Барои ошпазон</div>
  <div class="serif" style="font-size:110px;line-height:.92">Станьте поваром</div>
  <div class="it" style="font-size:118px;line-height:1.0;color:{C['g']}">Oshpaz</div>
</div>
<div style="position:absolute;left:150px;right:150px;top:852px">{pk}<div style="border-top:1px solid rgba(200,161,90,.35)"></div></div>
<div class="bar bot" style="color:{C['cr']}"><div class="lab" style="opacity:.75">Регистрация · oshpaz.pages.dev</div>{badge(84)}</div>
""", 'dark')

# ===== POST 5 · slide 1 — app (light) =====
SLIDES['p5-1'] = page(f"""
{topbar(1,2,False)}
<div style="position:absolute;left:96px;top:190px;width:470px">
  <div class="lab gold" style="margin-bottom:28px">Приложение</div>
  <div class="serif" style="font-size:100px;line-height:.92;color:{C['bd']}">Всё —</div>
  <div class="serif" style="font-size:100px;line-height:.92;color:{C['bd']}">в одном</div>
  <div class="it" style="font-size:104px;line-height:1.02;color:{C['b']};margin-bottom:46px">месте</div>
  <div style="display:flex;flex-direction:column;gap:30px">
    <div style="display:flex;gap:20px;align-items:center">{icon('check',50)}<span style="font-size:25px;line-height:1.35">Проверенные повара</span></div>
    <div style="display:flex;gap:20px;align-items:center">{icon('chat',50)}<span style="font-size:25px;line-height:1.35">Чат по каждому заказу</span></div>
    <div style="display:flex;gap:20px;align-items:center">{icon('bell',50)}<span style="font-size:25px;line-height:1.35">Уведомления об ответе</span></div>
    <div style="display:flex;gap:20px;align-items:center">{icon('globe',50)}<span style="font-size:25px;line-height:1.35">RU · TJ · EN</span></div>
  </div>
</div>
<div style="position:absolute;right:-60px;top:170px;width:560px;height:560px;opacity:.5">{medallion_svg(560, .8, C['g'])}</div>
<div style="position:absolute;left:600px;top:236px;width:404px;height:860px;border-radius:58px;background:#16090c;padding:14px;box-shadow:0 0 0 1.5px rgba(200,161,90,.6),0 50px 90px rgba(75,15,28,.35),0 18px 30px rgba(75,15,28,.25)">
  <div style="width:100%;height:100%;border-radius:46px;overflow:hidden;background:url('../app-full.png') center top/cover no-repeat"></div>
  <div style="position:absolute;left:50%;top:24px;width:20px;height:20px;margin-left:-10px;border-radius:50%;background:#0c0406;box-shadow:0 0 0 2px #1d0b10"></div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0">{ikat_band(1080, 34, 3)}</div>
<div class="bar bot" style="bottom:72px;color:{C['ink']}"><div class="lab" style="opacity:.6">Android · браузер</div><div class="lab" style="opacity:.6">Листайте →</div></div>
""", 'light')

# ===== POST 5 · slide 2 — why (dark) =====
why = [('check', 'Проверенные повара', 'Каждую анкету повара проверяет администратор.'),
       ('price', 'Цена заранее', 'Стоимость работы и продуктов видна до заказа.'),
       ('chat', 'Чат по заказу', 'Все детали — в переписке внутри приложения.'),
       ('lock', 'Номер скрыт', 'Телефоны не показываются другим людям.')]
wy = ''.join(f"""<div style="padding:46px 40px;border:1px solid rgba(200,161,90,.4)">{icon(i,64)}
<div style="font-size:32px;font-weight:600;margin:26px 0 12px">{t}</div><div style="font-size:24px;line-height:1.45;opacity:.78">{d}</div></div>""" for i, t, d in why)
SLIDES['p5-2'] = page(f"""
{topbar(2,2,True)}
<div style="position:absolute;left:96px;right:96px;top:180px">
  <div class="lab gold" style="margin-bottom:26px">Почему Oshpaz</div>
  <div class="serif" style="font-size:100px;line-height:.92">Спокойно</div>
  <div class="it" style="font-size:100px;line-height:1.02;color:{C['g']};margin-bottom:60px">с первого заказа</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:0;margin:0 -1px">{wy}</div>
</div>
<div class="bar bot" style="color:{C['cr']}"><div class="lab" style="opacity:.6">oshpaz.pages.dev</div>{badge(84)}</div>
""", 'dark')

# ===== POST 6 — Tajikistan map (dark) =====
DX, DY = 111.0, 245.3
SLIDES['p6-1'] = page(f"""
<div class="bar top" style="color:{C['cr']}"><div class="lab" style="opacity:.85">Oshpaz<span style="color:{C['g']}">.</span>tj</div><div class="lab" style="opacity:.6">Тоҷикистон</div></div>
<div style="position:absolute;left:96px;right:96px;top:176px">
  <div class="lab gold" style="margin-bottom:26px">Начали в Душанбе</div>
  <div class="serif" style="font-size:108px;line-height:.92">Таджикская кухня</div>
  <div class="it" style="font-size:108px;line-height:1.02;color:{C['g']}">у вашего стола</div>
</div>
<svg style="position:absolute;left:110px;top:520px" width="860" height="618" viewBox="-10 -10 620 451">
  <defs><pattern id="hat" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="{C['g']}" stroke-width=".7" opacity=".35"/></pattern></defs>
  <path d="{TJ}" fill="url(#hat)" stroke="{C['g']}" stroke-width="1.6" stroke-linejoin="round"/>
  <circle cx="{DX}" cy="{DY}" r="16" fill="none" stroke="{C['g']}" stroke-width="1" opacity=".6"/>
  <circle cx="{DX}" cy="{DY}" r="6.5" fill="{C['cr']}" stroke="{C['g']}" stroke-width="2"/>
  <line x1="{DX+9}" y1="{DY+9}" x2="{DX+70}" y2="{DY+70}" stroke="{C['g']}" stroke-width="1"/>
</svg>
<div style="position:absolute;left:{110+ (DX+80)*860/620}px;top:{520+(DY+78)*618/451 - 10}px">
  <div class="lab" style="color:{C['cr']};letter-spacing:.24em">Душанбе</div><div class="it" style="font-size:26px;color:{C['g']}">Dushanbe</div></div>
<div style="position:absolute;left:0;right:0;bottom:0">{ikat_band(1080, 34, 6)}</div>
<div class="bar bot" style="bottom:76px;color:{C['cr']}"><div class="lab" style="opacity:.7">Личный повар · Ошпази шахсӣ</div>{badge(84)}</div>
""", 'dark')

for k, html in SLIDES.items():
    open(os.path.join(OUT, k + '.html'), 'w').write(html)
print('slides', len(SLIDES))
