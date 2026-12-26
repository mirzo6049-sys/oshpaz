#!/usr/bin/env python3
"""26.12: three posts, no photo repeats. Animals come to a job interview (6 slides), "1 January" lock screen, two penguins without a guide.
Photos: github.com/yavuzceliker/sample-images (Pixabay) -> build/z/<id>.jpg; out/cast-1..6.jpg, out/jan1.jpg, out/penguins.jpg"""
import os, sys
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); Z = os.path.join(D, 'build', 'z'); sys.path.insert(0, os.path.join(D, '..', 'reels'))
from lib import CSS, BADGE  # noqa
from playwright.sync_api import sync_playwright
W, H = 1080, 1350
def clean(im, t=38):
    """the collection has tiny coloured specks: replace isolated odd pixels with the local median"""
    m = cv2.medianBlur(im, 5); d = cv2.absdiff(im, m).max(2) if t < 38 else cv2.subtract(cv2.cvtColor(im, 6), cv2.cvtColor(m, 6)); k = (d > t).astype(np.uint8)
    n, l, s, _ = cv2.connectedComponentsWithStats(k); ok = np.zeros(n, np.uint8); ok[1:] = s[1:, 4] < 14
    k = cv2.dilate(ok[l], np.ones((3, 3), np.uint8)); r = im.copy(); r[k > 0] = m[k > 0]; return r
def mask(i):
    f = f'{Z}/{i}_m.png'
    if not os.path.exists(f):
        from rembg import new_session, remove
        cv2.imwrite(f, remove(cv2.imread(f'{Z}/{i}.jpg'), session=new_session('isnet-general-use'), only_mask=True))
    return cv2.imread(f, 0)
def bg(i, s, x, y, out, hue=None, sharp=.35):
    """photo i at scale s with its corner at x,y; the missing part is continued from the edge, softly"""
    im = clean(cv2.imread(f'{Z}/{i}.jpg'), 16 if i == 117 else 38)
    if hue is not None:
        h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = (h[..., 0] > 90) & (h[..., 0] < 128) & (h[..., 1] > 40); a = np.clip((h[..., 1].astype(np.float32) - hue[4]) / 40, 0, 1) if hue[4] else 1 - mask(i).astype(np.float32) / 255; a[~m] = 0; k = h.copy().astype(np.float32); k[..., 0] = hue[0]; k[..., 1] *= hue[1]; k[..., 2] *= hue[2]; k = cv2.cvtColor(k.astype(np.uint8), cv2.COLOR_HSV2BGR); h[..., 1] = (h[..., 1] * hue[3]).astype(np.uint8); a = a[..., None]; im = (cv2.cvtColor(h, cv2.COLOR_HSV2BGR) * (1 - a) + k * a).astype(np.uint8)
    h, w = im.shape[:2]; c = cv2.warpAffine(im, np.float32([[s, 0, x], [0, s, y]]), (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    c = cv2.addWeighted(c, 1 + sharp, cv2.GaussianBlur(c, (0, 0), 1.6), -sharp, 0)
    b = cv2.GaussianBlur(c, (0, 0), 60); m = np.zeros((H, W), np.float32); f = 70
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None]; x2, y2 = x + w * s, y + h * s
    for v, on in ((y + f - yy, y > 0), (yy - y2 + f, y2 < H), (x + f - xx, x > 0), (xx - x2 + f, x2 < W)):
        if on: m = np.maximum(m, np.clip(v / f, 0, 1))
    m = (m * m * (3 - 2 * m))[..., None]; r = c * (1 - m) + b * m; r += np.random.default_rng(1).normal(0, 2.2, (H, W, 1)); cv2.imwrite(f'{Z}/{out}.jpg', np.clip(r, 0, 255).astype(np.uint8), [1, 95])
bg(1920, 1.12, -270, 395, 'b1'); bg(1113, 1.08, -290, 429, 'b2', hue=(72, .8, .86, .55, 45)); bg(203, 1.2, 28, -175, 'b3'); bg(1556, 1.12, -255, 395, 'b4'); bg(117, 1.2, -150, 327, 'b5'); bg(1921, 1.1, -150, 560, 'b6')
bg(1834, 1.2, -300, 330, 'b7'); bg(1945, .86, -8, 215, 'b8', hue=(80, .95, .56, .12, 0))
G = '#1f5c45'
S = CSS + f'''@font-face{{font-family:K;src:url(caveat-cyrillic-700-normal.woff2);unicode-range:U+0400-04FF}}@font-face{{font-family:K;src:url(caveat-latin-700-normal.woff2);unicode-range:U+0000-03FF,U+2000-22FF}}
html,body,#v{{width:{W}px;height:{H}px;color:#fff}}.bg{{position:absolute;inset:0;width:{W}px;height:{H}px}}
.b{{position:absolute;display:flex;align-items:center;gap:14px;font-size:34px;text-shadow:0 2px 14px rgba(0,0,0,.6)}}.b img{{width:66px;height:66px;border-radius:50%}}
.p{{position:absolute;width:760px;background:linear-gradient(160deg,#fffdf7,#f3ecdd);color:#1b1b1b;padding:44px 48px 40px;box-shadow:0 2px 3px rgba(0,0,0,.25),0 30px 60px rgba(0,0,0,.38)}}
.p:before{{content:"";position:absolute;left:50%;top:-26px;width:190px;height:56px;margin-left:-95px;background:rgba(236,222,178,.82);transform:rotate(-2deg);box-shadow:0 2px 6px rgba(0,0,0,.18)}}
.h{{display:flex;justify-content:space-between;font-size:30px;border-bottom:4px solid #1b1b1b;padding-bottom:16px;margin-bottom:22px}}
.r{{display:flex;align-items:baseline;gap:18px;border-bottom:2px solid #cfc6b2;padding:2px 0 4px}}.r i{{font:600 27px M;color:#6d675a;width:190px;flex:none}}.r u{{font:700 60px/1.12 K;color:#1c3a8a;text-decoration:none;white-space:nowrap}}
.s{{position:absolute;right:26px;bottom:-46px;border:8px double {G};color:{G};font-size:54px;padding:8px 26px;transform:rotate(-9deg);border-radius:12px;background:rgba(255,253,247,.9)}}'''
B = lambda st: f'<div class="b m8" style="{st}"><img src="{BADGE}">oshpaz.tj</div>'
def card(n, st, job, exp, why, stamp='НЕ ПРИНЯТ'):
    return f'<div class="p" style="{st}"><div class="h m9"><span>АНКЕТА</span><span>Кандидат №{n}</span></div><div class="r"><i>Должность</i><u>{job}</u></div><div class="r"><i>Опыт</i><u>{exp}</u></div><div class="r" style="margin-bottom:36px"><i>Итог</i><u>{why}</u></div><div class="s m9">{stamp}</div></div>'
N = lambda a, t, x, o=1: f'<div style="display:flex;gap:26px;align-items:center;padding:18px 24px;margin-top:14px;border-radius:36px;background:rgba(250,250,246,{.95 if o else .62});color:#141414;box-shadow:0 14px 40px rgba(0,0,0,.22)">{a}<div style="flex:1"><div class="m8" style="font-size:36px">{t}</div><div class="m5" style="font-size:33px;margin-top:4px">{x}</div></div></div>'
Q = lambda e, c: f'<div style="width:84px;height:84px;border-radius:22px;background:{c};display:flex;align-items:center;justify-content:center;flex:none">{e}</div>'
bell = '<svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2M4 4 2 6M20 4l2 2"/></svg>'
T = {
 'cast-1': ('b1', f'<div class="m9" style="position:absolute;left:64px;top:84px;font-size:112px;letter-spacing:-.035em">Мы искали<br>мастеров.</div><div class="m6" style="position:absolute;left:68px;top:348px;font-size:50px">Пришли вот эти.</div>' + B('left:64px;bottom:56px') + '<div class="m8" style="position:absolute;right:64px;bottom:66px;font-size:36px">Листайте →</div>'),
 'cast-2': ('b2', card(1, 'left:60px;top:92px;transform:rotate(-2.5deg)', 'повар', 'пробует всё со стола', 'гостям не осталось') + B('left:56px;bottom:44px')),
 'cast-3': ('b3', card(2, 'left:160px;top:826px;transform:rotate(1.6deg)', 'уборка', 'съел диван', 'стало просторнее') + B('left:56px;top:52px')),
 'cast-4': ('b4', card(3, 'left:250px;top:92px;transform:rotate(2.2deg)', 'гид', 'вырос в горах', 'ушёл без группы') + B('left:56px;bottom:44px')),
 'cast-5': ('b5', card(4, 'left:60px;top:80px;transform:rotate(-1.8deg)', 'переводчик', 'говорит весь день', 'только повторяет') + B('left:56px;bottom:44px')),
 'cast-6': ('b6', f'<div class="m9" style="position:absolute;left:0;right:0;top:70px;text-align:center;color:#141414;font-size:128px;letter-spacing:-.04em">Нужны люди</div>' + f'<div class="p" style="left:130px;width:820px;top:282px;transform:rotate(-1.5deg);padding-bottom:36px"><div class="h m9"><span>АНКЕТА</span><span>Кандидат №5</span></div><div class="r"><i>Имя</i><u>ваше</u></div><div class="r"><i>Должность</i><u>выбираете вы</u></div><div class="m6" style="font-size:32px;margin-top:24px">Повар · Уборка · Гид · Переводчик</div><div class="m8" style="font-size:42px;margin-top:16px;color:{G};line-height:1.25">Напишите «МАСТЕР» в Direct.<br>Регистрация бесплатная</div></div>' + B('left:56px;bottom:44px')),
 'jan1': ('b7', '<div style="position:absolute;inset:0;background:linear-gradient(rgba(6,24,16,.5),rgba(6,24,16,.05) 46%,rgba(6,24,16,0) 70%,rgba(6,24,16,.72))"></div><div class="m6" style="position:absolute;left:0;right:0;top:56px;text-align:center;font-size:38px">пятница, 1 января</div><div class="m8" style="position:absolute;left:0;right:0;top:92px;text-align:center;font-size:150px;letter-spacing:-.04em">11:47</div><div style="position:absolute;left:64px;right:64px;top:244px">' + N(Q(bell, '#8d938c'), 'Помыть посуду после гостей', '09:00 · отложено', 0) + N(Q(bell, '#8d938c'), 'Пропылесосить', '10:00 · отложено', 0) + N(f'<img src="{BADGE}" style="width:84px;height:84px;border-radius:22px">', 'Уборка заказана', 'Oshpaz · спите дальше', 1) + f'</div><div class="m9" style="position:absolute;left:64px;bottom:132px;font-size:60px;letter-spacing:-.02em">Уборка после праздника</div><div class="m6" style="position:absolute;left:66px;bottom:74px;font-size:36px">Напишите «ХОЧУ» в Direct</div>'),
 'penguins': ('b8', '<style>.q{position:absolute;background:#fff;color:#141414;border-radius:44px;padding:26px 38px;font-size:48px;box-shadow:0 14px 34px rgba(0,30,20,.3)}.q svg{position:absolute;width:70px;height:60px}</style><div class="q m8" style="left:64px;top:96px">Ты уверен, что Памир там?<svg viewBox="0 0 70 60" style="left:250px;top:calc(100% - 8px)"><path d="M0 0H56C52 26 60 44 70 58 36 52 10 30 0 0Z" fill="#fff"/></svg></div><div class="q m8" style="right:64px;top:884px"><svg viewBox="0 0 70 60" style="left:90px;bottom:calc(100% - 8px)"><path d="M8 60H66C50 40 30 30 0 0 0 26 0 44 8 60Z" fill="#fff"/></svg>Навигатор сказал: прямо</div><div class="m9" style="position:absolute;left:64px;top:1056px;font-size:104px;letter-spacing:-.035em">Возьмите гида.</div><div class="m6" style="position:absolute;left:68px;top:1182px;font-size:38px">Гиды в Душанбе. Напишите «ХОЧУ» в Direct</div>' + B('left:64px;bottom:40px')),
}
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': W, 'height': H})
        for k, (g, x) in T.items():
            open(f'{Z}/p.html', 'w').write(f'<!doctype html><meta charset="utf-8"><style>{S}</style><div id="v"><img class="bg" src="{g}.jpg">{x}</div>'); q.goto(f'file://{Z}/p.html'); q.wait_for_timeout(500); q.screenshot(path=f'{D}/out/{k}.jpg', type='jpeg', quality=94)
        b.close()
    o = [cv2.resize(cv2.imread(f'{D}/out/{k}.jpg'), (480, 600), interpolation=cv2.INTER_AREA) for k in T]; cv2.imwrite('/tmp/cast.jpg', np.vstack([np.hstack(o[:4]), np.hstack(o[4:])]))
