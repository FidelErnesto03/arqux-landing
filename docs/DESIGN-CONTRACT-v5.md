# Design Contract v5 — Addendum al contrato v3.1

**Ámbito:** ArqUX Landing-Page · rama `release/v5` · 2026-12-25
**Base:** `DESIGN-CONTRACT-v3.1.md` (tokens D1, marco único, apertura de portada, distancia fija). Este addendum no deroga v3.1: añade las reglas de publicación del dictamen `ArqUX-Landing-147ca45-Alfred.md` y los hallazgos `$2: INVESTIGACION:HYPATIA`.

## R1 · Color 60-30-10
- 60 % fondo claro, 30 % azul de confianza, 10 % ámbar de acción.
- Ámbar SOLO como acento (enlaces, subrayado activo, realce del paso del flujo, bordes de foco). Nunca en rellenos grandes.
- Tokens D1 congelados; prohibido introducir hex nuevos fuera de la allowlist de `verificar.py`.

## R2 · Movimiento
- Un elemento animado por pantalla: el video del hero.
- Video sin `autoplay` en HTML; reproducción solo si es visible y no hay `prefers-reduced-motion`.
- Control visible `Pausar animación` / `Reproducir animación`, accesible por teclado, con etiqueta que anuncia la acción.
- Pausa voluntaria persistente al salir y volver a entrar en viewport; escucha de cambios de preferencia; póster e imagen de fallback.
- El pulso del flujo (`flowPulse`) es el único ritmo continuo; no se añaden animaciones nuevas hasta cerrar P0.

## R3 · Ergonomía móvil
- Cada sección cierra con su CTA alcanzable al final del flujo (sin volver a subir).
- Sin barras sticky que tapen contenido.
- El enlace `Ver todos los casos` vive al cierre de la sección de casos.
- Controles nuevos ≥44 px, foco visible; contraste de texto ≥4,5:1.

## R4 · Confianza verificable
- Prohibido cualquier claim no verificable (SaaS disponible, permisos compartidos, auditoría garantizada, integración automática).
- Dato local: «Tus archivos de proyecto se guardan localmente. Revisa qué datos compartes con tu herramienta de IA.»
- El registro del paso 3 del ejemplo es la prueba visible.
- Micro-protocolo «Cómo comprobamos» (3 líneas) en acompañamiento/guidance.

## R5 · Doble persona
- La portada habla al dueño del problema (PYME no técnica).
- El consultor es multiplicador: en casos y empezar la ficha se ofrece como entregable reutilizable («llévate la ficha»).
- Con objetivo de marca, la asesoría es camino explícito pero no invasivo.

## R6 · Medición por comprensión
- Eventos `arqux:work` con `lang`: `example_start`, `example_finish`, `case_open`, `brief_copy`, `channel_open`.
- Sin PII, sin contenido de ficha/correo/archivos. Analítica sigue desactivada hasta autorización.

## R7 · Video y modal
- `Ampliar ilustración` abre `<dialog>` nativo: título, zoom `Acercar/Alejar`, cierre `Cerrar`, Esc, clic en fondo y retorno de foco al disparador.
- Sin JS: imagen estable (póster), controles ocultos, diálogo cerrado.

## R8 · Estructura de portada (v5)
1. Promesa + ejemplo (hero, flujo, ejemplo plegable).
2. Casos de trabajo (títulos-pregunta).
3. Resultado en Personal (`#portal`).
4. Asesoría (`#asesoria`): `Solicitar asesoría` + `Preparar una ficha por mi cuenta`.
5. Cómo funciona por dentro (`#por-dentro`): cómo funciona + mapa + prueba técnica.
6. Firma «Tus agentes cambian. Tus proyectos evolucionan. *Tu criterio permanece.*» y banda de marca.

## R9 · Metadatos sociales
- `og:title` y descripción alineados al H1/lead ES/EN.
- `og:image` único `https://arqux.ai/assets/brand/og-image.png` (1200×630).
- canonical y hreflang recíproco por ruta (29 pares/58 rutas).

## R10 · Verificadores
- `verificar.py`: claim de confianza actualizado + checklist v5 (sin autoplay, controles, H1, `#consulta`/`#prepare`, correo, micro-protocolo, títulos-pregunta, `casepub`, separación de ediciones, og:image).
- `tests/kit_verifier.py`: expectativa H1 v5 + reglas de video/controles.
- H1 y claim son fuente de verdad compartida: cualquier cambio futuro exige actualizar verificadores en el mismo commit.
