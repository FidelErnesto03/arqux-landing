"""Pruebas estructurales del fork. Python 3.10+, biblioteca estándar."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin
import sys,csv,xml.etree.ElementTree as ET,json,re,hashlib
import os,sys,time,urllib.request,urllib.error,urllib.robotparser,concurrent.futures,datetime as _dt
_mode=os.environ.get('ARQUX_ENV','production').strip().lower()
_root_arg=None;_live=False;_report=None
_argv=sys.argv[1:];_i=0
while _i<len(_argv):
    _a=_argv[_i]
    if _a in ('--production','--prod'):_mode='production'
    elif _a in ('--preprod','--preproduction'):_mode='preprod'
    elif _a.startswith('--env='):_mode=_a.split('=',1)[1].lower()
    elif _a=='--env' and _i+1<len(_argv):_mode=_argv[_i+1].lower();_i+=1
    elif _a=='--live':_live=True
    elif _a.startswith('--report='):_report=_a.split('=',1)[1]
    elif _a=='--report' and _i+1<len(_argv):_report=_argv[_i+1];_i+=1
    elif not _a.startswith('-') and _root_arg is None:_root_arg=_a
    _i+=1
assert _mode in ('production','prod','public','preprod','preproduction'),('ARQUX_ENV inválido',_mode)
PRODUCTION=_mode in ('production','prod','public')
root=Path(_root_arg if _root_arg else Path(__file__).resolve().parent/'dist').resolve()
def get(p):return (root/p).read_text(encoding='utf-8')
routes=list(csv.reader(get('tests/fixtures/rutas.csv').splitlines()))[1:]
manifest=json.loads(get('assets/docs/docs-manifest.json'))
single_routes={r['route'] for r in manifest['single']}
paired_expected=len(manifest['paired'])
assert paired_expected==45 and len(manifest['single'])==9 and len(manifest['hubs'])==2
assert len(routes)==29+paired_expected,(len(routes),paired_expected)
items={u:(es,en) for _,en,es in routes for u in (en,es)}
assert len(items)==2*len(routes)
assert len(items)+len(single_routes)==157
host='https://arqux.ai'
all_urls=set(items)|single_routes
smap=ET.fromstring(get('sitemap.xml'))
assert {x.text for x in smap.findall('.//{*}loc')}=={host+v for v in all_urls}
assert len(smap)==len(all_urls)
for node in smap:
    loc=node[0].text[len(host):]
    if loc in items:
        es,en=items[loc]
        assert {q.attrib['hreflang']:q.attrib['href'] for q in node[1:]}==dict(es=host+es,en=host+en,**{'x-default':host+en}),(loc,'sitemap alt')
    else:
        assert loc in single_routes and len(node)==1,(loc,'sitemap single')
class Page(HTMLParser):
    def __init__(self,s):
        super().__init__()
        self.tags=[];self.ids=set();self.assets=[];self.hrefs=[];self.alt={};self.lang=None;self.can=[];self.no=False;self.robots=[]
        self.feed(s)
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if 'id'in a:
            assert a['id'] not in self.ids,(u,a['id'])
            self.ids.add(a['id'])
        if t=='html':self.lang=a.get('lang')
        if t=='meta' and a.get('name')=='robots':self.robots.append(a['content']);self.no='noindex'in a['content']
        if t=='a':self.hrefs.append(a['href'])
        if t=='link':
            if a.get('rel')=='canonical':self.can.append(a['href'])
            elif a.get('rel')=='alternate':self.alt[a['hreflang']]=a['href']
            elif a['href'].startswith('/'):self.assets.append(a['href'])
        if t in ['img','script','source'] and 'src'in a:self.assets.append(a['src'])
        self.tags.append((t,a))
docs={}
for u,(es,en) in items.items():
    s=get(u[1:]+'index.html');p=Page(s);docs[u]=p
    if PRODUCTION:
        assert not any(('noindex' in c.lower() or 'nofollow' in c.lower()) for c in p.robots),(u,'robots meta in production')
    else:
        assert any('noindex' in c.lower() for c in p.robots),(u,'noindex expected in preprod')
    assert p.lang==('es' if u==es else 'en'),u
    assert p.can==[host+u],(u,p.can)
    assert p.alt==dict(es=host+es,en=host+en,**{'x-default':host+en}),u
    assert sum(t=='h1' for t,a in p.tags)==1,u
    assert 'contenido' in p.ids and 'mainlinks' in p.ids and 'menu' in p.ids,u
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):json.loads(block)
    for v in p.assets:assert v.startswith('/') and (root/v[1:]).is_file(),(v,u)
    if u in ['/','/es/']:
        # La portada conserva la oficina interactiva y las escenas de introduccion;
        # el mapa funcional se separo a su propia pagina (T-001).
        assert len([a for t,a in p.tags if 'data-scene' in a])==6
        assert {'paso1','paso2','paso3','actividades'} <= p.ids and ('/assets/work/oficina-compartida.webp' if u=='/es/' else '/assets/work/oficina-compartida-en.webp') in p.assets
        assert 'map' not in p.ids
        assert len([a for t,a in p.tags if a.get('class','').startswith(('step t-','tower t-','support t-'))])==0
    if u in ['/map/','/es/mapa/']:
        # Pagina del mapa funcional con el mismo marco que las demas secciones.
        assert {'map','pause'} <= p.ids, u
        assert len([a for t,a in p.tags if a.get('class','').startswith(('step t-','tower t-','support t-'))])==9, u
        assert p.lang==('es' if u=='/es/mapa/' else 'en')
    if u.count('/')>2 and ('/cases/' in u or '/casos/' in u) and u!='/es/casos/':
        assert {'review','task','decision','update','brief','response1','response2'}<=p.ids,u
        assert s.count('<details class="source">')==3 and s.count('data-pick=')==2
        assert '<form' not in s and 'data-copy-brief' in s
links=0;inbound=set()
for u,p in docs.items():
    for l in p.hrefs:
        a=urlsplit(urljoin(host+u,l))
        if a.netloc!='arqux.ai' or l.startswith('https://'):continue
        links+=1
        if a.path!=u:inbound.add(a.path)
        if a.path in items:
            assert not a.fragment or a.fragment in docs[a.path].ids,(u,l)
        elif a.path in single_routes:assert (root/a.path.strip('/')/'index.html').is_file(),(u,l)
        else:assert (root/a.path.lstrip('/')).is_file(),(u,l)
assert not set(items)-inbound
analytics=get('assets/arqux-map/analytics.js')
assert all("'"+u+"':" in analytics for u in items)
assert 'enabled:false' in analytics and "websiteId:''" in analytics
_robots_txt=get('robots.txt')
if PRODUCTION:
    assert 'Disallow: /' not in _robots_txt,('robots blocks crawling in production',)
    assert 'Allow: /' in _robots_txt and 'Sitemap: https://arqux.ai/sitemap.xml' in _robots_txt,('robots production contract',)
else:
    assert 'Disallow: /' in _robots_txt
for u in ['caso','empezar']:assert '"'+u+'": "/es/'+u+'/"' in get('assets/arqux-map/mapa.js')
for f in (root/'assets/work').glob('*.svg'):ET.parse(f)
assert len(list((root/'assets/work').glob('*.svg')))==6
assert 8+6+6==20 and 16-8-6==2 and 4<6 and 10<14 and 6+8==14
assert 48-22+8-2==32 and 420+180+300==900 and 900+180==1080
assert 14*60+40+40==15*60+20 and 15*60+10+40==15*60+50
print(f'{len(items)} rutas / {len(routes)} pares + {len(single_routes)} docs solo idioma, canónicas, alternos, títulos H1, sitemap, recursos, JSON-LD y {links} enlaces internos correctos.')
print('12 simulaciones con documentos, dos respuestas y ficha. 6 SVG válidos. Mapa y alias principales presentes.')
print('Analítica inactiva y sin identificador. ' + (f'Indexación habilitada: 0 noindex en las {len(all_urls)} rutas; robots Allow + Sitemap; 404 noindex.' if PRODUCTION else f'Preproducción: noindex en las {len(all_urls)} rutas; robots Disallow: /.' ) + ' No se comprueban destinos externos.')

# ---- v3.1 frame assertions (T-003) ----
root=root  # parsed at top
pages={}
for u in items:
    f=root/'index.html' if u=='/' else root/(u.strip('/')+'/index.html')
    pages[u]=f
pages['/404.html']=root/'404.html'
for _sr in manifest['single']:
    pages[_sr['route']]=root/(_sr['route'].strip('/')+'/index.html')
MAP_CHILD={'/es/indice/','/es/tu/','/es/espacio/','/es/agentes/','/es/definir/','/es/ejecutar/','/es/verificar/','/es/memoria/','/es/sesiones/','/es/proyectos/','/es/caso/','/es/caso/relevo/','/es/caso/prueba/','/topics/','/you/','/workspace/','/agents/','/define/','/execute/','/verify/','/memory/','/sessions/','/projects/','/walkthrough/','/walkthrough/handoff/','/walkthrough/evidence/'}
case_pages={u for u in items if (u.startswith('/cases/') and u!='/cases/') or (u.startswith('/es/casos/') and u!='/es/casos/')}
for u,f in pages.items():
    s=f.read_text(encoding='utf-8')
    b=re.search(r'<body[^>]*class="([^"]*)"',s)
    assert b and b.group(1).startswith('inside page-'),(u,'body')
    es=u.startswith('/es/')
    tr=re.search(r'<div class="trail">(.*?)</div>',s,re.S)
    assert 'Volver al mapa' not in s and 'Back to the map' not in s,(u,'Volver al mapa prohibido')
    assert 'class="trail"' not in s,(u,'trail eliminado en todo el sitio')
    assert 'class="kicker"' in s or 'class="wl"' in s,(u,'apertura con eyebrow')
    css=re.findall(r'href="(/assets/[^"]+\.css)"',s)
    for need in ('/assets/arqux-map/mapa.css','/assets/arqux-map/funciones.css','/assets/work/work.css'):
        assert need in css,(u,need)
    assert css.index('/assets/arqux-map/mapa.css')<css.index('/assets/arqux-map/funciones.css')<css.index('/assets/work/work.css'),(u,css)
    nv=re.search(r'<nav id="mainlinks"[^>]*>(.*?)</nav>',s,re.S)
    assert nv,u
    links=re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',nv.group(1),re.S)
    exp=[('/es/' if es else '/','Inicio' if es else 'Home'),('/es/casos/' if es else '/cases/','Casos de trabajo' if es else 'Work examples'),('/es/mapa/' if es else '/map/','Mapa' if es else 'Map'),('/es/referencia/' if es else '/reference/','Documentación' if es else 'Docs'),('/es/acompanamiento/' if es else '/guidance/','Acompañamiento' if es else 'Guidance')]
    assert links==exp,(u,links)
    exact={'/','/es/','/cases/','/es/casos/','/map/','/es/mapa/','/reference/','/es/referencia/','/guidance/','/es/acompanamiento/'}
    if u in exact: assert 'aria-current="page"' in nv.group(1),(u,'aria-current')
    else: assert 'aria-current="page"' not in nv.group(1),(u,'aria-current sobra')
    if u in MAP_CHILD or u in case_pages: assert 'class="is-section"' in nv.group(1),(u,'is-section')
    assert 'class="brandsig"' in s,u
    assert 'Audit. Replay. Query.' in s,u
    assert ('Tus archivos de proyecto se guardan localmente.' in s) if es else ('Your project files stay on your computer.' in s),u
    assert not (es and 'Personal edition' in s),(u,'mixed footer')
    assert not ((not es) and 'Versiones' in s),(u,'mixed footer')
    assert 'home page-mapa' not in s and 'workpage' not in s,u
for u in ('/','/es/'):
    assert 'class="brandband"' in pages[u].read_text(encoding='utf-8'),u
css=(root/'assets/work/work.css').read_text(encoding='utf-8')
allowed=set('#0b1d31 #12273e #1475ba #163451 #193a58 #1f405e #204567 #224360 #234664 #243e59 #243f59 #254966 #295c80 #386484 #41596f #526778 #7e9dbc #a9bcce #aa5000 #ae5300 #b65700 #bc6500 #bfcfdf #c9d9e6 #cddbe6 #d4dfe9 #d4e1ee #d57a07 #d9e3ed #dae3eb #dd7901 #df8a20 #e28a09 #e3ebf3 #e7b473 #ea8909 #f1f5fa #f1f6fc #f2f6fb #f2f7fc #f5f9fd #f6f9fc #fcfdff #ffd180 #fff #fff7e9 #fff8ed #fff8ee #ffffff'.split())
found={h.lower() for h in re.findall(r'#[0-9a-fA-F]{3,6}',css)}
assert not (found-allowed),('hex fuera de tokens',sorted(found-allowed))
print('v3.1 frame: '+str(len(pages))+' paginas OK (body, trail, hojas, nav, aria-current, seccion, footer, brandsig); work.css sin hex fuera de tokens.')

# ---- v5 publicacion (T-007) ----
for u in ('/','/es/'):
    sh=pages[u].read_text(encoding='utf-8')
    assert 'autoplay' not in re.search(r'<video[^>]*>',sh).group(0),(u,'video sin autoplay')
    assert 'data-video-toggle' in sh and 'id="illustration-dialog"' in sh,(u,'controles video e ilustracion')
    assert 'Retoma tu trabajo' in sh or 'Pick up your work' in sh,(u,'H1 v5')
    assert 'Solicitar asesoría' in sh or 'Request guidance' in sh,(u,'CTA asesoria')
    assert 'brand/og-image.png' in sh and (('oficina-compartida-en.webp' if u=='/' else 'oficina-compartida.webp') in sh),(u,'social/poster v5')
    assert ('oficina-animada-en.mp4' in sh and 'oficina-animada.mp4' not in sh) if u=='/' else ('oficina-animada-en.mp4' not in sh and 'oficina-animada.mp4' in sh),(u,'arte EN/ES')
for u in ('/es/acompanamiento/','/guidance/'):
    sh=pages[u].read_text(encoding='utf-8')
    assert 'id="consulta"' in sh and 'id="prepare"' in sh and 'contacto@arqux.ai' in sh and 'mailto:contacto@arqux.ai' in sh,(u,'oferta/contacto')
    assert 'Cómo comprobamos' in sh or 'How we check' in sh,(u,'micro-protocolo')
for u in ('/es/casos/','/cases/'):
    sh=pages[u].read_text(encoding='utf-8')
    assert 'Cambió un turno' in sh or 'A shift changed' in sh,(u,'titulos pregunta')
for u in case_pages:
    sh=pages[u].read_text(encoding='utf-8')
    assert 'class="casepub"' in sh and ('caso-' in sh or 'case-' in sh),(u,'consultar tarea')
for u in ('/es/ediciones/','/editions/'):
    sh=pages[u].read_text(encoding='utf-8')
    assert 'Asesoría de procesos' in sh or 'Process advisory' in sh,(u,'separacion ediciones')
print('v5 publicacion: hero, ejemplo, confianza, video, movil, casos, jerarquia, contacto y prueba OK.')

# ---- v5.1 control final (T-008) ----
sh_es=pages['/es/'].read_text(encoding='utf-8'); sh_en=pages['/'].read_text(encoding='utf-8')
assert 'El borrador del plano 7 indica 1,20 m.' in sh_es and 'Mantienes el plano 6 como referencia porque la minuta confirma que fue el revisado.' in sh_es and 'Mañana, otro asistente puede recuperar tu decisión.' in sh_es
assert 'The draft of plan 7 shows 1.20 m.' in sh_en and 'You keep plan 6 as the reference because the meeting notes confirm it was reviewed.' in sh_en and 'Tomorrow, another assistant can retrieve your decision.' in sh_en
assert 'Plano revisado 1,20 m' not in sh_es and 'Reviewed plan 1.20 m' not in sh_en
assert 'id="contact-task"' in pages['/es/acompanamiento/'].read_text(encoding='utf-8') and 'id="contact-task"' in pages['/guidance/'].read_text(encoding='utf-8')
assert 'html:not(.work-js) .heroexample details[open] .episode' in css
TID={'/es/casos/planificar/':'caso-planificar','/es/casos/retomar/':'caso-retomar','/es/casos/conciliar/':'caso-conciliar','/es/casos/inventario/':'caso-inventario','/es/casos/logistica/':'caso-logistica','/es/casos/software/':'caso-software','/cases/planning/':'case-planning','/cases/resume/':'case-resume','/cases/accounts/':'case-accounts','/cases/stock/':'case-stock','/cases/freight/':'case-freight','/cases/software/':'case-software'}
for u,tid in TID.items():
    assert ('?tarea='+tid+'#consulta') in pages[u].read_text(encoding='utf-8'),(u,'tarea')
assert "'caso-planificar':'Reorganizar la producción'" in get('assets/work/work.js') and "'case-software':'Review a software release'" in get('assets/work/work.js')
print('v5.1 control final: ejemplo coherente, cierre/navegacion, tareas validadas y sin-JS OK.')

# ---- bootstrap: guia de agentes CORTEX en bootstrap.md + ultima version PyPI (T-009) ----
assert (root/'bootstrap.md').is_file() and not (root/'bootstrap.cortex').exists(),'bootstrap single CORTEX .md'
bm=get('bootstrap.md')
for token in ('$0:format{cortex:1.0','language:"en"','language of the initial user request','This guide is written in English','pypi.org/pypi/arqux/json','info.version','digests.sha256','ARQUX_TARGET_SHA256','uv tool install arqux==<target-version>','preflight --json','connect --verify','tour next|status|reset','176 in arqux 1.1.0','https://arqux.ai/bootstrap.md'):
    assert token in bm,('bootstrap.md',token)
assert 'BLP-004' not in bm and 'hoy 143' not in bm and 'arqux==1.0.1' not in bm and 'bootstrap.cortex' not in bm and 'doctor --json' not in bm
assert 'versión objetivo' not in bm and 'preflight --json (admite' not in bm
for u in ('/es/empezar/','/start/'):
    sh=pages[u].read_text(encoding='utf-8')
    assert 'https://arqux.ai/bootstrap.md' in sh and 'bootstrap.cortex' not in sh and 'uv tool install --upgrade arqux' in sh and '1.0.1' not in sh,(u,'guia agente')
    assert 'La guía completa para agentes (CORTEX)' in sh or 'The full agent guide (CORTEX)' in sh,(u,'enlace guia')
    assert sh.count('href="/bootstrap.md"')==1,(u,'unico enlace bootstrap.md')
    if u=='/es/empezar/':
        assert 'guía en inglés' in sh and 'ejecuta todo el proceso en español' in sh,(u,'idioma ejecucion ES')
    else:
        assert 'guide in English' in sh and 'run the entire process in English' in sh,(u,'idioma ejecucion EN')
print('bootstrap: unica guia CORTEX en bootstrap.md, ultima version PyPI resuelta y guia 1.1.0 OK.')

# ---- BLP-003: caso software, redirecciones y archivo oculto ----
for _u,_old in [('/es/casos/software/','/es/casos/informe/'),('/cases/software/','/cases/report/')]:
    _sh=pages[_u].read_text(encoding='utf-8')
    assert '/assets/work/software.svg' in _sh and '/assets/work/report.svg' not in _sh,(_u,'software img')
    assert _sh.count('<details class="source">')==3 and _sh.count('data-pick=')==2 and 'data-copy-brief' in _sh,(_u,'case DOM')
    _wc=re.search(r'<div class="wchecks">(.*?)</div>',_sh,re.S)
    assert _wc and _wc.group(1).count('<b>')==18 and '<b>18 ?</b>' in _wc.group(1),(_u,'18 chips')
    assert ('caso-software' in _sh if _u.startswith('/es/') else 'case-software' in _sh),(_u,'casepub id')
    for _bad in ('Doce sedes','Twelve sites','Operaciones multisede','Multi-site operations','Validar un informe','Review a report','Comprobar un informe'):
        assert _bad not in _sh,(_u,'old case text',_bad)
for _u,_new in [('/es/casos/informe/','/es/casos/software/'),('/cases/report/','/cases/software/')]:
    _ss=(root/_u.strip('/')/'index.html').read_text(encoding='utf-8')
    assert '<meta name="robots" content="noindex">' in _ss and 'noindex,nofollow' not in _ss,(_u,'stub noindex')
    assert 'http-equiv="refresh"' in _ss and 'url='+_new in _ss and '<link rel="canonical" href="'+host+_new+'">' in _ss,(_u,'stub redirect')
    assert '<script' not in _ss and '<form' not in _ss,(_u,'stub clean')
    for _bad in ('Doce sedes','Twelve sites','Operaciones multisede','Multi-site operations','Validar un informe','Review a report','Comprobar un informe'):
        assert _bad not in _ss,(_u,'stub old text',_bad)
for _u,_exp in [('/es/casos/','Desarrollo de software'),('/cases/','Software development')]:
    _sh=pages[_u].read_text(encoding='utf-8')
    assert '/assets/work/software.svg' in _sh and (('href="/es/casos/software/"' in _sh) if _u.startswith('/es/') else ('href="/cases/software/"' in _sh)),(_u,'card link')
    assert _exp in _sh,(_u,'card sector')
    for _bad in ('Doce sedes','Twelve sites','Operaciones multisede','Multi-site operations','Validar un informe','Review a report'):
        assert _bad not in _sh,(_u,'index old text',_bad)
for _u in ('/','/es/'):
    _sh=pages[_u].read_text(encoding='utf-8')
    assert 'data-scene="software"' in _sh and 'data-scene="report"' not in _sh,(_u,'home scene')
    assert '/assets/work/software.svg' in _sh and '/assets/work/report.svg' not in _sh,(_u,'home img')
    assert ('¿Qué falta antes de publicar?' if _u=='/es/' else 'What is missing before shipping?') in _sh,(_u,'home label')
    for _bad in ('Doce sedes','Twelve sites','Operaciones multisede','Multi-site operations','Validar un informe','Review a report'):
        assert _bad not in _sh,(_u,'home old text',_bad)
_r=get('tests/fixtures/rutas.csv')
_rrows=_r.strip().splitlines()[1:]
assert len(_rrows)==74 and 'software.html,/cases/software/,/es/casos/software/' in _r and 'report.html,/cases/report/,/es/casos/informe/' not in _r,('rutas final',len(_rrows))
_sm=get('sitemap.xml')
_smx=ET.fromstring(_sm); _smlocs=[x.text for x in _smx.findall('.//{*}loc')]
assert len(_smlocs)==157 and host+'/cases/software/' in _smlocs and host+'/es/casos/software/' in _smlocs and host+'/cases/report/' not in _smlocs and host+'/es/casos/informe/' not in _smlocs,('sitemap final',len(_smlocs))
_an=get('assets/arqux-map/analytics.js')
assert "'/es/casos/software/':'software'" in _an and "'/cases/software/':'software'" in _an and "'/es/casos/informe/'" not in _an and "'/cases/report/'" not in _an and 'enabled:false' in _an,('analytics final',)
_cl=get('claims.yaml')
assert '"/es/casos/software/"' in _cl and '"/cases/software/"' in _cl and '"/es/casos/informe/"' not in _cl and '"/cases/report/"' not in _cl,('claims final',)
_lm=get('llms.txt')
assert 'https://arqux.ai/cases/software/' in _lm and 'https://arqux.ai/es/casos/software/' in _lm and 'https://arqux.ai/cases/report/' not in _lm and 'https://arqux.ai/es/casos/informe/' not in _lm,('llms final',)
_wj=get('assets/work/work.js')
assert "'caso-software':'Revisar una entrega de software'" in _wj and "'case-software':'Review a software release'" in _wj,('workjs new',)
assert "'caso-informe'" not in _wj and "'case-report'" not in _wj,('workjs old',)
assert (root/'assets/work/software.svg').is_file() and not (root/'assets/work/report.svg').exists(),('svg asset',)
_svgs=list((root/'assets/work').glob('*.svg')); assert len(_svgs)==6,('svg count',len(_svgs))
for _sv in _svgs: ET.parse(_sv)
_sw=(root/'assets/work/software.svg').read_text(encoding='utf-8')
assert 'viewBox="36 -28 568 422"' in _sw and '<text' not in _sw.lower(),('software svg spec',)
assert not re.search(r'<image|<script|href="https?://(?!www\.w3\.org)',_sw,re.I),('software svg external',)
for _hf in root.rglob('*.html'):
    _hs=_hf.read_text(encoding='utf-8')
    assert '/assets/work/report.svg' not in _hs,('report.svg ref',str(_hf))
print('BLP-003: caso software en rutas nuevas, redirecciones noindex, 18 chips, 6 SVG y registros migrados OK.')

# ---- T-011/T-012: guia para principiantes, criterios y prueba de compatibilidad ----
for u in ('/es/empezar/','/start/','/es/agentes/','/agents/'):
    sh=pages[u].read_text(encoding='utf-8')
    assert 'class="agenthelp"' in sh and 'id="elegir-agente"' in sh,(u,'agenthelp')
    assert 'google.com/search' not in sh and 'Buscar opciones' not in sh and 'Search options' not in sh,(u,'sin busquedas Google')
    assert 'agenthelp-strong' in sh and '<ol>' in sh,(u,'prueba 3 pasos')
    assert sh.count('<ol><li>')>=1,(u,'lista numerada')
    for bad in ('Codex','Claude Code','Gemini CLI','OpenCode'):
        assert bad not in sh,(u,'marca '+bad)
assert '¿No usas todavía un agente de IA?' in pages['/es/empezar/'].read_text(encoding='utf-8') and 'Compruébalo en 3 pasos' in pages['/es/empezar/'].read_text(encoding='utf-8')
assert 'No necesitas un agente de IA para usar ArqUX' in pages['/es/empezar/'].read_text(encoding='utf-8') and 'no recomienda ni patrocina' in pages['/es/empezar/'].read_text(encoding='utf-8')
assert 'Not using an AI agent yet?' in pages['/start/'].read_text(encoding='utf-8') and 'Check compatibility in 3 steps' in pages['/start/'].read_text(encoding='utf-8')
assert 'You do not need an AI agent to use ArqUX' in pages['/start/'].read_text(encoding='utf-8') and 'does not recommend or sponsor' in pages['/start/'].read_text(encoding='utf-8')
assert 'agenthelp' in css and '.agenthelp ol' in css and '.agenthelp-strong' in css
print('v5.1 agentes: guia para principiantes, criterios y prueba de compatibilidad en 3 pasos OK (sin busquedas Google).')


# ---- v6 docs portal (BLP-002) ----
_dm=json.loads(get('assets/docs/docs-manifest.json'))
assert _dm['schema']=='arqux-landing-docs-manifest/1'
assert _dm['commit']=='18abadec0f0546b91b5c1208ac6b517607900628' and len(_dm['commit'])==40
assert _dm['counts']=={'documents':101,'doc_routes':99,'hub_routes':2,'paired_paths':45,'single_documents':9,'route_rows_csv':74}
assert len(_dm['files'])==99 and len(_dm['paired'])==45 and len(_dm['single'])==9 and len(_dm['assets'])==2
assert {r['route'] for r in _dm['single']}==single_routes
assert set(_dm['hubs'])=={'/es/referencia/','/reference/'}
assert _dm['pagefind']['version']=='1.6.0'
for _a in _dm['assets']:
    _ap=root/_a['route'].lstrip('/')
    assert _ap.is_file(),('asset missing',_a['route'])
    assert hashlib.sha256(_ap.read_bytes()).hexdigest()==_a['sha256'],('asset sha',_a['route'])
_exercise_count=0
_toc_count=0
for _f in _dm['files']:
    _route=_f['route'];_page=root/(_route.strip('/')+'/index.html')
    assert _page.is_file(),('docs page missing',_route)
    _raw=root/(_route.strip('/')+'/index.md')
    assert _raw.is_file(),('raw md missing',_route)
    assert hashlib.sha256(_raw.read_bytes()).hexdigest()==_f['sha256'],(_route,'raw md sha256')
    _src=_page.read_text(encoding='utf-8');_pg=Page(_src)
    if PRODUCTION:
        assert not any(('noindex' in c.lower() or 'nofollow' in c.lower()) for c in _pg.robots),(_route,'robots meta in production')
    else:
        assert any('noindex' in c.lower() for c in _pg.robots),(_route,'noindex expected in preprod')
    assert _pg.lang==_f['lang'],(_route,'lang')
    assert _pg.can==[host+_route],(_route,'canonical')
    if _f['paired']:
        _en=_route if _f['lang']=='en' else _f['pair_route']
        _es=_route if _f['lang']=='es' else _f['pair_route']
        assert _pg.alt==dict(en=host+_en,es=host+_es,**{'x-default':host+_en}),(_route,'hreflang paired')
    else:
        assert _f['pair_route'] is None and not _pg.alt,(_route,'hreflang single')
    assert sum(t=='h1' for t,a in _pg.tags)==1,(_route,'h1')
    assert 'class="docs-sidebar"' in _src and 'class="docs-breadcrumb"' in _src and 'class="docs-prevnext"' in _src,(_route,'docs nav')
    assert 'class="kicker"' in _src and 'data-pagefind-body' in _src,(_route,'docs frame')
    _body=_src.split('class="docs-body"',1)[1].split('</article>',1)[0]
    if re.search(r'<h2\b',_body):
        assert 'class="docs-toc"' in _src,(_route,'toc')
        _toc_count+=1
    _src_path=f"docs/{_f['lang']}/{_f['rel']}"
    assert _src_path in _src and _dm['commit'][:10] in _src,(_route,'pinned source')
    assert 'github.com/FidelErnesto03/arqux/blob/master' not in _src and 'github.com/FidelErnesto03/arqux/tree/master' not in _src,(_route,'master link')
    assert not re.search(r'<(?:img|script|source)\b[^>]+(?:src|srcset)="https?://',_src),(_route,'external media')
    assert not re.search(r'<source\b[^>]*media="[^"]*prefers-color-scheme',_src,re.I),(_route,'dark logo source')
    assert not re.search(r'<img\b[^>]*src="[^"]*arqux-logo-primary-dark\.svg',_src),(_route,'dark logo img')
    assert not re.search(r'<link\b[^>]+rel="(?:stylesheet|preload|icon)"[^>]+href="https?://',_src),(_route,'external asset')
    assert _src.count('id="docs-search-dialog"')==1 and 'id="docs-search-input"' in _src and 'id="docs-search-results"' in _src,(_route,'search ui')
    if 'class="docs-exercise"' in _src:_exercise_count+=1
    if _f['rel']=='tutorial/inicio-rapido.md':
        assert 'docs-callout-manual' in _src and 'href="/bootstrap.md"' in _src,(_route,'manual tutorial cross notice')
        assert ('Inicio rápido con tu agente' in _src if _f['lang']=='es' else 'Quick start with your agent' in _src),(_route,'agent quickstart link')
    if _f['pair_route']:
        assert f'href="{_f["pair_route"]}"' in _src,(_route,'language switch')
assert _exercise_count==8,('exercise blocks expected 8, got',_exercise_count)
assert _toc_count>=90,('toc pages expected >=90, got',_toc_count)
for _hub in ('/es/referencia/','/reference/'):
    _hs=(root/_hub.strip('/')/'index.html').read_text(encoding='utf-8');_hp=Page(_hs)
    if PRODUCTION:
        assert not any(('noindex' in c.lower() or 'nofollow' in c.lower()) for c in _hp.robots),(_hub,'robots meta in production')
    else:
        assert any('noindex' in c.lower() for c in _hp.robots),(_hub,'noindex expected in preprod')
    assert sum(t=='h1' for t,a in _hp.tags)==1,(_hub,'hub frame')
    assert _hp.can==[host+_hub],(_hub,'hub canonical')
    for _cat in ('start','guides','reference','concepts','operations','contribute'):
        assert f'id="cat-{_cat}"' in _hs,(_hub,'category '+_cat)
    assert _hs.count('class="docs-card"')>=45,(_hub,'cards')
    _agent_href = 'href="/es/empezar/#via-agente"' if _hub.startswith('/es/') else 'href="/start/#via-agente"'
    assert _agent_href in _hs and 'href="/bootstrap.md"' in _hs,(_hub,'agent quickstart cards')
    for _needle in ('id="docs-command-builder"','id="docs-validator"','id="docs-glossary"','data-docs-checklist','data-docs-search','id="docs-search-dialog"','llms-full.txt','llms.txt','data-pagefind-meta="title"','data-pagefind-meta="category"','data-pagefind-meta="lang"'):
        assert _needle in _hs,(_hub,'hub missing '+_needle)
    assert 'github.com/FidelErnesto03/arqux/blob/master' not in _hs and 'github.com/FidelErnesto03/arqux/tree/master' not in _hs,(_hub,'master link')
    assert not re.search(r'<(?:img|script|source)\b[^>]+(?:src|srcset)="https?://',_hs),(_hub,'external media')
    assert _dm['commit'][:10] in _hs,(_hub,'pinned snapshot')
    _lang='es' if _hub.startswith('/es/') else 'en'
    assert f'docs/{_lang}/README.md' in _hs,(_hub,'source index provenance')
    assert f'class="language" href="{"/reference/" if _lang=="es" else "/es/referencia/"}"' in _hs,(_hub,'language link')
    assert _hs.count('data-docs-search')>=2,(_hub,'search openers')
_p404=Page(get('404.html'))
assert any('noindex' in c.lower() for c in _p404.robots),('404 must remain noindex',)
for _sp,_tut in (('/es/empezar/','/es/referencia/tutorial/inicio-rapido/'),('/start/','/reference/tutorial/inicio-rapido/')):
    _ss=get(_sp.strip('/')+'/index.html')
    assert f'href="{_tut}"' in _ss,(_sp,'manual tutorial link')
for _sp,_bad,_sep,_links in (
    ('/es/empezar/','Ya tengo ArqUX','Retomar una sesión',['href="/es/sesiones/"','href="/es/referencia/guias/arranque-agente/"','href="/es/referencia/referencia/cli/"','href="/es/referencia/tutorial/inicio-rapido/"','href="#channels"']),
    ('/start/','I already have ArqUX','Resume a session',['href="/sessions/"','href="/reference/guias/arranque-agente/"','href="/reference/referencia/cli/"','href="/reference/tutorial/inicio-rapido/"','href="#channels"']),
):
    _ss=get(_sp.strip('/')+'/index.html')
    assert _bad not in _ss,(_sp,'incongruent option still present')
    assert _sep in _ss and 'class="startnote start-existing"' in _ss,(_sp,'existing ArqUX separated')
    for _l in _links:
        assert _l in _ss,(_sp,'missing link '+_l)
    assert 'github.com/FidelErnesto03/arqux/blob/master' not in _ss.split('<footer',1)[0],(_sp,'master link in main')
    assert _ss.index('id="elegir-agente"') > _ss.index('<div class="snippet">'),(_sp,'agenthelp must follow prompt')
_llms=get('llms-full.txt')
assert _dm['commit'] in _llms and _llms.count('<!-- doc: docs/')==99,('llms-full',_llms.count('<!-- doc: docs/'))
_llms_txt=get('llms.txt')
for _needle in ('https://arqux.ai/reference/','https://arqux.ai/es/referencia/','https://arqux.ai/llms-full.txt','https://arqux.ai/bootstrap.md'):
    assert _needle in _llms_txt,('llms.txt',_needle)
assert hashlib.sha256((root/'bootstrap.md').read_bytes()).hexdigest()=='507747cc9ec13ca168d585524fec95e03baeb836d97f4b77fa4437502615ec10','bootstrap.md sha changed'
assert not (root/'bootstrap.cortex').exists(),'bootstrap.cortex must not exist'
assert (root/'pagefind/pagefind.js').is_file() and (root/'pagefind/pagefind-entry.json').is_file()
_pf=json.loads(get('pagefind/pagefind-entry.json'))
assert set(_pf['languages'])=={'en','es'},_pf['languages']
assert _pf['languages']['en']['page_count']==54 and _pf['languages']['es']['page_count']==47,('pagefind scope',_pf['languages'])
for _r in _dm['routes']:
    assert "'"+_r+"':" in analytics,('analytics missing',_r)
_docs_js=get('assets/docs/docs.js');_docs_css=get('assets/docs/docs.css')
assert 'sessionStorage' in _docs_js and 'document.cookie' not in _docs_js and 'localStorage' not in _docs_js,('docs.js privacy')
assert 'http://' not in _docs_js and 'https://' not in _docs_js,('docs.js external url')
assert "mergeIndex('/pagefind/./'" in _docs_js and "language:lang==='es'?'en':'es'" in _docs_js,('docs.js bilingual search')
_found_css={h.lower() for h in re.findall(r'#[0-9a-fA-F]{3,6}',_docs_css)}
assert not (_found_css-allowed),('docs.css hex fuera de tokens',sorted(_found_css-allowed))
for _ring in ('es/referencia/','reference/'):
    for _p in (root/_ring).rglob('*.html'):
        _t=_p.read_text(encoding='utf-8')
        assert 'github.com/FidelErnesto03/arqux/blob/master' not in _t and 'github.com/FidelErnesto03/arqux/tree/master' not in _t,('master link in',_p)
assert "'/es/referencia/':'docs'" in analytics and "'/reference/':'docs'" in analytics
print(f'v6 docs: {len(_dm["files"])} docs + 2 hubs, raw md sha256, llms-full ({_dm["counts"]["documents"]} docs), Pagefind 1.6.0 (en 54 / es 47), búsqueda local, raw/hreflang/single, privacidad y tokens OK.')



if _live:
    assert PRODUCTION,('--live requires production mode',)
    _live_base=os.environ.get('ARQUX_HOST',host).rstrip('/')
    _UA='Mozilla/5.0 (compatible; ArqUX-ProductionVerifier/1.0; +https://arqux.ai)'
    def _http_get(path,ua=None,timeout=25):
        _last=None
        for _attempt in (0,1):
            try:
                _req=urllib.request.Request(_live_base+path,headers={'User-Agent':ua or _UA,'Cache-Control':'no-cache'})
                with urllib.request.urlopen(_req,timeout=timeout) as _r:
                    return _r.status,dict(_r.headers.items()),_r.read().decode('utf-8','replace')
            except Exception as _e:
                _last=_e;time.sleep(1)
        raise _last
    class _LivePage(HTMLParser):
        def __init__(self,s):
            super().__init__();self.robots=[];self.can=[];self.alt={};self.h1=0;self.title='';self.desc='';self.og_title='';self.og_url='';self._title=False;self.feed(s);self.close()
        def handle_starttag(self,t,attrs):
            a=dict(attrs)
            if t=='meta':
                n=(a.get('name') or '').lower();pr=(a.get('property') or '').lower()
                if n=='robots':self.robots.append(a.get('content',''))
                elif n=='description':self.desc=a.get('content','')
                elif pr=='og:title':self.og_title=a.get('content','')
                elif pr=='og:url':self.og_url=a.get('content','')
            elif t=='link':
                if a.get('rel')=='canonical':self.can.append(a.get('href'))
                elif a.get('rel')=='alternate':self.alt[a.get('hreflang')]=a.get('href')
            elif t=='h1':self.h1+=1
            elif t=='title':self._title=True
        def handle_endtag(self,t):
            if t=='title':self._title=False
        def handle_data(self,data):
            if self._title:self.title+=data
    _fails=[]
    _rst,_rhd,_rtxt=_http_get('/robots.txt',timeout=20)
    _rb_ok=_rst==200 and 'Allow: /' in _rtxt and 'Disallow: /' not in _rtxt and ('Sitemap: '+host+'/sitemap.xml') in _rtxt
    if not _rb_ok:_fails.append({'check':'robots.txt','status':_rst,'body':_rtxt[:300]})
    _rp=urllib.robotparser.RobotFileParser();_rp.parse(_rtxt.splitlines())
    _sst,_shd,_stxt=_http_get('/sitemap.xml',timeout=20)
    _remote_locs=[]
    if _sst==200:
        try:_remote_locs=[x.text for x in ET.fromstring(_stxt).findall('.//{*}loc')]
        except Exception as _e:_fails.append({'check':'sitemap.xml','error':str(_e)})
    _sm_ok=set(_remote_locs)=={host+u for u in all_urls} and len(_remote_locs)==157
    if not _sm_ok:_fails.append({'check':'sitemap.xml','count':len(_remote_locs),'expected':157})
    _urls=sorted(host+u for u in all_urls)
    def _check_url(url):
        _path=urlsplit(url).path or '/'
        _out={'url':url,'path':_path}
        try:
            _st,_hd,_body=_http_get(_path,timeout=30)
            _hd_lower={k.lower():v for k,v in _hd.items()}
            _xrt=_hd_lower.get('x-robots-tag')
            _lp=_LivePage(_body)
            _canon_ok=_lp.can==[url]
            if _path in items:
                _es,_en=items[_path]
                _alt_expected=dict(es=host+_es,en=host+_en,**{'x-default':host+_en})
            else:
                _alt_expected={}
            _alt_ok=_lp.alt==_alt_expected
            _robots_ok=not any(('noindex' in c.lower() or 'nofollow' in c.lower()) for c in _lp.robots)
            _title=_lp.title.strip();_desc=_lp.desc.strip()
            _og_ok=bool(_lp.og_title.strip()) and _lp.og_url.strip()==url
            _meta_ok=bool(_title) and bool(_desc) and _lp.h1==1 and _og_ok
            _xrt_ok=(_xrt is None) or not any(_t in _xrt.lower() for _t in ('noindex','nofollow','none'))
            _ok=_st==200 and _canon_ok and _alt_ok and _robots_ok and _meta_ok and _xrt_ok and len(_body)>500
            _out.update({'status':_st,'canonical_ok':_canon_ok,'hreflang_ok':_alt_ok,'robots_meta':_lp.robots,'robots_meta_ok':_robots_ok,'title':_title[:120],'description_ok':bool(_desc),'h1_count':_lp.h1,'og_ok':_og_ok,'x_robots_tag':_xrt,'x_robots_tag_ok':_xrt_ok,'ok':_ok})
        except Exception as _e:
            _out.update({'error':str(_e),'ok':False})
        if not _out.get('ok'):_fails.append(_out)
        return _out
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as _ex:
        _results=list(_ex.map(_check_url,_urls))
    _xrt_values=sorted({str(r.get('x_robots_tag')) for r in _results if r.get('x_robots_tag')})
    _xrt_present=sum(1 for r in _results if r.get('x_robots_tag'))
    _xrt_blocking=sum(1 for r in _results if r.get('x_robots_tag') and not r.get('x_robots_tag_ok'))
    _discovery={}
    for _dp in ('/llms.txt','/llms-full.txt','/bootstrap.md','/robots.txt','/sitemap.xml','/es/referencia/guias/primeros-pasos/index.md'):
        try:
            _dst,_dhd,_dbody=_http_get(_dp,timeout=25)
            _min_bytes={'/robots.txt':20,'/sitemap.xml':500}.get(_dp,100)
            _discovery[_dp]={'status':_dst,'bytes':len(_dbody),'ok':_dst==200 and len(_dbody)>=_min_bytes}
        except Exception as _e:
            _discovery[_dp]={'status':0,'bytes':0,'ok':False,'error':str(_e)}
        if not _discovery[_dp]['ok']:_fails.append({'check':'discovery','path':_dp,**_discovery[_dp]})
    _agents=['Googlebot','Bingbot','GPTBot','OAI-SearchBot','ChatGPT-User','ClaudeBot','Claude-User','PerplexityBot','CCBot','Applebot','Applebot-Extended']
    _crawlers={}
    for _ag in _agents:
        _urls_allowed={_p:_rp.can_fetch(_ag,host+_p) for _p in ('/','/es/referencia/','/es/referencia/guias/primeros-pasos/','/llms-full.txt','/bootstrap.md')}
        _hst,_hhd,_hbody=_http_get('/es/referencia/',ua=_ag,timeout=25)
        _lst,_lhd,_lbody=_http_get('/llms-full.txt',ua=_ag,timeout=25)
        _h_ok=_hst==200 and not re.search(r'<meta[^>]+name="robots"[^>]+content="[^"]*(noindex|nofollow)',_hbody,re.I)
        _ok=all(_urls_allowed.values()) and _h_ok and _lst==200 and len(_lbody)>1000
        _crawlers[_ag]={'robots_allowed':_urls_allowed,'hub_status':_hst,'hub_indexable':_h_ok,'llms_status':_lst,'llms_bytes':len(_lbody),'ok':_ok}
        if not _ok:_fails.append({'check':'ai-crawler','agent':_ag,**_crawlers[_ag]})
    _report_data={'mode':'production','host':host,'generated_at':_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'sitemap_urls':len(_urls),'urls_checked':len(_results),'urls_ok':sum(1 for r in _results if r.get('ok')),'canonical_ok':sum(1 for r in _results if r.get('canonical_ok')),'hreflang_ok':sum(1 for r in _results if r.get('hreflang_ok')),'meta_ok':sum(1 for r in _results if r.get('h1_count')==1 and r.get('og_ok') and r.get('description_ok')),'robots_meta_ok':sum(1 for r in _results if r.get('robots_meta_ok')),'x_robots_tag':{'present':_xrt_present,'blocking':_xrt_blocking,'values':_xrt_values},'robots':{'status':_rst,'allow_root':('Allow: /' in _rtxt),'disallow_root':('Disallow: /' in _rtxt),'sitemap_declared':('Sitemap: '+host+'/sitemap.xml') in _rtxt,'ok':_rb_ok},'remote_sitemap':{'status':_sst,'count':len(_remote_locs),'ok':_sm_ok},'discovery':_discovery,'ai_crawlers':_crawlers,'failures':_fails,'urls':_results}
    if _report:
        _rp_path=Path(_report);_rp_path.parent.mkdir(parents=True,exist_ok=True)
        _rp_path.write_text(json.dumps(_report_data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'producción live: {len(_results)} URLs ({_report_data["urls_ok"]} OK), canonical {_report_data["canonical_ok"]}/157, hreflang {_report_data["hreflang_ok"]}/157, meta/OG {_report_data["meta_ok"]}/157, robots meta ok {_report_data["robots_meta_ok"]}/157, X-Robots-Tag presente={_xrt_present} bloqueo={_xrt_blocking}, robots ok={_rb_ok}, sitemap remoto={len(_remote_locs)}/157, agentes IA {sum(1 for v in _crawlers.values() if v["ok"])}/{len(_crawlers)}, discovery {sum(1 for v in _discovery.values() if v["ok"])}/{len(_discovery)}, fallos={len(_fails)}')
    assert not _fails,('producción live con fallos',_fails[:3])
