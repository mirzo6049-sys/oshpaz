/* the guest tab from which sign-in was opened: the back arrow returns there */
let AF='';
/* white under the picture: a transparent PNG must not turn black in a JPEG */
const paintPic=(cv,im,x,y,w,h)=>{const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.drawImage(im,x,y,w,h)};
function toast(m,x){document.querySelectorAll('.toast:not(#offb)').forEach(t=>t.remove());const e=document.createElement('div');e.className='toast';e.setAttribute('role','status');e.dataset.nt='';e.textContent=tr(m)+(x?' '+x:'');document.body.appendChild(e);setTimeout(()=>e.remove(),2600)}
const val=id=>($('#'+id)||{}).value||'';
const norm=s=>{let d=String(s).replace(/\D/g,'');if(d.startsWith('992')&&d.length===12)d=d.slice(3);else if(d.startsWith('00992')&&d.length===14)d=d.slice(5);else if(d.length===10&&d[0]==='0')d=d.slice(1);return d.length===9?'992'+d:''};
/* contact phone from any country: code box + number, or the whole number starting with + or 00 */
const normTel=(cc,s)=>{s=String(s).trim();const full=/^(\+|00)/.test(s);let c=String(cc||'992').replace(/\D/g,'').replace(/^00/,''),d=s.replace(/\D/g,'');if(!d)return'';
 if(full)d=d.replace(/^00/,'');else if(c==='992')return norm(s);else{if(c==='7'&&d.length===11&&/^[78]/.test(d))d=d.slice(1);else if(c!=='39')d=d.replace(/^0/,'');d=c+d}
 return d.startsWith('992')?(d.length===12?d:''):/^[1-9]\d{7,14}$/.test(d)?d:''};
function upd(id,fn){const o=D.orders[id];if(!o)return;fn(o);put('orders',id,o);render()}
document.addEventListener('click',e=>{const el=e.target.closest('[data-a]');if(!el)return;const a=el.dataset.a,id=el.dataset.id;
 if(a==='close'){if(e.target===el)$('#ov').innerHTML='';return}if(a==='closex'){$('#ov').innerHTML='';return}
 if(a==='bd'||a==='bt'||a==='bn')return;
 if(FACT.includes(a)){fileAct(a,id);return}if(CACT.includes(a)){catAct(a,id);return}if(TACT.includes(a)){tripAct(a,id);return}if(a==='wt'||a==='wtx'){waitAct(a,id,el);return}
 if(a==='gocat'){F=Object.assign(F0(),{cat:id});try{history.pushState({cat:id},'')}catch(x){}render();scrollTo(0,0)}
 else if(a==='cback'){if(history.state&&history.state.cat)history.back();else{F=F0();render();scrollTo(0,0)}}
 else if(a==='login'||a==='join'){A={step:1,err:'',open:1,want:id||'',wsv:el.dataset.svc||'',join:a==='join'};AF=tab==='me'||tab==='orders'?tab:'';tab='';$('#ov').innerHTML='';render();scrollTo(0,0)}
 else if(a==='svi'){svSheet(id)}else if(a==='srch'){srchSheet()}
 else if(a==='svgo'){F.svc=id;F.fav=0;$('#ov').innerHTML='';render()}
 else if(a==='langs'){langSheet()}
 else if(a==='ahome'){joinOff();A={step:1,err:''};if(AF)tab=AF;AF='';render();scrollTo(0,0)}
 else if(a==='sfc'){const o=SF;SF=sfNew(id);if(o){SF.bio=o.bio;SF.city=o.city;SF.areas=o.areas;SF.langs=o.langs;SF.y=o.y}SF.dirty=1;render()}
 else if(a==='sfs'){SF.sv[id]?delete SF.sv[id]:SF.sv[id]=1;SF.dirty=1;render();const i=$(`[data-sfp="${id}"]`);if(i)i.focus()}
 else if(a==='sfl'){SF.langs=SF.langs.includes(id)?SF.langs.filter(x=>x!==id):[...SF.langs,id];SF.dirty=1;render()}
 else if(a==='ar'){SF.areas=SF.areas.includes(id)?SF.areas.filter(x=>x!==id):[...SF.areas,id];SF.dirty=1;render()}
 else if(a==='delwk'){del('dph',id);render()}
 else if(a==='bset'){const i=id.indexOf(':');bookSet(id.slice(0,i),id.slice(i+1))}
 else if(a==='bst'){const[k,v]=id.split(':');B[k]=Math.max(k==='rooms'?0:1,Math.min(k==='rooms'?100:5000,(Math.round(+B[k])||0)+ +v));bookView()}
 else if(a==='bswap'){const x=B.lf;B.lf=B.lt;B.lt=x;bookView()}
 else if(a==='amode'){A={...A,step:1,err:'',mode:id};render()}
 else if(a==='sendcode'){const gm=A.mode==='gm',code=String(1000+Math.floor(Math.random()*9000));if(gm){const g=normG(val('gm'));if(!g){A.err='Проверьте адрес почты, например name@example.com';render();return}A={...A,step:2,mode:'gm',phone:g.id,email:g.email,code,err:''}}else{const p=norm(val('ph'));if(!p){A.err='Введите 9 цифр номера после +992';render();return}A={...A,step:2,mode:'ph',phone:p,code,err:''}}render()}
 else if(a==='back'){A={step:1,err:'',open:1,mode:A.mode,want:A.want,wsv:A.wsv,join:A.join};render()}
 else if(a==='verify'){if(val('cd')!==A.code){A.err='Неверный код';render();return}if(D.accounts[A.phone]&&D.accounts[A.phone].ban){A.err='Аккаунт заблокирован';render();return}if(D.accounts[A.phone]){ses=A.phone;try{localStorage.setItem('pc2s',ses)}catch(x){}A={step:1,err:''};wantGo();render()}else{A.step=3;A.err='';A.role=A.join?'chef':'client';if(A.join)SF=sfNew(A.want||'');render()}}
 else if(a==='role'){A.role=id;A.err='';if(id==='chef'&&!SF)SF=sfNew('');render()}
 else if(a==='register'){if(A.busy)return;const name=(A.name||'').trim(),gm=A.mode==='gm',fail=m=>{A.err=m;A.busy=0;render()};
  if(!name){fail('Введите имя');return}
  const tel=gm?normTel(A.cc,A.cp||''):(A.tel||A.phone);if(!tel){fail((A.cp||'').trim()?'Проверьте код страны и номер телефона':'Введите телефон для связи');return}
  const ph=A.phone,role=A.role||'client',email=gm?A.email:'';let sd=null;
  if(role==='chef'){const r=sfDoc({id:ph,name,ver:false});if(r.err){fail(r.err);sfBad(r);return}sd=r.doc}
  if(!A.age){fail('Подтвердите, что вам есть 18 лет');return}
  const acc={phone:ph,name,role,tel};if(email)acc.email=email;A.busy=1;A.err='';render();
  /* the account first: the server needs it before the specialist profile */
  saveW('accounts',ph,acc).then(()=>sd?saveW('chefs',ph,sd).then(()=>{SF=null},e=>{toast(sbErr(e))}):0).then(()=>{joinOff();ses=ph;try{localStorage.setItem('pc2s',ses)}catch(x){}if(role==='chef'){A={step:1,err:''};tab=D.chefs[ph]?'me':''}else wantGo();render();scrollTo(0,0);toast('Добро пожаловать,',name)}).catch(e=>fail(sbErr(e)))}
 else if(a==='mkprof'||a==='saveprof'){const old=D.chefs[ses]||{id:ses,name:me().name,ver:false},r=sfDoc(old);if(r.err){A.err=r.err;if(a==='mkprof')render();if(r.bad)sfBad(r);else toast(r.err);return}el.disabled=true;
  saveW('chefs',ses,r.doc).then(()=>{SF=null;A.err='';if(a==='mkprof')tab='me';render();toast('Сохранено')}).catch(e=>{el.disabled=false;toast(sbErr(e))})}
 else if(a==='legal'){legalSheet(id)}else if(a==='delacc'){delSheet()}else if(a==='delok'){delAccount(id)}else if(a==='udel'){delSheet(id)}else if(a==='atab'){admTab=id;if(id==='pay')APAY=null;render();scrollTo(0,0)}else if(a==='acf'){admCf=id;render()}else if(a==='aos'){admOs=id;render()}else if(a==='uban'){const x=D.accounts[id];if(!x||id===ses){toast('Нельзя изменить свой аккаунт');return}x.ban=!x.ban;put('accounts',id,x);render()}else if(a==='uadm'){const x=D.accounts[id];if(!x||id===ses){toast('Нельзя изменить свой аккаунт');return}x.adm=!x.adm;put('accounts',id,x);render();toast(x.adm?'Права админа выданы':'Права админа сняты')}else if(a==='aocx'){upd(id,o=>o.st=9);toast('Заказ отменён')}else if(a==='arvh'){upd(id,o=>o.rvhide=!o.rvhide)}else if(a==='adexit'){ADM=false;try{history.replaceState(null,'',location.pathname+location.search)}catch(x){location.hash=''}render();scrollTo(0,0)}else if(a==='adopen'){ADM=true;try{location.hash='admin'}catch(x){}render();scrollTo(0,0)}else if(a==='logout'){ses=null;try{localStorage.removeItem('pc2s')}catch(x){}A={step:1,err:''};tab='';render()}
 else if(a==='tab'){if(id==='home'&&F.cat){F=F0();try{history.replaceState(null,'')}catch(x){}}tab=id;selDay='';render();scrollTo(0,0)}
 else if(a==='open'){selDay='';PD='';openChef(id)}else if(a==='dz'){dishZoom(id)}else if(a==='dzo'){const p=D.dph[id];document.querySelectorAll('.zm').forEach(x=>x.remove());if(p){PD=p.n;openBook(p.cid)}}else if(a==='dzx'){document.querySelectorAll('.zm').forEach(x=>x.remove())}
 else if(a==='cv'){selDay=id;openChef(openId,1)}
 else if(a==='toff'){const c=D.chefs[ses];selDay=id;const f=info(c,id);if(f.k==='off'){if(!(c.off||[]).includes(id)){toast('Это еженедельный выходной. Измените его в расписании');return}c.off=c.off.filter(x=>x!==id);put('chefs',ses,c)}else if(f.r.length){toast('В этот день есть заказ, выходной поставить нельзя')}else{c.off=[...(c.off||[]),id];put('chefs',ses,c)}render()}
 else if(a==='book'){openBook(id,el.dataset.svc)}
 else if(a==='dm'){B.days=Math.max(1,B.days-1);bookView()}else if(a==='dp'){B.days=Math.min(30,B.days+1);bookView()}else if(a==='dset'){B.days=+id;bookView()}
 else if(a==='pm'){B.ppl=Math.max(1,B.ppl-1);bookView()}else if(a==='pp'){B.ppl=Math.min(B.c.max,B.ppl+1);bookView()}
 else if(a==='hm'){B.auto=0;B.hrs=Math.max(1,B.hrs-1);bookView()}else if(a==='hp'){B.auto=0;B.hrs=Math.min(B.k==='chef'?10:12,B.hrs+1);bookView()}
 else if(a==='g0'){B.gr=0;bookView()}else if(a==='g1'){B.gr=1;bookView()}
 else if(a==='dish'){B.dishes=B.dishes.includes(id)?B.dishes.filter(x=>x!==id):[...B.dishes,id];bookView()}
 else if(a==='pay'){PS={oid:id,step:'choose',err:''};payView(1)}
 else if(a==='pushon'){PUSHAPI.enable().then(r=>{render();toast(r==='ok'?'Уведомления включены':'Уведомления не разрешены')}).catch(()=>toast('Не удалось включить уведомления'))}
 else if(a==='pushlater'){try{localStorage.setItem('pcpn',String(Date.now()))}catch(x){}render()}
 else if(a==='pgo'){payGo(id)}
 else if(a==='pchk'){const oid=id||(PS&&PS.oid);if(!oid)return;PS={oid,step:'check'};payView(1);payPoll(oid)}
 else if(a==='pchoose'){if(PS){PS.step='choose';PS.err='';payView()}}
 else if(a==='pcx'){const o0=D.orders[id];if(o0&&o0.st===10)upd(id,o=>o.st=8);$('#ov').innerHTML='';PS=null;toast('Заказ отменён')}
 else if(a==='pchat'){$('#ov').innerHTML='';chat(id)}
 else if(a==='pbk'){$('#ov').innerHTML='';PS=null;tab='orders';render();scrollTo(0,0)}
 else if(a==='pnx'){const n=el.closest('.pn');if(n)n.remove()}
 else if(a==='popen'){const n=el.closest('.pn');if(n)n.remove();tab='inbox';render();const c=document.getElementById('o-'+id);if(c){c.scrollIntoView({block:'center'});c.classList.add('hl');setTimeout(()=>c.classList.remove('hl'),4000)}}
 else if(['apf','apre','aph','apm','apmok','app','apfs','apr1','apr2'].includes(a)){payAdm(a,id,el)}
 else if(a==='send'){bookView();if(B.sending||!$('#sbtn')||$('#sbtn').disabled)return;const oid='o'+Date.now()+Math.random().toString(36).slice(2,6),od=bookDoc(oid);
  /* "sent" is shown only after the server has accepted the order */
  B.sending=1;bookView();(PAYAPI?PAYAPI.place(oid,od):saveW('orders',oid,od).then(()=>od)).then(o=>{B.sending=0;tab='orders';if(o&&o.st===10){PS={oid,step:'choose',err:''};payView(1);render()}else{$('#ov').innerHTML='';render();toast('Заявка отправлена специалисту')}scrollTo(0,0)}).catch(async e=>{B.sending=0;if(DB&&DB.resync)try{await DB.resync('busy');await DB.resync('chefs')}catch(x){}toast(sbErr(e));if($('#sbtn'))bookView()})}
 else if(a==='acc')upd(id,o=>o.st=1);else if(a==='dec')upd(id,o=>o.st=9);else if(a==='done')upd(id,o=>o.st=3);else if(a==='dep')upd(id,o=>o.st=2);else if(a==='cx'){const o0=D.orders[id],dd=(new Date(o0.date)-new Date(today))/864e5;if(o0.st===2&&dd<2)toast('До визита меньше 2 дней: предоплата не возвращается');upd(id,o=>o.st=8)}else if(a==='rvo'){R={id,v:5,t:''};rvSheet()}else if(a==='rvs'){R.t=val('rvt');R.v=+id;rvSheet()}else if(a==='rvsend'){const t=val('rvt').slice(0,300),rv=R.v;upd(R.id,o=>{o.rv=rv;o.rtxt=t});$('#ov').innerHTML='';toast('Спасибо за отзыв')}else if(a==='fav'){const m=me(),f=m.favs||[];m.favs=f.includes(id)?f.filter(x=>x!==id):[...f,id];put('accounts',ses,m);render()}else if(a==='fsv'){F.svc=id;F.fav=0;render()}else if(a==='ffav'){F.fav=F.fav?0:1;render()}else if(a==='lang'){LANG=id;try{localStorage.setItem('pc2l',id)}catch(x){}document.documentElement.lang=id;if(PUSHAPI)PUSHAPI.sync();$('#ov').innerHTML='';render()}else if(a==='theme'){const nt=curTheme()==='dark'?'light':'dark';document.documentElement.dataset.theme=nt;try{localStorage.setItem('pc2t',nt)}catch(x){}render()}else if(a==='dellib'){const p=Object.values(D.dph).find(x=>x.cid==='lib'&&x.n===id);if(p&&isAdm()){del('dph',p.id);render()}}else if(a==='delph'){const p=Object.values(D.dph).find(x=>x.cid===ses&&x.n===id);if(p){del('dph',p.id);render()}}else if(a==='sw'){const c=D.chefs[ses];c.sched=c.sched||{};const w=Object.assign({on:1,s:9,e:22},c.sched[id]);if(w.on){const bad=act(ses).some(o=>{for(let i=0;i<o.days;i++){const dd=addD(o.date,i);if(dd>=today&&new Date(dd+'T00:00:00Z').getUTCDay()===+id)return true}return false});if(bad){toast('Нельзя выключить: на этот день есть заказ');return}}w.on=w.on?0:1;c.sched[id]=w;put('chefs',ses,c);render()}else if(a==='chat'){chat(id)}else if(a==='msend'){const t=val('mt').trim();if(!t)return;const mid='m'+Date.now()+Math.random().toString(36).slice(2,6);put('msgs',mid,{id:mid,oid:CH.oid,from:ses,t:t.slice(0,300),ts:Date.now()});$('#mt').value='';chat(CH.oid);const i=$('#mt');if(i)i.focus()}else if(a==='rep'){reBook(D.orders[id])}else if(a==='adok'&&FILEAPI&&!docsOf(id).some(x=>x.st===1)){sheet(`<h2 class="d" style="margin-top:28px">Документы не приняты</h2><div class="note">У специалиста нет ни одного принятого документа. Клиенты увидят профиль с отметкой «Проверен».</div><button class="btn" data-a="adok2" data-id="${esc(id)}">Всё равно подтвердить</button><button class="btn alt" data-a="closex">Отмена</button>`)}else if(a==='adok'||a==='adok2'){$('#ov').innerHTML='';const c=D.chefs[id];c.ver=true;c.ban=false;put('chefs',id,c);render();toast('Специалист подтверждён')}else if(a==='adban'){const c=D.chefs[id];c.ban=true;put('chefs',id,c);render()}
});
let openId='';function findOpen(){return openId}
const _oc=openChef;openChef=function(id,k){openId=id;_oc(id,k)};
document.addEventListener('change',e=>{const a=e.target.dataset.a;if(a==='bd'){B.date=e.target.value||today;bookView()}if(a==='bt'){B.time=e.target.value;bookView()}if(a==='bdi')B.di=e.target.value;const b=e.target.dataset.b;if(b&&e.target.tagName==='SELECT')bookSet(b,e.target.value);const sf=e.target.dataset.sf;if(sf&&SF&&e.target.tagName==='SELECT'){SF[sf]=e.target.value;SF.dirty=1;render()}if(a==='fspx'){F.sp=e.target.value;render()}if(a==='flng'){F.lng=e.target.value;render()}if(a==='fcity'){F.city=e.target.value;F.d='';render()}if(a==='acc2'){AC=e.target.value;render()}if(a==='fdist'){F.d=e.target.value;render()}if(a==='fsort'){F.sort=e.target.value;render()}if(a==='ss'||a==='se'){const c=D.chefs[ses],d=e.target.dataset.id;c.sched=c.sched||{};const w=Object.assign({on:1,s:9,e:22},c.sched[d]);w[a==='ss'?'s':'e']=+e.target.value;if(w.e<=w.s){if(a==='ss')w.e=Math.min(23,w.s+1);else w.s=Math.max(6,w.e-1)}c.sched[d]=w;put('chefs',ses,c);render()}});
document.addEventListener('input',e=>{const a=e.target.dataset.a,ds=e.target.dataset;if(ds.af){A[ds.af]=ds.af==='age'?e.target.checked:e.target.value;return}if(ds.sf&&SF){SF[ds.sf]=e.target.value;SF.dirty=1;if(ds.sf==='rate')lowUpd('rate',e.target.value);return}if(ds.sfp&&SF){SF.pr[ds.sfp]=e.target.value;SF.dirty=1;lowUpd(ds.sfp,e.target.value);return}if(ds.b==='qty'){B.qty=e.target.value;bookView();return}if(a==='sq'){SQ=e.target.value;const l=$('#sql');if(l)l.innerHTML=sqList();return}if(a==='bn')B.note=e.target.value;if(a==='ba'){B.addr=e.target.value;const sb=$('#sbtn');if(sb)sb.disabled=!!B.cf||!B.addr.trim();const na=$('#noa');if(na)na.hidden=!!B.addr.trim()}if(a==='fq'){F.q=e.target.value;render();const q=$('#q');if(q){q.focus();q.setSelectionRange(F.q.length,F.q.length)}}});
let rt=0;const later=()=>{cancelAnimationFrame(rt);rt=requestAnimationFrame(()=>{const f=document.activeElement;if(!ready||!me())return;if(f&&/INPUT|TEXTAREA|SELECT/.test(f.tagName)&&f.closest('#app'))return;render()})};
document.addEventListener('change',e=>{const t=e.target;if(!t.classList||!t.classList.contains('pfd')||!t.files[0])return;const lib=!!t.dataset.lib&&isAdm(),c=D.chefs[ses],wk=!!t.dataset.work,n=wk?'w'+Date.now():t.dataset.dish;if((!c&&!lib)||!n)return;const img=new Image(),u=URL.createObjectURL(t.files[0]);img.onload=()=>{const k=Math.min(1,480/img.width),cv=document.createElement('canvas');cv.width=Math.round(img.width*k);cv.height=Math.round(img.height*k);paintPic(cv,img,0,0,cv.width,cv.height);URL.revokeObjectURL(u);let q=.74,d=cv.toDataURL('image/jpeg',q);if(!okPic(d)){toast('Не удалось открыть фото');return}while(d.length>42000&&q>.4){q-=.08;d=cv.toDataURL('image/jpeg',q)}const cid=lib?'lib':ses,id=wk?cid+'_'+n:cid+'_'+hs(n)+'x'+n.length;put('dph',id,{id,cid,n,d});render();toast('Фото добавлено')};img.onerror=()=>toast('Не удалось открыть фото');img.src=u});
document.addEventListener('change',e=>{if(e.target.id!=='pa'||!e.target.files[0])return;const c=D.chefs[ses];if(!c)return;const img=new Image(),u=URL.createObjectURL(e.target.files[0]);img.onload=()=>{const m=Math.min(img.width,img.height),cv=document.createElement('canvas');cv.width=cv.height=200;{const k=200/m;paintPic(cv,img,(200-img.width*k)/2,(200-img.height*k)/2,img.width*k,img.height*k)}URL.revokeObjectURL(u);const av=cv.toDataURL('image/jpeg',.8);if(!okPic(av)){toast('Не удалось открыть фото');return}c.avatar=av;put('chefs',ses,c);render();toast('Фото добавлено')};img.onerror=()=>toast('Не удалось открыть фото');img.src=u});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.id==='mt'){e.preventDefault();const b=$('[data-a=msend]');if(b)b.click()}});
/* the phone's Back button returns from a category to the home page */
addEventListener('popstate',e=>{if(ADM)return;const c=(e.state&&e.state.cat)||'';if(c!==F.cat){F=Object.assign(F0(),{cat:c});if(ses&&me()&&me().role==='client'&&c)tab='home';$('#ov').innerHTML='';render()}});
/* after sign-in the client lands in the category that was chosen before it */
function wantGo(){const w=A.want,v=A.wsv;A={step:1,err:''};SF=null;tab='';F=w&&catG(w)?Object.assign(F0(),{cat:w,svc:v&&Object.values(D.chefs).some(c=>c.ver!==false&&(c.svcs||[]).includes(v))?v:''}):F0()}
/* ?join or ?join=guide (short: /join, /join/guide): a link for specialists that skips the home page */
function joinOff(){const u=new URL(location.href);if(!u.searchParams.has('join'))return;u.searchParams.delete('join');try{history.replaceState(history.state,'',u.pathname+u.search+u.hash)}catch(e){}}
{const j=new URLSearchParams(location.search).get('join');if(j!==null&&!ADM)A={step:1,err:'',open:1,want:/^[a-z][a-z0-9_]{1,30}$/.test(j)?j:'',wsv:'',join:true}}
{const w=new URLSearchParams(location.search).get('cat');if(w&&/^[a-z][a-z0-9_]{1,30}$/.test(w))F.cat=w}
