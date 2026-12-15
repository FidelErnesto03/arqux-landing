#!/usr/bin/env python3
"""Contrato del componente discursivo (BLP-001) y controlador de copia.

Cubre: hoja servida y enlazada, once clases del prototipo, tokens no
redefinidos, movimiento reducido, componente legible sin JavaScript sobre la
página de prueba, y copia real (botón, icono y etiqueta) en el quickstart.

Requiere `python3 -m http.server 8137` en la raíz del portal.
"""
import pathlib
import re
import sys
import urllib.error
import urllib.request

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8137"
ROOT = pathlib.Path(__file__).resolve().parent.parent
SHEET = ROOT / "assets" / "arqux-map" / "funciones.css"
JS = ROOT / "assets" / "arqux-map" / "mapa.js"
LEGACY = ROOT / "assets" / "app.js"
CLASSES = ["ax-flow", "ax-intro", "ax-ask", "ax-path", "ax-num", "ax-limit",
           "ax-check", "ax-refs", "ax-turn", "ax-related", "ax-next"]

total = failures = 0


def check(ok, label):
    global total, failures
    total += 1
    if not ok:
        failures += 1
        print(f"FAIL {label}")


def status(url):
    try:
        with urllib.request.urlopen(url, timeout=6) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def main():
    check(SHEET.exists(), "funciones.css exists")
    css = SHEET.read_text(encoding="utf-8")
    for name in CLASSES:
        check(re.search(r"\." + re.escape(name) + r"\b", css) is not None, f"class {name} defined")
    for token in ("--flow:", "--line:", "--ink:", "--blue:"):
        check(token not in css, f"token {token} not redefined")
    check("@media (prefers-reduced-motion: reduce)" in css, "reduced motion rule present")
    check(status(BASE + "/assets/arqux-map/funciones.css") == 200, "sheet served 200")

    for page in ("/start/", "/es/empezar/"):
        html = urllib.request.urlopen(BASE + page, timeout=6).read().decode("utf-8", "replace")
        check('href="/assets/arqux-map/funciones.css"' in html, f"sheet linked on {page}")
        check("assets/style.css" not in html, f"no second style system on {page}")

    js = JS.read_text(encoding="utf-8")
    check("button.copy, button.copy-btn" in js, "handler binds button.copy and .copy-btn")
    check("dataset.copy" in js, "handler reads dataset.copy")
    check(LEGACY.exists() and ".copy-btn" in LEGACY.read_text(encoding="utf-8"),
          "legacy .copy-btn block preserved in app.js")

    fichas = ["/you/", "/workspace/", "/agents/", "/define/", "/execute/", "/verify/",
              "/memory/", "/sessions/", "/projects/", "/es/tu/", "/es/espacio/",
              "/es/agentes/", "/es/definir/", "/es/ejecutar/", "/es/verificar/",
              "/es/memoria/", "/es/sesiones/", "/es/proyectos/"]
    scenes = ["/walkthrough/", "/walkthrough/handoff/", "/walkthrough/evidence/",
              "/es/caso/", "/es/caso/relevo/", "/es/caso/prueba/"]
    tables = 0
    for route in scenes:
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        tables += html.count("<table")
        check(html.count('class="ax-related"') == 1, f"one return block on {route}")
        block = re.search(r'<nav class="ax-related".*?</nav>', html, re.S)
        check(block is not None, f"return block is a nav on {route}")
        for href in re.findall(r'href="([^"]+)"', block.group(0)) if block else []:
            check(status(BASE + href) == 200, f"return target {href} from {route}")
    check(tables == 8, f"eight case tables (got {tables})")
    for route in fichas:
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        m = re.search(r'class="ax-turn" href="([^"]+)"', html)
        check(m is not None and status(BASE + m.group(1)) == 200, f"case link from {route}")

    reg = (ROOT / "claims.yaml").read_text(encoding="utf-8")
    check(reg.count("examined_sources:") >= 9, "every claim records its examined sources")
    check("tracking: master" in reg, "link policy is master")
    for route in ("/start/", "/es/empezar/"):
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        check("arqux project status" in html, f"fifth step runs a status check on {route}")

    for route in [*fichas, *scenes, "/start/", "/es/empezar/"]:
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        check('href="/assets/arqux-map/funciones.css"' in html,
              f"component sheet linked on {route}")

    for route in [*fichas, *scenes, "/", "/es/", "/reference/", "/es/referencia/",
                  "/start/", "/es/empezar/", "/topics/", "/es/indice/", "/personal/",
                  "/es/personal/"]:
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        wrong = []
        for tag in re.findall(r'<a\b[^>]*aria-current="page"[^>]*>', html):
            href = re.search(r'href="([^"]+)"', tag)
            if href and href.group(1) != route:
                wrong.append(href.group(1))
        check(not wrong, f"aria-current only on the current page ({route}): {wrong[:2]}")

    for route, bad in (("/start/", "separate download"), ("/es/empezar/", "descarga aparte"),
                       ("/memory/", "separate download"), ("/es/memoria/", "descarga aparte")):
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        check(bad not in html, f"no separate-download claim on {route}")
        check("arqux ui" in html, f"local interface documented with arqux ui on {route}")
    for route, word in (("/walkthrough/evidence/", "accepts the original file"),
                        ("/es/caso/prueba/", "acepta el archivo original")):
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        check(word in html, f"test scene states what it shows on {route}")
    for route in ("/start/", "/es/empezar/"):
        html = urllib.request.urlopen(BASE + route, timeout=6).read().decode("utf-8", "replace")
        desc = re.search(r'<meta name="description" content="([^"]*)"', html)
        check(desc and re.search(r"six steps|seis pasos", desc.group(1)) is not None,
              f"description counts the six steps on {route}")

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()

        ctx = browser.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(BASE + "/tests/fixtures/componente.html", wait_until="domcontentloaded")
        check(page.locator(".ax-flow").is_visible(), "component visible without JavaScript")
        check(page.eval_on_selector(".ax-flow", "e => getComputedStyle(e).display") == "grid",
              "ax-flow lays out as grid without JavaScript")
        check(page.locator("details.ax-check").count() == 1, "ax-check is a native details")
        page.locator(".ax-check summary").click()
        check(page.locator(".ax-check pre code").is_visible(), "details opens without JavaScript")
        check(page.locator(".ax-num").count() == 3, "three numbered steps")
        ctx.close()

        ctx = browser.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        for route in ("/you/", "/agents/", "/es/proyectos/"):
            page.goto(BASE + route, wait_until="domcontentloaded")
            check(page.locator(".ax-flow").is_visible(), f"component visible without JS on {route}")
            check(page.locator(".ax-ask").count() == 1, f"request block on {route} without JS")
        ctx.close()

        ctx = browser.new_context(reduced_motion="reduce", viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(BASE + "/tests/fixtures/componente.html", wait_until="load")
        check(page.locator(".ax-flow").is_visible(), "component visible with reduced motion")
        check(page.eval_on_selector(".ax-flow", "e => getComputedStyle(e).transitionDuration")
              in ("0s", ""), "reduced motion nulls transition")
        ctx.close()

        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        for route in scenes:
            page.goto(BASE + route, wait_until="load")
            display = page.eval_on_selector("nav.ax-related", "e => getComputedStyle(e).display")
            gap = page.eval_on_selector("nav.ax-related", "e => getComputedStyle(e).columnGap")
            deco = page.eval_on_selector("nav.ax-related a", "e => getComputedStyle(e).textDecorationLine")
            check(display == "flex", f"return block lays out as flex on {route} (got {display})")
            check(gap not in ("normal", "0px", ""), f"return links are separated on {route} (gap {gap})")
            check("underline" in deco, f"return links are underlined on {route} (got {deco})")
        ctx.close()

        for route, copied in (("/start/", "Copied"), ("/es/empezar/", "Copiados")):
            ctx = browser.new_context(permissions=["clipboard-read", "clipboard-write"],
                                      viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(BASE + route, wait_until="load")
            buttons = page.locator("button.copy")
            check(buttons.count() == 7, f"seven copy buttons on {route} (got {buttons.count()})")
            check(page.locator(".via-pane[data-via-pane='agente']").is_visible()
                  and not page.locator(".via-pane[data-via-pane='manual']").is_visible(),
                  f"selector opens on agent path on {route}")
            page.locator(".via-tab[data-via=manual]").click()
            check(page.locator(".via-pane[data-via-pane='manual']").is_visible()
                  and not page.locator(".via-pane[data-via-pane='agente']").is_visible(),
                  f"selector switches to manual path on {route}")
            page.locator(".via-tab[data-via=agente]").click()
            expected = page.locator("button.copy").first.locator("xpath=..").locator("code").inner_text()
            buttons.first.click()
            page.wait_for_timeout(250)
            check(page.evaluate("navigator.clipboard.readText()") == expected,
                  f"clipboard matches block on {route}")
            check(page.locator("#notice").inner_text().strip() != "", f"status announced on {route}")
            check(buttons.first.inner_text().strip() == copied, f"label confirms copy on {route}")
            page.wait_for_timeout(1900)
            check(buttons.first.inner_text().strip() in ("Copy", "Copiar"),
                  f"label restored on {route}")
            page.locator("button.copy svg").first.click()
            page.wait_for_timeout(250)
            check(not errors, f"no page errors on {route}: {errors[:2]}")
            ctx.close()

        browser.close()

    print(f"TOTAL {total} FAILURES {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
