/* catalogue: categories -> services. The database is the source (admin edits it); CATALOG is the built-in copy for the first paint and offline */
const CATALOG=/*@CATALOG@*/;
const byS=(a,b)=>(+a.sort||0)-(+b.sort||0)||String(a.id).localeCompare(String(b.id));
const cats=all=>{const L=Object.values(D.cats);return(L.length?L:CATALOG.cats).filter(c=>all||+(nz(c.on,1))).sort(byS)};
const svcs=(cid,all)=>{const L=Object.values(D.svcs);return(L.length||Object.keys(D.cats).length?L:CATALOG.svcs).filter(s=>(!cid||s.cat===cid)&&(all||+(nz(s.on,1)))).sort(byS)};
const catG=id=>cats(1).find(c=>c.id===(id||'chef'));
const svcG=id=>id&&svcs('',1).find(s=>s.id===id);
/* names from the database are already in the right language: data-nt keeps the phrase translator away from them and from people's own text */
const L3=o=>o?esc(LANG==='ru'?o.ru:o[LANG]||o.ru):'';
const nt=h=>`<span data-nt>${h}</span>`;
const cn=id=>nt(L3(catG(id)));
const catOf=c=>(c&&c.cat)||'chef';
const kindOf=c=>(catG(catOf(c))||{kind:'basic'}).kind;
const LANGS=()=>(catG('trans')||{}).langs||[];
const lname=id=>L3(LANGS().find(l=>l.id===id)||{ru:String(id||'').toUpperCase()});
/* our own people for the four starting categories: cut out, on a flat brand colour. A photo that the admin sets in the panel still wins */
const CUT={chef:/^cat-chef\.jpg$/,clean:/^cat-clean\.jpg$/,guide:/^cat-guide\.jpg$/,trans:/photo-1714974528737/},cutI=c=>c&&CUT[c.id]&&CUT[c.id].test(c.img||'')?`assets/img/app-${c.id}.webp`:'';
const cimg=(c,w)=>!c||!c.img?'':/^https/.test(c.img)?`${c.img}?w=${w||640}&h=${w||640}&fit=crop&q=72&auto=format`:esc(w>640?c.img.replace(/^(cat-[a-z]+)\.jpg$/,'$1-wide.jpg'):c.img);/* cat-*.jpg: a square crop for cards and a -wide one for headers */
/* line icons, one per category kind, drawn for this app */
const ICO={
 chef:'<path d="M7 14.6a4.1 4.1 0 1 1 1.9-7.8 4.2 4.2 0 0 1 7.6.3A3.9 3.9 0 1 1 17 14.6"/><path d="M7 11.8V20h10v-8.2M10 16.4V20M14 16.4V20"/>',
 clean:'<path d="M9 9h5v2.2c2 1 3 2.6 3 4.8v4a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1v-4c0-2.200 1-3.800 2-4.800z"/><path d="M9 9V6.500h5V9M14 6.500h2.500c.8 0 1.500-.5 1.500-1.500M7 16h10"/><path d="M4 5h.01M5.500 8h.01M4 10.500h.01"/>',
 guide:'<path d="M2.500 19.500 9 8.500l3.600 6 2.200-3.300 6.700 8.300z"/><path d="M7.300 11.500 9 13l1.700-1.500"/><circle cx="17" cy="5.500" r="2"/>',
 trans:'<path d="M3 5.500A1.500 1.500 0 0 1 4.500 4h8A1.500 1.500 0 0 1 14 5.500v5a1.500 1.500 0 0 1-1.500 1.500H8l-3 2.500V12h-.5A1.500 1.500 0 0 1 3 10.500z"/><path d="M17 9h2.500A1.500 1.500 0 0 1 21 10.500v5a1.500 1.500 0 0 1-1.500 1.500H19v2.500L16 17h-4a1.500 1.500 0 0 1-1.500-1.500V15"/><path d="M6.500 8h4"/>',
 basic:'<path d="M12 3.500l2 5.500 5.500 2-5.500 2-2 5.500-2-5.500-5.500-2 5.500-2z"/><path d="M18.500 16.500v4M16.500 18.500h4"/>'};
const icon=(k,s)=>`<svg width="${s||24}" height="${s||24}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICO[k]||ICO.basic}</svg>`;
/* prices */
const UP={hour:'час',m2:'м²',window:'окно',page:'стр.'},UQ={m2:'м²',window:'окон',page:'стр.'};
const mySv=c=>svcs(catOf(c)).filter(s=>(c.svcs||[]).includes(s.id));
const priceOf=(c,s)=>kindOf(c)==='chef'||!s?+c.rate||0:+(c.prices||{})[s.id]||0;
function fromP(c,sid){const L=mySv(c);if(kindOf(c)==='chef'||!L.length)return`${nf(c.rate)} TJS / час`;const s=L.find(x=>x.id===sid)||L.slice().sort((a,b)=>priceOf(c,a)-priceOf(c,b))[0];return(L.length>1&&s.id!==sid?'от ':'')+`${nf(priceOf(c,s))} TJS / ${UP[s.unit]}`}
/* the same arithmetic as osh_t_orders_ins on the server; the server's result is the one that counts */
function quote(c,s,b){const p=priceOf(c,s),u=s&&kindOf(c)!=='chef'?s.unit:'hour',r=x=>Math.round(x*100)/100;
 if(u==='hour')return{u,p,hrs:b.hrs,days:b.days,work:r(p*b.hrs*b.days)};
 const q=Math.max(1,Math.min(5000,Math.round(+b.qty)||1));
 if(u==='page')return{u,p,qty:q,hrs:1,days:1,nos:1,work:r(p*q)};
 const t=Math.ceil(q/(+s.sp||20));return{u,p,qty:q,hrs:Math.min(t,8),days:Math.ceil(t/8),work:r(p*q)}}
/* an order in words, one place for client, specialist, admin and payment screens */
const FRQ={once:'Разовая',week:'Каждую неделю',two:'Раз в две недели',month:'Раз в месяц'},FRD={week:7,two:14,month:28},FMT={onsite:'Личная встреча',online:'Онлайн',file:'Письменно'};
const okind=o=>o.kind||'chef',feeOf=o=>o.fee==null?PAY.fee:+o.fee;
const oname=o=>o.sn?nt(L3(o.sn)):cn(o.cat);
const oday=o=>o.days>1&&!o.nos?fd(o.date)+' – '+fd(addD(o.date,o.days-1)):fd(o.date);
const owhen=o=>o.nos?'Готово к '+fd(o.date):oday(o)+', '+esc(o.time);
/* before the specialist accepts, the address is in a separate table that only the client and the administrator can read */
const oaddr=o=>o.addr||(D.addr[o.id]||{}).addr||'';
const oplace=o=>[o.di,oaddr(o)].filter(Boolean).map(esc).join(', ');
function owhat(o){const k=okind(o),r=[];
 if(o.qty)r.push(nf(o.qty)+' '+(UQ[o.unit]||''));if(o.rooms)r.push(o.rooms+' комн.');if(o.freq)r.push(FRQ[o.freq]||'');
 if(!o.nos)r.push((o.qty?'≈ ':'')+(o.days>1?o.days+' дн. × ':'')+o.hrs+' ч');
 if(k==='chef'||k==='guide')r.push(o.ppl+' чел.');if(o.lng)r.push(nt(lname(o.lng)));if(o.lf)r.push(nt(lname(o.lf)+' → '+lname(o.lt)));if(o.fmt)r.push(FMT[o.fmt]||'');
 return r.filter(Boolean).join(' · ')}
function trk(o){const s=[8,9,10].includes(o.st)?-1:o.st===1&&o.paid?2:o.st;return s<0?'':`<ol class="trk" aria-label="Статус заказа">${['Заявка','Принят','Бронь','Выполнен'].map((t,i)=>`<li class="${i<=s?'on':''}${i===s?' cur':''}">${t}</li>`).join('')}</ol>`}
