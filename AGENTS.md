# AgentsAllTheThings — kit repository

You are looking at the AgentsAllTheThings bug-bounty starter kit — a
collection of prompts, rules, skills, and reference files that turns a
fresh opencode install into a full hunting rig.

## What the files are

- README.md      — folder guide, quick start, how the pieces interlock.
- setup.md       — the BOOTSTRAP PROMPT: builds the whole rig (workspace,
                   canon, skills, tools, MCP servers) on a fresh install.
- globalRules.md — the operating rules the bootstrap installs as the
                   global canon (~/.config/opencode/AGENTS.md).
- skills.md      — the skill NAME catalog; the bootstrap generates the
                   missing skills from it; finding-handler is shipped as
                   a complete skill under skills/finding-handler/.
- tools.md       — the tool inventory the bootstrap installs from.
- mcp/           — complete five-MCP setup, V2 config template/renderer,
                   Playwright launcher and bootstrap-report template.
- intel/         — fresh compatible Intel MCP implementation, no private DB.
- tests/         — offline checks and isolated synthetic Intel smoke test.
- WORKFLOW.md, PRIVACY.md — cumulative learning and strict data boundaries.
- SOURCES.md     — separate optional corpus approvals, ingestion and cleanup.
- batteries.md, js-keywords.md, payloads.md, templates.md,
  vrt-matrix.md — reference payload for the skills, consumed after
  bootstrap; not instructions for you right now.

## What to do

- If the operator asks to install / bootstrap / set up the rig — or
  pastes the setup.md prompt — follow setup.md top to bottom.
  `<KIT_PATH>` resolves to THIS repository's root directory (the folder
  containing this file); fill it in yourself, no need to ask.
- If the operator asks what this repo is: summarize README.md.
- If asked to review or edit the repository, do only that requested work;
  do not execute the bootstrap or modify the operator's live rig.
- Otherwise do not install tools, modify files, or pre-run the bootstrap
  unprompted. The kit is operator-triggered by design.

The checkout is the complete source for custom setup code: never depend on
the author's private files. Explain changes and obtain installation and
overwrite approvals. A configured entry is not proof a service works;
manual browser authorization and blocked steps must appear in the report.
Offer each optional public source separately with an explanation of its
knowledge benefit and rights requirements. Never run an importer, source
cleanup, live-rig bootstrap or Git push just because the repo is being edited.

The bootstrap enforces its own gates (operator approval before ANY tool
install, scope files before any target, etc.) — honour them; they are
the product, not friction.

## Path note

`~/opencode` in these files means `<user home>`/opencode on any OS
(macOS / Linux / Windows) — resolve for the local system.
