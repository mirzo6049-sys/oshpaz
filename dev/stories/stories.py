"""ELVORA: 4 Instagram stories (1080x1920) for the highlights and 4 round covers. No people drawn by AI here, so no AI label is needed.
   python3 stories.py   (needs the built site in the repo root)"""
import http.server, threading, functools, os, sys
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); OUT = os.path.join(R, 'dev', 'stories', 'out')
sys.path.insert(0, os.path.join(R, 'dev', 'brand')); import mark
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 8951), functools.partial(H, directory=R)); threading.Thread(target=s.serve_forever, daemon=True).start()
K, Y, W = '#17120f', '#ffb612', '#fff6e6'
CSS = f'''@font-face{{font-family:M;src:url(assets/fonts/montserrat-cyrillic-wght-normal.woff2);font-weight:100 900;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}}@font-face{{font-family:M;src:url(assets/fonts/montserrat-cyrillic-ext-wght-normal.woff2);font-weight:100 900;unicode-range:U+0460-052F}}@font-face{{font-family:M;src:url(assets/fonts/montserrat-latin-wght-normal.woff2);font-weight:100 900}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1920px;font-family:M;overflow:hidden;position:relative}}.p{{position:absolute;left:84px;right:84px}}h1{{font-weight:900;letter-spacing:-.045em;line-height:.93}}svg{{display:block}}'''
def page(bg, fg, body): return f'<!doctype html><base href="http://127.0.0.1:8951/"><style>{CSS}body{{background:{bg};color:{fg}}}</style>{body}'
def logo(a, b, y=290, w=250): return f'<div class="p" style="top:{y}px">{mark.line(a, b, f"width:{w}px;height:auto")}</div>'
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 412, 'height': 900}, device_scale_factor=3)
    g.route('https://wdojgpjfxxbropuilnwj.supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]')); g.goto('http://127.0.0.1:8951/'); g.wait_for_timeout(1500)
    I = {k: g.evaluate('k=>icon(k,120)', k) for k in ('chef', 'clean', 'guide', 'trans')}; P = {k: g.evaluate('k=>pic(k,120)', k) for k in ('time', 'star', 'chat', 'list', 'me')}
    g.evaluate("""()=>{document.documentElement.dataset.theme='light';const c={id:'x1',cat:'guide',sched:{0:{on:0}},off:[]};D.orders={a:{id:'a',cid:'x1',st:1,date:addD(today,2),days:1,time:'10:00',hrs:4}};selDay='';$('#nav').innerHTML='';$('#app').innerHTML='<div id="cc" style="background:#fff;padding:6px 4px 10px">'+cal(c,'toff')+'</div>'}""")
    g.wait_for_timeout(300); g.locator('#cc .cal').screenshot(path=os.path.join(OUT, '_cal.png'))
    c = b.new_context(viewport={'width': 1080, 'height': 1920}); q = c.new_page()
    def shot(name, html, size=(1080, 1920)):
        q.goto('http://127.0.0.1:8951/robots.txt'); q.set_viewport_size({'width': size[0], 'height': size[1]}); q.set_content(html); q.evaluate('document.fonts.ready'); q.wait_for_timeout(500)
        q.screenshot(path=os.path.join(OUT, name), type='jpeg', quality=93)
    ic = lambda svg, sz, col: f'<div style="width:{sz}px;height:{sz}px;color:{col};flex:none">{svg.replace("<svg", "<svg style=width:100%;height:100%", 1)}</div>'
    rows = ''.join(f'<div style="display:flex;align-items:center;gap:40px;padding:33px 0;border-top:4px solid {K}">{ic(I[k], 104, K)}<b style="font-size:74px;font-weight:800;letter-spacing:-.035em">{t}</b></div>' for k, t in (('chef', 'Повар на дом'), ('clean', 'Уборка'), ('guide', 'Гид'), ('trans', 'Переводчик')))
    shot('1-uslugi.jpg', page(Y, K, logo(K, K) + f'<div class="p" style="top:410px"><h1 style="font-size:172px">Четыре<br>услуги</h1></div><div class="p" style="top:800px">{rows}</div><div class="p" style="top:1530px;font-size:44px;font-weight:700">Чор хизмат дар як сомона</div>'))
    st = lambda n, t: f'<div style="display:flex;gap:34px;align-items:flex-start;margin-top:40px"><div style="width:84px;height:84px;border-radius:50%;background:{Y};color:{K};display:grid;place-items:center;font-weight:900;font-size:46px;flex:none">{n}</div><div style="font-size:54px;font-weight:700;line-height:1.18;padding-top:10px;letter-spacing:-.02em">{t}</div></div>'
    shot('2-zakaz.jpg', page(K, W, logo(Y, W) + f'<div class="p" style="top:410px"><h1 style="font-size:172px">Как<br><span style="color:{Y}">заказать</span></h1></div><div class="p" style="top:740px">{st(1, "Выберите специалиста")}{st(2, "Нажмите на зелёный день")}<div style="margin:36px 0 0 118px;background:#fff;border-radius:34px;padding:22px"><img src="dev/stories/out/_cal.png" style="width:100%;display:block"></div>{st(3, "Отправьте заявку")}</div><div class="p" style="top:1540px;font-size:44px;font-weight:700">Цену вы видите до заказа</div>'))
    li = lambda t: f'<div style="display:flex;gap:30px;align-items:center;padding:30px 0;border-top:4px solid #e3d8c4;font-size:52px;font-weight:700;letter-spacing:-.02em;line-height:1.15"><svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="{K}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" style="flex:none"><path d="m4 12.500 5 5L20 6.500"/></svg><span>{t}</span></div>'.replace('12.500', '12.5').replace('6.500', '6.5')
    shot('3-masteram.jpg', page(W, K, logo(K, K) + f'<div class="p" style="top:410px"><h1 style="font-size:172px">Ищем<br>мастеров</h1></div><div class="p" style="top:800px;font-size:43px;font-weight:600;white-space:nowrap;letter-spacing:-.02em">Повара, уборка, гиды, переводчики</div><div class="p" style="top:910px">{li("Регистрация бесплатная")}{li("Цену назначаете сами")}{li("Рабочие дни выбираете сами")}</div><div class="p" style="top:1350px;background:{K};color:{W};border-radius:44px;padding:44px 50px;font-size:52px;font-weight:700;line-height:1.2">Напишите в Direct<br><span style="color:{Y};font-size:104px;font-weight:900;letter-spacing:-.04em">МАСТЕР</span></div>'))
    qa = lambda a, t: f'<div style="background:{W};color:{K};border-radius:44px;padding:40px 46px;margin-top:30px"><div style="font-size:54px;font-weight:900;letter-spacing:-.03em;line-height:1.1">{a}</div><div style="font-size:43px;font-weight:600;line-height:1.28;margin-top:16px">{t}</div></div>'
    shot('4-voprosy.jpg', page(K, W, logo(Y, W) + f'<div class="p" style="top:410px"><h1 style="font-size:172px;color:{Y}">Вопросы</h1></div><div class="p" style="top:600px">{qa("Кто эти люди?", "Анкету каждого специалиста мы проверяем сами.")}{qa("Сколько стоит?", "Цену назначает специалист. Вы видите её до заказа.")}{qa("Когда откроется чат?", "После предоплаты. До этого на вопросы отвечаем мы.")}</div><div class="p" style="top:1535px;font-size:44px;font-weight:700">Ещё вопрос? Напишите в Direct</div>'))
    for n, bg, fg, svg in (('oblozhka-1-uslugi', Y, K, '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="3" y="3" width="8" height="8" rx="2.4"/><rect x="13" y="3" width="8" height="8" rx="2.4"/><rect x="3" y="13" width="8" height="8" rx="2.4"/><rect x="13" y="13" width="8" height="8" rx="2.4"/></svg>'), ('oblozhka-2-zakaz', K, Y, P['list']), ('oblozhka-3-masteram', W, K, P['star']), ('oblozhka-4-voprosy', K, W, P['chat'])):
        shot(n + '.jpg', page(bg, fg, f'<style>body{{height:1080px}}</style><div style="position:absolute;inset:0;display:grid;place-items:center">{ic(svg, 420, fg)}</div>'), (1080, 1080))
    b.close()
os.remove(os.path.join(OUT, '_cal.png'))
