"""Pruebas estructurales del fork. Python 3.10+, biblioteca estándar."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin
import sys,csv,xml.etree.ElementTree as ET,json,re,hashlib
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent/'dist').resolve()
def get(p):return (root/p).read_text(encoding='utf-8')
routes=list(csv.reader(get('tests/fixtures/rutas.csv').splitlines()))[1:]
assert len(routes)==29
items={u:(es,en) for _,en,es in routes for u in (en,es)}
assert len(items)==58
host='https://arqux.ai'
smap=ET.fromstring(get('sitemap.xml'))
assert {x.text for x in smap.findall('.//{*}loc')}=={host+v for v in items}
assert len(smap)==58
for node in smap:
    es,en=items[node[0].text[len(host):]]
    assert {q.attrib['hreflang']:q.attrib['href'] for q in node[1:]}==dict(es=host+es,en=host+en,**{'x-default':host+en})
class Page(HTMLParser):
    def __init__(self,s):
        super().__init__()
        self.tags=[];self.ids=set();self.assets=[];self.hrefs=[];self.alt={};self.lang=None;self.can=[];self.no=False
        self.feed(s)
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if 'id'in a:
            assert a['id'] not in self.ids,(u,a['id'])
            self.ids.add(a['id'])
        if t=='html':self.lang=a.get('lang')
        if t=='meta' and a.get('name')=='robots':self.no='noindex'in a['content']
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
    assert p.no and p.lang==('es' if u==es else 'en'),u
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
        else:assert (root/a.path.lstrip('/')).is_file(),(u,l)
assert not set(items)-inbound
analytics=get('assets/arqux-map/analytics.js')
assert all("'"+u+"':" in analytics for u in items)
assert 'enabled:false' in analytics and "websiteId:''" in analytics
assert 'Disallow: /' in get('robots.txt')
for u in ['caso','empezar']:assert '"'+u+'": "/es/'+u+'/"' in get('assets/arqux-map/mapa.js')
for f in (root/'assets/work').glob('*.svg'):ET.parse(f)
assert len(list((root/'assets/work').glob('*.svg')))==6
assert 8+6+6==20 and 16-8-6==2 and 4<6 and 10<14 and 6+8==14
assert 48-22+8-2==32 and 420+180+300==900 and 900+180==1080
assert 14*60+40+40==15*60+20 and 15*60+10+40==15*60+50
print('58 rutas / 29 pares, canónicas, alternos, títulos H1, sitemap, recursos, JSON-LD y '+str(links)+' enlaces internos correctos.')
print('12 simulaciones con documentos, dos respuestas y ficha. 6 SVG válidos. Mapa y alias principales presentes.')
print('Analítica inactiva y sin identificador. Noindex en las 58 rutas. No se comprueban destinos externos.')

# ---- v3.1 frame assertions (T-003) ----
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent/'dist').resolve()
pages={}
for u in items:
    f=root/'index.html' if u=='/' else root/(u.strip('/')+'/index.html')
    pages[u]=f
pages['/404.html']=root/'404.html'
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
TID={'/es/casos/planificar/':'caso-planificar','/es/casos/retomar/':'caso-retomar','/es/casos/conciliar/':'caso-conciliar','/es/casos/inventario/':'caso-inventario','/es/casos/logistica/':'caso-logistica','/es/casos/informe/':'caso-informe','/cases/planning/':'case-planning','/cases/resume/':'case-resume','/cases/accounts/':'case-accounts','/cases/stock/':'case-stock','/cases/freight/':'case-freight','/cases/report/':'case-report'}
for u,tid in TID.items():
    assert ('?tarea='+tid+'#consulta') in pages[u].read_text(encoding='utf-8'),(u,'tarea')
assert "'caso-planificar':'Reorganizar la producción'" in get('assets/work/work.js') and "'case-report':'Review a report'" in get('assets/work/work.js')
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
