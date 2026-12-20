# Video introductorio de ArqUX — guion y estructura (90 s, 6 escenas)

Documento de guion y ubicación del video introductorio corto del arranque de ArqUX. Describe qué se ve y qué se dice en 90 segundos, en lenguaje llano y sin jerga técnica. Es la referencia para producir el video y para publicarlo desde el propio sitio.

## Ubicación y publicación

- **Rótulo principal**: «Verlo en 90 segundos» (EN: «Watch it in 90 seconds») en `landing/es/empezar/index.html` y `landing/start/index.html`, con enlace al recurso del video.
- **Servido desde el propio sitio**: sin cookies de terceros ni reproductores embebidos de plataformas externas.
- **Portal local**: la sección de guía y tour del portal (`serve_ui`) y `/api/tour` enlazan este video junto con la guía `EMPIEZA-AQUI.md` y el tour guiado por Alfred (coordinación con el BLP-004 del producto).
- **Vuelta al bootstrap**: el enlace a `https://arqux.ai/bootstrap.md` se mantiene en las páginas de arranque.
- **Estado**: hasta que se publique el archivo de video en el sitio, el rótulo enlaza a este documento de guion y estructura (`/video/intro-90s.md`), que declara su propio estado. El video se produce a partir de este guion; su publicación no introduce cookies de terceros.

## Estructura (total 90 s)

| Escena | Tiempo | Duración | Mensaje llano (ES) | Mensaje llano (EN) | Pantalla sugerida |
|---|---|---|---|---|---|
| 1 | 0–10 s | 10 s | ArqUX ayuda a que tus agentes trabajen con orden: cada proyecto guarda sus decisiones y su evidencia en tu propio equipo. | ArqUX helps your agents work with order: every project keeps its decisions and its evidence on your own machine. | Plano limpio con la marca ArqUX y una frase; sin jerga ni siglas. |
| 2 | 10–25 s | 15 s | Le pides a tu agente que instale ArqUX y él se ocupa: prepara el plan, te pide permiso una sola vez y hace el resto. | You ask your agent to install ArqUX and it takes over: it prepares the plan, asks for your permission once and does the rest. | Pantalla «Estamos preparando la instalación…» y una única confirmación en lenguaje llano; después, el resultado con la versión fijada y su integridad verificada. |
| 3 | 25–45 s | 20 s | Tu espacio de trabajo queda en `arqux-workspace`, dentro de tu carpeta personal, y el portal local se abre en `http://127.0.0.1:43100/`. | Your workspace lives in `arqux-workspace`, inside your home folder, and the local portal opens at `http://127.0.0.1:43100/`. | Ventana del portal local con la guía y el tour; a la derecha, la carpeta `arqux-workspace` y su archivo `EMPIEZA-AQUI.md`. |
| 4 | 45–65 s | 20 s | Alfred te guía paso a paso: crea y registra tu primer proyecto contigo, sin que tengas que saber de gestión de proyectos. | Alfred guides you step by step: it creates and registers your first project with you, with no project-management know-how required. | Tour guiado en el portal; registro de un proyecto genérico del usuario (`mi-proyecto` / `my-project`) y confirmación visible de que quedó listo. |
| 5 | 65–80 s | 15 s | El gobierno queda a la vista: el ciclo, el plan de trabajo y la evidencia de lo hecho, en el mismo portal. | Governance becomes visible: the cycle, the work plan and the evidence of what was done, in the same portal. | Tablero del portal con un ciclo, un blueprint y la evidencia; sin cifras ni nombres de proyectos internos. |
| 6 | 80–90 s | 10 s | Tus proyectos son tuyos y privados: la instalación no trae ninguno. El siguiente paso es tuyo. | Your projects are yours and private: the installation brings none. The next step is yours. | Cierre con las dos ideas y un rótulo de siguiente acción (abrir el portal o empezar el tour). |

## Notas de producción

- Iconografía y tipografía: las del propio sitio (marca ArqUX), sin recursos de terceros ni cookies.
- Texto en pantalla y voz en off usan el mismo lenguaje llano; se ofrecen versiones ES y EN de cada escena.
- No se muestran proyectos internos ni datos reales de usuario; el proyecto de ejemplo es genérico (`mi-proyecto` / `my-project`).
- No se muestran trazas técnicas ni jerga de instalación; la escena 2 solo enseña el mensaje de preparación, la única confirmación y el resultado.
- Duración objetivo 90 s; admite subtítulos ES/EN sin cambiar las escenas.
