$0

$0:format{cortex:1.0, encoding:UTF-8}

# -- $0: AGENTIC BOOTSTRAP — GLOSSARY --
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


$1: CONTRACT

ARQX:artifact{level:2, name:"bootstrap", version:"2.2", usage:"agent-guide", kind:"public", language:"en", canonical:"https://arqux.ai/bootstrap.md", updated:"2026-12-25"}

AXM:execution_language{value:"This guide is written in English. The execution language is the language of the initial user request (the selected language: Spanish or English). Every user-facing output — plan, single authorization, progress, errors, close/report and plain-language explanation — MUST be produced in the execution language. Never switch the user to English because this guide is in English; internal agent notes may stay in English."}

AXM:single_auth{value:"A single authorization covers the whole plan, including installing uv in user space. Maximum 1-2 confirmations; the second one exists only if the user chooses to run the copyable command of the last rung themselves."}

AXM:plain_language{value:"User-facing messages in the execution language and plain language; every error is translated into one actionable decision; no unnecessary technical jargon."}

AXM:idempotence{value:"Running the bootstrap again on an already installed machine does not reinstall, does not rewrite valid configuration and does not duplicate entries; every step checks before acting and reports already-present."}

AXM:integrity{value:"No download is executed without target version, exact URL and sha256 recorded before execution; download to a file, verify sha256 and only then install."}

AXM:harness_neutral{value:"Harness-agnostic contract: it does not prescribe files, keys, paths or configuration schemas for any concrete harness; the agent knows its harness and self-configures it with H1-H5."}

AXM:user_projects_private{value:"ArqUX installation ships no projects or examples; projects belong to the user and are private."}

AXM:latest_pypi{value:"The target version is always the latest stable version published on PyPI at bootstrap time; writing a literal version in the contract or guessing one is forbidden."}

LIM:no_pipe_execution{value:"Forbidden: curl to sh, wget -O - to sh, irm to iex and Invoke-WebRequest to Invoke-Expression; every download goes to a file, its sha256 is verified and only then it is executed or installed."}

LIM:no_sudo{value:"Never sudo as a recommended step; never --break-system-packages without explicit consent inside the single authorization."}

LIM:no_policy_change{value:"Windows: never change or persist the machine execution policy; use the effective policy after Unblock-File or Bypass -Scope Process justified in the authorization."}

LIM:no_harness_catalog{value:"Do not maintain adapters, catalogs or projections for concrete harnesses; the agent uses its own knowledge and the real mechanisms of its harness."}

KNW:formats{value:"Single canonical guide for agents, written in CORTEX with English implementation and published with .md extension at https://arqux.ai/bootstrap.md so it can be viewed in a browser; there is no alternative Markdown version."}

KNW:language_contract{value:"The initial instruction is written in the selected language (Spanish on /es/empezar/, English on /start/) and explicitly orders running the entire process in that language. The agent derives the execution language from that instruction and keeps it for every user message and deliverable."}


$2: PHASES

OBJ:f0{name:"F0 — Preflight, plan and single script", what:"Prerequisite inventory (including H1), remediation plan, latest PyPI version resolution, single script in a private temporary directory and a single authorization.", user_sees:"We are preparing the installation... and then a plain-language summary with a yes/no question in the execution language."}

OBJ:f1{name:"F1 — Installation ladder", what:"Installs arqux at the latest stable version published on PyPI (resolved in F0) with verified sha256, without sudo and without pipe installers; leaves arqux in the user PATH.", user_sees:"Brief message at the end of the phase in the execution language."}

OBJ:f2{name:"F2 — Identity, workspace and AGENTS.md", what:"Adopts the alfred/governor identity, creates ~/arqux-workspace, runs arqux init, verifies AGENTS.md provenance and obtains the neutral connection contract.", user_sees:"Brief message at the end of the phase in the execution language."}

OBJ:f3{name:"F3 — Harness self-configuration", what:"Applies the neutral contract with the harness own mechanisms (H1-H5), with reversible backup and only in listed destinations.", user_sees:"Brief message at the end of the phase; requests a restart only if H4 proves it."}

OBJ:f4{name:"F4 — Verification and closure", what:"Verifies version, project and connection; delivers portal, guide and tour; final report and cleanup of the private temporary directory.", user_sees:"Result, workspace path, portal link and next action in the execution language."}

KNW:order{value:"Chained phases F0 to F1 to F2 to F3 to F4, identical on Linux, macOS and Windows (including WSL); syntax differences are resolved inside the script and the agent notes, never presented to the user as different steps."}


$3: PREFLIGHT

STP:f0_inventory{id:"f0.inventory", do:"Run arqux preflight --json (accepts --path and --lang): 12 neutral machine and product checks python, pip, ensurepip, venv, uv, git, arqux_in_path, workspace_governed, workspace_guide, identity_resolution, launcher_resolved, serve_ready; no harness detection. Include step H1. If the installed version lacks preflight, resolve and install the latest PyPI version within the authorization or apply the documented shell probing without inventing new checks."}

KNW:doctor_json{value:"arqux doctor (plain text; --fix repairs) is complementary; doctor has no JSON mode. The machine-readable inventory is arqux preflight --json."}

KNW:prereq_rows{value:"Writable home; Python 3.10+ (do not install Python: request it once inside the authorization with a single copyable command); pip/ensurepip (not remediated: use uv path); venv module; uv; ~/.local/bin and user PATH; package index connectivity; latest version and sha256; system package manager only informational (never sudo or system manager); harness capabilities H1; free space and workspace permissions."}

STP:resolve_pypi{id:"f0.resolve_pypi", do:"Query https://pypi.org/pypi/arqux/json downloaded to a file in the private temporary directory (never through a pipe). Take info.version as target version (latest stable). Find in urls[] the wheel arqux-<version>-py3-none-any.whl (or the sdist if no wheel exists) with its digests.sha256 and exact URL. Record ARQUX_TARGET_VERSION, ARQUX_TARGET_URL and ARQUX_TARGET_SHA256 in the plan and manifest before installing. If the query fails or version/URL/sha256 is missing: DETENER_E_INFORMAR. If arqux is already installed at a version older than the target, update to the target within the single authorization."}

STP:plan{id:"f0.plan", do:"Remediation plan prerequisite to action to expected result; for every planned download include target version, exact URL and sha256; list the harness destinations (H1). The plan is the only authorized scope. Render the plan in the execution language."}

STP:script{id:"f0.script", do:"One single file arqux-bootstrap.sh (POSIX: Linux, macOS, WSL) or arqux-bootstrap.ps1 (Windows) in a private temporary directory (mktemp -d with 0700 permissions or equivalent ACL), exclusive creation; sha256 of the script recorded in the manifest before running it; idempotent; readable output paso=<id> resultado=ok|fallo|ya-presente; header ARQUX_WORKSPACE, ARQUX_AGENT_ID=alfred, ARQUX_AGENT_ROLE=governor, ARQUX_BIN_DIR; every block checks before acting; simulation mode --plan (POSIX) or -WhatIf (Windows); set -euo pipefail (POSIX) or ErrorActionPreference=Stop (PowerShell); no interactive questions and no TTY requirement."}

STP:manifest{id:"f0.manifest", do:"Change manifest: paths and entries created or modified, target version, exact URL, sha256 of the script and of every downloaded artifact, listed harness destinations and associated backup copy."}

STP:auth{id:"f0.auth", do:"A single permission for the whole plan in plain language and execution language (3-5 lines): what will be done and why; harness file or setting to modify (listed); where the backup is; how to revert; statement that a third-party installer will be downloaded and verified before running; yes/no question. It also covers installing uv in user space."}

STP:f0_verify{id:"f0.verify", do:"The agent verifies every step with an independent check before continuing; it does not trust the script output alone."}

STP:f0_cleanup{id:"f0.cleanup", do:"If anything fails, revert exactly what the manifest records and delete the script, downloads and private temporary directory on close, unless the user explicitly requests retention and declares it in the closure; the private temporary directory is single-use per run."}


$4: INSTALLATION

STP:ladder_rule{id:"f1.rule", do:"Strict order: rung 1 uv; rung 2 uv absent; rung 3 uv unusable; rung 4 copyable command. Every download fixes the target version resolved from PyPI, exact URL and sha256 recorded in the manifest before executing; it is downloaded to a file in the private temporary directory, sha256 is verified, and only then installed; after installing, verify arqux --version against the target version. If hash or version is missing, cannot be verified, or does not match: DETENER_E_INFORMAR."}

STP:ladder1{id:"f1.p1", cond:"uv available", do:"uv tool install arqux==<target-version> (Windows PowerShell: same command); the target version is resolved from PyPI in F0 and is never written as a literal in the contract. If an older version is already installed: uv tool install --upgrade arqux==<target-version>. Acceptance: arqux --version prints the expected target version and command -v arqux (or where.exe arqux on Windows) resolves in the user PATH; if ~/.local/bin is not in PATH, apply uv tool update-shell or the PATH remediation."}

STP:ladder2{id:"f1.p2", cond:"uv absent", do:"Install uv in user space, without sudo and without an extra confirmation (already inside the single authorization), with verified integrity: resolve the stable target version of the installer at https://astral.sh/uv/ and its version page, exact URL and sha256; download to a file (curl -fsSL -o <file> <exact-url> on POSIX; Invoke-WebRequest -UseBasicParsing -OutFile <file> <exact-url> on Windows); verify sha256 (sha256sum or shasum -a 256 on POSIX; Get-FileHash -Algorithm SHA256 on Windows); execute the verified file (sh <file> on POSIX; Unblock-File and effective policy on Windows); check the installed uv version and retry rung 1."}

STP:ladder3{id:"f1.p3", cond:"uv unusable", do:"User environment plus pip with the resolved target version: POSIX python3 -m venv ~/.local/venvs/arqux and ~/.local/venvs/arqux/bin/python -m pip install arqux==<target-version>; Windows py -m venv %USERPROFILE%/.local/venvs/arqux and %USERPROFILE%/.local/venvs/arqux/Scripts/python.exe -m pip install arqux==<target-version>. Create the arqux launcher in ~/.local/bin/arqux (POSIX) or %USERPROFILE%/.local/bin/arqux.cmd (Windows), record it in the manifest and verify arqux --version against the target version."}

STP:ladder4{id:"f1.p4", cond:"last resort, failure of rungs 1-3 or user choice", do:"Deliver a single copyable command per operating system, with the target version resolved from PyPI and verified download (no literal fixed in the contract), and wait once for the user to run it and report back; this is the only path with a second interaction and the text says so in plain language and execution language."}

KNW:ladder_prohibitions{value:"Never recommend sudo; never --break-system-packages without explicit consent in the authorization; pip install --user is not the main path; no non-persisted aliases or exports; no pipe installers; never change or persist the Windows execution policy; never create a user environment inside the user project directory."}


$5: IDENTITY AND WORKSPACE

KNW:identity{value:"Identity alfred with role governor (ARQUX_AGENT_ID=alfred, ARQUX_AGENT_ROLE=governor). Catalog seeded by arqux init: alfred (default agent), jarvis, heimdall, seshat; roles auditor, executor, governor. An invented name yields PERMISSION_DENIED."}

STP:identity_persist{id:"f2.identity", do:"Persist through the neutral connection contract: MCP server environment block if the harness supports it (ARQUX_AGENT_ID=alfred, ARQUX_AGENT_ROLE=governor); if it does not support environment variables, arqux connect --bind stores <workspace>/.arqux/onboarding.identity.json; environment variables of the current session as a temporary layer. Precedence: process environment > workspace runtime file > NO_IDENTITY error. Writing to the shell profile is optional only if the user will use arqux in a terminal, with a marked block and backup; arqux connect never touches shell profiles."}

KNW:workspace{value:"Default workspace ~/arqux-workspace (%USERPROFILE%/arqux-workspace on Windows), resolved with the shell and never with a fixed absolute path; another path only if the user names it. Inside the workspace, arqux init creates .arqux/ and AGENTS.md only if .arqux/ does not exist."}

KNW:agents_md_provenance{value:"AGENTS.md is not adopted blindly: if it existed before the bootstrap, compare it with the kit template, record its sha256 and if it differs mark it as unverified and report the divergence before adopting it; if arqux init created it, adopt it and declare alfred as default agent."}

KNW:guide_provenance{value:"EMPIEZA-AQUI.md is seeded ONLY by arqux quickstart (not by arqux init or arqux tour) and records provenance and sha256: seeded_by_kit when seeded by the kit or preexisting_unverified when it already existed and could not be verified."}

STP:neutral_contract{id:"f2.connect", do:"Obtain the contract with arqux connect --json (read-only). Validate the ArqUX side with arqux connect --verify: executable launcher, governed workspace, AGENTS.md and EMPIEZA-AQUI.md present, arqux serve startable with handler_count() unchanged against the current product baseline (176 in arqux 1.1.0; use handler_count_baseline from the contract) and resolvable identity. --verify does not verify the harness (H4 does). arqux connect does not write harness configuration; with --bind it only writes the workspace runtime identity file."}


$6: HARNESS:H1-H5

STP:h1{id:"f3.h1", do:"Before the single authorization: identify the current harness or runtime and determine with own knowledge and exposed CLI/documentation: (a) how to register a stdio MCP server; (b) whether there is an instructions channel (global, project, rule or AGENTS.md) and how to use it; (c) whether it can set a default working directory/workspace; (d) whether it hot-reloads or requires restart and how to check; (e) whether it supports an environment block in the MCP server; (f) listed destinations to touch, backup and how to revert; (g) fallback level. Record all in the plan and plain-language summary."}

STP:h2{id:"f3.h2", do:"Apply the neutral contract with the harness mechanisms: register arqux serve over stdio with absolute launcher path, working directory equal to the absolute ArqUX workspace and identity in the environment block if supported; register <workspace>/AGENTS.md in the instructions channel or read and adopt it at the start of every session (Level 1); set the default workspace by the real mechanism or deliver a verifiable launcher/instruction; if MCP is unsupported stay at Level 1 (AGENTS.md + CLI) and say so in plain language. Touch only listed destinations; if an unlisted destination appears after authorization, abstain and report it."}

STP:h3{id:"f3.h3", do:"Merge, backup and idempotence: preserve existing configuration, leave a reversible backup named and located per harness convention (reported in closure), write only if missing or different, report the touched file/setting and how to revert, declare that the destination was listed in the authorization; no sudo and no --break-system-packages by default."}

STP:h4{id:"f3.h4", do:"Native verification: determine whether the harness hot-reloaded or requires restart; request a restart only if the check proves it, in plain language. Verify with the harness own mechanisms that the arqux MCP server is active and answers a handler (for example workspace_status or handler.list), that AGENTS.md loaded and that the default workspace is set; if something cannot be verified, say so."}

STP:h5{id:"f3.h5", do:"Declaration and traceability: the final report declares which harness mechanism was used, which destinations were touched (all listed in the authorization), where the backup is, how to revert and how it was verified. Produce the report in the execution language."}

KNW:fallback_matrix{value:"MCP stdio: register arqux serve; if absent, Level 1 AGENTS.md + CLI. Instructions channel: register AGENTS.md; if absent, read and adopt at session start. Environment block: identity in the block; if absent, arqux connect --bind. Default workspace: set with real mechanism; if absent, verifiable launcher or instruction. Hot reload: verify without restarting; if absent, request restart only if H4 proves it. State verification: MCP catalog or invoke handler; if impossible, declare it. Unlisted destination: abstain, do not write and report."}


$7: VERIFICATION AND CLOSURE

STP:verify_final{id:"f4.verify", do:"Verify with concrete commands: arqux --version reports the resolved target version; inside the user project arqux project status shows its name and brain_version (cycles=0 if no cycles yet); arqux connect --verify confirms the ArqUX side (6 checks: launcher_executable, workspace_governed, agents_md, guide, serve_ready, identity_resolution; handler_count 176 in arqux 1.1.0); harness connection was verified with H4 and declared in H5."}

STP:first_project{id:"f4.project", do:"Create and register the user first project with arqux project init name=<project> (requires governor role) when the user asks or the tour accompanies it; project name and location are the user decision and are asked once in plain language. The installation ships no projects."}

KNW:capabilities_110{value:"Verified in arqux 1.1.0 (latest published on PyPI): init, project init name=<project>, project status, status --json, --version, serve, ui --print-only --no-open, quickstart (seeds EMPIEZA-AQUI.md), preflight --json (12 checks), connect --json/--verify/--bind, tour next|status|reset (11 steps with Alfred voice guide), doctor (text; --fix; no JSON mode), and uv tool install --upgrade arqux (resolves latest PyPI; the agent records the resolved target version in the manifest). If the resolved version were older than 1.1.0 and a capability were missing: resolve and install/update the latest PyPI version within the authorization; if impossible, stop and inform; do not improvise."}

STP:close_elements{id:"f4.close", do:"Deliver: (1) local portal via arqux ui --print-only --no-open, URL http://127.0.0.1:43100/; (2) persistent guide EMPIEZA-AQUI.md seeded by arqux quickstart and checked by arqux connect --verify, with provenance and sha256; (3) tour arqux tour (11 steps with voice guide) leading to create and register the first project; (4) 90-second intro video in six scenes, linked as Watch it in 90 seconds with no third-party cookies; plain-language explanation from scratch (ArqUX, workspace, project, cycle, blueprint, brain, evidence, session, portal, MCP channel; projects are yours and private); final report with result, workspace path, portal link, next action, H5 declaration and confirmation that the script, downloads and private temporary directory were deleted. Everything user-facing in the execution language."}


$8: COMMUNICATION

KNW:messages{value:"Render all user-facing messages in the execution language (language of the initial request). Phase F0 in progress: only visible text We are preparing the installation... Single authorization: 3-5 line summary in outcome terms with listed destinations, backup, how to revert, statement that a third-party installer will be downloaded and verified, and a yes/no question. Progress: brief message at the end of each phase without tool names. Error: what happened, what could not be done and a single next action. Closure: result, workspace path, portal link and next action."}

LIM:prohibited_user_terms{value:"In user messages: forbidden PEP 668, ensurepip, venv, PATH, sudo, raw sigils, untranslated stack traces and harness configuration key names or paths. The final report has four elements (result, workspace path, portal link, next action) with no loose technical warnings. Regardless of this guide being in English, never answer the user in English when the execution language is another language."}


$9: IDEMPOTENCE AND REVERSION

KNW:idempotence_rules{value:"Every script step checks before acting and reports already-present without changes; before touching the harness compare the neutral contract and do not write if identical; PATH search checks the marker before adding; arqux init only if .arqux/ does not exist; identity is not duplicated if already resolved by environment or runtime file; files with recorded provenance are not reseeded; manifest is regenerated per run and the private temporary directory is deleted on close unless explicitly retained; an interrupted bootstrap can be relaunched from F0 with no double effects."}

STP:revert_fail{id:"f4.revert", do:"If a step fails, revert exactly what the manifest records and keep everything that existed before: delete partial user environment and ~/.local/venvs/arqux if created by the agent; remove added PATH lines and leave the profile file as it was or restore its backup; restore the harness backup and revert applied settings; delete script, downloads and private temporary directory; explain in plain language (execution language) what was missing, what could not be done and the next action."}


$10: DIAGNOSTICS

ERR:no_identity{signal:"NO_IDENTITY", meaning:"identity resolves neither from environment nor from workspace runtime file", action:"apply Phase 2: MCP server environment block if supported or arqux connect --bind; do not leave identity only in a shell"}

ERR:permission_denied{signal:"PERMISSION_DENIED", meaning:"actor is not registered or lacks the required role", action:"use a catalog agent (alfred, jarvis, heimdall, seshat) with the right role; registering a project is governor-only"}

ERR:pypi_unresolved{signal:"PYPI_UNRESOLVED", meaning:"cannot query https://pypi.org/pypi/arqux/json, no stable version/URL/sha256 or artifact does not match", action:"DETENER_E_INFORMAR: do not install or guess a version; inform in plain language and propose retrying with connectivity or a verified copyable command"}

ERR:integrity{signal:"INTEGRITY_MISMATCH", meaning:"missing target version, URL or sha256, sha256 mismatch or arqux --version does not match the expected one", action:"DETENER_E_INFORMAR: run nothing; inform in plain language and propose the next action"}

ERR:version_cmd_fails{signal:"VERSION_FAIL", meaning:"arqux --version fails after installing", action:"retry the ladder with the target version resolved from PyPI and verified sha256; do not proceed to closure"}

ERR:no_index{signal:"INDEX_UNREACHABLE", meaning:"no package index connectivity", action:"report it in the plan and stop; resume when connectivity exists or deliver the copyable command of rung 4"}

ERR:uv_fail{signal:"UV_UNAVAILABLE", meaning:"uv fails or is unavailable", action:"install uv in user space under the same authorization; if not, rung 3 (venv, pip and launcher) and rung 4 (copyable command)"}

ERR:no_mcp{signal:"NO_MCP", meaning:"harness does not support MCP", action:"Level 1 with AGENTS.md and CLI; configure instructions and workspace if possible and say so in plain language"}

ERR:unknown_harness{signal:"UNKNOWN_HARNESS", meaning:"agent does not recognize its harness", action:"ask the user for the minimum datum and apply Level 1 with a verifiable launcher or instruction"}

ERR:unexpected_destination{signal:"UNEXPECTED_DESTINATION", meaning:"an unlisted configuration destination appears after authorization", action:"abstain: do not write and report it; do not request a second authorization unless impossible"}

ERR:agents_md_diff{signal:"AGENTS_MD_UNVERIFIED", meaning:"pre-existing AGENTS.md differs from the kit template", action:"mark it unverified, record its sha256, report the divergence and do not adopt it as operating contract until the user or governor decides"}

ERR:capability_missing{signal:"CAPABILITY_MISSING", meaning:"preflight, connect or tour unavailable (installed version older than 1.1.0)", action:"resolve the latest PyPI version and install/update within the single authorization; if impossible, apply the documented fallback, say so in plain language and do not improvise"}

AXM:stop_rule{id:"DETENER_E_INFORMAR", value:"If download integrity cannot be verified, if the only installation path were a pipe to an interpreter or required changing the machine persistent execution policy, or if a harness destination not listed in the approved plan appears: stop, write and install nothing, and report it in plain language (execution language) with the concrete next action."}
