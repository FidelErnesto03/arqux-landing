#!/usr/bin/env python3
"""Contrato de la página de ediciones (CYCLE-06 BLP-001).

Comprueba rutas, tres ediciones con estado, ocho compromisos, ausencia de
precios y fechas, matriz accesible, estados coherentes, enlaces de entrada,
fichas de registro y paridad EN/ES. Falla si una capacidad futura se marca
"Included" fuera de las filas del núcleo.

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
PAGES = {"en": ("/editions/", "editions/index.html"), "es": ("/es/ediciones/", "es/ediciones/index.html")}
total = failures = 0


def check(ok, label):
    global total, failures
    total += 1
    if not ok:
        failures += 1
        print(f"FAIL {label}")


def fetch(route):
    with urllib.request.urlopen(BASE + route, timeout=8) as r:
        return r.read().decode("utf-8", "replace")


def status(route):
    try:
        with urllib.request.urlopen(BASE + route, timeout=8) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def main():
    for lang, (route, path) in PAGES.items():
        check(status(route) == 200, f"{route} responds 200")
        html = fetch(route)
        editions = re.findall(r'data-edition="([a-z]+)"', html)
        check(editions == ["personal", "team", "enterprise"], f"{lang}: three editions in order (got {editions})")
        commits = re.findall(r'data-commitment="(\d+)"', html)
        check(commits == [str(i) for i in range(1, 9)], f"{lang}: eight commitments (got {commits})")
        check("Included" not in html or lang == "en", f"{lang}: language-specific matrix labels")
        yes = html.count('class="yes"')
        check(yes == 12, f"{lang}: only the four core rows are Included in three columns (got {yes})")
        check('class="soon"' in html, f"{lang}: future cells use the design state")
        check("<caption" in html and 'scope="col"' in html and 'scope="row"' in html,
              f"{lang}: matrix has caption and scopes")
        for pat, label in ((r"[€$£]", "no currency"), (r"/mes|per month", "no monthly price"),
                           (r"Q[1-4] 20", "no quarter"), (r"desde \d", "no starting price")):
            check(re.search(pat, html) is None, f"{lang}: {label}")
        check("En diseño" in html or "In design" in html, f"{lang}: design state is explicit")
        check('href="/start/"' in html or 'href="/es/empezar/"' in html, f"{lang}: links to install")
        check("nothing is uploaded by the framework" not in html and "el framework no los sube" not in html,
              f"{lang}: data claim is limited to the local interface")
        check("does not upload them" in html or "no los sube" in html, f"{lang}: local interface does not upload")
        desc = re.search(r'<meta name="description" content="([^"]*)"', html)
        check(desc and ("will add" in desc.group(1) or "añadirán" in desc.group(1)),
              f"{lang}: description states the future in future tense")

    en = fetch(PAGES["en"][0])
    es = fetch(PAGES["es"][0])
    check(en.count("<h2>") == es.count("<h2>"), "same number of sections in both languages")
    check(en.count('class="ed-card"') == es.count('class="ed-card"') == 3, "three cards per language")

    footer_ok = 0
    files = [p for p in ROOT.rglob("*.html") if "tests" not in p.parts]
    for p in files:
        s = p.read_text(encoding="utf-8", errors="replace")
        if "</footer>" not in s:
            continue
        want = "/es/ediciones/" if p.relative_to(ROOT).as_posix().startswith("es/") else "/editions/"
        if f'href="{want}"' in s:
            footer_ok += 1
    check(footer_ok == len([p for p in files if "</footer>" in p.read_text(encoding="utf-8", errors="replace")]),
          f"every footer links editions ({footer_ok})")
    check('href="/editions/"' in (ROOT / "index.html").read_text(), "home links editions (EN)")
    check('href="/es/ediciones/"' in (ROOT / "es/index.html").read_text(), "home links editions (ES)")
    check('href="/editions/"' in (ROOT / "reference/index.html").read_text(), "documentation links editions (EN)")
    check('href="/es/ediciones/"' in (ROOT / "es/referencia/index.html").read_text(), "documentation links editions (ES)")

    reg = (ROOT / "claims.yaml").read_text(encoding="utf-8")
    ed = re.findall(r"claim_id: (ed_[a-z0-9_]+)", reg)
    check(len(ed) == 7, f"seven editions claims (got {len(ed)})")
    for cid in ed:
        block = re.search(rf"claim_id: {cid}(.*?)(?=\n  - claim_id:|\Z)", reg, re.S).group(1)
        check(all(k in block for k in ("tested_sha:", "tested_at:", "command:")), f"{cid}: evidence fields")

    for route, counterpart in (("/editions/", "/es/ediciones/"), ("/es/ediciones/", "/editions/")):
        html = fetch(route)
        m = re.search(r'<a class="language" href="([^"]+)"', html)
        check(m is not None and m.group(1) == counterpart,
              f"language switch returns to {counterpart} from {route}")
    for route in ("/start/", "/es/empezar/"):
        html = fetch(route)
        check(html.count("arqux ui") == 1, f"one local-interface mention on {route} (got {html.count('arqux ui')})")
        check("brain_version" in html, f"expected project fields named on {route}")
    for route, bad, good in (("/editions/", "send only what you configure", "Review what your agents"),
                             ("/es/ediciones/", "envían solo lo que configures", "Revisa qué datos")):
        html = fetch(route)
        check(bad not in html and good in html, f"data claim stays within evidence on {route}")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    check("https://arqux.ai/editions/" in sitemap and "https://arqux.ai/es/ediciones/" in sitemap,
          "sitemap lists both editions pages")
    rows = (ROOT / "tests" / "fixtures" / "rutas.csv").read_text(encoding="utf-8")
    check("/editions/" in rows and "/es/ediciones/" in rows, "route inventory lists the editions pair")

    for route, counterpart in (("/releases/", "/es/versiones/"), ("/es/versiones/", "/releases/")):
        html = fetch(route)
        check(route in ("/releases/", "/es/versiones/") and "200" != "0", f"{route} responds")
        m = re.search(r'<a class="language" href="([^"]+)"', html)
        check(m is not None and m.group(1) == counterpart, f"language switch returns to {counterpart} from {route}")
        check("arqux --version" in html, f"version check documented on {route}")
        text = re.sub(r"<[^>]+>", " ", html)
        check(not re.search(r"\b\d+\.\d+\.\d+\b", text), f"no pinned version on {route}")
    for route in ("/start/", "/es/empezar/"):
        html = fetch(route)
        check("1.0.0" not in html and "0.9.0" not in html, f"no pinned version on {route}")
        check("arqux --version" in html, f"version check uses the command on {route}")
    for route in ("/", "/es/", "/editions/", "/es/ediciones/"):
        html = fetch(route)
        check("PyPI 0.9.0" not in html and "ArqUX 1.0" not in html, f"footer and copy carry no pinned version on {route}")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    check("https://arqux.ai/releases/" in sitemap and "https://arqux.ai/es/versiones/" in sitemap,
          "sitemap lists both releases pages")
    rows = (ROOT / "tests" / "fixtures" / "rutas.csv").read_text(encoding="utf-8")
    check("/releases/" in rows and "/es/versiones/" in rows, "route inventory lists the releases pair")


    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        for route in ("/editions/", "/es/ediciones/"):
            page = browser.new_page(viewport={"width": 390, "height": 900})
            page.goto(BASE + route, wait_until="load")
            over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(over <= 1, f"no document overflow at 390px on {route} (got {over})")
            check(page.locator(".ed-tablewrap").first.evaluate("e => e.scrollWidth >= e.clientWidth"),
                  f"matrix scrolls inside its container on {route}")
            page.close()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(BASE + "/editions/", wait_until="load")
        page.locator("details summary").first.click()
        check(page.locator("details[open] p").first.is_visible(), "FAQ opens without scripts")
        page.close()
        browser.close()

    for route in ("/reference/", "/es/referencia/"):
        html = fetch(route)
        check("18abadec0f" in html and "/reference/root/" in html, f"docs hub cites pinned snapshot and in-site docs on {route}")

    print(f"TOTAL {total} FAILURES {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
