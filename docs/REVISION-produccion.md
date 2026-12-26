# REVISION — Transición de arqux-landing a producción pública

Transición ejecutada sobre `main` el 2026-12-25. Commit de producción desplegado: `b54a1e7` (`feat(seo): transición de arqux-landing a producción pública indexable`) y commit posterior de evidencia. `noindex` de preproducción queda disponible mediante `ARQUX_ENV=preprod` sin afectar al estado publicado.

## 1. Cambios aplicados

- **Meta robots:** eliminada la etiqueta `<meta name="robots" content="noindex,nofollow">` de las **157 rutas públicas indexables** declaradas en `sitemap.xml`.
  - El **404** y los **18 redirects heredados** (páginas `meta refresh` no incluidas en el sitemap: `/brand/`, `/codec-cortex/`, `/community/`, `/explore/`, `/framework.html`, `/how-it-works/`, `/platform.html`, `/evidence.html`, `/trust/`, y sus equivalentes ES) conservan `noindex` por diseño para evitar contenido duplicado; no son páginas indexables del sitemap.
- **`robots.txt`:**
  ```
  User-agent: *
  Allow: /
  Sitemap: https://arqux.ai/sitemap.xml
  ```
- **`verificar.py` modo dual preproducción/producción:**
  - Selección por `ARQUX_ENV=production|preprod` (por defecto `production`) o `--env production|preprod` / `--production` / `--preprod`.
  - **Producción:** exige ausencia de `noindex`/`nofollow` en las 157 rutas, `robots.txt` con `Allow: /` y `Sitemap: https://arqux.ai/sitemap.xml`, sin `Disallow: /`, y 404 con `noindex`.
  - **Preproducción:** exige `noindex` en las rutas y `robots.txt` con `Disallow: /`; mantiene el comportamiento anterior de builds no publicados.
  - Nuevo modo live `--live` (solo producción) + `--report <ruta>`: obtiene `robots.txt` y `sitemap.xml` remotos, valida las **157 URLs** del sitemap (HTTP 200, canonical, hreflang, meta/OG, meta robots, `X-Robots-Tag`, tamaño y HTML), comprueba discovery (`llms.txt`, `llms-full.txt`, `bootstrap.md`, `robots.txt`, `sitemap.xml`, Markdown crudo) y accesibilidad real de buscadores y rastreadores de IA.
  - `tests/kit_verifier.py`: el check de marco de los documentos de un solo idioma deja de exigir `noindex` (lo valida `verificar.py` según el modo).
- **`build.py`:** modo `ARQUX_ENV` (`production` por defecto; `preprod` conserva `noindex` + `Disallow`). En producción elimina exactamente las 157 metas y escribe el `robots.txt` público; falla si el conteo no es 157.
- **Diseño, contenido, assets y Pagefind:** sin cambios. La comparación con `main` anterior da 157 HTML modificados únicamente por la eliminación de la meta robots; `assets/**` (54/54) y `pagefind/**` (129/129) son byte-idénticos; solo cambian además `robots.txt`, `verificar.py` y `tests/kit_verifier.py`. Build determinista doble en producción: `diff -rq` = 0.

## 2. Validación local

| Prueba | Resultado |
|---|---|
| Build producción | `entorno: production build v5 ok`; 157 metas retiradas; `exact_noindex=1` (solo 404); `noindex` total 19 (404 + 18 redirects); `sitemap_urls=157` |
| Build preproducción (`ARQUX_ENV=preprod`) | `entorno: preprod build v5 ok`; `exact_noindex=158`; `robots.txt` con `Disallow: /` |
| `verificar.py .` (producción) | Verde; `Indexación habilitada: 0 noindex en las 157 rutas; robots Allow + Sitemap; 404 noindex`; `v6 docs … OK` |
| `verificar.py . --env preprod` sobre salida de producción | Falla esperada: `('/', 'noindex expected in preprod')` |
| `verificar.py . --env production` sobre salida de preproducción | Falla esperada: `('/', 'robots meta in production')` |
| `verificar.py . --env preprod` sobre salida de preproducción | Verde |
| `kit_verifier.py` | `OK | 157 páginas | 90 reglas de anclas` |
| `node --check assets/docs/docs.js` | OK |
| E2E Playwright (`tests/docs_e2e.py`) | `E2E TOTAL 234 FAILURES 0` en producción (375/1440 ES/EN, modo oscuro, búsqueda bilingüe, sin peticiones externas/cookies) |
| Suite `tests/run.sh kit` | `t30 1246/0`, `t32 941/0`, `t33 197/0`, `t34 22/0`, `t35 82/0`, `kit_verifier OK`; baselines: `t31 26/4`, `t36 timeout`, `validar_discurso 16/18`; `tests/aceptacion.csv` intacto y sin temporales |

## 3. Evidencia en producción (`https://arqux.ai`)

Pages construyó `b54a1e7` (`status: built`, `2026-12-25T21:56:50Z`). Validación live ejecutada:

```
python3 verificar.py . --env production --live --report docs/evidencia-produccion/live-verification.json
producción live: 157 URLs (157 OK), canonical 157/157, hreflang 157/157, meta/OG 157/157,
robots meta ok 157/157, X-Robots-Tag presente=0 bloqueo=0, robots ok=True,
sitemap remoto=157/157, agentes IA 11/11, discovery 6/6, fallos=0
```

- **157/157 URLs del sitemap:** HTTP 200, canonical propio, hreflang correcto (74 pares = 148 rutas emparejadas y 9 docs de un solo idioma sin alternates), title/description/OG/h1 correctos, metadatos robots sin `noindex` ni `nofollow`.
- **`X-Robots-Tag`:** ausente en las 157 respuestas (`present=0`, `blocking=0`). GitHub Pages legacy no emite cabeceras personalizadas; al no existir cabecera restrictiva y haberse eliminado la meta robots, no hay bloqueo de indexación. Si en el futuro se requiere una cabecera explícita `X-Robots-Tag`, habría que introducir un proxy/CDN.
- **`robots.txt` live:** 200, `Allow: /`, sin `Disallow: /`, con `Sitemap: https://arqux.ai/sitemap.xml` declarado.
- **Sitemap remoto:** 200, 157 `<loc>`, conjunto idéntico al sitemap local.
- **Buscadores y rastreadores IA (11/11):** `Googlebot`, `Bingbot`, `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`, `ClaudeBot`, `Claude-User`, `PerplexityBot`, `CCBot`, `Applebot`, `Applebot-Extended`; todos permitidos por robots y con respuesta 200 indexable en `/es/referencia/` y `/llms-full.txt`.
- **Discovery/IA (6/6):** `/llms.txt`, `/llms-full.txt`, `/bootstrap.md`, `/robots.txt`, `/sitemap.xml` y `/es/referencia/guias/primeros-pasos/index.md` responden 200 con contenido.
- **Evidencia:** `docs/evidencia-produccion/live-verification.json` (detalle por URL, robots, sitemap, cabeceras, crawlers IA y discovery) y `docs/evidencia-produccion/e2e-report.json`.

## 4. Modos de uso

```bash
# Producción (por defecto)
python3 fuente/build.py ../base-31-clean ../out
python3 verificar.py .
python3 verificar.py . --env production --live --report docs/evidencia-produccion/live-verification.json

# Preproducción
ARQUX_ENV=preprod python3 fuente/build.py ../base-31-clean ../out-preprod
python3 verificar.py ../out-preprod --env preprod
```

## 5. Corrección de etiqueta: «Inicio rápido» vía agente vs tutorial manual

- El hub de documentación presentaba como primera tarjeta de «Empezar» el tutorial del snapshot `docs/es/tutorial/inicio-rapido.md`, que es la **ejecución manual** heredada de ArqUX, no la petición para entregar al agente.
- Corrección de presentación (sin editar el Markdown fuente ni el lock):
  - En `/es/referencia/` y `/reference/`, bajo «Empezar», aparecen primero las tarjetas **«Inicio rápido con tu agente»** → `/es/empezar/#via-agente` (EN `/start/#via-agente`) y **«Guía para tu agente (bootstrap.md)»** → `/bootstrap.md`.
  - El tutorial del snapshot se etiqueta con el título de presentación «Tutorial manual paso a paso: inicio rápido» / «Step-by-step manual tutorial: quick start» (override de renderizado; el `index.md` crudo y el sha256 del snapshot permanecen intactos) y muestra un aviso cruzado hacia la vía agente y `bootstrap.md`.
  - `/es/empezar/` y `/start/` enlazan al tutorial manual desde la pestaña «Paso a paso».
- `verificar.py` comprueba las tarjetas de agente en ambos hubs, el aviso cruzado en el tutorial y el enlace desde las páginas de inicio.

## 6. Revisión editorial de `/es/empezar/` y `/start/`

- **Observación del Arquitecto:** «Ya tengo ArqUX» aparecía dentro de la pregunta «¿Ya usas una herramienta de IA que puede trabajar con archivos en tu computadora?», mezclando dos ejes distintos (tener una herramienta de IA frente a tener ArqUX instalado).
- **Decisión inicial separada:** «¿Ya tienes ArqUX instalado? Retomar una sesión» se movió a la cabecera de la página, fuera de la pregunta sobre herramientas de IA. La pregunta conserva su texto (contrato de `kit_verifier`) y añade una aclaración: solo decide la vía recomendada, no si ArqUX está instalado. Se retiró la opción incongruente y se reescribieron «Todavía no» y «No estoy seguro» con sus enlaces útiles (casos, ficha, compatibilidad) y una llamada directa a la instalación.
- **Vía con tu agente:** ahora empieza por la acción (petición copiable), sigue con el alcance del permiso y el enlace a `bootstrap.md`, y deja el bloque de ayuda «¿No usas todavía un agente de IA?» al final de la vía, sin interrumpir la petición. Se eliminó la nota duplicada de ficha tras los enlaces.
- **Vía manual:** intro propia que explica cuándo elegirla y enlaza el tutorial manual ampliado; los pasos hablan de la ejecución manual (sin frases que presupongan un agente), aclaran que conectar un agente es opcional y enlazan la documentación in-site (`arranque-agente`, `cli`, `tutorial/inicio-rapido`) en lugar de `blob/master`; «El kit de bienvenida…» se redacta sin sugerir producto inacabado.
- **Checklist:** «Primera sesión en 6 pasos» se mueve al final de las dos vías dentro de `#channels`, visible y coherente con cualquiera de las dos pestañas.
- **Contratos preservados:** 8 `h2` en orden exacto, 7 `<section>`, 7 `<pre>`/`button.copy`, meta description con «seis pasos»/«six steps», textos de agenthelp y bootstrap, `arqux ui` una sola vez; `verificar.py` añade aserciones de no regresión (sin «Ya tengo ArqUX», enlace separado, agenthelp tras la petición, enlaces in-site y cero `blob/master` en el contenido principal). El Markdown del snapshot y el diseño visual no se modifican.

## 7. Límites y notas

- No se ha modificado el diseño, el contenido aprobado, el sitemap ni los assets; solo metadatos robots de las 157 rutas indexables, `robots.txt` y los verificadores.
- El 404 y los 18 redirects heredados conservan `noindex` (no están en el sitemap).
- Analítica sigue desactivada (`enabled:false`, `websiteId` vacío) y no se han introducido cookies ni peticiones externas.
- `X-Robots-Tag` no puede configurarse en GitHub Pages legacy; comprobado ausente y no bloqueante.

## 8. Caso de desarrollo de software v7 — publicación y verificación live

- **Fecha:** 2026-12-26. Merge fast-forward `release/v7` → `main` y push `origin/main`: commits `5729b28` (implementación) y `790ac3a` (cierre de auditoría).
- **Cambio publicado:** nuevas rutas `/es/casos/software/` y `/cases/software/` (caso de desarrollo de software), retiro de `assets/work/report.svg` y alta de `assets/work/software.svg`; `/es/casos/informe/` y `/cases/report/` quedan como redirecciones `noindex` (refresh 0, canonical nuevo) sin contenido antiguo; archivo oculto solo en el paquete fuente; sitemap 157 con nuevas URL.
- **Validación live (tras despliegue):** `python3 verificar.py . --env production --live --report docs/evidencia-produccion/live-verification.json` → `157 URLs (157 OK)`, canonical 157/157, hreflang 157/157, meta/OG 157/157, robots meta ok 157/157, X-Robots-Tag presente=0 bloqueo=0, robots ok=True, sitemap remoto=157/157, agentes IA 11/11, discovery 6/6, fallos=0.
- **Redirecciones antiguas:** `/es/casos/informe/` y `/cases/report/` HTTP 200 con `<meta name="robots" content="noindex">`, sin `noindex,nofollow`, meta refresh 0, canonical a la nueva ruta y sin texto del caso antiguo (`docs/evidencia-produccion/caso-software-v7-live.json`).
- **Reporte activo actualizado:** `docs/evidencia-produccion/live-verification.json` (157 URLs; 2 nuevas, 0 antiguas). Evidencia complementaria: `docs/REVISION-v7-caso-software.md`, `docs/evidencia-caso-software/`, `docs/evidencia-produccion/caso-software-v7-live.json`.
- **Nota histórica:** las revisiones anteriores permanecen como registro; el nuevo caso no altera el diseño ni la analítica apagada.
