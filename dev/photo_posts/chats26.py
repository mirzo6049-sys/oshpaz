#!/usr/bin/env python3
"""26.12, after studying Tajik humour pages: chat Reels in spoken Dushanbe Tajik, men and friends instead of animals.
E three guests, F who cooks osh, G mother-in-law in the lift.  python3 chats26.py EFG [--stills=..] -> out/reel-<x>.mp4"""
import json, os, sys
import cv2, numpy as np
import reel_audio as ra, reels26 as r26, casting as c
from casting import BADGE, D, G, Z
R = r26.R; K, LV, SK = ra.K, ra.LV, ra.SK
F = '__me__'
E_ = [(2.1, 'Далер', 'Ма бо бародарм меом', 4), (3.5, 'Сино', 'Мо чор кас 😁', 8), (4.8, 'Фаррух', 'Амакм хам меоя', 9), (6.1, '+992 ** *** ** 07', 'Салом, ма чураи Далер', 10), (7.4, '+992 ** *** ** 07', 'Мо да рохем 🚐', 17), (9.3, 'Занм ❤️', 'Чанд кас шуд?', 17), (11.2, F, 'Се кас', 17)]
F_ = [(0, 'Фаррух', 'Бачахо, 31 ки ош мекна?'), (1.9, 'Далер', 'Ма не, дастм дард мекна'), (3.8, 'Сино', 'Ма факат мехурм 😂'), (5.6, 'Фаррух', 'Комрон, ту чи?'), (8.4, None, 'Комрон аз группа баромад')]
G_ = [(0, 'Занм ❤️', 'Хонаи?'), (1.3, F, 'Ха, дам гирифта истодам'), (3.0, 'Занм ❤️', 'Хона тоза?'), (4.4, F, 'Тозаи тоза 👍'), (6.0, 'Занм ❤️', 'Хуб. Модарм меоя'), (7.5, F, 'Кай?'), (8.9, 'Занм ❤️', 'Да лифт')]
COL = {'Далер': '#c2571a', 'Сино': '#7a3fb0', 'Фаррух': '#0f7d5b', 'Занм ❤️': '#c02f5d'}
S = r26.S + f'''.m{{position:absolute;max-width:850px;padding:22px 32px 24px;border-radius:38px;font:600 58px/1.22 M,'Noto Color Emoji';color:#15211b;background:#fff;box-shadow:0 6px 18px rgba(0,0,0,.14);opacity:0}}.m b{{display:block;font:800 34px/1.25 M,'Noto Color Emoji';margin-bottom:4px}}.m.me{{background:#cdebd6}}.m.sy{{background:#24352c;color:#fff;font-size:42px;border-radius:60px;padding:18px 36px;white-space:nowrap}}.m s{{text-decoration:none;color:#2f8f68;font-size:40px;margin-left:18px;letter-spacing:-.25em}}
.hk{{position:absolute;left:60px;right:60px;text-align:center;font:800 62px/1.16 M;letter-spacing:-.02em}}.dots i{{display:inline-block;width:20px;height:20px;border-radius:50%;background:#8a978f;margin:0 6px}}
.hd{{position:absolute;left:0;top:0;width:1080px;height:560px;background:{G};box-shadow:0 8px 30px rgba(0,0,0,.2)}}.av{{width:108px;height:108px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:800 50px M,'Noto Color Emoji';background:#f0c04f;color:#14261d;flex:none}}'''
def bub(i, m):
    t, who, tx = m[:3]
    if who is None: return f'<div class="m sy" id="m{i}">{tx}</div>'
    return f'<div class="m{" me" if who == F else ""}" id="m{i}">' + ('' if who == F else f'<b style="color:{COL.get(who, "#55645b")}">{who}</b>') + tx + ('<s>✓✓</s>' if who == F else '') + '</div>'
def head(hook, av, name, sub): return f'<div class="hd"><div class="hk" style="top:236px">{hook}</div></div><div style="position:absolute;left:0;top:560px;width:1080px;height:150px;background:#fff;box-shadow:0 4px 14px rgba(0,0,0,.08);display:flex;align-items:center;gap:26px;padding-left:44px;color:#15211b"><div class="av">{av}</div><div><div class="m8" style="font-size:44px;font-family:M,\'Noto Color Emoji\'">{name}</div><div class="m5" id="ty" style="font-size:32px;color:#4d8a6c">{sub}</div></div></div>'
PAT = 'background:#ebe5d6;background-image:radial-gradient(circle at 20px 20px,rgba(31,92,69,.09) 5px,transparent 6px),radial-gradient(circle at 62px 62px,rgba(31,92,69,.06) 9px,transparent 10px);background-size:84px 84px'
def end(img, a, b, cc, d): return f'<div class="sc" style="background:{G}">' + (f'<img class="f" src="{img}" style="object-fit:cover"><div class="ab" style="inset:0;background:linear-gradient(rgba(10,26,19,.82),rgba(10,26,19,.45) 45%,rgba(10,26,19,.72))"></div>' if img else '') + f'<div class="ab m9" id="z1" style="left:70px;right:70px;top:310px;font-size:106px;letter-spacing:-.035em;line-height:1.04">{a}</div><div class="ab m8" id="z2" style="left:74px;right:70px;top:{b[0]}px;font-size:60px;line-height:1.22">{b[1]}</div><div class="ab m8" id="z3" style="left:70px;top:{cc[0]}px;font-size:54px;background:#fff;color:{G};padding:26px 42px;border-radius:44px;line-height:1.25">{cc[1]}</div>' + r26.B(f'left:74px;top:{d}px', i='id="z4"') + '</div>'
JE = '''function En(u){const y=(id,s)=>T(id,`translateY(${m(80,0,o((u-s)*2.6))}px)`,c((u-s)*5+(s?0:.3)));y('z1',0);y('z2',.7);T('z3',`rotate(-1.5deg) scale(${sp((u-1.4)*2.2)})`,u>1.4?1:0);T('z4','',c((u-1.9)*3))}
const el=M.map((_,i)=>$('m'+i));function pos(){const g=22;return el.map(e=>e.offsetHeight+g)}'''
JCHAT = '''function R(t){const n=t<END?0:1;show(n);if(n)return En(t-END);const hs=pos();let y=TOP;M.forEach((q,i)=>{const e=el[i],u=t-q[0]+(i?0:.4),k=sp(u*3,6,10),sy=q[1]===null,me=q[1]==='__me__';e.style.left=me?'auto':sy?'50%':'44px';e.style.right=me?'44px':'auto';e.style.transformOrigin=me?'100% 100%':sy?'0 50%':'0 100%';e.style.top=(y+(sy?26:0))+'px';T(e,`${sy?'translateX(-50%) ':''}scale(${u>0?m(.3,1,k):0})`,u>0?1:0);y+=hs[i]});
const z=io((t-PUN)/1.2);T('cam',`translate(${CX*z}px,${CY*z}px) scale(${1+z*ZM})`);const w=TYP.find(q=>t>q[0]&&t<q[1]);$('ty').innerHTML=w?w[2]+' менависад<span style="letter-spacing:2px">'+'.'.repeat(1+Math.floor(t*3)%3)+'</span>':SUB;}'''
JMAN = '''function R(t){const n=t<END?0:1;show(n);if(n)return En(t-END);const hs=pos();const V=M.filter(q=>t>q[0]).length;let y=0;const ys=[];M.forEach((q,i)=>{ys.push(y);y+=hs[i]});
let sh=0;for(let i=1;i<M.length;i++){const lim=ys[i]+hs[i]-440;if(lim>0)sh=m(sh,Math.max(sh,lim),o((t-M[i][0])*3))}
M.forEach((q,i)=>{const e=el[i],u=t-q[0],k=sp(u*3,6,10),me=q[1]==='__me__',yy=400+ys[i]-sh;e.style.left=me?'auto':'50px';e.style.right=me?'50px':'auto';e.style.transformOrigin=me?'100% 100%':'0 100%';e.style.top=yy+'px';T(e,`scale(${u>0?m(.3,1,k):0})`,u>0?c((yy-330)/70+1)*(yy<300?0:1):0)});
let N=3,lt=-9;M.forEach(q=>{if(t>q[0]+.15&&q[3]!=N){N=q[3];lt=q[0]+.15}});$('num').textContent=N;T('cnt',`rotate(-4deg) scale(${1+Math.max(0,.45-(t-lt))*1.1})`);
const z=io((t-9.3)/2.4);T('bgm',`scale(${1.02+t*.006+z*.42}) translate(${-z*40}px,${z*20}px)`);T('dk','',z*.35);T('cnt',$('cnt').style.transform,1-c((t-11.1)*0));$('hook').style.opacity=1-c((t-1.75)*4)}'''
def html():
    cam = lambda h, ms: f'<div class="sc"><div id="cam" class="ab" style="inset:0 0 -900px 0;transform-origin:540px 960px;{PAT}">{h}{"".join(bub(i, m) for i, m in enumerate(ms))}</div></div>'
    q = lambda ms: 'const M=' + json.dumps(ms, ensure_ascii=False) + ';'
    e = f'<div class="sc"><img class="f" id="bgm" style="transform-origin:52% 44%" src="e1.jpg"><div class="ab" id="dk" style="inset:0;background:#0b1712;opacity:0"></div><div class="ab" style="left:0;right:0;top:0;height:900px;background:linear-gradient(rgba(11,23,18,.72),rgba(11,23,18,.35) 60%,transparent)"></div><div id="hook" class="ab m9" style="left:60px;right:60px;top:270px;text-align:center;font-size:84px;letter-spacing:-.03em;line-height:1.08">Ба занм гуфтм:<br>«Се кас меоя»</div>{"".join(bub(i, m) for i, m in enumerate(E_))}<div id="cnt" class="ab m9" style="left:56px;top:1400px;background:#f0c04f;color:#14261d;font-size:60px;padding:22px 40px;border-radius:30px;box-shadow:0 14px 34px rgba(0,0,0,.35)">Мехмон: <span id="num" style="font-size:96px;vertical-align:-10px">3</span></div></div>' + end('e_chef.jpg', 'Барои 17 кас<br>ки ош мекна?', (610, 'Бехтарин ошпази чурахота<br>отметить кун 👇'), (850, 'Ищем поваров.<br>Напишите «МАСТЕР»'), 1090)
    f = cam(head('Вакте ки 31-ум<br>касе ош намекна:', '🔥', 'Чурахо', 'Далер, Комрон, Сино, шумо'), F_) + end('e_chef.jpg', 'Да чурахота<br>ки ошпаз?', (610, 'Бехтаринша<br>отметить кун 👇'), (850, 'Ищем поваров.<br>Напишите «МАСТЕР»'), 1090)
    g = cam(head('Вакте ки занат мега:<br>«Хона тоза?»', '❤️', 'Занм ❤️', 'онлайн'), G_) + end('', 'Хушдоман<br>да лифт? 😅', (590, 'Уборкара пешаки<br>заказ кун.'), (790, 'Напишите «ХОЧУ»<br>в Direct'), 1030)
    com = "const TOP=750,"
    return {'E': (e, q(E_) + 'const END=13.2;' + JE + JMAN, 17.6), 'F': (f, q(F_) + com + "PUN=8.5,END=10.9,CX=150,CY=-280,ZM=.28,SUB='Далер, Комрон, Сино, шумо',TYP=[[1,1.8,'Далер'],[2.9,3.7,'Сино'],[6.5,8.2,'Комрон']];" + JE + JCHAT, 15.6), 'G': (g, q(G_) + com + "PUN=9.1,END=11.6,CX=70,CY=-430,ZM=.18,SUB='онлайн',TYP=[[2.2,2.9,'Занм'],[5.1,5.9,'Занм'],[8,8.8,'Занм']];" + JE + JCHAT, 16.2)}
def music(k, ms, stop, end_, dur, punch):
    """light hip-hop beat, 92 bpm; stops at the punch line and returns on the end card"""
    bpm = 92; b = 60 / bpm; ch = [(45, [57, 60, 64, 67]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 65])]; ep, bs, dr, pl = [], [], [], []
    for i in range(int(dur / (4 * b)) + 1):
        r, cc = ch[i % 4]; t = i * 4; ep += [(t, 1.4, cc, 66), (t + 2.5, 1., cc, 54)]; bs += [(t, .7, r - 9 if r > 47 else r - 5 + 0, 100) if 0 else (t, .7, r - 12, 104), (t + 1.75, .3, r - 12, 80), (t + 2.5, .6, r - 5, 92)]
        dr += [(t + o, .2, 36, v) for o, v in ((0, 118), (1.75, 80), (2.5, 104))] + [(t + o, .2, 38, 104) for o in (1, 3)] + [(t + o, .2, 39, 70) for o in (1, 3)] + [(t + j * .5 + (.06 if j % 2 else 0), .1, 42, 74 if j % 2 == 0 else 50) for j in range(8)]
        for j, n in enumerate((cc[3] + 12, cc[2] + 12, cc[1] + 12, cc[2] + 12)): pl.append((t + .5 + j * .75, .3, n, 74))
    x = ra.midi(k, bpm, [(4, 92, 48, ep), (33, 112, 64, bs), (45, 84, 86, pl), ('drums', 108, 64, dr)]); g = np.ones(int(dur * ra.SR) + 1); a, z = int(stop * ra.SR), int(end_ * ra.SR); g[a:z] = 0; g[a:a + 1200] = np.linspace(1, 0, 1200); x = x[:len(g)] * g[:len(x), None]; mm = ra.Mix(dur); mm.music(x, .8)
    for i, q in enumerate(ms):
        if q[0] > .05: mm.fx(q[0], K + ('notifications/notification-message-out-clear.wav' if q[1] == F else 'notifications/notification-message-in-clear.wav'), .5)
    mm.fx(stop, SK + 'vinyl-scratch.wav', .55); punch(mm); mm.fx(end_, K + 'pops/pop-large-in.wav', .5); mm.fx(end_ + 1.4, K + 'notifications/notification-success-sparkle.wav', .35); mm.save(k, 1.2)
if __name__ == '__main__':
    c.H = 1920
    if not os.path.exists(f'{R}/e1.jpg'):
        c.bg(813, 1.5, -153, 790, 'r/e1'); im = cv2.imread(f'{D}/build/chef.jpg'); s = max(1080 / im.shape[1], 1920 / im.shape[0]); im = cv2.resize(im, None, fx=s, fy=s); cv2.imwrite(f'{R}/e_chef.jpg', im[:1920, :1080], [1, 92])
    st = [x for x in sys.argv if x.startswith('--stills=')]; V = html(); r26.S = S; r26.V.update(V)
    A = {'E': lambda: music('E', E_, 9.2, 13.2, 17.6, lambda q: (q.fx(12.0, SK + 'bah-dum-tss-sting.wav', .6), [q.fx(t[0] + .15, K + 'pops/pop-small-in.wav', .3) for t in E_[:5]])), 'F': lambda: music('F', F_[:-1], 6.6, 10.9, 15.6, lambda q: (q.fx(8.4, K + 'notifications/notification-failure-fall.wav', .6), q.fx(9.2, SK + 'bah-dum-tss-sting.wav', .6))), 'G': lambda: music('G', G_, 8.85, 11.6, 16.2, lambda q: q.fx(9.7, SK + 'horn-fail-wah-wah-low.wav', .6, cut=1.8))}
    for k in sys.argv[1]:
        if st: r26.run(k, [float(x) for x in st[0][9:].split(',')])
        else: A[k](); r26.run(k)
