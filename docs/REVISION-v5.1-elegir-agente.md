# ArqUX · Landing v5.1 — Guía para personas sin experiencia con agentes de IA

**Rama:** `release/v5.1` · **Tarea:** T-011 · **Fecha:** 25 diciembre 2026
**Estado:** implementado y verificado en local; sin merge a `main` ni publicación.

## Qué se añadió

Bloque educativo bilingüe **«¿No usas todavía un agente de IA?» / «Not using an AI agent yet?»** en:
- `/es/empezar/` y `/start/` (dentro de la pestaña «Con tu agente», antes de la petición; además, enlace «¿Qué herramienta usar?» / «Which tool should I use?» dentro del desplegable «Todavía no» / «Not yet»).
- `/es/agentes/` y `/agents/` (página de compatibilidad), antes de la navegación final.

Contenido del bloque:
1. **Explicación llana:** qué es un agente/asistente de IA útil aquí (lee y escribe archivos en una carpeta autorizada y realiza tareas en el equipo) y que no hace falta experiencia previa.
2. **Lista de criterios de selección (4 puntos):** acceso a archivos de la carpeta autorizada (no solo chat); ejecutar comandos o editar archivos; plan gratuito o de prueba con alternativas de pago; exportar/borrar datos y claridad sobre entrenamiento.
3. **Aclaración ArqUX:** no hace falta pagar para probar ArqUX; Personal es código abierto (Apache 2.0), funciona en modo archivos con `AGENTS.md` y terminal (MCP opcional); la herramienta elegida puede tener costos propios.
4. **Dos enlaces externos neutros a Google**, uno para «plan gratuito o de prueba» y otro para «plan de pago», con consultas genéricas sin nombrar herramientas:
   - ES: `agente de IA escritorio leer archivos carpeta ejecutar comandos plan gratuito o de prueba` / `... plan de pago` (`hl=es`).
   - EN: `AI desktop agent read write files folder run commands free plan or trial` / `... paid plan` (`hl=en`).
   - `target="_blank" rel="noopener noreferrer"`, marcador ↗, y **disclaimer**: se abre una búsqueda externa en Google; ArqUX no patrocina, recomienda ni garantiza los resultados; revisar plan, permisos y privacidad.
5. **Enlace de apoyo:** desde empezar/start a la página de compatibilidad; desde agentes/agents a la instalación.

**Neutralidad de marcas:** se retiraron los nombres concretos de herramientas que aparecían como ejemplo de salida de `arqux sync-harnesses` en `/es/agentes/` y `/agents/`; ahora dice «prepara los archivos de instrucciones para las herramientas compatibles» / «to prepare instruction files for compatible tools». No se nombra ningún agente gratuito ni de pago en la web.

## Estilos

CSS aditivo en `fuente/ajustes.css` (tokens existentes, sin hex nuevos): `.agenthelp` (panel `--pale`, borde `--line`, radio 12px), listas, `h3`, `.agenthelp-links` con objetivos ≥44 px, nota y aviso separados. Responsive sin overflow a 375 px.

## Evidencia

- Build determinista (diff 0); `verificar.py` verde (nuevo bloque T-011: `class="agenthelp"`, `id="elegir-agente"`, exactamente 2 búsquedas Google por página, `rel="noopener noreferrer"`, disclaimer ES/EN, sin nombres `Codex/Claude Code/Gemini CLI/OpenCode` en las 4 páginas); `kit_verifier.py` verde (58 páginas, 90 reglas); `node --check` OK.
- Playwright real (Chrome 159, 375×812 y 1440×900, ES/EN; empezar/start y agentes/agents): **60/60 checks** — bloque visible, título, disclaimer, dos enlaces de búsqueda, `target=_blank` + `noopener`, sin marcas, sin overflow a 375, sin errores de consola.
- Capturas: `docs/evidencia-v5.1/agenthelp-ES-1440.png`, `agenthelp-EN-1440.png`, `agenthelp-ES-375.png`, `agenthelp-EN-375.png`.
- Revisión local: http://127.0.0.1:8010/es/empezar/ · `/start/` · `/es/agentes/` · `/agents/`.

## Límites y pendientes

- Los enlaces de búsqueda abren Google con consultas genéricas; los resultados dependen de Google (personalización, anuncios, país) y ArqUX no los controla ni patrocina; el usuario debe revisar plan, permisos y privacidad.
- Sin merge a `main` ni publicación.
