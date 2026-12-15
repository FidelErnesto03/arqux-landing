# ArqUX — agentic bootstrap

Instructions for an AI agent (harness) asked to install and initialize ArqUX
for the user ("the Architect"). Work through every step; ask the Architect
only when a choice is genuinely theirs — workspace location, project name.
Supported platforms: Linux, macOS and Windows, natively.

## 1. Preconditions

- Python 3.10 or later and pip: `python3 --version` (on Windows,
  `python --version` or `py --version`). If missing, stop and
  report to the Architect — do not install Python yourself unless asked.
- A shell with write access to the directory chosen in step 2.

## 2. Choose the workspace directory

- Do NOT assume the current working directory is the intended one.
- The default workspace location is a directory named `arqux-workspace`
  inside the user's home (base) directory — resolve that base directory per
  the agent's own shell (`~` on POSIX shells, `%USERPROFILE%` /
  `$env:USERPROFILE` on Windows); do not hardcode an absolute path.
- Only deviate if the Architect names a different location — then use that.
- `mkdir -p <dir> && cd <dir>` — all governance artifacts live inside it.
- A fresh, dedicated directory is recommended; `arqux init` also works in a
  non-empty directory, but the workspace then governs whatever is there.

## 3. Install

- `python -m pip install arqux` (inside the Architect's active virtualenv if
  one exists).
- Verify: `arqux --version` must print the installed version. If `arqux` is
  not on PATH after installing, report it — do not improvise aliases.

## 4. Identity

- `arqux init` seeds a catalog of agent identities. The default agent is
  **alfred** — the Architect's steward, marked `default_agent:"true"` in
  the seeded catalog. Adopt it before initializing:
  `export ARQUX_AGENT_ID=alfred ARQUX_AGENT_ROLE=governor`
- The catalog also ships the agents `jarvis`, `heimdall` and `seshat`,
  plus the role contracts `auditor`, `executor` and `governor`. If the
  Architect names a different agent, use that one — but it must come
  from the catalog: invented names get `PERMISSION_DENIED` on governed
  operations.
- On PowerShell/CMD the env syntax differs (`$env:ARQUX_AGENT_ID="alfred"`,
  `set ARQUX_AGENT_ID=alfred`); on bash use `export` as shown.

## 5. Initialize

- `arqux init` — creates `.arqux/` and `AGENTS.md` inside the workspace.
- Read the generated `AGENTS.md` and adopt it as your operating contract: it
  defines the governance protocol for this workspace and declares
  `alfred` as the default agent.

## 6. Register a project (when asked)

- Inside the project directory: `arqux project init name=<project-name>`
- `PERMISSION_DENIED` for an unregistered actor means governance is working,
  not failing — use the identity exported in step 4.

## 7. Connect the harness

- Level 1 (files): point yourself at the generated `AGENTS.md` and operate
  `.arqux/` directly. Works immediately — no restart needed.
- Level 2 (MCP): if your harness supports MCP servers, register `arqux serve`
  (stdio transport) in the harness's MCP configuration. Tell the Architect:
  a harness restart is required for the MCP channel to activate.

## 8. Verify and report

- Inside a project: `arqux project status`; confirm `brain_version` is shown.
- Report back to the Architect: workspace path, identity used, artifacts
  created, and whether a harness restart is pending for MCP.

## Troubleshooting

- `NO_IDENTITY` — the env vars from step 4 are missing in the shell that ran
  the command; export them again in that same shell.
- `PERMISSION_DENIED` — the actor is not registered or lacks the role for the
  operation; check step 4.
- `arqux: command not found` — the install location is not on PATH; rerun
  step 3 with `python -m pip install arqux -v` and report the output.
