"""Comprueba las rutas del portal. Solo lee archivos, sin red ni dependencias.

Vendorizado del kit del 12-12 y actualizado: el quickstart tiene siete bloques
(instalacion, identidad, espacio, proyecto), en ese orden y con las dos variables
de identidad. Ejecutar: python3 tests/kit_verifier.py [raiz]"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin
import re,csv,sys
ROOT=Path(__file__).resolve().parent.parent   # raiz del portal
here=ROOT/'tests'/'fixtures'                   # rutas.csv y anclas.csv vendorizados
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT
domain='https://arqux.ai'
errors=[]
def check(ok,msg):
 if not ok: errors.append(msg)
class Page(HTMLParser):
 def __init__(self,s):
  super().__init__();self.tags=[];self.feed(s);self.close()
 def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
 def all(self,t):return [d for tag,d in self.tags if tag==t]
def disk(url):return root/url.strip('/')/('index.html' if url.endswith('/') else '')
def rows(name):
 with (here/name).open(encoding='utf8') as f:return list(csv.DictReader(f))
routes=rows('rutas.csv')
seen=set()
for row in routes:
 for lang,other in [('EN','ES'),('ES','EN')]:
  route=row[lang];f=disk(route)
  if not f.is_file():errors.append('Falta '+str(f));continue
  src=f.read_text(encoding='utf8');p=Page(src);seen.add(route)
  check([d.get('lang') for d in p.all('html')]==[lang.lower()],route+' idioma')
  for t in ['title','h1','main']:check(len(p.all(t))==1,route+' '+t)
  check('0.9.0rc3' not in src and 'chatgpt.site' not in src,route+' contenido anterior o de prueba')
  check('/docs/'+other.lower()+'/' not in src,route+' documento del otro idioma')
  links=p.all('link')
  check([a.get('href') for a in links if a.get('rel')=='canonical']==[domain+route],route+' canonical')
  alt={a.get('hreflang'):a.get('href') for a in links if a.get('rel')=='alternate'}
  for key in ['en','es','x-default']:check(alt.get(key)==domain+row['ES' if key=='es' else 'EN'],route+' hreflang '+key)
  check([d.get('href') for d in p.all('a') if 'language' in d.get('class','').split()]==[row[other]],route+' selector de idioma')
  ids=[d['id'] for _,d in p.tags if 'id' in d]
  check(len(ids)==len(set(ids)),route+' IDs duplicados')
  for tag,d in p.tags:
   for k in ('href','src'):
    if k not in d:continue
    h=d[k];u=urlsplit(urljoin(route,h))
    if u.netloc or u.scheme:continue
    check(bool(h) and h!='#' and disk(u.path).is_file(),route+' enlace local '+h)
    if u.fragment and u.path==route:check(u.fragment in ids,route+' ancla '+h)
   if 'aria-controls' in d:check(d['aria-controls'] in ids,route+' aria-controls')
  if route in ('/','/es/'):
   check(len([a for a in p.all('a') if 'data-scene' in a])==6,route+' seis tareas')
   check('workbench.png' in src and 'class="brandband"' in src,route+' portal y marca')
   check(('Retoma tu trabajo' if lang=='ES' else 'Pick up your work') in re.search('<h1>(.*?)</h1>',src)[1],route+' lema v5')
   check('autoplay' not in re.search('<video[^>]*>',src)[0],route+' video sin autoplay')
   check('data-video-toggle' in src and 'id="illustration-dialog"' in src,route+' controles de video e ilustracion')
  if route in ('/map/','/es/mapa/'):

   check(len([d for d in p.all('a') if any(c in d.get('class','').split() for c in ('tower','step','support'))])==9,route+' nueve entradas')
  if row['original']=='docs.html':check('/docs/'+lang.lower()+'/README.md' in src,route+' índice documental')
  if row['original']=='empezar.html':
   h2=[re.sub(r'<[^>]+>','',x) for x in re.findall(r'<h2>.*?</h2>',src)]
   esperado=['Do you already use an AI tool that can work with files on your computer?', 'Setup with a compatible agent','Install the framework','Set the agent’s identity','Create your workspace','Register a project','Connect your agent','Check where you’re working'] if lang=='EN' else ['¿Ya usas una herramienta de IA que puede trabajar con archivos en tu computadora?', 'Instalación con un agente compatible','Instala el framework','Define la identidad del agente','Crea tu espacio de trabajo','Registra un proyecto','Conecta tu agente','Comprueba dónde vas a trabajar']
   check(h2==esperado,route+' orden de los pasos')
   check(len(p.all('pre'))==7,route+' instalación: siete bloques')
   check('ARQUX_AGENT_ID' in src and 'ARQUX_AGENT_ROLE' in src,route+' variables de identidad')
expected_routes=len({row[k] for row in routes for k in ('EN','ES')})
check(len(seen)==expected_routes,'Se esperaban '+str(expected_routes)+' rutas únicas')
js=root/'assets/arqux-map/mapa.js'
check(js.is_file(),'Falta JS')
s=js.read_text(encoding='utf8') if js.is_file() else ''
legacy=rows('anclas.csv')
for row in legacy:
 h=row['origen'].split('#')[1]
 check(row['destino'] in seen and ('"'+h+'": "'+row['destino']+'"') in s,row['origen']+' sin regla para '+row['destino'])
css=root/'assets/arqux-map/mapa.css'
if css.is_file():
 for a in re.findall(r'url\(([^)]+)\)',css.read_text(encoding='utf8')):
  check((css.parent/a.strip(chr(34)+chr(39))).is_file(),'Falta recurso CSS '+a)
else:errors.append('Falta CSS')

import json
_manifest=json.loads((root/'assets/docs/docs-manifest.json').read_text(encoding='utf8'))
for _sr in _manifest['single']:
  _route=_sr['route'];_f=disk(_route)
  if not _f.is_file():
    errors.append('Falta '+str(_f));continue
  _src=_f.read_text(encoding='utf8');_p=Page(_src);seen.add(_route)
  check([d.get('lang') for d in _p.all('html')]==[_sr['lang']],_route+' idioma')
  for _t in ['title','h1','main']:check(len(_p.all(_t))==1,_route+' '+_t)
  check('noindex' in _src and 'data-pagefind-body' in _src and 'class="docs-sidebar"' in _src,_route+' marco docs')
  _links=_p.all('link')
  check([a.get('href') for a in _links if a.get('rel')=='canonical']==[domain+_route],_route+' canonical')
  check(not [a for a in _links if a.get('rel')=='alternate'],_route+' sin hreflang en doc solo idioma')
  _ids=[d['id'] for _,d in _p.tags if 'id' in d]
  check(len(_ids)==len(set(_ids)),_route+' IDs duplicados')
  for _tag,_d in _p.tags:
    for _k in ('href','src'):
      if _k not in _d:continue
      _h=_d[_k];_u=urlsplit(urljoin(_route,_h))
      if _u.netloc or _u.scheme:continue
      check(bool(_h) and _h!='#' and disk(_u.path).is_file(),_route+' enlace local '+_h)
      if _u.fragment and _u.path==_route:check(_u.fragment in _ids,_route+' ancla '+_h)
    if 'aria-controls' in _d:check(_d['aria-controls'] in _ids,_route+' aria-controls')

if errors:sys.exit('\n'.join(errors))
print('OK |',len(seen),'páginas |',len(legacy),'reglas de anclas | rutas locales, idiomas, metadatos y recursos básicos')
print('No evalúa la red, la traducción, el aspecto visual ni la ejecución en navegadores.')

