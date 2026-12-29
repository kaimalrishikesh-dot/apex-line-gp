// Network first, so updates pushed to GitHub reach players straight away; cached copies keep the game playable offline.
// BUILD is filled in for every release, so the browser sees a new service worker each time and switches to it at once.
const BUILD='2026.12.29.1645',CACHE='apex-line-gp';
// the game's library and fonts never change under the same name: keep them on the device after the first visit
const KEEP=['lib/apex-cars-b0b6e4dccc.js','lib/apex-libs-r128.js?v=r128a','fonts/barlow-condensed-latin-500-normal.woff2','fonts/barlow-condensed-latin-700-normal.woff2','fonts/barlow-condensed-latin-800-italic.woff2','fonts/inter-latin-400-normal.woff2','fonts/inter-latin-600-normal.woff2'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(CACHE).then(c=>c.addAll(KEEP)).catch(()=>{}));});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const same=new URL(r.url).origin===self.location.origin;
  e.respondWith((async()=>{
    const c=await caches.open(CACHE);
    if(same&&/\/(lib|fonts)\//.test(new URL(r.url).pathname)){const hit=await c.match(r);if(hit)return hit;}
    // our own files are always checked with the server (no stale copies from the browser's cache)
    try{const res=await (same?fetch(r.url,{cache:'no-cache',credentials:'same-origin'}):fetch(r));if(res&&(res.ok||res.type==='opaque'))c.put(r,res.clone());return res;}
    catch(err){const m=await c.match(r,{ignoreSearch:true});if(m)return m;throw err;}
  })());
});
