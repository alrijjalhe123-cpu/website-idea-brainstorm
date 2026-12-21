/* Language switch (English / Arabic) for all Good Works pages.
   Load it in <head>, right after assets/i18n/ar.js, so the page is translated while it loads.

   How it works: assets/i18n/ar.js maps each English phrase to Arabic (window.AR) and has a few
   patterns for text with numbers in it (window.AR_PATTERNS). This script swaps every matching
   text on the page, including text that appears later (new posts, toasts, dialogs).
   To translate a new phrase, add it to ar.js. Text that has no translation stays in English.

   The language is chosen by: ?lang=ar or ?lang=en in the address, then the visitor's last choice,
   then their browser language. */
(function(){
const KEY='gw.lang';
const q=new URLSearchParams(location.search).get('lang');
let saved=null;try{saved=localStorage.getItem(KEY)}catch{}
const lang=(q==='ar'||q==='en')?q:(saved==='ar'||saved==='en')?saved:
  ((navigator.languages||[navigator.language||'']).some(l=>/^ar\b/i.test(l))?'ar':'en');
if(q)try{localStorage.setItem(KEY,lang)}catch{}
const ar=lang==='ar';
const root=document.documentElement;
root.lang=lang;root.dir=ar?'rtl':'ltr';

const D=window.AR||{},P=window.AR_PATTERNS||[];
const has=Object.prototype.hasOwnProperty;
function look(s){
  if(has.call(D,s))return D[s];
  for(const[re,to]of P){if(re.test(s))return s.replace(re,to)}
  return null;
}
// t('English') -> Arabic when the page is in Arabic. t('{n} left',{n:3}) fills in values.
function t(s,vars){
  let r=ar?(look(s)??s):s;
  if(vars)r=r.replace(/\{(\w+)\}/g,(m,k)=>k in vars?vars[k]:m);
  return r;
}
const LATIN=/[A-Za-z]/,SKIP=new Set(['SCRIPT','STYLE','TEXTAREA','CODE','PRE']);
const ATTRS=['placeholder','aria-label','alt','title'];
function text(n){
  const v=n.nodeValue;if(!v||!LATIN.test(v))return;
  const s=v.trim();if(!s)return;
  const p=n.parentNode;if(!p||SKIP.has(p.nodeName)||(p.closest&&p.closest('[data-noi18n]')))return;
  const r=look(s);if(r!==null&&r!==s)n.nodeValue=v.replace(s,r);
}
function attrs(el){
  if(el.closest('[data-noi18n]'))return;
  for(const a of ATTRS){const v=el.getAttribute(a);if(v&&LATIN.test(v)){const r=look(v.trim());if(r!==null)el.setAttribute(a,r)}}
}
function walk(node){
  if(node.nodeType===3)return text(node);
  if(node.nodeType!==1||SKIP.has(node.nodeName))return;
  attrs(node);
  const w=document.createTreeWalker(node,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT,{acceptNode:n=>n.nodeType===1&&SKIP.has(n.nodeName)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  for(let n=w.nextNode();n;n=w.nextNode())n.nodeType===3?text(n):attrs(n);
}
if(ar){
  new MutationObserver(ms=>{for(const m of ms){
    if(m.type==='childList')m.addedNodes.forEach(walk);
    else if(m.type==='characterData')text(m.target);
    else if(m.type==='attributes')attrs(m.target);
  }}).observe(root,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTRS});
  // the page title is set before this observer could see it
  document.addEventListener('DOMContentLoaded',()=>{document.title=t(document.title.trim())});
}
function set(l){
  try{localStorage.setItem(KEY,l)}catch{}
  const u=new URL(location.href);u.searchParams.delete('lang');location.href=u.href;
}
window.I18N={lang,ar,t,set,
  // locale for dates: Arabic month and day names, with the usual 0-9 digits
  loc:ar?'ar-u-nu-latn':undefined};
})();
