"""Start and integrated evidence checks."""
import sys
from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:8137"; results=[]; failures=[]
def ok(n,c): results.append(("PASS " if c else "FAIL ")+n); failures.append(n) if not c else None
with sync_playwright() as pw:
    try: b=pw.chromium.launch(channel="chrome")
    except Exception: b=pw.chromium.launch()
    ctx=b.new_context(viewport={"width":1440,"height":900},permissions=["clipboard-read","clipboard-write"]); p=ctx.new_page()
    p.goto(BASE+"/start/",wait_until="networkidle")
    ok("channel cards",p.locator("#channels .trust-card").count()==2)
    ok("channel truth","PyPI" in p.locator("#channels").text_content() and "0.9.0" in p.locator("#channels").text_content() and "3903339" in p.locator("#channels").text_content())
    ok("first run cards removed",p.locator("#first").count()==0)
    ok("first task verified","4340d832" in p.locator("#first-task").text_content())
    ok("connect recipes",p.locator("#connect .connect-card").count()==3)
    p.locator(".copy-btn").nth(0).click(); p.wait_for_timeout(200)
    ok("source copy pinned commit","git checkout 390333913e0f071a89241187f36cc90289e7e043" in p.evaluate("navigator.clipboard.readText()"))
    ctx.close()
    p=b.new_page(viewport={"width":1440,"height":900}); p.goto(BASE+"/start/",wait_until="networkidle")
    order=p.evaluate("[...document.querySelectorAll('main > section')].map(s=>s.id).join(',')")
    ok("start order","intro,channels,first-task,connect,handoff"==order)
    ok("limits present",p.locator("#adoption-limits").count()==1)
    ok("handoff honestly labelled","Not yet verified" in p.locator("#handoff").text_content())
    p.goto(BASE+"/reference/",wait_until="networkidle")
    ok("responsibilities present",p.locator("#responsibilities").count()==1)
    ok("current source pin",p.locator("#operational-view a[href*='a0847d0']").count()>=2)
    b.close()
print("\n".join(results)); print("----"); print("TOTAL",len(results),"FAILURES",len(failures)); sys.exit(1 if failures else 0)
