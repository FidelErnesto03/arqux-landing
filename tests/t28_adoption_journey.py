"""Browser regression for the new public information architecture (existing test server)."""
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8137'
checks=0
def ok(value,label):
    global checks
    assert value,label
    checks+=1
with sync_playwright() as pw:
    try:b=pw.chromium.launch(channel='chrome')
    except Exception:b=pw.chromium.launch()
    for es in (False,True):
        home='/es/' if es else '/'; ref='/es/referencia/' if es else '/reference/'; start='/es/empezar/' if es else '/start/'; trust='/es/confianza/' if es else '/trust/'
        for width in (1440,390,320):
            p=b.new_page(viewport={'width':width,'height':900},reduced_motion='reduce'); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto(BASE+home,wait_until='networkidle')
            ok(p.locator('.nav-top').count()==3,'primary navigation')
            p.locator('.home-closure__route--evidence').click()
            p.wait_for_url('**'+ref+'#responsibilities')
            ok(p.locator('#responsibilities').is_visible(),'responsibilities reachable')
            p.locator('#responsibilities summary').click();ok(p.locator('#responsibilities details').evaluate('(e)=>e.open'),'disclosure opens')
            p.locator('#responsibilities a[href$="#first-task"]').click()
            p.wait_for_url('**'+start+'#first-task');ok(p.locator('#first-task').is_visible(),'verified demonstration reachable')
            p.goto(BASE+start+'#handoff',wait_until='networkidle');ok(p.locator('#handoff').is_visible(),'handoff reachable')
            ok(p.locator('main > section').count()==5,'five sections')
            ok(p.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),'no horizontal overflow')
            ok(not errors,'no JS errors '+str(errors));p.close()
        for old,dest in [('intro',ref+'#responsibilities'),('trust',ref+'#responsibilities'),('evidence',start+'#first-task'),('limits',start+'#adoption-limits'),('continue',start+'#handoff')]:
            p=b.new_page();p.goto(BASE+trust+'#'+old);p.wait_for_url('**'+dest);ok(p.url.endswith(dest),'legacy redirect '+old);p.close()
        ctx=b.new_context(java_script_enabled=False);p=ctx.new_page();p.goto(BASE+trust+'#limits');ok(p.locator('a[href$="#adoption-limits"]').is_visible(),'legacy no-JS fallback');ctx.close()
    b.close()
print(f'PASS {checks} browser assertions')
