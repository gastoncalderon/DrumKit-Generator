// Habilita aislamiento de origen cruzado en GitHub Pages (necesario para usar varios hilos en WebAssembly)
if(typeof window==='undefined'){
 self.addEventListener('install',()=>self.skipWaiting());
 self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
 self.addEventListener('fetch',e=>{
  const r=e.request;
  if(r.cache==='only-if-cached'&&r.mode!=='same-origin')return;
  e.respondWith(fetch(r).then(res=>{
   if(res.status===0)return res;
   const h=new Headers(res.headers);
   h.set('Cross-Origin-Embedder-Policy','require-corp');
   h.set('Cross-Origin-Opener-Policy','same-origin');
   return new Response(res.body,{status:res.status,statusText:res.statusText,headers:h})
  }).catch(err=>{console.error(err);return Response.error()}))})
}else if(!window.crossOriginIsolated&&window.isSecureContext&&navigator.serviceWorker){
 navigator.serviceWorker.register(document.currentScript.src).then(()=>navigator.serviceWorker.ready).then(()=>{
  if(!window.crossOriginIsolated&&!sessionStorage.getItem('coi-reloaded')){sessionStorage.setItem('coi-reloaded','1');location.reload()}
 }).catch(()=>{})
}
