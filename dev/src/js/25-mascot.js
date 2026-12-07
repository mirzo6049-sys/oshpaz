/* mascot: chef on a bike with a giant penne */
const mascotSvg=()=>`<svg viewBox="0 0 400 290" aria-hidden="true"><defs><pattern id="ck" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" class="cr"/><rect width="7" height="7" class="fb"/><rect x="7" y="7" width="7" height="7" class="fb"/></pattern></defs><path class="ln" d="M20 268H380"/><circle class="ln" cx="95" cy="214" r="52"/><circle class="ln" cx="305" cy="214" r="52"/><path class="ln" d="M95 214L172 214L150 150M172 214L262 150M150 150L262 150M262 150L305 214M262 150L252 130M240 130H270M138 146H166"/><path class="ln" fill="url(#ck)" d="M168 148L204 140L230 206L196 212Z"/><path class="ln cr" d="M196 212L232 214L228 224L190 222Z"/><g transform="rotate(-16 205 140)"><rect class="gd" x="105" y="108" width="196" height="62" rx="12"/><path class="gl" d="M116 120H290M116 131H290M116 142H290M116 153H290"/><ellipse cx="301" cy="139" rx="13" ry="31" fill="#c99a2a" stroke="var(--ink)" stroke-width="3.5"/></g><path class="ln" d="M150 130C130 150 138 178 166 182M170 124C152 146 160 170 186 176"/><path class="ln cr" d="M214 58C200 54 198 38 212 34C216 20 234 20 238 30C250 24 262 36 254 48C262 58 250 70 240 66Z"/><circle class="ln cr" cx="236" cy="86" r="16"/><path class="ln" d="M228 86Q232 90 236 86M230 95Q238 100 244 94"/><path class="fb" d="M222 80C196 68 140 78 118 102C142 122 192 114 224 98Z"/></svg>`;
/* hero: Tajik dishes replace each other every HSMS ms (only the current and the next photo are downloaded) */
const HSD=['Курутоб','Плов','Манты','Самбуса','Шурпа','Шашлык'],HSMS=1500,HSB={};let HSI=0,HSL=null;
const hsSrc=n=>{if(n==='Курутоб'&&/kurutob/.test(PHOTO))return PHOTO;const u=(typeof BUILT!=='undefined'&&BUILT[n])||'';return u.indexOf('images.unsplash.com')>0?u.replace('w=640&h=640','w=900&h=700'):u};
const mascot=()=>{if(!HSL)HSL=HSD.filter(n=>hsSrc(n));const L=HSL;if(L.length<2)return`<div class="pic phb" role="img" aria-hidden="true"></div>`;HSI%=L.length;
 return`<div class="pic hs" aria-hidden="true">${L.map((n,i)=>{const near=i===HSI||i===(HSI+1)%L.length;return`<img alt="" data-n="${n}" ${near?'src':'data-src'}="${hsSrc(n)}"${i===HSI?' class="on"':''} decoding="async">`}).join('')}<span class="hsn">${tr(L[HSI])}</span></div>`};
function hsTick(){if(document.hidden)return;const h=document.querySelector('.hs');if(!h)return;try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return}catch(e){}
 const im=[...h.querySelectorAll('img')],n=im.length;if(n<2)return;
 for(let k=1;k<n;k++){const j=(HSI+k)%n,x=im[j];if(HSB[x.dataset.n])continue;
  if(!x.getAttribute('src')){x.src=x.dataset.src;return}
  if(!x.complete)return;
  if(!x.naturalWidth){const f=typeof FB!=='undefined'&&typeof BUILT!=='undefined'?FB[BUILT[x.dataset.n]]:'';if(f&&x.dataset.fb!=='1'){x.dataset.fb='1';x.src=f;return}HSB[x.dataset.n]=1;continue}
  im[HSI%n].classList.remove('on');x.classList.add('on');HSI=j;
  const c=h.querySelector('.hsn');if(c)c.textContent=tr(x.dataset.n);
  const y=im[(j+1)%n];if(!y.getAttribute('src')&&y.dataset.src)y.src=y.dataset.src;return}}
setInterval(hsTick,HSMS);