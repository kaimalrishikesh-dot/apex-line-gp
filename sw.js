// Network first, so updates pushed to GitHub reach players straight away; cached copies keep the game playable offline.
// BUILD is filled in for every release, so the browser sees a new service worker each time and switches to it at once.
const BUILD='2026.12.10.0926',CACHE='apex-line-gp';
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const same=new URL(r.url).origin===self.location.origin;
  e.respondWith((async()=>{
    const c=await caches.open(CACHE);
    // our own files are always checked with the server (no stale copies from the browser's cache)
    try{const res=await (same?fetch(r.url,{cache:'no-cache',credentials:'same-origin'}):fetch(r));if(res&&(res.ok||res.type==='opaque'))c.put(r,res.clone());return res;}
    catch(err){const m=await c.match(r,{ignoreSearch:true});if(m)return m;throw err;}
  })());
});
