(function(){
'use strict';
var q=new URLSearchParams(location.search),ref=q.get('ref')||'',open=q.get('open')||'';
var BASE=((window.OSH_SB&&window.OSH_SB.url)||'')+'/functions/v1/pay';
var NAMES={korti_milli:'Корти Милли',alif:'Alif',dc:'Душанбе Сити'};
function $(id){return document.getElementById(id)}
function say(t,c){var m=$('msg');m.textContent=t;m.className=c||''}
function api(path,body){return fetch(BASE+path,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)}).then(function(r){return r.json().catch(function(){return{}}).then(function(j){if(!r.ok)throw new Error(j.error||('http_'+r.status));return j})})}
function goBack(url){var b=$('back');b.href=url;b.hidden=false;setTimeout(function(){try{var u=new URL(url);if(u.protocol==='https:'||u.hostname==='localhost')location.href=url}catch(e){}},1200)}
if(!ref||!open){say('Ссылка недействительна','err');return}
api('/sandbox/info',{ref:ref,open:open}).then(function(i){
 $('pn').textContent='Оплата · '+(NAMES[i.provider]||i.provider);$('amt').textContent=Math.round(i.amount)+' '+i.currency;$('ord').textContent='Заказ '+String(i.order_id).slice(-6).toUpperCase();
 if(i.status!=='created'&&i.status!=='pending'){say('Этот платёж уже обработан.','good');goBack(i.return_url);return}
 $('act').hidden=false;
 [].forEach.call(document.querySelectorAll('button[data-o]'),function(b){b.addEventListener('click',function(){
  [].forEach.call(document.querySelectorAll('button[data-o]'),function(x){x.disabled=true});say('Обработка…');
  api('/sandbox/decide',{ref:ref,open:open,outcome:b.getAttribute('data-o')}).then(function(r){
   var o=b.getAttribute('data-o');say(o==='ok'?'Платёж принят банком. Возвращаем вас в OSHPAZ…':'Платёж не выполнен. Возвращаем вас в OSHPAZ…',o==='ok'?'good':'err');goBack(r.return_url||i.return_url)
  }).catch(function(){say('Не удалось связаться с банком. Попробуйте ещё раз.','err');[].forEach.call(document.querySelectorAll('button[data-o]'),function(x){x.disabled=false})})})})
}).catch(function(e){say(String(e.message)==='not_available'?'Тестовый банк выключен.':'Ссылка недействительна или устарела.','err')})
})();
