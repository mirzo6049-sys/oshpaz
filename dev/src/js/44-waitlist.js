/* No specialists yet? The client is not left at an empty page: a request in WhatsApp (works before sign-in) and "tell me when" (after sign-in) */
let CNT=null,PRC=null;const SUPT='992933933902',INSTA='https://www.instagram.com/elvoratj/';
const waU=t=>`https://wa.me/${SUPT}?text=${encodeURIComponent(t)}`;
const askT=(cid,sid)=>{const s=svcG(sid),n=(s?L3(s):L3(catG(cid)));return LANG==='tg'?`Салом! Ба ман хизмат лозим аст: ${n}. Шаҳр ва рӯз: `:LANG==='en'?`Hello! I need a service: ${n}. City and day: `:`Здравствуйте! Мне нужна услуга: ${n}. Город и день: `};
/* null: unknown (no connection), otherwise the number of verified specialists */
/* prices for a guest: numbers from the server, no names. null: not known */
const prc=s=>{const x=PRC&&PRC[s.id];return x&&+x.min>0?`<em class="prc">от ${nf(+x.min)} TJS <small>/ ${UP[s.unit]||UP.hour}</small></em>`:''};
const waBtn=(cid,sid)=>`<a class="btn wa" href="${esc(waU(askT(cid,sid)))}" target="_blank" rel="noopener">${pic('chat',22)}<span>Заказать в WhatsApp</span></a>`;
const cntOf=cid=>me()?Object.values(D.chefs).filter(x=>x.ver!==false&&!x.ban&&catOf(x)===cid).length:CNT?+CNT[cid]||0:null;
const myWait=cid=>Object.values(D.wait||{}).find(w=>w.cid===ses&&w.cat===cid);
function needBox(cid,sid){const w=me()&&myWait(cid);return`<div class="nb"><b class="d">Сейчас набираем специалистов</b><p>Напишите, что нужно и когда. Мы подберём человека и ответим вам лично.</p><a class="btn" href="${esc(waU(askT(cid,sid)))}" target="_blank" rel="noopener">Написать в WhatsApp</a>${w?`<div class="nbk"><span>Сообщим, как только появится специалист</span><button data-a="wtx" data-id="${esc(w.id)}">Отменить</button></div>`:me()?`<button class="btn alt" data-a="wt" data-id="${esc(cid)}" data-svc="${esc(sid||'')}">Сообщить, когда появится</button>`:`<button class="btn alt" data-a="login" data-id="${esc(cid)}" data-svc="${esc(sid||'')}">Сообщить, когда появится</button>`}</div>`}
const helpU=()=>waU(LANG==='tg'?'Салом! Савол дорам: ':LANG==='en'?'Hello! I have a question: ':'Здравствуйте! У меня вопрос: ');
const helpRow=()=>`<div class="hlp"><a class="opt" href="${esc(helpU())}" target="_blank" rel="noopener">WhatsApp</a><a class="opt" href="${INSTA}" target="_blank" rel="noopener">Instagram</a></div>`;
function waitAct(a,id,el){if(a==='wtx'){del('wait',id);render();return}
 const w='w'+Date.now().toString(36)+Math.random().toString(36).slice(2,8);el.disabled=true;
 saveW('wait',w,{id:w,cid:ses,cat:id,svc:el.dataset.svc||''}).then(()=>{$('#ov').innerHTML='';render();toast('Готово. Мы сообщим вам')}).catch(e=>{el.disabled=false;toast(sbErr(e))})}
/* admin: who is waiting and for what */
function admWait(){const L=Object.values(D.wait||{}).sort((a,b)=>b.ts-a.ts);return`<div class="lb">Ждут специалиста (${L.length})</div><div class="alist">${L.map(w=>{const a=D.accounts[w.cid]||{},t=telOf(w.cid);return`<div class="oc"><b data-nt>${esc(a.name||'')}</b><div class="mut">${cn(w.cat)}${svcG(w.svc)?' · '+nt(L3(svcG(w.svc))):''}</div>${t?`<div class="mut"><a href="tel:+${esc(t)}" style="color:var(--acc);font-weight:700">+${esc(t)}</a></div>`:''}</div>`}).join('')||'<div class="mut">Пока никто не ждёт.</div>'}</div>`}
