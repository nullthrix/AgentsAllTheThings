# Self-contained bootstrap prompt

This file is a procedure for the agent setting up a **new operator's** machine.
It is not a request to copy the author's private environment. Every custom
implementation needed for the five MCPs ships in this repository. Public
dependencies still need internet access and operator-approved installation.

## Entry prompt

After cloning this repository, give your agent this prompt:

```text
Set up the starter kit in this repository. Read AGENTS.md and setup.md in
full, then follow setup.md phase by phase. Resolve KIT_PATH to this checkout.
Start by explaining the plan and checking existing files without changing
them. Ask before every install and before replacing existing configuration
or rules. Do not test targets, copy anyone's private data, or assume a
service works because its configuration exists. Finish with the bootstrap
report, including blocked/manual steps. Do not push or publish anything.
```

## Contract: understand this before taking action

You are bootstrapping tools, not hunting. `<KIT_PATH>` means this checkout;
`<ABS_HOME>` means the current operator's absolute home directory. Resolve
both yourself. `~/opencode` is the new workspace, on any OS. In JSON use
absolute paths with forward slashes, never literal `~` or `$HOME`.

Explain these outcomes to the operator first:

1. Create a workspace and copy the kit's reference files into it.
2. With separate approval, install the supplied operating rules and shipped
   finding-handler skill; generate the remaining catalog skills. This changes
   how future agent sessions behave.
3. With approval for the exact commands, install the selected dependencies.
4. Configure **browsermcp, filesystem, intel, memory, and playwright** globally
   in OpenCode, preserving unrelated settings.
5. Ask the operator to install/allow the Browser MCP extension in each browser
   they want to expose. The agent can then access those browsers' signed-in
   sessions: explain that trust boundary before connection.
6. Verify with local/synthetic data only and write an honest status report.
7. Offer PayloadsAllTheThings, then HackTricks as **separate optional choices**
   to enrich local reference knowledge; explain licensing, disk/network use,
   unverified trust and verified staging cleanup before either approval.

### Safety and existing machines

- No target testing, account registrations, emails, reports, payments, scans,
  Docker, browser restarts, or unrelated cleanup during bootstrap.
- Ask **before every installation**, including dependencies, browser binaries,
  extensions, scripts copied into executable/tool locations, and OS packages.
  State the item, reason, destination, and exact command. A grouped approval
  is valid only when the complete command list is shown first. There is no
  blanket pre-approved install window.
- Inspect existing files before editing. Ask before replacing any existing
  rules, skills, config, launcher, or workspace file. After approval, back up
  only the files being changed locally; never publish those backups.
- Do not replace a global configuration with the example file. Merge only
  the approved MCP entries, preserving providers, permissions, plugins, and
  other servers. If the installed OpenCode/config format is not understood,
  stop that step and consult its current official documentation.
- Do not copy the author's usernames, accounts, credentials, memory graph,
  Intel database, corpus, browser profile, or extension/session state. Start
  fresh. This repository contains none of those private prerequisites.
- Existing browsers, tabs, extensions and profiles remain untouched. For a
  fresh setup, the operator handles extension installation/authorization.
  Never migrate cookies or try to unlock a busy browser profile.
- No silent downloads on first browser use: install the pinned Playwright
  package and matching browser in the approved installation phase.
- A declined or failing step becomes `BLOCKED` with an exact next action.
  Continue independent approved steps, but do not claim the rig is complete.

## Phase 0 — inspect and plan (no writes)

Read these shipped files in full before their corresponding phase:

| Phase | Inputs shipped in this checkout |
|---|---|
| Rules and skills | `globalRules.md`, `skills.md` |
| Hunting references | `batteries.md`, `js-keywords.md`, `payloads.md`, `templates.md`, `vrt-matrix.md` |
| MCP implementation/setup | `mcp/README.md`, `mcp/opencode.example.json`, `mcp/render_config.py`, `mcp/playwright-mcp.cjs`, `intel/README.md`, `intel/requirements.txt`, `intel/kb.py`, `intel/mcp/server.py` |
| Optional non-MCP tools | `tools.md` |
| Learning and privacy | `WORKFLOW.md`, `PRIVACY.md` |
| Report handling | `skills/finding-handler/SKILL.md` |
| Optional public knowledge | `SOURCES.md`, `intel/import_sources.py` |

Detect OS, home directory, OpenCode version, Node/npm, Python and Git. Read
existing OpenCode rules/configuration if present, without printing secrets.
Use the [OpenCode V2 docs](https://opencode.ai/v2/docs/) and the installed
CLI's help for version-specific behavior; do not guess reconnect API routes.
Confirm `Node >=20` and `Python >=3.10` (the Python MCP package may impose a
newer minimum; respect its declared requirements). Check Python's SQLite
FTS5 support with an in-memory database. Missing prerequisites require
approved installation, not workarounds or made-up success.

List planned destinations and collisions. Ask for approval for the proposed
file changes; installations need the exact commands from the next phases.
Do not execute this procedure just because you were asked to review the repo.

## Phase 1 — workspace, rules, reference files and skills

After approval, create these directories if missing:

```text
~/opencode/
  scopes/  notes/  findings/  tools/  recon/  state/
  kit/                     # rules, catalog and reference copies
  intel/                   # fresh Intel code + new local DB later
~/.config/opencode/         # approved OpenCode global configuration
```

On Windows honor the installed OpenCode version's documented global config
location if different. The `~/.config/opencode` path is the kit convention.

Copy the reference/catalog files (`globalRules.md`, `skills.md`,
`tools.md`, `batteries.md`, `js-keywords.md`, `payloads.md`, `templates.md`,
`vrt-matrix.md`, `WORKFLOW.md`, `PRIVACY.md`, `SOURCES.md`, and this `setup.md`) into
`~/opencode/kit/`. Also copy `mcp/` and `scripts/` there as source/reference
directories (never local generated state). The original
checkout is not a runtime dependency after setup. References in the rules
and generated skills must point to these installed copies.
For the copied privacy checker use `--mode tree --root` with the explicit
installed kit directory; its default Git candidate mode is checkout-only.

Read `globalRules.md`, explain its standing behavior, and obtain approval
before installing it as the global `AGENTS.md`. On an existing rig do not
blindly merge or replace existing rules: show conflicts and get a decision.
Once approved and installed, read it back; it governs subsequent phases.

Copy `skills/finding-handler/SKILL.md` to the global skills directory as
`finding-handler/SKILL.md` after approval; preserve it as the shipped
complete report workflow instead of regenerating it from a one-liner.
It has no author's signature: reports use a neutral closing unless this
operator explicitly approves their own identity for that destination.

`skills.md` is a **name/purpose catalog** for the remaining skills. For
each name not supplied as a complete skill, generate a skill in the installed OpenCode
version's documented format under its global skills directory. Every skill
must define trigger, ordered flow, and artifact; obey all gates; and name
the installed reference files it uses. Do not invent missing private tools.
The two custom MCP implementations and launcher are supplied; do not ask a
model to reinvent them. List generated skills and any unresolved skills.
Also retain the shipped skill as source under `~/opencode/kit/skills/`.

Generated behavior is model-authored, not a byte-identical copy of the
author's rig. Verify the skill names against the complete catalog and read
back safety-critical flows (`battery-triage`, `finding-handler`,
`credential-vault`, `personal-info-gate`, and `opencode-ops`).

Initialize cumulative learning from `WORKFLOW.md`: global
`notes/knowledge-index.md` and `notes/learning-log.md` with headings and
empty tables only. Generate learning-curator, lead-gap-manager and
privacy-reviewer with their complete required flows. Keep per-engagement
templates available in the installed kit. Seed no historical lessons or
accounts; create no engagement/scope until the operator selects one.

## Phase 2 — install and configure the five MCPs

Follow **`mcp/README.md` completely**, including:

- explicit install approvals and cross-platform paths;
- copying the shipped launcher and fresh Intel implementation;
- installing Memory, the pinned Playwright MCP/browser, and the Intel SDK;
- rendering the complete `mcp.servers` configuration for this operator;
- merging entries instead of replacing the live config;
- Browser MCP extension installation and the operator's pairing approval;
- checking each server separately with the documented safe controls.

The exact server set is:

| Server | Purpose | Persistent state |
|---|---|---|
| `browsermcp` | Existing operator-authorized Chrome/Brave browsers through the extension | Their own browser profiles; never copied |
| `filesystem` | MCP filesystem tools limited to the workspace | `~/opencode` boundary |
| `intel` | Eight compatible knowledge/test-recording tools | Fresh `~/opencode/intel/intel.db` and `drop/` |
| `memory` | General graph memory | Fresh `~/opencode/state/memory.jsonl` |
| `playwright` | Headed, persistent Chromium automation | Fresh `~/opencode/state/browser-profile` |

There is **no Burp server, Burp proxy, Burp browser binary or port-8080
requirement**. Use authorized in-browser network tools or curl for traffic.
Removing Burp does not authorize automatically sending sensitive/destructive
requests previously reserved for human review.

### Phase 2a — optional reference knowledge (two separate approvals)

Follow **`SOURCES.md`** in full. After Intel is initialized, ask separately
whether to add PayloadsAllTheThings and whether to add HackTricks. Explain
the knowledge benefit and exact commands; get source-specific download,
usage-rights and post-verification staging-cleanup consent. Do not infer
one approval from the other or from general bootstrap approval.

Copy the shipped `intel/import_sources.py` into the installed Intel directory
with the other code (after approval). For each approved source run that
importer; never improvise a destructive ingest/rebuild or broad deletion.
It preserves complete selected text, source URLs/revisions, payload context,
attribution/licenses, index and recovery archive, verifies readback, and
removes only its own source staging after success. On failure keep staging
and report BLOCKED. Declines are NOT SELECTED, not setup failures. HackTricks
requires explicit suitable usage rights, including any commercial permission
needed under its current terms. No corpus is downloaded while merely editing
this repository, and no private corpus is copied from anyone's machine.

## Phase 3 — browser and identity handoff

Playwright and Browser MCP are distinct lanes. Explain which is which:

- Playwright uses the one persistent automation profile from its launcher.
  It is headed; no incognito/isolated/throwaway contexts. A profile keeps
  durable browser data, **not a guarantee that logins or isolation slots
  survive browser/session expiry or restart**.
- Browser MCP uses the operator's already-running, explicitly authorized
  Chromium browsers, such as Chrome or Brave. Do not install another browser
  silently. Verify actual browser names/IDs and select the
  browser explicitly before working. Do not assume this operator has both.
- For multi-account work, the operator may prepare session-isolation tabs
  in the automation profile, or authorize separate Browser MCP browsers.
  No extension/slot layout or email identities are bundled. The operator
  declares identity mappings; never assume them or close prepared tabs.
- Do not create test identities during bootstrap. Ask the operator to
  designate their own disposable identities when an engagement needs them.
- Screenshots, when later needed, use Playwright with an explicit path under
  the engagement's `findings/evidence/` tree. Never ingest/view the images
  or PDFs, and never use Browser MCP screenshots. Bootstrap needs no images.

## Phase 4 — optional hunting tools (separate approvals)

`tools.md` is a catalog, **not an instruction to install every listed tool**.
Inventory what is present first. Present the proposed tools with their exact
OS-appropriate install commands and purposes, then install only approved
ones. Never install banned, retired, mobile-binary or sign-off-only lanes
just because the catalog mentions them. Package/source licensing still
applies. Docker remains prompt-first and is not an implicit dependency.

For each selected tool, check its version/help locally. Mark unselected
tools `NOT SELECTED` and failed/declined ones `BLOCKED`, without implying
that every non-MCP tool is required for a functional five-MCP installation.

## Phase 5 — verification and report

Run the offline checks from the checkout, without installing anything just
to run them:

```sh
python3 -B -m unittest discover -s tests -v
node --test tests/playwright-launcher.test.cjs
python3 -B scripts/privacy_check.py
```

Use `python`/`py -3` instead of `python3` where appropriate. If the approved
Intel MCP environment is installed, also run `tests/smoke_intel.py` with its
Python executable; it creates a temporary synthetic database, not live data.
Then perform the per-server checks in `mcp/README.md` on the new rig. Do not
call browser tools on an existing shared rig merely to certify the checkout.

Write `~/opencode/notes/BOOTSTRAP-REPORT.md` using
`mcp/BOOTSTRAP-REPORT.template.md`. Record destinations, dependency versions,
checks actually executed, fresh-vs-existing state, approved config changes,
and pending user actions. Distinguish `VERIFIED`, `CONFIGURED / UNVERIFIED`,
`BLOCKED`, and `NOT SELECTED`. A config entry is not a successful connection;
a connected MCP process is not proof a browser extension has been authorized.

The five-MCP setup is complete only when each intended server answers its
safe control and each intended Browser MCP browser is authorized. An empty
Intel corpus is valid if optional sources were declined; disclose source
choices and verified imports, never fill gaps with private data.
If an operator declines a required component, report partial setup rather
than silently changing the architecture.

Stop after the report. Ask the operator for the first engagement/policy only
if setup is ready; otherwise give the exact pending human actions. Never
test a target without a scope file and separate program authorization.
