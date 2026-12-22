/* in-place DOM patching: updates change only what differs, so scroll, focus, images and animations stay put */
function _syncAttrs(x,y){for(const a of [...x.attributes])if(!y.hasAttribute(a.name))x.removeAttribute(a.name);for(const a of [...y.attributes])if(x.getAttribute(a.name)!==a.value)x.setAttribute(a.name,a.value)}
function _sync(a,b){const ak=[...a.childNodes],bk=[...b.childNodes],n=Math.max(ak.length,bk.length);
 for(let i=0;i<n;i++){const x=ak[i],y=bk[i];
  if(!y){a.removeChild(x);continue}
  if(!x){a.appendChild(y);continue}
  if(x.nodeType!==y.nodeType||x.nodeName!==y.nodeName||(x.nodeType===1&&x.id!==y.id)){a.replaceChild(y,x);continue}
  if(x.nodeType!==1){if(x.nodeValue!==y.nodeValue)x.nodeValue=y.nodeValue;continue}
  _syncAttrs(x,y);const t=x.nodeName,live=x===document.activeElement;
  if(t==='INPUT'){if(x.type==='checkbox'||x.type==='radio'){if(x.checked!==y.checked)x.checked=y.checked}else if(!live&&x.type!=='file'){const v=y.getAttribute('value')||'';if(x.value!==v)x.value=v}}
  else if(t==='TEXTAREA'){if(!live&&x.value!==y.value)x.value=y.value}
  else{_sync(x,y);if(t==='SELECT'&&!live&&x.value!==y.value)x.value=y.value}}}
function patchHTML(el,html){const t=document.createElement('template');t.innerHTML=html;[...t.content.childNodes].forEach(trNode);_sync(el,t.content)}
(function(){const d=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');['app','nav'].forEach(id=>{const el=document.getElementById(id);if(el)Object.defineProperty(el,'innerHTML',{configurable:true,get(){return d.get.call(this)},set(h){patchHTML(this,String(h))}})})})();
function sheet(h,keep){const o=$('#ov'),old=o.querySelector('.sheet'),html=`<div class="ov" data-a="close"><div class="sheet" role="dialog" aria-modal="true"><div class="xw"><button class="x" data-a="closex" aria-label="Закрыть">${pic('x')}</button></div>${h}</div></div>`;if(keep&&old){patchHTML(o,html);return}o.innerHTML=html}