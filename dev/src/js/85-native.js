/* the screen behaves like an installed app: every page keeps its own scroll position, a page opens with a short push
   and closes backwards, tabs switch at once, the bottom bar steps aside for the keyboard */
{const SCR={};let was=null,IG=0,igT=0,down=0,tn=0;
 /* the built-in browser of Instagram on iPhone rests a page not at its beginning but lower, by the height of the status bar (59 on iPhone 14 Pro Max):
    the first lines hide under our bar, and on a short page the bar itself hides. The page gets the same empty strip on top; its height is measured, not guessed */
 const igOn=gIn()&&isIOS(),igPut=v=>{IG=v;document.documentElement.classList.toggle('ig',true);document.documentElement.style.setProperty('--ig',v+'px');try{sessionStorage.setItem('pcig',v)}catch(e){}},
 igSee=()=>{clearTimeout(igT);if(!igOn)return;const n=tn;igT=setTimeout(()=>{const y=Math.round(scrollY);setTimeout(()=>{if(n!==tn||down||document.hidden||y!==Math.round(scrollY)||$('#ov').firstChild||document.body.classList.contains('kb'))return;if(y>=0&&y<=130&&Math.abs(y-IG)>1){igPut(y);scrollTo(0,0)}},90)},330)};
 if(igOn){let v=null;try{v=sessionStorage.getItem('pcig')}catch(e){}const h=Math.max(screen.height,screen.width);igPut(v!==null?+v:h>=956||h===874?62:h===912?68:h===932||h===852?59:h===926||h===844?47:h===896?46:h===812?46:20);scrollTo(0,0);igSee();addEventListener('load',igSee)}
 const vk=()=>ADM?'adm':(!me()&&(A.open||A.step>1||A.err))?'auth'+A.step:tab+'|'+(F.cat||''),dep=k=>/^auth/.test(k)?2:/\|.+/.test(k)?1:0,
 go=()=>{if(!was)return;const w=was,k=vk();was=null;if(k===w.k){if(w.tab&&w.y>IG+4&&k.indexOf(w.tab+'|')===0)scrollTo({top:0,behavior:'smooth'});return}
  SCR[w.k]=w.y;const back=dep(k)<dep(w.k);if(back)scrollTo(0,SCR[k]||0);else scrollTo(0,0);if(!back||!SCR[k])igSee();
  const el=$('#app'),c=dep(k)===dep(w.k)?'':back?'pgb':'pgf';el.classList.remove('pgf','pgb');if(c){void el.offsetWidth;el.classList.add(c);clearTimeout(go.t);go.t=setTimeout(()=>el.classList.remove('pgf','pgb'),260)}};
 document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-a]');was={k:vk(),y:scrollY,tab:b&&b.dataset.a==='tab'?b.dataset.id:''}},true);
 document.addEventListener('click',go);
 addEventListener('popstate',()=>{was={k:'x|x',y:scrollY,tab:''};go()});
 /* touch: the pressed look appears at once; the keyboard does not push the bottom bar over the form */
 document.addEventListener('touchstart',()=>{},{passive:true});
 /* no elastic pull: at the very top or bottom the page stays where it is when the finger drags further */
 let ty=0,tx=0;const box=t=>{for(let e=t;e&&e.nodeType===1&&e!==document.body&&e!==document.documentElement;e=e.parentElement){if(e.scrollHeight>e.clientHeight+1&&/auto|scroll/.test(getComputedStyle(e).overflowY))return e}return null};
 ['touchend','touchcancel'].forEach(n=>document.addEventListener(n,()=>{down=0},{passive:true}));
 document.addEventListener('touchstart',e=>{down=1;tn++;ty=e.touches[0].clientY;tx=e.touches[0].clientX},{passive:true});
 document.addEventListener('touchmove',e=>{if(!e.cancelable||e.touches.length>1||MP)return;const t=e.touches[0],dy=t.clientY-ty,dx=t.clientX-tx;if(Math.abs(dx)>Math.abs(dy)||!dy)return;if(e.target.type==='range')return;
  const b=box(e.target),d=document.scrollingElement;if(!b&&$('#ov').firstChild){e.preventDefault();return}const p=b||d,top=p.scrollTop<=(b?0:IG),end=p.scrollTop+(b?p.clientHeight:innerHeight)>=p.scrollHeight-1;if((dy>0&&top)||(dy<0&&end))e.preventDefault()},{passive:false});
 const typ=e=>/^(INPUT|TEXTAREA)$/.test(e.target.nodeName)&&!/^(checkbox|radio|file|button|submit|range)$/.test(e.target.type);
 if(matchMedia('(pointer:coarse)').matches){document.addEventListener('focusin',e=>{if(typ(e))document.body.classList.add('kb')});document.addEventListener('focusout',()=>setTimeout(()=>{const f=document.activeElement;if(!f||!typ({target:f}))document.body.classList.remove('kb')},60))}}
