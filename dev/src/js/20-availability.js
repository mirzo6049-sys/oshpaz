/* availability */
const sch=(c,date)=>Object.assign({on:1,s:9,e:22},(c.sched||{})[new Date(date+'T00:00:00Z').getUTCDay()]);
const act=cid=>Object.values(D.orders).filter(o=>o.cid===cid&&o.st<3);
function busy(cid,date){const r=[];act(cid).forEach(o=>{if(date>=o.date&&date<=addD(o.date,o.days-1)){const s=parseInt(o.time);r.push({s,e:s+o.hrs})}});return r.sort((a,b)=>a.s-b.s)}
function info(c,date){const w=sch(c,date);if((c.off||[]).includes(date)||!w.on)return{k:'off',r:[],w};const r=busy(c.id,date),h=r.reduce((a,x)=>a+x.e-x.s,0);return{k:h>=w.e-w.s?'busy':h>0?'part':'free',r,w}}
const rng=r=>r.map(x=>x.s+':00–'+x.e+':00').join(', ');
function conflict(c,date,days,time,hrs){const s=parseInt(time),e=s+hrs;if(date===today&&s<=new Date().getHours())return fd(date)+': это время уже прошло';for(let i=0;i<days;i++){const d=addD(date,i),w=sch(c,d);if((c.off||[]).includes(d)||!w.on)return fd(d)+': специалист не работает';if(s<w.s||e>w.e)return fd(d)+': специалист работает с '+w.s+':00 до '+w.e+':00';if(busy(c.id,d).some(r=>s<r.e&&r.s<e))return fd(d)+': это время уже занято'}return''}
function cal(c,mode){let h='<div class="cal">';for(let i=0;i<14;i++){const d=addD(today,i),f=info(c,d);h+=`<button class="dc ${f.k} ${selDay===d?'sel':''}" data-a="${mode}" data-id="${d}" aria-label="${fd(d)}"><span>${wd(d)}</span><b>${+d.slice(8)}</b></button>`}
 h+='</div><div class="lg"><span><i style="background:#8fcaa1"></i>свободно</span><span><i style="background:#f0b955"></i>часть дня занята</span><span><i style="background:#a58a7b"></i>занято / выходной</span></div>';
 if(selDay){const f=info(c,selDay);h+=`<div class="note"><b>${fd(selDay)}</b>: ${f.k==='off'?'специалист не работает':f.k==='free'?'свободно весь день ('+f.w.s+':00–'+f.w.e+':00)':'занято '+rng(f.r)}</div>`}return h}