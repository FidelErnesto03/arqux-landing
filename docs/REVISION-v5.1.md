# ArqUX · Control final v5.1 — Resultado para Alfred

**Base:** `5439f6b6f` · **Rama:** `release/v5.1` · **Fecha:** 25 diciembre 2026
**Estado:** puntos 1, 2 y 4 implementados y verificados; punto 3 conservado en prepublicación (noindex). Sin merge a `main` ni despliegue.

## 1 · Coherencia de la demostración — RESUELTO

Portadas ES/EN (`es/index.html`, `index.html`) con el texto literal del Control final, en `<p>` por paso y encabezados `Comparación / Decisión / Relevo` (`Comparison / Decision / Handoff`):

- **Comparación (ES):** «El borrador del plano 7 indica 1,20 m. En obra se confirmaron 1,12 m. La IA compara las dos notas y señala una diferencia de 8 cm.»
  **EN:** «The draft of plan 7 shows 1.20 m. The site measurement confirmed 1.12 m. AI compares the two notes and flags an 8 cm difference.»
- **Decisión (ES):** «Mantienes el plano 6 como referencia porque la minuta confirma que fue el revisado. El 7 sigue en borrador porque el ancho previsto supera en 8 cm la medida en obra.»
  **EN:** «You keep plan 6 as the reference because the meeting notes confirm it was reviewed. Plan 7 stays in draft because the proposed width exceeds the site measurement by 8 cm.»
- **Relevo (ES):** «Mañana, otro asistente puede recuperar tu decisión. «Usa el plano 6 como referencia. Revisa el acceso del 7 con la medida de 1,12 m antes de adoptarlo». Fuentes guardadas en el ejemplo · minuta, ficha del 7 y nota de visita.»
  **EN:** «Tomorrow, another assistant can retrieve your decision. “Use plan 6 as the reference. Check the entrance on plan 7 against the 1.12 m site measurement before adopting it.” Sources in this example include the meeting notes, plan 7 record and site note.»

Eliminado el párrafo residual («Tu asistente contrasta las dos notas…») y las frases antiguas «Plano revisado 1,20 m» / «Reviewed plan 1.20 m» (verificado por `verificar.py`). «Ejemplo ficticio» conservado en los tres pasos. Sin lectura automática de CAD.

**Validación del enlace:** Playwright ES/EN a 1440 y 375 siguió el enlace del paso 3 a `/es/casos/retomar/` y `/cases/resume/`: URL correcta y contenido coherente con el caso largo (plano 6 revisado por minuta, plano 7 borrador con 1,20 m provisional, visita 1,12 m, motivo y próximo paso). 4/4 OK.

## 2 · Cierre y navegación del ejemplo — RESUELTO

Cambios en `assets/work/work.js` (generado desde `fuente/build.py`) y `assets/work/work.css`:

- **Estado centralizado (`sync`/`story`):** un fragmento `#paso1|#paso2|#paso3` abre `details` y muestra solo ese paso; sin paso válido cierra `details` y oculta todos los pasos. `Cerrar`, plegar el resumen, `atrás/adelante` y enlaces a otros destinos cierran el ejemplo y limpian solo el fragmento de paso (`replaceState` a `pathname+search`), preservando otros destinos (`#top`, `#actividades`, etc.). `toggle` y `sync` son idempotentes: no se reactivan mutuamente.
- **Origen y foco:** se guarda el control de origen (CTA «Ver un ejemplo» o `summary`), con `summary` como respaldo (incluida entrada directa). `Cerrar` y `Escape` cierran y devuelven el foco al origen; al volver al `summary` usa `preventScroll` y conserva `scrollY` (sin saltos al inicio). Al abrir desde el resumen no se depende de `.pin`.
- **Sin JS:** nueva regla `html:not(.work-js) .heroexample details[open] .episode{display:block}` permite leer los tres pasos al desplegar el resumen sin JavaScript; la regla base `html:not(.work-js) .episode:not(:target)` (work.css:230) se conserva para navegación por `:target`.

**Evidencia Playwright real (Chrome 159, 375×812 y 1440×900, ES y EN): 266/266 checks OK.** Escenarios cubiertos por idioma y tamaño:
acceso por CTA y por `summary` (ratón y teclado), paso 1→2→3, cierre con `Cerrar` y con `Escape` en cada paso, plegado manual, atrás/adelante, enlace directo `#paso2`/`#paso3`, recarga, `details.open=false` tras cerrar, foco visible/retorno al origen, conservación de `scrollY` al cerrar/plegar desde resumen, ausencia de errores de consola, sin JS los tres pasos visibles, sin overflow horizontal a 375 px.

## 3 · Descubrimiento público — CONSERVADO EN PREPUBLICACIÓN

- Se mantiene `noindex,nofollow` en las 58 rutas, `robots.txt` con `Disallow: /` y analítica desactivada (`enabled:false`, `websiteId:''`). `verificar.py` lo comprueba.
- **Salida de producción (checklist, no ejecutada):** retirar `noindex,nofollow` de las páginas destinadas a indexación; permitir rastreo en `robots.txt`; anunciar `https://arqux.ai/sitemap.xml`; revisar cabeceras `X-Robots-Tag`; confirmar en la salida publicada incluidas ambas portadas; no activar medición externa como efecto secundario.

## 4 · Conversión y medición — IMPLEMENTADO

- **Consultas desde casos (`?tarea=`):** `work.js` valida el parámetro contra los 12 identificadores públicos (`caso-planificar…caso-informe`, `case-planning…case-report`) y los mapea al nombre de la tarea en ES/EN («Reorganizar la producción», «Retomar un proyecto», «Aclarar una diferencia», «Revisar existencias», «Coordinar entregas», «Comprobar un informe»; EN «Reschedule production», «Resume a project», «Explain a discrepancy», «Check inventory», «Coordinate deliveries», «Review a report»). Refleja la tarea en el asunto (`ArqUX · Primera consulta · <tarea>` / `ArqUX · First consultation · <tarea>`), en el cuerpo (`Tarea: …` / `Task: …`) y en un aviso visible `#contact-task` («Consulta sobre: …» / «Question about: …»). Valores desconocidos se ignoran; la entrada directa conserva el `mailto` genérico; el botón de copiar dirección sigue copiando `contacto@arqux.ai` y no se adjunta la ficha. Probados los 12 identificadores + entrada directa + valor desconocido (ES/EN, 375/1440).
- **Señales (`arqux:work`):** con `pushState` (que no dispara `hashchange`) la transición centralizada emite `example_start` una vez al abrir el ejemplo con un paso visible y `example_finish` solo al mostrar el paso 3 tras haber mostrado paso 1 o 2 en la secuencia. El acceso directo a `#paso3` o su recarga **no** emite `example_finish`; abandonar en paso 2 (Cerrar o plegar) **no** emite final; atrás/adelante no duplica eventos (1 inicio / 1 final por recorrido). Analítica sigue desactivada; sin PII.
- **Bajada alternativa:** **no aplicada**. Se mantiene el H1 y la bajada actual («La IA compara documentos y señala diferencias…»), tal como indica el documento al pedir evaluar esa variación por separado; queda pendiente de decisión del Arquitecto junto con la pregunta de validación «¿Qué herramienta compara los documentos?».

## Evidencia y límites

- `python3 fuente/build.py` doble pasada: **determinista (diff 0)**.
- `python3 verificar.py .`: 58 rutas / 29 pares, 59 páginas frame v3.1, checklist v5 y **v5.1 OK** (coherencia del ejemplo, `contact-task`, regla sin JS, `?tarea` en 12 casos, textos sin frases antiguas). Noindex en 58 rutas; analítica inactiva.
- `python3 tests/kit_verifier.py .`: **OK | 58 páginas | 90 reglas**; `node --check assets/work/work.js`: OK.
- Suite repo: `t30` 571/0, `t32` 491/0, `t33` 197/0, `t34` 22/0, `t35` 82/0, `validar_discurso` 0 errores. `t31` (4 fallos) y `t36` (timeout) siguen siendo checks obsoletos del mapa embebido, idénticos en baseline `5439f6b`.
- Playwright real: **266/266** checks de ejemplo/navegación/tareas/sin-JS + **4/4** de coherencia con caso retomar/resume.
- Capturas 375/1440 ES/EN y scripts de verificación en `docs/evidencia-v5.1/` (`home-{ES,EN}-{375,1440}.png`, `example-{ES,EN}-{375,1440}.png`, `verify.py`, `verify_case_link.py`).
- **Límites:** falta validación humana con usuarios nuevos (preguntas a 10 s: «¿Qué herramienta compara los documentos?» y «¿Qué conservarías si cambias de asistente?»; si responden solo «compara planos», revisar subtítulo). No se ejecutó envío de correo, instalación ni medición de rendimiento; no hay merge a `main` ni despliegue. Sin cambios de alcance/rediseño.
