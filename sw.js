const V='elvora-v24',IMG='oshpaz-img-v1',B=self.registration.scope,SHELL=[B,B+'index.html',B+'manifest.webmanifest',B+'icons/icon-192.png',B+'icons/icon-512.png'],CFG=new URL('config.js',B).href;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!==IMG).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
 if(u.hostname==='images.unsplash.com'){/* photos: cache-first, fetched with CORS so cached copies are small and readable */
  e.respondWith(caches.open(IMG).then(c=>c.match(u.href).then(m=>m||fetch(u.href,{mode:'cors'}).then(x=>{if(x.ok)c.put(u.href,x.clone());return x}))));return}
 if(u.origin!==location.origin||u.href.split('?')[0]===CFG||/pay-sandbox/.test(u.pathname))return;
 if(r.mode==='navigate'){const home=u.pathname===new URL(B).pathname||u.pathname.endsWith('/index.html'),old=()=>caches.match(B+'index.html');
  const net=fetch(r).then(x=>{if(home&&x.ok){const c=x.clone();return caches.open(V).then(h=>h.put(B+'index.html',c)).then(()=>x)}return x});
  if(home)e.waitUntil(net.catch(()=>{}));
  /* slow network: after 1.2 s the saved copy opens, the fresh one is stored for the next time */
  e.respondWith(home?Promise.race([net.catch(()=>old()),new Promise(k=>setTimeout(k,1200)).then(old).then(m=>m||net)]):net.catch(old));return}
 /* a missing file must never be remembered: only real answers are kept, and a web page is not a picture */
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(x=>{if(x.ok&&!/text\/html/.test(x.headers.get('content-type')||'')){const c=x.clone();caches.open(V).then(h=>h.put(r,c))}return x})))});
/* push: a short message that opens the right order; skipped while the app is already open in front of the person */
self.addEventListener('push',e=>{let d={};try{d=e.data?e.data.json():{}}catch(x){}
 e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(l=>{
  if(l.some(c=>c.visibilityState==='visible'))return;
  return self.registration.showNotification(String(d.title||'ELVORA').slice(0,80),{body:String(d.body||'').slice(0,160),icon:B+'icons/icon-192.png',tag:String(d.tag||'oshpaz'),renotify:true,data:{url:String(d.url||'./')}})}))});
self.addEventListener('notificationclick',e=>{e.notification.close();let u;try{u=new URL((e.notification.data&&e.notification.data.url)||'./',B);if(u.origin!==new URL(B).origin)u=new URL(B)}catch(x){u=new URL(B)}
 const o=u.searchParams.get('o');
 e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(l=>{const c=l.find(x=>x.url.startsWith(B))||l[0];if(c){if(o)c.postMessage({go:o});return c.focus()}return self.clients.openWindow(u.href)}))});
