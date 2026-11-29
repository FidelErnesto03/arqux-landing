# Portal público ArqUX — correspondencia y contrato editorial

Base del portal: `FidelErnesto03/arqux-landing`, `preliminar-b`, `9383f61e845857e8e804db5c4f9e7d9422db5257` (27/11/2026).
Fuente del núcleo inspeccionada: `FidelErnesto03/arqux`, `master`, `a0847d09347356efd9c8cf3dbebed80dfda60d02` (29/11/2026). Prueba pública histórica: `390333913e0f071a89241187f36cc90289e7e043` (no sustituir su pin sin reproducirla).

## Decisión del Arquitecto

Tres páginas públicas por idioma: Inicio, Referencia, Primeros pasos. Máximo cinco secciones en cada secundaria. Inicio conserva sus cuatro secciones y composición. Confianza desaparece como página independiente. La prueba y los límites se muestran cerca de la afirmación pertinente, no como circuito editorial paralelo. Los contenidos ES/EN deben ser equivalentes.

## Distribución normativa

| Página | Secciones canónicas | Responsabilidad |
|---|---|---|
| Inicio | top, failures, local, next | Promesa, problema, costo, solución/acción. |
| Referencia | workflow, dimensions, artifacts, format, compatibility | Trabajo gobernado, responsabilidades, contexto e inteligencia, representación, integración. |
| Primeros pasos | intro, channels, first-task, connect, handoff | Resultado, instalación, prueba ejecutada, integración/límites, continuidad entre agentes. |

Subsecciones navegables no aumentan el número de secciones. Conservar la navegación flotante, animaciones del HERO y hand-off de workflow/dimensions, interacciones, contenido responsivo y estilo existente. No añadir dependencias, framework JS, fuentes, nueva paleta, ni páginas canónicas. Las tres tarjetas del cierre de Inicio se preservan como tres intenciones, aunque apuntan únicamente a las dos páginas secundarias.

## Correspondencia de capacidades

| Capacidad | Tratamiento | Fuente |
|---|---|---|
| Identidad/contrato/contexto/decisión/ejecución/evidencia | Conservar las seis dimensiones; añadir responsabilidades verificables. | HANDLERS.md y ARCHITECTURE.md en fuente inspeccionada. |
| Blueprint y tarea | Exponer el compromiso y su verificación; no equiparar checklist T-N.N y tarea gobernada T-NNN. | handlers/indicators.py, indicadores blueprint/task. |
| Memoria, aprendizaje y proyecciones | Conservar comparador codec, aprendizaje condicionado y cuatro convenciones; no prometer obediencia. | harness.py, documentación de la revisión histórica. |
| Journal y evidencia | Integrar explicación breve y enlaces; hash no equivale a autoría; export y firma tienen operaciones específicas. | ARCHITECTURE.md, EVIDENCE.md. |
| Inteligencia operacional | 121 handlers / 19 dominios declarados; cinco consultas `indicators.*` en código. No afirmar métricas correctas en todos los casos. | HANDLERS.md, src/arqux/handlers/indicators.py, src/arqux/indicators.py. |
| Workspace UI | Solo mencionar como interfaz local de lectura en desarrollo. No presentar como portal público, servicio alojado o release aprobada. | src/arqux/serve_ui.py y commits de C1B. |
| Continuidad entre agentes | Recorrido propuesto con etiqueta no verificado; ejecutar y documentar antes de convertirlo en caso probado. | Contrato discursivo y mecanismos de sesión/contexto. |
| Voz/comms | Opcionales, no protagonistas; no prometer universalidad. | pyproject.toml, ARCHITECTURE.md. |

## Evidencia anterior y migración

La evidencia histórica completa de Confianza permanece auditable en Git: https://github.com/FidelErnesto03/arqux-landing/blob/9383f61e845857e8e804db5c4f9e7d9422db5257/es/confianza/index.html (ES) y https://github.com/FidelErnesto03/arqux-landing/blob/9383f61e845857e8e804db5c4f9e7d9422db5257/trust/index.html (EN). No borrar el historial ni trasladar todos sus párrafos a la navegación principal. El certificado codec conserva su alcance y pin. La prueba CLI conserva comandos, hash, aviso pendiente de timelog y alcance sin agente. Enlaces de seguridad se conservan en el pie, renombrado Seguridad.

Redirecciones de compatibilidad: `/trust/` y `/es/confianza/` noindex, con `location.replace` para anclas conocidas y enlaces fallback sin JS. `#intro` y `#trust` a responsabilidades; `#evidence` a primera tarea; `#limits` a límites de adopción; `#continue` a continuidad. `evidence.html` apunta directamente a la primera tarea. Si el hosting permite redirecciones HTTP, usar reglas compatibles sin perder anclas; no es imprescindible en hosting estático.

## Homologación de otras superficies (no mutar automáticamente)

El repositorio núcleo y PyPI quedan fuera del diff del portal. Proponer al Arquitecto un cambio separado en README ES/EN y metadata de distribución: conservar el posicionamiento exacto «ArqUX es un framework para gobernar proyectos con agentes de IA» y el lema; explicar infraestructura de gobierno como fundamento, no como identidad rival. Corregir Quick start del README: no ofrecer `pip install arqux` como equivalente a la fuente 1.0.0 si no se ha publicado/verificado. El estado `stable`, cifras de tests, versiones del codec y superficie MCP deben quedar ligados a revisión y evidencia, no badges de garantía. No publicar en PyPI sin autorización y proceso de release. No modificar retrospectivamente la prueba de 3903339.

## Gates de aprobación

- G01. Exactamente tres entradas principales y 14 anclas de sección por idioma; 4/5/5 secciones, 6 URLs canónicas en sitemap, ningún enlace activo a Confianza, 404 coherente.
- G02. HERO SVG, secciones failures/local y navegación/animaciones históricas preservadas; capturas comparativas a 1440×900, 1024×768, 390×844, 320×640. No overflow; test a 200% y reduced motion.
- G03. Las seis páginas tienen un H1 y alternancia lingüística correcta; todos los enlaces a nuevos destinos resuelven, incluyendo navegación por teclado y no-JS.
- G04. Ninguna afirmación actualizada hereda certificaciones de otra revisión; revisar enlaces al HEAD fijado, repetir el quick start en entorno limpio antes de cambiar el pin. Verificar PyPI y el codec si cambia el canal.
- G05. Los casos históricos de Trust y evidencia se redirigen a contenido pertinente y no se indexan; fallback sin JS permite continuar.
- G06. Reproducir en dos sesiones y dos harnesses el recorrido de continuidad, registrar versiones y configuración, contrato original, evidencia antes/después, contexto recuperado, información perdida y trabajo humano de reafirmación. Si no se consigue, mantener etiqueta no verificado; no inventar resultados.
- G07. No declarar Workspace UI disponible, ni indicadores plenamente fiables, mientras los defectos de semántica, cobertura y autorización sigan pendientes.
- G08. Pruebas estructurales y navegador originales con expectativas de arquitectura editorial actualizadas, no eliminadas. Pruebas nuevas t27 y t28. No aprobar si falla un test no supersedido.
- G09. Revisión humana del equilibrio: entender qué es ArqUX en ≤15 segundos (objetivo, no medición realizada), identificar diferencia respecto a memoria/prompt, localizar prueba y entender límites sin leer una cuarta página. Realizar ensayo con personas que no conozcan ArqUX.
- G10. Revisión independiente, git diff, capturas, resultados de pruebas y aprobación del Arquitecto antes de publicar.
