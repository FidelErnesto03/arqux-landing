# REVISION v6 — Documentación del portal ArqUX (BLP-002)

Implementación de las Fases 0–2 de la opción B de Hypatia en la rama aislada `release/v6`, creada desde `release/v5.1` (`7738c9b`). No se ha hecho push, merge a `main` ni publicación. `noindex`, `robots Disallow: /`, `bootstrap.md` y la analítica desactivada permanecen intactos.

## 1. Snapshot pinneado y fuente única

- Repo fuente: `https://github.com/FidelErnesto03/arqux`, commit `18abadec0f0546b91b5c1208ac6b517607900628` (2026-12-25).
- Lock: `fuente/docs-source.lock.json` (`arqux-landing-docs-lock/2`), con `source_path`, `lang`, `rel`, `slug`, `route`, `title`, `category`, `subcategory`, `doc_type`, `version`, `verified`, `sha256` y `paired` por archivo.
- Snapshot en `fuente/docs-source/`: **99 documentos Markdown** = 45 rutas emparejadas ES/EN (90 páginas) + 1 documento solo ES (`especificacion/secciones-cerebro-canon.md`) + 8 documentos raíz solo EN (`docs/en/root/**`, etiquetados como English only / Solo en inglés en el hub ES).
- Assets locales referenciados por el corpus (logo claro y oscuro) copiados a `fuente/docs-source/assets/brand/` y publicados en `/assets/docs/source/brand/`; sus sha256 quedan en el lock. No se han editado los Markdown fuente.
- `fuente/docs_tooling/mapping.json` generado desde el snapshot con las 6 categorías Diátaxis, orden, ruta, título y emparejamiento.
- `sync_docs_source.py`: soporta `--repo/--ref` (fetch remoto por commit), `--repo-dir` y `--check`; `--check` actual da `LOCK OK: 99 files, 2 assets, commit 18abadec0f05, sha256 match`. La ruta remota se probó contra GitHub (47 MD ES / 54 MD EN + assets).

## 2. Portal in-site

- Hub `/es/referencia/` y `/reference/` reconstruido por Diátaxis: Empezar, Guías, Referencia, Conceptos, Operación y seguridad, Contribuir; tarjetas con tipo, título, descripción, versión y verificación; enlaces a llms.txt, llms-full.txt, tema, caso, evaluación, empezar y agentes.
- Páginas de documento en `/es/referencia/<ruta>/` y `/reference/<ruta>/` dentro del marco v5.1 (nav exacta, hojas `mapa.css`/`funciones.css`/`work.css`, `brandsig`, `noindex`):
  - sidebar por categorías, TOC h2/h3 con anclas únicas, migas, anterior/siguiente, badge de tipo/versión/estado/verificado, “Ver en GitHub” al commit pinneado, enlace a “Ver en inglés/español” solo si es par y enlace `.md` crudo.
  - copiar código en cada `pre` (mejora progresiva con `docs.js`).
  - `canonical` propio en las 101 rutas; `hreflang` en/es/x-default solo en los 74 pares; 9 documentos de un solo idioma sin alternates. La cabecera de la documentación conserva el footer enlazado a `LICENSE` en el commit pinneado (0 enlaces `blob/master` o `tree/master` en docs/hub).
- Archivos crudos junto a cada ruta: `index.md` byte-idéntico al snapshot (sha256 verificado por `verificar.py`).
- `llms-full.txt`: corpus completo (99 documentos + cabecera con commit y fecha), `llms.txt` actualizado con hubs, `llms-full.txt` y `bootstrap.md`; `bootstrap.md` conserva el sha256 baseline `507747cc9ec13ca168d585524fec95e03baeb836d97f4b77fa4437502615ec10` y no existe `bootstrap.cortex`.
- `rutas.csv`: 74 pares (29 existentes + 45 de docs); `sitemap.xml`: 157 URLs (148 pares + 9 de un solo idioma); `analytics.js`: claves de las 101 rutas docs añadidas, `enabled:false` y `websiteId:''` intactos.
- `noindex,nofollow` presente en las 157 rutas; `robots.txt` mantiene `Disallow: /`.

## 3. Búsqueda local Pagefind 1.6.0

- Versión fijada en `docs_tooling/package.json` + `package-lock.json` y usada por el build (`pagefind@1.6.0`). Pagefind 1.6.0 no acepta `--config` en CLI; se documenta `docs_tooling/pagefind.yml` y se aplican sus equivalencias mediante flags (`--site`, `--output-subdir pagefind`).
- El índice vive en `out/pagefind/`; `data-pagefind-body` limita el índice a docs y hubs: **101 páginas** (en 54 / es 47), sin casos, ediciones, admin ni legales. `pagefind-entry.json` verificado por `verificar.py`.
- Modal propio en `assets/docs/docs.js` que carga la API local `/pagefind/pagefind.js` (sin PagefindUI, sin backdrop externo): apertura con botón y `Ctrl/Cmd+K`, foco en el input, resultados con título, extracto, categoría e idioma, navegación con flechas, `Enter` navega, `Esc` cierra y devuelve foco, sin peticiones externas. Fallback sin JS: hub y categorías navegables.

## 4. Componentes interactivos (vanilla JS)

- Constructor de comandos (`commands.json`, 14 comandos; sintaxis contrastada con el contrato documentado de arqux 1.1.0 y la salida real de la CLI instalada 1.0.2, que comparte el mismo esquema de contrato): selección de comando/opciones, explicación, efecto local esperado y comando copiable; no ejecuta nada.
- Validador local (`#docs-validator`): detecta `arqux connect --json` (schema_version, launcher con `serve`/stdio, workspace, identity, 6 requirements, verification.checks), `arqux connect --verify --json` y `arqux preflight --json` (12 checks y missing); valida en navegador con `JSON.parse`, renderizado con `textContent`, PASS/FAIL, campos/checks ausentes y siguiente acción; sin red ni eval.
- Glosario emergente (`glossary.json`, 15 términos ES/EN): términos enlazados como botones en el cuerpo de docs con popover accesible (`aria-expanded`, `aria-controls`, `Escape`, clic fuera) y glosario estático en el hub.
- Checklist de primera sesión (`checklist.json`, 6 pasos): bloque `h3` en el hub y bloque inline `div` con `h3` en `/es/empezar/` y `/start/` (sin alterar el orden de los 8 `h2` ni el contador de `<section>` de t32); estado en `sessionStorage` (`arqux.docs.checklist.v1`) y botón Reiniciar; sin cookies.
- Micro-ejercicios “Comprueba tu resultado” (`exercises.json`, 4 slugs: `tutorial/inicio-rapido`, `guias/primeros-pasos`, `guias/arranque-agente`, `guias/proyectar-agentes`), inyectados al final de la página con resultado esperado y errores frecuentes (8 bloques en ES/EN).
- `docs.css` usa los tokens D1 (sin hex fuera de la allowlist) y objetivos táctiles ≥44 px en controles principales; `prefers-reduced-motion` respetado por las tarjetas.

## 5. Validaciones ejecutadas

| Validación | Resultado |
|---|---|
| `python3 fuente/sync_docs_source.py --repo-dir <clone> --ref 18abadec…` y `--check` | `SNAPSHOT OK: 99 files, 2 assets…`; `LOCK OK: 99 files, 2 assets, sha256 match` |
| Build doble (`out` vs `out2`) | `build rc=0`; `diff -rq out out2` → **0 diferencias** |
| `python3 out/verificar.py out` | Verde: 148 rutas / 74 pares + 9 docs solo idioma; sitemap 157; v3.1 frame 158 páginas; v5/v5.1/bootstrap/agentes OK; `v6 docs: 99 docs + 2 hubs, raw md sha256, llms-full (101 docs), Pagefind 1.6.0 (en 54 / es 47), búsqueda local, raw/hreflang/single, privacidad y tokens OK.` |
| `python3 out/tests/kit_verifier.py out` | `OK | 157 páginas | 90 reglas de anclas | rutas locales, idiomas, metadatos y recursos básicos` (incluye checks extra para los 9 docs de un solo idioma) |
| `node --check out/assets/docs/docs.js` | exit 0 |
| `out/tests/docs_e2e.py` (Playwright, 375/1440 ES/EN + modo oscuro + búsqueda bilingüe) | `E2E TOTAL 234 FAILURES 0`; ver `docs/evidencia-v6/e2e-report.json` y las 16 capturas de `docs/evidencia-v6/` |
| Suite repo (servidor 8137) | `t30` 1246/0; `t31` 26/4 *(baseline obsoleto mapa embebido: 4 fallos idénticos en `7738c9b`)*; `t32` 941/0; `t33` 197/0; `validar_discurso` 1 error *(baseline 16/18, idéntico en `7738c9b`)*; `t34` 22/0; `t35` 82/0; `t36` timeout *(baseline obsoleto `nav.diagram`, documentado en REVISION-v5)* |
| Privacidad | 0 peticiones externas y 0 cookies en E2E; 0 enlaces `blob/master`/`tree/master` en docs/hubs; `analytics.js` `enabled:false`; `noindex` 157 rutas; `sessionStorage` solo checklist; `docs.js` sin `document.cookie`/`localStorage`/URLs externas |
| Bootstrap | `bootstrap.md` sha256 igual a baseline v5.1; sin `bootstrap.cortex` |

Métricas E2E (hub, LCP/CLS): `1440-es` 100 ms / 0.0002; `1440-en` 60 ms / 0.0093; `375-es` 56 ms / 0.0065; `375-en` 52 ms / 0.0064. Contraste AA verificado en el texto de entrada; controles principales ≥44 px; sin overflow horizontal en 375/1440. Los únicos mensajes de consola son el aviso previo del marco `Unexpected duplicate view-transition-name: bar` (no hay `pageerror`).

## 6. Evidencia y archivos entregados

- `docs/evidencia-v6/`: 16 capturas (`hub`, `doc`, `search`, `glossary`, `tools`, `nojs` a 375/1440 ES/EN) + `e2e-report.json`.
- `fuente/sync_docs_source.py`, `fuente/docs-source.lock.json`, `fuente/docs-source/**`, `fuente/docs_tooling/**`, `fuente/docs_build.py`, `fuente/docs_verify_patch.py`, `fuente/build.py` actualizado.
- Salidas nuevas/actualizadas en el sitio: `es/referencia/**`, `reference/**`, `assets/docs/**`, `pagefind/**`, `llms-full.txt`, `llms.txt`, `sitemap.xml`, `assets/arqux-map/analytics.js`, `tests/fixtures/rutas.csv`, `verificar.py`, `tests/kit_verifier.py`, `tests/t30_portal_kit.py`, `tests/t32_alignment.py`, `tests/t35_ediciones.py`, `tests/docs_e2e.py`, `es/empezar/index.html`, `start/index.html`.
- Paquete fuente: `patch/ArqUX-Landing-v6-src.tar.gz` (fuente, snapshot, tooling, assets y esta revisión).
- Commit en rama aislada `release/v6` (sin push, sin merge a `main`, sin publicación).

## 7. Límites y decisiones abiertas

- No se implementa Fase 3 (Starlight/Docusaurus/VitePress/SaaS), backend, cuentas ni analítica; los documentos traducidos/un solo idioma se etiquetan, no se traducen.
- La búsqueda Pagefind fusiona los índices ES/EN en el modal (ver §9): los resultados del otro idioma aparecen con su badge de idioma; el hub ES etiqueta English only los 8 documentos raíz que solo existen en inglés.
- El snapshot queda congelado en `18abadec0f05…`; actualizarlo exige re-ejecutar `sync_docs_source.py --ref <nuevo-sha> --repo-dir <clone>` y reconstruir (revisión de `especificacion/secciones-cerebro-canon.md` solo ES es la única diferencia de cobertura ES/EN).
- `base-31-clean` sigue siendo la plantilla base externa que espera `build.py`; el paquete fuente incluye `fuente/` completo.
- No se decide aquí la indexación pública (`noindex` sigue activo) ni el merge/publicación a `arqux.ai`.

## 8. Corrección posterior a auditoría: contraste del logo en modo oscuro

- Detectado en revisión del Arquitecto: el bloque `<picture>` del Markdown fuente incluye `<source media="(prefers-color-scheme: dark)">` con la variante `arqux-logo-primary-dark.svg`; como las páginas de documentación tienen fondo claro permanente, un sistema/navegador en modo oscuro seleccionaba el logo crema de fondo oscuro y perdía contraste.
- Corrección: `docs_build.py` descarta las etiquetas `<source>` con `prefers-color-scheme` al renderizar y conserva la variante de fondo claro `arqux-logo-primary-light.svg` en todas las páginas de documentos. `verificar.py` comprueba por página que no hay fuentes modo oscuro ni `<img>` con la variante dark; `docs_e2e.py` verifica con `color_scheme="dark"` que `currentSrc` es la variante clara y sigue sin peticiones externas. Evidencia actualizada en `docs/evidencia-v6/e2e-report.json` (234 checks, 0 fallos) y commit de corrección en `release/v6`.

## 9. Ajustes de hardening de Heimdall (F-02 y búsqueda bilingüe)

- **Búsqueda bilingüe:** el modal carga el índice Pagefind del idioma de la página y fusiona el otro idioma con `mergeIndex('/pagefind/./', {language: opuesto})` sobre el mismo bundle local (la ruta normalizada resuelve al mismo directorio `pagefind/`); los resultados de ES y EN se muestran juntos con badge de idioma, sin copias extra del índice ni peticiones externas. E2E añade 4 comprobaciones (ES/EN × 375/1440) de resultados en el otro idioma; total E2E 234/0.
- **F-02 (CSV de aceptación):** `tests/run.sh` crea un CSV temporal (`ARQUX_ACEPTACION_CSV`) a partir de `tests/aceptacion.csv` y lo elimina al terminar; `t34_bateria.py` (que reescribe la matriz al ejecutarse) y `validar_discurso.py --csv` respetan `ARQUX_ACEPTACION_CSV`. Ejecutar la suite en el worktree deja el árbol limpio; ejecuciones directas sin la variable conservan el comportamiento original. Precisión de atribución: el escritor que ensuciaba el worktree era `t34_bateria.py`, no `validar_discurso.py` sin `--csv`.
