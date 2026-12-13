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
rep('<title>oshpaz.tj — личный повар в Таджикистане</title>',
    '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#fcf9f0">'
    '<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">'
    '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes">'
    '<meta name="description" content="Личный повар таджикской кухни у вас дома в Таджикистане: выберите повара, блюда и время — повар приедет и приготовит у вас на кухне.">'
    '<link rel="canonical" href="https://oshpaz.pages.dev/">'
    '<meta property="og:type" content="website"><meta property="og:site_name" content="oshpaz.tj">'
    '<meta property="og:title" content="oshpaz.tj — личный повар в Таджикистане">'
    '<meta property="og:description" content="Выберите повара, блюда и время. Повар приедет к вам домой и приготовит.">'
    '<meta property="og:url" content="https://oshpaz.pages.dev/"><meta property="og:image" content="https://oshpaz.pages.dev/icons/feature-graphic-1024x500.png">'
    '<meta property="og:locale" content="ru_RU"><meta name="twitter:card" content="summary_large_image">'
    '<title>oshpaz.tj — личный повар в Таджикистане</title>'
    '<script src="config.js"></script><script src="vendor/supabase.js"></script>')

# ---------- globals ----------
rep("let D={accounts:{},chefs:{},orders:{},msgs:{},dph:{}},",
    "const SBM=!!(window.OSH_SB&&window.supabase);let SBID=null,sbBusy=false;"
    "let D={accounts:{},chefs:{},orders:{},msgs:{},dph:{},busy:{}},")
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
rep("const oid='o'+Date.now();", "const oid='o'+Date.now()+Math.random().toString(36).slice(2,6);")
rep("mid='m'+Date.now();", "mid='m'+Date.now()+Math.random().toString(36).slice(2,6);")

# ---------- auth screen ----------
rep_re(r'<div class="lb">Ваш Gmail</div><input class="fld" id="gm".*?по адресу Gmail\. Клиенты и повара входят одинаково\.</div>',
       '<div class="lb">Ваш Gmail</div><input class="fld" id="gm" type="email" inputmode="email" placeholder="name@gmail.com" maxlength="60" autocomplete="email">'
       '<button class="btn" data-a="sendcode">ПОЛУЧИТЬ КОД</button>${(window.OSH_SB&&OSH_SB.google)?`<div class="mut" style="margin:14px 0 4px;text-align:center">или</div>'
       '<button class="btn alt" data-a="gsign">Войти через Google</button>`:\'\'}<div class="mut" style="margin-top:12px">'
       'Код придёт на почту. Подходит только адрес gmail.com. Клиенты и повара входят одинаково.</div>')
rep_re(r'<div class="note">\$\{gm\?\'Письмо пока не отправляется\. Демо-код для\':\'SMS-шлюз пока не подключён\. Демо-код для\'\} \$\{esc\(gm\?A\.email:A\.phone\)\}: <b>\$\{A\.code\}</b></div>',
       '<div class="note">${gm?\'Код отправлен на почту\':\'Код отправлен в Telegram на\'} <b>${gm?esc(A.email):\'+\'+esc(A.phone)}</b></div>')
rep('id="cd" inputmode="numeric" maxlength="4" placeholder="0000"',
    'id="cd" inputmode="numeric" maxlength="10" placeholder="00000000" autocomplete="one-time-code"')

# ---------- handlers ----------
rep("else if(a==='sendcode'){", "else if(a==='sendcode'){if(SBM){sbSend();return}")
rep("else if(a==='verify'){", "else if(a==='gsign'){sbGoogle()}else if(a==='verify'){if(SBM){sbVerify();return}")
rep("else if(a==='logout'){ses=null;", "else if(a==='logout'&&SBM){Promise.race([PUSHAPI?PUSHAPI.off():0,new Promise(r=>setTimeout(r,1500))]).catch(()=>{}).then(()=>SB.auth.signOut())}else if(a==='logout'){ses=null;")
rep("function delAccount(id0){", "function delAccount(id0){if(SBM){sbDelAccount(id0);return}")
# registration: account first (the server needs it before the chef profile)
rep("if(role==='chef'){const menu=", "let chefDoc=null;if(role==='chef'){const menu=")
rep("put('chefs',ph,{id:ph,phone:tel,name,sp:val('sp'),rate:Math.max(10,+val('rt')||80),max:Math.max(1,+val('mx')||10),y:+val('yy')||0,r:0,menu,off:[],ver:false})}",
    "chefDoc={id:ph,phone:tel,name,sp:val('sp'),rate:Math.max(10,+val('rt')||80),max:Math.max(1,+val('mx')||10),y:+val('yy')||0,r:0,menu,off:[],ver:false}}")
rep("put('accounts',ph,acc);ses=ph;", "put('accounts',ph,acc);if(chefDoc)put('chefs',ph,chefDoc);ses=ph;")

# ---------- glossary ----------
GL_NEW = """Войти через Google|Бо Google ворид шавед|Sign in with Google
Откроется окно Google. Подходит только адрес gmail.com. Клиенты и повара входят одинаково.|Равзанаи Google кушода мешавад. Танҳо суроғаи gmail.com мувофиқ аст. Муштариён ва ошпазон якхела ворид мешаванд.|A Google window will open. Only gmail.com addresses work. Clients and chefs sign in the same way.
Код отправлен в Telegram на|Рамз ба Telegram фиристода шуд ба|Code sent to Telegram at
Введите код из Telegram|Рамзро аз Telegram ворид кунед|Enter the code from Telegram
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
Подходит только адрес Gmail (gmail.com)|Танҳо суроғаи Gmail (gmail.com) мувофиқ аст|Only a Gmail address (gmail.com) works
Не удалось определить аккаунт|Аккаунтро муайян карда натавонистем|Could not identify the account
Не удалось войти через Google|Бо Google ворид шуда натавонистем|Could not sign in with Google
Код отправлен на почту|Рамз ба почта фиристода шуд|Code sent to your email
или|ё|or
Код придёт на почту. Подходит только адрес gmail.com. Клиенты и повара входят одинаково.|Рамз ба почта меояд. Танҳо суроғаи gmail.com мувофиқ аст. Муштариён ва ошпазон якхела ворид мешаванд.|The code will arrive by email. Only gmail.com addresses work. Clients and chefs sign in the same way.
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
rep_re(r'const BUILT=\{.*?\};\n',
       'const BUILT0=' + _old + ';\n'
       'const BUILT={},FB={};{const m=' + _json.dumps(DISH_IDS, ensure_ascii=False) + ';for(const k in m){const u="' + UNS + '"+m[k]+"?w=640&h=640&fit=crop&q=75&auto=format";BUILT[k]=u;FB[u]=BUILT0[k]}BUILT["Курутоб"]="dish-kurutob.jpg"}\n'
       "document.addEventListener('error',e=>{const t=e.target;if(t&&t.tagName==='IMG'){const f=FB[t.src];if(f&&t.dataset.fb!=='1'){t.dataset.fb='1';t.src=f}}},true);\n")
# 2) background photo; splash keeps the ORIGINAL "chef on a bike rides in" animation, its picture is served as a small separate file
import base64 as _b64, io as _io
_m = re.search(r'<div id="splash" onclick="this\.remove\(\)" aria-hidden="true"><img alt="" src="data:image/jpeg;base64,([A-Za-z0-9+/=]+)">', s)
assert _m, 'splash not found'
from PIL import Image as _Im
_im = _Im.open(_io.BytesIO(_b64.b64decode(_m.group(1)))).convert('RGB'); _im.thumbnail((920, 1150), _Im.LANCZOS)
os.makedirs(OUT, exist_ok=True); _im.save(os.path.join(OUT, 'splash.jpg'), 'JPEG', quality=82, optimize=True, progressive=True)
rep_re(r'<div id="splash" onclick="this\.remove\(\)" aria-hidden="true"><img alt="" src="data:image/jpeg;base64,[A-Za-z0-9+/=]+">',
       '<div id="splash" aria-hidden="true"><img alt="" src="splash.jpg" width="%d" height="%d" fetchpriority="high">' % _im.size)
_kb = _Im.open(os.path.join(ASSETS, 'kurutob-src.jpg')).convert('RGB'); _kb.thumbnail((840, 1120), _Im.LANCZOS)
_kb.save(os.path.join(OUT, 'kurutob.jpg'), 'JPEG', quality=68, optimize=True, progressive=True)
_Im.open(os.path.join(ASSETS, 'kurutob-src.jpg')).convert('RGB').crop((0, 142, 960, 1102)).resize((560, 560), _Im.LANCZOS).save(os.path.join(OUT, 'dish-kurutob.jpg'), 'JPEG', quality=66, optimize=True, progressive=True)
rep("const PHOTO=(document.querySelector('#splash img')||{}).src||'';", "const PHOTO='kurutob.jpg';")
rep("'.phb{background:url('+PHOTO+') 50% 53%/100% auto no-repeat}'", "'.phb{background:#efe3cf url('+PHOTO+') 50% 46%/cover no-repeat}'")
s = s.replace('<head>', '<head><link rel="preload" as="image" href="splash.jpg">', 1)

# 3) app background picture (user's painting) under a soft veil, so text stays readable in light and dark themes
from PIL import Image as _Im2
_bg = _Im2.open(os.path.join(ASSETS, 'app-bg-src.jpg')).convert('RGB'); _bg.thumbnail((720, 960), _Im2.LANCZOS)
_bg.save(os.path.join(OUT, 'bg.jpg'), 'JPEG', quality=58, optimize=True, progressive=True)
_BODY = "body{margin:0;overflow-x:hidden;background:var(--bg);color:var(--ink);font:15px/1.45 'DM Sans',system-ui,sans-serif}"
rep(_BODY, _BODY +
    ":root{--vl:252,249,240;--vo:.8}@media (prefers-color-scheme:dark){:root:not([data-theme=\"light\"]){--vl:28,20,17;--vo:.86}}:root[data-theme=\"dark\"]{--vl:28,20,17;--vo:.86}"
    "body::before{content:\"\";position:fixed;inset:0;z-index:-1;pointer-events:none;"
    "background:linear-gradient(rgba(var(--vl),var(--vo)),rgba(var(--vl),var(--vo))),url(bg.jpg) center/cover no-repeat}")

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
function sbErr(e){const m=String((e&&(e.message||e.error_description))||e||'');
 if(/captcha/i.test(m))return 'Проверка «я не робот» не прошла. Обновите страницу и попробуйте ещё раз';
 const t={exists_email:'Этот Gmail уже зарегистрирован. Войдите через него',pay_off:'Онлайн-оплата сейчас отключена',provider_unavailable:'Этот способ оплаты пока недоступен',provider_error:'Банк временно недоступен. Попробуйте позже или выберите другой способ',not_payable:'Этот заказ уже нельзя оплатить',already_paid:'Заказ уже оплачен',unauthorized:'Войдите заново',manual_refund_required:'Автоматический возврат недоступен: верните деньги вручную',no_provider:'Включите хотя бы один способ оплаты',bad_fee:'Комиссия от 0 до 40%',busy:'Это время уже занято. Выберите другое',chef_unavailable:'Повар сейчас недоступен',active_orders:'Сначала завершите или отмените активные заказы',forbidden:'Нет доступа',exists:'Аккаунт уже существует',bad_name:'Введите имя',bad_tel:'Введите телефон для связи',bad_params:'Проверьте параметры заказа',bad_time:'Проверьте дату и время',past:'Эта дата уже прошла',bad_transition:'Действие сейчас недоступно',bad_review:'Отзыв уже оставлен или недоступен',immutable:'Заказ нельзя изменить',not_verified:'Вход не подтверждён. Войдите заново',bad_photo:'Фото не подходит',too_large:'Слишком большой объём данных',rate_limit:'Слишком часто. Подождите немного',only_gmail:'Вход только через Gmail',only_tj_phone:'Нужен номер Таджикистана (+992)'};
 for(const k in t)if(m.includes(k))return t[k];
 if(/rate limit|too many|security purposes|after \d+ seconds/i.test(m))return 'Слишком много попыток. Подождите минуту';
 if(/expired|invalid|token/i.test(m))return 'Неверный или просроченный код';
 if(/provider|unsupported|twilio|sms|hook|gateway|telegram/i.test(m))return 'Вход по номеру пока не настроен на сервере';
 if(/network|fetch|failed to/i.test(m))return 'Нет связи с сервером';
 return 'Ошибка. Попробуйте ещё раз'}
function mkDB(){
 const T={accounts:'osh_accounts',chefs:'osh_chefs',orders:'osh_orders',msgs:'osh_msgs',dph:'osh_dph',busy:'osh_busy'},cache={},cbs={};
 Object.keys(T).forEach(c=>cache[c]={});
 const sel=c=>c==='busy'?'order_id,chef_id,d1,d2,s,e':'id,doc',dd=(a,b)=>Math.round((Date.parse(b)-Date.parse(a))/864e5);
 const conv=(c,r)=>c==='busy'?[r.order_id,{id:r.order_id,cid:r.chef_id,date:r.d1,days:dd(r.d1,r.d2)+1,time:r.s+':00',hrs:r.e-r.s,st:0}]:[r.id,r.doc];
 const emit=c=>{const f=cbs[c];if(f)f({docs:Object.entries(cache[c]).map(([id,d])=>({id,data:()=>d}))})};
 const load=async c=>{const{data,error}=await SB.from(T[c]).select(sel(c));if(error)throw error;const m={};(data||[]).forEach(r=>{const[k,v]=conv(c,r);m[k]=v});cache[c]=m};
 let Q=Promise.resolve();const enq=f=>{const p=Q.then(f);Q=p.catch(()=>{});return p};
 let ch=null,seen=false;
 const api={
  loadAll:()=>Promise.all(Object.keys(T).map(load)),
  resync:async c=>{await load(c);emit(c)},
  refresh:async()=>{await api.loadAll();Object.keys(T).forEach(emit)},
  subscribe(){if(ch)return;ch=SB.channel('osh-live');
   Object.keys(T).forEach(c=>ch.on('postgres_changes',{event:'*',schema:'public',table:T[c]},p=>{if(p.eventType==='DELETE'){const o=p.old||{};delete cache[c][o.id||o.order_id]}else{const[k,v]=conv(c,p.new);cache[c][k]=v}emit(c)}));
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
     const has=!!cache[c][id],t=T[c];let r;
     if(c==='msgs'||!has)r=await SB.from(t).insert({id,doc:o}).select('id');else r=await SB.from(t).update({doc:o}).eq('id',id).select('id');
     if(r.error)throw r.error;if(has&&c!=='msgs'&&!(r.data&&r.data.length))throw new Error('forbidden');
     cache[c][id]=o}),
    delete:()=>enq(async()=>{if(c==='accounts'||c==='chefs')return;const r=await SB.from(T[c]).delete().eq('id',id);if(r.error)throw r.error;delete cache[c][id]})
   })
  })
 };
 return api}
function snap(c,s){const m={},old=D[c];s.docs.forEach(d=>m[d.id]=d.data());D[c]=m;persist();attachPh();if(NT[c])notify(c,old,m);NT[c]=1;if(c==='msgs'&&$('#msgs'))chat(CH.oid);later()}
async function startData(){if(DB)return;const d=mkDB();await d.loadAll();DB=d;['accounts','chefs','orders','msgs','busy','dph'].forEach(c=>DB.collection(c).onSnapshot(s=>snap(c,s)));DB.subscribe()}
function resetLocal(){if(DB){DB.close();DB=null}D={accounts:{},chefs:{},orders:{},msgs:{},dph:{},busy:{}};SBID=null;ses=null;NT={};A={step:1,err:''};tab='';CH={};ready=true;$('#ov').innerHTML='';render()}
async function sbAfter(){if(sbBusy||SBID)return;sbBusy=true;
 try{const{data:{session}}=await SB.auth.getSession();if(!session){ready=true;render();return}
  const r=await SB.rpc('osh_my_id');
  if(r.error||!r.data){const em=session.user&&session.user.email;await SB.auth.signOut();A={step:1,mode:em?'gm':'ph',err:em?'Подходит только адрес Gmail (gmail.com)':'Не удалось определить аккаунт'};ready=true;render();return}
  const id=r.data;SBID=id;await startData();await PAYAPI.cfg().catch(()=>{});
  if(D.accounts[id]){ses=id;A={step:1,err:''};tab=''}
  else{const g=!!session.user.email,gg=g?normG(session.user.email||''):null;ses=null;A={step:3,err:'',mode:g?'gm':'ph',phone:id,tel:g?'':String(session.user.phone||'').replace(/\D/g,''),email:gg?gg.email:'',role:'client'}}
  ready=true;render();payResume();payAuto();pushBoot()}
 catch(e){ready=true;A={step:1,err:sbErr(e)};render()}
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
let TSQ=null,TSQT=0;function tsPre(){if(tsSkip())return;TSQT=Date.now();TSQ=tsToken()}
async function tsGet(){if(!TSQ||Date.now()-TSQT>240000)tsPre();const q=TSQ;TSQ=null;return q?await q:null}
addEventListener('load',()=>setTimeout(()=>{try{if(SB&&!ses)tsPre()}catch(_){}},1200));
async function sbSend(){if(A.mode==='gm'||OSH_SB.phone===false){return sbSendMail()}const raw=val('ph'),p=norm(raw);if(!p){A.err='Введите 9 цифр номера после +992';render();if($('#ph'))$('#ph').value=raw;return}
 const b=$('[data-a=sendcode]');if(b){b.disabled=true;b.textContent='…'}
 const ct=await tsGet();const{error}=await SB.auth.signInWithOtp({phone:'+'+p,options:Object.assign({shouldCreateUser:true},tsOpt(ct))});
 if(error){tsPre();A={step:1,mode:'ph',err:sbErr(error)};render();if($('#ph'))$('#ph').value=raw;return}
 A={step:2,mode:'ph',phone:p,err:''};render()}
async function sbSendMail(){const raw=val('gm'),g=normG(raw);if(!g){A.err='Введите адрес Gmail, например name@gmail.com';render();if($('#gm'))$('#gm').value=raw;return}
 const b=$('[data-a=sendcode]');if(b){b.disabled=true;b.textContent='…'}
 const ct=await tsGet();const{error}=await SB.auth.signInWithOtp({email:g.email,options:Object.assign({shouldCreateUser:true},tsOpt(ct))});
 if(error){tsPre();A={step:1,mode:'gm',err:sbErr(error)};render();if($('#gm'))$('#gm').value=raw;return}
 A={step:2,mode:'gm',phone:g.id,email:g.email,err:''};render()}
async function sbVerify(){const t=val('cd').replace(/\s/g,'');if(!/^\d{4,10}$/.test(t)){A.err='Введите код из Telegram';render();return}
 const b=$('[data-a=verify]');if(b){b.disabled=true;b.textContent='…'}
 const{error}=await SB.auth.verifyOtp(A.mode==='gm'?{email:A.email,token:t,type:'email'}:{phone:'+'+A.phone,token:t,type:'sms'});
 if(error){A.err=sbErr(error);render();return}
 await sbAfter()}
async function sbGoogle(){const{error}=await SB.auth.signInWithOAuth({provider:'google',options:{redirectTo:location.origin+location.pathname,queryParams:{prompt:'select_account'}}});if(error){A={step:1,mode:'gm',err:'Не удалось войти через Google'};render()}}
async function sbDelAccount(id0){const id=id0||ses;
 if(Object.values(D.orders).some(o=>(o.cid===id||o.cphone===id)&&live(o))){$('#ov').innerHTML='';toast('Сначала завершите или отмените активные заказы');return}
 const{error}=await SB.rpc('osh_delete_account',{p_id:id===SBID?null:id});
 if(error){toast(sbErr(error));return}
 $('#ov').innerHTML='';
 if(id===SBID){try{await SB.auth.signOut({scope:'local'})}catch(e){}resetLocal()}else{await DB.refresh();render()}
 toast('Аккаунт удалён')}

/* ===== payments client: the browser never decides that an order is paid; the server does ===== */
if(SBM)PAYAPI={
 async cfg(){const{data,error}=await SB.rpc('osh_pay_config');if(error||!data)return;PAY={mode:data.mode,providers:data.providers||{},fee:+data.fee_pct||12,hold:+data.hold_min||30}},
 async call(path,body){const{data:{session}}=await SB.auth.getSession();if(!session)throw new Error('unauthorized');
  const r=await fetch(OSH_SB.url+'/functions/v1/pay'+path,{method:'POST',headers:{'content-type':'application/json',authorization:'Bearer '+session.access_token,apikey:OSH_SB.key},body:JSON.stringify(body||{})});
  let j={};try{j=await r.json()}catch(e){}if(!r.ok||j.error)throw new Error(j.error||('http_'+r.status));return j},
 async place(oid,doc){await DB.collection('orders').doc(oid).set(doc);await DB.resync('orders');return D.orders[oid]},
 create:(oid,p)=>PAYAPI.call('/create',{order_id:oid,provider:p}),
 status:oid=>PAYAPI.call('/status',{order_id:oid}),
 sync:()=>DB?DB.resync('orders'):Promise.resolve(),
 async admin(){const{data,error}=await SB.rpc('osh_admin_payments',{p_limit:300});if(error)throw error;APAY=data},
 async events(id){const{data,error}=await SB.rpc('osh_admin_pay_events',{p_payment:id});if(error)throw error;return data},
 async setPay(m,pr,fee){const{data,error}=await SB.rpc('osh_admin_set_pay',{p_mode:m,p_providers:pr,p_fee:fee});if(error)throw error;return data},
 async refundManual(id,note){const{data,error}=await SB.rpc('osh_admin_refund_manual',{p_payment:id,p_note:note});if(error)throw error;return data},
 refund:id=>PAYAPI.call('/refund',{payment_id:id})};
if(SBM)document.addEventListener('visibilitychange',()=>{if(!document.hidden&&ses&&DB)PAYAPI.cfg().catch(()=>{})});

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
 render();
 SB.auth.onAuthStateChange((ev,s)=>{if(ev==='SIGNED_OUT')resetLocal();else if(ev==='SIGNED_IN'&&s)setTimeout(sbAfter,0)});
 try{const{data}=await SB.auth.getSession();if(data.session)await sbAfter();else{ready=true;render()}}catch(e){ready=true;render()}}
"""
rep("\ninit();\n</script>", LAYER + "\nSBM?sbInit():init();\n</script>")
rep("</body>", "<script>{const sp=document.getElementById('splash');if(sp)sp.addEventListener('click',()=>sp.remove())}if('serviceWorker' in navigator&&location.protocol==='https:')addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))</script></body>")

# ---------- brand: oshpaz.tj ----------
s = s.replace('Oshpaz', 'oshpaz.tj')

# ---------- Content-Security-Policy: only own scripts (hash-pinned), Supabase and Unsplash ----------
import hashlib, base64
_hs = []
for _m in re.finditer(r'<script>(.*?)</script>', s, re.S):
    _hs.append("'sha256-" + base64.b64encode(hashlib.sha256(_m.group(1).encode('utf8')).digest()).decode() + "'")
SBH = 'wdojgpjfxxbropuilnwj.supabase.co'
CSP = ("default-src 'self'; script-src 'self' https://challenges.cloudflare.com " + ' '.join(_hs) + "; script-src-attr 'none'; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
       "img-src 'self' data: blob: https://images.unsplash.com; "
       "connect-src 'self' https://" + SBH + " wss://" + SBH + " https://images.unsplash.com https://challenges.cloudflare.com; "
       "object-src 'none'; base-uri 'none'; form-action 'self'; frame-src https://challenges.cloudflare.com; worker-src 'self'; manifest-src 'self'")
s = s.replace('<head>', '<head><meta http-equiv="Content-Security-Policy" content="' + CSP + '">', 1)
assert 'Content-Security-Policy' in s

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(s)
print('built', OUT + '/index.html', len(s))
