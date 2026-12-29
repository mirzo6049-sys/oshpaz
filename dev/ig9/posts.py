import sys
from mark import *
from playwright.sync_api import sync_playwright
K2='#0B0A09'
F="font-family:montserrat,Montserrat,sans-serif;"
def w(t,x,y,s,c,ls=-.045,al='left',W=1080): return f'<p style="position:absolute;left:{x}px;top:{y}px;width:{W}px;text-align:{al};{F}font-weight:900;font-size:{s}px;line-height:1;letter-spacing:{ls*s:.1f}px;color:{c};white-space:nowrap">{t}</p>'
from PIL import ImageFont
_f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',1000); _f.set_variation_by_axes([900])
def fit(t,y,c,W_=912,ls=-.045,x=None):
    l0,_,r0,_=_f.getbbox(t); s=W_/((r0-l0)/1000+ls*(len(t)-1)); return w(t,(540-W_/2)-l0/1000*s,y,s,c,ls)
def b(t,x,y,s,c,W=700,wt=600,al='left',lh=1.28): return f'<p style="position:absolute;left:{x}px;top:{y}px;width:{W}px;text-align:{al};{F}font-weight:{wt};font-size:{s}px;line-height:{lh};letter-spacing:{-.01*s:.1f}px;color:{c}">{t}</p>'
def im(n,y=0,x=0,W=1080): return f'<img src="p/{n}" width="{W}" height="{W*4//3}" style="position:absolute;left:{x}px;top:{y}px;width:{W}px;height:{W*4//3}px">'
def lg(a=Y,c=W,x=64,y=1244,W_=250): return line(a,c,f'position:absolute;left:{x}px;top:{y}px;width:{W_}px;height:{W_*100/639:.1f}px')
def sh(y,h,c0,c1): return f'<div style="position:absolute;left:0;top:{y}px;width:1080px;height:{h}px;background:linear-gradient({c0},{c1})"></div>'
B='rgba(11,10,9,'
P=[
('1-usto','#EF9D06', im('team_g.jpg',-70)+fit('УСТО',118,K)+im('team_f.png',-70)+sh(850,500,B+'0)',B+'.92)')+b('Ищем поваров, уборщиков,<br>гидов и переводчиков',64,1078,45,W,W=950,wt=800,lh=1.18)+lg()+b('«МАСТЕР» в Direct',560,1239,36,Y,W=456,wt=800,al='right')),
('2-omadem','#000000', im('door_g.jpg',-130)+fit('ОМАДЕМ',110,W)+b('Повар, уборка, гид и переводчик<br>приходят к вам. Душанбе',64,1062,44,W,W=950,wt=700,lh=1.25)+lg()),
('3-toza','#D8D2C0', im('clean_g.jpg',-90)+fit('ТОЗА',160,K)+im('clean_f.png',-90)+sh(820,530,B+'0)',B+'.94)')+b('Уборка квартир, домов и окон',64,1156,44,W,W=950,wt=800)+lg()),
('4-osh',K2, im('chef_g.jpg',0)+fit('ОШ',128,Y)+im('chef_f.png',0)+sh(760,300,B+'0)',B+'1)')+f'<div style="position:absolute;left:0;top:1060px;width:1080px;height:290px;background:{K2}"></div>'+b('Повар приедет<br>и приготовит у вас дома',64,1086,50,W,W=950,wt=800,lh=1.16)+lg()),
('5-oson',Y, fit('ОСОН',96,K,952)+''.join(f'<div style="position:absolute;left:64px;top:{y-34}px;width:952px;height:5px;background:{K}"></div>'+w(n,64,y,120,K)+b(t,236,y+4,46,K,W=780,wt=800,lh=1.18) for n,t,y in (('1','Выберите услугу<br>и день',534),('2','Посмотрите цену<br>до заказа',756),('3','Специалист подтвердит<br>и придёт',978)))+lg(K,K)+b('Ссылка в профиле',560,1239,36,K,W=456,wt=800,al='right')),
('6-raftem','#8FB4C6', im('guide_g.jpg',-90)+sh(0,620,'rgba(16,52,72,.62)','rgba(16,52,72,0)')+fit('РАФТЕМ',352,W)+im('guide_f.png',-90)+sh(900,450,B+'0)',B+'.85)')+b('Гид по Душанбе и горам Таджикистана',64,1156,42,W,W=950,wt=800)+lg()),
('7-fahmo',K2, im('trans_g.jpg',-90)+fit('ФАҲМО',150,W)+sh(800,550,B+'0)',B+'.95)')+b('Переводчик на встречу,<br>в поездку и для документов',64,1086,48,W,W=950,wt=800,lh=1.18)+lg()),
('8-elvora',W, stack(K,K).join([f'<svg style="position:absolute;left:64px;top:330px;width:952px;height:626px" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 318 209">','</svg>'])+b('Раньше <span style="text-decoration:line-through">Oshpaz.tj</span>',64,150,60,K,W=950,wt=800)+b('Новое имя. Повар, уборка,<br>гид и переводчик, как и раньше.',64,1040,46,K,W=950,wt=700,lh=1.25)+f'<div style="position:absolute;left:64px;top:1244px;width:952px;height:39px;background:{Y}"></div>'),
('9-mehmon','#000000', im('glove_g.jpg',-60,-40,1160)+fit('БАЪДИ',96,W)+fit('МЕҲМОН',330,Y)+b('Гости ушли.<br>Остальное<br>уберём мы.',64,770,54,W,W=520,wt=800,lh=1.18)+lg()),
]
def html(fonts=''):
    return f'<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><title>ELVORA Instagram</title><meta name="hz:slide-selector" content=".post"><meta name="hz:canvas-width" content="1080"><meta name="hz:canvas-height" content="1350">{fonts}<style>*{{margin:0;padding:0;box-sizing:border-box}}.post{{position:relative;width:1080px;height:1350px;overflow:hidden}}</style></head><body>'+''.join(f'<div class="post" id="{n}" data-canvas-width="1080" data-canvas-height="1350" style="background:{c}">{h}</div>' for n,c,h in P)+'</body></html>'
if __name__=='__main__':
    import os; os.makedirs('out',exist_ok=True); open('elvora.html','w').write(html())
    with sync_playwright() as p:
        br=p.chromium.launch(); g=br.new_page(viewport={'width':1080,'height':1350}); g.goto('file:///home/claude/upload/ig2/elvora.html'); g.evaluate('document.fonts.ready')
        for n,_,_ in P: g.locator(f'[id="{n}"]').screenshot(path=f'out/{n}.png')
        br.close()
    os.system('montage '+' '.join(f'out/{n}.png' for n,_,_ in P)+' -resize 480x -geometry +6+6 -tile 3x3 -background white grid.jpg')
