#!/usr/bin/env python3
"""Structural acceptance contract. Run at the portal repository root; no dependencies."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
import re
ROOT=Path(__file__).resolve().parent.parent
PROOF='390333913e0f071a89241187f36cc90289e7e043'
CORE='a0847d09347356efd9c8cf3dbebed80dfda60d02'
PAGES={'/':['top','failures','local','next'],'/es/':['top','failures','local','next'],'/reference/':['workflow','dimensions','artifacts','format','compatibility'],'/es/referencia/':['workflow','dimensions','artifacts','format','compatibility'],'/start/':['intro','channels','first-task','connect','handoff'],'/es/empezar/':['intro','channels','first-task','connect','handoff']}
class Doc(HTMLParser):
    def __init__(self,s):
        super().__init__(convert_charrefs=True); self.ids=[];self.links=[];self.sections=[];self.h1=0;self.navtop=[];self.canonical=[];self.feed(s)
    def handle_starttag(self,t,a):
        a=dict(a);i=a.get('id')
        if i:self.ids.append(i)
        if t=='section' and i:self.sections.append(i)
        if t=='h1':self.h1+=1
        if t=='a' and a.get('href') is not None:
            self.links.append(a['href'])
            if 'nav-top' in a.get('class','').split():self.navtop.append(a['href'])
        if t=='link' and a.get('rel')=='canonical':self.canonical.append(a.get('href'))
def f(route):return ROOT/route.lstrip('/')/'index.html'
docs={route:Doc(f(route).read_text(encoding='utf-8')) for route in PAGES}
checks=0
def ok(cond,label):
    global checks
    assert cond,label
    checks+=1
for route,d in docs.items():
    s=f(route).read_text(encoding='utf-8')
    ok(d.sections==PAGES[route],f'{route}: section order {d.sections}')
    ok(len(d.navtop)==3,f'{route}: three main links')
    ok(d.h1==1,f'{route}: single H1')
    ok(d.canonical==['https://arqux.ai'+route],f'{route}: canonical')
    ok(not any(urlsplit(h).path in ('/trust/','/es/confianza/') for h in d.links),f'{route}: no retired route links')
    ok('@CORE@' not in s and '@PROOF@' not in s,f'{route}: expanded pins')
    # New anchor destinations are checked independently of the historical anchors.
    for h in d.links:
        u=urlsplit(h)
        if u.scheme or u.netloc or not u.fragment:continue
        if u.fragment in ('responsibilities','work-contract','operational-view','adoption-limits','handoff','codec-proof'):
            target=u.path or route
            ok(target in docs and unquote(u.fragment) in docs[target].ids,f'{route}: valid new target {h}')
    for ident in ('responsibilities','work-contract','operational-view','adoption-limits','handoff','codec-proof'):
        ok(d.ids.count(ident)<=1,f'{route}: no duplicate {ident}')
for route in ('/start/','/es/empezar/'):
    s=f(route).read_text(encoding='utf-8');ok('git checkout '+PROOF in s,route+' original pinned install');ok('4340d832' in s,route+' historical evidence retained')
for route in ('/reference/','/es/referencia/'):
    s=f(route).read_text(encoding='utf-8');ok(CORE in s and 'indicators.*' in s,route+' current source provenance')
for route in ('/trust/','/es/confianza/'):
    s=f(route).read_text(encoding='utf-8');ok('noindex' in s and '/assets/legacy-trust.js' in s and not Doc(s).sections,route+' legacy only')
for route in ('/','/es/'):
    h=f(route).read_text(encoding='utf-8');ok('footer-glossary' in h,route+' footer glossary present')
for route in ('/evidence.html','/es/evidence.html'):
    s=(ROOT/route.lstrip('/')).read_text(encoding='utf-8');ok('#first-task' in s and '/trust/' not in s and '/confianza/' not in s,route+' migrated direct')
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
locs={x.text for x in ET.parse(ROOT/'sitemap.xml').findall('.//s:loc',ns)}
ok(locs=={'https://arqux.ai'+r for r in PAGES},'exact canonical sitemap')
s=(ROOT/'llms.txt').read_text(encoding='utf-8');ok(CORE in s and PROOF in s and '/trust/' not in s,'LLM source scope')
# cross-check: handlers/domains figures in HTML and llms.txt must match claims.yaml
cl=(ROOT/'claims.yaml').read_text(encoding='utf-8')
def claim(cid):
    m=re.search(r'- claim_id: '+cid+r'\n(.*?)(?=\n  - claim_id:|\n\Z)',cl,re.S)
    return m.group(1) if m else ''
insp=claim('arqux_handler_count_inspected'); pinned=claim('arqux_handler_count')
ok('121' in insp and '19' in insp,'claims.yaml records inspected 121/19')
ok('115' in pinned and '18' in pinned,'claims.yaml records proven 115/18')
ok('121' in s and '19' in s,'llms.txt cites the inspected figure')
for route in ('/reference/','/es/referencia/'):
    h=f(route).read_text(encoding='utf-8')
    ok('121' in h and '19' in h,route+' cites the inspected figure')
    ok('a0847d0' in h and ('not execution-certified' in h or 'inspeccionada en código' in h),route+' labels it as inspection')
ok(not re.search(r'115.{0,40}handlers',s) and not any(re.search(r'115.{0,40}handlers',f(r).read_text(encoding='utf-8')) for r in ('/reference/','/es/referencia/')),'no stale 115 count in live surfaces')
print(f'PASS {checks} structural assertions')
