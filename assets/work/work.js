'use strict';
(()=>{
 const one=(sel,root=document)=>root.querySelector(sel);
 const all=sel=>Array.from(document.querySelectorAll(sel));
 const en=document.documentElement.lang==='en';
 const lang=one('a.language');
 const seen=new Set();
 function signal(name,path){
   if(seen.has(name))return;
   seen.add(name);
   document.dispatchEvent(new CustomEvent('arqux:work',{detail:{name,path,lang:document.documentElement.lang}}));
 }
 const episodes=all('.episode'), pins=all('.pin'), herodetails=one('.heroexample details');
 const heroSummary=herodetails?one('summary',herodetails):null;
 let opener;
 let summaryY=null;
 let sequenceArmed=false, exampleStarted=false;
 function exampleHash(h){return /^paso[123]$/.test(h);}
 function story(hash,focus){
   if(!episodes.length)return;
   const step=exampleHash(hash);
   const current=(step&&(!herodetails||herodetails.open))?episodes.find(e=>e.id===hash):undefined;
   episodes.forEach(e=>e.hidden=e!==current);
   pins.forEach(a=>{
     a.setAttribute('aria-controls',a.hash.slice(1));
     a.setAttribute('aria-expanded',String(a.hash==='#'+hash));
   });
   if(current&&focus){
     current.focus({preventScroll:true});
     current.scrollIntoView({block:'nearest'});
   }
 }
 function focusReturn(target){
   if(!target||!document.contains(target)||typeof target.focus!=='function')target=heroSummary||one('a[data-role="1"]');
   if(target&&typeof target.focus==='function')target.focus({preventScroll:target===heroSummary});
 }
 all('[data-role]').forEach(a=>a.addEventListener('click',e=>{
   if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   e.preventDefault();
   if(!a.closest('.episode'))opener=a;
   if(location.hash!==a.hash)history.pushState(null,'',a.hash);
   sync();
 }));
 all('.endstory').forEach(b=>b.addEventListener('click',()=>{
   const target=opener||heroSummary;
   const y=window.scrollY;
   history.pushState(null,'','#top');
   sync();
   focusReturn(target);
   if(target===heroSummary)window.scrollTo(0,y);
   opener=null;
 }));
 const steps=['task','review','update','decision','brief'];
 const casePage=one('.wcase');
 const picks=all('[data-pick]');
 function resetPick(){
   picks.forEach(b=>{b.setAttribute('aria-pressed','false');b.nextElementSibling.hidden=true});
 }
 function reveal(h){
   if(!casePage)return;
   const i=Math.max(0,steps.indexOf(h));
   steps.forEach((s,k)=>one('#'+s).hidden=k>i&&!(i===3&&k===4));
   one('.wexit').hidden=i<3;
   if(i<2)resetPick();
   if(i===2)one('#update [data-jump]').hidden=!picks.some(b=>b.getAttribute('aria-pressed')==='true');
   if(i>=3)one('#update [data-jump]').hidden=false;
   if(i===0&&h==='task'){seen.clear();all('details.source').forEach(d=>d.open=false)}
 }
 function updateLang(){
   if(!lang)return;
   const hash=location.hash.slice(1);
   lang.hash=(steps.includes(hash)||/^paso[123]$/.test(hash)||['map','channels','actividades','portal'].includes(hash))?hash:'';
 }
 function sync(){
   const hash=location.hash.slice(1);
   const step=exampleHash(hash);
   if(herodetails){
     if(step&&!herodetails.open)herodetails.open=true;
     else if(!step&&herodetails.open)herodetails.open=false;
   }
   const showing=step&&(!herodetails||herodetails.open);
   if(showing){
     if(!exampleStarted){exampleStarted=true;signal('example_start');}
     if(hash!=='paso3')sequenceArmed=true;
     else if(sequenceArmed)signal('example_finish');
   }else{
     sequenceArmed=false;
   }
   story(hash,true);reveal(hash);updateLang();
   if(casePage&&steps.includes(hash))one('#'+hash).scrollIntoView({block:'start'});
 }
 all('[data-jump]').forEach(link=>link.addEventListener('click',e=>{
    e.preventDefault();
    const key=link.hash.slice(1);
    signal('case_start');if(key==='decision')signal('case_resolution');
    history.pushState(null,'',link.hash);sync();one('#'+key).focus({preventScroll:true});
 }));
 all('.source').forEach(d=>d.addEventListener('toggle',()=>{if(d.open){signal('case_start');signal('rule_open')}}));
 picks.forEach(b=>b.onclick=()=>{
   resetPick();b.setAttribute('aria-pressed','true');b.nextElementSibling.hidden=false;
   one('#update [data-jump]').hidden=false;
   one('.woptions').setAttribute('aria-live','polite');
 });
 if(casePage)one('[data-reset]').onclick=()=>{history.pushState(null,'','#task');sync();one('#task').focus();window.scrollTo(0,0)};
 all('[data-path]').forEach(a=>a.addEventListener('click',()=>signal('next_path',a.dataset.path)));
 const maker=one('.wmaker');
 if(maker){
   const update=()=>{
     const [task,source,rule]=all('.wmaker select').map(x=>x.value.charAt(0).toLowerCase()+x.value.slice(1));
     one('.wpre',maker).textContent=en?
       'Prepare '+task+'. Use only '+source+' that I authorize. Please '+rule+'. Cite a source for each finding and list what I need to confirm with the team. Keep originals intact. Leave decisions and communication to me.':
       'Prepara '+task+'. Usa solo '+source+' que yo autorice. El criterio principal es '+rule+'. Indica de dónde sale cada conclusión y qué debo confirmar con el equipo. Conserva los originales. Yo tomaré las decisiones y las comunicaré.';
     one('.wfeedback',maker).textContent='';
   };
   maker.addEventListener('change',update);update();
 }
 all('[data-copy-brief],[data-address]').forEach(b=>b.onclick=async()=>{
   const text=b.previousElementSibling;
   const brief=b.hasAttribute('data-copy-brief');
   const result=one('.wfeedback',b.closest('.wbrief,.wstart,.wmaker'));
   const str=brief?text.textContent:location.href.split(/[?#]/)[0];
   try{
     await navigator.clipboard.writeText(str);
     result.textContent=en?'Copied to clipboard.':'Copiado al portapapeles.';
     if(brief)signal('brief_copy');
   }catch{
     result.textContent=brief?(en?'Text selected. Copy manually.':'Texto seleccionado. Usa la opción Copiar.'):(en?'Copy this address manually. ':'Copia este enlace manualmente. ')+str;
     const range=document.createRange();range.selectNodeContents(brief?text:result);
     getSelection().removeAllRanges();getSelection().addRange(range);
   }
 });
 all('[data-print]').forEach(b=>b.onclick=()=>{
   const fields=all('.wbrief details');const previous=fields.map(d=>d.open);
   fields.forEach(d=>d.open=true);document.body.classList.add('brief-only');
   window.addEventListener('afterprint',()=>{document.body.classList.remove('brief-only');fields.forEach((d,i)=>d.open=previous[i])},{once:true});
   window.print();
 });
 if(one('#map')&&'IntersectionObserver' in window){
   const ob=new IntersectionObserver(items=>{
     if(items[0].isIntersecting&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
       const btn=one('#pause');
       if(btn&&/Replay|Repetir/.test(btn.title))btn.click();
       ob.disconnect();
     }
   });ob.observe(one('#map'));
 }
 document.documentElement.classList.add('work-js');

 if(heroSummary)heroSummary.addEventListener('click',()=>{summaryY=window.scrollY;});
 if(herodetails)herodetails.addEventListener('toggle',()=>{
   if(herodetails.open){
     summaryY=null;
     if(!exampleHash(location.hash.slice(1))){
       opener=heroSummary||opener;
       history.replaceState(null,'','#paso1');
       sync();
     }
   }else if(exampleHash(location.hash.slice(1))){
     const y=summaryY!==null?summaryY:window.scrollY;
     history.replaceState(null,'',location.pathname+location.search);
     sync();
     if(summaryY!==null){window.scrollTo(0,y);summaryY=null;}
   }else{
     const y=summaryY;
     story(location.hash.slice(1),false);updateLang();
     if(y!==null){window.scrollTo(0,y);summaryY=null;}
   }
 });
 document.addEventListener('keydown',e=>{
   if(e.key!=='Escape')return;
   if(herodetails&&herodetails.open){
     const b=one('.episode:not([hidden]) .endstory');
     if(b){b.click();return;}
     history.pushState(null,'','#top');sync();focusReturn(opener||heroSummary);
   }else if(one('.episode:not([hidden])'))one('.episode:not([hidden]) .endstory').click();
 });
 all('.tasks a').forEach(a=>a.addEventListener('click',()=>signal('case_open')));
 (()=>{
   const mail=one('#consulta a[href^="mailto:"]');
   if(!mail)return;
   const TASKS={
     'caso-planificar':'Reorganizar la producción','caso-retomar':'Retomar un proyecto','caso-conciliar':'Aclarar una diferencia','caso-inventario':'Revisar existencias','caso-logistica':'Coordinar entregas','caso-software':'Revisar una entrega de software',
     'case-planning':'Reschedule production','case-resume':'Resume a project','case-accounts':'Explain a discrepancy','case-stock':'Check inventory','case-freight':'Coordinate deliveries','case-software':'Review a software release'
   };
   const id=new URLSearchParams(location.search).get('tarea');
   if(!id||!Object.prototype.hasOwnProperty.call(TASKS,id))return;
   const task=TASKS[id];
   const subject=(en?'ArqUX · First consultation · ':'ArqUX · Primera consulta · ')+task;
   const body=(en?'Task: '+task+'\n\nI work in ___ and need to review ___.':'Tarea: '+task+'\n\nTrabajo en ___ y necesito revisar ___.');
   mail.setAttribute('href','mailto:contacto@arqux.ai?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(body));
   const ctx=one('#contact-task');
   if(ctx){ctx.hidden=false;ctx.textContent=(en?'Question about: ':'Consulta sobre: ')+task;}
 })();
 all('[data-copy-email]').forEach(b=>b.addEventListener('click',async()=>{
   const addr=one('#contact-email');const txt=addr?addr.textContent.trim():'contacto@arqux.ai';
   const fb=one('.contactaddr .wfeedback')||one('.wfeedback',b.closest('section')||document);
   try{await navigator.clipboard.writeText(txt);if(fb)fb.textContent=en?'Address copied.':'Dirección copiada.';}
   catch{if(fb)fb.textContent=txt;}
 }));
 all('[data-channel-open]').forEach(a=>a.addEventListener('click',()=>signal('channel_open')));
 const dlg=one('#illustration-dialog');
 if(dlg){
   const opener=one('[data-illustration-open]');let last=opener;
   const setZoom=on=>{dlg.classList.toggle('zoomed',on);const zb=one('[data-illustration-zoom]',dlg);if(zb){zb.setAttribute('aria-pressed',String(on));zb.textContent=on?(en?'Zoom out':'Alejar'):(en?'Zoom in':'Acercar');}};
   if(opener)opener.addEventListener('click',()=>{last=opener;setZoom(false);if(typeof dlg.showModal==='function'){if(!dlg.open)dlg.showModal();}else dlg.setAttribute('open','');});
   const closeDlg=()=>{if(typeof dlg.close==='function'){if(dlg.open)dlg.close();}else{dlg.removeAttribute('open');if(last&&last.focus)last.focus();}};
   const closeBtn=one('[data-illustration-close]',dlg);if(closeBtn)closeBtn.addEventListener('click',closeDlg);
   dlg.addEventListener('click',e=>{if(e.target===dlg)closeDlg();});
   dlg.addEventListener('close',()=>{if(last&&last.focus)last.focus();});
   const zb=one('[data-illustration-zoom]',dlg);if(zb)zb.addEventListener('click',()=>setZoom(!dlg.classList.contains('zoomed')));
 }
 const hv=one('video.hero-video'),vt=one('[data-video-toggle]'),hf=one('.hero-fallback');
 if(hv){
   const mq=matchMedia('(prefers-reduced-motion: reduce)');
   let userPaused=false,inView=true;
   const setBtn=()=>{if(vt)vt.textContent=(!hv.paused)?(en?'Pause animation':'Pausar animación'):(en?'Play animation':'Reproducir animación');};
   const play=()=>{const p=hv.play();if(p&&p.catch)p.catch(()=>{});setBtn();};
   const pause=()=>{hv.pause();setBtn();};
   const auto=()=>{if(!mq.matches&&inView&&!userPaused)play();};
   if('IntersectionObserver' in window){
     const io=new IntersectionObserver(es=>{inView=es[0].isIntersecting;if(inView)auto();else if(!hv.paused)pause();});
     io.observe(hv);
   }else{auto();}
   if(vt)vt.addEventListener('click',()=>{if(hv.paused){userPaused=false;play();}else{userPaused=true;pause();}});
   const onmq=()=>{if(mq.matches)pause();else auto();setBtn();};
   if(mq.addEventListener)mq.addEventListener('change',onmq);
   hv.addEventListener('error',()=>{hv.hidden=true;if(hf)hf.hidden=false;if(vt)vt.hidden=true;setBtn();});
   setBtn();
 }

 resetPick();sync();window.addEventListener('hashchange',sync);window.addEventListener('popstate',sync);
})();
