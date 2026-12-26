# Revisión v7 — Caso de desarrollo de software y migración de rutas

**BLP:** BLP-003 · **Ciclo:** CYCLE-08 · **Sesión:** SES014
**Rama:** `release/v7` (worktree `landing-v7`) · **Base:** `main` `fd00c8d288b4cfb2294a0cc0f08395efc3acd839`
**Fecha:** 2026-12-25

---

## 1. Resumen

El sexto caso de trabajo de la landing —«Operaciones multisede» / «Validar un informe»— se reemplazó por completo por un caso de **desarrollo de software**: la publicación de la versión `2.4.0` de una aplicación de reservas, con etiqueta `v2.4.0` → commit `e7b41d0`, CI #4821 verde sobre el commit anterior `9f3c2a1`, CI #4822 con 17/18 y la prueba de facturación pendiente, PR #148 aprobado solo por su autor, y CI #4823 18/18 tras la conversación con QA sin revisión independiente.

El cambio es integral en **imagen y discurso** ES/EN:

- Nuevas rutas canónicas `/es/casos/software/` y `/cases/software/`, IDs públicos `caso-software` / `case-software`.
- Nuevo diorama isométrico `assets/work/software.svg` (568×422) que sustituye a `report.svg` en las seis referencias.
- Portada (`data-scene="software"`), índice de casos, página del caso, ficha, etiquetas de tarea (`work.js`), `llms.txt`, `sitemap.xml`, `tests/fixtures/rutas.csv`, `analytics.js` y `claims.yaml` actualizados.
- El caso multisede se conserva **oculto** en `fuente/archivo/casos/operaciones-multisede/` (HTML ES/EN, `report.svg`, `README.md` con hashes y etiquetas históricas), fuera de `out/` y del repo publicado, para reutilización futura.
- Las URL antiguas `/es/casos/informe/` y `/cases/report/` son stubs de redirección `noindex` + refresh 0 + canonical nuevo, sin contenido del caso antiguo.
- Build determinista: sustituciones de rutas/redirects/home/índice/work.js/llms y de `rutas.csv`/`sitemap.xml`/`analytics.js`/`claims.yaml` aplicadas en `fuente/build.py` **antes** de `docs_build.generate()`.

Resultado verificado: **E2E Playwright 290/0** (incluye foco visible, teclado, contraste, áreas táctiles y `alt`), `verificar.py` verde, `kit_verifier.py` OK (157 páginas / 90 reglas), doble build `diff -r` = 0, 157 URLs en sitemap, 74 pares de rutas, 6 SVG válidos, 0 cadenas antiguas en superficies públicas y 2 stubs con `noindex` preservado en producción.

Fase 4 ejecutada con autorización expresa: merge fast-forward a `main`, push a `origin/main` (`790ac3a`) y verificación live 157/157 en `https://arqux.ai`; ver §12 y `docs/evidencia-produccion/caso-software-v7-live.json`.

---

## 2. Identidades y coordinación

| Identidad | Aporte |
|---|---|
| **Alfred** | Coordinación general, preparación de BLP-003 y ajustes tras revisiones; arbitraje de alcance y cierre. |
| **Jarvis** | Ejecución técnica: bootstrap, archivo oculto, integración en `build.py`, migración de registros, verificador, E2E, suite y build determinista. |
| **Sub-agentes** | Plantillas bilingües ES/EN del caso; diseño/validación del diorama `software.svg`; script E2E Playwright inicial. |
| **Seshat** | Documentación de entrega y acta de evidencia. |
| **Hypatia** | Revisión editorial independiente de coherencia y pedagogía (ver §8). |
| **Heimdall** | Auditoría independiente de CAs y verificación de solo lectura (ver §9). |

---

## 3. Bootstrap, baseline y archivo oculto

- `main = origin/main = fd00c8d288b4cfb2294a0cc0f08395efc3acd839`, árbol limpio.
- Fuente obtenida de `patch/ArqUX-Landing-v6-src.tar.gz` (`sha256 db6ec4a027e76b7acc681496cf6bc27496b6ce749539823eb67de25aaeb86910`) extraída en `<source-workdir>/fuente/`; `base-31-clean` externo (161 archivos).
- **Fix de bootstrap/robustez:** `fuente/build.py` ahora resuelve `src,out` con `Path.resolve()`, evitando que Pagefind falle cuando el build se invoca con rutas relativas desde `<source-workdir>` (`python3 -B fuente/build.py base-31-clean out`).
- Baseline: build 177 HTML; `verificar.py` OK; suite con baselines conocidos.
- **Archivo oculto** congelado desde `main` `fd00c8d` en `fuente/archivo/casos/operaciones-multisede/`:
  - `index_es.html` — sha256 `ef6e121e31174d83f579cb0f0b95cc4c4fe553259079ba4c4c2c55b0f85e3d21`
  - `index_en.html` — sha256 `9fdbc97448cc07f968bd570ff11801dd227a40641115b0e38b4b926766e587d8`
  - `report.svg` — sha256 `88a2099e740bc9dc71db2cd9d7d52fc5b659e3d2aaceb65eda8b0645c35e1782`
  - `README.md` — sha256 `fa645b58c9cb34c266992a3f5670ccb21be25be02fe4d62f73fee54378370d6c`; incluye rutas/IDs históricos, etiquetas antiguas de carta/portada/tarea y notas de restauración.
- El archivo no se copia a `out/` ni al repo `arqux-landing`; viaja solo en el paquete fuente.

---

## 4. Nuevo diorama `software.svg`

- `fuente/software.svg` — 26.127 bytes, sha256 `b6d58551a7b803d33ea9bda305013f0e850d315547ebc259ee8ea9f3e6df114c`.
- Vectorial puro, `viewBox="36 -28 568 422"`, sin `<text>`, sin imágenes raster, sin scripts ni referencias externas; XML válido; 6 SVG en `out/assets/work/`.
- Composición: editor/repositorio central, grafo de rama/commits, tarjeta de revisión con marcadores (uno pendiente), fila de comprobaciones con pendiente ámbar, paquete/etiqueta de versión y dos figuras de equipo, en la gramática isométrica y paleta de la serie.
- Vista previa en `docs/evidencia-caso-software/diorama-preview.png`; revisada visualmente junto al resto de capturas.

---

## 5. Contenido y contrato DOM

Hechos ficticios únicos (idénticos ES/EN y en todas las superficies):

| Dato | Valor |
|---|---|
| Versión | Aplicación de reservas, `2.4.0` |
| Etiqueta / commit | `v2.4.0` → `e7b41d0` |
| Commit anterior | `9f3c2a1` |
| CI #4821 | 18/18 en `9f3c2a1` |
| CI #4822 | 17/18 en `e7b41d0`; prueba de facturación pendiente (comprobación 18) |
| Revisión | PR #148 aprobada por su autor; falta revisión independiente |
| CI #4823 | 18/18 en `e7b41d0` tras conversación con QA |
| Regla | CI en el commit exacto de la etiqueta + prueba de facturación + revisión de persona distinta del autor |

Páginas nuevas:
- `/es/casos/software/` — `Revisar una entrega de software · ArqUX`; H1 `La nota dice que todo pasó. ¿Puedo publicar la versión 2.4.0?`; `wl` `Desarrollo de software / Equipo de producto`.
- `/cases/software/` — `Review a software release · ArqUX`; H1 `The release note says everything passed. Can I ship version 2.4.0?`; `wl` `Software development / Product team`.

Contrato conservado en ambas:
- `section.wcasehead`, `img.diorama` (`/assets/work/software.svg`, `alt=""`, 568×422), `p.casepub` (`?tarea=caso-software#consulta` / `?tarea=case-software#consulta`), `div.wdesk`.
- 3 `details.source`; 18 chips `01 ✓ … 17 ✓` + `<b>18 ?</b>` (último resaltado ámbar); 2 `data-pick` con reacciones `#response1` / `#response2`; `data-copy-brief`, `data-print`, `data-reset`, `data-jump`.
- Sin `<form>` ni scripts inline; enlaces a `/es/memoria/` y `/memory/`; secciones y enlaces inferiores iguales al caso anterior.

Plantillas finales tras H-01: `fuente/casos/software_es.html` (sha256 `128f46d7f11efc70b9bd6e97f6be4990e6d7759840fc53df7d47887ae2f75e62`) y `software_en.html` (sha256 `2b7ea3a6aeeb69bc5edadf040de2898cce868301e563f61c09e32ec4e945f2fe`).

---

## 6. Migración de rutas, build y consumidores

| Elemento | Antes | Después |
|---|---|---|
| Ruta ES | `/es/casos/informe/` | `/es/casos/software/` |
| Ruta EN | `/cases/report/` | `/cases/software/` |
| ID público | `caso-informe` / `case-report` | `caso-software` / `case-software` |
| Fila `rutas.csv` | `report.html,...` | `software.html,/cases/software/,/es/casos/software/` |
| Página en `analytics.js` | `report` | `software` |
| Imagen | `report.svg` (archivada) | `software.svg` |

- `fuente/build.py` genera las páginas nuevas desde las plantillas sobre el shell existente, actualiza title/description/OG/JSON-LD/canonical/hreflang/og:url y enlaces de idioma; reemplaza las páginas antiguas por stubs `noindex` + refresh 0 + canonical nuevo + enlace de respaldo.
- **Antes** de `docs_build.generate()` se aplican en el build: fila de `tests/fixtures/rutas.csv`, par de `<url>` y alternates en `sitemap.xml`, claves/página en `analytics.js`, surfaces en `claims.yaml`, línea de `llms.txt`, y los parches de home/índice/work.js/llms. `claims.yaml` se parchea en build porque `docs_build.py` no lo genera.
- Portada `/` y `/es/`: `data-scene="software"`, href a nueva ruta, imagen y etiqueta; índice: sexta carta con href nuevo, `wmeta` (`Desarrollo de software` / `Software development`), pregunta y resumen; `work.js`: claves `caso-software` / `case-software` (las antiguas se eliminan y se ignoran).
- `sitemap.xml` 157 URLs; `rutas.csv` 74 pares; 0 referencias antiguas en superficies públicas.

---

## 7. Verificación y evidencia

| Verificación | Resultado |
|---|---|
| Doble build determinista | `diff -r out out2` = 0 |
| Comparación `out` vs worktree público | 502 archivos, 0 missing, 0 diffs, 0 extra |
| `verificar.py .` (worktree) | OK — 148 rutas / 74 pares, 157 URLs, 0 noindex en rutas, stubs noindex, 6 SVG, BLP-003 assertions OK |
| `tests/kit_verifier.py .` | OK — 157 páginas / 90 reglas |
| Suite (`bash tests/run.sh kit`) | t30 **1256/0**, t32 **941/0**, t33 **197/0**, t34 **22/0**, t35 **82/0**, kit OK; baselines: t31 **26/4**, validar_discurso **16/18**, t36 timeout |
| `node --check assets/work/work.js` | OK |
| `python3 -m py_compile tests/case_software_e2e.py` | OK |
| E2E Playwright (`tests/case_software_e2e.py`) | **PASS 290 / FAIL 0**, ES/EN × 375/1440; 0 errores de consola, 0 requests externos; incluye 56 checks de accesibilidad (foco visible 3 px, Enter/Espacio, contraste 4,83–17,01, targets ≥44 px, `alt=""`) |
| Capturas y reporte | 28 PNG (home, casos, caso, propuesta, decision, brief, redirect × ES/EN × 375/1440) + `diorama-preview.png` + `e2e-report.json` saneado (0 rutas absolutas locales) + `verificacion.txt` |
| Producción | 148 rutas (ítems) sin `noindex`; 2 stubs antiguos con `noindex` (sin `noindex,nofollow`); 404 noindex; 157 `noindex,nofollow` retirados por build |
| Grep editorial | 0 cadenas antiguas en superficies públicas; 0 referencias a `/assets/work/report.svg` |
| Validador SVG | 6/6 XML válidos; `software.svg` 568×422, sin texto/externos |

Evidencia completa en `docs/evidencia-caso-software/`.

---

## 8. Revisión editorial — Hipatia

Revisión independiente sobre plantillas y páginas renderizadas ES/EN:

- **Paridad e integridad:** 1 H1, 6 H2, 3 fuentes, 18 chips (`01 ✓ … 17 ✓` y `18 ?`), 2 opciones y todos los IDs contractuales; hechos (`2.4.0`, `e7b41d0`, `9f3c2a1`, `#4821`, `#4822`, `#4823`, `17/18`, `PR #148`) presentes sin contradicciones en ES/EN.
- **Hallazgo H-01 (medio) — resuelto:** `CI`, `commit`, `etiqueta`, `PR` y `QA` se usaban sin glosa en lenguaje llano. Se añadieron glosas breves en introducción, fuentes, propuesta, conversación, opciones, decisión, tarjeta y metadatos (p. ej. «comprobaciones automáticas (CI)», «versión guardada del código (commit)», «propuesta de cambio (PR #148)», «responsable de calidad (QA)»). Revisión de cierre: glosas presentes en ambas páginas, paridad y hechos intactos.
- Sin marcas reales, sin placeholders y sin restos del caso anterior. Sin defectos bloqueantes.
- BLP §8 actualizada (MCP) para reflejar el texto final.

---

## 9. Auditoría independiente — Heimdall

Revisión de solo lectura sobre el commit `5729b28` y el paquete `sha256 2cf4a01e…`; el paquete se regeneró tras las correcciones (sha final en el sidecar).

**Verificado sin hallazgos:**
- Build reproducible desde el tar extraído: 0 archivos faltantes, 0 diferencias y 0 extras frente al worktree; `sha256sum -c` del paquete OK.
- Archivo oculto idéntico a `main` `fd00c8d` (`index_es`, `index_en`, `report.svg`) con `README.md`; ausente del repo publicado.
- Diff acotado a los archivos previstos; `main` y `origin/main` sin cambios; 0 cadenas antiguas en superficies públicas; 6 SVG válidos; stubs con `noindex` preservado; 157 URLs / 74 pares.
- BLP-003: 7/7 compuertas, 18 secciones, 3/3 PUML D1–D5, tareas conforme al avance.

**Hallazgos y resolución:**

| ID | Severidad | Hallazgo | Corrección aplicada |
|---|---|---|---|
| F-01 | Medio (verificación) | CA-10 no tenía checks explícitos de foco, teclado, contraste, áreas táctiles y `alt` en el E2E; la sonda confirmaba que la implementación sí cumplía | Se añadieron 56 checks de accesibilidad a `tests/case_software_e2e.py`; E2E **290/0** |
| F-02 | Bajo (privacidad) | `e2e-report.json` público incluía rutas absolutas locales y URL local | Reporte saneado: `root="."`, `base="local-ephemeral-http"`, `evidence_dir` relativo; 0 ocurrencias de `/home/`, `/tmp/` o `127.0.0.1` |
| F-03 | Bajo (documentación) | `verificacion.txt` y la revisión conservaban estados «pendiente» y el conteo E2E anterior | Documentación y evidencia actualizadas; commit y paquete de cierre registrados en `git log` y sidecar sha256 |

Sin hallazgos críticos de seguridad.

---

## 10. Frontera repo publicado / paquete fuente

- `arqux-landing` (`release/v7`) contiene: sitio generado, `tests/case_software_e2e.py`, `docs/REVISION-v7-caso-software.md`, `docs/evidencia-caso-software/`; **no** versiona `fuente/` ni el archivo oculto.
- El paquete fuente `patch/ArqUX-Landing-v7-src.tar.gz` contiene `fuente/` (plantillas, `case_software` en build, `software.svg`, build/verificar, `fuente/tests/case_software_e2e.py` y `fuente/archivo/casos/operaciones-multisede/`), `tests/case_software_e2e.py`, `docs/REVISION-v7-caso-software.md` y `docs/evidencia-caso-software/`. Su sha256 se informa en `ArqUX-Landing-v7-src.tar.gz.sha256`.
- Documentación histórica pública (`landing/docs/REVISION-v5.1.md`, `live-verification.json` anteriores) se conserva como registro fuera de las superficies del caso.

---

## 11. Límites, riesgos y próximos pasos

- **Publicado (Fase 4 autorizada):** `main = origin/main = 790ac3a484bc89fcd64933e7f27b8c7b373d691f`; GitHub Pages sirve las rutas nuevas y las redirecciones; verificación live 157/157 OK, 0 fallos (ver §12).
- **Fase 4 ejecutada:** publicación, verificación live (`--env production --live --report docs/evidencia-produccion/live-verification.json`) y comprobación de redirecciones antiguas `noindex`; el reporte activo quedó regenerado.
- **Exposición histórica residual:** `REVISION-v5.1.md` y los reportes históricos siguen siendo públicos en `/docs/` por GitHub Pages y mencionan el caso anterior; se documentan como registro histórico, no como superficies del caso.
- **Limitación estática:** las redirecciones son meta refresh 0 + canonical + `noindex` (GitHub Pages no permite 301 personalizados); es el patrón legacy existente del sitio.
- **Baselines no corregidos:** `t31` 26/4, `validar_discurso` 16/18 y `t36` timeout permanecen iguales al baseline `fd00c8d`.

---

## 12. Fase 4 — publicación y verificación live (ejecutada 2026-12-26)

- Merge fast-forward `release/v7` → `main` y push `origin/main`: `fd00c8d..790ac3a`.
- GitHub Pages sirve `https://arqux.ai/es/casos/software/` y `/cases/software/` (200, títulos y H1 nuevos); `software.svg` 200 (26.127 B); `report.svg` retirado.
- `python3 verificar.py . --env production --live --report docs/evidencia-produccion/live-verification.json`:
  `producción live: 157 URLs (157 OK), canonical 157/157, hreflang 157/157, meta/OG 157/157, robots meta ok 157/157, X-Robots-Tag presente=0 bloqueo=0, robots ok=True, sitemap remoto=157/157, agentes IA 11/11, discovery 6/6, fallos=0`.
- Redirecciones antiguas en vivo (`docs/evidencia-produccion/caso-software-v7-live.json`):
  `/es/casos/informe/` → `/es/casos/software/` y `/cases/report/` → `/cases/software/`: HTTP 200, `noindex` presente, `noindex,nofollow` ausente, refresh 0, canonical nuevo y contenido antiguo ausente.
- `sitemap.xml` remoto: 157 `<loc>`, nuevas rutas presentes y URL antiguas ausentes; el reporte activo `live-verification.json` contiene las 2 rutas nuevas y 0 antiguas.
- Evidencia de redirecciones: `docs/evidencia-produccion/caso-software-v7-live.json`.
