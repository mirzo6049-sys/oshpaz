"""Shared look for Oshpaz Reels: palette, fonts, ikat band, medallion, end card, animation runtime (JS)."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
IG = os.path.join(D, '..', 'ig')
sys.path.insert(0, IG)
from build import medallion_svg, ikat_band, C  # noqa: E402  (brand ornaments from the post builder)

W, H, FPS = 1080, 1920, 30
MONT = 'file:///usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
CORM = 'file://' + os.path.abspath(os.path.join(IG, 'fonts', 'CormorantGaramond.ttf'))
CORMI = 'file://' + os.path.abspath(os.path.join(IG, 'fonts', 'CormorantGaramond-Italic.ttf'))
BADGE = 'file://' + os.path.abspath(os.path.join(IG, 'logo_badge_src.png'))
KURUTOB = 'file://' + os.path.abspath(os.path.join(D, '..', 'src', 'assets', 'kurutob-src.jpg'))
GRAIN = 'file://' + os.path.join(D, 'grain.png')

CSS = f"""
@font-face{{font-family:M;src:url({MONT})}}
@font-face{{font-family:C;src:url({CORM})}}
@font-face{{font-family:CI;src:url({CORMI})}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#v{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:M;color:{C['cr']}}}
.a{{position:absolute;will-change:transform,opacity}}
.full{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}
.c{{left:0;width:{W}px;text-align:center}}
.m9{{font-family:M;font-weight:900;letter-spacing:-.01em;line-height:1.02}}
.m8{{font-family:M;font-weight:800;line-height:1.08}}
.m6{{font-family:M;font-weight:600;line-height:1.3}}
.m5{{font-family:M;font-weight:500;line-height:1.35}}
.cap{{font-family:M;font-weight:700;letter-spacing:.32em;text-transform:uppercase;font-size:26px}}
.sr{{font-family:C;font-weight:500;line-height:1.05}}
.si{{font-family:CI;font-style:italic;line-height:1.1}}
.gold{{color:{C['g']}}} .cream{{color:{C['cr']}}} .bord{{color:{C['b']}}} .ink{{color:{C['ink']}}}
.ikat{{position:absolute;left:0;bottom:0;width:{W}px;height:30px;z-index:50}}
#grain{{position:absolute;left:-200px;top:-200px;width:{W+400}px;height:{H+400}px;background:url({GRAIN});
  opacity:.07;mix-blend-mode:overlay;z-index:60;pointer-events:none}}
#vig{{position:absolute;inset:0;z-index:55;background:radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.35) 100%)}}
.chip{{display:inline-block;padding:22px 40px;border-radius:999px;border:2px solid currentColor}}
"""

JS = r"""
const E={lin:t=>t,out:t=>1-Math.pow(1-t,3),in:t=>t*t*t,io:t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,
 back:t=>{const c1=1.9,c3=c1+1;return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2)},
 el:t=>t===0?0:t===1?1:Math.pow(2,-10*t)*Math.sin((t*10-.75)*(2*Math.PI)/3)+1};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
function kf(t,keys,ease='io'){if(t<=keys[0][0])return keys[0][1];for(let i=1;i<keys.length;i++){if(t<=keys[i][0]){
 const [t0,v0]=keys[i-1],[t1,v1]=keys[i];return v0+(v1-v0)*E[ease]((t-t0)/(t1-t0))}}return keys[keys.length-1][1]}
const REST={x:0,y:0,s:1,r:0,o:1,b:0};
function mix(p,q,k){const o={};for(const n in REST){const a=(p[n]??REST[n]),c=(q[n]??REST[n]);o[n]=a+(c-a)*k}return o}
function apply(el,st){el.style.opacity=st.o;el.style.transform=`translate(${st.x}px,${st.y}px) scale(${st.s}) rotate(${st.r}deg)`;
 el.style.filter=st.b>0.05?`blur(${st.b}px)`:'none';el.style.visibility=st.o<=0.001?'hidden':'visible'}
function run(t){
 for(const it of ITEMS){const el=document.getElementById(it.id);if(!el)continue;
  const fi=it.fi??.45,fo=it.fo??.3,b=it.b??1e9;
  if(t<it.a||t>b){apply(el,{...REST,o:0});continue}
  const pin=E[it.ei||'out'](cl((t-it.a)/fi)),pout=E[it.eo||'in'](cl((t-(b-fo))/fo));
  let st=mix(it.from||{o:0,y:40},REST,pin);
  if(b<1e8)st=mix(st,it.to||{o:0},pout);
  apply(el,st)}
 const g=document.getElementById('grain');if(g){const f=Math.floor(t*30);g.style.transform=`translate(${(f*137)%200-100}px,${(f*251)%200-100}px)`}
 if(window.custom)custom(t);
}
window.seek=run;
"""


def page(body, items_js, custom_js='', bg='#000'):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body><div id="v" style="background:{bg}">{body}<div id="vig"></div><div id="grain"></div>
<div class="ikat">{ikat_band(W, 30)}</div></div>
<script>{JS}
const ITEMS={items_js};
{custom_js}
run(0);
</script></body></html>"""


def endcard(prefix, a, cta1, cta2, bg=None):
    """Same closing card in every Reel: medallion, badge, wordmark, two CTA lines. Returns (html, items)."""
    bg = bg or C['b']
    html = f"""
<div id="{prefix}bg" class="a full" style="background:radial-gradient(circle at 50% 38%,{C['b']} 0%,{C['bd']} 70%)"></div>
<div id="{prefix}med" class="a" style="left:{W/2-330}px;top:280px">{medallion_svg(660, 1.0, C['g'], .55)}</div>
<div id="{prefix}badge" class="a" style="left:{W/2-120}px;top:490px;width:240px;height:240px;border-radius:50%;overflow:hidden;
  background:{C['cr']};box-shadow:0 0 0 6px {C['g']}"><img src="{BADGE}" style="width:100%;height:100%;object-fit:cover"></div>
<div id="{prefix}wm" class="a c sr cream" style="top:1000px;font-size:150px">Oshpaz<span class="gold">.tj</span></div>
<div id="{prefix}tag" class="a c cap gold" style="top:1180px">ошпаз ба хона · ошпаз к вам домой</div>
<div id="{prefix}c1" class="a c m8 cream" style="top:1300px;font-size:50px;padding:0 90px">{cta1}</div>
<div id="{prefix}c2" class="a c m5 cream" style="top:1450px;font-size:36px;opacity:.8;padding:0 110px">{cta2}</div>
"""
    items = [
        dict(id=f'{prefix}bg', a=a, fi=.35, from_={'o': 0}),
        dict(id=f'{prefix}med', a=a + .05, fi=1.0, from_={'o': 0, 's': .7, 'r': -40}),
        dict(id=f'{prefix}badge', a=a + .2, fi=.6, ei='back', from_={'o': 0, 's': .4}),
        dict(id=f'{prefix}wm', a=a + .45, fi=.6, from_={'o': 0, 'y': 50}),
        dict(id=f'{prefix}tag', a=a + .7, fi=.5, from_={'o': 0, 'y': 20}),
        dict(id=f'{prefix}c1', a=a + 1.0, fi=.5, from_={'o': 0, 'y': 30}),
        dict(id=f'{prefix}c2', a=a + 1.3, fi=.5, from_={'o': 0, 'y': 30}),
    ]
    return html, items


def items_js(items):
    import json
    out = []
    for it in items:
        d = {k: v for k, v in it.items() if k not in ('from_', 'to_')}
        if 'from_' in it:
            d['from'] = it['from_']
        if 'to_' in it:
            d['to'] = it['to_']
        out.append(d)
    return json.dumps(out, ensure_ascii=False)


def sonic_logo(mix, at):
    """Audio signature at the end of every Reel: dum + three dutar notes."""
    from audio import dum, jingles
    mix.add(dum(1.0), at, 0, 1.0)
    mix.add(jingles(.3), at, .2)
    mix.melody([('D4', 2), ('F#4', 2), ('A4', 3), ('D5', 8)], at + .12, bpm=96, gain=.7, pan=0)
