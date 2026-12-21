/* Talks to the shared Supabase database through its REST API (no library needed).
   G.db.on is false when assets/config.js is empty: pages then use this browser's storage only. */
(function(){
const C=window.GOOD_DB||{},on=!!(C.url&&C.key);
const base=on?C.url.replace(/\/+$/,'')+'/rest/v1/':'';
const head={apikey:C.key,'Content-Type':'application/json'};
if(/^eyJ/.test(C.key||''))head.Authorization='Bearer '+C.key;// old-style anon keys also go in this header
async function req(path,opt={}){
  const r=await fetch(base+path,{...opt,headers:head});
  if(!r.ok){let j={};try{j=await r.json()}catch{}const e=new Error(j.message||'HTTP '+r.status);e.code=j.code;throw e}
  const t=await r.text();return t?JSON.parse(t):null;
}
const K='gw.tokens',all=()=>G.load(K,{});
G.db={on,
  // read rows: G.db.list('food_posts','select=id,item&order=id.desc')
  list:(table,query)=>req(table+'?'+query),
  // call a database function: G.db.rpc('claim_food_post',{p_id:3})
  rpc:(fn,args)=>req('rpc/'+fn,{method:'POST',body:JSON.stringify(args||{})}),
  // secret tokens that prove "I created this", kept only in this browser
  token:k=>all()[k],
  keep(k,v){const t=all();t[k]=v;G.save(K,t)},
  forget(k){const t=all();delete t[k];G.save(K,t)},
  // run an action and show a friendly message if the network or database fails
  async run(fn){try{return await fn()}catch(e){console.error(e);
    // GW… errors are our own friendly messages (too many posts, links not allowed)
    G.toast(G.t(String(e.code||'').startsWith('GW')?e.message:"That didn't go through. Check your connection and try again."))}}
};
})();
