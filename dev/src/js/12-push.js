/* ===== push notifications: the phone tells a chef about a new request even when the app is closed =====
   Hosted version only. PUSHAPI is set by the hosted layer (tools/build_web.py); while it is null everything here stays silent. */
let PUSHAPI=null,PUSHST='',PUSHO=(()=>{try{const u=new URLSearchParams(location.search).get('o');return u&&/^[A-Za-z0-9_-]{4,40}$/.test(u)?u:''}catch(e){return''}})();
const isIOS=()=>/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
const isStandalone=()=>{try{return matchMedia('(display-mode: standalone)').matches||navigator.standalone===true}catch(e){return false}};
const pushCan=()=>!!PUSHAPI&&'serviceWorker' in navigator&&'PushManager' in window&&'Notification' in window;
function pushState(){if(!PUSHAPI)return'off';if(!pushCan())return isIOS()&&!isStandalone()?'ios':'off';const p=Notification.permission;return p==='denied'?'denied':p==='granted'?(PUSHST==='on'?'on':'sync'):'ask'}
const pushLater=()=>{try{return Date.now()-(+localStorage.getItem('pcpn')||0)<6048e5}catch(e){return false}};
function pushCard(all){const s=pushState();if(s==='off'||s==='sync')return'';
 if(s==='on')return all?'<div class="note">Уведомления включены</div>':'';
 if(!all&&pushLater())return'';const m=me(),chef=m&&m.role==='chef';
 const t=chef?'Получайте заявки сразу':'Узнавайте об ответе специалиста',
  d=s==='ios'&&gIn()?'Уведомления не работают внутри Instagram. Откройте сайт в Safari и добавьте его на экран «Домой».':s==='ios'?'Чтобы получать уведомления на iPhone, добавьте приложение на экран «Домой» (кнопка «Поделиться», затем «На экран Домой») и откройте его оттуда.'
   :s==='denied'?'Уведомления выключены в настройках браузера. Разрешите их для этого сайта, чтобы получать сообщения.'
   :chef?'Включите уведомления, и телефон сообщит о новой заявке, даже когда приложение закрыто.':'Включите уведомления, и мы сообщим, когда специалист ответит или напишет в чат.';
 return`<div class="note"><b>${t}</b><div style="margin-top:6px">${d}</div>${s==='ask'?'<button class="btn" style="margin-top:12px" data-a="pushon">Включить уведомления</button>':''}${all?'':'<button class="btn alt" style="margin-top:10px" data-a="pushlater">Не сейчас</button>'}</div>`}
function pushGo(oid){if(!ses||!me())return;tab=me().role==='chef'?'inbox':'orders';$('#ov').innerHTML='';render();scrollTo(0,0);
 setTimeout(()=>{const e=document.getElementById('o-'+oid);if(e){e.scrollIntoView({block:'center'});e.classList.add('hl');setTimeout(()=>e.classList.remove('hl'),2500)}},120)}
function pushBoot(){if(!PUSHAPI)return;PUSHAPI.sync().then(render);
 if(PUSHO){const x=PUSHO;PUSHO='';try{history.replaceState(null,'',location.pathname)}catch(e){}pushGo(x)}}
if('serviceWorker' in navigator)navigator.serviceWorker.addEventListener('message',e=>{if(PUSHAPI&&e.data&&/^[A-Za-z0-9_-]{4,40}$/.test(e.data.go||''))pushGo(e.data.go)});
