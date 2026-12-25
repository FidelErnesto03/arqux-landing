#!/usr/bin/env python3
"""Validador estructural del portal discursivo (BLP-006).

Comprueba el contrato que el gate no tenía: rutas, idioma y paridad, canonical,
identificadores, componente por ficha, tablas del dominio, proceso, límite y
detalle, recorrido del caso, tablas y simulación de las escenas, cadenas
prohibidas y descripciones.

Uso: python3 tests/validar_discurso.py [--csv]
Requiere `python3 -m http.server 8137` en la raíz del portal.
Escribe tests/aceptacion.csv con el resultado observado de cada caso.
"""
import csv
import datetime
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8137"
ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
FICHAS = ["/you/", "/workspace/", "/agents/", "/define/", "/execute/", "/verify/",
          "/memory/", "/sessions/", "/projects/", "/es/tu/", "/es/espacio/",
          "/es/agentes/", "/es/definir/", "/es/ejecutar/", "/es/verificar/",
          "/es/memoria/", "/es/sesiones/", "/es/proyectos/"]
SCENES = ["/walkthrough/", "/walkthrough/handoff/", "/walkthrough/evidence/",
          "/es/caso/", "/es/caso/relevo/", "/es/caso/prueba/"]
FORBIDDEN = ["140 handlers", "132 handlers", "18 proyectos gobernados", "17%"]
TODAY = datetime.date.today().isoformat()

rows = []
errors = []


def fetch(route):
    with urllib.request.urlopen(BASE + route, timeout=8) as r:
        return r.read().decode("utf-8", "replace")


def check(case, ok, expected, observed, command):
    rows.append((case, expected, "cumple" if ok else "no cumple", command, TODAY))
    if not ok:
        errors.append(f"{case}: esperado {expected!r}, observado {observed!r}")
    return ok


def status(route):
    try:
        with urllib.request.urlopen(BASE + route, timeout=8) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def main():
    pairs = list(csv.DictReader(open(FIX / "rutas.csv", encoding="utf-8")))
    routes = [r["EN"] for r in pairs] + [r["ES"] for r in pairs]
    pages = {r: fetch(r) for r in routes}

    codes = {r: status(r) for r in routes}
    check("rutas", all(c == 200 for c in codes.values()), "34 rutas 200",
          f"{sum(c == 200 for c in codes.values())}/34", "urllib status de cada ruta")

    lang_ok = all(('lang="es"' if r.startswith("/es/") else 'lang="en"') in pages[r] for r in routes)
    check("idioma", lang_ok, "lang correcto por ruta",
          "correcto" if lang_ok else "incorrecto", "grep lang por ruta")

    pair_ok = True
    for row in pairs:
        en, es = row["EN"], row["ES"]
        pair_ok &= f'hreflang="es" href="https://arqux.ai{es}"' in pages[en]
        pair_ok &= f'hreflang="en" href="https://arqux.ai{en}"' in pages[es]
    check("paridad", pair_ok, "hreflang recíproco en 34 páginas",
          "recíproco" if pair_ok else "roto", "grep alternate en cada par")

    canon = [len(re.findall(r'<link rel="canonical"', pages[r])) for r in routes]
    canon_ok = all(n == 1 for n in canon) and all(
        f'<link rel="canonical" href="https://arqux.ai{r}"' in pages[r] for r in routes)
    check("canonical", canon_ok, "una etiqueta por página con su URL",
          f"{sum(n == 1 for n in canon)}/34", "grep canonical por ruta")

    dup = {}
    for r in routes:
        ids = re.findall(r'\bid="([^"]+)"', pages[r])
        dup[r] = len(ids) - len(set(ids))
    check("identificadores", all(v == 0 for v in dup.values()), "0 ids duplicados",
          f"{sum(v == 0 for v in dup.values())}/34 limpias", "conteo de id por página")

    fichas_ok, tables = True, 0
    for f in FICHAS:
        h = pages[f]
        tables += h.count("<table")
        fichas_ok &= all(h.count(f'ax-{c}') >= 1 for c in ("flow", "intro", "path", "ask"))
    check("fichas", fichas_ok and tables == 0, "18 con componente y 0 tablas",
          f"componente={'ok' if fichas_ok else 'falta'}, tablas={tables}", "grep ax- y table")

    process_ok = all(len(re.findall(r"<li>", pages[f])) == 3
                     and pages[f].count("ax-num") >= 3 for f in FICHAS)
    check("proceso", process_ok, "ol con tres li y ax-num por ficha",
          f"{sum(len(re.findall(r'<li>', pages[f])) == 3 for f in FICHAS)}/18", "conteo li y ax-num")

    detail_ok = all(pages[f].count("ax-limit") >= 1 and pages[f].count('class="ax-check"') == 1
                    and "<pre><code>" in pages[f] and pages[f].count('class="ax-refs"') >= 1
                    for f in FICHAS)
    check("detalle", detail_ok, "ax-limit, details.ax-check, pre code y ax-refs",
          f"{sum('ax-limit' in pages[f] and 'ax-check' in pages[f] for f in FICHAS)}/18",
          "grep por ficha")

    turn_ok, bad = True, []
    for f in FICHAS:
        m = re.search(r'class="ax-turn" href="([^"]+)"', pages[f])
        good = m is not None and status(m.group(1)) == 200
        turn_ok &= good
        if not good:
            bad.append(f)
    check("enlace-caso", turn_ok, "1 ax-turn por ficha con destino 200",
          "18/18" if turn_ok else f"fallan {bad[:3]}", "grep ax-turn y status")

    scene_tables = sum(pages[s].count("<table") for s in SCENES)
    nav_ok = sum(pages[s].count('class="ax-related"') == 1 for s in SCENES)
    scene_ok = nav_ok == 6 and scene_tables == 8
    check("escenas", scene_ok, "6 con nav.ax-related y 8 tablas",
          f"nav={nav_ok}/6, tablas={scene_tables}",
          "grep ax-related y table")

    sim_ok = (all("simul" in pages[s].lower() for s in SCENES)
              and "accepts the original file" in pages["/walkthrough/evidence/"]
              and "acepta el archivo original" in pages["/es/caso/prueba/"])
    check("simulacion", sim_ok, "etiqueta en las 6 y precisión en la comprobación",
          "presente" if sim_ok else "falta", "grep simul y la nota")

    traverse_ok = True
    for s in SCENES:
        block = re.search(r'<nav class="ax-related".*?</nav>', pages[s], re.S)
        for href in re.findall(r'href="([^"]+)"', block.group(0)) if block else []:
            traverse_ok &= status(href) == 200
    check("recorrido", traverse_ok, "destinos del regreso 200",
          "ok" if traverse_ok else "roto", "status de cada destino")

    found = [(s, p) for p in [*FICHAS, *SCENES] for s in FORBIDDEN if s.lower() in pages[p].lower()]
    check("discurso", not found, "0 cadenas prohibidas", f"{len(found)} apariciones",
          "grep de cifras refutadas")

    descs = {}
    for r in routes:
        m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', pages[r])
        descs[r] = m.group(1) if m else ""
    desc_ok = all(descs.values()) and len(set(descs.values())) == len(routes)
    check("descripciones", desc_ok, "34 descripciones distintas",
          f"{len(set(descs.values()))} distintas", "conteo de meta description")

    print(f"VALIDADOR {len(routes)} páginas · {len(FICHAS)} fichas · {len(SCENES)} escenas · "
          f"2 inicios · {len(rows)} comprobaciones · {len(errors)} errores")
    for e in errors:
        print("FAIL", e)

    if "--csv" in sys.argv:
        target = pathlib.Path(os.environ.get("ARQUX_ACEPTACION_CSV", str(ROOT / "tests" / "aceptacion.csv")))
        with open(target, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["caso", "esperado", "observado", "comando", "fecha"])
            w.writerows(rows)
        print(f"CSV {target} ({len(rows)} filas)")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
