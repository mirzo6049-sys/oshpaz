/* ===== the chef is on the way: the client of an accepted order sees on a map where the chef is =====
   Hosted version only. TRIPAPI is set by the hosted layer (tools/build_web.py). The server keeps one last point per order and
   gives it only to the client of that order (migrations/20261228_trip.sql). Nothing is invented here: no point, no marker; no speed, no time. */
let TRIPAPI=null,TRIPS={},TRT=0,TRNET=0,TRB=0,TR=null,MP=null;
const trOk=o=>!!TRIPAPI&&!!o&&okind(o)==='chef'&&!o.rem&&(o.st===1||o.st===2)&&addD(o.date,Math.max(1,o.days||1))>=today;
const trOf=o=>TRIPS[o.id]||{st:'off'},trAge=t=>t.age==null?1e9:t.age+(Date.now()-TRT)/1000;
const trDist=(a,b)=>{const r=Math.PI/180,x=Math.sin((b[0]-a[0])*r/2),y=Math.sin((b[1]-a[1])*r/2);return 12742e3*Math.asin(Math.sqrt(x*x+Math.cos(a[0]*r)*Math.cos(b[0]*r)*y*y))};
const trKm=m=>m<950?Math.max(50,Math.round(m/50)*50)+' м':nf(Math.round(m/100)/10)+' км';
const trAgo=s=>s<20?'только что':s<90?'минуту назад':Math.round(s/60)+' мин назад';
/* time of arrival: only from a fresh point and the real speed of the last minutes; roads are longer than a straight line, hence the range */
function trEta(t){if(!t.pin||t.st!=='go'||t.lat==null||trAge(t)>75||(t.acc||0)>250||!(t.spd>=1.5))return'';const d=trDist([t.lat,t.lng],t.pin);if(d<200)return'';const m=d/t.spd/60,a=Math.max(1,Math.round(m*1.15)),b=Math.max(a+1,Math.round(m*1.7));return b>120?'':a+'–'+b+' мин'}
function trWords(t){const old=trAge(t)>90,d=t.pin&&t.lat!=null?trDist([t.lat,t.lng],t.pin):null,e=trEta(t);
 return t.st==='here'?{h:'Повар на месте',s:'Геолокация выключена'}:t.st!=='go'?{h:'Повар ещё не в пути',s:'Появится на карте, когда нажмёт «Я выехал»'}
  :{h:d!=null&&d<200?'Повар рядом':'Повар едет к вам',old,big:e?e:d!=null?trKm(d):'',cap:e?'примерное время':d!=null?'по прямой до вас':'',s:(e&&d!=null?trKm(d)+' по прямой · ':'')+(old?'последнее место: ':'обновлено ')+trAgo(trAge(t))}}
/* block inside the order card */
function tripBox(o){if(!trOk(o))return'';const t=trOf(o);
 if(o.cid===ses){const on=TR&&TR.oid===o.id,nav=t.pin?`<button class="btn alt" data-a="mpgo" data-id="${esc(o.id)}">${pic('pin')} Дом клиента на карте</button>`:'';
  return`<div class="tbx${on?' on':''}">`+(on?`<div class="tbh"><i class="lv"></i><b>Клиент видит, где вы</b></div><div class="two"><button class="btn" data-a="trh">Я на месте</button><button class="btn alt" data-a="trx">Выключить</button></div>${nav}`
   :t.st==='here'?`<div class="tbh">${pic('ok')}<b>Вы на месте</b></div><div class="mut">Геолокация выключена</div>`
   :`<div class="tbh">${pic('car')}<b>Едете к клиенту?</b></div><div class="mut">Клиент увидит на карте, где вы. Выключить можно в любой момент.</div><button class="btn" data-a="trg" data-id="${esc(o.id)}">Я выехал</button>${nav}`)+'</div>'}
 if(o.cphone!==ses)return'';const w=trWords(t),go=t.st==='go';
 return`<div class="tbx${go?' on':''}"><button class="tbt" data-a="${t.pin||go?'mpsee':'mppin'}" data-id="${esc(o.id)}">${go?'<i class="lv"></i>':pic(t.st==='here'?'ok':'car')}<span><b>${w.h}</b><span class="mut">${w.s}</span></span>${w.big?`<em class="d">${w.big}</em>`:''}</button>${go||t.pin?`<button class="btn${go?'':' alt'}" data-a="mpsee" data-id="${esc(o.id)}">Открыть карту</button>`:`<button class="btn alt" data-a="mppin" data-id="${esc(o.id)}">${pic('pin')} Отметить дом на карте</button>`}</div>`}
const tripPinBtn=o=>TRIPAPI&&o.cphone===ses&&okind(o)==='chef'&&!o.rem&&o.st===0?`<button class="btn alt" data-a="mppin" data-id="${esc(o.id)}">${pic('pin')} ${(D.addr[o.id]||{}).lat?'Дом отмечен. Изменить':'Отметить дом на карте'}</button>`:'';
/* small live card on the client's home page */
function tripHome(){const o=Object.values(D.orders).find(x=>x.cphone===ses&&trOk(x)&&trOf(x).st==='go');if(!o)return'';const w=trWords(trOf(o));return`<button class="lvc" data-a="mpsee" data-id="${esc(o.id)}"><i class="lv"></i><span><b>${w.h}</b><span>${w.s}</span></span>${w.big?`<em class="d">${w.big}</em>`:''}</button>`}
/* reading from the server: often only while somebody is driving */
let trBusy=0;async function tripPull(force){if(!TRIPAPI||!ses||!ready||trBusy)return;const L=Object.values(D.orders).filter(trOk);if(!L.length){if(Object.keys(TRIPS).length){TRIPS={};later()}return}
 if(!force){if(document.hidden)return;const go=L.some(o=>o.cphone===ses&&trOf(o).st==='go'),gap=MP?4:go?9:28;if(Date.now()-TRB<gap*1e3)return}
 trBusy=1;TRB=Date.now();try{const n=await TRIPAPI.list(),p=TRIPS;TRIPS=n||{};TRT=Date.now();TRNET=0;
  L.forEach(o=>{if(o.cphone!==ses)return;const a=(p[o.id]||{}).st,b=trOf(o).st;if(a&&a!==b&&(b==='go'||b==='here'))toast(b==='go'?'Повар выехал к вам':'Повар на месте')})}catch(e){TRNET=1}
 trBusy=0;mpDraw();later()}
/* ---- the chef's phone ---- */
const trKeep=v=>{try{v?localStorage.setItem('pctrip',v):localStorage.removeItem('pctrip')}catch(e){}};
const trQ=v=>{try{if(v===undefined)return JSON.parse(localStorage.getItem('pctoff')||'null');v?localStorage.setItem('pctoff',JSON.stringify(v)):localStorage.removeItem('pctoff')}catch(e){return null}};
const oldApp=()=>/; wv\)/.test(navigator.userAgent)&&!/OshpazApp\/([3-9]|\d\d)/.test(navigator.userAgent);
function trAsk(oid){if(oldApp()){sheet(`<h2 class="d sh">Откройте сайт в Chrome</h2><p class="shp">Эта версия приложения ещё не умеет передавать геолокацию. Откройте oshpaz.pages.dev в браузере Chrome и нажмите «Я выехал» там.</p><button class="btn" data-a="closex">Понятно</button>`);return}
 if(!('geolocation' in navigator)){toast('Этот телефон не передаёт геолокацию');return}
 let seen=0;try{seen=localStorage.getItem('pctc')}catch(e){}if(seen){trStart(oid);return}
 sheet(`<h2 class="d sh">Клиент увидит, как вы едете</h2><ul class="shl"><li>${pic('eye')}<span>Видит только клиент этого заказа и только пока вы в пути</span></li><li>${pic('stop')}<span>Выключить можно в любой момент. На месте выключится само</span></li><li>${pic('lock')}<span>Маршрут не сохраняем, только последнюю точку</span></li><li>${pic('sun')}<span>Не закрывайте ELVORA и не блокируйте экран, иначе точка остановится</span></li></ul><button class="btn" data-a="trok" data-id="${esc(oid)}">Включить геолокацию</button><button class="btn alt" data-a="closex">Не сейчас</button>`)}
function trNo(){const ios=isIOS();sheet(`<h2 class="d sh">Геолокация запрещена</h2><p class="shp">${ios?'На iPhone: Настройки, затем Конфиденциальность и безопасность, Службы геолокации, Сайты Safari, При использовании. Потом обновите страницу.':'На Android: нажмите на значок слева от адреса сайта, затем Разрешения, Местоположение, Разрешить. Проверьте, что GPS на телефоне включён.'}</p><button class="btn" data-a="closex">Понятно</button>`)}
function trStart(oid){const o=D.orders[oid];if(!trOk(o))return;if(TR&&TR.oid!==oid)trStop(0);if(TR)return;trQ(null);TR={oid,pts:[],near:0,got:0,sent:0,net:0,busy:0,why:'Ищем ваше место'};trKeep(oid);trWatch();trLock();trBar();render()}
function trWatch(){if(!TR)return;if(TR.w!=null)navigator.geolocation.clearWatch(TR.w);TR.w=navigator.geolocation.watchPosition(trPos,trErr,{enableHighAccuracy:true,maximumAge:3000,timeout:3e4})}
async function trLock(){try{if(TR&&!TR.lock&&'wakeLock' in navigator&&!document.hidden){const l=await navigator.wakeLock.request('screen');if(!TR){l.release();return}TR.lock=l;l.addEventListener('release',()=>{if(TR&&TR.lock===l)TR.lock=null})}}catch(e){}}
function trPos(p){if(!TR)return;const c=p.coords,n=Date.now();TR.got=n;TR.p={lat:c.latitude,lng:c.longitude,acc:c.accuracy,hdg:c.heading};
 if(c.accuracy<=120){TR.pts.push([n,c.latitude,c.longitude]);TR.pts=TR.pts.filter(x=>n-x[0]<24e4)}
 const o=D.orders[TR.oid],pin=o&&trOf(o).pin;if(pin&&c.accuracy<=60&&trDist([c.latitude,c.longitude],pin)<=70){if(++TR.near>=2){trStop(1);return}}else TR.near=0;
 trSend();mpDraw()}
function trErr(e){if(!TR)return;if(e.code===1){trStop(0);trNo();return}TR.why='Не видим GPS. Выйдите на открытое место';trBar()}
/* average speed of the last minutes, metres per second */
function trSpd(){const a=TR.pts;if(a.length<3)return null;const s=(a[a.length-1][0]-a[0][0])/1e3;if(s<40)return null;let d=0,k=a[0];for(const x of a.slice(1)){const m=trDist([k[1],k[2]],[x[1],x[2]]);if(m>=12){d+=m;k=x}}const v=d/s;return v>60?null:Math.round(v*10)/10}
function trSend(){if(!TR||!TR.p||TR.busy)return;const n=Date.now(),T=TR;if(n-T.got>6e4||n-T.sent<4500)return;const q=T.lastp,mv=!q||trDist([q.lat,q.lng],[T.p.lat,T.p.lng])>=12;if(!mv&&!T.net&&n-T.sent<18e3)return;
 if(!navigator.onLine){T.net=1;trBar();return}T.busy=1;const p=T.p;
 TRIPAPI.put(T.oid,p,trSpd()).then(r=>{T.busy=0;if(TR!==T)return;T.sent=Date.now();T.lastp=p;T.net=0;T.why='';if(r&&r.st==='off'){trEnd();toast('Геолокация выключена: прошло шесть часов')}trBar()})
 .catch(e=>{T.busy=0;if(TR!==T)return;if(/trip_closed|forbidden|not_verified/.test(String(e&&e.message))){trEnd();toast('Заказ закрыт. Геолокация выключена');return}T.sent=Date.now()-2e3;T.net=1;trBar()})}
function trEnd(){if(!TR)return;try{navigator.geolocation.clearWatch(TR.w)}catch(e){}if(TR.lock)try{TR.lock.release()}catch(e){}TR=null;trKeep('');trBar();later()}
/* the phone stops at once; the server is told now or as soon as there is internet */
function trStop(here){if(!TR)return;const oid=TR.oid;trEnd();trQ({oid,here:here?1:0});if(TRIPS[oid])TRIPS[oid]={...TRIPS[oid],st:here?'here':'off',age:0};toast(here?'Вы на месте. Геолокация выключена':'Геолокация выключена');trFlush();render()}
async function trOffNow(){const L=Object.keys(TRIPS).filter(k=>TRIPS[k].st==='go'&&D.orders[k]&&D.orders[k].cid===ses);for(const k of L)try{await TRIPAPI.stop(k,false)}catch(e){}trQ(null)}
let trF=0;async function trFlush(){const q=trQ();if(!q||trF||!TRIPAPI||!ses||(TR&&TR.oid===q.oid))return;trF=1;try{await TRIPAPI.stop(q.oid,!!q.here);trQ(null)}catch(e){if(/forbidden/.test(String(e&&e.message)))trQ(null)}trF=0}
function trBar(){let e=$('#trb');if(!TR){if(e)e.remove();document.body.classList.remove('trn');return}if(!e){e=document.createElement('div');e.id='trb';e.setAttribute('role','status');document.body.appendChild(e)}document.body.classList.add('trn');
 const s=TR.net?'Нет интернета. Отправим, когда вернётся':TR.why||'Место отправлено '+trAgo((Date.now()-TR.sent)/1e3),h=`<i class="lv${TR.net||TR.why?' off':''}"></i><span><b>Клиент видит, где вы</b><span>${s}</span></span><button data-a="trx">Выключить</button>`;if(e.dataset.h!==h){e.dataset.h=h;e.innerHTML=h}}
/* the phone page was reloaded in the middle of the trip */
function trResume(){if(TR||!TRIPAPI||!ses)return;let v='';try{v=localStorage.getItem('pctrip')||''}catch(e){}if(!v)return;const o=D.orders[v];if(o&&o.cid===ses&&trOk(o)&&trOf(o).st==='go')trStart(v);else trKeep('')}
setInterval(()=>{if(TR){const o=D.orders[TR.oid];if(!trOk(o)){trEnd();toast('Заказ закрыт. Геолокация выключена')}else{if(Date.now()-TR.got>25e3&&!document.hidden){TR.got=TR.got||Date.now();navigator.geolocation.getCurrentPosition(trPos,()=>{},{enableHighAccuracy:true,maximumAge:5000,timeout:2e4})}trSend();trBar()}}trFlush();tripPull();if(MP)mpPanel()},2500);
document.addEventListener('visibilitychange',()=>{if(document.hidden)return;if(TR){trLock();trWatch()}tripPull(1)});addEventListener('online',()=>{trFlush();if(TR){TR.sent=0;trSend()}tripPull(1)});
async function tripBoot(){if(!TRIPAPI)return;TRB=0;await tripPull(1);trResume();render()}

/* ---- the map: MapLibre (vendor/) + free OpenFreeMap tiles, drawn in our own colours; loaded only when it is opened ---- */
let MLP=null;const mlLoad=()=>MLP||(MLP=new Promise((ok,no)=>{const s=document.createElement('script');s.src='vendor/maplibre-gl.js';s.onload=()=>{if(!window.maplibregl)return no();maplibregl.setWorkerUrl(new URL('vendor/maplibre-gl-worker.js',location.href).href);ok(maplibregl)};s.onerror=()=>{MLP=null;s.remove();no()};document.head.appendChild(s)}));
const TILES='https://tiles.openfreemap.org';
function mpStyle(){const k=curTheme()==='dark'?{b:'#16201b',l:'#1a2620',g:'#1d3328',w:'#1f3a44',h:'#222f28',r:'#2c3b33',R:'#3d5045',c:'#16201b',t:'#a9bbb0',T:'#e8efe9'}:{b:'#f4f1ea',l:'#efebe1',g:'#d9e8d6',w:'#bcdbe3',h:'#e7e1d4',r:'#ffffff',R:'#fff3d0',c:'#e2dccd',t:'#6f786f',T:'#17120f'},
 nm=['coalesce',['get',LANG==='tg'?'name:tg':LANG==='en'?'name:en':'name:ru'],['get',LANG==='en'?'name:latin':'name'],['get','name']],z=(...a)=>['interpolate',['exponential',1.5],['zoom'],...a],L=(id,type,sl,paint,x)=>({id,type,source:'m','source-layer':sl,paint,...x}),cl=(...a)=>['match',['get','class'],a,true,false],
 minor=cl('minor','service','track'),mid=cl('secondary','tertiary'),big=cl('motorway','trunk','primary'),rl={'line-cap':'round','line-join':'round'},F=['Noto Sans Regular'],B=['Noto Sans Bold'];
 return{version:8,glyphs:TILES+'/fonts/{fontstack}/{range}.pbf',sources:{m:{type:'vector',url:TILES+'/planet'}},layers:[{id:'bg',type:'background',paint:{'background-color':k.b}},
  L('res','fill','landuse',{'fill-color':k.l},{filter:cl('residential','commercial','retail','industrial')}),L('green','fill','landcover',{'fill-color':k.g,'fill-opacity':.7},{filter:cl('grass','wood')}),L('park','fill','park',{'fill-color':k.g}),
  L('water','fill','water',{'fill-color':k.w}),L('river','line','waterway',{'line-color':k.w,'line-width':z(10,1,16,5)}),L('house','fill','building',{'fill-color':k.h,'fill-opacity':z(14,0,15.5,1)},{minzoom:14}),
  L('r1c','line','transportation',{'line-color':k.c,'line-width':z(13,1,18,15)},{filter:minor,minzoom:13,layout:rl}),L('r2c','line','transportation',{'line-color':k.c,'line-width':z(10,1.4,18,23)},{filter:mid,layout:rl}),L('r3c','line','transportation',{'line-color':k.c,'line-width':z(8,1.6,18,29)},{filter:big,layout:rl}),
  L('r1','line','transportation',{'line-color':k.r,'line-width':z(13,.4,18,12)},{filter:minor,minzoom:13,layout:rl}),L('r2','line','transportation',{'line-color':k.r,'line-width':z(10,.7,18,19)},{filter:mid,layout:rl}),L('r3','line','transportation',{'line-color':k.R,'line-width':z(8,.9,18,24)},{filter:big,layout:rl}),
  L('rn','symbol','transportation_name',{'text-color':k.t,'text-halo-color':k.b,'text-halo-width':1.4},{minzoom:13.5,layout:{'symbol-placement':'line','text-field':nm,'text-font':F,'text-size':z(13,10.5,18,14)}}),
  L('hn','symbol','housenumber',{'text-color':k.t},{minzoom:17,layout:{'text-field':['get','housenumber'],'text-font':F,'text-size':10.5}}),
  L('pl','symbol','place',{'text-color':k.T,'text-halo-color':k.b,'text-halo-width':1.6},{layout:{'text-field':nm,'text-font':B,'text-size':['match',['get','class'],'city',17,'town',15,12.5],'text-max-width':8}})]}}
const DUSH=[38.5598,68.787];
function mpOpen(mode,oid){const o=D.orders[oid];if(!o)return;mpClose();const e=document.createElement('div');e.id='mp';e.className='mp '+mode;e.setAttribute('role','dialog');e.setAttribute('aria-modal','true');e.setAttribute('aria-label','Карта');
 e.innerHTML=`<div class="mpm" id="mpm"></div>${mode==='pin'?`<div class="mpp" aria-hidden="true">${pic('home')}</div>`:''}<button class="mpb mpx" data-a="mpx" aria-label="Закрыть">${pic('x')}</button><button class="mpb mpf" data-a="mpfit" aria-label="${mode==='pin'?'Моё место':'Показать всё'}">${pic('aim')}</button><div class="mpa" data-nt><a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> © <a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a> <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a></div><div class="mpc" id="mpc"></div>`;
 document.body.appendChild(e);document.body.classList.add('mpo');MP={mode,oid,e,map:null,fail:0,follow:1,mk:{},from:document.activeElement};mpPanel();const M=MP;e.querySelector('.mpx').focus({preventScroll:true});
 mlLoad().then(ml=>{if(MP!==M)return;const t=trOf(o),a=D.addr[oid]||{},pin=t.pin||(a.lat?[a.lat,a.lng]:null),c=mode!=='pin'&&t.lat!=null?[t.lat,t.lng]:pin||DUSH;
  try{M.map=new ml.Map({container:'mpm',style:mpStyle(),center:[c[1],c[0]],zoom:pin||t.lat!=null?15:12,attributionControl:false,dragRotate:false,pitchWithRotate:false,maxZoom:18.5,fadeDuration:150})}catch(x){M.fail=1;mpPanel();return}
  M.map.touchZoomRotate.disableRotation();M.map.on('dragstart',()=>{M.follow=0});M.map.on('load',()=>{M.ok=1;mpDraw(1)});mpDraw(1)}).catch(()=>{if(MP===M){M.fail=1;mpPanel()}});
 if(mode!=='pin')tripPull(1)}
function mpClose(){if(!MP)return;const m=MP;MP=null;cancelAnimationFrame(m.raf);try{if(m.map)m.map.remove()}catch(e){}m.e.remove();document.body.classList.remove('mpo');if(m.from&&m.from.isConnected)m.from.focus({preventScroll:true})}
function mpPanel(){if(!MP)return;const o=D.orders[MP.oid],b=$('#mpc');if(!o||!b)return;const t=trOf(o),w=trWords(t),c=D.chefs[o.cid];let h='';
 const fail=MP.fail?'<div class="note">Карта не загрузилась. Проверьте интернет и откройте её ещё раз.</div>':'';
 if(MP.mode==='pin')h=`<h2 class="d">Где ваш дом?</h2><p class="mut">Подвиньте карту так, чтобы метка стояла на вашем доме. Точку увидит только повар этого заказа и только после того, как примет его.</p>${fail}<button class="btn" data-a="mpsave" ${MP.map&&!MP.sv?'':'disabled'}>Сохранить точку</button><button class="btn alt" data-a="mpme">${pic('aim')} Я сейчас дома</button>`;
 else if(MP.mode==='go')h=`<h2 class="d">Дом клиента</h2><p class="mut"><span data-nt>${oplace(o)}</span></p>${fail}${t.pin?`<a class="btn alt" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${+t.pin[0]},${+t.pin[1]}">Построить маршрут</a><div class="mut">Пока открыт навигатор, клиент видит последнюю точку.</div>`:''}`;
 else h=`<div class="mpw">${c?ava(c,52):''}<div><h2 class="d">${w.h}</h2><p class="mut">${TRNET?'Нет связи. ':''}${w.s}</p></div>${w.big?`<div class="mpt"><b class="d">${w.big}</b><span class="mut">${w.cap}</span></div>`:''}</div>${w.old&&t.st==='go'?'<div class="note">Новых данных пока нет. Возможно, у повара нет интернета или погас экран.</div>':''}${t.st==='go'&&(t.acc||0)>250?'<div class="note">Место определено неточно, метка может сдвинуться.</div>':''}${fail}<div class="mpad">${pic('home')}<span data-nt>${oplace(o)||'—'}</span><button data-a="mppin" data-id="${esc(o.id)}">${t.pin?'Изменить точку':'Отметить дом'}</button></div>${chOk(o)?`<button class="btn alt" data-a="mpchat" data-id="${esc(o.id)}">Чат со специалистом</button>`:''}`;
 if(MP.h!==h){MP.h=h;b.innerHTML=h;mpPad()}MP.e.classList.toggle('old',!!w.old||!!TRNET)}
const mpWide=()=>innerWidth>=700,mpH=()=>mpWide()?0:($('#mpc')||{}).offsetHeight||0;
const mpPad=()=>{if(!MP)return;const h=mpH(),pin=MP.mode==='pin';if(pin){const e=MP.e.querySelector('.mpp');if(e)e.style.top=`calc((100% - ${h}px)/2)`}if(MP.map)MP.map.setPadding(pin?{top:0,left:0,right:0,bottom:h}:{top:76,left:mpWide()?430:36,right:36,bottom:h+24})};
addEventListener('resize',()=>mpPad());
function mpMark(k,html){const m=MP;if(m.mk[k])return m.mk[k];const e=document.createElement('div');e.className='mk '+k;e.innerHTML=html;return m.mk[k]=new maplibregl.Marker({element:e,anchor:k==='home'?'bottom':'center'})}
/* puts the markers where the last real points are; the chef glides from the old point to the new one */
function mpDraw(first){if(!MP)return;mpPanel();const m=MP;if(!m.map||m.mode==='pin'){if(m.map&&first)mpPad();return}const o=D.orders[m.oid];if(!o)return;const t=trOf(o),pin=t.pin,me0=m.mode==='go'&&TR&&TR.oid===m.oid&&TR.p,p=me0?[me0.lat,me0.lng]:t.st==='go'&&t.lat!=null?[t.lat,t.lng]:null;
 if(pin)mpMark('home',pic('home')).setLngLat([pin[1],pin[0]]).addTo(m.map);
 if(p){const c=D.chefs[o.cid],k=mpMark('cook',`<i></i>${c?ava(c,46):pic('car')}`);if(!m.at){m.at=p;k.setLngLat([p[1],p[0]]).addTo(m.map)}else if(m.to!==p.join()){cancelAnimationFrame(m.raf);const a=m.at,s=performance.now(),D0=matchMedia('(prefers-reduced-motion:reduce)').matches||trDist(a,p)>3e3?0:1600;const st=n=>{if(MP!==m)return;const q=D0?Math.min(1,(n-s)/D0):1;m.at=[a[0]+(p[0]-a[0])*q,a[1]+(p[1]-a[1])*q];k.setLngLat([m.at[1],m.at[0]]);if(q<1)m.raf=requestAnimationFrame(st)};m.raf=requestAnimationFrame(st)}m.to=p.join()}else if(m.mk.cook){m.mk.cook.remove();delete m.mk.cook;m.at=null;m.to=''}
 if(m.ok){const g={type:'Feature',properties:{},geometry:{type:'LineString',coordinates:p&&pin?[[p[1],p[0]],[pin[1],pin[0]]]:[]}},s=m.map.getSource('ln');if(s)s.setData(g);else{m.map.addSource('ln',{type:'geojson',data:g});m.map.addLayer({id:'ln',type:'line',source:'ln',paint:{'line-color':'#17120f','line-width':3,'line-dasharray':[.2,2.2]},layout:{'line-cap':'round'}})}}
 if(first||m.follow)mpFit(!first)}
function mpFit(ani){const m=MP;if(!m||!m.map)return;mpPad();const o=D.orders[m.oid],t=trOf(o),p=m.to?m.to.split(',').map(Number):null,L=[p,t.pin].filter(Boolean),sig=L.map(x=>x.map(v=>v.toFixed(4))).join()+$('#mpc').offsetHeight;if(ani===true&&sig===m.sig)return;m.sig=sig;if(!L.length)return;
 if(L.length===1)m.map.easeTo({center:[L[0][1],L[0][0]],zoom:Math.max(m.map.getZoom(),14.5),duration:ani?700:0});
 else m.map.fitBounds([[Math.min(L[0][1],L[1][1]),Math.min(L[0][0],L[1][0])],[Math.max(L[0][1],L[1][1]),Math.max(L[0][0],L[1][0])]],{maxZoom:16.5,duration:ani?900:0,padding:24})}
function mpHere(save){if(!navigator.geolocation){toast('Этот телефон не передаёт геолокацию');return}toast('Ищем ваше место');navigator.geolocation.getCurrentPosition(p=>{if(!MP)return;const c=p.coords;if(MP.map){MP.map.easeTo({center:[c.longitude,c.latitude],zoom:17,duration:800});if(c.accuracy>150)toast('Место неточное. Поправьте метку вручную')}else if(save)mpSave(c.latitude,c.longitude)},e=>{if(e.code===1){mpClose();trNo()}else toast('Не удалось определить место')},{enableHighAccuracy:true,timeout:15e3,maximumAge:1e4})}
function mpSave(la,ln){const m=MP;if(!m||m.sv)return;m.sv=1;mpPanel();TRIPAPI.pin(m.oid,la,ln).then(async()=>{D.addr[m.oid]={...(D.addr[m.oid]||{}),lat:la,lng:ln};if(MP===m)mpClose();toast('Точка сохранена');await tripPull(1);render()}).catch(e=>{m.sv=0;if(MP===m){m.h='';mpPanel()}toast(sbErr(e))})}
/* buttons */
const TACT=['trg','trok','trx','trh','mpsee','mppin','mpgo','mpx','mpfit','mpme','mpsave','mpchat'];
function tripAct(a,id){if(a==='trg')trAsk(id);else if(a==='trok'){try{localStorage.setItem('pctc','1')}catch(e){}$('#ov').innerHTML='';trStart(id)}else if(a==='trx')trStop(0);else if(a==='trh')trStop(1);
 else if(a==='mpsee')mpOpen('see',id);else if(a==='mppin')mpOpen('pin',id);else if(a==='mpgo')mpOpen('go',id);else if(a==='mpx')mpClose();else if(a==='mpfit'){if(MP&&MP.mode==='pin')mpHere();else if(MP){MP.follow=1;MP.sig='';mpFit(true)}}
 else if(a==='mpme')mpHere(1);else if(a==='mpsave'){if(MP&&MP.map){const b=MP.e.getBoundingClientRect(),c=MP.map.unproject([b.width/2,(b.height-mpH())/2]);mpSave(c.lat,c.lng)}}else if(a==='mpchat'){mpClose();chat(id)}}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&MP)mpClose()});
