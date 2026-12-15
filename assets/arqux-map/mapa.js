'use strict';
const $=s=>document.querySelector(s);
const isEnglish=document.documentElement.lang==='en';
const page=document.body.dataset.page;
const aliasMap={
 "en": {
  "index": {
   "local": "/workspace/",
   "workflow": "/define/",
   "quickstart": "/start/",
   "cortex": "/memory/",
   "evidence": "/verify/",
   "trust": "/personal/",
   "platform": "/personal/",
   "next": "/reference/",
   "artifacts": "/reference/",
   "dimensions": "/workspace/",
   "failures": "/walkthrough/",
   "community": "/reference/",
   "indice": "/topics/",
   "tu": "/you/",
   "espacio": "/workspace/",
   "agentes": "/agents/",
   "definir": "/define/",
   "ejecutar": "/execute/",
   "verificar": "/verify/",
   "memoria": "/memory/",
   "sesiones": "/sessions/",
   "proyectos": "/projects/",
   "caso": "/walkthrough/",
   "acuerdo": "/walkthrough/handoff/",
   "prueba": "/walkthrough/evidence/",
   "docs": "/reference/",
   "empezar": "/start/",
   "alcance": "/personal/"
  },
  "docs": {
   "workflow": "/define/",
   "dimensions": "/workspace/",
   "responsibilities": "/agents/",
   "artifacts": "/memory/",
   "operational-view": "/execute/",
   "format": "/memory/",
   "compatibility": "/agents/",
   "compat-files": "/agents/",
   "compat-mcp": "/agents/",
   "work-contract": "/define/",
   "continue": "/start/",
   "codec-proof": "/memory/"
  },
  "empezar": {
   "first-task": "/define/",
   "connect": "/agents/",
   "adoption-limits": "/personal/",
   "handoff": "/sessions/",
   "community": "/reference/"
  }
 },
 "es": {
  "index": {
   "local": "/es/espacio/",
   "workflow": "/es/definir/",
   "quickstart": "/es/empezar/",
   "cortex": "/es/memoria/",
   "evidence": "/es/verificar/",
   "trust": "/es/personal/",
   "platform": "/es/personal/",
   "next": "/es/referencia/",
   "artifacts": "/es/referencia/",
   "dimensions": "/es/espacio/",
   "failures": "/es/caso/",
   "community": "/es/referencia/",
   "indice": "/es/indice/",
   "tu": "/es/tu/",
   "espacio": "/es/espacio/",
   "agentes": "/es/agentes/",
   "definir": "/es/definir/",
   "ejecutar": "/es/ejecutar/",
   "verificar": "/es/verificar/",
   "memoria": "/es/memoria/",
   "sesiones": "/es/sesiones/",
   "proyectos": "/es/proyectos/",
   "caso": "/es/caso/",
   "acuerdo": "/es/caso/relevo/",
   "prueba": "/es/caso/prueba/",
   "docs": "/es/referencia/",
   "empezar": "/es/empezar/",
   "alcance": "/es/personal/"
  },
  "docs": {
   "workflow": "/es/definir/",
   "dimensions": "/es/espacio/",
   "responsibilities": "/es/agentes/",
   "artifacts": "/es/memoria/",
   "operational-view": "/es/ejecutar/",
   "format": "/es/memoria/",
   "compatibility": "/es/agentes/",
   "compat-files": "/es/agentes/",
   "compat-mcp": "/es/agentes/",
   "work-contract": "/es/definir/",
   "continue": "/es/empezar/",
   "codec-proof": "/es/memoria/"
  },
  "empezar": {
   "first-task": "/es/definir/",
   "connect": "/es/agentes/",
   "adoption-limits": "/es/personal/",
   "handoff": "/es/sesiones/",
   "community": "/es/referencia/"
  }
 }
};
const names=aliasMap[document.documentElement.lang]?.[page];
const handleHash=()=>{
 const h=location.hash.slice(1);
 if(names && Object.prototype.hasOwnProperty.call(names,h)){location.replace(names[h]+location.search);return true}
 return false;
};
const aliasRedirect=handleHash();
window.addEventListener('hashchange',handleHash);
if(!aliasRedirect){
 const an=document.createElement('script');
 an.src='/assets/arqux-map/analytics.js';an.async=true;an.onerror=()=>{};
 document.head.appendChild(an);
}
document.documentElement.classList.add('js');
const menu=$('#menu'),nav=$('#mainlinks'),pause=$('#pause'),body=document.body;
function expand(open){
  nav.classList.toggle('expanded',open);
  menu.setAttribute('aria-expanded',String(open));
}
menu.onclick=()=>{const open=!nav.classList.contains('expanded');expand(open);if(open)nav.querySelector('a').focus()};
document.addEventListener('click',e=>{if(!e.target.closest('header')||e.target.closest('a'))expand(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('expanded')){expand(false);menu.focus()}});
let timer;
function announce(text){
 clearTimeout(timer);$('#notice').textContent=text;
 timer=setTimeout(()=>$('#notice').textContent='',2800);
}
document.querySelectorAll('button.copy, button.copy-btn').forEach(btn=>{
 const label=btn.querySelector('span')||btn;
 const original=label.textContent;
 btn.onclick=async()=>{
  const code=btn.parentNode.querySelector('code');
  const text=btn.dataset.copy||(code?code.textContent:'');
  if(!text)return;
  try{
   await navigator.clipboard.writeText(text);
   label.textContent=isEnglish?'Copied':'Copiados';
   announce(isEnglish?'Commands copied':'Comandos copiados');
   if(btn.dataset.copyKind==='install'&&page==='empezar'){
    document.dispatchEvent(new Event('arqux:install-copied'));
   }
  }catch{
   if(code){
    const range=document.createRange();range.selectNodeContents(code);
    getSelection().removeAllRanges();getSelection().addRange(range);
   }
   announce(isEnglish?'Text selected. Use Copy on your device.':'Texto seleccionado. Usa la opción Copiar de tu dispositivo.');
  }
  setTimeout(()=>{label.textContent=original},2000);
 }
});
const viaTabs=document.querySelectorAll('.via-tab');
if(viaTabs.length){
 const viaPanes=document.querySelectorAll('.via-pane');
 const activateVia=name=>{
  viaTabs.forEach(t=>t.setAttribute('aria-pressed',String(t.dataset.via===name)));
  viaPanes.forEach(p=>{p.hidden=p.dataset.viaPane!==name});
 };
 viaTabs.forEach(t=>t.onclick=()=>activateVia(t.dataset.via));
 const viaCurrent=document.querySelector('.via-tab[aria-pressed="true"]');
 activateVia(viaCurrent?viaCurrent.dataset.via:viaTabs[0].dataset.via);
}
if(pause){
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 let manual=false,ended=false;
 function refresh(replay=false){
  if(replay){body.classList.remove('playing','stopped');void body.offsetWidth;manual=ended=false}
  body.classList.toggle('playing',!motion.matches);
  body.classList.toggle('stopped',manual||ended||document.hidden);
  pause.title=ended?(isEnglish?'Replay animation':'Repetir animación'):manual?(isEnglish?'Resume animation':'Reanudar animación'):(isEnglish?'Pause animation':'Pausar animación');
  pause.setAttribute('aria-label',pause.title);
 }
 pause.onclick=()=>{manual=!manual;refresh(ended)};
 document.addEventListener('animationend',e=>{
   if(e.target.matches('.p6')||(e.target.matches('.t-verificar')&&matchMedia('(max-width:660px)').matches)){
     ended=true;refresh();
   }
 });
 document.addEventListener('visibilitychange',()=>refresh());
 motion.addEventListener('change',()=>refresh(true));
 refresh();
}
