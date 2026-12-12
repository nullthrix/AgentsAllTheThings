# The five MCPs — complete setup and configuration

This is the shipped implementation of `setup.md` Phase 2. Follow the
bootstrap's approval/preservation gates. Do not execute these commands on
an existing rig just to review this repository.

## Architecture and portability

The five server names are `browsermcp`, `filesystem`, `intel`, `memory`,
and `playwright`.
`opencode` tools in the agent catalog are built in, not a sixth MCP to install.

| Component | Configuration | Portability / private-state boundary |
|---|---|---|
| Browser MCP | `npx -y @browsermcp/mcp@latest`; no extra flags | Each new operator installs/authorizes their own extension |
| Filesystem | `npx -y @modelcontextprotocol/server-filesystem <workspace>` | Home path is rendered for this operator |
| Memory | Installed under home `node_modules`, Node runs `dist/index.js`; `MEMORY_FILE_PATH` under workspace state | Starts fresh; never copy the author's graph |
| Playwright | `@playwright/mcp@0.0.83`, installed CLI launched directly, headed Chromium, persistent `state/browser-profile`, optional `PW_MCP_UA` | Portable Node wrapper, fixed local package path, no proxy/Burp branches or machine-specific UA |
| Intel | Python venv at `intel/.venv`, server at `intel/mcp/server.py`, SDK `mcp==2.3.0`, eight public tool signatures | Fresh implementation/schema, **not** a private DB/corpus export or full external-corpus pipeline |

The template omits `PW_MCP_UA`: Chromium uses its actual UA, not a string
taken from another person's system. If a program requires an override,
add an operator-approved `PW_MCP_UA` environment value. The launcher keeps
it as one argument, including spaces. Never invent a UA placeholder.

## 1. Inspect prerequisites and approve commands

Required: OpenCode V2, Node.js >=20 with npm/npx, and a Python version
supported by `intel/requirements.txt` (at least 3.10). SQLite must have FTS5.
No API keys, Docker or Burp are needed. Runtime npx for Browser MCP and
Filesystem may fetch their public packages; disclose this network/dependency
resolution and obtain approval before connection. These two entries are
**mutable dependencies, not reproducible/offline launches**: a later start
can resolve changed code. Record the resolved versions/integrity data and
obtain renewed approval for changed resolutions; do not assume a first-run
approval covers future upstream changes. Where that cannot be assured,
leave these entries disabled until the operator approves a reviewed exact-
version local installation/launch plan. This kit does not implement a
runtime package-change approval hook or claim a fully locked supply chain.

macOS/Linux commands below use the shell's `$HOME`. On Windows use
PowerShell `$HOME`, `python` or `py -3`, and the venv's `Scripts/python.exe`.
Use the installed CLI's help if a path/command differs; do not run POSIX
snippets verbatim in PowerShell.

After approval, copy only these **source files** from the checkout:

```text
KIT_PATH/mcp/playwright-mcp.cjs -> ~/opencode/tools/playwright-mcp.cjs
KIT_PATH/intel/kb.py           -> ~/opencode/intel/kb.py
KIT_PATH/intel/import_sources.py -> ~/opencode/intel/import_sources.py
KIT_PATH/intel/mcp/server.py   -> ~/opencode/intel/mcp/server.py
KIT_PATH/intel/requirements.txt -> ~/opencode/intel/requirements.txt
KIT_PATH/intel/README.md       -> ~/opencode/intel/README.md
```

Create parent directories when needed. Never copy an `intel/` directory
wholesale from a used checkout: it may contain ignored local state. Never
replace existing files without the approved collision plan.

## 2. Memory

Memory is explicitly pinned for reproducible installation:

```sh
npm install --prefix "$HOME" @modelcontextprotocol/server-memory@2.1.0
```

This writes under the operator's **home**, outside the workspace, including
npm metadata. Disclose this exception and inspect existing home package
metadata first. If that destination conflicts with an existing Node project,
ask rather than modifying it silently. Keep existing memory files intact;
the server creates a fresh graph only when no graph exists. Do not seed it
with someone else's data or run a full graph dump at every boot.

## 3. Playwright: install once, launch offline

Install the exact pinned MCP locally in the workspace:

```sh
npm install --prefix "$HOME/opencode/tools/playwright-mcp" @playwright/mcp@0.0.83
node "$HOME/opencode/tools/playwright-mcp/node_modules/playwright/cli.js" install chromium
node "$HOME/opencode/tools/playwright-mcp.cjs" --check
```

The second command downloads the browser matching the installed Playwright
dependency. It writes to Playwright's normal OS cache (outside the workspace);
get approval for this destination too. Linux may require additional OS
libraries: report them and ask before using the upstream dependency installer.
Do not run a second, unpinned `npx playwright install` from another directory.

`--check` only resolves the local package/browser and prints the launch spec;
it does not start Chromium or create/change a profile. Normal MCP startup:

- fails closed if the pinned package or browser is missing;
- invokes the installed CLI with Node, never npx/npm;
- inherits MCP stdio, so the handshake reaches the server;
- uses `--browser chromium --ignore-https-errors --user-data-dir <profile>
  --executable-path <installed Chromium>` (the HTTPS-ignore option matches
  the launcher; disclose the relaxed browser certificate checks);
- appends one quoted `--user-agent` argument only if `PW_MCP_UA` is set;
- has no proxy, Burp executable, port check, headless, or isolated-mode flag.

Use only the fresh persistent automation profile. Never copy/migrate an
existing browser profile or start a second process against a locked one.

## 4. Intel: ship code, start empty

Read `intel/README.md`. Approved macOS/Linux commands:

```sh
python3 -m venv "$HOME/opencode/intel/.venv"
"$HOME/opencode/intel/.venv/bin/python" -m pip install -r "$HOME/opencode/intel/requirements.txt"
"$HOME/opencode/intel/.venv/bin/python" "$HOME/opencode/intel/kb.py" init
```

PowerShell equivalents:

```powershell
py -3 -m venv "$HOME/opencode/intel/.venv"
& "$HOME/opencode/intel/.venv/Scripts/python.exe" -m pip install -r "$HOME/opencode/intel/requirements.txt"
& "$HOME/opencode/intel/.venv/Scripts/python.exe" "$HOME/opencode/intel/kb.py" init
```

No activation is needed; the config names that interpreter explicitly. The
fresh DB has zero references/tests. Offer the separately approved optional
public sources through `SOURCES.md`, or import reviewed licensed text the
operator chooses. No unapproved scraping, private-data export, OCR, image/PDF
ingestion, destructive rebuild, or `--allow-loss` command exists. This schema
is not an in-place upgrade for another Intel implementation's database.

## 5. Browser MCP: extension and authorization are required

The server command is exactly:

```text
npx -y @browsermcp/mcp@latest
```

Register it in OpenCode; do not run a second competing server manually. The
operator installs the [official Browser MCP extension](https://browsermcp.io/)
in each intended Chromium browser (for example Chrome or Brave). The
operator opens the extension popup, checks the pairing
code if prompted, and approves the connection. Do not click approval for
them or modify their extensions/profile. Setup details can change; consult
the [official current guide](https://docs.browsermcp.io/) if the UI differs.

One MCP server can expose multiple authorized browsers. Use `browser list`
to discover actual connected browsers; select with `browser use "<name>"`
and verify the selection before each task batch. A configured server without
an authorized browser is **awaiting operator action**, not ready.

## 6. Render and merge OpenCode configuration

From the checkout:

```sh
python3 mcp/render_config.py
```

This prints complete valid JSON with absolute paths for the current home.
It never reads/writes live OpenCode configuration. `--home /absolute/path`
can render another operator's paths; Windows drive paths render the proper
venv executable automatically. Inspect the output before merging.

The source template is `mcp/opencode.example.json`. OpenCode V2 server entries
go under **`mcp.servers`**, not directly under `mcp`. Prefer documented
`opencode mcp add NAME --global -- COMMAND...` operations where possible;
merge the environment-bearing entries carefully without dropping existing
settings. Do not embed the template's `<ABS_HOME>` literally. No secrets or
private paths belong in the repository.

Only these environment settings are needed by default:

| Server | Environment |
|---|---|
| Memory | `MEMORY_FILE_PATH=<ABS_HOME>/opencode/state/memory.jsonl` |
| Playwright | None by default; optional approved `PW_MCP_UA` override |
| Others | None |

Do not silently add raw-CDP capability flags, proxies, external credentials,
or permission wildcards. Do not remove other existing servers. A legacy
`burp` entry, if present on someone else's rig, requires a separate approved
removal; this kit never installs or uses it.

## 7. Verify without target testing

Run `opencode mcp list` to inspect actual connection states, and inspect the
agent's tool catalog. Use `/mcps` for user-facing reconnects/authorization if
needed. Do not restart OpenCode's shared service or a browser automatically,
and do not call a guessed internal reconnect endpoint. `npx` dependencies
must have prior resolution approval before connecting, including renewed
approval when a mutable resolution changes (see prerequisites).

| Server | Safe control | What it establishes |
|---|---|---|
| Filesystem | `list_allowed_directories` | Exactly the intended workspace is allowed |
| Memory | `search_nodes` with a unique nonexistent bootstrap marker | Graph tool answers; an empty fresh graph is expected |
| Intel | `kb_stats`, then `kb_search` for a synthetic nonexistent marker, plus importer search control for selected corpora | Initialized DB; empty or verified imported corpus disclosed |
| Browser MCP | `browser list` after operator authorization | Which actual browsers are connected; do not touch their tabs |
| Playwright | List tabs; on a fresh operator-approved automation profile only, read a blank tab | MCP/browser control works without visiting a target |

Distinguish server connection from browser readiness. On a shared existing
profile, skip the browser-opening control and record `CONFIGURED / UNVERIFIED`
unless the operator explicitly authorizes using that profile. Never clear
memory/DB/profile state to make a check pass. No real writes are needed.

Optional isolated Intel wire-protocol test, using the approved Intel venv:

```sh
"$HOME/opencode/intel/.venv/bin/python" tests/smoke_intel.py
```

This exercises all eight tools against a temporary synthetic store and
terminates only its own child process. It is not a live-target test and
never points at the operator's production Intel database.

Record proof and manual actions using `BOOTSTRAP-REPORT.template.md`.
