# Baut Revier: revier-dev/src/index.html -> revier/index.html (+ Manifest, Service-Worker-Liste/Version).
# Aufruf aus dem Repo-Root:  python3 revier-dev/build.py
import hashlib,os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(R+'/revier-dev/src/index.html',encoding='utf8').read()
head_add='<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="icon-192.png">\n<link rel="icon" href="icon-192.png">\n'
T='<title>Revier – Kartenspiel der Wildnis</title>\n'
assert T in src,'Titelzeile nicht gefunden'
s=src.replace(T,T+head_add,1)
sw=r"""<script>
(()=>{if(!('serviceWorker' in navigator)||location.protocol!=='https:')return;const B='../';
let reload=false;function doReload(){if(reload)return;if(document.body.classList.contains('ingame')){window.__swPending=true;return}reload=true;location.reload()}navigator.serviceWorker.addEventListener('controllerchange',doReload);
let reg=null;
function tryApply(){const w=reg&&reg.waiting;if(w)w.postMessage('skip')}
window.__swApply=()=>{if(window.__swPending){window.__swPending=false;doReload()}};
window.addEventListener('load',async()=>{try{
 for(const r of await navigator.serviceWorker.getRegistrations())if(/\/wildnis[12]\/$/.test(r.scope))await r.unregister();
 reg=await navigator.serviceWorker.register(B+'sw.js',{scope:B});tryApply();
 reg.addEventListener('updatefound',()=>{const w=reg.installing;w&&w.addEventListener('statechange',()=>{if(w.state==='installed')tryApply()})});
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')reg.update().then(tryApply).catch(()=>{})});
 setInterval(()=>reg.update().catch(()=>{}),10*60*1000)}catch(e){}})})();
</script>"""
s=s.replace('</body>',sw+'\n</body>',1)
open(R+'/revier/index.html','w',encoding='utf8').write(s)
man='''{
 "name": "Revier",
 "short_name": "Revier",
 "start_url": "./",
 "scope": "./",
 "display": "fullscreen",
 "orientation": "any",
 "background_color": "#0d1a13",
 "theme_color": "#0d1a13",
 "lang": "de",
 "icons": [
  {
   "src": "icon-192.png",
   "sizes": "192x192",
   "type": "image/png"
  },
  {
   "src": "icon-512.png",
   "sizes": "512x512",
   "type": "image/png",
   "purpose": "any maskable"
  }
 ]
}'''
open(R+'/revier/manifest.webmanifest','w').write(man)
swj=open(R+'/sw.js').read()
m=re.search(r'const FILES=(\[.*?\]);',swj);files=eval(m.group(1))
files=[f for f in files if not (f.startswith('revier/img/') and not os.path.exists(R+'/'+f))]
for f in ["revier/","revier/index.html","revier/manifest.webmanifest","revier/icon-192.png","revier/icon-512.png"]+["revier/img/"+x for x in sorted(os.listdir(R+"/revier/img"))]:
    if f not in files: files.append(f)
h=hashlib.sha256()
for f in files:
    p=R+'/'+(f+'index.html' if f.endswith('/') else f) if f!='./' else R+'/index.html'
    h.update(open(p,'rb').read())
V='wildnis-'+h.hexdigest()[:10]
swj=re.sub(r"const V='[^']*';","const V='%s';"%V,swj,count=1)
swj=swj.replace(m.group(1),'['+', '.join('"%s"'%f for f in files)+']',1)
open(R+'/sw.js','w').write(swj)
print('Build ok – Version',V)
