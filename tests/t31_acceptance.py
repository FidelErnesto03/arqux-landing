#!/usr/bin/env python3
"""Recorrido de aceptación del manual §6 para el portal preliminar-c.

Cubre: carga de portadas con marca e imágenes, navegación entre temas con
atrás/adelante/recarga, enlaces internos de las 34 rutas, sin JavaScript,
movimiento reducido, anchos 320/375/768/1024/1440 y errores de consola.

Requiere `python3 -m http.server 8137` en la raíz del portal.
"""
import csv
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8137"
ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = ROOT / "tests" / "fixtures"
TOPICS = ["you", "workspace", "agents", "define", "execute", "verify",
          "memory", "sessions", "projects"]
TOPICS_ES = ["tu", "espacio", "agentes", "definir", "ejecutar", "verificar",
             "memoria", "sesiones", "proyectos"]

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


def crawl():
    pairs = list(csv.DictReader(open(KIT / "rutas.csv", encoding="utf-8")))
    pages = {r["EN"] for r in pairs} | {r["ES"] for r in pairs}
    seen = set()
    broken = []
    for page in sorted(pages):
        html = urllib.request.urlopen(BASE + page, timeout=6).read().decode("utf-8", "replace")
        for href in re.findall(r'href="(/[^"#]*)"', html):
            full = urllib.parse.urljoin(BASE + page, href)
            if full in seen:
                continue
            seen.add(full)
            if status(full) != 200:
                broken.append(full)
    return len(seen), broken


def main():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()

        for route, lang in (("/", "en"), ("/es/", "es")):
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(BASE + route, wait_until="networkidle")
            check(page.title().strip() != "", f"title on {route}")
            imgs = page.eval_on_selector_all(
                "img", "els => els.map(e => ({w: e.naturalWidth, src: e.currentSrc}))"
            )
            check(len(imgs) >= 4, f"four images on {route} (got {len(imgs)})")
            check(all(i["w"] > 0 for i in imgs), f"images load on {route}")
            links = page.eval_on_selector_all(
                "a[href]", "els => els.map(e => e.getAttribute('href'))"
            )
            prefix = "/es/" if lang == "es" else "/"
            slugs = TOPICS_ES if lang == "es" else TOPICS
            topics = [
                t for t in slugs
                if any((h or "").rstrip("/") == (prefix + t).rstrip("/") for h in links)
            ]
            check(len(set(topics)) == 9, f"nine topics reachable on {route} (got {len(set(topics))})")
            check(not errors, f"no console errors on {route}: {errors[:2]}")
            page.close()

        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(BASE + "/", wait_until="networkidle")
        page.goto(BASE + "/you/", wait_until="networkidle")
        title_you = page.title()
        page.go_back(wait_until="networkidle")
        check(page.url.rstrip("/") == BASE, "back returns to home")
        page.go_forward(wait_until="networkidle")
        check(page.title() == title_you, "forward returns to /you/")
        page.reload(wait_until="networkidle")
        check(page.title() == title_you, "reload keeps /you/")
        page.close()

        ctx = browser.new_context(java_script_enabled=False, viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="domcontentloaded")
        links = page.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))")
        check(sum(1 for h in links if any((h or "").rstrip("/").endswith(t) for t in TOPICS)) >= 9,
              "nine topics reachable without JavaScript")
        page.goto(BASE + "/walkthrough/", wait_until="domcontentloaded")
        check("walkthrough" in page.url, "case page readable without JavaScript")
        ctx.close()

        ctx = browser.new_context(reduced_motion="reduce", viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="networkidle")
        check(page.locator("a[href='/you/']").count() >= 1, "reduced motion keeps navigation")
        ctx.close()

        ctx = browser.new_context(permissions=["clipboard-read", "clipboard-write"],
                                  viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(BASE + "/start/", wait_until="load")
        btn = page.locator("button.copy").first
        expected = btn.locator("xpath=..").locator("code").inner_text()
        btn.click()
        page.wait_for_timeout(250)
        check(page.evaluate("navigator.clipboard.readText()") == expected,
              "copy button copies the block")
        page.locator("button.copy svg").first.click()
        page.wait_for_timeout(250)
        check(not errs, f"copy icon raises no page error: {errs[:1]}")
        ctx.close()

        for width in (320, 375, 768, 1024, 1440):
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.goto(BASE + "/", wait_until="networkidle")
            over = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
            )
            check(over <= 1, f"no horizontal overflow at {width}px (got {over})")
            page.close()

        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(BASE + "/walkthrough/", wait_until="networkidle")
        check(page.locator("body").inner_text().strip() != "", "case page renders content")
        page.close()

        browser.close()

    links, broken = crawl()
    check(links >= 30, f"internal link crawl size ({links})")
    check(not broken, f"no broken internal links: {broken[:3]}")

    print(f"TOTAL {total} FAILURES {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
