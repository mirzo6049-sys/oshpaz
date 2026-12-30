/* the only home of the app is oshpaz.pages.dev (later oshpaz.tj): a copy on another host has no protective headers */
if(/\.github\.io$/.test(location.hostname))location.replace('https://oshpaz.pages.dev/');
const PHOTO=(document.querySelector('#splash img')||{}).src||'';
{const st=document.createElement('style');st.textContent='.phb{background:url('+PHOTO+') 50% 53%/100% auto no-repeat}';document.head.appendChild(st)}
const SP=['Национальная кухня','Гриль','Выпечка','Европейская','Еда на неделю'];
const DISTR=['Исмоили Сомони','Сино','Фирдавси','Шохмансур'];
const BG=['#ffd9bf','#f9d0d6','#ffe0b8','#fbd9cc','#fde1c4','#f7cdd4'];
const COL=['accounts','chefs','orders','msgs','dph','busy','cats','svcs','rvw','docs','files','addr','wait'];
const EMPTY=()=>Object.fromEntries(COL.map(c=>[c,{}]));
let D=EMPTY(),PD='',NT={},DB=null,ready=false,isAdmin=false,ADM=location.hash==='#admin',admTab='ov',admCf='all',admOs='all',adminChecked=false,CH={},ses=null,tab='',A={step:1,err:''},B={},selDay='',F0=()=>({q:'',sp:'',svc:'',sort:'r',fav:0,d:'',city:'',lng:'',cat:''}),F=F0(),SF=null,AC='',ACS='',R={};
try{const x=JSON.parse(localStorage.getItem('pc2')||'null');if(x)D=Object.assign(D,x.D||{});ses=localStorage.getItem('pc2s')}catch(e){}
const $=s=>document.querySelector(s),nf=n=>{const[a,b]=String(Math.round(n*100)/100).split('.');return a.replace(/\B(?=(\d{3})+(?!\d))/g,' ')+(b?(LANG==='en'?'.':',')+b:'')};
/* instead of the double question mark operator: Android 10 phones with an old WebView cannot read it */
const nz=(v,d)=>v==null?d:v;
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const hs=s=>[...String(s)].reduce((a,c)=>a+c.charCodeAt(0),0),pc=c=>'p'+(hs(c.id)%4+1),bgc=c=>BG[hs(c.id)%6];
const rec=p=>p<=2?2:p<=4?3:p<=8?4:p<=12?5:6;
const iso=d=>d.toISOString().slice(0,10),tjNow=()=>new Date(Date.now()+18e6),hourNow=()=>tjNow().getUTCHours();
/* "today" is the day in Tajikistan (UTC+5), whatever the phone says, and it moves on while the app stays open */
let today=iso(tjNow());const dayTick=()=>{const d=iso(tjNow());if(d!==today){today=d;later()}};setInterval(dayTick,3e4);document.addEventListener('visibilitychange',()=>{if(!document.hidden)dayTick()});
const addD=(s,n)=>{const d=new Date(s+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+n);return iso(d)};
let LANG='ru';try{LANG=localStorage.getItem('pc2l')||'ru'}catch(e){}
const TGM=['январ','феврал','март','апрел','май','июн','июл','август','сентябр','октябр','ноябр','декабр'],TGW=['Яш','Дш','Сш','Чш','Пш','Ҷм','Шн'];
const fd=s=>LANG==='tg'?(+s.slice(8))+' '+TGM[+s.slice(5,7)-1]:new Date(s+'T00:00:00Z').toLocaleDateString(LANG==='en'?'en-GB':'ru-RU',{day:'numeric',month:'short',timeZone:'UTC'});
const wd=s=>LANG==='tg'?TGW[new Date(s+'T00:00:00Z').getUTCDay()]:new Date(s+'T00:00:00Z').toLocaleDateString(LANG==='en'?'en-GB':'ru-RU',{weekday:'short',timeZone:'UTC'});
let _pt=0;const persist=()=>{clearTimeout(_pt);_pt=setTimeout(()=>{try{const{dph,msgs,...r}=D;localStorage.setItem('pc2',JSON.stringify({D:r}))}catch(e){}},900)};
function put(c,id,o){D[c][id]=o;persist();attachPh();if(DB)DB.collection(c).doc(id).set(o).catch(()=>toast('Не удалось сохранить в общую базу'))}
function del(c,id){delete D[c][id];persist();if(DB)DB.collection(c).doc(id).delete().catch(()=>toast('Не удалось удалить'))}
/* write and wait for the server: the screen says "saved" only when it really is */
function saveW(c,id,o){const old=D[c][id];D[c][id]=o;persist();attachPh();if(!DB)return Promise.resolve();return DB.collection(c).doc(id).set(o).catch(e=>{if(old)D[c][id]=old;else delete D[c][id];if(DB&&DB.resync)DB.resync(c).then(()=>render()).catch(()=>{});throw e})}
const me=()=>ses&&D.accounts[ses];