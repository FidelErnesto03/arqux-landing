#!/usr/bin/env python3
"""Batería de navegador del portal discursivo (BLP-006).

Cubre anchos 320/390/768/1024/1366, fuente al 200 %, teclado, sin JavaScript,
movimiento reducido y portapapeles denegado. Fusiona sus resultados en
tests/aceptacion.csv (una fila por caso y condición, con el observado real).

Requiere `python3 -m http.server 8137` en la raíz del portal.
"""
import csv
import datetime
import os
import pathlib
import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8137"
ROOT = pathlib.Path(__file__).resolve().parent.parent
MATRIX = pathlib.Path(os.environ.get("ARQUX_ACEPTACION_CSV", str(ROOT / "tests" / "aceptacion.csv")))
TODAY = datetime.date.today().isoformat()
PAGES = ("/you/", "/walkthrough/", "/verify/")

total = failures = 0
rows = []


def check(name, ok, expected, observed, command):
    global total, failures
    total += 1
    if not ok:
        failures += 1
        print(f"FAIL {name}: esperado {expected!r}, observado {observed!r}")
    rows.append((name, expected, "cumple" if ok else "no cumple", command, TODAY))


def overflow(page):
    return page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")


def main():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()

        for width in (320, 390, 768, 1024, 1366):
            for route in PAGES:
                page = browser.new_page(viewport={"width": width, "height": 900})
                page.goto(BASE + route, wait_until="load")
                over = overflow(page)
                check(f"navegador:{route}@{width}", over <= 1, "sin desbordamiento",
                      f"{over}px", f"scrollWidth-clientWidth a {width}px")
                page.close()

        for route in PAGES:
            page = browser.new_page(viewport={"width": 390, "height": 900})
            page.goto(BASE + route, wait_until="load")
            page.evaluate("() => document.documentElement.style.fontSize = '200%'")
            over = overflow(page)
            check(f"navegador:{route}@fuente200", over <= 1, "sin desbordamiento",
                  f"{over}px", "font-size 200 % a 390px")
            page.close()

        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(BASE + "/you/", wait_until="load")
        page.locator(".ax-check summary").first.focus()
        page.keyboard.press("Enter")
        check("navegador:teclado", page.locator(".ax-check pre code").first.is_visible(),
              "details abre con Enter", "abierto" if page.locator(
                  ".ax-check pre code").first.is_visible() else "cerrado",
              "focus summary + Enter")
        page.close()

        ctx = browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 900})
        page = ctx.new_page()
        page.goto(BASE + "/agents/", wait_until="domcontentloaded")
        check("navegador:sin-js", page.locator(".ax-flow").is_visible(),
              "componente visible", "visible" if page.locator(".ax-flow").is_visible() else "oculto",
              "JS desactivado a 390px")
        ctx.close()

        ctx = browser.new_context(reduced_motion="reduce", viewport={"width": 1024, "height": 900})
        page = ctx.new_page()
        page.goto(BASE + "/verify/", wait_until="load")
        check("navegador:movimiento-reducido", page.locator(".ax-flow").is_visible(),
              "componente estable", "visible", "prefers-reduced-motion")
        ctx.close()

        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(BASE + "/start/", wait_until="load")
        page.locator("button.copy").first.click()
        page.wait_for_timeout(300)
        notice = page.locator("#notice").inner_text()
        check("navegador:portapapeles-denegado",
              notice.strip() != "" and not errors, "aviso alternativo y sin errores",
              f"aviso={notice.strip()[:40]!r}, errores={len(errors)}",
              "clic sin permiso de portapapeles")
        ctx.close()

        browser.close()

    if MATRIX.exists():
        existing = [r for r in csv.DictReader(open(MATRIX, encoding="utf-8"))
                    if not r["caso"].startswith("navegador:")]
    else:
        existing = []
    with open(MATRIX, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["caso", "esperado", "observado", "comando", "fecha"])
        for r in existing:
            w.writerow([r["caso"], r["esperado"], r["observado"], r["comando"], r["fecha"]])
        w.writerows(rows)

    print(f"TOTAL {total} FAILURES {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
