/* Contrato de medición v1 — orden AGORA (arqux.ai).
   Punto único de configuración, gates previos, vista manual y acciones.
   Regla rectora: una señal por hecho; la página nunca espera por la medición. */
'use strict';
(()=>{
 const CONFIG={
  enabled:false,                   // bloqueado en esta versión exploratoria
  scriptUrl:'https://cloud.umami.is/script.js',
  websiteId:'',
  allowedHosts:['arqux.ai']       // producción limitada a arqux.ai sobre HTTPS
 };
 // Costura de pruebas (t36): window.__ARQUX_ANALYTICS__ sobrescribe CONFIG antes
 // de cargar este módulo — solo en hosts locales; inerte en producción.
 const local=/^(localhost|127\.0\.0\.1)$/.test(location.hostname);
 const cfg=Object.assign({},CONFIG,local?(window.__ARQUX_ANALYTICS__||{}):{});

 // Tabla canónica: ruta -> page = columna `original` de tests/fixtures/rutas.csv sin extensión.
 // No se deriva de data-page: `editions`/`ediciones` diverge y 404.html declara data-page="docs".
 const ROUTES={
  '/es/casos/':'casos','/cases/':'casos','/es/acompanamiento/':'ayuda','/guidance/':'ayuda','/es/mapa/':'map','/map/':'map','/es/casos/planificar/':'planning','/cases/planning/':'planning','/es/casos/retomar/':'resume','/cases/resume/':'resume','/es/casos/conciliar/':'accounts','/cases/accounts/':'accounts','/es/casos/inventario/':'stock','/cases/stock/':'stock','/es/casos/logistica/':'freight','/cases/freight/':'freight','/es/casos/informe/':'report','/cases/report/':'report',
  '/':'index','/topics/':'indice','/you/':'tu','/workspace/':'espacio','/agents/':'agentes',
  '/define/':'definir','/execute/':'ejecutar','/verify/':'verificar','/memory/':'memoria',
  '/sessions/':'sesiones','/projects/':'proyectos','/walkthrough/':'caso','/walkthrough/handoff/':'acuerdo',
  '/walkthrough/evidence/':'prueba','/reference/':'docs','/start/':'empezar','/personal/':'alcance',
  '/editions/':'ediciones','/releases/':'releases',
  '/es/':'index','/es/indice/':'indice','/es/tu/':'tu','/es/espacio/':'espacio','/es/agentes/':'agentes',
  '/es/definir/':'definir','/es/ejecutar/':'ejecutar','/es/verificar/':'verificar','/es/memoria/':'memoria',
  '/es/sesiones/':'sesiones','/es/proyectos/':'proyectos','/es/caso/':'caso','/es/caso/relevo/':'acuerdo',
  '/es/caso/prueba/':'prueba','/es/referencia/':'docs','/es/empezar/':'empezar','/es/personal/':'alcance',
  '/es/ediciones/':'ediciones','/es/versiones/':'releases',
  '/evaluation/':'evaluacion','/es/evaluacion/':'evaluacion'
 };
 // Nodo del mapa por ruta de destino, en ambos idiomas.
 const NODES={
  '/you/':'you','/es/tu/':'you','/workspace/':'workspace','/es/espacio/':'workspace',
  '/agents/':'agents','/es/agentes/':'agents','/define/':'define','/es/definir/':'define',
  '/execute/':'execute','/es/ejecutar/':'execute','/verify/':'verify','/es/verificar/':'verify',
  '/memory/':'memory','/es/memoria/':'memory','/sessions/':'sessions','/es/sesiones/':'sessions',
  '/projects/':'projects','/es/proyectos/':'projects'
 };
 const PAGES=Object.values(ROUTES);
 const LANGS=['es','en'];
 const EVENTS={
  case_start:{keys:['lang','page'],vals:{}},
  rule_open:{keys:['lang','page'],vals:{}},
  case_resolution:{keys:['lang','page'],vals:{}},
  brief_copy:{keys:['lang','page'],vals:{}},
  next_path:{keys:['lang','page','path'],vals:{path:['start','technical','help']}},
  map_interaction:{keys:['lang','page','node'],vals:{node:['you','workspace','agents','define','execute','verify','memory','sessions','projects']}},
  language_change:{keys:['lang','page','to_lang'],vals:{to_lang:LANGS}},
  click_github:{keys:['lang','page','target','placement'],vals:{target:['root','docs','source','releases','issues','license','other'],placement:['header','content','footer']}},
  copy_install:{keys:['lang','page','method'],vals:{method:['pypi','source']}}
 };

 // Atribución AGORA: solo la combinación registrada, una vez por campo.
 const UTM_KEYS=['utm_source','utm_medium','utm_campaign','utm_content'];
 const PIECE=/^l(0[1-9]|1[01])$/;
 const params=new URLSearchParams(location.search);
 const utmOk=UTM_KEYS.every(k=>params.getAll(k).length===1&&params.get(k)!==null)
  &&params.get('utm_source')==='linkedin'
  &&params.get('utm_medium')==='organic_social'
  &&params.get('utm_campaign')==='arqux_personal_90d'
  &&PIECE.test(params.get('utm_content'));
 const viewUrl=location.pathname+(utmOk?'?'+UTM_KEYS.map(k=>k+'='+encodeURIComponent(params.get(k))).join('&'):'');

 const page=ROUTES[location.pathname];
 const httpsOk=location.protocol==='https:'||local;
 let optout=false;
 try{optout=localStorage.getItem('arqux.analytics.optout')==='1'}catch(e){}
 const privacy=navigator.doNotTrack==='1'||navigator.globalPrivacyControl===true;
 if(!page||window.__arquxAnalyticsBooted||!httpsOk||privacy||optout
  ||!cfg.enabled||!cfg.scriptUrl||!cfg.websiteId||cfg.allowedHosts.indexOf(location.hostname)<0)return;
 window.__arquxAnalyticsBooted=true;
 const lang=document.documentElement.lang==='en'?'en':'es';
 const send=(n,d)=>{try{if(window.umami&&window.umami.track)window.umami.track(n,d)}catch(e){}};

 // Filtro previo al envío: allowlist de vistas/eventos, URL reconstruida, referente reducido.
 window.arquxAnalyticsBeforeSend=(type,payload)=>{
  try{
   if(!payload||typeof payload!=='object')return false;
   if(payload.name!==undefined&&payload.name!==null){
    const spec=EVENTS[payload.name];if(!spec)return false;
    const d=payload.data||{};const ks=Object.keys(d);
    if(ks.length!==spec.keys.length||!spec.keys.every(k=>ks.indexOf(k)>=0))return false;
    if(LANGS.indexOf(d.lang)<0||PAGES.indexOf(d.page)<0)return false;
    for(const k in spec.vals)if(spec.vals[k].indexOf(d[k])<0)return false;
   }
   payload.url=new URL(viewUrl,location.origin).href;
   let ref='';
   try{ref=document.referrer?new URL(document.referrer).origin:''}catch(e){}
   payload.referrer=ref;
   if(typeof payload.title==='string'&&payload.title.length>200)payload.title=payload.title.slice(0,200);
   return payload;
  }catch(e){return false}
 };

 const target=seg=>{
  const rest=seg.slice(2);
  if(!rest.length)return 'root';
  const head=rest[0].toLowerCase(),file=rest[rest.length-1].toLowerCase(),joined=rest.join('/').toLowerCase();
  if(head==='issues')return 'issues';
  if(head==='releases')return 'releases';
  if(/^licen[sc]e/.test(file)||/^notice/.test(file))return 'license';
  if(head==='docs'||joined.indexOf('/docs/')>=0)return 'docs';
  if(head==='src'||joined.indexOf('/src/')>=0)return 'source';
  return 'other';
 };

 document.addEventListener('click',e=>{
  try{
   if(!(e.target instanceof Element))return;
   const a=e.target.closest('a[href]');
   if(!a)return;
   if(page==='index'&&a.matches('nav.diagram a.tower,nav.diagram a.step,nav.diagram a.support')){
    const node=NODES[new URL(a.getAttribute('href'),location.href).pathname];
    if(node)send('map_interaction',{lang,page,node});
    return;
   }
   if(a.matches('a.language[hreflang]')){
    const to=a.getAttribute('hreflang');
    if(LANGS.indexOf(to)>=0)send('language_change',{lang,page,to_lang:to});
    return;
   }
   const u=new URL(a.href,document.baseURI);
   if(u.protocol==='https:'&&u.hostname==='github.com'){
    const seg=u.pathname.split('/').filter(Boolean);
    if(seg.length>=2&&seg[0].toLowerCase()==='fidelernesto03'&&seg[1].toLowerCase()==='arqux')
     send('click_github',{lang,page,target:target(seg),placement:a.closest('header')?'header':a.closest('footer')?'footer':'content'});
   }
  }catch(err){}
 });

 document.addEventListener('arqux:install-copied',()=>{
  if(page==='empezar')send('copy_install',{lang,page,method:'pypi'});
 });

 document.addEventListener('arqux:work',e=>{
   const {name,path}=e.detail||{};
   if(['case_start','rule_open','case_resolution','brief_copy'].includes(name))send(name,{lang,page});
   if(name==='next_path'&&EVENTS.next_path.vals.path.includes(path))send(name,{lang,page,path});
 });
 const load=()=>{
  try{
   const s=document.createElement('script');
   s.src=cfg.scriptUrl;s.async=true;
   s.dataset.websiteId=cfg.websiteId;
   s.dataset.autoPageview='false';        // Umami >=3.2.0; en v2.x evaluar equivalente probado
   s.dataset.domains=cfg.allowedHosts.join(',');
   s.dataset.excludeHash='true';
   s.dataset.doNotTrack='true';
   s.dataset.beforeSend='arquxAnalyticsBeforeSend';
   s.onload=()=>{try{if(window.umami&&window.umami.track)window.umami.track()}catch(e){}};
   s.onerror=()=>{};
   document.head.appendChild(s);
  }catch(e){}
 };
 if(document.prerendering)document.addEventListener('prerenderingchange',load,{once:true});
 else load();
})();
