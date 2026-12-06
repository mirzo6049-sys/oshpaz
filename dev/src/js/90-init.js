async function init(){attachPh();new MutationObserver(ms=>ms.forEach(r=>r.addedNodes.forEach(trNode))).observe(document.body,{childList:true,subtree:true});document.documentElement.lang=LANG;addEventListener('online',offUI);addEventListener('offline',offUI);offUI();
 if(ses&&D.accounts[ses])ready=true;render();
 try{Promise.resolve(claude.use('user')).then(u=>u?u.isOwner():false).then(v=>{if(v)isAdmin=true}).catch(()=>{}).then(()=>{adminChecked=true;if(ready)render()})}catch(x){adminChecked=true}
 setTimeout(()=>{if(!adminChecked){adminChecked=true;if(ready)render()}},3500);addEventListener('hashchange',()=>{ADM=location.hash==='#admin';$('#ov').innerHTML='';render();scrollTo(0,0)});
 try{DB=await claude.use('db')}catch(x){DB=null}
 if(!DB){ready=true;render();return}
 const go=()=>{if(!ready){ready=true;render()}},t=setTimeout(go,3000);
 const sub=c=>DB.collection(c).onSnapshot(s=>{const m={},old=D[c];s.docs.forEach(d=>m[d.id]=d.data());D[c]=m;persist();attachPh();if(NT[c])notify(c,old,m);NT[c]=1;if(c==='msgs'&&$('#msgs'))chat(CH.oid);if(c==='accounts'&&!ready){clearTimeout(t);go()}else later()},()=>{if(c==='accounts')go()});
 ['accounts','chefs','orders','msgs'].forEach(sub);setTimeout(()=>sub('dph'),400)}
init();