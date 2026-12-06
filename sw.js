const V='oshpaz-v7',IMG='oshpaz-img-v1',B=self.registration.scope,SHELL=[B,B+'index.html',B+'manifest.webmanifest',B+'splash.jpg',B+'icons/icon-192.png',B+'icons/icon-512.png'],CFG=new URL('config.js',B).href;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!==IMG).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
 if(u.hostname==='images.unsplash.com'){/* photos: cache-first, fetched with CORS so cached copies are small and readable */
  e.respondWith(caches.open(IMG).then(c=>c.match(u.href).then(m=>m||fetch(u.href,{mode:'cors'}).then(x=>{if(x.ok)c.put(u.href,x.clone());return x}))));return}
 if(u.origin!==location.origin||u.href.split('?')[0]===CFG||/pay-sandbox/.test(u.pathname))return;
 if(r.mode==='navigate'){const home=u.pathname===new URL(B).pathname||u.pathname.endsWith('/index.html');e.respondWith(fetch(r).then(x=>{if(home&&x.ok){const c=x.clone();caches.open(V).then(h=>h.put(B+'index.html',c))}return x}).catch(()=>caches.match(B+'index.html')));return}
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(x=>{const c=x.clone();caches.open(V).then(h=>h.put(r,c));return x})))});
