/* the screen behaves like an installed app: every page keeps its own scroll position, a page opens with a short push
   and closes backwards, tabs switch at once, the bottom bar steps aside for the keyboard */
{const SCR={};let was=null;
 const vk=()=>ADM?'adm':(!me()&&(A.open||A.step>1||A.err))?'auth'+A.step:tab+'|'+(F.cat||''),dep=k=>/^auth/.test(k)?2:/\|.+/.test(k)?1:0,
 go=()=>{if(!was)return;const w=was,k=vk();was=null;if(k===w.k){if(w.tab&&w.y>4&&k.indexOf(w.tab+'|')===0)scrollTo({top:0,behavior:'smooth'});return}
  SCR[w.k]=w.y;const back=dep(k)<dep(w.k);if(back)scrollTo(0,SCR[k]||0);else if(!w.tab)scrollTo(0,0);
  const el=$('#app'),c=dep(k)===dep(w.k)?'':back?'pgb':'pgf';el.classList.remove('pgf','pgb');if(c){void el.offsetWidth;el.classList.add(c);clearTimeout(go.t);go.t=setTimeout(()=>el.classList.remove('pgf','pgb'),260)}};
 document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-a]');was={k:vk(),y:scrollY,tab:b&&b.dataset.a==='tab'?b.dataset.id:''}},true);
 document.addEventListener('click',go);
 addEventListener('popstate',()=>{was={k:'x|x',y:scrollY,tab:''};go()});
 /* touch: the pressed look appears at once; the keyboard does not push the bottom bar over the form */
 document.addEventListener('touchstart',()=>{},{passive:true});
 const typ=e=>/^(INPUT|TEXTAREA)$/.test(e.target.nodeName)&&!/^(checkbox|radio|file|button|submit|range)$/.test(e.target.type);
 if(matchMedia('(pointer:coarse)').matches){document.addEventListener('focusin',e=>{if(typ(e))document.body.classList.add('kb')});document.addEventListener('focusout',()=>setTimeout(()=>{const f=document.activeElement;if(!f||!typ({target:f}))document.body.classList.remove('kb')},60))}}
