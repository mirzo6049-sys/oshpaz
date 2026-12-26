#!/usr/bin/env python3
"""Four Reels of 26.12: A interview, B guest types, C penguins, D 1 January.  python3 reels26.py A [--stills=0.5,3.2]
Needs reel_assets.py and reel_audio.py first. -> out/reel-<x>.mp4"""
import os, subprocess, sys
from casting import CSS, BADGE, Z, D, G
from playwright.sync_api import sync_playwright
R = f'{Z}/r'; W, H, FPS = 1080, 1920, 30
S = CSS + f'''@font-face{{font-family:K;src:url(../caveat-cyrillic-700-normal.woff2);unicode-range:U+0400-04FF}}@font-face{{font-family:K;src:url(../caveat-latin-700-normal.woff2);unicode-range:U+0000-03FF,U+2000-22FF}}
html,body,#v{{width:{W}px;height:{H}px;color:#fff;background:#111}}.sc{{position:absolute;inset:0;overflow:hidden;display:none}}.sc>img.f{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}.ab{{position:absolute}}
.b{{position:absolute;display:flex;align-items:center;gap:16px;font-size:40px;text-shadow:0 2px 14px rgba(0,0,0,.55)}}.b img{{width:78px;height:78px;border-radius:50%}}
.p{{position:absolute;width:880px;background:linear-gradient(160deg,#fffdf7,#f3ecdd);color:#1b1b1b;padding:50px 54px 44px;box-shadow:0 2px 3px rgba(0,0,0,.25),0 30px 60px rgba(0,0,0,.38)}}
.p:before{{content:"";position:absolute;left:50%;top:-28px;width:210px;height:60px;margin-left:-105px;background:rgba(236,222,178,.85);transform:rotate(-2deg);box-shadow:0 2px 6px rgba(0,0,0,.18)}}
.h{{display:flex;justify-content:space-between;font-size:35px;border-bottom:5px solid #1b1b1b;padding-bottom:18px;margin-bottom:24px}}
.r{{display:flex;align-items:baseline;gap:20px;border-bottom:2px solid #cfc6b2;padding:3px 0 5px}}.r i{{font:600 31px M;color:#6d675a;width:216px;flex:none}}.r u{{font:700 71px/1.12 K;color:#1c3a8a;text-decoration:none;white-space:nowrap;padding-right:14px}}
.s{{position:absolute;right:24px;bottom:-58px;border:10px double {G};color:{G};font-size:66px;padding:8px 28px;border-radius:14px;background:rgba(255,253,247,.94)}}
.n{{display:flex;gap:28px;align-items:center;padding:24px 28px;border-radius:44px;background:rgba(250,250,246,.95);color:#141414;box-shadow:0 14px 40px rgba(0,0,0,.25);position:absolute;left:70px;width:940px}}.n .q{{width:104px;height:104px;border-radius:28px;background:#8d938c;display:flex;align-items:center;justify-content:center;flex:none}}
.bb{{position:absolute;background:#fff;color:#141414;border-radius:52px;padding:32px 44px;font-size:56px;box-shadow:0 14px 34px rgba(0,30,20,.3);white-space:nowrap}}.bb svg{{position:absolute;width:84px;height:72px}}'''
JS = '''const $=i=>document.getElementById(i),c=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),o=x=>1-Math.pow(1-c(x),3),io=x=>{x=c(x);return x*x*(3-2*x)},
sp=(x,k=5,w=11)=>x<=0?0:1-Math.exp(-k*x)*Math.cos(w*x),m=(a,b,k)=>a+(b-a)*k,T=(e,s,op)=>{e=typeof e=='string'?$(e):e;e.style.transform=s;if(op!==undefined)e.style.opacity=op},
wipe=(e,k)=>{$(e).style.clipPath=`inset(-20% ${100-100*c(k)}% -20% -5%)`},show=n=>document.querySelectorAll('.sc').forEach((e,i)=>e.style.display=i==n?'block':'none');'''
B = lambda st, c='#fff', i='': f'<div class="b m8" {i} style="{st};color:{c}{";text-shadow:none" if c != "#fff" else ""}"><img src="{BADGE}">oshpaz.tj</div>'
# ---------- A
C = [('повар', 'пробует всё со стола', 'гостям не осталось', 'left:80px;top:268px', -2.5, '50% 82%'), ('уборка', 'съел диван', 'стало просторнее', 'left:100px;top:1080px', 1.6, '50% 70%'), ('гид', 'вырос в горах', 'ушёл без группы', 'left:110px;top:300px', 2.2, '50% 78%'), ('переводчик', 'говорит весь день', 'только повторяет', 'left:80px;top:268px', -1.8, '62% 88%')]
a = '<div class="sc"><img class="f" id="a0" src="a1.jpg"><div id="at" class="ab m9" style="left:80px;top:300px;font-size:136px;letter-spacing:-.035em;white-space:nowrap">Мы искали<br>мастеров.</div><div id="au" class="ab m8" style="left:84px;top:606px;font-size:68px">Пришли вот эти.</div></div>'
for i, (j, e, w, st, rot, org) in enumerate(C, 1):
    dark = '<div class="ab" style="inset:0;background:linear-gradient(transparent 66%,rgba(14,8,6,.96) 80%)"></div>' if i == 2 else ''
    a += f'<div class="sc"><div class="ab" id="aw{i}" style="inset:0"><img class="f ab" style="width:{W}px;height:{H}px" src="a{i+1}.jpg"><img class="ab" id="af{i}" style="left:0;top:0;width:{W}px;height:{H}px;transform-origin:{org}" src="a{i+1}_f.png">{dark}</div><div class="p" id="ap{i}" style="{st}"><div class="h m9"><span>АНКЕТА</span><span>Кандидат №{i}</span></div><div class="r"><i>Должность</i><u id="x{i}1">{j}</u></div><div class="r"><i>Опыт</i><u id="x{i}2">{e}</u></div><div class="r" style="margin-bottom:44px"><i>Итог</i><u id="x{i}3">{w}</u></div><div class="s m9" id="as{i}">НЕ ПРИНЯТ</div></div></div>'
a += f'<div class="sc"><img class="f" src="a6.jpg"><img class="f" id="af5" style="transform-origin:45% 100%" src="a6_f.png"><div id="ae" class="ab m9" style="left:0;right:0;top:262px;text-align:center;color:#141414;font-size:132px;letter-spacing:-.04em">Нужны люди</div><div class="p" id="ap5" style="left:90px;width:900px;top:500px;padding-bottom:48px"><div class="h m9"><span>АНКЕТА</span><span>Кандидат №5</span></div><div class="r"><i>Имя</i><u id="x51">ваше</u></div><div class="m6" style="font-size:38px;margin-top:28px">Повар · Уборка · Гид · Переводчик</div><div class="m8" style="font-size:52px;margin-top:20px;color:{G};line-height:1.25">Напишите «МАСТЕР»<br>в Direct. Это бесплатно</div></div></div>'
JA = '''const ROT=[-2.5,1.6,2.2,-1.8];function R(t){const n=Math.min(5,Math.floor(t/3)),u=t-n*3;show(n);
if(n==0){T('a0',`scale(${1.06+t*.022}) translate(${Math.sin(t*9)*3*(t>1?1:0)}px,${t>1&&t<2.2?-Math.abs(Math.sin((t-1)*8.4))*16:0}px)`);T('at',`translateY(${m(40,0,o(t*4+.55))}px)`,c(t*5+.5));T('au',`scale(${sp((t-.95)*2.2)})`,t>.95?1:0);$('au').style.transformOrigin='0 50%'}
else if(n<5){const i=n,st=u-2.25,k=o(u/.3),sh=st>0&&st<.35?(1-st/.35):0,bt=Math.abs(Math.sin(u*Math.PI/.375*.5));
T('aw'+i,`translate(${m(1080,0,k)+Math.sin(st*90)*16*sh}px,${Math.cos(st*75)*14*sh}px) scale(${1.03+u*.012+sh*.04})`);
const re=st>0?sp(st*1.6,4,9):0;const mv={1:`rotate(${-1+2*Math.sin(u*4.2)*.6-re*2}deg) translateY(${-bt*7}px)`,2:`rotate(${(u%1.5<.75?2.2:-2.2)*(st>0?0:1)}deg) translateY(${re*26}px)`,3:`translate(${st>0?st*st*1500:Math.sin(u*2)*4}px,${st>0?-Math.abs(Math.sin(st*22))*26:-bt*5}px)`,4:`translateY(${bt*30}px) rotate(${bt*3.4}deg)`};T('af'+i,mv[i]);
T('ap'+i,`translateY(${m(i==2?900:-900,0,sp((u-.06)*2.1,5,8))}px) rotate(${ROT[i-1]+sh*1.6}deg) scale(${1-sh*.025})`);
wipe('x'+i+1,(u-.3)/.3);wipe('x'+i+2,(u-.75)/.4);wipe('x'+i+3,(u-1.3)/.4);const z=o(st/.1);T('as'+i,`rotate(-9deg) scale(${m(2.6,1,z)})`,st>0?c(st*20):0)}
else{T('af5',`translateY(${m(700,0,sp((u-.1)*1.7,4.2,8))}px) rotate(${Math.sin(u*2.4)*1.2}deg)`);T('ae',`scale(${sp(u*2.4+.12)})`);T('ap5',`translateY(${m(-1200,0,sp((u-.35)*1.8,5,7))}px) rotate(-1.5deg)`,u>.3?1:0);wipe('x51',(u-1.1)/.5)}}'''
# ---------- B
Y, K_, CR, MU, PE, MI = '#ecbb47', '#14261d', '#f6f3ec', '#e8b04a', '#f0a985', '#a9d6bc'
GU = [('s1', 1420, 'Я приду один', G, CR, K_), ('s2', 1100, 'Я дома поел', PE, K_, CR), ('s3', 1120, 'А где оливье?', MI, G, '#fff'), ('s4', 760, 'Сделай погромче!', Y, K_, CR), ('s8', 1100, 'Я на пять минут прилягу', CR, G, '#fff'), ('s6', 1120, 'Ещё по чаю?', MI, K_, CR)]
def guest(i, im, w, q, bg, band, tx, lab):
    return f'<div class="sc" style="background:{bg}"><div class="ab" id="br{i}" style="left:-700px;top:-300px;width:2480px;height:2480px;opacity:.13;background:repeating-conic-gradient({band} 0 9deg,transparent 9deg 18deg);border-radius:50%"></div><img class="ab" id="bi{i}" style="width:{w}px" src="{im}.png"><div class="ab" id="bb{i}" style="left:-20px;width:1120px;top:1216px;height:330px;background:{band};transform:rotate(-2deg);box-shadow:0 -10px 40px rgba(0,0,0,.16);display:flex;align-items:center;justify-content:center;text-align:center;color:{tx}"><div id="bq{i}" class="m9" style="font-size:{104 if len(q) < 17 else 88}px;letter-spacing:-.035em;line-height:1.05;width:980px">{q}</div></div><div class="ab m9" id="bl{i}" style="left:70px;top:256px;font-size:50px;background:#fff;color:#141414;padding:16px 34px;border-radius:60px;box-shadow:0 10px 26px rgba(0,0,0,.18)">{lab}</div></div>'
b_ = f'<div class="sc" style="background:{G}"><div class="ab" id="br0" style="left:-700px;top:-300px;width:2480px;height:2480px;opacity:.16;background:repeating-conic-gradient(#fff 0 9deg,transparent 9deg 18deg);border-radius:50%"></div><div class="ab m9" id="h1" style="left:0;right:0;top:330px;text-align:center;font-size:178px;letter-spacing:-.045em;line-height:.98">Типы<br>гостей</div><div class="ab m9" id="h2" style="left:50%;top:720px;margin-left:-400px;width:800px;text-align:center;font-size:80px;background:{Y};color:{K_};padding:20px 0;border-radius:24px">на Новый год</div><img class="ab" id="h3" style="width:1000px;left:40px;top:960px" src="s2.png"></div>'
b_ += ''.join(guest(i, im, w, f'«{q}»', bg, bd, tx, f'Гость №{i}') for i, (im, w, q, bg, bd, tx) in enumerate(GU, 1)) + guest(7, 's7', 1000, 'Это вы<br>1 января', Y, K_, CR, 'А это хозяин')
b_ += f'<div class="sc" style="background:{G}"><div class="ab" id="br8" style="left:-700px;top:-300px;width:2480px;height:2480px;opacity:.1;background:repeating-conic-gradient(#fff 0 9deg,transparent 9deg 18deg);border-radius:50%"></div><div class="ab m9" id="e1" style="left:80px;right:60px;top:300px;font-size:122px;letter-spacing:-.04em;line-height:1">Гости ваши.<br>Уборка наша.</div><div class="ab m8" id="e2" style="left:80px;top:690px;font-size:60px;background:#fff;color:{G};padding:26px 44px;border-radius:80px">Напишите «ХОЧУ» в Direct</div><img class="ab" id="e3" style="width:940px;left:70px;top:900px" src="s8.png">' + B('left:84px;top:1480px', i='id="e4"') + '</div>'
JB = '''const Q=1.875,X=[0,[-20,560],[-10,430],[-10,560],[160,250],[-10,560],[-20,650],[40,430]];function R(t){const n=Math.min(8,Math.floor(t/Q)),u=t-n*Q,bt=Math.exp(-((t%(Q/4))/(Q/4))*4);show(n);T('br'+n,`rotate(${t*14}deg)`);
if(n==0){T('h1',`scale(${sp(u*2.2+.25)*(1+bt*.025)})`);T('h2',`rotate(-3deg) scale(${sp((u-.45)*2.4)})`,u>.45?1:0);T('h3',`translateY(${m(900,0,sp((u-.1)*1.9,5,8))}px) scale(${1+bt*.02})`)}
else if(n<8){const [x,y]=X[n];let mv=`translate(${x}px,${y+m(1000,0,sp(u*2,5,8.5))}px) scale(${1+bt*.025}) rotate(${Math.sin(t*3.35)*1.2}deg)`;
if(n==1){const z=io((u-.7)/.45);mv=`translate(${m(-520,8,z)+m(900,0,o(u*3))}px,${m(380,640,z)-Math.abs(Math.sin(u*8))*10}px) scale(${m(1.6,.745,z)})`;$('bi1').style.transformOrigin='0 0'}
if(n==3)mv=`translate(${m(1200,x,sp(u*1.5,4,6))}px,${y+Math.sin(u*5)*18}px) rotate(${Math.sin(u*5)*3}deg)`;
if(n==4)mv=`translate(${x+Math.sin(u*34)*9}px,${y+m(1000,0,sp(u*2,5,8.5))-bt*26}px) rotate(${Math.sin(u*17)*5}deg)`;
if(n==5)mv=`translate(${x}px,${m(-900,y,sp(u*1.5,5,6))}px) scale(1,${1+Math.sin(u*3.4)*.018})`;
if(n==6)mv=`translate(${x}px,${y+m(700,0,o(u*1.3))}px) rotate(${Math.sin(u*3)*1.5}deg)`;
if(n==7)mv=`translate(${x}px,${y}px) scale(${1+io(u/1.8)*.16})`;
T('bi'+n,mv);T('bb'+n,`rotate(-2deg) translateY(${m(700,0,o(u*3.4))}px)`);T('bq'+n,`scale(${sp((u-(n==1?.08:.28))*2.6)*(1+bt*.015)})`,u>.1?1:0);T('bl'+n,`rotate(-3deg) scale(${sp((u-.05)*3)})`)}
else{T('e1',`translateX(${m(-1100,0,o(u*2.6))}px)`);T('e2',`rotate(-2deg) scale(${sp((u-.55)*2.2)*(1+bt*.02)})`,u>.55?1:0);T('e3',`translateY(${m(900,0,sp((u-.2)*1.8,5,7))}px) scale(1,${1+Math.sin(u*3)*.02})`);T('e4','',o((u-1)*2))}}'''
# ---------- C
c_ = '<div class="sc" style="background:radial-gradient(circle at 50% 12%,#45a883,#2c8465 45%,#17533f)"><div id="bu"></div><img class="ab" id="p1" style="width:560px" src="p1.png"><img class="ab" id="p2" style="width:900px" src="p2.png">'
TL = '<svg viewBox="0 0 70 60" style="{}"><path d="{}" fill="#fff"/></svg>'; DN = 'M0 0H56C52 26 60 44 70 58 36 52 10 30 0 0Z'; UP = 'M8 60H66C50 40 30 30 0 0 0 26 0 44 8 60Z'
c_ += f'<div class="bb m8" id="q1" style="left:64px;top:290px;transform-origin:40% 120%">Ты уверен, что Памир там?{TL.format("left:300px;top:calc(100% - 9px)", DN)}</div><div class="bb m8" id="q2" style="right:64px;top:1230px;transform-origin:30% -20%">{TL.format("left:120px;bottom:calc(100% - 9px)", UP)}Навигатор сказал: прямо</div><div class="bb m8" id="q3" style="left:64px;top:290px;transform-origin:40% 120%">Мы плывём третий день{TL.format("left:300px;top:calc(100% - 9px)", DN)}</div>'
c_ += '<div class="ab m9" id="t1" style="left:76px;top:560px;font-size:190px;letter-spacing:-.045em;line-height:.98">Возьмите<br>гида.</div><div class="ab m8" id="t2" style="left:80px;top:990px;font-size:58px;line-height:1.25">Гиды в Душанбе.<br>Напишите «ХОЧУ» в Direct</div>' + B('left:80px;top:1220px', i='id="t3"') + '</div>'
JC = '''const N=26,bu=$('bu');for(let i=0;i<N;i++){const e=document.createElement('div');const s=10+(i*37%46);e.style.cssText=`position:absolute;width:${s}px;height:${s}px;border-radius:50%;border:3px solid rgba(255,255,255,.35);background:rgba(255,255,255,.08)`;bu.appendChild(e)}
function R(t){show(0);[...bu.children].forEach((e,i)=>{const v=120+(i*53%170),y=1950-((t*v+i*211)%2050);e.style.transform=`translate(${(i*173)%1060+Math.sin(t*2+i)*18}px,${y}px)`});
const g=io((t-6.7)/.75),a=sp(t*1.1,3.4,4),b=sp((t-.35)*1.1,3.4,4);T('p1',`translate(${m(-700,40,a)+g*1300}px,${520+Math.sin(t*2.6)*20}px) rotate(${Math.sin(t*2.6)*4}deg)`);
const lk=t>3.1&&t<4.9?Math.sin((t-3.1)*9)*3:0;T('p2',`translate(${m(1200,120,b)-g*1400}px,${860+Math.sin(t*2.6+1.5)*20}px) rotate(${Math.sin(t*2.6+1.5)*3+lk}deg)`);
const P=(id,s,e)=>{const k=t<e?sp((t-s)*2.2):1-o((t-e)*7);T(id,`scale(${Math.max(0,k)})`,t>s&&k>0.02?1:0)};P('q1',1.2,4.8);P('q2',3.1,6.7);P('q3',5,6.7);
T('t1',`translateY(${m(90,0,o((t-7.05)*2.4))}px)`,c((t-7.05)*4));T('t2',`translateY(${m(60,0,o((t-7.6)*2.4))}px)`,c((t-7.6)*4));T('t3','',c((t-8.1)*3))}'''
# ---------- D
bell = '<svg width="62" height="62" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2M4 4 2 6M20 4l2 2"/></svg>'
nn = lambda i, ic, t, s: f'<div class="n" id="{i}" style="top:640px">{ic}<div style="flex:1"><div class="m8" style="font-size:46px">{t}</div><div class="m5" id="{i}s" style="font-size:38px;margin-top:4px">{s}</div></div></div>'
d_ = '<div class="sc"><img class="f" id="d0" style="transform-origin:45% 72%" src="d1.jpg"><div class="ab" style="inset:0;background:linear-gradient(rgba(6,24,16,.62),rgba(6,24,16,.12) 42%,rgba(6,24,16,0) 62%,rgba(6,24,16,.55))"></div><div id="dz" class="ab m9" style="left:560px;top:900px;font-size:90px">Z</div><div id="dz2" class="ab m9" style="left:640px;top:860px;font-size:120px">z</div><div class="ab m6" style="left:0;right:0;top:262px;text-align:center;font-size:50px">пятница, 1 января</div><div class="ab m8" id="dc" style="left:0;right:0;top:318px;text-align:center;font-size:226px;letter-spacing:-.04em;font-variant-numeric:tabular-nums">09:00</div>'
d_ += nn('n1', f'<div class="q">{bell}</div>', 'Помыть посуду', 'Будильник · после гостей') + nn('n2', f'<div class="q">{bell}</div>', 'Пропылесосить', 'Будильник · после гостей') + nn('n3', f'<img src="{BADGE}" style="width:104px;height:104px;border-radius:28px">', 'Уборка заказана', 'Oshpaz · спите дальше') + '<div class="ab m9" id="d1" style="left:70px;top:1370px;font-size:92px;letter-spacing:-.035em;line-height:1">Уборка после<br>праздника</div><div class="ab m8" id="d2" style="left:74px;top:1575px;font-size:50px">Напишите «ХОЧУ» в Direct</div></div>'
JD = '''const F=(a)=>{const h=Math.floor(a/60),q=Math.floor(a%60);return String(h).padStart(2,'0')+':'+String(q).padStart(2,'0')};
function R(t){show(0);const rg=t>1.8&&t<2.7||t>4.6&&t<5.5;T('d0',`scale(${1.05+t*.004+Math.sin(t*2)*.007}) translateX(${rg?Math.sin(t*80)*3:0}px)`);
$('dc').textContent=F(t<3.2?539+(t>=1.8?1:0):t<4.6?540+io((t-3.2)/1.3)*60:t<6?600:600+io((t-6)/1.4)*107);T('dc',`translateX(${rg?Math.sin(t*95)*6:0}px)`);
const al=(id,s)=>{const u=t-s,sw=o((u-1.15)/.35);T(id,`translate(${(u<.9?Math.sin(u*85)*7:0)+sw*0-m(0,1200,io((u-1.15)/.4))}px,${m(-260,0,sp(u*2.4))}px)`,u>0?1-c((u-1.45)*8):0)};al('n1',1.8);al('n2',4.6);
T('n3',`scale(${sp((t-7.6)*2)})`,t>7.6?1:0);const z=(id,ph)=>{const k=((t+ph)%2.4)/2.4;T(id,`translate(${k*90}px,${-k*200}px) scale(${.5+k*.7}) rotate(${Math.sin(k*6)*12}deg)`,(rg?0:1)*Math.sin(k*Math.PI)*.9)};z('dz',0);z('dz2',1.2);
T('d1',`translateY(${m(70,0,o((t-8.7)*2))}px)`,c((t-8.7)*3));T('d2',`translateY(${m(50,0,o((t-9.3)*2))}px)`,c((t-9.3)*3))}'''
V = {'A': (a, JA, 19.6), 'B': (b_, JB, 20.35), 'C': (c_, JC, 11.), 'D': (d_, JD, 13.4)}
def run(k, stills=None):
    h, js, dur = V[k]; f = f'{R}/{k}.html'; open(f, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{S}</style><div id="v">{h}</div><script>{JS}{js}</script>')
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': W, 'height': H}); q.goto('file://' + f); q.wait_for_timeout(900); q.evaluate("Promise.all([...document.images].map(i=>i.decode()))")
        if stills:
            for t in stills: q.evaluate(f'R({t})'); q.wait_for_timeout(60); q.screenshot(path=f'/tmp/st_{k}_{t}.jpg', type='jpeg', quality=90)
            b.close(); return
        n = round(dur * FPS); tmp = f'{R}/{k}_v.mp4'
        e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for i in range(n): q.evaluate(f'R({i / FPS})'); e.stdin.write(q.screenshot(type='jpeg', quality=92))
        e.stdin.close(); assert e.wait() == 0; b.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', f'{R}/{k}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', f'{D}/out/reel-{k}.mp4'], check=True); print(k, 'ok', flush=True)
if __name__ == '__main__':
    st = [x for x in sys.argv if x.startswith('--stills=')]
    for k in sys.argv[1]: run(k, [float(x) for x in st[0][9:].split(',')] if st else None)
