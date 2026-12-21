// Makes the link previews and the installable-app files.
//   node tools/link_previews.js
// It draws a 1200x630 share picture for each page into assets/share/ (the card people see when a page
// is shared in WhatsApp, X, Facebook...), draws the app icons and install screenshots, writes
// manifest.webmanifest, and writes the <meta> tags between <!-- share:start --> and <!-- share:end --> in each page.
// Serve the site on port 8765 first (python3 -m http.server 8765) so it can take the screenshots.
// Needs Playwright (npm i playwright) and an internet connection for the web fonts.
// If the site moves to its own domain, change BASE and run it again.
const {chromium}=require('playwright');
const fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const BASE='https://alrijjalhe123-cpu.github.io/website-idea-brainstorm/';

const PAGES=[
 {dir:'',title:'Good Works',kick:'Free tools for real problems',c:'#2f6fed',photo:'home',sub:'Share food, give blood, volunteer, budget, study and recycle. All in one place.',
  desc:'Seven free tools that help neighbours help each other: share food, give blood, volunteer, take medicines on time, budget, study and recycle.',
  ar:'أدوات مجانية تساعد الجيران على مساعدة بعضهم'},
 {dir:'food-share',title:'Share the Table',kick:'Food sharing',c:'#d9452b',photo:'food-share',
  desc:'Post extra food so a neighbour can claim it before it goes to waste. Free, no sign-up.',
  ar:'لديك طعام زائد؟ شاركه قبل أن يُهدر'},
 {dir:'volunteer',title:'Lend a Hand',kick:'Volunteering',c:'#0f6b6e',photo:'volunteer',
  desc:'Find local groups that need help this week and sign up for a slot in seconds.',
  ar:'امنح بضع ساعات، وغيّر أسبوع أحدهم'},
 {dir:'blood-donor',title:'Blood Donor Match',kick:'Blood donation',c:'#b3122e',photo:'blood-donor',sub:'Find compatible donors in your city, or register so patients can find you.',
  desc:'Find compatible blood donors in your city, or register so patients can find you. Phone numbers are never shown.',
  ar:'تبرّع واحد قد يُنقذ حتى ثلاثة أرواح'},
 {dir:'medicine',title:'My Medicines',kick:'Medicine reminders',c:'#1d3fa8',photo:'medicine',
  desc:'A simple daily checklist for your medicines, with a next-dose countdown and refill alerts.',
  ar:'لن تتساءل بعد اليوم: هل أخذت الدواء؟'},
 {dir:'budget',title:'Student Budget',kick:'Money planning',c:'#0f8a5f',photo:'budget',
  desc:'See where your money goes, what is safe to spend today, and save toward a goal.',
  ar:'اعرف أين يذهب كل قرش'},
 {dir:'study',title:'Study Planner',kick:'Exam revision',c:'#c98a00',photo:'study',
  desc:'Turn exam dates into a calm, day-by-day revision plan with a built-in focus timer.',
  ar:'خطة هادئة لكل امتحان'},
 {dir:'map',title:'Help Near You',kick:'Map',c:'#2f6fed',photo:'how',
  desc:'One map of ways to help nearby: food neighbours are giving away, volunteer jobs and urgent blood requests.',
  ar:'كل طرق المساعدة القريبة منك على خريطة واحدة'},
 {dir:'recycle',title:'Which Bin?',kick:'Recycling guide',c:'#15803d',photo:'recycle',
  desc:'Search any household item to see which bin it goes in, then test yourself with a quick quiz.',
  ar:'في أي حاوية يوضع؟ ابحث واعرف'}];

const HEART='<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>';
const logo=(c,size)=>`<svg width="${size}" height="${size}" viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="${c}"/><g transform="translate(3.6 3.4) scale(.7)" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">${HEART}</g></svg>`;
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const FONTS='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&family=IBM+Plex+Sans+Arabic:wght@500;600&display=block">';

const card=p=>{
 const img='data:image/jpeg;base64,'+fs.readFileSync(path.join(ROOT,'assets/img',p.photo+'.jpg')).toString('base64');
 return `<!DOCTYPE html><html><head><meta charset="utf-8">${FONTS}<style>
 *{box-sizing:border-box;margin:0}
 body{width:1200px;height:630px;overflow:hidden;font-family:'Plus Jakarta Sans',sans-serif;color:#fff;background:#111}
 .bg{position:absolute;inset:0;background:url(${img}) center/cover}
 .shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(8,10,14,.92) 0%,rgba(8,10,14,.78) 45%,rgba(8,10,14,.15) 100%)}
 .bar{position:absolute;left:0;right:0;bottom:0;height:12px;background:${p.c}}
 .in{position:absolute;inset:64px 72px 76px;display:flex;flex-direction:column}
 .brand{display:flex;align-items:center;gap:14px;font-size:28px;font-weight:800;letter-spacing:-.01em}
 .kick{margin-top:auto;display:inline-flex;align-self:flex-start;align-items:center;gap:10px;font-size:22px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#fff;opacity:.92}
 .kick i{width:12px;height:12px;border-radius:50%;background:${p.c};box-shadow:0 0 0 4px rgba(255,255,255,.18)}
 h1{margin-top:18px;font-size:${p.title.length>14?84:96}px;line-height:1.02;font-weight:800;letter-spacing:-.03em;max-width:820px}
 .d{margin-top:22px;font-size:29px;line-height:1.38;font-weight:500;color:#e8ebf0;max-width:700px}
 .ar{margin-top:16px;font-family:'IBM Plex Sans Arabic',sans-serif;font-size:30px;font-weight:600;color:#fff;opacity:.95;direction:rtl;align-self:flex-start}
 .foot{margin-top:30px;display:flex;gap:12px;font-size:20px;font-weight:700}
 .foot span{padding:9px 16px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22)}
 </style></head><body><div class="bg"></div><div class="shade"></div><div class="bar"></div>
 <div class="in"><div class="brand">${logo(p.c,48)}Good Works</div>
 <div class="kick"><i></i>${esc(p.kick)}</div><h1>${esc(p.title)}</h1>
 <p class="d">${esc(p.sub||short(p.desc))}</p><p class="ar">${esc(p.ar)}</p>
 <div class="foot"><span>Free</span><span>No sign-up</span><span>English · العربية</span></div></div></body></html>`};
// the picture has room for about two lines
const short=s=>s.length<=96?s:s.slice(0,s.lastIndexOf(' ',93)).replace(/[,:]$/,'')+'…';

const meta=p=>{
 const url=BASE+(p.dir?p.dir+'/':''),img=BASE+'assets/share/'+(p.dir||'home')+'.jpg',up=p.dir?'../':'';
 const title=p.dir?`${p.title} · Good Works`:'Good Works: free tools for real problems';
 return `<!-- share:start (made by tools/link_previews.js) -->
<meta name="description" content="${esc(p.desc)}">
<meta name="theme-color" content="${p.c}">
<link rel="canonical" href="${url}">
<link rel="icon" href="${up}assets/icon.svg" type="image/svg+xml">
<link rel="icon" href="${up}assets/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="${up}assets/icon-180.png">
<link rel="manifest" href="${up}manifest.webmanifest">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Good Works">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Good Works">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(p.desc)}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${esc(p.title)}: ${esc(p.kick.toLowerCase())}">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="ar_AR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${esc(title)}">
<meta name="twitter:description" content="${esc(p.desc)}">
<meta name="twitter:image" content="${img}">
<!-- share:end -->`};

(async()=>{
 const b=await chromium.launch();
 const pg=await b.newPage({viewport:{width:1200,height:630}});
 fs.mkdirSync(path.join(ROOT,'assets/share'),{recursive:true});
 for(const p of PAGES){
  await pg.setContent(card(p),{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
  const out=path.join(ROOT,'assets/share',(p.dir||'home')+'.jpg');
  await pg.screenshot({path:out,type:'jpeg',quality:84});
  const file=path.join(ROOT,p.dir,'index.html');let h=fs.readFileSync(file,'utf8');
  h=h.replace(/\n?<!-- share:start[\s\S]*?<!-- share:end -->/,'');
  h=h.replace(/(<title>[^<]*<\/title>)/,'$1\n'+meta(p));
  fs.writeFileSync(file,h);
  console.log(out.replace(ROOT+'/',''),Math.round(fs.statSync(out).size/1024)+' KB');
 }
 // icons: the browser tab, the home screen, and the shortcuts menu (long-press the app icon)
 const svgIcon=(c,s,pad)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24"><rect width="24" height="24" fill="${c}"/><g transform="translate(${12-12*pad} ${12-12*pad-.2}) scale(${pad})" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">${HEART}</g></svg>`;
 const shoot=async(html,s,file,transparent)=>{const ip=await b.newPage({viewport:{width:s,height:s}});
  await ip.setContent(`<body style="margin:0">${html}</body>`);await ip.screenshot({path:path.join(ROOT,file),omitBackground:!!transparent});await ip.close()};
 fs.writeFileSync(path.join(ROOT,'assets/icon.svg'),logo('#2f6fed',64).replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '));
 await shoot(logo('#2f6fed',32),32,'assets/icon-32.png',true);
 await shoot(svgIcon('#2f6fed',180,.65),180,'assets/icon-180.png');
 await shoot(svgIcon('#2f6fed',192,.65),192,'assets/icon-192.png');
 await shoot(svgIcon('#2f6fed',512,.65),512,'assets/icon-512.png');
 await shoot(svgIcon('#2f6fed',512,.5),512,'assets/icon-maskable-512.png'); // Android crops this to a circle
 for(const p of PAGES.slice(1))await shoot(svgIcon(p.c,96,.6),96,`assets/icon-${p.dir}.png`);
 // notification badge (Android shows it small in the status bar, as a white outline)
 await shoot(`<svg width="96" height="96" viewBox="0 0 24 24"><g transform="translate(1.2 .8) scale(.9)" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">${HEART}</g></svg>`,96,'assets/badge.png',true);
 // screenshots for the install window (Android and desktop Chrome show them)
 const shots=[];
 for(const [w,h,dpr,form,pages] of [[390,844,2,'narrow',['','blood-donor/','medicine/']],[1280,800,1,'wide',['']]]){
  const ctx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:dpr});
  await ctx.route('**/assets/config.js',r=>r.fulfill({contentType:'text/javascript',body:'window.GOOD_DB={url:"",key:""}'}));
  for(const pg of pages){const sp=await ctx.newPage();await sp.goto('http://localhost:8765/'+pg+'?lang=en');await sp.waitForTimeout(1500);
   const f=`assets/share/app-${form}-${(pg||'home').replace('/','')}.jpg`;await sp.screenshot({path:path.join(ROOT,f),type:'jpeg',quality:80});
   shots.push({src:f,sizes:`${w*dpr}x${h*dpr}`,type:'image/jpeg',form_factor:form,label:PAGES.find(x=>x.dir+'/'===pg||(!pg&&!x.dir)).title});await sp.close()}
  await ctx.close()}
 const manifest={
  id:'./',name:'Good Works',short_name:'Good Works',
  description:'Free tools that help neighbours help each other: share food, give blood, volunteer, take medicines on time, budget, study and recycle.',
  lang:'en',dir:'auto',start_url:'./',scope:'./',display:'standalone',orientation:'any',
  background_color:'#ffffff',theme_color:'#2f6fed',categories:['lifestyle','health','education','social'],
  icons:[{src:'assets/icon-192.png',sizes:'192x192',type:'image/png'},{src:'assets/icon-512.png',sizes:'512x512',type:'image/png'},
   {src:'assets/icon-maskable-512.png',sizes:'512x512',type:'image/png',purpose:'maskable'},{src:'assets/icon.svg',sizes:'any',type:'image/svg+xml'}],
  shortcuts:PAGES.slice(1).map(p=>({name:p.title,short_name:p.title,description:p.desc,url:p.dir+'/',icons:[{src:`assets/icon-${p.dir}.png`,sizes:'96x96',type:'image/png'}]})),
  screenshots:shots};
 fs.writeFileSync(path.join(ROOT,'manifest.webmanifest'),JSON.stringify(manifest,null,1)+'\n');
 await b.close();
})();
