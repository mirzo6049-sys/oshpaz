// Browser side of the test bench: the few supabase-js calls the app makes, sent to server.mjs (a real Postgres with RLS)
(()=>{const tok=()=>localStorage.getItem('mock-uid')||'';
const call=async(p,b)=>{const r=await fetch('/mock/'+p,{method:'POST',headers:{'content-type':'application/json','x-uid':tok()},body:JSON.stringify(b||{})});return r.json()};
window.supabase={createClient(){const L=[];const user=()=>{const id=tok();return id?{id,email:localStorage.getItem('mock-mail')}:null};
 const sess=()=>{const u=user();return u?{user:u,access_token:u.id}:null},fire=e=>L.forEach(f=>f(e,sess()));
 const q=t=>{const s={t,op:'select',w:[]};const o={select(c){s.ret=c;if(s.op==='select')s.cols=c;return o},insert(d){s.op='insert';s.d=d;return o},update(d){s.op='update';s.d=d;return o},delete(){s.op='delete';return o},eq(k,v){s.w.push([k,v]);return o},in(k,L){s.in=[k,L];return o},then(a,b){return call('q',s).then(a,b)}};return o};
 return{auth:{getSession:async()=>({data:{session:sess()}}),onAuthStateChange(f){L.push(f);return{data:{subscription:{unsubscribe(){}}}}},
   async signInWithOtp({email}){window.__mail=email;return{error:null}},
   async verifyOtp({email,token}){if(token!=='12345678')return{error:{message:'Token has expired or is invalid'}};const r=await call('login',{email});localStorage.setItem('mock-uid',r.id);localStorage.setItem('mock-mail',email);setTimeout(()=>fire('SIGNED_IN'),0);return{error:null}},
   async signOut(){localStorage.removeItem('mock-uid');fire('SIGNED_OUT');return{error:null}},async signInWithOAuth(){return{error:null}}},
  from:q,rpc:(f,a)=>call('rpc',{f,a:a||{}}),
  channel(){const H=[];let tm,rev=-1,prev={};const ch={on(_,o,f){H.push([o.table,f]);return ch},subscribe(cb){setTimeout(()=>cb('SUBSCRIBED'),50);const key=r=>r.id||r.order_id;
    const tick=async()=>{const r=await call('rev');if(r.rev!==rev){const first=rev<0;rev=r.rev;for(const[t,f]of H){const{data}=await q(t).select('*');if(!data)continue;const m={};data.forEach(x=>m[key(x)]=x);if(!first){const p=prev[t]||{};for(const k in m)if(!p[k]||JSON.stringify(p[k])!==JSON.stringify(m[k]))f({eventType:p[k]?'UPDATE':'INSERT',new:m[k],old:{}});for(const k in p)if(!m[k])f({eventType:'DELETE',new:{},old:p[k]})}prev[t]=m}}tm=setTimeout(tick,250)};tick();return ch},stop(){clearTimeout(tm)}};return ch},
  removeChannel(c){c.stop()},
  storage:{from:b=>({async upload(p,blob){const r=await fetch('/mock/up?b='+b+'&p='+encodeURIComponent(p),{method:'POST',headers:{'x-uid':tok(),'content-type':blob.type||'application/octet-stream'},body:blob});return r.json()},
   async download(p){const r=await fetch('/mock/down?b='+b+'&p='+encodeURIComponent(p),{headers:{'x-uid':tok()}});if(!r.ok)return{data:null,error:{message:'Object not found'}};return{data:await r.blob(),error:null}},
   async remove(L){return call('rm',{b,L})}})}}}}})();
