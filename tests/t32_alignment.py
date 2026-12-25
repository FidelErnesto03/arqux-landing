#!/usr/bin/env python3
"""Invariantes editoriales del portal (auditoría A05/A06/A07/A09).

Comprueba sin navegador:
- una descripción distinta por ruta;
- las páginas EN enlazan las versiones inglesas de los documentos raíz;
- el quickstart conserva los siete bloques y las dos variables de identidad;
- el registro de afirmaciones lleva evidencia fechada por ficha;
- el 404 usa el sistema visual vigente y enlaces vivos.

Requiere `python3 -m http.server 8137` en la raíz del portal para las
superficies del registro.
"""
import csv
import pathlib
import re
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8137"
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAIRS = list(csv.DictReader(open(ROOT / "tests/fixtures/rutas.csv", encoding="utf-8")))
ROOT_DOCS = ["ARCHITECTURE", "EVIDENCE", "SECURITY", "THREAT_MODEL", "CONTRIBUTING"]

total = failures = 0


def check(ok, label):
    global total, failures
    total += 1
    if not ok:
        failures += 1
        print(f"FAIL {label}")


def page(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def file_for(route):
    return "index.html" if route == "/" else ("es/index.html" if route == "/es/" else route.strip("/") + "/index.html")


def main():
    routes = [r[k] for r in PAIRS for k in ("EN", "ES")]

    # 1. descripciones únicas
    descs = {}
    for r in routes:
        s = page(ROOT / file_for(r))
        m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', s)
        descs[r] = m.group(1) if m else ""
    check(all(descs.values()), "every route has a description")
    check(len(set(descs.values())) == len(routes), f"distinct descriptions (got {len(set(descs.values()))})")

    # 2. idioma de los documentos raíz
    expected_en_docs = {
        "/workspace/": ["ARCHITECTURE"],
        "/verify/": ["EVIDENCE"],
    }
    reference_docs = ["/reference/root/architecture/", "/reference/root/evidence/", "/reference/root/security/", "/reference/root/threat_model/", "/reference/root/contributing/"]
    for r in routes:
        s = page(ROOT / file_for(r))
        if r.startswith("/es/"):
            for d in ROOT_DOCS:
                check(f"docs/en/root/{d}.md" not in s, f"ES page {r} links an English doc ({d})")
        else:
            for d in ROOT_DOCS:
                check(f"master/{d}.md" not in s, f"EN page {r} links the Spanish root doc ({d})")
            if r == "/reference/":
                for route_doc in reference_docs:
                    check(f'href="{route_doc}"' in s, f"EN /reference/ links {route_doc} in-site")
            else:
                for d in expected_en_docs.get(r, []):
                    check(f"master/docs/en/root/{d}.md" in s, f"EN page {r} links docs/en/root/{d}")

    # 3. quickstart: cinco bloques y dos variables
    for path, word in (("start/index.html", "Set the agent’s identity"), ("es/empezar/index.html", "Define la identidad del agente")):
        s = page(ROOT / path)
        check(s.count("<section") == 7, f"{path}: seven step blocks (got {s.count('<section')})")
        check(word in s, f"{path}: identity block present")
        check("ARQUX_AGENT_ID" in s and "ARQUX_AGENT_ROLE" in s, f"{path}: both identity variables")
        check("checkout baa6fa1a" not in s, f"{path}: no pinned checkout")

    # 4. registro de afirmaciones con evidencia fechada
    reg = page(ROOT / "claims.yaml")
    claims = re.findall(r"  - claim_id: (\S+)(.*?)(?=\n  - claim_id:|\Z)", reg, re.S)
    check(len(claims) >= 8, f"registry has claims (got {len(claims)})")
    for cid, body in claims:
        for field in ("tested_sha", "tested_at", "command", "conditions", "result", "evidence_type"):
            check(re.search(rf"\b{field}:", body) is not None, f"{cid}: missing {field}")

    # 5. la página de error no hereda contexto de otra página
    err = page(ROOT / "404.html")
    check('class="language" href="/es/"' in err, "404 language switch points to the Spanish home")
    check("aria-current" not in err, "404 marks no section as the current page")
    check("assets/arqux-map/mapa.css" in err, "404 uses the current style system")
    check("assets/style.css" not in err, "404 does not load the legacy stylesheet")
    check('rel="canonical"' not in err, "404 is not canonicalised")


def surface_checks():
    reg = page(ROOT / "claims.yaml")
    for block in re.findall(r"surface: \[(.*?)\]", reg):
        for s in re.findall(r'"([^"]+)"', block):
            path = s.split("#")[0] or "/"
            try:
                with urllib.request.urlopen(BASE + path, timeout=5) as r:
                    check(r.status == 200, f"surface {s}")
            except urllib.error.HTTPError as e:
                check(False, f"surface {s} -> HTTP {e.code}")
            except Exception:
                check(False, f"surface {s} -> unreachable")


if __name__ == "__main__":
    main()
    surface_checks()
    print(f"TOTAL {total} FAILURES {failures}")
    sys.exit(1 if failures else 0)
