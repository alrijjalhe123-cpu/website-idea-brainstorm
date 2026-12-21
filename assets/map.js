/* Good Works map helpers, shared by the map page and the "add a location" pickers.
   Uses Leaflet (assets/vendor/leaflet), map pictures from CARTO (OpenStreetMap data),
   and place search from OpenStreetMap Nominatim. Leaflet is loaded only when a map is shown. */
(function(){
const base=document.body.dataset.base||'';
const T=(s,v)=>(window.G?G.t(s,v):s);
const KINDS={
  food:{c:'#d9452b',page:'food-share',label:'Food to share',
    svg:'<path d="M4 11h16M5 11a7 7 0 0 0 14 0M9 7c0-1.5 1-1.5 1-3M14 7c0-1.5 1-1.5 1-3"/>'},
  volunteer:{c:'#0f6b6e',page:'volunteer',label:'Volunteering',
    svg:'<path d="M11 14h2a2 2 0 0 0 0-4h-3c-.6 0-1.1.2-1.4.6L3 16M7 20l1.6-1.4c.3-.4.8-.6 1.4-.6h4c1.1 0 2.1-.4 2.8-1.2l4.6-4.4a2 2 0 0 0-2.8-2.9L14.4 13M2 15l6 6"/>'},
  blood:{c:'#b3122e',page:'blood-donor',label:'Urgent blood requests',
    svg:'<path d="M12 3s6 6.4 6 11a6 6 0 0 1-12 0c0-4.6 6-11 6-11z"/>'}};

let leaflet;
function load(){
  if(window.L)return Promise.resolve(window.L);
  if(leaflet)return leaflet;
  leaflet=new Promise((ok,no)=>{
    const c=document.createElement('link');c.rel='stylesheet';c.href=base+'assets/vendor/leaflet/leaflet.css';document.head.append(c);
    const s=document.createElement('script');s.src=base+'assets/vendor/leaflet/leaflet.js';s.onload=()=>ok(window.L);s.onerror=()=>{leaflet=null;no(new Error('map'))};
    document.head.append(s)});
  return leaflet;
}

const svg=(k,size=18)=>`<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${KINDS[k].svg}</svg>`;
function pin(L,k){
  return L.divIcon({className:'gw-pin',html:`<span style="--c:${KINDS[k].c}">${svg(k)}</span>`,iconSize:[36,46],iconAnchor:[18,44],popupAnchor:[0,-40]});
}
const meIcon=L=>L.divIcon({className:'gw-me',html:'<span></span>',iconSize:[22,22],iconAnchor:[11,11]});

// where to start when nothing is known: the last place this visitor looked at, else a wide view
const LAST='gw.mapview';
const lastView=()=>{try{return JSON.parse(localStorage.getItem(LAST))}catch{return null}};
const keepView=m=>{const c=m.getCenter();try{localStorage.setItem(LAST,JSON.stringify({lat:+c.lat.toFixed(4),lng:+c.lng.toFixed(4),z:m.getZoom()}))}catch{}};

function make(L,el,o={}){
  el.setAttribute('dir','ltr'); // map controls stay in place; text inside popups sets its own direction
  const v=lastView();
  const m=L.map(el,{scrollWheelZoom:o.wheel??false,zoomControl:true,attributionControl:true,worldCopyJump:true})
    .setView(v?[v.lat,v.lng]:[25,30],v?v.z:3);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,
    attribution:'&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors'}).addTo(m);
  m.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
  m.on('moveend',()=>keepView(m));
  return m;
}

async function search(q){
  const r=await fetch(`https://nominatim.openstreetmap.org/search?format=jsonv2&limit=5&accept-language=${window.G&&G.ar?'ar,en':'en'}&q=${encodeURIComponent(q)}`);
  if(!r.ok)throw new Error('search');
  return (await r.json()).map(x=>({name:x.display_name,lat:+x.lat,lng:+x.lon}));
}
function locate(){
  return new Promise((ok,no)=>navigator.geolocation
    ?navigator.geolocation.getCurrentPosition(p=>ok({lat:p.coords.latitude,lng:p.coords.longitude}),no,{timeout:12000,maximumAge:300000})
    :no(new Error('none')));
}
// distance in km
function km(a,b){
  const r=Math.PI/180,dLat=(b.lat-a.lat)*r,dLng=(b.lng-a.lng)*r;
  const h=Math.sin(dLat/2)**2+Math.cos(a.lat*r)*Math.cos(b.lat*r)*Math.sin(dLng/2)**2;
  return 12742*Math.asin(Math.sqrt(h));
}
const fmtKm=d=>d<1?T('{n} m away',{n:Math.max(50,Math.round(d*10)*100)}):T('{n} km away',{n:d<10?d.toFixed(1):Math.round(d)});

/* A place search box: calls pick({lat,lng,name}) when a result is chosen. */
function searchBox(host,pick){
  host.innerHTML=`<div class="gw-search"><input type="search" placeholder="${T('Search a street, area or city')}" aria-label="${T('Search a place')}" data-nohot><button type="button" class="sec">${T('Search')}</button><ul hidden></ul></div>`;
  const [inp,btn,ul]=[host.querySelector('input'),host.querySelector('button'),host.querySelector('ul')];
  const go=async()=>{const q=inp.value.trim();if(q.length<2)return;btn.disabled=true;
    try{const res=await search(q);
      ul.innerHTML=res.length?res.map((x,i)=>`<li><button type="button" data-i="${i}" dir="auto">${G.esc(x.name)}</button></li>`).join(''):`<li class="none">${T('No places found. Try another name.')}</li>`;
      ul.hidden=false;ul.onclick=e=>{const b=e.target.closest('button');if(!b)return;ul.hidden=true;pick(res[+b.dataset.i])};
    }catch{G.toast(T("Search isn't working right now. Move the map yourself instead."))}
    btn.disabled=false};
  btn.onclick=go;inp.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();go()}});
}

/* "Add a location" for a posting form. approx: show (and say) only an area of about 1 km. */
function picker(host,{kind,approx}={}){
  let L,m,mark,area,val=null;
  host.innerHTML=`<div class="gw-loc">
    <button type="button" class="sec gw-loc-add"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg><span>${T('Add a location (optional)')}</span></button>
    <div class="gw-loc-box" hidden>
      <div class="gw-loc-tools"><div class="gw-loc-s"></div><button type="button" class="sec gw-loc-me">${T('Use my location')}</button></div>
      <div class="gw-loc-map"></div>
      <p class="note gw-loc-note">${approx?T('Tap the map to set the spot. Others only see the area (about 1 km), never your exact address.'):T('Tap the map to set the spot. People will see this place on the map.')}</p>
      <button type="button" class="ghost gw-loc-clear" hidden>${T('Remove location')}</button>
    </div></div>`;
  const q=s=>host.querySelector(s);
  const set=(p,zoom)=>{val=p?{lat:+p.lat,lng:+p.lng}:null;
    if(mark){mark.remove();mark=null}if(area){area.remove();area=null}
    if(val){
      if(approx)area=L.circle(val,{radius:600,color:KINDS[kind].c,weight:2,fillOpacity:.15}).addTo(m);
      mark=L.marker(val,{icon:pin(L,kind),draggable:true}).addTo(m).on('dragend',e=>set(e.target.getLatLng()));
      if(zoom)m.setView(val,approx?14:16);
    }
    q('.gw-loc-clear').hidden=!val;
  };
  q('.gw-loc-add').onclick=async()=>{
    q('.gw-loc-add').hidden=true;q('.gw-loc-box').hidden=false;
    try{L=await load()}catch{q('.gw-loc-note').textContent=T("The map couldn't load. Check your connection.");return}
    if(!m){m=make(L,q('.gw-loc-map'),{wheel:true});m.on('click',e=>set(e.latlng));
      searchBox(q('.gw-loc-s'),p=>set(p,true))}
    setTimeout(()=>m.invalidateSize(),50);
  };
  q('.gw-loc-me').onclick=async()=>{try{set(await locate(),true)}catch{G.toast(T("We couldn't get your location. Search for the place or tap the map instead."))}};
  q('.gw-loc-clear').onclick=()=>set(null);
  const form=host.closest('form');
  if(form)form.addEventListener('reset',()=>{if(m)set(null);q('.gw-loc-box').hidden=true;q('.gw-loc-add').hidden=false});
  return {get:()=>val};
}

window.GMAP={KINDS,load,make,pin,meIcon,svg,search,searchBox,locate,km,fmtKm,picker,base};
})();
