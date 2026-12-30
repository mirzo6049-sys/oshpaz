/* availability */
const sch=(c,date)=>Object.assign({on:1,s:9,e:22},(c.sched||{})[new Date(date+'T00:00:00Z').getUTCDay()]);
const act=cid=>Object.values(D.orders).filter(o=>o.cid===cid&&o.st<3);
function busy(cid,date){const r=[];act(cid).forEach(o=>{if(date>=o.date&&date<=addD(o.date,o.days-1)){const s=parseInt(o.time);r.push({s,e:s+o.hrs})}});return r.sort((a,b)=>a.s-b.s)}
function info(c,date){const w=sch(c,date);if((c.off||[]).includes(date)||!w.on)return{k:'off',r:[],w};const r=busy(c.id,date),h=r.reduce((a,x)=>a+x.e-x.s,0);return{k:h>=w.e-w.s?'busy':h>0?'part':'free',r,w}}
const rng=r=>r.map(x=>x.s+':00–'+x.e+':00').join(', ');
function conflict(c,date,days,time,hrs){const s=parseInt(time),e=s+hrs;if(date===today&&s<=hourNow())return fd(date)+': это время уже прошло';for(let i=0;i<days;i++){const d=addD(date,i),w=sch(c,d);if((c.off||[]).includes(d)||!w.on)return fd(d)+': специалист не работает';if(s<w.s||e>w.e)return fd(d)+': специалист работает с '+w.s+':00 до '+w.e+':00';if(busy(c.id,d).some(r=>s<r.e&&r.s<e))return fd(d)+': это время уже занято'}return''}
/* every day says its state three ways: colour, sign and (after a tap) words */
const DSG={free:'<path d="m5 12.5 4.5 4.5L19 7.5"/>',part:'<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor" stroke="none"/>',busy:'<path d="m7 7 10 10M17 7 7 17"/>'};DSG.off=DSG.busy;
const dsg=k=>`<svg class="dsg" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${DSG[k]}</svg>`;
const DST0={free:'Свободен',part:'Занят частично',busy:'Занят',off:'Не работает'};
function cal(c,mode){let h=`<div class="mut cmo">${fd(today)} – ${fd(addD(today,13))}</div><div class="cal">`;for(let i=0;i<14;i++){const d=addD(today,i),f=info(c,d);h+=`<button class="dc ${f.k} ${selDay===d?'sel':''}" data-a="${mode}" data-id="${d}" aria-label="${fd(d)}: ${tr(DST0[f.k])}"><span>${wd(d)}</span><b>${+d.slice(8)}</b>${dsg(f.k)}</button>`}h+='</div>';
 const f=selDay&&info(c,selDay);if(f){const t=f.k==='off'?'':f.k==='busy'?`Все часы заняты: ${rng(f.r)}`:f.k==='free'?`Весь день, с ${f.w.s}:00 до ${f.w.e}:00`:`Занято: ${rng(f.r)}. Остальное время с ${f.w.s}:00 до ${f.w.e}:00 свободно`;
  h+=`<div class="dst ${f.k}">${dsg(f.k)}<div><b>${wd(selDay)}, ${fd(selDay)}: <span>${DST0[f.k]}</span></b>${t?`<div class="mut">${t}</div>`:''}</div></div>`+(mode==='cv'&&(f.k==='free'||f.k==='part')?`<button class="btn" data-a="book" data-id="${esc(c.id)}">Заказать на ${fd(selDay)}</button>`:'')}
 else if(mode==='cv')h+='<div class="mut" style="margin-top:12px">Нажмите на день, чтобы увидеть свободные часы</div>';
 return h+`<div class="lg">${[['free','Свободен'],['part','Занят частично'],['busy','Занят или выходной']].map(([k,t])=>`<span><i class="dc ${k}">${dsg(k)}</i>${t}</span>`).join('')}</div>`}