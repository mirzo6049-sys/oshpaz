const GM={};GL.split('\n').forEach(l=>{const p=l.split('|');GM[p[0]]=[p[1],p[2]]});
const rxe=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const RX=new RegExp('(^|[^\\p{L}])('+Object.keys(GM).sort((a,b)=>b.length-a.length).map(rxe).join('|')+')(?![\\p{L}])','gu');
const tr=s=>LANG==='ru'?s:s.replace(RX,(m,p,ph)=>p+GM[ph][LANG==='tg'?0:1]);
/* people's own words and names from the catalogue stay as they are: they sit inside [data-nt] */
const ntIn=e=>!!(e&&e.closest&&e.closest('[data-nt]'));
function trNode(n){if(LANG==='ru'||!n)return;if(n.nodeType===3){const p=n.parentNode?n.parentNode.nodeName:'';if(!/^(TEXTAREA|SCRIPT|STYLE)$/.test(p)&&!ntIn(n.parentNode)){const v=tr(n.nodeValue);if(v!==n.nodeValue)n.nodeValue=v}return}if(n.nodeType!==1)return;const w=document.createTreeWalker(n,NodeFilter.SHOW_TEXT),a=[];let t;while(t=w.nextNode())a.push(t);a.forEach(trNode);[n,...n.querySelectorAll('[placeholder],[aria-label]')].forEach(e=>['placeholder','aria-label'].forEach(k=>{const v=e.getAttribute(k);if(v){const x=tr(v);if(x!==v)e.setAttribute(k,x)}}))}