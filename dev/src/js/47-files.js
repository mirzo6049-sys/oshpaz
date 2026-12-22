/* private files: verification documents of a specialist and files of an order. Hosted version only (FILEAPI) */
let FILEAPI=null;
const DK={id:'Удостоверение личности',cert:'Сертификат или диплом',other:'Другой документ'},DST=['На проверке','Принят','Отклонён'];
const docRow=(x,adm)=>`<div class="drw"><div style="min-width:0;flex:1"><b>${DK[x.k]||DK.other}</b><div class="mut elp" data-nt>${esc(x.name)}</div>${x.st===2&&x.note?`<div class="err" data-nt style="margin-top:2px">${esc(x.note)}</div>`:''}</div><span class="st ${x.st===1?'pd':''}" style="margin:0">${DST[x.st]||''}</span><button class="opt sm" data-a="fopen" data-id="d:${esc(x.id)}">Открыть</button>${adm?`${x.st!==1?`<button class="opt sm" data-a="dcok" data-id="${esc(x.id)}">Принять</button>`:''}${x.st!==2?`<button class="opt sm" data-a="dcno" data-id="${esc(x.id)}">Отклонить</button>`:''}`:x.st!==1?`<button class="opt sm" data-a="dcdel" data-id="${esc(x.id)}" aria-label="Удалить">✕</button>`:''}</div>`;
const docsOf=id=>Object.values(D.docs).filter(x=>x.cid===id).sort((a,b)=>a.ts-b.ts);
function docsView(c){if(!FILEAPI)return'';const L=docsOf(c.id);return`<div class="lb">Документы для проверки</div><div class="mut" style="margin:-4px 0 8px">Их видите только вы и администратор. Фото или PDF до 8 МБ.</div>${L.map(x=>docRow(x,0)).join('')}${L.length<10?`<div class="chips wr" style="margin-top:10px">${Object.entries(DK).map(([k,t])=>`<label class="opt fup">+ ${t}<input type="file" class="hf" data-doc="${k}" accept="image/jpeg,image/png,image/webp,application/pdf"></label>`).join('')}</div>`:''}`}
const filesOf=oid=>Object.values(D.files).filter(x=>x.oid===oid).sort((a,b)=>a.ts-b.ts);
function filesView(o){if(!FILEAPI)return'';const L=filesOf(o.id),can=o.st<3;if(!L.length&&!can)return'';
 return`<div class="fls">${L.map(x=>`<button class="fl1" data-a="fopen" data-id="f:${esc(x.id)}"><span aria-hidden="true">📎</span><span class="elp" data-nt>${esc(x.name)}</span></button>`).join('')}${can?`<label class="fl1 fup"><span aria-hidden="true">+</span>${okind(o)==='trans'?'Прикрепить документ':'Прикрепить файл'}<input type="file" class="hf" data-file="${esc(o.id)}" accept="image/jpeg,image/png,image/webp,application/pdf,.docx"></label>`:''}</div>`}
/* the real type is read from the first bytes, not from the name */
async function fileExt(f,docx){const b=new Uint8Array(await f.slice(0,12).arrayBuffer()),t=(i,s)=>[...s].every((c,k)=>b[i+k]===c.charCodeAt(0));
 if(b[0]===255&&b[1]===216&&b[2]===255)return'jpg';if(b[0]===137&&t(1,'PNG'))return'png';if(t(0,'RIFF')&&t(8,'WEBP'))return'webp';if(t(0,'%PDF'))return'pdf';if(docx&&t(0,'PK')&&/\.docx$/i.test(f.name))return'docx';return''}
/* photos of documents: smaller, and without the place where they were taken */
const shrink=f=>new Promise(res=>{const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{const k=Math.min(1,2000/Math.max(im.width,im.height)),cv=document.createElement('canvas');cv.width=Math.round(im.width*k);cv.height=Math.round(im.height*k);const x=cv.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,cv.width,cv.height);x.drawImage(im,0,0,cv.width,cv.height);URL.revokeObjectURL(u);cv.toBlob(b=>res(b),'image/jpeg',.86)};im.onerror=()=>{URL.revokeObjectURL(u);res(null)};im.src=u});
async function upFile(f,to){const doc=!!to.k,max=doc?8:15;
 try{let ext=await fileExt(f,!doc),b=f;if(!ext){toast(doc?'Подходят фото (JPG, PNG) и PDF':'Подходят фото, PDF и DOCX');return}
  if(doc&&ext!=='pdf'){b=await shrink(f);if(!b){toast('Не удалось открыть фото');return}ext='jpg'}
  if(b.size>max*1048576){toast(doc?'Файл больше 8 МБ':'Файл больше 15 МБ');return}
  toast('Загружаем файл…');const nm=String(f.name||'').slice(-120)||('file.'+ext),id=(doc?'d':'f')+Date.now()+Math.random().toString(36).slice(2,6);
  if(doc){const p=await FILEAPI.up('osh-docs',ses,b,ext);try{await saveW('docs',id,{id,cid:ses,path:p,name:nm,k:to.k,st:0,ts:Date.now()})}catch(e){FILEAPI.rm('osh-docs',[p]).catch(()=>{});throw e}}
  else{const p=await FILEAPI.up('osh-files',to.oid,b,ext);try{await saveW('files',id,{id,oid:to.oid,from:ses,path:p,name:nm,ts:Date.now()})}catch(e){FILEAPI.rm('osh-files',[p]).catch(()=>{});throw e}
   const mid='m'+Date.now()+Math.random().toString(36).slice(2,6);put('msgs',mid,{id:mid,oid:to.oid,from:ses,t:'📎 '+nm,ts:Date.now()})}
  render();if($('#msgs'))chat(CH.oid);toast('Файл загружен')}
 catch(e){toast(sbErr(e))}}
let FURL='';
async function openFile(ref){const[k,id]=[ref.slice(0,1),ref.slice(2)],x=(k==='d'?D.docs:D.files)[id];if(!x)return;
 sheet('<div class="spin" aria-hidden="true"></div><div class="empty">Загрузка…</div>');
 try{const b=await FILEAPI.get(k==='d'?'osh-docs':'osh-files',x.path);if(FURL)URL.revokeObjectURL(FURL);FURL=URL.createObjectURL(b);const im=/\.(jpg|png|webp)$/.test(x.path);
  sheet(`<h2 class="d" style="margin-top:28px;font-size:22px;padding-right:50px;overflow-wrap:anywhere" data-nt>${esc(x.name)}</h2>${im?`<img src="${FURL}" alt="" style="display:block;width:100%;border-radius:20px;margin-top:16px">`:''}<a class="btn" style="text-decoration:none" href="${FURL}" download="${esc(String(x.name).replace(/(\.[A-Za-z0-9]{1,8})+$/,'')+x.path.slice(x.path.lastIndexOf('.')))}">Скачать</a>${k==='f'&&x.from===ses?`<button class="btn alt" data-a="fldel" data-id="${esc(x.id)}">Удалить файл</button>`:''}`)}
 catch(e){$('#ov').innerHTML='';toast(sbErr(e))}}
document.addEventListener('change',e=>{const t=e.target;if(!t.dataset||t.type!=='file'||!t.files[0])return;if(t.dataset.doc)upFile(t.files[0],{k:t.dataset.doc});else if(t.dataset.file)upFile(t.files[0],{oid:t.dataset.file});else return;t.value=''});
function fileAct(a,id){
 if(a==='fopen')openFile(id);
 else if(a==='dcok')saveW('docs',id,{...D.docs[id],st:1,note:''}).then(()=>{render();toast('Документ принят')}).catch(e=>toast(sbErr(e)));
 else if(a==='dcno')sheet(`<h2 class="d" style="margin-top:28px">Отклонить документ?</h2><div class="lb">Причина</div><input class="fld" id="dcn" maxlength="200" placeholder="Например: фото нечёткое" aria-label="Причина"><button class="btn" data-a="dcno2" data-id="${esc(id)}">Отклонить</button>`);
 else if(a==='dcno2')saveW('docs',id,{...D.docs[id],st:2,note:val('dcn')}).then(()=>{$('#ov').innerHTML='';render();toast('Документ отклонён')}).catch(e=>toast(sbErr(e)));
 else if(a==='dcdel'||a==='fldel'){const c=a==='dcdel'?'docs':'files',x=D[c][id];if(!x)return;FILEAPI.rm('osh-'+c,[x.path]).then(()=>{del(c,id);$('#ov').innerHTML='';render();toast('Файл удалён')}).catch(e=>toast(sbErr(e)))}}
const FACT=['fopen','dcok','dcno','dcno2','dcdel','fldel'];
