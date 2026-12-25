# ArqUX · Guía de instalación para agentes — CORTEX única y última versión de PyPI

**Rama:** `release/v5.1` (base `5439f6b`) · **Tarea:** T-009 · **Fecha:** 25 diciembre 2026
**Estado:** implementado y verificado en local; sin merge a `main` ni publicación.

## 1 · Verificación de la guía contra `arqux` 1.1.0 (última publicada en PyPI)

Se descargó e inspeccionó el wheel `arqux-1.1.0-py3-none-any.whl` (publicado 2026-12-24; `Requires-Python >=3.10`; dependencias `mcp`, `codec-cortex`, `jsonschema`, `click`, `rich`). Hallazgos que corregían la guía anterior (`1.0.1`):

| Punto | Guía anterior | Realidad verificado en 1.1.0 |
|---|---|---|
| Versión | `arqux==1.0.1` literal en Peldaño 1, Peldaño 3 y páginas | Última estable de PyPI = **1.1.0**; el contrato no debe fijar versión literal: se resuelve en Fase 0 |
| `arqux preflight --json` | «planificada en BLP-004 / pendiente» | **Existe** (`preflight.py`; 12 comprobaciones neutrales) |
| `arqux connect --json/--verify/--bind` | «planificada / pendiente» | **Existe** (`connect.py`; `--verify` con 6 checks) |
| `arqux tour` (11 pasos) | «dependencia pendiente BLP-004» | **Existe** (`tour.py`; `tour next|status|reset`; 11 pasos) |
| `arqux quickstart` | «amplía BLP-004» | **Existe** y siembra `EMPIEZA-AQUI.md` (`seeded_by_kit`) |
| `arqux doctor --json` | citado como inventario JSON | **No existe** `--json` en `doctor` (solo texto y `--fix`); el inventario JSON es `arqux preflight --json`; sí existe `arqux status --json` |
| Baseline handlers | `hoy 143` | **`HANDLER_COUNT_BASELINE = 176`** en 1.1.0 (el contrato emite `handler_count_baseline`) |
| `arqux ui --print-only --no-open`, `arqux init`, `arqux project init/status`, `arqux serve`, `arqux --version` | existentes | Confirmados |

## 2 · Una sola versión: CORTEX publicado como `bootstrap.md`

- **Eliminada la versión Markdown paralela.** Existe un único documento: `bootstrap.md`, cuyo contenido es **CORTEX 1.0** (`$0:format{cortex:1.0, encoding:UTF-8}`), publicado con extensión `.md` para que se pueda ver en el navegador.
- **Sin `bootstrap.cortex`**: no hay archivo duplicado ni segunda fuente de verdad.
- Secciones del documento: `$1 CONTRATO` (axiomas y límites), `$2 FASES` (F0–F4), `$3 PREFLIGHT`, `$4 INSTALACION` (escalera), `$5 IDENTIDAD Y WORKSPACE`, `$6 HARNESS:H1-H5`, `$7 VERIFICACION Y CIERRE`, `$8 COMUNICACION`, `$9 IDEMPOTENCIA Y REVERSION`, `$10 DIAGNOSTICO`.
- Validación: `/home/vatrox/.local/share/uv/tools/arqux/bin/python -m codec_cortex validate bootstrap.md` → **valid**.

## 3 · Última versión de PyPI resuelta en el momento (sin versión específica)

Regla integrada en el contrato (Fase 0) y en la escalera:

1. `GET https://pypi.org/pypi/arqux/json` descargado a archivo en el directorio temporal privado (nunca por tubería).
2. Tomar `info.version` como **versión objetivo** (última estable publicada; hoy 1.1.0).
3. Localizar en `urls[]` el wheel `arqux-<versión>-py3-none-any.whl` (o sdist si no hubiera wheel) con su `digests.sha256` y URL exacta.
4. Registrar `ARQUX_TARGET_VERSION`, `ARQUX_TARGET_URL`, `ARQUX_TARGET_SHA256` en el plan y el manifiesto antes de instalar; si la consulta falla o falta versión/URL/sha256 → `DETENER_E_INFORMAR`.
5. Peldaño 1 (`uv`): `uv tool install arqux==<versión-objetivo>` (y `--upgrade` si ya había una anterior); Peldaño 3 (venv+pip): `pip install arqux==<versión-objetivo>`; Peldaño 4: comando copiable con la versión objetivo resuelta. Ningún literal de versión queda en el contrato.
6. Tras instalar, `arqux --version` debe coincidir con la versión objetivo.

## 4 · Páginas de instalación actualizadas (`/es/empezar/` y `/start/`)

- **Petición para agentes:** `Sigue https://arqux.ai/bootstrap.md: ... instala la última versión de ArqUX publicada en PyPI con su sha256 verificado ...` / EN equivalente (`... install the latest ArqUX version published on PyPI with its sha256 verified ...`).
- **Enlace único** a la guía: `<a href="/bootstrap.md">La guía completa para agentes (CORTEX)</a>` / `The full agent guide (CORTEX)` (sin enlace «versión Markdown»).
- **Paso a paso, instalar:** `uv tool install --upgrade arqux` + `arqux --version` (sin `==1.0.1`); texto: «con la última versión publicada en PyPI: uv resuelve la versión más reciente, valida la integridad del paquete y deja arqux en tu carpeta de usuario» (EN equivalente). `arqux --version` muestra la versión instalada.
- Se eliminó «cuando está disponible» tras `arqux connect --bind` (disponible desde 1.1.0).

## 5 · Evidencia local

- `python3 fuente/build.py` doble pasada: **determinista (diff 0)**.
- `python3 verificar.py .`: verde; incluye checklist v5/v5.1 y bloque bootstrap: `bootstrap.md` existe, **no existe `bootstrap.cortex`**, contiene CORTEX (`$0:format{cortex:1.0`), resolución PyPI (`pypi.org/pypi/arqux/json`, `info.version`, `digests.sha256`, `ARQUX_TARGET_SHA256`), `preflight --json`, `connect --verify`, `tour next|status|reset`, baseline 176, y en las páginas `bootstrap.md` + `uv tool install --upgrade arqux` sin `1.0.1` ni referencias a `.cortex`.
- `python3 tests/kit_verifier.py .`: **OK | 58 páginas | 90 reglas**; `node --check assets/work/work.js`: OK.
- `codec_cortex validate bootstrap.md`: **valid**.
- Suite repo (servidor 8137): t30 571/0, t32 491/0, t33 197/0, t34 22/0, t35 82/0, `validar_discurso` 0 errores (t31/t36 siguen siendo checks obsoletos del mapa embebido, igual que baseline).
- Playwright: en `/es/empezar/` y `/start/`, la petición contiene la URL de la guía y la mención a la última versión de PyPI; el botón Copiar copia la petición con `bootstrap.md`; el paso manual muestra `uv tool install --upgrade arqux` sin pin; enlace único a `/bootstrap.md`; sin errores de consola.
- Servidor local único 8010: `GET /bootstrap.md` → 200 (CORTEX visible como `.md`).

## 6 · Límites y pendientes

- No se ejecutó instalación real de `arqux` 1.1.0 ni bootstrap agéntico end-to-end (se inspeccionó el wheel y los comandos/opciones de la versión publicada).
- Sin merge a `main` ni publicación; el prompt publicado cambia al mergear `release/v5.1`.
- `arqux.dev` sin DNS y `contacto@arqux.ai` por forwarding gratuito (solo recepción) siguen como se documentó en la revisión anterior.
