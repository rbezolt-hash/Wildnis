const V='wildnis-73f1f5ed1f';const FILES=["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "wildnis1/", "wildnis1/index.html", "wildnis1/manifest.webmanifest", "wildnis1/icon-192.png", "wildnis1/icon-512.png", "wildnis2/", "wildnis2/index.html", "wildnis2/manifest.webmanifest", "wildnis2/icon-192.png", "wildnis2/icon-512.png"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('message',e=>{if(e.data==='skip')self.skipWaiting()});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>hit||fetch(r).catch(()=>r.mode==='navigate'?caches.match(new URL(r.url).pathname.endsWith('/')?r.url:'./',{ignoreSearch:true}).then(x=>x||caches.match('./')):Response.error())))});
