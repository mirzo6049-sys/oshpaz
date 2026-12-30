#!/usr/bin/env python3
"""Builds the hosted (real backend) version of Oshpaz from the artifact source.
usage: build_web.py [src.html] [outdir]"""
import sys, re, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'src', 'assets')

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'build', 'private-chef2.html')
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/web'
s = open(SRC, encoding='utf8').read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit('PATCH FAILED (%d matches, expected %d): %s' % (n, count, old[:90]))
    s = s.replace(old, new)


def rep_re(pat, new, flags=re.S):
    global s
    m = re.findall(pat, s, flags)
    if len(m) != 1:
        raise SystemExit('REGEX PATCH FAILED (%d matches): %s' % (len(m), pat[:90]))
    s = re.sub(pat, lambda _m: new, s, count=1, flags=flags)


# ---------- head: manifest, icons, config, supabase ----------
rep('<title>ELVORA — услуги проверенных специалистов в Таджикистане</title>',
    '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#ffffff">'
    '<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">'
    '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes">'
    '<meta name="description" content="Повар на дом, уборка, гид и переводчик в Таджикистане. Выберите услугу, проверенного специалиста и удобное время.">'
    '<link rel="canonical" href="https://oshpaz.pages.dev/">'
    '<meta property="og:type" content="website"><meta property="og:site_name" content="ELVORA">'
    '<meta property="og:title" content="ELVORA — услуги проверенных специалистов в Таджикистане">'
    '<meta property="og:description" content="Повар на дом, уборка, гид и переводчик: выберите специалиста и удобное время.">'
    '<meta property="og:url" content="https://oshpaz.pages.dev/"><meta property="og:image" content="https://oshpaz.pages.dev/assets/img/og.jpg">'
    '<meta property="og:locale" content="ru_RU"><meta name="twitter:card" content="summary_large_image">'
    '<title>ELVORA — услуги проверенных специалистов в Таджикистане</title>'
    '<script src="config.js"></script><script src="vendor/supabase.js"></script>')

# ---------- globals ----------
rep("let D=EMPTY(),", "const SBM=!!(window.OSH_SB&&window.supabase);let SBID=null,sbBusy=false;let D=EMPTY(),")
rep("if(x)D=Object.assign(D,x.D||{});ses=localStorage.getItem('pc2s')",
    "if(x&&!SBM)D=Object.assign(D,x.D||{});ses=SBM?null:localStorage.getItem('pc2s')")
rep("const persist=()=>{clearTimeout(_pt);", "const persist=()=>{if(SBM)return;clearTimeout(_pt);")
rep("DB.collection(c).doc(id).set(o).catch(()=>toast('Не удалось сохранить в общую базу'))",
    "DB.collection(c).doc(id).set(o).catch(e=>{toast(SBM?sbErr(e):'Не удалось сохранить в общую базу');if(SBM&&DB&&DB.resync)DB.resync(c).then(()=>render())})")
rep("DB.collection(c).doc(id).delete().catch(()=>toast('Не удалось удалить'))",
    "DB.collection(c).doc(id).delete().catch(e=>{toast(SBM?sbErr(e):'Не удалось удалить');if(SBM&&DB&&DB.resync)DB.resync(c).then(()=>render())})")
# availability: other people's bookings arrive as anonymous busy slots
rep("const act=cid=>Object.values(D.orders).filter(o=>o.cid===cid&&o.st<3);",
    "const act=cid=>Object.values(D.orders).filter(o=>o.cid===cid&&(o.st<3||o.st===10)).concat(Object.values(D.busy||{}).filter(b=>b.cid===cid&&!D.orders[b.id]));")
rep("function banner(){return DB?''", "function banner(){return DB||SBM?''")

# unique ids across devices

# ---------- auth screen ----------
rep_re(r'<div class="lb">Ваша почта</div><input class="fld" id="gm".*?по адресу почты\. Клиенты и специалисты входят одинаково\.</div>',
       '${gOn()?`<button class="btn gbt" data-a="gsign">${GLOGO}<span>Войти через Google</span></button><div class="mut" style="margin:8px 0 0;text-align:center">${gIn()?\'Откроется браузер. Выберите свой аккаунт, и вы внутри.\':\'Без кода. Выберите свой аккаунт, и вы внутри.\'}</div><div class="gor"><span>или по почте</span></div>`:\'\'}'
       '<div class="lb">Ваша почта</div><input class="fld" id="gm" type="email" inputmode="email" placeholder="name@example.com" maxlength="120" autocomplete="email">'
       '<button class="btn${gOn()?\' alt\':\'\'}" data-a="sendcode">Получить код</button><div class="mut" style="margin-top:12px">'
       'Код придёт на почту. Если письма нет, проверьте папку «Спам». Клиенты и специалисты входят одинаково.</div>')
rep_re(r'<div class="note">\$\{gm\?\'Письмо пока не отправляется\. Демо-код для\':\'SMS-шлюз пока не подключён\. Демо-код для\'\} \$\{esc\(gm\?A\.email:A\.phone\)\}: <b>\$\{A\.code\}</b></div>',
       '<div class="note">${gm?\'Код отправлен на почту\':\'Код отправлен в Telegram на\'} <b>${gm?esc(A.email):\'+\'+esc(A.phone)}</b></div>')
rep('id="cd" inputmode="numeric" maxlength="4" placeholder="0000"',
    'id="cd" inputmode="numeric" maxlength="10" placeholder="000000" autocomplete="one-time-code"')

# ---------- handlers ----------
rep("else if(a==='sendcode'){", "else if(a==='sendcode'){if(SBM){sbSend();return}")
rep("else if(a==='verify'){", "else if(a==='gsign'){sbGoogle()}else if(a==='verify'){if(SBM){sbVerify();return}")
rep("else if(a==='logout'){ses=null;", "else if(a==='logout'&&SBM){trEnd();mpClose();Promise.race([Promise.all([PUSHAPI?PUSHAPI.off():0,trOffNow()]),new Promise(r=>setTimeout(r,1500))]).catch(()=>{}).then(()=>SB.auth.signOut())}else if(a==='logout'){ses=null;")
rep("function delAccount(id0){", "function delAccount(id0){if(SBM){sbDelAccount(id0);return}")
# ---------- glossary ----------
GL_NEW = """Войти через Google|Бо Google ворид шавед|Sign in with Google
Код отправлен в Telegram на|Рамз ба Telegram фиристода шуд ба|Code sent to Telegram at
Введите код из Telegram|Рамзро аз Telegram ворид кунед|Enter the code from Telegram
Введите код из письма|Рамзро аз нома ворид кунед|Enter the code from the email
Это время уже занято. Выберите другое|Ин вақт банд аст. Вақти дигар интихоб кунед|This time is already taken. Choose another
Нет доступа|Дастрасӣ нест|No access
Аккаунт уже существует|Аккаунт аллакай вуҷуд дорад|Account already exists
Проверьте параметры заказа|Параметрҳои фармоишро санҷед|Check the order details
Проверьте дату и время|Сана ва вақтро санҷед|Check the date and time
Эта дата уже прошла|Ин сана гузашт|This date has passed
Действие сейчас недоступно|Ин амал ҳоло дастнорас аст|This action is not available now
Отзыв уже оставлен или недоступен|Баҳо аллакай гузошта шудааст ё дастнорас аст|The review was already left or is unavailable
Заказ нельзя изменить|Фармоишро тағйир додан мумкин нест|The order cannot be changed
Вход не подтверждён. Войдите заново|Ворид тасдиқ нашуд. Аз нав ворид шавед|Sign-in not confirmed. Sign in again
Фото не подходит|Акс мувофиқ нест|The photo does not fit
Слишком большой объём данных|Ҳаҷми маълумот аз ҳад калон аст|Too much data
Слишком много попыток. Подождите минуту|Кӯшишҳо хеле зиёданд. Як дақиқа интизор шавед|Too many attempts. Wait a minute
Неверный или просроченный код|Рамз нодуруст ё мӯҳлаташ гузаштааст|Wrong or expired code
Вход по номеру пока не настроен на сервере|Воридшавӣ бо рақам ҳоло дар сервер танзим нашудааст|Phone sign-in is not set up on the server yet
Нет связи с сервером|Бо сервер алоқа нест|No connection to the server
Ошибка. Попробуйте ещё раз|Хато. Боз кӯшиш кунед|Error. Try again
Не удалось определить аккаунт|Аккаунтро муайян карда натавонистем|Could not identify the account
Не удалось войти через Google|Бо Google ворид шуда натавонистем|Could not sign in with Google
Код отправлен на почту|Рамз ба почта фиристода шуд|Code sent to your email
или|ё|or
Код придёт на почту. Если письма нет, проверьте папку «Спам». Клиенты и специалисты входят одинаково.|Рамз ба почта меояд. Агар нома набошад, папкаи «Спам»-ро санҷед. Муштариён ва мутахассисон якхела ворид мешаванд.|The code will arrive by email. If you do not see it, check your spam folder. Clients and specialists sign in the same way.
"""
rep("const GL=`", "const GL=`" + GL_NEW)


# ---------- privacy: processors ----------
rep("'Приложение предназначено для лиц от 18 лет.',", "'Приложение предназначено для лиц от 18 лет.','Сервисы-обработчики: письма с кодом входа отправляются через Gmail (Google), коды для входа по номеру — через Telegram, вход через Google выполняет Google, данные хранятся у Supabase (серверы в Индии, Мумбаи). Эти сервисы получают только то, что нужно для их работы.',")
rep("'Барнома барои шахсони аз 18-сола боло пешбинӣ шудааст.',", "'Барнома барои шахсони аз 18-сола боло пешбинӣ шудааст.','Хизматрасониҳои коркард: номаҳо бо рамзи воридшавӣ тавассути Gmail (Google) фиристода мешаванд, рамзҳо барои воридшавӣ бо рақам — тавассути Telegram, воридшавӣ тавассути Google аз ҷониби Google анҷом дода мешавад, маълумот дар Supabase (серверҳо дар Ҳиндустон, Мумбай) нигоҳ дошта мешавад. Ин хизматрасониҳо танҳо он чиро мегиранд, ки барои кори онҳо лозим аст.',")
rep("'The app is intended for people aged 18 and over.',", "'The app is intended for people aged 18 and over.','Service providers: sign-in code emails are sent through Gmail (Google), phone sign-in codes through Telegram, Google sign-in is handled by Google, and data is stored with Supabase (servers in India, Mumbai). These providers receive only what they need to operate.',")


# ---------- real photos (Unsplash, free commercial licence), hot-linked and sized by the CDN ----------
UNS = 'https://images.unsplash.com/'
DISH_IDS = {'Плов': 'photo-1671048116414-67585c932b8f', 'Самбуса': 'photo-1616895428423-3b19cdbc8943',
            'Шурпа': 'photo-1664741662725-bd131742b7b7', 'Шашлык': 'photo-1663999417474-aaebfcbd3ca0',
            'Торт': 'photo-1624000961428-eeece184988b', 'Манты': 'photo-1616895427217-5318221a3e79'}
BG_ID = 'photo-1672477179695-7276b0602fa9'
import json as _json
# 1) dish photos: keep the old small pictures only as an offline/error fallback
_old = re.search(r'const BUILT=(\{.*?\});\n', s, re.S).group(1)
# they are files next to the site: inside the page they were half of its weight on every visit
import base64 as _b64
_fb = {}
for _i, (_n, _d) in enumerate(_json.loads(_old).items()):
    _fb[_n] = 'assets/img/dish-%d.jpg' % _i
    for _r in (os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'), OUT):
        os.makedirs(os.path.join(_r, 'assets/img'), exist_ok=True); open(os.path.join(_r, _fb[_n]), 'wb').write(_b64.b64decode(_d.split(',', 1)[1]))
rep_re(r'const BUILT=\{.*?\};\n',
       'const BUILT0=' + _json.dumps(_fb, ensure_ascii=False) + ';\n'
       'const BUILT={},FB={};{const m=' + _json.dumps(DISH_IDS, ensure_ascii=False) + ';for(const k in m){const u="' + UNS + '"+m[k]+"?w=640&h=640&fit=crop&q=75&auto=format";BUILT[k]=u;FB[u]=BUILT0[k]}BUILT["Курутоб"]="dish-kurutob.jpg"}\n'
       "document.addEventListener('error',e=>{const t=e.target;if(t&&t.tagName==='IMG'){const f=FB[t.src];if(f&&t.dataset.fb!=='1'){t.dataset.fb='1';t.src=f}}},true);\n")
# 2) background photo; the splash is the logo drawn inline, so an old cached picture can never show up
import io as _io
from PIL import Image as _Im
os.makedirs(OUT, exist_ok=True)
rep('<div id="splash" onclick="this.remove()" aria-hidden="true">', '<div id="splash" aria-hidden="true">')
_kb = _Im.open(os.path.join(ASSETS, 'kurutob-src.jpg')).convert('RGB'); _kb.thumbnail((840, 1120), _Im.LANCZOS)
_kb.save(os.path.join(OUT, 'kurutob.jpg'), 'JPEG', quality=68, optimize=True, progressive=True)
_Im.open(os.path.join(ASSETS, 'kurutob-src.jpg')).convert('RGB').crop((0, 142, 960, 1102)).resize((560, 560), _Im.LANCZOS).save(os.path.join(OUT, 'dish-kurutob.jpg'), 'JPEG', quality=66, optimize=True, progressive=True)
rep("const PHOTO=(document.querySelector('#splash img')||{}).src||'';", "const PHOTO='kurutob.jpg';")
rep("'.phb{background:url('+PHOTO+') 50% 53%/100% auto no-repeat}'", "'.phb{background:#efe3cf url('+PHOTO+') 50% 46%/cover no-repeat}'")
s = s.replace('<head>', '<head><link rel="preconnect" href="https://wdojgpjfxxbropuilnwj.supabase.co" crossorigin>', 1)

# ---------- phone codes arrive in Telegram (Telegram Gateway), not by SMS ----------
rep("Код из SMS|Рамз аз SMS|Code from SMS", "Код из Telegram|Рамз аз Telegram|Code from Telegram")
rep(":'Код из SMS'}</div>", ":'Код из Telegram'}</div>")
# ---------- phone login can be switched off from config.js (phone:false) ----------
rep("function authView(){const gm=A.mode==='gm';", "function authView(){const gm=A.mode==='gm'||(SBM&&OSH_SB.phone===false);")
rep('<div class="seg" style="margin:18px 0 0;width:max-content">', '<div class="seg" style="margin:18px 0 0;width:max-content${SBM&&OSH_SB.phone===false?\';display:none\':\'\'}">')

# ---------- Supabase layer ----------
LAYER = r"""
/* ===== hosted mode: Supabase (phone SMS, Google, shared database) ===== */
const SB=SBM?window.supabase.createClient(OSH_SB.url,OSH_SB.key,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true,flowType:'pkce'}}):null;
function mkDB(){
 const T={accounts:'osh_accounts',chefs:'osh_chefs',orders:'osh_orders',msgs:'osh_msgs',dph:'osh_dph',busy:'osh_busy',cats:'osh_cats',svcs:'osh_svcs',rvw:'osh_reviews',docs:'osh_docs',files:'osh_files',addr:'osh_addr',wait:'osh_wait'},cache={},cbs={};
 Object.keys(T).forEach(c=>cache[c]={});
 const sel=c=>c==='busy'?'order_id,chef_id,d1,d2,s,e':'id,doc',dd=(a,b)=>Math.round((Date.parse(b)-Date.parse(a))/864e5);
 const conv=(c,r)=>c==='busy'?[r.order_id,{id:r.order_id,cid:r.chef_id,date:r.d1,days:dd(r.d1,r.d2)+1,time:r.s+':00',hrs:r.e-r.s,st:0}]:[r.id,r.doc];
 const emit=c=>{const f=cbs[c];if(f)f({docs:Object.entries(cache[c]).map(([id,d])=>({id,data:()=>d}))})};
 const load=async c=>{if(c==='dph')return loadPh();const{data,error}=await SB.from(T[c]).select(sel(c));if(error)throw error;const m={};(data||[]).forEach(r=>{const[k,v]=conv(c,r);m[k]=v});cache[c]=m};
 /* photos are the heavy part (over a megabyte), so the first screen never waits for them: a short list of ids comes first,
    known pictures are taken from the phone's own store, only new ones are downloaded, a few at a time.
    Portfolio photos (_w<time>) never change; a dish photo can be replaced under the same id, so it is asked again once a day */
 let phJ=null;const phLive=new Set();
 const loadPh=()=>phJ||(phJ=(async()=>{phLive.clear();
  const[{data,error},old]=await Promise.all([SB.from('osh_dph').select('id'),PHS.all()]);if(error)throw error;
  const have=new Set(data.map(r=>r.id)),need=[],m={};
  data.forEach(r=>{const o=old[r.id];if(o)m[r.id]=o.doc;if(!o||!/_w\d+$/.test(r.id)&&Date.now()-o.at>864e5)need.push(r.id)});
  phLive.forEach(id=>{if(cache.dph[id])m[id]=cache.dph[id];else delete m[id]});cache.dph=m;emit('dph');
  PHS.del(Object.keys(old).filter(id=>!have.has(id)));
  need.sort((a,b)=>b.startsWith(SBID||'-')-a.startsWith(SBID||'-'));
  for(let i=0;i<need.length;i+=6){const r=await SB.from('osh_dph').select('id,doc').in('id',need.slice(i,i+6));if(r.error)throw r.error;
   r.data.forEach(x=>{if(!phLive.has(x.id))cache.dph[x.id]=x.doc});PHS.put(r.data);emit('dph')}
 })().finally(()=>{phJ=null}));
 let Q=Promise.resolve();const enq=f=>{const p=Q.then(f);Q=p.catch(()=>{});return p};
 let ch=null,seen=false;
 const api={
  loadAll:()=>Promise.all(Object.keys(T).filter(c=>c!=='dph').map(load)),
  photos:async()=>{for(let i=0;i<4;i++){try{return await loadPh()}catch(e){await new Promise(r=>setTimeout(r,2000*(i+1)))}}},
  resync:async c=>{await load(c);emit(c)},
  refresh:async()=>{await api.loadAll();Object.keys(T).forEach(c=>{if(c!=='dph')emit(c)});api.photos()},
  subscribe(){if(ch)return;ch=SB.channel('osh-live');
   Object.keys(T).forEach(c=>ch.on('postgres_changes',{event:'*',schema:'public',table:T[c]},p=>{if(p.eventType==='DELETE'){const o=p.old||{},k=o.id||o.order_id;if(c==='dph')phLive.add(k);delete cache[c][k]}else{const[k,v]=conv(c,p.new);if(c==='dph'){phLive.add(k);PHS.put([{id:k,doc:v}])}cache[c][k]=v}emit(c)}));
   ch.subscribe(st=>{if(st==='SUBSCRIBED'){if(seen)api.refresh().catch(()=>{});seen=true}})},
  close(){if(ch){try{SB.removeChannel(ch)}catch(e){}ch=null}},
  collection:c=>({
   onSnapshot(cb){cbs[c]=cb;emit(c);return()=>{}},
   doc:id=>({
    set:o=>enq(async()=>{
     if(c==='accounts'){
      if(id!==SBID){const r=await SB.rpc('osh_admin_account',{p_id:id,p_ban:!!o.ban,p_adm:!!o.adm});if(r.error)throw r.error;await load('accounts');emit('accounts');await load('chefs');emit('chefs');return}
      if(!cache.accounts[id]){const r=await SB.rpc('osh_register',{p_role:o.role,p_doc:o});if(r.error)throw r.error;await load('accounts');emit('accounts');return}
     }
     if(c==='dph'){if(phJ)await phJ.catch(()=>{});phLive.add(id)}
     const has=!!cache[c][id],t=T[c];let r;
     if(c==='msgs'||!has)r=await SB.from(t).insert({id,doc:o}).select('id');else r=await SB.from(t).update({doc:o}).eq('id',id).select('id');
     if(r.error)throw r.error;if(has&&c!=='msgs'&&!(r.data&&r.data.length))throw new Error('forbidden');
     cache[c][id]=o;/* show what the server really stored */if(['chefs','cats','svcs','docs','files'].includes(c)){await load(c);emit(c)}}),
    delete:()=>enq(async()=>{if(c==='accounts'||c==='chefs')return;const r=await SB.from(T[c]).delete().eq('id',id);if(r.error)throw r.error;delete cache[c][id]})
   })
  })
 };
 return api}
/* the phone's own store of catalogue photos; without it (private mode) everything still works, only slower */
const PHS=(()=>{let d=null;const open=()=>d||(d=new Promise((ok,no)=>{const r=indexedDB.open('osh-photos',1);r.onupgradeneeded=()=>r.result.createObjectStore('p',{keyPath:'id'});r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error);r.onblocked=()=>no(new Error('blocked'))}));
 const lim=p=>Promise.race([p,new Promise((_,no)=>setTimeout(()=>no(new Error('idb')),2500))]);
 const wr=f=>open().then(b=>{const t=b.transaction('p','readwrite');f(t.objectStore('p'))}).catch(()=>{});
 return{all:()=>lim(open().then(b=>new Promise((ok,no)=>{const r=b.transaction('p').objectStore('p').getAll();r.onsuccess=()=>ok(Object.fromEntries(r.result.map(x=>[x.id,x])));r.onerror=()=>no(r.error)}))).catch(()=>({})),
  put:L=>wr(s=>L.forEach(x=>s.put({id:x.id,doc:x.doc,at:Date.now()}))),del:L=>L.length?wr(s=>L.forEach(k=>s.delete(k))):0}})();
function snap(c,s){const m={},old=D[c];s.docs.forEach(d=>m[d.id]=d.data());D[c]=m;persist();attachPh();if(NT[c])notify(c,old,m);NT[c]=1;if(c==='msgs'&&$('#msgs'))chat(CH.oid);later()}
async function startData(){if(DB)return;const d=mkDB();await d.loadAll();DB=d;['cats','svcs','accounts','chefs','orders','msgs','busy','dph','rvw','docs','files','addr','wait'].forEach(c=>DB.collection(c).onSnapshot(s=>snap(c,s)));DB.subscribe();DB.photos()}
function resetLocal(){trEnd();mpClose();TRIPS={};if(DB){DB.close();DB=null}D={...EMPTY(),cats:D.cats,svcs:D.svcs};SBID=null;ses=null;NT={};A={step:1,err:''};SF=null;F=F0();tab='';CH={};ready=true;$('#ov').innerHTML='';render()}
const gName=u=>{const m=(u&&u.user_metadata)||{};return String(m.full_name||m.name||'').replace(/[<>]/g,'').trim().slice(0,40)};
async function sbAfter(){if(sbBusy||SBID)return;sbBusy=true;const back=gKeep();if(back&&!A.want&&!A.join)A={...A,...back};
 try{const{data:{session}}=await SB.auth.getSession();if(!session){ready=true;render();return}
  const cf=PAYAPI.cfg().catch(()=>{}),dt=startData().then(()=>null,e=>e);let r;
  for(let i=0;;i++){r=await SB.rpc('osh_my_id');if(!r.error)break;if(i>2)throw r.error;await new Promise(w=>setTimeout(w,1200*(i+1)))}
  if(!r.data){const em=session.user&&session.user.email;await SB.auth.signOut();A={...A,step:1,open:1,mode:em?'gm':'ph',err:em?'Эта почта не подходит. Укажите другую':'Не удалось определить аккаунт'};ready=true;render();return}
  const id=r.data;SBID=id;const de=await dt;if(de)await startData();await cf;
  if(D.accounts[id]){joinOff();ses=id;if(A.join&&D.accounts[id].role==='chef'){A={step:1,err:''};tab='me'}else if(A.want)wantGo();else{A={step:1,err:''};tab=''}}
  else{const g=!!session.user.email,gg=g?normG(session.user.email||''):null;ses=null;if(A.join)SF=sfNew(A.want||'');A={...A,open:1,step:3,err:'',mode:g?'gm':'ph',phone:id,tel:g?'':String(session.user.phone||'').replace(/\D/g,''),email:gg?gg.email:'',role:A.join?'chef':'client',name:A.name||gName(session.user)}}
  ready=true;render();payResume();payAuto();pushBoot();tripBoot()}
 catch(e){ready=true;A={...A,step:1,open:1,err:sbErr(e)};render()}
 finally{sbBusy=false}}
/* bot protection: Cloudflare Turnstile token for code requests (Supabase Auth checks it when CAPTCHA is on) */
const TS_KEY='0x4AAAAAAGkKm5YTsID4ixk4';let TSW=null,TSP=null;
const tsSkip=()=>location.protocol!=='https:'||(/; wv\)/.test(navigator.userAgent)&&!/OshpazApp\/[2-9]/.test(navigator.userAgent));
function tsLoad(){if(TSP)return TSP;TSP=new Promise(res=>{if(tsSkip())return res(null);if(window.turnstile)return res(window.turnstile);const sc=document.createElement('script');sc.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';sc.async=true;sc.onload=()=>res(window.turnstile||null);sc.onerror=()=>{TSP=null;res(null)};document.head.appendChild(sc);setTimeout(()=>res(window.turnstile||null),9000)});return TSP}
async function tsToken(){const ts=await tsLoad();if(!ts)return null;let box=document.getElementById('tsbox');if(!box){box=document.createElement('div');box.id='tsbox';box.style.cssText='position:fixed;left:50%;bottom:96px;transform:translateX(-50%);z-index:9999';document.body.appendChild(box)}
 return new Promise(res=>{let done=false;const fin=v=>{if(!done){done=true;res(v)}};
  try{if(TSW!==null){try{ts.remove(TSW)}catch(_){}TSW=null}
   TSW=ts.render(box,{sitekey:TS_KEY,appearance:'interaction-only',language:LANG==='en'?'en':'ru',callback:t=>fin(t),'error-callback':()=>fin(null),'expired-callback':()=>fin(null),'timeout-callback':()=>fin(null)})}catch(_){fin(null)}
  setTimeout(()=>fin(null),25000)})}
const tsOpt=ct=>ct?{captchaToken:ct}:{};
let TSQ=null,TSQT=0,TSD=0;function tsPre(){if(tsSkip())return;TSD=1;TSQT=Date.now();TSQ=tsToken()}
async function tsGet(){if(!TSQ||Date.now()-TSQT>240000)tsPre();const q=TSQ;TSQ=null;return q?await q:null}
/* the check starts when the login screen opens and never covers the other screens */
setInterval(()=>{try{const on=!ses&&A.open,b=document.getElementById('tsbox');if(b)b.style.display=on?'':'none';if(SB&&on&&A.step===1&&!TSD)tsPre()}catch(_){}},300);
async function sbSend(){if(A.mode==='gm'||OSH_SB.phone===false){return sbSendMail()}const raw=val('ph'),p=norm(raw);if(!p){A.err='Введите 9 цифр номера после +992';render();if($('#ph'))$('#ph').value=raw;return}
 const b=$('[data-a=sendcode]');if(b){b.disabled=true;b.textContent='…'}
 const ct=await tsGet();const{error}=await SB.auth.signInWithOtp({phone:'+'+p,options:Object.assign({shouldCreateUser:true},tsOpt(ct))});
 if(error){tsPre();A={...A,open:1,step:1,mode:'ph',err:sbErr(error)};render();if($('#ph'))$('#ph').value=raw;return}
 A={...A,open:1,step:2,mode:'ph',phone:p,err:''};render()}
async function sbSendMail(){const raw=val('gm'),g=normG(raw);if(!g){A.err='Проверьте адрес почты, например name@example.com';render();if($('#gm'))$('#gm').value=raw;return}
 const b=$('[data-a=sendcode]');if(b){b.disabled=true;b.textContent='…'}
 const ct=await tsGet();const{error}=await SB.auth.signInWithOtp({email:g.email,options:Object.assign({shouldCreateUser:true},tsOpt(ct))});
 if(error){tsPre();A={...A,open:1,step:1,mode:'gm',err:sbErr(error)};render();if($('#gm'))$('#gm').value=raw;return}
 A={...A,open:1,step:2,mode:'gm',phone:g.id,email:g.email,err:''};render()}
async function sbVerify(){const t=val('cd').replace(/\s/g,'');if(!/^\d{4,10}$/.test(t)){A.err=A.mode==='gm'?'Введите код из письма':'Введите код из Telegram';render();return}
 const b=$('[data-a=verify]');if(b){b.disabled=true;b.textContent='…'}
 const{error}=await SB.auth.verifyOtp(A.mode==='gm'?{email:A.email,token:t,type:'email'}:{phone:'+'+A.phone,token:t,type:'sms'});
 if(error){A.err=sbErr(error);render();return}
 await sbAfter()}
/* Google opens its own account chooser and comes back; where the person was going is kept for the way back.
   gOut leaves the built-in browser of Instagram and others: Safari or the phone's own browser opens the same screen and goes on to Google by itself */
function gOut(){const q=new URLSearchParams({g:'1'});if(A.join)q.set('join',A.want||'');else if(A.want)q.set('want',A.want);if(A.wsv)q.set('svc',A.wsv);const p='/?'+q,h=location.host;
 location.href=isIOS()?'x-safari-https://'+h+p:'intent://'+h+p+'#Intent;scheme=https;action=android.intent.action.VIEW;category=android.intent.category.BROWSABLE;end';
 setTimeout(()=>{if(!document.hidden)sheet(`<h2 class="d sh">Откройте сайт в браузере</h2><p class="shp">Google не разрешает вход внутри этого приложения.</p><ul class="shl"><li><span>Нажмите ••• вверху справа</span></li><li><span>Выберите «Открыть в браузере»</span></li><li><span>Нажмите «Войти через Google»</span></li></ul><button class="btn" data-a="closex">Понятно</button>`)},1800)}
let G1=new URLSearchParams(location.search).get('g')==='1';
function gClean(){const u=new URL(location.href);['g','want','svc'].forEach(k=>u.searchParams.delete(k));try{history.replaceState(history.state,'',u.pathname+u.search+u.hash)}catch(e){}}
if(G1&&!ADM){const q=new URLSearchParams(location.search),ok=v=>/^[a-z][a-z0-9_]{1,30}$/.test(v||'')?v:'';if(!A.open)A={step:1,err:'',open:1,want:ok(q.get('want')),wsv:ok(q.get('svc')),join:false}}
const gKeep=v=>{try{if(v===undefined){const x=JSON.parse(sessionStorage.getItem('pcgo')||'null');sessionStorage.removeItem('pcgo');return x}sessionStorage.setItem('pcgo',JSON.stringify(v))}catch(e){return null}};
async function sbGoogle(){if(gIn()){gOut();return}const b=$('[data-a=gsign]');if(b){if(b.disabled)return;b.disabled=true;b.lastElementChild.textContent='Открываем Google'}gKeep({want:A.want||'',wsv:A.wsv||'',join:!!A.join});const{error}=await SB.auth.signInWithOAuth({provider:'google',options:{redirectTo:location.origin+location.pathname,queryParams:{prompt:'select_account'}}});if(error){A={...A,open:1,step:1,mode:'gm',err:'Не удалось войти через Google'};render()}}
async function sbDelAccount(id0){const id=id0||ses;
 if(Object.values(D.orders).some(o=>(o.cid===id||o.cphone===id)&&live(o))){$('#ov').innerHTML='';toast('Сначала завершите или отмените активные заказы');return}
 /* private files first: after the account is gone nobody may touch them */
 const dl=Object.values(D.docs).filter(x=>x.cid===id).map(x=>x.path),fl=Object.values(D.files).filter(x=>x.from===id).map(x=>x.path);
 try{await FILEAPI.rm('osh-docs',dl);await FILEAPI.rm('osh-files',fl)}catch(e){toast(sbErr(e));return}
 const{error}=await SB.rpc('osh_delete_account',{p_id:id===SBID?null:id});
 if(error){toast(sbErr(error));return}
 $('#ov').innerHTML='';
 if(id===SBID){try{await SB.auth.signOut({scope:'local'})}catch(e){}resetLocal()}else{await DB.refresh();render()}
 toast('Аккаунт удалён')}

/* ===== payments client: the browser never decides that an order is paid; the server does ===== */
if(SBM)PAYAPI={
 async cfg(){const{data,error}=await SB.rpc('osh_pay_config');if(error||!data)return;PAY={mode:data.mode,providers:data.providers||{},fee:data.fee_pct==null?12:+data.fee_pct,hold:+data.hold_min||30}},
 async call(path,body){const{data:{session}}=await SB.auth.getSession();if(!session)throw new Error('unauthorized');
  const r=await fetch(OSH_SB.url+'/functions/v1/pay'+path,{method:'POST',headers:{'content-type':'application/json',authorization:'Bearer '+session.access_token,apikey:OSH_SB.key},body:JSON.stringify(body||{})});
  let j={};try{j=await r.json()}catch(e){}if(!r.ok||j.error)throw new Error(j.error||('http_'+r.status));return j},
 async place(oid,doc){await DB.collection('orders').doc(oid).set(doc);await DB.resync('addr');await DB.resync('orders');return D.orders[oid]},
 create:(oid,p)=>PAYAPI.call('/create',{order_id:oid,provider:p}),
 status:oid=>PAYAPI.call('/status',{order_id:oid}),
 sync:()=>DB?DB.resync('orders'):Promise.resolve(),
 async admin(){const{data,error}=await SB.rpc('osh_admin_payments',{p_limit:300});if(error)throw error;APAY=data},
 async events(id){const{data,error}=await SB.rpc('osh_admin_pay_events',{p_payment:id});if(error)throw error;return data},
 async setPay(m,pr,fee){const{data,error}=await SB.rpc('osh_admin_set_pay',{p_mode:m,p_providers:pr,p_fee:fee});if(error)throw error;return data},
 async refundManual(id,note){const{data,error}=await SB.rpc('osh_admin_refund_manual',{p_payment:id,p_note:note});if(error)throw error;return data},
 refund:id=>PAYAPI.call('/refund',{payment_id:id})};
if(SBM)document.addEventListener('visibilitychange',()=>{if(!document.hidden&&ses&&DB)PAYAPI.cfg().catch(()=>{})});

/* ===== private storage: only the owner, the order's participants and the administrator can read (storage policies check it) ===== */
if(SBM)FILEAPI={
 async up(b,folder,blob,ext){const p=folder+'/'+crypto.randomUUID()+'.'+ext,{error}=await SB.storage.from(b).upload(p,blob,{upsert:false,contentType:{jpg:'image/jpeg',png:'image/png',webp:'image/webp',pdf:'application/pdf',docx:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'}[ext]});if(error)throw error;return p},
 async get(b,p){const{data,error}=await SB.storage.from(b).download(p);if(error)throw error;return data},
 async rm(b,L){if(!L.length)return;const{error}=await SB.storage.from(b).remove(L);if(error)throw error}};
/* ===== where the chef is: one last point per order, handed out only by functions that check the order ===== */
if(SBM&&window.OSH_SB.trip)TRIPAPI={
 async list(){const{data,error}=await SB.rpc('osh_trips');if(error)throw error;return data},
 async put(oid,p,spd){const n=x=>x==null||!isFinite(x)?null:x,{data,error}=await SB.rpc('osh_trip_put',{p_oid:oid,p_lat:p.lat,p_lng:p.lng,p_acc:n(p.acc),p_hdg:n(p.hdg),p_spd:n(spd)});if(error)throw error;return data},
 async stop(oid,here){const{error}=await SB.rpc('osh_trip_stop',{p_oid:oid,p_here:here});if(error)throw error},
 async pin(oid,la,ln){const{error}=await SB.rpc('osh_pin_set',{p_oid:oid,p_lat:la,p_lng:ln});if(error)throw error}};
async function guestCat(){const[a,b,n,p]=await Promise.all([SB.from('osh_cats').select('id,doc'),SB.from('osh_svcs').select('id,doc'),SB.rpc('osh_counts'),SB.rpc('osh_prices')]);if(a.error||b.error||DB)return;CNT=n.error?null:n.data;PRC=p.error?null:p.data;D.cats=Object.fromEntries(a.data.map(r=>[r.id,r.doc]));D.svcs=Object.fromEntries(b.data.map(r=>[r.id,r.doc]));if(ready&&!(document.activeElement&&/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)))render()}

/* ===== push client: subscription is stored on the server; the public key comes from the database ===== */
if(SBM)PUSHAPI=(()=>{
 const b2u=s=>{const r=atob((s+'='.repeat((4-s.length%4)%4)).replace(/-/g,'+').replace(/_/g,'/')),o=new Uint8Array(r.length);for(let i=0;i<r.length;i++)o[i]=r.charCodeAt(i);return o};
 let key='';
 const swr=()=>Promise.race([navigator.serviceWorker.ready,new Promise((_,j)=>setTimeout(()=>j(new Error('sw_timeout')),8000))]);
 async function vk(){if(key)return key;const{data,error}=await SB.rpc('osh_push_config');if(error||!data)throw new Error('push_unavailable');return key=data}
 async function ensure(){const reg=await swr();let s=await reg.pushManager.getSubscription();
  if(!s)s=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:b2u(await vk())});
  const j=s.toJSON();if(!j.keys)throw new Error('push_keys');
  const{error}=await SB.rpc('osh_push_save',{p_endpoint:j.endpoint,p_p256dh:j.keys.p256dh,p_auth:j.keys.auth,p_lang:LANG});if(error)throw error;PUSHST='on'}
 return{
  async enable(){const p=await Notification.requestPermission();if(p!=='granted')return p;await ensure();return'ok'},
  async sync(){if(typeof Notification==='undefined'||!('PushManager' in window)||Notification.permission!=='granted'||!SBID)return;try{await ensure()}catch(e){}},
  async off(){try{const reg=await navigator.serviceWorker.getRegistration();const s=reg?await reg.pushManager.getSubscription():null;if(s){await SB.rpc('osh_push_remove',{p_endpoint:s.endpoint});await s.unsubscribe()}}catch(e){}PUSHST=''}}})();
async function sbInit(){attachPh();new MutationObserver(ms=>ms.forEach(r=>r.addedNodes.forEach(trNode))).observe(document.body,{childList:true,subtree:true});document.documentElement.lang=LANG;addEventListener('online',offUI);addEventListener('offline',offUI);offUI();adminChecked=true;
 addEventListener('hashchange',()=>{ADM=location.hash==='#admin';$('#ov').innerHTML='';render();scrollTo(0,0)});
 render();guestCat().catch(()=>{});
 SB.auth.onAuthStateChange((ev,s)=>{if(ev==='SIGNED_OUT')resetLocal();else if(ev==='SIGNED_IN'&&s)setTimeout(sbAfter,0)});
 try{const{data}=await SB.auth.getSession();if(data.session){gClean();await sbAfter()}else{ready=true;render();if(G1&&!gIn()){gClean();sbGoogle()}}}catch(e){ready=true;render()}}
"""
rep("\ninit();\n</script>", LAYER + "\nSBM?sbInit():init();\n</script>")
rep("</body>", "<script>{const sp=document.getElementById('splash');if(sp)sp.addEventListener('click',()=>sp.remove())}if('serviceWorker' in navigator&&location.protocol==='https:')addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))</script><script>/*@UPD@*/</script></body>")
# a phone that opened the saved copy moves to the new version by itself: at once if the person has only just opened the app, otherwise when it goes to the background
VER = re.search(r"const V='([^']+)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sw.js'), encoding='utf8').read()).group(1)
rep('/*@UPD@*/', """if('serviceWorker' in navigator&&navigator.serviceWorker.controller&&!/[?&](code|g|o|pay)=/.test(location.search)){const t0=Date.now(),me0='""" + VER + """';let dn=0;
const free=()=>!document.querySelector('#ov').firstChild&&!/^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement||{}).nodeName||'')&&!A.open&&!TR;
navigator.serviceWorker.addEventListener('controllerchange',()=>{if(dn)return;dn=1;fetch('sw.js',{cache:'no-store'}).then(r=>r.text()).then(x=>{const m=/const V='([^']+)'/.exec(x);if(!m||m[1]===me0)return;let l='';try{l=sessionStorage.getItem('pcupd');sessionStorage.setItem('pcupd',m[1])}catch(e){return}if(l===m[1])return;
if(Date.now()-t0<12e3&&free())location.reload();else document.addEventListener('visibilitychange',()=>{if(document.hidden&&free())location.reload()})}).catch(()=>{})})}""")


# ---------- Content-Security-Policy: only own scripts (hash-pinned), Supabase and Unsplash ----------
import hashlib, base64
_hs = []
for _m in re.finditer(r'<script>(.*?)</script>', s, re.S):
    _hs.append("'sha256-" + base64.b64encode(hashlib.sha256(_m.group(1).encode('utf8')).digest()).decode() + "'")
SBH = 'wdojgpjfxxbropuilnwj.supabase.co'
CSP = ("default-src 'self'; script-src 'self' https://challenges.cloudflare.com " + ' '.join(_hs) + "; script-src-attr 'none'; "
       "style-src 'self' 'unsafe-inline' ; font-src 'self'; "
       "img-src 'self' data: blob: https://images.unsplash.com; "
       "connect-src 'self' https://" + SBH + " wss://" + SBH + " https://images.unsplash.com https://challenges.cloudflare.com https://tiles.openfreemap.org; "
       "object-src 'none'; base-uri 'none'; form-action 'self'; frame-src https://challenges.cloudflare.com; worker-src 'self'; manifest-src 'self'; upgrade-insecure-requests")
s = s.replace('<head>', '<head><meta http-equiv="Content-Security-Policy" content="' + CSP + '">', 1)
assert 'Content-Security-Policy' in s

# «inset» is unknown to old WebViews: written out as four sides
def _ins(m):
    v = m.group(1).split(); v = (v * 4)[:4] if len(v) == 1 else v + v if len(v) == 2 else v + [v[1]] if len(v) == 3 else v
    return 'top:%s;right:%s;bottom:%s;left:%s' % tuple(v)
s = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + re.sub(r'(?<![\w-])inset:([^;}()]+)(?=[;}])', _ins, m.group(2)) + m.group(3), s, flags=re.S)
# old Android WebViews show a white screen when they meet newer syntax
for _m in re.finditer(r'<script>(.*?)</script>', s, re.S):
    assert '??' not in _m.group(1) and not re.search(r'[\w)\]]\?\.[A-Za-z(\[]', _m.group(1)), 'syntax newer than Android 10 WebView'

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(s)
print('built', OUT + '/index.html', len(s))
