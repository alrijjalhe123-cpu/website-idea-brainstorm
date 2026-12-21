/* Good Works service worker: lets the installed app open without internet.
   - Pages, scripts and styles: try the network first (so updates show at once), fall back to the saved copy.
   - Photos and fonts: use the saved copy, and refresh it in the background.
   - The shared database (Supabase) is never cached: posts always come live.
   Change VERSION when you rename or remove files, so old copies are cleared. */
const VERSION='gw-2026-12-21';
const SITES=['food-share','volunteer','blood-donor','medicine','budget','study','recycle'];
const CORE=['./','index.html','manifest.webmanifest',
  ...SITES.flatMap(s=>[s+'/',s+'/index.html']),
  'assets/site.css','assets/site.js','assets/db.js','assets/config.js','assets/credits.js','assets/hot.js',
  'assets/i18n.js','assets/i18n/ar.js','assets/icon.svg','assets/icon-192.png',
  // the drawings are small, so a page still has pictures offline before its photos were ever loaded
  ...['home','about','how',...SITES,...SITES.filter(s=>s!=='budget'&&s!=='study').map(s=>s+'-2')].map(k=>`assets/img/${k}.svg`)];

self.addEventListener('install',e=>{
  e.waitUntil(caches.open(VERSION).then(c=>Promise.all(CORE.map(u=>c.add(new Request(u,{cache:'reload'})).catch(()=>{})))).then(()=>self.skipWaiting()));
});
self.addEventListener('activate',e=>{
  e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
});

const FONTS=/^https:\/\/fonts\.(googleapis|gstatic)\.com\//;
const fromCache=req=>caches.match(req,{ignoreSearch:true});
const keep=(req,res)=>{if(res&&(res.ok||res.type==='opaque')){const copy=res.clone();caches.open(VERSION).then(c=>c.put(req,copy))}return res};

async function networkFirst(req){
  try{
    const res=await Promise.race([fetch(req),new Promise((_,no)=>setTimeout(()=>no(new Error('slow')),6000))]);
    return keep(req,res);
  }catch(err){
    const hit=await fromCache(req);
    if(hit)return hit;
    if(req.mode==='navigate')return (await fromCache('index.html'))||Response.error();
    throw err;
  }
}
async function savedFirst(req){
  const hit=await fromCache(req);
  const fresh=fetch(req).then(res=>keep(req,res)).catch(()=>null);
  return hit||(await fresh)||Response.error();
}

self.addEventListener('fetch',e=>{
  const req=e.request;
  if(req.method!=='GET')return;
  const url=new URL(req.url);
  if(url.origin===location.origin){
    e.respondWith(/\.(jpe?g|png|svg|webp)$/.test(url.pathname)?savedFirst(req):networkFirst(req));
  }else if(FONTS.test(req.url)){
    e.respondWith(savedFirst(req));
  }
  // everything else (the shared database, photo links) goes straight to the network
});
