# ArqUX · Landing v5 — Revisión de implementación

**Rama:** `release/v5` (desde `release/v4.1` = `147ca45b7e8cd5aad513234caf86dc974c1d49ae`)
**Proyecto:** LANDING-PAGE · CYCLE-08 · T-007 · SES014
**Fuente única:** `fuente/build.py` + `fuente/ajustes.css` sobre base `base-31-clean` (release/v3.1)
**Fecha:** 2026-12-25

Implementa el dictamen `docs/ArqUX-Landing-147ca45-Alfred.md` (todos los OBJ P0 y P1 + la sección `$2: INVESTIGACION:HYPATIA`), con la orquestación de Alfred y los informes de Hypatia (copy/UX), Heimdall (auditoría/criterios), Jarvis (mapa de implementación) y Seshat (docs/release notes).

## 1. P0 implementados

| OBJ | Implementación | Evidencia |
|---|---|---|
| `base` | Rama aislada `release/v5` desde `147ca45`; fuente reproducible en `fuente/`; build determinista | `diff -r out out2` = 0; `verificar.py`, `kit_verifier.py` verdes |
| `oferta` | Acompañamiento/guidance reestructurado: H1 «¿Qué tarea te gustaría simplificar?» + párrafo literal del dictamen; dos caminos separados `#consulta` (Solicitar asesoría) y `#prepare` (Preparar una ficha por mi cuenta) | `verificar.py` v5: `id="consulta"`, `id="prepare"`; captura `v5/acomp.png` |
| `contacto` | Bloque de contacto con `contacto@arqux.ai`: botón `Abrir mi correo` (`mailto` con asunto `ArqUX · Primera consulta` y cuerpo opcional `Trabajo en ___ y necesito revisar ___.`), dirección visible `#contact-email`, botón copiar con fallback, aviso de que el envío se completa en el correo, sin ficha automática y sin datos de clientes/adjuntos | Playwright: mailto literal, copia al portapapeles y feedback «Dirección copiada.» |
| `hero` | Antetítulo `ArqUX · Tu espacio de trabajo con IA`; H1 `Retoma tu trabajo sin volver a explicarlo todo.`; bajada nueva; CTA `Ver un ejemplo → #paso1`; secundario `Solicitar asesoría → /es/acompanamiento/#consulta`; `Explorar tareas` movido al cierre del ejemplo; nota «Ejemplo ficticio · Sin registro ni instalación» solo junto al ejemplo; ES/EN | `verificar.py` + `kit_verifier.py` actualizados a H1 v5; captura `v5/home.png` |
| `ejemplo` | Paso 1 `Plano revisado 1,20 m · Visita 1,12 m · Diferencia 8 cm.`; Paso 2 `Tú decides mantener el plano en revisión y pedir otra medición.`; Paso 3 registro con ambas fuentes, motivo y pendiente, cierre `Así lo retomas mañana.` + enlace a `/es/casos/retomar/` (EN `/cases/resume/`); Escape, atrás, enlaces directos, foco de retorno y sin JS verificados | Playwright: `#paso1` abre details; pasos 1→2→3; `Cerrar` devuelve foco a `data-role=1` y hash `#top` |
| `confianza` | Sustituido en todo el árbol (61 apariciones, ES/EN): `Tus archivos de proyecto se guardan localmente. Revisa qué datos compartes con tu herramienta de IA.` / `Your project files stay on your computer. Check what you share with your AI tool.`; ediciones separa Personal / asesoría de procesos / futura colaboración en diseño | Barrido completo sin ocurrencias antiguas; `verificar.py` v5; captura `v5/ediciones.png` |
| `video` | Sin `autoplay` en HTML; JS inicia solo si visible y sin `prefers-reduced-motion`; botón `Pausar animación` / `Reproducir animación`; pausa voluntaria recordada al salir/entrar del viewport; escucha cambios de preferencia; póster + fallback si falla; el mapa conserva su control `#pause` | Playwright: sin atributo autoplay; play/pausa/labels; reduced-motion pausado; sin JS imagen estable + acciones ocultas |

## 2. P1 implementados

| OBJ | Implementación | Evidencia |
|---|---|---|
| `movil` | Proporción completa de la ilustración; botón `Ampliar ilustración` con `<dialog>` accesible (título, zoom `Acercar/Alejar`, cierre, Esc, clic en fondo, retorno de foco); 5 etapas con acciones concretas y «Tú eliges la tarea y los documentos» | Playwright: dialog abre con foco dentro, zoom, Esc cierra y devuelve foco; captura `v5/home-m.png` (390 px) |
| `casos` | Seis títulos-pregunta en portada y en `/es/casos/` (ES/EN); bloque `Consultar sobre esta tarea` + identificador público `caso-<slug>` / `case-<slug>` en las 12 páginas de caso; copy para consultores «llévate la ficha» | `verificar.py` v5; captura `v5/caso.png` |
| `jerarquia` | Portada reordenada: promesa+ejemplo → casos → resultado Personal → asesoría (`#asesoria`) → «Cómo funciona por dentro» (`#por-dentro`: cómo funciona + mapa + prueba) → firma → banda de marca; enlace `Ver todos los casos` al cierre de la sección; Empezar con apoyo a «Todavía no»/«No estoy seguro» y acceso a asesoría/ficha; firma «Tus agentes cambian. Tus proyectos evolucionan. *Tu criterio permanece.*» | `verificar.py` v5; captura `v5/home.png` |
| `prueba` | `og:title` y descripción nuevos ES/EN; `og:image` unificado a `https://arqux.ai/assets/brand/og-image.png` (1200×630); canonical/hreflang recíproco verificados en las 58 rutas; captura oficial conservada con rótulo UI 0.8.0 | `verificar.py` (29 pares/58 rutas) y `kit_verifier.py` |
| `medicion` | Eventos de comprensión en `arqux:work` (ahora con `lang`): `example_start`, `example_finish`, `case_open`, `brief_copy`, `channel_open`; sin analítica activada ni PII | Analítica sigue `enabled:false`, `websiteId:''`; `verificar.py` |
| `paridad` | Variante inglesa oficial del arte del hero: `brand/ArqUX-Hero-v2-EN.mp4` → `assets/work/oficina-animada-en.mp4` (907.917 B, 1536×802, 250 fr, 20 fps, 12,5 s; rótulos «Access & permissions», «Memory & lessons» y flujo Prepare→Execute→Verify→Record→Continue) y póster `assets/work/oficina-compartida-en.webp` (1536×801, frame 0 oficial); la portada EN usa los activos `-en` (video, póster, fallback y modal) y se eliminó la nota de rótulos en español | `verificar.py` valida arte EN/ES por separado; Playwright EN: `oficina-animada-en.mp4`, «Pause animation», «Shared office illustration»; captura `v5/home-en.png` |

## 3. INVESTIGACION:HYPATIA aplicada

- `categoria`: antetítulo/meta/H1 alineados a «Tu espacio de trabajo con IA»; mapa como página POV; H1 y verificadores actualizados a la vez.
- `color`: solo tokens D1 y ámbar como acento (enlaces, realce de paso, bordes de foco); sin hex nuevos (allowlist de `verificar.py` intacta).
- `movimiento`: un solo elemento animado en el hero (video) + pulso sutil del flujo; control de pausa; sin animaciones adicionales.
- `ergonomia`: CTA de cierre por sección; «Ver todos los casos» al final; objetivos táctiles ≥44 px en controles nuevos; sin sticky que tape contenido.
- `confianza`: registro del paso 3 como prueba; micro-protocolo «Cómo comprobamos» (3 líneas) en acompañamiento/guidance; sin badges ni claims nuevos.
- `persona`: portada habla al dueño del problema; casos/empezar ofrecen la ficha reutilizable para consultores.
- `medicion`: señales de comprensión (ejemplo/caso/ficha/canal) antes que conversión; canal de correo discreto; dirección `contacto@arqux.ai` tomada de la documentación del proyecto (pendiente confirmación del Arquitecto antes de publicar).

## 4. Verificación

```
python3 fuente/build.py base-31-clean out      # determinista: diff 0 entre dos builds
python3 verificar.py .                          # 58 rutas/29 pares, 59 páginas frame OK, v5 OK, 1086 enlaces
python3 tests/kit_verifier.py .                 # OK | 58 páginas | 90 reglas de anclas
node --check assets/work/work.js                # OK
bash tests/run.sh kit                           # t30 571/0, t32 491/0, t33 197/0, t34 22/0, t35 82/0, validar 0 errores
                                                # t31 26/4 y t36 timeout: checks obsoletos que esperan mapa embebido en portada
                                                # (0 enlaces a topics y 0 nav.diagram también en baseline 147ca45)
```

Playwright (interacción real, 1280×900): video sin `autoplay`, play/pausa y etiquetas, modal + zoom + Esc + retorno de foco, ejemplo `#paso1→#paso2→#paso3`, foco final, mailto y copia de dirección, reduced-motion y sin-JS.
Capturas: `scratchpad/hypatia-shots/v5/{home,home-m,home-en,acomp,casos,ediciones,caso}.png`.

## 5. Limitaciones y pendientes

1. **Paridad EN del arte animado**: resuelta — variante inglesa del póster y del video (`oficina-compartida-en.webp`, `oficina-animada-en.mp4`) con rótulos y flujo en inglés; la portada EN referencia los activos `-en` y se eliminó la nota de rótulos en español.
2. **Buzón institucional**: `contacto@arqux.ai` operativo vía Email Forwarding gratuito de Namecheap → buzón de cuenta (alta 2026-12-25; MX `eforward*` + SPF `include:spf.efwd.registrar-servers.com`; solo recepción, no envía como `contacto@`; para responder como `contacto@` haría falta Private Email).
3. **Analítica**: sigue desactivada (noindex, robots Disallow, `enabled:false`); los hooks quedan listos sin activar.
4. **Validación humana**: test de 10 segundos con 5 personas ajenas a IA y mediciones de laboratorio/campo (LCP/CLS/INP) no ejecutados aquí.
5. **Tests obsoletos**: t31 (9 topics en portada, reduced motion keaps nav) y t36 (nav.diagram) esperan el mapa embebido anterior a v3.1; fallan igual en baseline.
6. **Publicación**: sin merge a `main`, sin despliegue; PR de `release/v5` por abrir tras push.
