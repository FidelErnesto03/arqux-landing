(function(){
'use strict';
const lang=(document.documentElement.lang||'es').slice(0,2)==='es'?'es':'en';
const T=lang==='es'?{
  copy:'Copiar',copied:'Copiado',searchPlaceholder:'Buscar en la documentación…',searchError:'No se pudo cargar el índice local de búsqueda.',
  searchHint:'Escribe al menos 2 letras.',searchLoading:'Buscando…',searchNoResults:'Sin resultados para',searchCount:'resultados',
  langNames:{es:'Español',en:'English'},
  builderCopy:'Copiar',builderCopied:'Copiado',builderEffectLabel:'Efecto local esperado',completed:'completados',
  empty:'Pega la salida JSON de un comando para validarla.',badJson:'JSON no válido: ',
  unknown:'No se reconoce el contrato. Pega la salida de arqux connect --json (contrato o verificación) o arqux preflight --json.',
  connect:'Contrato de conexión (connect --json)',verify:'Verificación de conexión (connect --verify)',preflight:'Preflight (preflight --json)',
  pass:'PASS',fail:'FAIL',missingFields:'Campos faltantes',missingChecks:'Checks ausentes',warnings:'Avisos',
  identityUnresolved:'La identidad aún no está resuelta: ejecuta arqux connect --bind o exporta ARQUX_AGENT_ID y ARQUX_AGENT_ROLE.',
  handlers:'handler_count',expected:'esperados',emptyChecks:'Sin checks',allOk:'Todos los checks esperados están presentes.',notOk:'Hay checks con estado distinto de ok.'
}:{
  copy:'Copy',copied:'Copied',searchPlaceholder:'Search documentation…',searchError:'Could not load the local search index.',
  searchHint:'Type at least 2 characters.',searchLoading:'Searching…',searchNoResults:'No results for',searchCount:'results',
  langNames:{es:'Español',en:'English'},
  builderCopy:'Copy',builderCopied:'Copied',builderEffectLabel:'Expected local effect',completed:'completed',
  empty:'Paste a command\u2019s JSON output to validate it.',badJson:'Invalid JSON: ',
  unknown:'Unrecognised contract. Paste output from arqux connect --json (contract or verification) or arqux preflight --json.',
  connect:'Connection contract (connect --json)',verify:'Connection verification (connect --verify)',preflight:'Preflight (preflight --json)',
  pass:'PASS',fail:'FAIL',missingFields:'Missing fields',missingChecks:'Missing checks',warnings:'Warnings',
  identityUnresolved:'Identity is not resolved yet: run arqux connect --bind or export ARQUX_AGENT_ID and ARQUX_AGENT_ROLE.',
  handlers:'handler_count',expected:'expected',emptyChecks:'No checks',allOk:'All expected checks are present.',notOk:'Some checks are not ok.'
};
const $=(sel,root=document)=>root.querySelector(sel);
const $$=(sel,root=document)=>Array.from(root.querySelectorAll(sel));
async function copyText(text){
  try{if(navigator.clipboard&&navigator.clipboard.writeText){await navigator.clipboard.writeText(text);return true;}}catch(e){}
  const ta=document.createElement('textarea');
  ta.value=text;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.opacity='0';
  document.body.appendChild(ta);ta.select();
  let ok=false;try{ok=document.execCommand('copy');}catch(e){}
  ta.remove();return ok;
}
function markCopied(btn,label){
  const old=btn.textContent;btn.textContent=label;
  setTimeout(()=>{btn.textContent=old;},1600);
}
function initCopyButtons(){
  $$('.docs-body pre').forEach(pre=>{
    if($('.docs-pre-copy',pre))return;
    const code=$('code',pre);if(!code)return;
    const btn=document.createElement('button');
    btn.type='button';btn.className='docs-pre-copy';btn.textContent=T.copy;
    btn.setAttribute('aria-label',T.copy);
    btn.addEventListener('click',async()=>{const ok=await copyText(code.innerText);markCopied(btn,ok?T.copied:T.copy);});
    pre.appendChild(btn);
  });
}
function initSearch(){
  const dlg=document.getElementById('docs-search-dialog');
  if(!dlg)return;
  const openers=$$('[data-docs-search]');
  const input=$('#docs-search-input',dlg);
  const resultsEl=$('#docs-search-results',dlg);
  const statusEl=$('#docs-search-status',dlg);
  let lastOpener=null,pfPromise=null,timer=null,active=-1,currentItems=[],seq=0;
  function getPf(){
    if(!pfPromise){
      pfPromise=import('/pagefind/pagefind.js').then(async mod=>{
        await mod.init();
        try{await mod.mergeIndex('/pagefind/./',{language:lang==='es'?'en':'es'});}catch(e){}
        return mod;
      });
    }
    return pfPromise;
  }
  function excerptText(raw){
    if(!raw)return '';
    try{
      const doc=new DOMParser().parseFromString(raw,'text/html');
      return (doc.body.textContent||'').replace(/\s+/g,' ').trim();
    }catch(e){return '';}
  }
  function setStatus(msg){if(statusEl)statusEl.textContent=msg||'';}
  function clearResults(){
    if(resultsEl)resultsEl.replaceChildren();
    currentItems=[];active=-1;
    if(input)input.removeAttribute('aria-activedescendant');
  }
  function setActive(next){
    if(!resultsEl||!currentItems.length)return;
    active=(next+currentItems.length)%currentItems.length;
    $$('.docs-search-result',resultsEl).forEach((li,i)=>{li.classList.toggle('is-active',i===active);});
    const li=resultsEl.children[active];
    if(li){
      if(input)input.setAttribute('aria-activedescendant',li.id);
      if(li.scrollIntoView)li.scrollIntoView({block:'nearest'});
    }
  }
  function renderResults(items,total,query){
    clearResults();
    if(!items.length){setStatus(T.searchNoResults+' \u201c'+query+'\u201d');return;}
    currentItems=items.map(d=>({
      url:d.url||'/',
      title:(d.meta&&d.meta.title)||d.url||'',
      category:(d.meta&&d.meta.category)||'',
      lang:(d.meta&&d.meta.lang)||document.documentElement.lang.slice(0,2),
      excerpt:excerptText(d.excerpt)
    }));
    items.forEach((d,i)=>{
      const info=currentItems[i];
      const li=document.createElement('li');
      li.className='docs-search-result';li.id='docs-search-result-'+i;
      const a=document.createElement('a');
      a.href=info.url;a.className='docs-search-link';
      const title=document.createElement('span');title.className='docs-search-title';title.textContent=info.title;a.appendChild(title);
      const meta=document.createElement('span');meta.className='docs-search-meta';
      if(info.category){const c=document.createElement('span');c.className='docs-badge';c.textContent=info.category;meta.appendChild(c);}
      const langLabel=(T.langNames&&T.langNames[info.lang])||info.lang;
      if(langLabel){const l=document.createElement('span');l.className='docs-badge docs-badge-soft';l.textContent=langLabel;meta.appendChild(l);}
      a.appendChild(meta);
      if(info.excerpt){const ex=document.createElement('span');ex.className='docs-search-excerpt';ex.textContent=info.excerpt;a.appendChild(ex);}
      li.appendChild(a);resultsEl.appendChild(li);
      li.addEventListener('mouseenter',()=>setActive(i));
    });
    setStatus(total+' '+T.searchCount);
    setActive(0);
  }
  async function runSearch(query){
    const my=++seq;
    setStatus(T.searchLoading);
    try{
      const pf=await getPf();
      if(my!==seq)return;
      const search=await pf.search(query);
      if(my!==seq)return;
      const slice=search.results.slice(0,12);
      const datas=await Promise.all(slice.map(r=>r.data()));
      if(my!==seq)return;
      renderResults(datas,search.results.length,query);
    }catch(e){
      if(my!==seq)return;
      clearResults();setStatus(T.searchError);
    }
  }
  if(input){
    input.addEventListener('input',()=>{
      const q=input.value.trim();
      clearTimeout(timer);
      seq++;
      if(q.length<2){clearResults();setStatus(q?T.searchHint:'');return;}
      setStatus(T.searchLoading);
      timer=setTimeout(()=>runSearch(q),140);
    });
    input.addEventListener('keydown',e=>{
      if(e.key==='ArrowDown'){e.preventDefault();setActive(active+1);}
      else if(e.key==='ArrowUp'){e.preventDefault();setActive(active<0?currentItems.length-1:active-1);}
      else if(e.key==='Enter'){
        if(currentItems.length){
          e.preventDefault();
          const idx=active>=0?active:0;
          window.location.assign(currentItems[idx].url);
        }
      }else if(e.key==='Escape'){e.preventDefault();close();}
    });
  }
  function open(opener){
    if(opener)lastOpener=opener;
    else if(!lastOpener)lastOpener=document.activeElement;
    clearTimeout(timer);seq++;
    if(input)input.value='';
    clearResults();setStatus('');
    if(typeof dlg.showModal==='function'){if(!dlg.open)dlg.showModal();}else dlg.setAttribute('open','');
    getPf().catch(()=>{});
    setTimeout(()=>{if(input){input.focus();input.select();}},30);
  }
  function close(){
    if(typeof dlg.close==='function'){if(dlg.open)dlg.close();}else{dlg.removeAttribute('open');if(lastOpener&&lastOpener.focus)lastOpener.focus();}
  }
  openers.forEach(b=>b.addEventListener('click',()=>{open(b);}));
  const closeBtn=$('[data-docs-search-close]',dlg);
  if(closeBtn)closeBtn.addEventListener('click',close);
  dlg.addEventListener('click',e=>{if(e.target===dlg)close();});
  dlg.addEventListener('close',()=>{if(lastOpener&&lastOpener.focus)lastOpener.focus();});
  document.addEventListener('keydown',e=>{
    if((e.key==='k'||e.key==='K')&&(e.ctrlKey||e.metaKey)){
      const tag=(e.target&&e.target.tagName||'').toLowerCase();
      if(tag==='input'||tag==='textarea')return;
      e.preventDefault();lastOpener=document.activeElement;open(lastOpener);
    }
  });
}
function quoteArg(value){
  if(/^[A-Za-z0-9_./:@%+=,-]+$/.test(value))return value;
  return "'"+String(value).replace(/'/g,"'\\''")+"'";
}
function initBuilder(){
  const root=$('[data-command-builder]');
  const dataEl=document.getElementById('docs-commands-data');
  if(!root||!dataEl)return;
  let parsed;
  try{parsed=JSON.parse(dataEl.textContent);}catch(e){return;}
  const commands=(parsed.commands||[]).slice();
  if(!commands.length)return;
  const select=$('[data-cmd-select]',root);
  const fieldset=$('[data-cmd-options]',root);
  const output=$('[data-cmd-output]',root);
  const summary=$('[data-cmd-summary]',root);
  const effectEl=$('[data-cmd-effect]',root);
  const copyBtn=$('[data-cmd-copy]',root);
  const controls=[];
  function summaryFor(cmd){return cmd['summary_'+lang]||cmd.summary_es||'';}
  function descFor(opt){return opt['desc_'+lang]||opt.desc_es||opt.flag;}
  function rebuild(){
    controls.length=0;
    const current=commands.find(c=>c.id===select.value)||commands[0];
    fieldset.replaceChildren();
    const legend=document.createElement('legend');
    legend.textContent=lang==='es'?'Opciones':'Options';
    fieldset.appendChild(legend);
    (current.options||[]).forEach(opt=>{
      const label=document.createElement('label');
      label.className='docs-opt';
      let control;
      if(opt.type==='bool'){
        control=document.createElement('input');
        control.type='checkbox';
        const flag=document.createElement('span');
        flag.className='docs-opt-flag';
        flag.textContent=opt.flag;
        const text=document.createElement('span');
        text.textContent=descFor(opt);
        label.appendChild(control);label.appendChild(flag);label.appendChild(text);
        if(opt.bare){
          control.addEventListener('change',()=>{
            if(control.checked){
              controls.forEach(c=>{if(c.opt.bare&&c.el!==control&&c.el.checked){c.el.checked=false;}});
            }
            update(current);
          });
        }else control.addEventListener('change',()=>update(current));
      }else if(opt.type==='select'){
        control=document.createElement('select');
        const empty=document.createElement('option');empty.value='';empty.textContent='—';control.appendChild(empty);
        (opt.choices||[]).forEach(ch=>{const o=document.createElement('option');o.value=ch;o.textContent=ch;control.appendChild(o);});
        const text=document.createElement('span');text.textContent=descFor(opt);
        const flag=document.createElement('span');flag.className='docs-opt-flag';flag.textContent=opt.flag;
        label.appendChild(flag);label.appendChild(control);label.appendChild(text);
        control.addEventListener('change',()=>update(current));
      }else{
        control=document.createElement('input');
        control.type='text';
        control.placeholder=opt.arg||'';
        const flag=document.createElement('span');flag.className='docs-opt-flag';flag.textContent=opt.flag;
        const text=document.createElement('span');text.textContent=descFor(opt);
        label.appendChild(flag);label.appendChild(control);label.appendChild(text);
        control.addEventListener('input',()=>update(current));
      }
      if(control)control.setAttribute('data-cmd-opt',opt.flag);
      controls.push({opt,el:control});
      fieldset.appendChild(label);
    });
    if(!(current.options||[]).length){
      const p=document.createElement('p');p.className='docs-tool-note';p.textContent=lang==='es'?'Este comando no tiene opciones.':'This command takes no options.';
      fieldset.appendChild(p);
    }
    if(summary)summary.textContent=summaryFor(current);
    if(effectEl){
      const eff=current['effect_'+lang]||current.effect_es||'';
      effectEl.textContent=eff?T.builderEffectLabel+': '+eff:'';
    }
    update(current);
  }
  function update(current){
    const parts=[current.name];
    controls.forEach(({opt,el})=>{
      if(!el)return;
      if(opt.type==='bool'){
        if(el.checked)parts.push(opt.flag);
      }else{
        const value=(el.value||'').trim();
        if(!value)return;
        if(opt.argfmt)parts.push(opt.argfmt+quoteArg(value));
        else parts.push(opt.flag,quoteArg(value));
      }
    });
    if(output)output.textContent=parts.join(' ');
  }
  commands.forEach(cmd=>{
    const o=document.createElement('option');o.value=cmd.id;o.textContent=cmd.name;select.appendChild(o);
  });
  select.addEventListener('change',rebuild);
  if(copyBtn)copyBtn.addEventListener('click',async()=>{
    if(!output)return;const ok=await copyText(output.textContent);markCopied(copyBtn,ok?T.builderCopied:T.builderCopy);
  });
  rebuild();
}
function validatePayload(obj){
  const result={ok:false,kind:'',summary:'',items:[],missing:[],warnings:[]};
  if(!obj||typeof obj!=='object'||Array.isArray(obj)){result.summary=T.unknown;return result;}
  if('launcher' in obj||'requirements' in obj)return validateConnectContract(obj,result);
  if(Array.isArray(obj.checks)&&obj.checks.length&&typeof obj.checks[0]==='object'){
    const first=obj.checks[0];
    const looksCheck='id' in first&&(('ok' in first)||('status' in first)||('detail' in first));
    if('missing' in obj&&looksCheck)return validatePreflight(obj,result);
    if(looksCheck&&obj.checks.length===6)return validateVerify(obj,result);
    if(looksCheck&&obj.checks.length===12)return validatePreflight(obj,result);
    if(looksCheck&&('missing' in obj||'remediation_plan' in obj||'context' in obj))return validatePreflight(obj,result);
    if(looksCheck)return validateVerify(obj,result);
  }
  result.summary=T.unknown;return result;
}
function item(id,ok,detail){
  const it={id,ok,detail:detail||''};return it;
}
function validateConnectContract(obj,result){
  result.kind=T.connect;
  const missing=[],warnings=[],items=[];
  ['schema_version','product_version','launcher','workspace','identity','requirements','verification'].forEach(k=>{
    if(!(k in obj)||obj[k]==null||obj[k]==='')missing.push(k);
  });
  const launcher=obj.launcher&&typeof obj.launcher==='object'?obj.launcher:{};
  if(!Array.isArray(launcher.args)||!launcher.args.includes('serve'))missing.push('launcher.args[serve]');
  if(launcher.transport&&launcher.transport!=='stdio')missing.push('launcher.transport[stdio]');
  if(!launcher.path)missing.push('launcher.path');
  items.push(item('launcher.args',Array.isArray(launcher.args)&&launcher.args.includes('serve'),Array.isArray(launcher.args)?launcher.args.join(' '):''));
  const ws=obj.workspace&&typeof obj.workspace==='object'?obj.workspace:{};
  const wsKeys=['path','agents_md','guide','arqux_dir'];
  wsKeys.forEach(k=>{if(!ws[k])missing.push('workspace.'+k);});
  items.push(item('workspace',wsKeys.every(k=>ws[k]),ws.path||''));
  const ident=obj.identity&&typeof obj.identity==='object'?obj.identity:{};
  const envs=Array.isArray(ident.env_names)?ident.env_names:[];
  if(!envs.includes('ARQUX_AGENT_ID'))missing.push('identity.env_names[ARQUX_AGENT_ID]');
  if(!envs.includes('ARQUX_AGENT_ROLE'))missing.push('identity.env_names[ARQUX_AGENT_ROLE]');
  items.push(item('identity.env_names',envs.includes('ARQUX_AGENT_ID')&&envs.includes('ARQUX_AGENT_ROLE'),envs.join(', ')));
  const resolved=ident.resolved;
  if(resolved==null)warnings.push(T.identityUnresolved);
  else items.push(item('identity.resolved',true,typeof resolved==='string'?resolved:JSON.stringify(resolved)));
  const reqs=Array.isArray(obj.requirements)?obj.requirements:[];
  const expectedReqs=['mcp_server','agents_md_channel','default_workspace','backup_merge','verification','fallback_level1'];
  const reqIds=reqs.map(r=>r&&r.id).filter(Boolean);
  expectedReqs.forEach(id=>{if(!reqIds.includes(id))missing.push('requirements['+id+']');});
  items.push(item('requirements',expectedReqs.every(id=>reqIds.includes(id)),T.expected+' 6: '+reqIds.join(', ')));
  const ver=obj.verification&&typeof obj.verification==='object'?obj.verification:{};
  const expectedChecks=['launcher_executable','workspace_governed','agents_md','guide','serve_ready','identity_resolution'];
  const checks=Array.isArray(ver.checks)?ver.checks.map(c=>typeof c==='string'?c:(c&&c.id)).filter(Boolean):[];
  expectedChecks.forEach(id=>{if(!checks.includes(id))missing.push('verification.checks['+id+']');});
  items.push(item('verification.checks',expectedChecks.every(id=>checks.includes(id)),T.expected+' 6: '+checks.join(', ')));
  if(ver.handler_count!=null&&ver.handler_count_baseline!=null&&ver.handler_count!==ver.handler_count_baseline){
    warnings.push(T.handlers+' '+ver.handler_count+' ≠ '+ver.expected+' '+ver.handler_count_baseline);
  }
  if(ver.handler_count!=null)items.push(item('verification.handler_count',true,String(ver.handler_count)+(ver.handler_count_baseline!=null?' / '+ver.handler_count_baseline:'')));
  if(ver.neutral===false)warnings.push('verification.neutral=false');
  if(obj.next_action){
    const na=typeof obj.next_action==='string'?obj.next_action:JSON.stringify(obj.next_action);
    items.push(item('next_action',true,na));
  }
  result.ok=missing.length===0;
  result.summary=result.ok?T.allOk:T.missingFields+': '+missing.join(', ');
  result.items=items;result.missing=missing;result.warnings=warnings;
  return result;
}
function validateVerify(obj,result){
  result.kind=T.verify;
  const checks=Array.isArray(obj.checks)?obj.checks:[];
  const expected=['launcher_executable','workspace_governed','agents_md','guide','serve_ready','identity_resolution'];
  const ids=checks.map(c=>c&&c.id).filter(Boolean);
  const missingChecks=expected.filter(id=>!ids.includes(id));
  const items=checks.map(c=>{
    const ok=typeof c.ok==='boolean'?c.ok:(String(c.status||'').toLowerCase()==='ok'||String(c.status||'').toLowerCase()==='pass');
    return item(c.id||'check',ok,c.detail||c.message||c.why||'');
  });
  if(checks.length!==6&&missingChecks.length===0)missingChecks.push('checks.count='+checks.length+' (expected 6)');
  if('ok' in obj&&obj.ok===false&&items.every(i=>i.ok)){items.push(item('overall',false,''));}
  const ok=missingChecks.length===0&&items.every(i=>i.ok);
  result.ok=ok;
  result.summary=ok?T.allOk:T.notOk+(missingChecks.length?' · '+T.missingChecks+': '+missingChecks.join(', '):'');
  result.items=items;result.missing=missingChecks;result.warnings=[];
  return result;
}
function validatePreflight(obj,result){
  result.kind=T.preflight;
  const checks=Array.isArray(obj.checks)?obj.checks:[];
  const expected=['python','pip','ensurepip','venv','uv','git','arqux_in_path','workspace_governed','workspace_guide','identity_resolution','launcher_resolved','serve_ready'];
  const ids=checks.map(c=>c&&c.id).filter(Boolean);
  const missingChecks=expected.filter(id=>!ids.includes(id));
  if(checks.length!==12&&missingChecks.length===0)missingChecks.push('checks.count='+checks.length+' (expected 12)');
  const items=checks.map(c=>{
    const statusRaw=c&&c.status!=null?String(c.status).toLowerCase():'';
    const ok=typeof c.ok==='boolean'?c.ok:statusRaw==='ok';
    let detail=c&&c.detail!=null?String(c.detail):'';
    if(!ok&&c&&c.remediation)detail+=(detail?' · ':'')+'remediation: '+c.remediation;
    return item(c.id||'check',ok,detail);
  });
  const missing=Array.isArray(obj.missing)?obj.missing.slice():checks.filter(c=>{
    const statusRaw=String(c.status||'').toLowerCase();return typeof c.ok==='boolean'?!c.ok:statusRaw!=='ok';
  }).map(c=>c.id);
  const warnings=[];
  if(obj.authorization_required===true)warnings.push('authorization_required=true (revisa remediation_plan antes de aplicar)');
  if(obj.next&&obj.next.command){
    items.push(item('next',true,String(obj.next.command)+(obj.next.why?' — '+obj.next.why:'')));
  }
  const ok=missing.length===0&&missingChecks.length===0&&items.every(i=>i.ok);
  result.ok=ok;
  result.summary=ok?T.allOk:(missing.length?T.missingChecks+': '+missing.join(', '):T.notOk);
  result.items=items;result.missing=missingChecks;result.warnings=warnings;
  return result;
}
const MARK=new WeakMap();
function renderValidation(result,container,raw){
  container.replaceChildren();
  const card=document.createElement('div');
  card.className='docs-result-card '+(result.ok?'pass':'fail');
  const verdict=document.createElement('p');verdict.className='docs-result-verdict';
  verdict.textContent=(result.ok?T.pass:T.fail)+(result.kind?' · '+result.kind:'');
  card.appendChild(verdict);
  if(result.summary){const p=document.createElement('p');p.className='docs-result-summary';p.textContent=result.summary;card.appendChild(p);}
  if(result.items&&result.items.length){
    const ul=document.createElement('ul');ul.className='docs-result-list';
    result.items.forEach(it=>{
      const li=document.createElement('li');
      const mark=document.createElement('span');mark.className='docs-result-mark '+(it.ok?'ok':'err');mark.textContent=it.ok?'✓':'✗';
      const body=document.createElement('span');body.textContent=it.id+(it.detail?' — '+it.detail:'');
      li.appendChild(mark);li.appendChild(body);ul.appendChild(li);
    });
    card.appendChild(ul);
  }
  ['missing','warnings'].forEach(key=>{
    if(!result[key]||!result[key].length)return;
    const group=document.createElement('div');group.className='docs-result-group';
    const h=document.createElement('strong');h.textContent=key==='missing'?T.missingChecks:T.warnings;
    group.appendChild(h);
    const ul=document.createElement('ul');result[key].forEach(v=>{const li=document.createElement('li');li.textContent=String(v);ul.appendChild(li);});
    group.appendChild(ul);card.appendChild(group);
  });
  container.appendChild(card);
  MARK.set(container,{result,raw});
}
function initValidator(){
  const section=document.getElementById('docs-validator');
  if(!section)return;
  const input=$('#docs-validator-input',section);
  const resultEl=$('[data-validator-result]',section);
  const runBtn=$('[data-validator-run]',section);
  const clearBtn=$('[data-validator-clear]',section);
  if(!input||!resultEl||!runBtn)return;
  function run(){
    const raw=input.value.trim();
    if(!raw){renderValidation({ok:false,kind:'',summary:T.empty,items:[],missing:[],warnings:[]},resultEl,raw);return;}
    let obj;
    try{obj=JSON.parse(raw);}catch(err){
      renderValidation({ok:false,kind:'',summary:T.badJson+err.message,items:[],missing:[],warnings:[]},resultEl,raw);return;
    }
    renderValidation(validatePayload(obj),resultEl,raw);
  }
  runBtn.addEventListener('click',run);
  if(clearBtn)clearBtn.addEventListener('click',()=>{input.value='';resultEl.replaceChildren();MARK.delete(resultEl);});
  input.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter')run();});
}
function initChecklists(){
  const lists=$$('[data-docs-checklist]');
  if(!lists.length)return;
  const KEY='arqux.docs.checklist.v1';
  let state={};
  try{const saved=JSON.parse(sessionStorage.getItem(KEY)||'{}');if(saved&&typeof saved==='object')state=saved;}catch(e){}
  function save(){try{sessionStorage.setItem(KEY,JSON.stringify(state));}catch(e){}}
  lists.forEach(list=>{
    const inputs=$$('input[type="checkbox"][data-checklist-item]',list);
    const status=$('[data-checklist-status]',list);
    const clear=$('[data-checklist-clear]',list);
    function updateStatus(){
      const count=inputs.filter(i=>i.checked).length;
      if(status)status.textContent=count+' / '+inputs.length+' '+T.completed;
    }
    inputs.forEach(inp=>{
      const id=inp.getAttribute('data-checklist-item');
      if(state[id])inp.checked=true;
      inp.addEventListener('change',()=>{state[id]=inp.checked;if(!inp.checked)delete state[id];save();updateStatus();});
    });
    if(clear)clear.addEventListener('click',()=>{
      inputs.forEach(inp=>{inp.checked=false;delete state[inp.getAttribute('data-checklist-item')];});
      save();updateStatus();
    });
    updateStatus();
  });
}
function escapeRegex(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');}
function initGlossary(){
  const dataEl=document.getElementById('docs-glossary-data');
  if(!dataEl)return;
  let terms;
  try{terms=JSON.parse(dataEl.textContent);}catch(e){return;}
  if(!Array.isArray(terms)||!terms.length)return;
  const root=$('.docs-body');
  if(!root)return;
  const skipTags=new Set(['A','CODE','PRE','BUTTON','H1','H2','H3','H4','H5','H6','SCRIPT','STYLE','TEXTAREA','INPUT','SELECT','SUMMARY']);
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
  const nodes=[];
  let n;
  while((n=walker.nextNode())){
    if(!n.nodeValue||!n.nodeValue.trim())continue;
    let p=n.parentElement,skip=false;
    while(p&&p!==root){
      if(skipTags.has(p.tagName)||p.classList.contains('gloss-term')||p.classList.contains('gloss-pop')||p.classList.contains('docs-exercise')){skip=true;break;}
      p=p.parentElement;
    }
    if(!skip)nodes.push(n);
  }
  const lowerLang=lang;
  const sorted=terms.slice().sort((a,b)=>String(b.term||'').length-String(a.term||'').length);
  const done=new Set();
  let activePop=null,activeBtn=null;
  function closePop(){
    if(activePop){activePop.classList.remove('open');}
    if(activeBtn){activeBtn.setAttribute('aria-expanded','false');}
    activePop=null;activeBtn=null;
  }
  document.addEventListener('keydown',e=>{if(e.key==='Escape')closePop();});
  document.addEventListener('click',e=>{
    if(!activeBtn)return;
    if(e.target.closest('.gloss-term')||e.target.closest('.gloss-pop'))return;
    closePop();
  });
  sorted.forEach(term=>{
    del:for(const node of nodes){
      if(done.has(term.key))break;
      if(!node.isConnected)continue;
      const text=node.nodeValue;
      const re=new RegExp('(^|[^\\p{L}\\p{N}_])('+escapeRegex(term.term)+')(?=$|[^\\p{L}\\p{N}_])','iu');
      const m=re.exec(text);
      if(!m)continue;
      const before=text.slice(0,m.index)+m[1];
      const matched=m[2];
      const after=text.slice(m.index+m[0].length);
      const frag=document.createDocumentFragment();
      if(before)frag.appendChild(document.createTextNode(before));
      const btn=document.createElement('button');
      btn.type='button';btn.className='gloss-term';btn.textContent=matched;
      btn.setAttribute('aria-expanded','false');btn.setAttribute('data-glossary-key',term.key);
      const popId='gloss-pop-'+term.key;
      btn.setAttribute('aria-controls',popId);
      btn.addEventListener('click',e=>{
        e.stopPropagation();
        const pop=document.getElementById(popId);
        if(!pop)return;
        if(activeBtn===btn&&pop.classList.contains('open')){closePop();return;}
        closePop();
        pop.classList.add('open');btn.setAttribute('aria-expanded','true');
        activeBtn=btn;activePop=pop;
      });
      frag.appendChild(btn);
      const pop=document.createElement('span');
      pop.className='gloss-pop';pop.id=popId;pop.setAttribute('role','tooltip');pop.textContent=term.definition;
      frag.appendChild(pop);
      if(after)frag.appendChild(document.createTextNode(after));
      node.parentNode.replaceChild(frag,node);
      done.add(term.key);
      break del;
    }
  });
}
function initResponsiveDetails(){
  if(window.matchMedia&&window.matchMedia('(max-width: 820px)').matches){
    $$('.docs-nav-details, .docs-toc-details').forEach(d=>{d.open=false;});
  }
}
function init(){
  initCopyButtons();
  initSearch();
  initBuilder();
  initValidator();
  initChecklists();
  initGlossary();
  initResponsiveDetails();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
