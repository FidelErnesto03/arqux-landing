#!/usr/bin/env python3
"""Contrato del portal preliminar-c (nueva visión).

Comprueba, contra el servidor local, lo que el BLP-001 promete:
- las 34 rutas del kit responden 200;
- los 9 recursos viven aislados en /assets/arqux-map/;
- las 19 rutas conservadas siguen sirviendo;
- las 90 reglas de anclas apuntan a destinos existentes;
- los 17 pares declaran hreflang recíproco;
- el discurso no publica las cinco cadenas prohibidas.

Requiere `python3 -m http.server 8137` en la raíz del portal.
"""
import csv
import pathlib
import re
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8137"
ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = pathlib.Path(
    "/tmp/commandcode-1000/-home-vatrox-workspace/81f97853-a7c3-44ec-b7bb-8d2b319c153c/"
    "scratchpad/paquete-C/ArqUX-Portal/implementacion"
)

total = failures = 0


def check(ok, label):
    global total, failures
    total += 1
    if ok:
        return
    failures += 1
    print(f"FAIL {label}")


def status(path):
    try:
        with urllib.request.urlopen(BASE + path, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def body(path):
    try:
        with urllib.request.urlopen(BASE + path, timeout=5) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        return ""


def main():
    pairs = list(csv.DictReader(open(KIT / "rutas.csv", encoding="utf-8")))
    check(len(pairs) == 17, f"17 route pairs (got {len(pairs)})")

    for row in pairs:
        for lang in ("EN", "ES"):
            route = row[lang]
            check(status(route) == 200, f"route {lang} {route}")

    assets = [
        "/assets/arqux-map/mapa.css",
        "/assets/arqux-map/mapa.js",
        "/assets/arqux-map/marca.svg",
        "/assets/arqux-map/tu.webp",
        "/assets/arqux-map/espacio.webp",
        "/assets/arqux-map/agentes.webp",
        "/assets/arqux-map/inter-400.woff",
        "/assets/arqux-map/inter-700.woff",
        "/assets/arqux-map/Inter-OFL.txt",
    ]
    check(len(assets) == 9, "nine isolated assets listed")
    for a in assets:
        check(status(a) == 200, f"asset {a}")

    legacy = [
        "/404.html", "/brand/", "/codec-cortex/", "/community/", "/evidence.html",
        "/explore/", "/framework.html", "/how-it-works/", "/platform.html", "/trust/",
        "/es/brand/", "/es/codec-cortex/", "/es/como-funciona/", "/es/comunidad/",
        "/es/confianza/", "/es/evidence.html", "/es/explorar/", "/es/framework.html",
        "/es/platform.html",
    ]
    check(len(legacy) == 19, "nineteen conserved routes listed")
    for p in legacy:
        check(status(p) == 200, f"conserved {p}")

    rules = list(csv.DictReader(open(KIT / "anclas.csv", encoding="utf-8")))
    check(len(rules) == 90, f"90 anchor rules (got {len(rules)})")
    dests = sorted({r["destino"] for r in rules})
    for d in dests:
        check(status(d) == 200, f"anchor destination {d}")

    for row in pairs:
        en = body(row["EN"])
        es = body(row["ES"])
        check(
            f'<link rel="alternate" hreflang="es" href="' in en
            and 'hreflang="x-default"' in en,
            f"hreflang EN->ES on {row['EN']}",
        )
        check(
            'hreflang="en"' in es and 'hreflang="x-default"' in es,
            f"hreflang ES->EN on {row['ES']}",
        )

    forbidden = [
        "Architectural User Experience",
        "AI agent teams",
        "121 handlers",
        "141/141",
        "0.9.0rc3",
    ]
    pages = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts]
    for page in pages:
        text = page.read_text(encoding="utf-8", errors="replace")
        for needle in forbidden:
            check(
                needle.lower() not in text.lower(),
                f"forbidden string {needle!r} in {page.relative_to(ROOT)}",
            )

    hidden = [p for p in ROOT.rglob("*") if p.is_file()]
    leaks = [
        p.name
        for p in hidden
        if p.name.upper() in {"SHA256SUMS", "MANUAL-IMPLEMENTACION.md", "00-LEEME-AGENTE.md"}
    ]
    check(not leaks, f"kit internals not published (found {leaks})")

    print(f"TOTAL {total} FAILURES {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
