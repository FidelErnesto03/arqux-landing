# ArqUX · Landing v5.1 — Guía para personas sin experiencia con agentes de IA

**Rama:** `release/v5.1` · **Tareas:** T-011 + T-012 · **Fecha:** 25 diciembre 2026
**Estado:** implementado y verificado en local; sin merge a `main` ni publicación.

## Qué se añadió

Bloque educativo bilingüe **«¿No usas todavía un agente de IA?» / «Not using an AI agent yet?»** en:
- `/es/empezar/` y `/start/` (dentro de la pestaña «Con tu agente», antes de la petición; además, enlace «¿Qué herramienta usar?» / «Which tool should I use?» dentro del desplegable «Todavía no» / «Not yet»).
- `/es/agentes/` y `/agents/` (página de compatibilidad), antes de la navegación final.

Contenido del bloque:
1. **Explicación llana:** qué es un agente/asistente de IA útil aquí (lee y escribe archivos en una carpeta autorizada y realiza tareas en el equipo) y que no hace falta experiencia previa.
2. **Criterios de selección (4 puntos):** acceso a archivos de la carpeta autorizada (no solo chat); ejecutar comandos o editar archivos; plan gratuito o de prueba con alternativas de pago; exportar/borrar datos y claridad sobre entrenamiento.
3. **Prueba de compatibilidad en 3 pasos (T-012):**
   - Pídele leer un archivo de una carpeta de prueba que autorices y escribir un cambio en él.
   - Pídele ejecutar un comando en esa carpeta (por ejemplo, listar su contenido); cuando ArqUX esté instalado, `arqux --version`.
   - Si no puede leer archivos o ejecutar comandos, no sirve para instalar ArqUX automáticamente: usa el «Paso a paso» con terminal o elige otra herramienta.
4. **Sin agente obligatorio:** «No necesitas un agente de IA para usar ArqUX: el agente solo automatiza la instalación y el trabajo con archivos.» ArqUX Personal es código abierto (Apache 2.0) y funciona con archivos `AGENTS.md` y terminal; MCP es opcional; la herramienta elegida puede tener costos propios.
5. **Neutralidad sin búsquedas externas:** «ArqUX no recomienda ni patrocina herramientas concretas: la compatibilidad depende de estas capacidades, no de una marca. Revisa el plan, los permisos y la privacidad antes de elegir.» Enlace interno a la página de compatibilidad / instalación.

## Corrección T-012 (por qué se quitaron los enlaces de Google)

Los enlaces de búsqueda neutros «plan gratuito o de prueba» / «plan de pago» (T-011) se **retiraron**: una búsqueda genérica en Google no garantiza compatibilidad (resultados personalizados, anuncios/SEO, asistentes solo-chat sin acceso a archivos ni terminal, planes que cambian). El criterio de compatibilidad son las capacidades comprobables (lectura/escritura de archivos autorizados y ejecución de comandos), no el resultado de una búsqueda ni una marca. Ahora la página enseña a comprobarlo en 3 pasos, sin nombrar herramientas ni abrir búsquedas externas.

**Neutralidad de marcas:** se retiraron también los nombres concretos que aparecían como ejemplo de salida de `arqux sync-harnesses` en `/es/agentes/` y `/agents/`; ahora dice «prepara los archivos de instrucciones para las herramientas compatibles» / «to prepare instruction files for compatible tools». Ningún agente gratuito ni de pago se nombra en la web.

## Estilos

CSS aditivo en `fuente/ajustes.css` (tokens existentes, sin hex nuevos): `.agenthelp` (panel `--pale`, borde `--line`, radio 12px), listas `ul`/`ol`, `h3`, `.agenthelp-strong`, nota y aviso separados por borde superior. Responsive sin overflow a 375 px.

## Evidencia

- Build determinista (diff 0); `verificar.py` verde (bloque T-011/T-012: `class="agenthelp"`, `id="elegir-agente"`, sin `google.com/search`, sin «Buscar opciones»/«Search options», `<ol>` de 3 pasos, `agenthelp-strong`, textos «Compruébalo en 3 pasos»/«Check compatibility in 3 steps», «No necesitas un agente de IA para usar ArqUX»/«You do not need an AI agent to use ArqUX», disclaimer de neutralidad, sin nombres `Codex/Claude Code/Gemini CLI/OpenCode` en las 4 páginas); `kit_verifier.py` verde (58 páginas, 90 reglas); `node --check` OK.
- Playwright real (Chrome 159, 375×812 y 1440×900, ES/EN; empezar/start y agentes/agents): **52/52 checks** — bloque visible, contenido completo, exactamente 3 pasos en `<ol>`, 0 enlaces a búsquedas Google, sin marcas, sin overflow a 375, sin errores de consola.
- Capturas: `docs/evidencia-v5.1/agenthelp-ES-1440.png`, `agenthelp-EN-1440.png`, `agenthelp-ES-375.png`, `agenthelp-EN-375.png`.
- Revisión local: http://127.0.0.1:8010/es/empezar/ · `/start/` · `/es/agentes/` · `/agents/`.

## Límites y pendientes

- La prueba de 3 pasos es orientativa y no sustituye la revisión de permisos, privacidad y costos de la herramienta elegida; ArqUX no recomienda ni garantiza herramientas de terceros.
- Sin merge a `main` ni publicación.
