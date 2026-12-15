# Medición del portal arqux.ai — documento operativo (v1)

Implementación del contrato AGORA (orden `AGORA-Implementacion-analitica-arqux-ai.md`),
gobernada como LANDING-PAGE / CYCLE-07 / BLP-001. Estado: **inactiva por diseño**
(`enabled:false`) hasta la fase de activación con la instancia Umami real.

## Piezas

| Pieza | Archivo | Rol |
|---|---|---|
| Módulo | `assets/arqux-map/analytics.js` | Config única, gates, vista manual, 4 eventos, filtro previo al envío |
| Puente | `assets/arqux-map/mapa.js` | Resuelve alias → carga el módulo; despacha `arqux:install-copied` tras `writeText` exitoso |
| Marcado | `es/empezar/`, `start/` | `data-copy-kind="install"` en el botón del bloque de instalación |
| Pruebas | `tests/t36_analytics.py` | A01–A14 con receptor simulado (Playwright + interceptación) |

## Configuración (punto único: `CONFIG` en analytics.js)

```js
enabled:false          // puerta maestra — false = cero solicitudes al proveedor
scriptUrl:''           // src del fragmento que emite la instancia (…/script.js)
websiteId:''           // id público del sitio en la propiedad Umami
allowedHosts:['arqux.ai']
```

Atributos fijados al cargar el script: `data-auto-pageview="false"` (vista manual
única; **requiere Umami ≥ 3.2.0** — en v2.x evaluar `data-auto-track="false"` +
activación manual probada), `data-domains`, `data-exclude-hash="true"`,
`data-do-not-track="true"`, `data-before-send="arquxAnalyticsBeforeSend"`.

## Gates previos (antes de solicitar el script externo)

1. `enabled && scriptUrl && websiteId` completos.
2. `location.hostname ∈ allowedHosts` y HTTPS (excepción localhost/127.0.0.1).
3. Ruta canónica: `location.pathname` debe existir en `ROUTES` (tabla derivada de
   `tests/fixtures/rutas.csv` → columna `original`; nunca `data-page` —
   `editions`/`ediciones` diverge y `404.html` declara `data-page="docs"`).
4. Privacidad: `navigator.doNotTrack==='1'`, `navigator.globalPrivacyControl===true`
   (Umami no lo implementa; se chequea aquí) o `localStorage['arqux.analytics.optout']==='1'`.
5. Documento no redirigido por alias (lo decide `mapa.js` antes de inyectar el módulo).
6. Una sola inicialización por documento (`window.__arquxAnalyticsBooted`; bfcache seguro).
7. Vista previa del navegador (`document.prerendering`) → se difiere a `prerenderingchange`.

## Señales

| Tipo | Datos | Regla |
|---|---|---|
| Vista manual | `url` reconstruida (ruta + UTM válidos), `referrer`=origen, `title`≤200 | Una por documento válido, al cargar el rastreador |
| `map_interaction` | `lang`,`page`,`node` | Solo portada; los 9 nodos; destino normaliza idioma |
| `language_change` | `lang`,`page`,`to_lang` | `a.language[hreflang]`; nunca propaga UTM |
| `click_github` | `lang`,`page`,`target`,`placement` | Solo `github.com/FidelErnesto03/arqux*`; excluye arqux-landing, codec-cortex y otros repos |
| `copy_install` | `lang`,`page`,`method:'pypi'|'source'` | Solo botón `data-copy-kind="install"` tras `writeText` exitoso |

`target`: root (repo raíz) · docs (`docs/` en la ruta) · source (`src/`) ·
releases (`/releases`) · issues (`/issues`) · license (archivo `LICENSE`/`NOTICE`) · other.
`placement`: header · content · footer.

## Atribución UTM (allowlist estricta)

Válida solo si los 4 campos presentes, una vez cada uno: `utm_source=linkedin`,
`utm_medium=organic_social`, `utm_campaign=arqux_personal_90d`,
`utm_content=l01…l11` (regex `^l(0[1-9]|1[01])$`). Válida → la vista de entrada
lleva solo esos 4 parámetros; inválida/parcial/duplicada → vista limpia.
Los enlaces internos/de idioma nunca reciben UTM. La unión sesión→acciones
posteriores queda para el panel Umami (CYC-OBJ-2).

## Activación (fase 3, requiere instancia real)

1. Crear el sitio en Umami ≥ 3.2.0; copiar `websiteId` y `scriptUrl`.
2. Editar `CONFIG`: `enabled:true`, `scriptUrl`, `websiteId`. Nada más.
3. `bash tests/run.sh full` en verde; despliegue normal del portal.
4. Primera verificación en panel: vista de entrada con UTM de la pieza activa.

## Reversión

`enabled:false` en `CONFIG` → cero solicitudes al proveedor conservando el código.
Reversión total = merge revert del commit de la rama `feat/analytics-v1`.

## Pruebas

`python3 tests/t36_analytics.py` — 254 comprobaciones A01–A14; simula el receptor
(`__umami_stub.js` + `__umami_collect`) y fuerza `enabled` vía
`window.__ARQUX_ANALYTICS__` (costura de prueba documentada, **honrada solo en
localhost/127.0.0.1 — inerte en producción**). Forma parte de
`run.sh kit|full`. Evidencia con datos de prueba fuera del sitio publicado.

## Errata de la orden incorporada

- 39 documentos cargan `mapa.js` (el 39º es `404.html`); el gate de ruta canónica lo contiene.
- `data-auto-pageview` exige Umami ≥ 3.2.0 (plan B documentado arriba).
- GPC se respeta en `analytics.js`; `data-do-not-track` solo cubre DNT.
- `assets/app.js` tiene un `.copy-btn` muerto — ninguna página lo carga; sin conflicto.
