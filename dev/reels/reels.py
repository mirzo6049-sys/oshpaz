"""Five Oshpaz Reels, each a different format. Every reel = HTML timeline + its own soundtrack.
1 quiz      — «Угадай блюдо» (game, comments)
2 pov       — «Гости через 3 часа» (humour, shares)
3 chefs     — «Ищем ошпазов» (recruitment, DM keyword ОШПАЗ)
4 legend    — «Палов — это шифр?» (education, saves)
5 mama      — «Пусть мама будет гостьей» (emotion, DM keyword ХОЧУ)
"""
from lib import W, H, C, page, endcard, items_js, sonic_logo, medallion_svg, KURUTOB
from audio import Mix, dum, tak, pop, tick, ding, notif, whoosh, boom, riser, typing, sizzle, jingles

R = {}


def reg(name):
    def d(fn):
        R[name] = fn
        return fn
    return d


# ---------------------------------------------------------------- 1. QUIZ
@reg('quiz')
def quiz():
    rounds = [
        (C['b'], C['cr'], C['g'], [('Биринҷ', 'рис'), ('Сабзӣ', 'морковь'), ('Гӯшти гӯсфанд', 'баранина'), ('Нахӯд', 'нут')],
         'Оши палав', 'плов', False),
        (C['cr'], C['b'], C['g2'], [('Фатир', 'слоёная лепёшка'), ('Қурут', 'курут'), ('Пиёз', 'лук'), ('Помидор', 'помидор')],
         'Қурутоб', 'курутоб', True),
        (C['tl'], C['cr'], C['sf'], [('Хамир', 'тесто'), ('Гӯшт', 'мясо'), ('Пиёз', 'лук'), ('Танӯр', 'тандыр')],
         'Самбӯса', 'самбуса', False),
    ]
    T0, RL = 2.6, 6.8
    END = T0 + 3 * RL
    DUR = END + 4.2
    body = f"""
<div id="h_bg" class="a full" style="background:radial-gradient(circle at 50% 40%,{C['b']},{C['bd']})"></div>
<div id="h_med" class="a" style="left:{W/2-450}px;top:380px">{medallion_svg(900, .9, C['g'], .35)}</div>
<div id="h_cap" class="a c cap gold" style="top:520px">квиз · 3 раунда</div>
<div id="h1" class="a c m9 cream" style="top:620px;font-size:112px">Угадаешь<br>блюдо</div>
<div id="h2" class="a c m9 gold" style="top:870px;font-size:112px">по 4 продуктам?</div>
<div id="h3" class="a c si cream" style="top:1060px;font-size:60px;opacity:.85">Аз рӯи 4 маҳсулот хӯрокро ёбед</div>
<div id="h4" class="a c m6 cream" style="top:1190px;font-size:38px;opacity:.75">на каждый раунд — 3 секунды</div>
"""
    items = [dict(id='h_bg', a=0, b=T0 + .3, fi=.01, fo=.3, from_={'o': 1}),
             dict(id='h_med', a=0, b=T0 + .2, fi=.01, from_={'o': 1}, to_={'o': 0, 's': 1.3}),
             dict(id='h_cap', a=0, b=T0, fi=.01, from_={'o': 1}),
             dict(id='h1', a=0, b=T0, fi=.01, from_={'o': 1}, to_={'o': 0, 'y': -60}),
             dict(id='h2', a=.12, b=T0, fi=.35, ei='back', from_={'o': 0, 's': .6}, to_={'o': 0, 'y': -60}),
             dict(id='h3', a=.7, b=T0, fi=.5, from_={'o': 0, 'y': 30}),
             dict(id='h4', a=1.1, b=T0, fi=.5, from_={'o': 0, 'y': 30})]
    custom = []
    for i, (bg, fg, ac, chips, tj, ru, photo) in enumerate(rounds):
        a = T0 + i * RL
        b = a + RL
        p = f'r{i}'
        chip_html = ''
        for j, (w, tr) in enumerate(chips):
            y = 520 + j * 170
            chip_html += f"""<div id="{p}c{j}" class="a c" style="top:{y}px"><span class="chip m8" style="font-size:58px;color:{fg};border-color:{ac};background:rgba(255,255,255,.04)">{w}<span class="m5" style="font-size:34px;opacity:.7;margin-left:18px">{tr}</span></span></div>"""
            items.append(dict(id=f'{p}c{j}', a=a + .35 + j * .45, b=a + 5.25, fi=.35, ei='back', fo=.35,
                              from_={'o': 0, 's': .5, 'y': 30}, to_={'o': 0, 'y': -120, 's': .9}))
        photo_html = ''
        if photo:
            photo_html = f"""<div id="{p}ph" class="a" style="left:{W/2-330}px;top:430px;width:660px;height:660px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 10px {ac},0 30px 80px rgba(0,0,0,.35)">
<img src="{KURUTOB}" style="width:100%;height:100%;object-fit:cover;object-position:50% 40%"></div>"""
            items.append(dict(id=f'{p}ph', a=a + 5.25, b=b, fi=.6, ei='back', fo=.25, from_={'o': 0, 's': .3, 'r': -30}))
        ry = 1150 if photo else 760
        body += f"""
<div id="{p}bg" class="a full" style="background:{bg}"></div>
<div id="{p}med" class="a" style="left:{W/2-500}px;top:{H/2-560}px">{medallion_svg(1000, .8, ac, .18)}</div>
<div id="{p}lab" class="a c cap" style="top:330px;color:{ac}">раунд {i+1} / 3</div>
{chip_html}
<svg id="{p}ring" class="a" style="left:{W/2-110}px;top:1240px" width="220" height="220" viewBox="0 0 220 220">
 <circle cx="110" cy="110" r="96" fill="none" stroke="{fg}" stroke-opacity=".15" stroke-width="10"/>
 <circle id="{p}arc" cx="110" cy="110" r="96" fill="none" stroke="{ac}" stroke-width="10" stroke-linecap="round"
  stroke-dasharray="603" stroke-dashoffset="0" transform="rotate(-90 110 110)"/>
 <text id="{p}num" x="110" y="138" text-anchor="middle" font-family="M" font-weight="900" font-size="84" fill="{fg}">3</text></svg>
{photo_html}
<div id="{p}ans" class="a c sr" style="top:{ry}px;font-size:170px;color:{fg}">{tj}</div>
<div id="{p}ans2" class="a c cap" style="top:{ry+210}px;color:{ac};font-size:34px">{ru}</div>
"""
        items += [dict(id=f'{p}bg', a=a, b=b + .01, fi=.01, fo=.01, from_={'o': 1}),
                  dict(id=f'{p}med', a=a, b=b, fi=.6, from_={'o': 0, 's': .8}),
                  dict(id=f'{p}lab', a=a + .1, b=b, fi=.3, from_={'o': 0, 'y': -20}),
                  dict(id=f'{p}ring', a=a + 2.1, b=a + 5.25, fi=.3, ei='back', fo=.2, from_={'o': 0, 's': .4}, to_={'o': 0, 's': 1.6}),
                  dict(id=f'{p}ans', a=a + 5.3, b=b, fi=.55, ei='back', fo=.2, from_={'o': 0, 's': .4, 'b': 20}),
                  dict(id=f'{p}ans2', a=a + 5.6, b=b, fi=.4, fo=.2, from_={'o': 0, 'y': 20})]
        custom.append(f"""{{const t0={a+2.2},e=document.getElementById('{p}arc'),n=document.getElementById('{p}num');
 const k=Math.max(0,Math.min(1,(t-t0)/3));e.setAttribute('stroke-dashoffset',603*k);n.textContent=Math.max(1,3-Math.floor((t-t0)))}}""")
    eh, ei = endcard('e', END, 'Сколько угадали — 1, 2 или 3?<br>Пишите в комментариях', 'Эти блюда приготовит ошпаз у вас дома')
    body += eh
    items += ei
    html = page(body, items_js(items), 'function custom(t){' + '\n'.join(custom) + '}')

    def snd(path):
        m = Mix(DUR)
        m.drone(0, END, 'D2', .10)
        m.add(boom(.6), 0)
        m.add(whoosh(.5, .3), .2)
        m.doira(0, END - .1, bpm=112, pattern='D..tD.t.D..tD.tj', gain=.55,
                duck=[(T0 + i * RL + 2.1, T0 + i * RL + 5.25) for i in range(3)])
        for i in range(3):
            a = T0 + i * RL
            m.add(whoosh(.4, .3), a - .2)
            for j in range(4):
                m.add(pop(.45, 700 + j * 120), a + .35 + j * .45)
            for s in range(3):
                m.add(tick(.5), a + 2.2 + s)
            m.add(whoosh(.35, .35, up=False), a + 5.15)
            m.add(ding(.4), a + 5.3)
            m.add(dum(.8), a + 5.3)
        sonic_logo(m, END + .2)
        m.save(path)
    return html, DUR, snd, 1.4


# ---------------------------------------------------------------- 2. POV
@reg('pov')
def pov():
    DUR = 19.0
    panic = [('Казан —<br>у соседей', '14:20'), ('Мясо не куплено', '14:45'), ('Сколько риса на 14?!', '15:10'),
             ('Дастархон в пятнах', '15:40'), ('Морковь сама себя<br>не нарежет', '16:05'), ('Гости в 18:00', '16:30')]
    body = f"""
<div id="p_bg" class="a full" style="background:linear-gradient(180deg,#2a0d14,{C['ink']})"></div>
<div id="p_pov" class="a c" style="top:330px"><span class="m9 gold" style="font-size:80px">POV: </span><span class="m9 cream" style="font-size:80px">суббота</span><div class="m9" style="font-size:230px;color:{C['cr']};margin-top:10px">14:00</div></div>
<div id="p_t1" class="a c si cream" style="top:660px;font-size:72px;opacity:.85">ты спокойно пьёшь чай…</div>
<div id="p_n" class="a" style="left:70px;top:860px;width:940px;padding:34px 38px;border-radius:44px;background:rgba(244,234,219,.96);color:{C['ink']};box-shadow:0 30px 80px rgba(0,0,0,.5)">
 <div style="display:flex;align-items:center;gap:22px"><div style="width:76px;height:76px;border-radius:20px;background:{C['tl']};color:#fff;display:flex;align-items:center;justify-content:center;font:800 40px M">М</div>
 <div style="flex:1"><div class="m8" style="font-size:38px">Мама</div></div><div class="m5" style="font-size:30px;opacity:.55">сейчас</div></div>
 <div class="m5" style="font-size:44px;margin-top:22px;line-height:1.3">Мы все к тебе на ужин! Нас 14 человек. Будем в 18:00</div></div>
<div id="p_14" class="a c m9" style="top:760px;font-size:200px;color:{C['sf']}">14<br><span style="font-size:110px;color:{C['cr']}">ЧЕЛОВЕК.</span></div>
"""
    items = [dict(id='p_bg', a=0, b=8.5, fi=.01, fo=.01, from_={'o': 1}),
             dict(id='p_pov', a=0, b=2.6, fi=.01, from_={'o': 1}),
             dict(id='p_t1', a=0, b=2.6, fi=.01, from_={'o': 1}),
             dict(id='p_n', a=.55, b=2.6, fi=.45, ei='back', fo=.15, from_={'o': 0, 'y': -500}, to_={'o': 0, 's': 1.2}),
             dict(id='p_14', a=2.6, b=3.5, fi=.18, ei='back', fo=.1, from_={'o': 0, 's': 3}, to_={'o': 0, 's': .8})]
    t = 3.5
    for i, (txt, clock) in enumerate(panic):
        bg = C['b'] if i % 2 == 0 else C['cr']
        fg = C['cr'] if i % 2 == 0 else C['b']
        body += f"""<div id="pp{i}" class="a full" style="background:{bg}">
<div class="c m9" style="position:absolute;top:360px;font-size:120px;color:{C['sf'] if i%2==0 else C['g2']}">{clock}</div>
<div class="c m9" style="position:absolute;top:760px;font-size:96px;color:{fg};padding:0 70px">{txt}</div></div>"""
        items.append(dict(id=f'pp{i}', a=t, b=t + .8, fi=.08, fo=.02, from_={'o': 1, 's': 1.15, 'r': (-3 if i % 2 else 3)},
                          to_={'o': 1, 's': .98}))
        t += .8
    calm = t + .2  # 8.5
    body += f"""
<div id="s_bg" class="a full" style="background:{C['cr']}"></div>
<div id="s_med" class="a" style="left:{W/2-450}px;top:420px">{medallion_svg(900, .9, C['g'], .4)}</div>
<div id="s_stop" class="a c si bord" style="top:700px;font-size:240px">Стоп.</div>
<div id="s_q" class="a c m8 bord" style="top:420px;font-size:64px">Есть вариант проще:</div>
"""
    items += [dict(id='s_bg', a=t, b=14.6, fi=.01, fo=.01, from_={'o': 1}),
              dict(id='s_med', a=t, b=14.6, fi=1.0, from_={'o': 0, 's': .7, 'r': -30}),
              dict(id='s_stop', a=t + .05, b=calm + 1.1, fi=.25, fo=.25, ei='back', from_={'o': 0, 's': 1.6}, to_={'o': 0, 'y': -40}),
              dict(id='s_q', a=calm + 1.2, b=14.6, fi=.4, from_={'o': 0, 'y': 30})]
    steps = [('1', 'Выбираете ошпаза<br>в Oshpaz.tj'), ('2', 'Дата, время<br>и число гостей'), ('3', 'Ошпаз готовит у вас —<br>вы встречаете гостей')]
    for j, (n, s) in enumerate(steps):
        y = 600 + j * 270
        body += f"""<div id="st{j}" class="a" style="left:90px;top:{y}px;width:900px;height:230px;border-radius:36px;background:{C['b']};display:flex;align-items:center;gap:36px;padding:0 44px;box-shadow:0 20px 50px rgba(110,22,38,.25)">
<div class="m9 gold" style="font-size:120px;width:90px;text-align:center">{n}</div><div class="m8 cream" style="font-size:48px">{s}</div></div>"""
        items.append(dict(id=f'st{j}', a=calm + 1.7 + j * .8, b=14.6, fi=.45, ei='back', from_={'o': 0, 'x': 300}))
    eh, ei = endcard('e', 14.6, 'Набираем первых ошпазов в Душанбе', 'Подпишитесь — сообщим о запуске первыми')
    body += eh
    items += ei
    shake = """function custom(t){const v=document.getElementById('v');let x=0,y=0;
 if(t>2.6&&t<3.5){const k=1-(t-2.6)/.9;x=Math.sin(t*90)*18*k;y=Math.cos(t*77)*14*k}
 v.style.transform=`translate(${x}px,${y}px)`}"""
    html = page(body, items_js(items), shake)

    def snd(path):
        m = Mix(DUR)
        m.add(sizzle(2.4, .08), 0)
        m.melody([('A3', 4), ('D4', 4), ('F4', 4), ('E4', 4)], 0, bpm=80, gain=.35)
        m.add(notif(.45), .6)
        m.add(boom(.9), 2.6)
        m.add(riser(.9, .2), 2.6)
        m.doira(3.5, 8.3, bpm=150, pattern='DtttDtDtDtttDttt', gain=.6)
        for i in range(6):
            m.add(tick(.6), 3.5 + i * .8)
            m.add(whoosh(.25, .25), 3.5 + i * .8 - .1)
        m.add(whoosh(.6, .45, up=False), 8.3)
        m.add(dum(.9), 8.55)
        m.melody([('D4', 4), ('F#4', 4), ('A4', 4), ('G4', 4), ('F#4', 4), ('E4', 4), ('D4', 8)], 9.6, bpm=96, gain=.45)
        for j in range(3):
            m.add(pop(.4, 800), 8.5 + 1.7 + j * .8)
        m.doira(10.2, 14.5, bpm=96, pattern='D...t...D.t.t...', gain=.35)
        sonic_logo(m, 14.8)
        m.save(path)
    return html, DUR, snd, 1.2


# ---------------------------------------------------------------- 3. CHEFS
@reg('chefs')
def chefs():
    DUR = 18.5
    ben = [('01', 'Фармоишҳои нав', 'Новые заказы'),
           ('02', 'Нарх ва рӯзҳоро<br>худатон мемонед', 'Цену и свободные дни ставите сами'),
           ('03', 'Рақами телефонатон<br>пинҳон аст', 'Клиенты не видят ваш номер — только чат'),
           ('04', 'Фармоиш бо огоҳинома<br>меояд', 'Заявки приходят уведомлением на телефон')]
    body = f"""
<div id="c_bg" class="a full" style="background:radial-gradient(circle at 50% 35%,#4a0f1b,#160509 75%)"></div>
<div id="c_med" class="a" style="left:{W/2-520}px;top:260px">{medallion_svg(1040, .7, C['g'], .22)}</div>
<div id="c_big" class="a c m9 gold" style="top:560px;font-size:200px;letter-spacing:.04em">ОШПАЗ</div>
<div id="c_q" class="a c m9 cream" style="top:790px;font-size:120px">ҲАСТЕД?</div>
<div id="c_qr" class="a c m6 cream" style="top:950px;font-size:42px;opacity:.7">Вы ошпаз?</div>
<div id="c_pl" class="a c si cream" style="top:560px;font-size:96px;padding:0 70px">Плови шумо —<br><span class="gold">беҳтарин дар маҳалла?</span></div>
<div id="c_plr" class="a c m6 cream" style="top:850px;font-size:42px;opacity:.7">Ваш плов — лучший в махалле?</div>
"""
    items = [dict(id='c_bg', a=0, fi=.01, from_={'o': 1}),
             dict(id='c_med', a=0, fi=.01, from_={'o': .6, 's': .9}),
             dict(id='c_big', a=0, b=2.3, fi=.35, fo=.25, from_={'o': .85, 's': 1.12, 'b': 3}, to_={'o': 0, 'y': -100}),
             dict(id='c_q', a=.7, b=2.3, fi=.3, ei='back', fo=.25, from_={'o': 0, 's': .5}, to_={'o': 0, 'y': -100}),
             dict(id='c_qr', a=1.0, b=2.3, fi=.3, fo=.2),
             dict(id='c_pl', a=2.4, b=4.6, fi=.5, fo=.3, from_={'o': 0, 'y': 50}, to_={'o': 0, 'x': -300}),
             dict(id='c_plr', a=2.8, b=4.6, fi=.4, fo=.3, to_={'o': 0, 'x': -300})]
    t = 4.7
    for i, (n, tj, ru) in enumerate(ben):
        body += f"""
<div id="b{i}n" class="a c sr gold" style="top:330px;font-size:300px">{n}</div>
<div id="b{i}t" class="a c m8 cream" style="top:740px;font-size:72px;padding:0 60px">{tj}</div>
<div id="b{i}r" class="a c m5 cream" style="top:{740+ (190 if '<br>' in tj else 110)}px;font-size:40px;opacity:.72;padding:0 100px">{ru}</div>"""
        items += [dict(id=f'b{i}n', a=t, b=t + 1.75, fi=.35, ei='back', fo=.2, from_={'o': 0, 's': .4}, to_={'o': 0, 'x': -200}),
                  dict(id=f'b{i}t', a=t + .12, b=t + 1.75, fi=.35, fo=.2, from_={'o': 0, 'x': 200}, to_={'o': 0, 'x': -200}),
                  dict(id=f'b{i}r', a=t + .3, b=t + 1.75, fi=.35, fo=.2, from_={'o': 0, 'y': 20}, to_={'o': 0, 'x': -200})]
        t += 1.8
    # t = 11.9
    body += f"""
<div id="f1" class="a c cap gold" style="top:470px;font-size:30px">Душанбе</div>
<div id="f2" class="a c sr cream" style="top:560px;font-size:120px">Ҷустуҷӯи<br><span class="gold">15 ошпази</span><br>асосгузор</div>
<div id="f3" class="a c m6 cream" style="top:1010px;font-size:42px;opacity:.75">Ищем 15 поваров-основателей</div>
<div id="g1" class="a c m6 cream" style="top:470px;font-size:44px;opacity:.8">Дар Direct нависед:</div>
<div id="g2" class="a c" style="top:560px"><span class="chip m9" style="font-size:120px;color:{C['ink']};background:{C['g']};border-color:{C['g']};padding:30px 70px">ОШПАЗ</span></div>
<div id="g3" class="a c m6 cream" style="top:820px;font-size:42px;padding:0 120px;opacity:.85">Напишите в Direct слово «ОШПАЗ» — пришлём анкету</div>
<div id="g4" class="a c m5 gold" style="top:1010px;font-size:38px">или регистрация: oshpaz.pages.dev</div>
"""
    items += [dict(id='f1', a=t, b=t + 2.4, fi=.4, fo=.25),
              dict(id='f2', a=t + .15, b=t + 2.4, fi=.5, fo=.25, from_={'o': 0, 's': .85}, to_={'o': 0, 'y': -60}),
              dict(id='f3', a=t + .5, b=t + 2.4, fi=.4, fo=.25),
              dict(id='g1', a=t + 2.5, fi=.4),
              dict(id='g2', a=t + 2.7, fi=.5, ei='back', from_={'o': 0, 's': .3}),
              dict(id='g3', a=t + 3.1, fi=.4),
              dict(id='g4', a=t + 3.5, fi=.4)]
    pulse = f"""function custom(t){{const g=document.getElementById('g2');if(t>{t+3.4}){{const s=1+.04*Math.sin((t-{t+3.4})*6);g.style.transform=`scale(${{s}})`}}
 const md=document.getElementById('c_med');md.style.transform=`scale(.9) rotate(${{t*4}}deg)`}}"""
    html = page(body, items_js(items), pulse)

    def snd(path):
        m = Mix(DUR)
        m.drone(0, DUR, 'D2', .14)
        m.add(boom(1.0), 0)
        m.add(dum(1.0), .7)
        m.add(jingles(.35), .7)
        m.melody([('D4', 4), ('Eb4', 2), ('F#4', 2), ('G4', 4), ('A4', 4)], 2.4, bpm=100, gain=.45)
        m.doira(4.6, 11.8, bpm=100, pattern='D...t.t.D.D.t...', gain=.6)
        for i in range(4):
            m.add(boom(.7), 4.7 + i * 1.8)
            m.add(whoosh(.35, .3), 4.6 + i * 1.8)
        m.add(riser(1.2, .22), 10.7)
        m.add(dum(1.0), 11.9)
        m.melody([('A4', 4), ('G4', 2), ('F#4', 2), ('E4', 4), ('D4', 8)], 12.0, bpm=100, gain=.45)
        m.doira(14.4, DUR - .5, bpm=100, pattern='D.t.D.t.D.ttD.tj', gain=.45)
        m.add(pop(.5, 600), 14.6)
        m.save(path)
    return html, DUR, snd, .9


# ---------------------------------------------------------------- 4. LEGEND
@reg('legend')
def legend():
    word = [('П', 'пиёз', 'лук'), ('А', 'аёз', 'морковь'), ('Л', 'лахм', 'мясо'), ('О', 'олио', 'жир'),
            ('В', 'вет', 'соль'), ('О', 'об', 'вода'), ('Ш', 'шалы', 'рис')]
    L0, LS = 4.4, 1.25
    LE = L0 + len(word) * LS  # 13.15
    END = LE + 6.6
    DUR = END + 4.0
    body = f"""
<div id="l_bg" class="a full" style="background:{C['cr']}"></div>
<div id="l_med" class="a" style="left:{W/2-480}px;top:{H/2-560}px">{medallion_svg(960, .8, C['g'], .3)}</div>
<div id="l_h1" class="a c m9 bord" style="top:560px;font-size:100px;padding:0 40px">Слово «палов»<br>— это шифр?</div>
<div id="l_h2" class="a c si" style="top:830px;font-size:62px;color:{C['g2']}">Оё «палов» рамз аст?</div>
<div id="l_ib" class="a c" style="top:470px;padding:0 90px"><div class="cap" style="color:{C['g2']}">по одной из легенд</div>
 <div class="sr bord" style="font-size:96px;margin-top:30px">его придумал<br>Ибн Сина</div>
 <div class="si" style="font-size:56px;margin-top:20px;color:{C['g2']}">Абӯалӣ ибни Сино</div></div>
<div id="l_row" class="a c" style="top:420px;display:flex;justify-content:center;gap:4px">
"""
    for i, (ch, _, _) in enumerate(word):
        gap = '<span style="display:inline-block;width:46px"></span>' if i == 5 else ''
        body += f'{gap}<span id="ch{i}" class="sr" style="display:inline-block;font-size:150px;color:{C["b"]};width:118px;text-align:center">{ch}</span>'
    body += '</div>'
    for i, (ch, w, tr) in enumerate(word):
        body += f"""<div id="w{i}" class="a c" style="top:760px"><div class="sr bord" style="font-size:210px;line-height:1">{ch}</div>
<div class="m9 bord" style="font-size:96px;margin-top:10px">{w}</div><div class="cap" style="color:{C['g2']};margin-top:26px;font-size:34px">{tr}</div></div>"""
    body += f"""
<div id="l_s1" class="a c m9 bord" style="top:780px;font-size:84px;padding:0 70px">7 продуктов —<br>ни одного лишнего</div>
<div id="l_s2" class="a c m6 ink" style="top:1060px;font-size:44px;padding:0 110px;opacity:.75">Правда это или красивая легенда — спорят до сих пор</div>
<div id="l_c1" class="a c sr bord" style="top:640px;font-size:92px;padding:0 70px">А у вас плов —<br>с нутом, с айвой<br>или с изюмом?</div>
<div id="l_c2" class="a c m8" style="top:1040px;font-size:48px;color:{C['g2']}">Пишите в комментариях</div>
"""
    items = [dict(id='l_bg', a=0, b=END + .01, fi=.01, fo=.01, from_={'o': 1}),
             dict(id='l_med', a=0, b=END, fi=.01, from_={'o': 1}),
             dict(id='l_h1', a=0, b=2.2, fi=.01, fo=.3, from_={'o': 1}, to_={'o': 0, 'y': -60}),
             dict(id='l_h2', a=.5, b=2.2, fi=.4, fo=.3),
             dict(id='l_ib', a=2.3, b=L0 - .1, fi=.45, fo=.3, from_={'o': 0, 'y': 40}, to_={'o': 0, 'y': -60}),
             dict(id='l_row', a=L0 - .2, b=END - 2.6, fi=.4, fo=.3, from_={'o': 0, 's': .8})]
    for i in range(len(word)):
        a = L0 + i * LS
        items.append(dict(id=f'w{i}', a=a, b=a + LS, fi=.3, ei='back', fo=.15, from_={'o': 0, 's': .6, 'y': 40}, to_={'o': 0, 'y': -40}))
    items += [dict(id='l_s1', a=LE + .1, b=LE + 3.3, fi=.4, fo=.3, from_={'o': 0, 's': .85}),
              dict(id='l_s2', a=LE + .8, b=LE + 3.3, fi=.4, fo=.3),
              dict(id='l_c1', a=LE + 3.4, b=END, fi=.5, fo=.3, from_={'o': 0, 'y': 40}),
              dict(id='l_c2', a=LE + 4.0, b=END, fi=.4, fo=.3)]
    eh, ei = endcard('e', END, 'Настоящий плов — от ошпаза, у вас дома', 'Набираем первых поваров. Подпишитесь, чтобы не пропустить запуск')
    body += eh
    items += ei
    hl = f"""function custom(t){{for(let i=0;i<7;i++){{const e=document.getElementById('ch'+i);const a={L0}+i*{LS};
 const on=t>=a&&t<a+{LS};const done=t>=a+{LS};e.style.color=on?'{C['g2']}':'{C['b']}';e.style.opacity=(on||done||t<{L0})?1:.28;
 e.style.transform=on?'translateY(-14px) scale(1.12)':'none'}}}}"""
    html = page(body, items_js(items), hl)

    def snd(path):
        m = Mix(DUR)
        m.drone(0, END, 'D2', .12)
        m.add(dum(.8), 0)
        m.melody([('D4', 4), ('F#4', 4), ('A4', 8)], .1, bpm=90, gain=.4)
        m.add(whoosh(.5, .3), 2.2)
        m.melody([('G4', 4), ('F#4', 4), ('E4', 4), ('D4', 4)], 2.3, bpm=90, gain=.35)
        notes = ['D4', 'Eb4', 'F#4', 'G4', 'A4', 'Bb4', 'D5']
        for i, n in enumerate(notes):
            a = L0 + i * LS
            m.melody([(n, 4)], a, bpm=96, gain=.55)
            m.add(dum(.5), a)
            m.add(tak(.25), a + LS / 2)
        m.add(ding(.35), LE + .1)
        m.doira(LE + .1, END - .1, bpm=96, pattern='D...t...D.t.t...', gain=.4)
        sonic_logo(m, END + .2)
        m.save(path)
    return html, DUR, snd, 1.0


# ---------------------------------------------------------------- 5. MAMA
@reg('mama')
def mama():
    lines = [(0.0, 3.4, 'Каждый праздник<br>она встаёт<br>в пять утра.'),
             (3.6, 6.6, 'Режет. Жарит.<br>Носит. Моет.'),
             (6.8, 9.8, 'Садится за стол<br>последней.'),
             (10.0, 13.0, 'И встаёт первой —<br>налить всем чай.')]
    DUR = 23.5
    body = f"""
<div id="m_bg" class="a full" style="background:radial-gradient(circle at 50% 50%,#2b1013,#0d0506 75%)"></div>
<div id="m_glow" class="a" style="left:-200px;top:300px;width:1500px;height:1500px;border-radius:50%;background:radial-gradient(circle,rgba(227,178,60,.22),rgba(227,178,60,0) 60%)"></div>
"""
    items = [dict(id='m_bg', a=0, b=16.6, fi=.01, fo=.6, from_={'o': 1}),
             dict(id='m_glow', a=0, b=16.6, fi=.01, fo=.6, from_={'o': 1})]
    for i, (a, b, txt) in enumerate(lines):
        body += f'<div id="ml{i}" class="a c si cream" style="top:700px;font-size:104px;padding:0 70px">{txt}</div>'
        items.append(dict(id=f'ml{i}', a=a, b=b, fi=.01 if i == 0 else .9, fo=.6, from_={'o': 1 if i == 0 else 0, 'y': 30, 'b': 0 if i == 0 else 10},
                          to_={'o': 0, 'y': -20, 'b': 8}))
    body += f"""
<div id="mg" class="a c si" style="top:640px;font-size:118px;padding:0 60px;color:{C['sf']}">В этот раз<br>пусть она будет<br>гостьей.</div>
<div id="mgt" class="a c si cream" style="top:1130px;font-size:56px;opacity:.75;padding:0 90px">Ин дафъа бигузор<br>модар меҳмон бошад.</div>
<div id="ph" class="a full" style="overflow:hidden"><img id="phi" src="{KURUTOB}" style="position:absolute;left:-60px;top:0;width:1200px;height:1920px;object-fit:cover;object-position:50% 45%">
 <div class="full" style="position:absolute;background:linear-gradient(180deg,rgba(13,5,6,.65) 0%,rgba(13,5,6,0) 30%,rgba(13,5,6,0) 52%,rgba(13,5,6,.92) 80%)"></div></div>
<div id="pt1" class="a c sr cream" style="top:1260px;font-size:84px;padding:0 70px">Ошпаз придёт<br>и приготовит у вас дома</div>
<div id="pt0" class="a c cap gold" style="top:300px">oshpaz.tj</div>
"""
    items += [dict(id='mg', a=13.3, b=16.6, fi=1.0, fo=.6, from_={'o': 0, 'y': 30, 'b': 10}),
              dict(id='mgt', a=14.2, b=16.6, fi=.8, fo=.6),
              dict(id='ph', a=16.4, b=20.2, fi=1.0, fo=.01, from_={'o': 0}),
              dict(id='pt0', a=17.0, b=20.0, fi=.6, fo=.3),
              dict(id='pt1', a=17.4, b=20.0, fi=.7, fo=.3, from_={'o': 0, 'y': 30})]
    eh, ei = endcard('e', 20.2, 'Напишите «ХОЧУ» в Direct', 'Сообщим о запуске первыми и поможем выбрать ошпаза')
    body += eh
    items += ei
    kb = """function custom(t){const i=document.getElementById('phi');const k=Math.max(0,Math.min(1,(t-16.4)/4));
 i.style.transform=`scale(${1.12-.1*k}) translateY(${-20*k}px)`;
 const g=document.getElementById('m_glow');g.style.transform=`translate(${Math.sin(t*.4)*120}px,${Math.cos(t*.3)*90}px)`}"""
    html = page(body, items_js(items), kb)

    def snd(path):
        m = Mix(DUR)
        m.drone(0, 20.4, 'D2', .13)
        mel = [('A4', 6), ('G4', 2), ('F#4', 4), ('E4', 4), ('D4', 8), (None, 4), ('F#4', 4), ('G4', 2), ('A4', 2), ('Bb4', 4), ('A4', 4), ('G4', 8),
               (None, 4), ('A4', 6), ('G4', 2), ('F#4', 4), ('Eb4', 4), ('D4', 12), (None, 4)]
        m.melody(mel, .2, bpm=72, gain=.5)
        for k, w in enumerate([3.6, 4.2, 4.8, 5.4]):
            m.add(tak(.18, .7), w)
        m.add(dum(.7), 13.3)
        m.melody([('D4', 4), ('F#4', 4), ('A4', 4), ('D5', 12)], 13.3, bpm=72, gain=.55)
        m.doira(16.4, 20.2, bpm=96, pattern='D...t...D.t.t..j', gain=.35)
        sonic_logo(m, 20.4)
        m.save(path)
    return html, DUR, snd, 1.6
