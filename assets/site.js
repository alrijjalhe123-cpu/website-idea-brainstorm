/* Shared helpers for all Good Works sites: nav, footer, photos, toasts, storage. */
(function(){
const base=document.body.dataset.base||'';
const SITES=[
 {dir:'food-share',name:'Share the Table',c:'#d9452b',d:'Food sharing'},
 {dir:'volunteer',name:'Lend a Hand',c:'#0f6b6e',d:'Volunteering'},
 {dir:'blood-donor',name:'Blood Donor Match',c:'#b3122e',d:'Blood donation'},
 {dir:'medicine',name:'My Medicines',c:'#1d3fa8',d:'Medicine reminders'},
 {dir:'budget',name:'Student Budget',c:'#0f8a5f',d:'Money planning'},
 {dir:'study',name:'Study Planner',c:'#c98a00',d:'Exam revision'},
 {dir:'recycle',name:'Which Bin?',c:'#15803d',d:'Recycling guide'}];
const LOGO='<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const pad=n=>String(n).padStart(2,'0');
const I=window.I18N||{t:s=>s,ar:false,lang:'en'};
const G=window.G={SITES,esc,pad,t:I.t,loc:I.loc,ar:I.ar,
  $:id=>document.getElementById(id),
  load(k,d){try{const v=JSON.parse(localStorage.getItem(k));return v??d}catch{return d}},
  save(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}},
  ds(d){return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`},
  day(o=0){const d=new Date();d.setHours(0,0,0,0);d.setDate(d.getDate()+o);return d},
  parse(s){const[y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d)},
  toast(msg,undo){
    let box=document.getElementById('toasts');
    if(!box){box=document.createElement('div');box.id='toasts';box.setAttribute('aria-live','polite');document.body.append(box)}
    const t=document.createElement('div');t.className='toast';
    t.innerHTML=`<span>${esc(msg)}</span>${undo?'<button type="button">Undo</button>':''}`;
    if(undo)t.querySelector('button').onclick=()=>{undo();t.remove()};
    box.append(t);setTimeout(()=>t.remove(),undo?6000:3200);
  },
  countUp(el,to,fmt=v=>Math.round(v).toLocaleString(I.ar?'en':undefined)){
    if(!el)return;const from=+el.dataset.v||0;el.dataset.v=to;
    if(matchMedia('(prefers-reduced-motion: reduce)').matches||from===to){el.textContent=fmt(to);return}
    const t0=performance.now(),dur=700;
    const step=t=>{const p=Math.min(1,(t-t0)/dur),e=1-(1-p)**3;el.textContent=fmt(from+(to-from)*e);if(p<1)requestAnimationFrame(step)};
    requestAnimationFrame(step);
  },
  // highlight the card a link pointed at (?focus=ID), once it is on the page
  focus(prefix){const id=new URLSearchParams(location.search).get('focus'),el=id&&document.getElementById(prefix+id);
    if(!el||el.dataset.focused)return;el.dataset.focused=1;el.classList.add('flash');el.scrollIntoView({block:'center',behavior:'smooth'})},
  async copy(text,msg='Copied'){try{await navigator.clipboard.writeText(text);G.toast(msg)}catch{G.toast('Copy failed. Select the text and copy it yourself.')}}
};

/* ---- top nav ---- */
const cur=document.body.dataset.site;
const site=SITES.find(s=>s.dir===cur);
const nav=document.querySelector('header.topnav');
if(nav){
  const links=nav.dataset.links?JSON.parse(nav.dataset.links):[];
  nav.innerHTML=`<div class="wrap">
    <a class="brand" href="${base}index.html"><i>${LOGO}</i>Good Works${site?`<small>/ <span>${esc(site.name)}</span></small>`:''}</a>
    <nav aria-label="Page sections">${links.map(([h,t])=>`<a class="hide-s" href="${h}">${esc(t)}</a>`).join('')}
      <div class="menu"><button type="button" aria-expanded="false" aria-haspopup="true">Projects <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" stroke="currentColor" stroke-width="2" fill="none"/></svg></button>
      <ul><li><a href="${base}map/index.html" ${cur==='map'?'aria-current="page"':''} class="maplink"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#2f6fed" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>Help near you (map)</a></li>${SITES.map(s=>`<li><a href="${base}${s.dir}/index.html" ${s.dir===cur?'aria-current="page"':''}><span style="background:${s.c}"></span>${s.name}</a></li>`).join('')}</ul></div>
      <button type="button" class="install" hidden aria-label="Install app" title="Install app"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg><span>Install app</span></button>
      <button type="button" class="lang" data-noi18n lang="${I.ar?'en':'ar'}" aria-label="${I.ar?'Switch to English':'التبديل إلى العربية'}">${I.ar?'English':'العربية'}</button>
    </nav></div>`;
  nav.querySelector('.lang').onclick=()=>I.set(I.ar?'en':'ar');
  const m=nav.querySelector('.menu'),b=m.querySelector('button');
  b.onclick=e=>{e.stopPropagation();const o=m.classList.toggle('open');b.setAttribute('aria-expanded',o)};
  document.addEventListener('click',()=>{m.classList.remove('open');b.setAttribute('aria-expanded','false')});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){m.classList.remove('open');b.setAttribute('aria-expanded','false')}});
}

/* ---- installable app ---- */
// The service worker keeps a copy of the pages so the installed app opens without internet.
if('serviceWorker' in navigator&&(location.protocol==='https:'||new URLSearchParams(location.search).has('sw')))
  addEventListener('load',()=>navigator.serviceWorker.register(base+'sw.js').catch(()=>{}));
const standalone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
const ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
const ib=nav&&nav.querySelector('.install');
let ask=null;
if(ib&&!standalone()){
  // Android and desktop Chrome/Edge offer an install prompt; iPhone and iPad need the Share menu
  addEventListener('beforeinstallprompt',e=>{e.preventDefault();ask=e;ib.hidden=false});
  if(ios)ib.hidden=false;
  ib.onclick=async()=>{
    if(ask){ask.prompt();const r=await ask.userChoice;ask=null;if(r.outcome==='accepted')ib.hidden=true;return}
    let d=document.getElementById('dInstall');
    if(!d){d=document.createElement('dialog');d.id='dInstall';
      const T=G.t,share='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M8 7l4-4 4 4M6 11H5v10h14V11h-1"/></svg>';
      d.innerHTML=`<div class="dh"><h2 style="font-size:24px">${T('Install Good Works')}</h2></div><div class="db">
        <ol class="steps-ios"><li>${T('Tap the <b>Share</b> button {icon} in Safari.',{icon:share})}</li>
        <li>${T('Choose <b>Add to Home Screen</b>.')}</li><li>${T('Tap <b>Add</b>. Good Works opens like an app, even without internet.')}</li></ol>
        <div class="actions"><button type="button">${T('Done')}</button></div></div>`;
      d.querySelector('.actions button').onclick=()=>d.close();d.onclick=e=>{if(e.target===d)d.close()};document.body.append(d)}
    d.showModal();
  };
  addEventListener('appinstalled',()=>{ib.hidden=true;G.toast(G.t('Good Works is installed. Open it from your home screen.'))});
}
addEventListener('offline',()=>G.toast(G.t('You are offline. Your tools still work; shared boards update when you are back.')));
addEventListener('online',()=>G.toast(G.t('Back online')));

/* ---- footer ---- */
const foot=document.querySelector('footer.foot');
if(foot){
  foot.innerHTML=`<div class="wrap">
    <div><a class="brand" href="${base}index.html"><i style="background:${site?site.c:'#2f6fed'}">${LOGO}</i>Good Works</a><p>${esc(foot.dataset.about||'Small, free tools that help neighbours, students and families every day.')}</p></div>
    <div><h4>Community</h4><ul>${SITES.slice(0,3).map(s=>`<li><a href="${base}${s.dir}/index.html">${s.name}</a></li>`).join('')}</ul></div>
    <div><h4>Everyday life</h4><ul>${SITES.slice(3).map(s=>`<li><a href="${base}${s.dir}/index.html">${s.name}</a></li>`).join('')}</ul></div>
    <div class="legal" id="credits"><span>${esc(foot.dataset.legal||'')}</span> <span>${(()=>{const on=window.GOOD_DB&&GOOD_DB.url,site=document.body.dataset.site;
      if(!site)return on?'Food, volunteering and blood donor boards are shared with everyone. The other tools save only in your own browser.':'Everything you enter is saved only in your own browser.';
      return on&&['food-share','volunteer','blood-donor','map'].includes(site)?'Posts on this board are shared with everyone who visits.':'Everything you enter is saved only in your own browser.'})()}</span></div></div>`;
}

/* ---- pictures: photo if credited in credits.js, else the drawing ---- */
const C=window.PHOTO_CREDITS||{};
G.pic=k=>`${base}assets/img/${k}.${C[k]?'jpg':'svg'}`;
const used=[];
document.querySelectorAll('img[data-photo]').forEach(img=>{
  const k=img.dataset.photo;
  // A real photo (listed in credits.js) wins; otherwise use the drawing.
  const svg=`${base}assets/img/${k}.svg`;
  img.addEventListener('error',()=>{if(img.src.endsWith('.jpg'))img.src=svg;else img.remove()});
  img.src=C[k]?`${base}assets/img/${k}.jpg`:svg;
  const c=C[k];
  if(c){used.push(c);if(img.parentElement.querySelector('.credit'))return;
    const a=document.createElement('a');a.className='credit';a.href=c.url;a.target='_blank';a.rel='noopener';a.textContent=G.t('Photo: {a}, {l}',{a:G.t(c.author),l:G.t(c.license)});img.after(a)}
});
const cr=document.getElementById('credits');
if(cr&&used.length){const p=document.createElement('div');p.style.marginTop='6px';
  p.innerHTML=esc(G.t('Photo credits:'))+' '+used.map(c=>G.t('{title} by {author} ({license})',{title:`<a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(G.t(c.title))}</a>`,author:esc(G.t(c.author)),license:esc(G.t(c.license))})).join(' · ');cr.append(p)}
})();
