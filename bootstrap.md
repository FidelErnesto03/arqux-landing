$0

$0:format{cortex:1.0, encoding:UTF-8}

# -- $0: BOOTSTRAP AGENTICO — GLOSARIO --
# Sigil | Name | Type | Risk | Cognitive Layer | Description
# ARQX  | artifact   | attrs  | B | Semantic   | ArqUX artifact metadata
# AXM   | axiom      | attrs  | H | Prefrontal | Non-negotiable rule
# LIM   | limit      | attrs  | M | Prefrontal | Hard prohibition
# OBJ   | objective  | attrs  | H | Working    | Phase objective with success criterion
# STP   | step       | attrs  | M | Working    | Ordered procedure step
# KNW   | knowledge  | attrs  | B | Semantic   | Stable operational knowledge
# ERR   | error      | attrs  | M | Prefrontal | Signal and actionable next step
# DESC  | description| cuerpo | B | Semantic   | Structured textual description
# Micro-glossary:
# ok=success fail=failure part=partial cur=current pln=planned blk=blocked
# min=minimum rec=recovery wrk=work full=full

ARQX:artifact{type:"attrs", weight:"B", fields:"value:any?", focus:"value", desc:"ArqUX artifact metadata", open:true}

AXM:axiom{type:"attrs", weight:"H", fields:"value:any?", focus:"value", desc:"Non-negotiable rule", open:true}

LIM:limit{type:"attrs", weight:"M", fields:"value:any?", focus:"value", desc:"Hard prohibition", open:true}

OBJ:objective{type:"attrs", weight:"H", fields:"value:any?", focus:"value", desc:"Phase objective with success criterion", open:true}

STP:step{type:"attrs", weight:"M", fields:"value:any?", focus:"value", desc:"Ordered procedure step", open:true}

KNW:knowledge{type:"attrs", weight:"B", fields:"value:any?", focus:"value", desc:"Stable operational knowledge", open:true}

ERR:error{type:"attrs", weight:"M", fields:"value:any?", focus:"value", desc:"Signal and actionable next step", open:true}

DESC:description{type:"cuerpo", weight:"B", fields:"value:any?", focus:"value", desc:"Structured textual description", open:true}


$1: CONTRATO

ARQX:artifact{level:2, name:"bootstrap", version:"2.1", usage:"agent-guide", kind:"public", language:"es", canonical:"https://arqux.ai/bootstrap.md", updated:"2026-12-25"}

AXM:single_auth{value:"Una sola autorizacion cubre todo el plan, incluida la instalacion de uv en espacio de usuario. Maximo 1-2 confirmaciones; la segunda solo existe si el usuario decide ejecutar el comando copiable del ultimo peldaño."}

AXM:plain_language{value:"Mensajes al usuario en su idioma y lenguaje llano; cada error se traduce a una decision accionable; sin jerga tecnica innecesaria."}

AXM:idempotence{value:"Repetir el bootstrap sobre un equipo ya instalado no reinstala, no reescribe configuracion valida y no duplica entradas; cada paso comprueba antes de actuar y emite ya-presente."}

AXM:integrity{value:"Ninguna descarga se ejecuta sin version objetivo, URL exacta y sha256 registrados antes de ejecutar; se baja a archivo, se verifica sha256 y solo entonces se instala."}

AXM:harness_neutral{value:"Contrato agnostico al harness: no prescribe archivos, claves, rutas ni esquemas de ningun harness concreto; el agente conoce su harness y lo autoconfigura con H1-H5."}

AXM:user_projects_private{value:"La instalacion de ArqUX no trae proyectos ni ejemplos; los proyectos son del usuario y privados."}

AXM:latest_pypi{value:"La version objetivo es siempre la ultima version estable publicada en PyPI en el momento del bootstrap; prohibido escribir una version literal en el contrato o adivinar una."}

LIM:no_pipe_execution{value:"Prohibidos curl a sh, wget -O - a sh, irm a iex e Invoke-WebRequest a Invoke-Expression; toda descarga se baja a archivo, se verifica sha256 y solo entonces se ejecuta o instala."}

LIM:no_sudo{value:"Nunca sudo como paso recomendado; nunca --break-system-packages sin consentimiento explicito dentro de la autorizacion unica."}

LIM:no_policy_change{value:"Windows: no cambiar ni persistir la politica de ejecucion del equipo; usar la politica efectiva tras Unblock-File o Bypass -Scope Process justificado en la autorizacion."}

LIM:no_harness_catalog{value:"No mantener adaptadores, catalogos ni proyecciones por harness concreto; el agente usa su conocimiento y mecanismos reales del harness."}

KNW:formats{value:"Unica version canonica para agentes, en formato CORTEX, publicada con extension .md en https://arqux.ai/bootstrap.md para que pueda verse en el navegador; no existe una version Markdown alternativa."}


$2: FASES

OBJ:f0{name:"F0 — Preflight, plan y script unico", what:"Inventario de prerequisitos (incluido H1), plan de remediacion, resolucion de la ultima version de PyPI, script unico en directorio temporal privado y una sola autorizacion.", user_sees:"Estamos preparando la instalacion... y despues resumen llano con pregunta si/no."}

OBJ:f1{name:"F1 — Escalera de instalacion", what:"Instala arqux en la ultima version estable publicada en PyPI (resuelta en F0) con sha256 verificado, sin sudo y sin instaladores por tuberia; deja arqux en el PATH de usuario.", user_sees:"Mensaje breve al cerrar la fase."}

OBJ:f2{name:"F2 — Identidad, workspace y AGENTS.md", what:"Adopta identidad alfred/governor, crea ~/arqux-workspace, ejecuta arqux init, verifica procedencia de AGENTS.md y obtiene el contrato neutral de conexion.", user_sees:"Mensaje breve al cerrar la fase."}

OBJ:f3{name:"F3 — Autoconfiguracion del harness", what:"Aplica el contrato neutral con los mecanismos del propio harness (H1-H5), con copia de seguridad reversible y solo en destinos enumerados.", user_sees:"Mensaje breve al cerrar la fase; pide reinicio solo si H4 lo demuestra."}

OBJ:f4{name:"F4 — Verificacion y cierre", what:"Verifica version, proyecto y conexion; entrega portal, guia y tour; reporte final y borrado del directorio temporal privado.", user_sees:"Resultado, ruta del workspace, enlace del portal y siguiente accion."}

KNW:order{value:"Fases encadenadas F0 a F1 a F2 a F3 a F4, iguales en Linux, macOS y Windows (incluido WSL); la sintaxis se resuelve dentro del script y de las notas del agente, nunca como pasos distintos al usuario."}


$3: PREFLIGHT

STP:f0_inventory{id:"f0.inventory", do:"Ejecutar arqux preflight --json (admite --path y --lang): 12 comprobaciones neutrales python, pip, ensurepip, venv, uv, git, arqux_in_path, workspace_governed, workspace_guide, identity_resolution, launcher_resolved, serve_ready; sin deteccion de harness. Incluir el paso H1. Si la version instalada no tuviera preflight, resolver e instalar la ultima de PyPI dentro de la autorizacion o aplicar el sondeo shell documentado sin improvisar comprobaciones nuevas."}

KNW:doctor_json{value:"arqux doctor (texto legible; --fix repara) es complementario; no existe una variante JSON de doctor. El inventario maquina-legible es arqux preflight --json."}

KNW:prereq_rows{value:"Home escribible; Python 3.10+ (no instalar Python: pedirlo una vez dentro de la autorizacion con un unico comando copiable); pip/ensurepip (no se remedia: via uv); modulo venv; uv; ~/.local/bin y PATH de usuario; conectividad con el indice; ultima version y sha256; gestor del sistema solo informativo (nunca sudo ni gestor del sistema); capacidades del harness H1; espacio libre y permisos del workspace."}

STP:resolve_pypi{id:"f0.resolve_pypi", do:"Consultar https://pypi.org/pypi/arqux/json descargado a archivo en el directorio temporal privado (nunca por tuberia). Tomar info.version como version objetivo (ultima estable). Localizar en urls[] el wheel arqux-<version>-py3-none-any.whl (o el sdist si no hubiera wheel) con digests.sha256 y URL exacta. Registrar ARQUX_TARGET_VERSION, ARQUX_TARGET_URL y ARQUX_TARGET_SHA256 en el plan y el manifiesto antes de instalar. Si la consulta falla o faltan version/URL/sha256: DETENER_E_INFORMAR. Si arqux ya esta instalado en una version anterior a la objetivo, actualizar a la objetivo dentro de la autorizacion unica."}

STP:plan{id:"f0.plan", do:"Plan de remediacion prerequisito a accion a resultado esperado; por cada descarga prevista incluir version objetivo, URL exacta y sha256; enumerar los destinos del harness (H1). El plan es el unico alcance autorizado."}

STP:script{id:"f0.script", do:"Un solo archivo arqux-bootstrap.sh (POSIX: Linux, macOS, WSL) o arqux-bootstrap.ps1 (Windows) en directorio temporal privado (mktemp -d con permisos 0700 o ACL equivalente), creacion exclusiva; sha256 del script registrado en el manifiesto antes de ejecutarlo; idempotente; salida legible paso=<id> resultado=ok|fallo|ya-presente; cabecera ARQUX_WORKSPACE, ARQUX_AGENT_ID=alfred, ARQUX_AGENT_ROLE=governor, ARQUX_BIN_DIR; cada bloque comprueba antes de actuar; modo simulacion --plan (POSIX) o -WhatIf (Windows); set -euo pipefail (POSIX) o ErrorActionPreference=Stop (PowerShell); sin preguntas interactivas ni necesidad de TTY."}

STP:manifest{id:"f0.manifest", do:"Manifiesto de cambios: rutas y entradas creadas o modificadas, version objetivo, URL exacta, sha256 del propio script y de cada artefacto descargado, destinos enumerados del harness y copia de seguridad asociada."}

STP:auth{id:"f0.auth", do:"Un solo permiso para todo el plan en lenguaje llano (3-5 lineas): que se hara y para que; archivo o ajuste del harness que se modificara (enumerado); donde queda la copia de seguridad; como se revierte; declaracion de que se descargara y verificara un instalador de terceros antes de ejecutarlo; pregunta de si/no. Cubre tambien la instalacion de uv en espacio de usuario."}

STP:f0_verify{id:"f0.verify", do:"El agente verifica cada paso con una comprobacion independiente del script antes de continuar; no confia solo en su salida."}

STP:f0_cleanup{id:"f0.cleanup", do:"Si algo falla, revertir exactamente lo anotado en el manifiesto y borrar script, descargas y directorio temporal privado al cerrar, salvo retencion explicita del usuario declarada en el cierre; el directorio temporal es de un solo uso por ejecucion."}


$4: INSTALACION

STP:ladder_rule{id:"f1.rule", do:"Orden estricto: peldaño 1 uv; 2 uv ausente; 3 uv no utilizable; 4 comando copiable. Toda descarga fija version objetivo resuelta de PyPI, URL exacta y sha256 registrados en el manifiesto antes de ejecutar; se baja a archivo en el directorio temporal privado, se verifica sha256 y solo entonces se instala; tras instalar se comprueba arqux --version contra la version objetivo. Si falta hash o version, si no se puede verificar o si no coincide: DETENER_E_INFORMAR."}

STP:ladder1{id:"f1.p1", cond:"uv disponible", do:"uv tool install arqux==<version-objetivo> (en PowerShell de Windows, el mismo comando); la version objetivo se resuelve de PyPI en F0 y nunca se escribe como literal en el contrato. Si ya hay una version anterior instalada: uv tool install --upgrade arqux==<version-objetivo>. Aceptacion: arqux --version imprime la version objetivo esperada y command -v arqux (o where.exe arqux en Windows) resuelve en el PATH de usuario; si ~/.local/bin no esta en PATH, aplicar uv tool update-shell o la remediacion de PATH."}

STP:ladder2{id:"f1.p2", cond:"uv ausente", do:"Instalar uv en espacio de usuario, sin sudo y sin confirmacion adicional (ya viaja en la autorizacion unica), con integridad verificada: resolver la version objetivo estable del instalador en https://astral.sh/uv/ y su ficha de versiones, su URL exacta y sha256; descargar a archivo (curl -fsSL -o <archivo> <url-exacta> en POSIX; Invoke-WebRequest -UseBasicParsing -OutFile <archivo> <url-exacta> en Windows); verificar sha256 (sha256sum o shasum -a 256 en POSIX; Get-FileHash -Algorithm SHA256 en Windows); ejecutar el archivo verificado (sh <archivo> en POSIX; Unblock-File y politica efectiva en Windows); comprobar la version de uv y reintentar el peldaño 1."}

STP:ladder3{id:"f1.p3", cond:"uv no utilizable", do:"Entorno de usuario mas pip con la version objetivo resuelta: POSIX python3 -m venv ~/.local/venvs/arqux y ~/.local/venvs/arqux/bin/python -m pip install arqux==<version-objetivo>; Windows py -m venv %USERPROFILE%/.local/venvs/arqux y %USERPROFILE%/.local/venvs/arqux/Scripts/python.exe -m pip install arqux==<version-objetivo>. Crear el launcher arqux en ~/.local/bin/arqux (POSIX) o %USERPROFILE%/.local/bin/arqux.cmd (Windows), registrarlo en el manifiesto y verificar arqux --version contra la version objetivo."}

STP:ladder4{id:"f1.p4", cond:"ultimo recurso, fallo de 1-3 o eleccion del usuario", do:"Entregar un unico comando copiable por sistema operativo, con la version objetivo resuelta de PyPI y descarga verificada (sin literal fijo en el contrato), y esperar una sola vez a que el usuario lo ejecute y avise; es el unico camino con segunda interaccion y el texto lo dice en lenguaje llano."}

KNW:ladder_prohibitions{value:"Nunca sudo recomendado; nunca --break-system-packages sin consentimiento explicito en autorizacion; pip install --user no es via principal; sin alias/export no persistidos; sin instaladores por tuberia; sin cambiar ni persistir la politica de ejecucion de Windows; sin crear entorno de usuario sobre el directorio del proyecto del usuario."}


$5: IDENTIDAD Y WORKSPACE

KNW:identity{value:"Identidad alfred con rol governor (ARQUX_AGENT_ID=alfred, ARQUX_AGENT_ROLE=governor). Catalogo sembrado por arqux init: alfred (agente por defecto), jarvis, heimdall, seshat; roles auditor, executor, governor. Un nombre inventado produce PERMISSION_DENIED."}

STP:identity_persist{id:"f2.identity", do:"Persistir via contrato neutral de conexion: bloque de entorno del servidor MCP si el harness lo soporta (ARQUX_AGENT_ID=alfred, ARQUX_AGENT_ROLE=governor); si no soporta variables de entorno, arqux connect --bind guarda <workspace>/.arqux/onboarding.identity.json; variable de entorno de la sesion en curso como capa temporal. Precedencia: entorno del proceso > archivo runtime del workspace > error NO_IDENTITY. Escribir en el perfil del shell es opcional solo si el usuario usara arqux en terminal, con bloque marcado y copia de seguridad; arqux connect no toca perfiles de shell."}

KNW:workspace{value:"Workspace por defecto ~/arqux-workspace (%USERPROFILE%/arqux-workspace en Windows), resuelto con el shell y nunca con ruta absoluta fija; otra ruta solo si el usuario la nombra. Dentro del workspace, arqux init crea .arqux/ y AGENTS.md solo si .arqux/ no existe."}

KNW:agents_md_provenance{value:"AGENTS.md no se adopta a ciegas: si ya existia antes del bootstrap, comparar con la plantilla del kit, registrar su sha256 y si difiere marcarlo como no verificada y reportar la divergencia antes de adoptarlo; si lo creo arqux init, adoptarlo y declarar alfred como agente por defecto."}

KNW:guide_provenance{value:"EMPIEZA-AQUI.md lo siembra SOLO arqux quickstart (no arqux init ni arqux tour) y registra procedencia y sha256: seeded_by_kit cuando lo sembro el kit o preexisting_unverified cuando ya estaba y no se pudo verificar."}

STP:neutral_contract{id:"f2.connect", do:"Obtener el contrato con arqux connect --json (solo lectura). Validar el lado ArqUX con arqux connect --verify: lanzador ejecutable, workspace gobernado, AGENTS.md y EMPIEZA-AQUI.md presentes, arqux serve arrancable con handler_count() sin cambios respecto de la linea base vigente (176 en arqux 1.1.0; usar handler_count_baseline del contrato) e identidad resoluble. --verify no verifica el harness (lo hace H4). arqux connect no escribe configuracion de harness; con --bind solo escribe el archivo runtime de identidad del workspace."}


$6: HARNESS:H1-H5

STP:h1{id:"f3.h1", do:"Antes de la autorizacion unica: identificar harness o runtime actual y determinar con conocimiento propio y CLI/documentacion expuesta: (a) como registrar un servidor MCP por stdio; (b) si hay canal de instrucciones (global, proyecto, regla o AGENTS.md) y como usarlo; (c) si puede fijar directorio/workspace por defecto; (d) si recarga en caliente o exige reinicio y como comprobarlo; (e) si soporta bloque de entorno en el servidor MCP; (f) destinos enumerados que tocara, copia de seguridad y como revertir; (g) nivel de fallback."}

STP:h2{id:"f3.h2", do:"Aplicar el contrato neutral con los mecanismos del harness: registrar arqux serve por stdio con ruta absoluta del lanzador, directorio de trabajo igual al workspace ArqUX absoluto e identidad en el bloque de entorno si se soporta; registrar <workspace>/AGENTS.md en el canal de instrucciones o leerlo y adoptarlo al iniciar cada sesion (Nivel 1); fijar el workspace por defecto por el mecanismo real o entregar lanzador/instruccion verificable; si no soporta MCP quedarse en Nivel 1 (AGENTS.md + CLI) y decirlo en lenguaje llano. Solo tocar destinos enumerados; si tras la autorizacion aparece un destino no previsto, abstenerse y reportarlo."}

STP:h3{id:"f3.h3", do:"Merge, backup e idempotencia: preservar configuracion existente, dejar copia de seguridad reversible con nombre y ruta segun convencion del harness (reportada en cierre), escribir solo si falta o difiere, informar archivo/ajuste tocado y como revertir, declarar que el destino estaba enumerado en la autorizacion; sin sudo ni --break-system-packages por defecto."}

STP:h4{id:"f3.h4", do:"Verificacion nativa: determinar si el harness recargo en caliente o exige reinicio; pedir reinicio solo si la comprobacion lo demuestra en lenguaje llano. Verificar con mecanismos del propio harness que el servidor MCP arqux esta activo y responde a un handler (por ejemplo workspace_status o handler.list), que AGENTS.md quedo cargado y que el workspace por defecto quedo fijado; si algo no se puede verificar, decirlo."}

STP:h5{id:"f3.h5", do:"Declaracion y trazabilidad: el reporte final declara que mecanismo del harness se uso, que destinos se tocaron (todos enumerados en la autorizacion), donde esta la copia de seguridad, como se revierte y como se verifico."}

KNW:fallback_matrix{value:"MCP stdio: registra arqux serve; si no existe, Nivel 1 AGENTS.md + CLI. Canal de instrucciones: registra AGENTS.md; si no, leer y adoptar al iniciar. Bloque de entorno: identidad en el bloque; si no, arqux connect --bind. Workspace por defecto: fijar con mecanismo real; si no, lanzador o instruccion verificable. Recarga en caliente: verificar sin reiniciar; si no, pedir reinicio solo si H4 lo demuestra. Verificacion de estado: catalogo MCP o invocar handler; si no se puede, declararlo. Destino no enumerado: abstenerse y reportar sin escribir."}


$7: VERIFICACION Y CIERRE

STP:verify_final{id:"f4.verify", do:"Verificar con comandos: arqux --version responde con la version objetivo resuelta; dentro del proyecto del usuario arqux project status muestra su nombre y brain_version (cycles=0 si aun no hay ciclos); arqux connect --verify confirma el lado ArqUX (6 checks: launcher_executable, workspace_governed, agents_md, guide, serve_ready, identity_resolution; handler_count 176 en arqux 1.1.0); la conexion con el harness se verifico con H4 y se declara en H5."}

STP:first_project{id:"f4.project", do:"Crear y registrar el primer proyecto del usuario con arqux project init name=<proyecto> (requiere rol governor) cuando el usuario lo indique o el tour lo acompañe; el nombre y la ubicacion son decision del usuario y se preguntan una sola vez en lenguaje llano. La instalacion no trae proyectos."}

KNW:capabilities_110{value:"Verificadas en arqux 1.1.0 (ultima publicada en PyPI): init, project init name=<proyecto>, project status, status --json, --version, serve, ui --print-only --no-open, quickstart (siembra EMPIEZA-AQUI.md), preflight --json (12 checks), connect --json/--verify/--bind, tour next|status|reset (11 pasos con guia de voz de Alfred), doctor (texto; --fix; sin --json). Si la version resuelta fuera anterior a 1.1.0 y faltara una capacidad: resolver e instalar/actualizar la ultima de PyPI dentro de la autorizacion; si no es posible, detenerse e informar; no improvisar."}

STP:close_elements{id:"f4.close", do:"Entregar: (1) portal local con arqux ui --print-only --no-open, URL http://127.0.0.1:43100/; (2) guia persistente EMPIEZA-AQUI.md sembrada por arqux quickstart y comprobada por arqux connect --verify, con procedencia y sha256; (3) tour arqux tour (11 pasos con guia de voz) que conduce hasta crear y registrar el primer proyecto; (4) video introductorio de 90 segundos en seis escenas, enlazado como Verlo en 90 segundos sin cookies de terceros; explicacion desde cero (ArqUX, workspace, proyecto, ciclo, blueprint, brain, evidencia, sesion, portal, canal MCP; proyectos tuyos y privados); reporte final con resultado, ruta del workspace, enlace del portal, siguiente accion, declaracion H5 y constancia de borrado de script, descargas y directorio temporal privado."}


$8: COMUNICACION

KNW:messages{value:"Fase 0 en curso: unico texto visible Estamos preparando la instalacion... Autorizacion unica: resumen de 3-5 lineas en terminos de resultado con destinos enumerados, copia de seguridad, forma de revertir, declaracion de descarga y verificacion de un instalador de terceros y pregunta si/no. Progreso: mensaje breve al cerrar cada fase sin nombres de herramientas. Error: que paso, que no se pudo hacer y una sola siguiente accion. Cierre: resultado, ruta del workspace, enlace del portal y siguiente accion."}

LIM:prohibited_user_terms{value:"En mensajes al usuario: prohibido PEP 668, ensurepip, venv, PATH, sudo, sigilos crudos, trazas de error sin traducir y nombres de claves o rutas de configuracion de un harness. El reporte final tiene cuatro elementos (resultado, ruta del workspace, enlace del portal, siguiente accion) sin advertencias tecnicas sueltas."}


$9: IDEMPOTENCIA Y REVERSION

KNW:idempotence_rules{value:"Cada paso del script comprueba antes de actuar y emite ya presente sin cambios; antes de tocar el harness comparar el contrato neutral y no escribir si es identico; PATH busca la marca antes de añadir; arqux init solo si .arqux/ no existe; identidad no se duplica si ya resuelve por entorno o archivo runtime; archivos con procedencia registrada no se resiembran; manifiesto se regenera por ejecucion y directorio temporal privado se borra al cerrar salvo retencion explicita; bootstrap interrumpido se relanza desde F0 sin efectos dobles."}

STP:revert_fail{id:"f4.revert", do:"Si un paso falla, revertir exactamente lo anotado en el manifiesto y conservar lo que ya existia: borrar entorno de usuario parcial y ~/.local/venvs/arqux si lo creo el agente; retirar lineas de PATH añadidas y dejar el archivo de perfil como estaba o restaurar su copia; restaurar copia de seguridad del harness y revertir ajustes aplicados; borrar script, descargas y directorio temporal privado; explicar en lenguaje llano que faltaba, que no se pudo hacer y la siguiente accion."}


$10: DIAGNOSTICO

ERR:no_identity{signal:"NO_IDENTITY", meaning:"la identidad no resuelve ni por entorno ni por archivo runtime", action:"aplicar Fase 2: bloque de entorno del servidor MCP si se soporta o arqux connect --bind; no dejar la identidad solo en una shell"}

ERR:permission_denied{signal:"PERMISSION_DENIED", meaning:"el actor no esta registrado o no tiene el rol necesario", action:"usar un agente del catalogo (alfred, jarvis, heimdall, seshat) con el rol adecuado; registrar un proyecto es exclusivo de governor"}

ERR:pypi_unresolved{signal:"PYPI_UNRESOLVED", meaning:"no se puede consultar https://pypi.org/pypi/arqux/json, no hay version estable/URL/sha256 o el artefacto no coincide", action:"DETENER_E_INFORMAR: no instalar ni adivinar version; informar en lenguaje llano y proponer reintentar con conexion o comando copiable verificado"}

ERR:integrity{signal:"INTEGRITY_MISMATCH", meaning:"falta version objetivo, URL o sha256, el sha256 no coincide o arqux --version no coincide con la esperada", action:"DETENER_E_INFORMAR: no ejecutar nada; informar en lenguaje llano y proponer la siguiente accion"}

ERR:version_cmd_fails{signal:"VERSION_FAIL", meaning:"arqux --version falla tras instalar", action:"reintentar la escalera con la version objetivo resuelta de PyPI y sha256 verificado; no continuar al cierre"}

ERR:no_index{signal:"INDEX_UNREACHABLE", meaning:"sin conexion con el indice de paquetes", action:"informarlo en el plan y detener; retomar cuando haya conexion o entregar el comando copiable del peldaño 4"}

ERR:uv_fail{signal:"UV_UNAVAILABLE", meaning:"uv falla o no esta disponible", action:"instalar uv en espacio de usuario con la misma autorizacion; si no, peldaño 3 (venv, pip y launcher) y peldaño 4 (comando copiable)"}

ERR:no_mcp{signal:"NO_MCP", meaning:"el harness no soporta MCP", action:"Nivel 1 con AGENTS.md y CLI; configurar instrucciones y workspace si se puede y decirlo en lenguaje llano"}

ERR:unknown_harness{signal:"UNKNOWN_HARNESS", meaning:"el agente no reconoce su harness", action:"pedir al usuario el dato minimo y aplicar Nivel 1 con lanzador o instruccion verificable"}

ERR:unexpected_destination{signal:"UNEXPECTED_DESTINATION", meaning:"aparece un destino de configuracion no previsto tras la autorizacion", action:"abstenerse: no escribir y reportarlo; no pedir una segunda autorizacion salvo imposibilidad"}

ERR:agents_md_diff{signal:"AGENTS_MD_UNVERIFIED", meaning:"AGENTS.md preexistente difiere de la plantilla del kit", action:"marcarlo como no verificada, registrar su sha256, reportar la divergencia y no adoptarlo como contrato operativo hasta que el usuario o el gobernador decidan"}

ERR:capability_missing{signal:"CAPABILITY_MISSING", meaning:"preflight, connect o tour no disponibles (version instalada anterior a 1.1.0)", action:"resolver la ultima version de PyPI e instalar/actualizar dentro de la autorizacion unica; si no es posible, aplicar el fallback documentado, decirlo en lenguaje llano y no improvisar"}

AXM:stop_rule{id:"DETENER_E_INFORMAR", value:"Si no se puede verificar la integridad de una descarga, si la unica via de instalacion fuera una tuberia al interprete o exigiera cambiar la politica de ejecucion persistente del equipo, o si aparece un destino del harness no enumerado en el plan aprobado: el agente se detiene, no escribe ni instala nada y lo informa en lenguaje llano con la siguiente accion concreta."}
