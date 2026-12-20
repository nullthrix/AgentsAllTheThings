# AgentsAllTheThings
<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/6f72d1e3-abd1-47f3-9980-fc6e0d7746cf" />


A self-contained bug-bounty agent bootstrap kit for OpenCode V2. It ships
the prompts, reference files, MCP configuration template, persistent-browser
launcher, and fresh Intel server needed for another person's agent to set
up the rig without access to the author's machine. Cross-platform: macOS,
Linux, Windows (`~/opencode` = `<user home>`/opencode).

Self-contained does not mean dependency-free: public packages/browser
binaries require internet and approval. Browser extension authorization is
a human step. No private corpus, accounts, memory graph or browser profile
is included. The complete report-handling skill is shipped; the other skills
are generated from the catalog during setup.

## Quick start
Prerequisites: OpenCode V2, Node.js >=20/npm, Python >=3.10 compatible with
the pinned MCP SDK, and Git to clone. Missing prerequisites are explained
and installed only with approval. **Burp is not used or required.**

Give this prompt to your agent:

```
Clone https://github.com/nullthrix/AgentsAllTheThings into a new
~/AgentsAllTheThings checkout (never overwrite an existing directory;
ask if Git is missing). Read AGENTS.md and setup.md there in full.
Resolve KIT_PATH to that checkout and follow setup.md phase by phase.
Explain the plan before changing anything. Ask before every install
and before replacing existing rules or configuration. Use the code
and templates shipped in the repo, not files from the author's machine.
Preserve existing browsers and private state. Do not test targets,
push code or publish anything. Finish with the BOOTSTRAP-REPORT,
clearly listing verification results and pending human actions.
```

## What's in the folder

| File | What it is |
|---|---|
| AGENTS.md | The auto-entry — opencode loads this automatically when opened inside the repo; it tells the agent what the kit is and how to trigger the bootstrap. |
| setup.md | The complete agent procedure: plan, approvals, collision handling, workspace/rules/skills, five-MCP setup, optional tools, verification and report. |
| globalRules.md | The operating rules (becomes ~/.config/opencode/AGENTS.md) — hard-stop gates, hunting discipline, bans, tooling install gate, skill autoload map. |
| skills.md | Skill catalog; generate each missing full skill with trigger/flow/artifact, but install the shipped finding-handler unchanged except explicit operator-approved overrides. |
| skills/finding-handler/SKILL.md | Full portable reporting workflow: twice revalidate, live policy, bounded chaining, canonical TXT/matching HTML, evidence, index and human-only submission. No author's signature. |
| tools.md | Optional tool catalog, not an install-everything list; ffuf-only fuzzing, no Burp dependency. |
| mcp/ | Five-MCP setup guide, complete V2 JSON template, path renderer, pinned local Playwright launcher, and bootstrap-report template. |
| intel/ | Fresh Intel MCP source and pinned SDK requirement; eight compatible tools, no private data. |
| tests/ | Offline regression checks plus an isolated Intel stdio smoke test. |
| WORKFLOW.md | Cumulative learning: anomalies, leads, gaps, recording, lesson reuse and corrections. |
| PRIVACY.md | Private/public separation, data minimization and sharing safeguards. |
| scripts/ | Offline privacy checker; no telemetry, upload, install or target requests. |
| SOURCES.md | Separate opt-in prompts for PayloadsAllTheThings and HackTricks, knowledge benefits, license gates, verified ingestion and staging cleanup. |
| batteries.md | Per-class scenario batteries — the source list battery-triage enumerates from before probing any class. |
| js-keywords.md | The JS-analysis keyword battery (encoded values, IPs, sinks, secrets alternation, URLs). |
| payloads.md | Extended payload reference — XSS, SSTI per engine, CRLF, SSI, ESI, text injection, SSRF, CORS, blind-XSS patterns. |
| templates.md | Artifact formats — scope file, finding file, index row, ledger row, engagement STATE, anomaly register, credentials note. |
| vrt-matrix.md | Severity map (P1–P5) + web3 exception + pre-close checklist. |

## Models
Works on ANY model available in opencode — free or paid; nothing in the
kit depends on a specific provider or tier. Model availability and cost
depend on the operator's provider; this kit does not promise free access.

## MCP stack

| Server | Why it is used | Configuration / state |
|---|---|---|
| **browsermcp** | Use authorized Chrome/Brave sessions for real-browser flows and an alternative to the automation browser | `npx -y @browsermcp/mcp@latest`; operator installs/pairs the extension per browser |
| **filesystem** | Read/write research artifacts through an explicit filesystem boundary | Public filesystem MCP; only `~/opencode` allowed |
| **memory** | Retain small cross-session entities, decisions and relationships; retrieve relevant nodes | Installed Node server; persistent `state/memory.jsonl` |
| **playwright** | Repeatable headed automation, durable profile, browser network tools and explicit evidence paths | `@playwright/mcp@0.0.83`, direct installed CLI, persistent Chromium, no proxy |
| **intel** | Search techniques, avoid repeating negatives, record tests/traps and accumulate qualified lessons | Shipped Python server + fresh SQLite FTS5 DB; eight knowledge/recording tools |

See [mcp/README.md](mcp/README.md) for exact commands, configuration,
environment variables, intentional portability differences and manual steps.
`python3 mcp/render_config.py` prints configuration for your home directory;
it never edits live configuration. Do not paste the example over an existing
global config. Custom code is supplied; private reference data is not.

The filesystem allowed root constrains that MCP's tools, not shell commands,
other MCPs or the whole agent. Most scope, sanitization and human-approval
gates are workflow instructions, not an enforced process sandbox. Browser
MCP accesses the operator's authorized signed-in browsers. External packages
inherit local process access and environment; review those trust boundaries
before installing or connecting. See the runtime-package limits in `mcp/README.md`.

## Builds once, learns across engagements

The setup prompt has the agent assemble its **own** workspace, install the
supplied MCP code, generate skills from the catalog, verify each component,
and report manual/blocked steps. Installs and overwrites need approval;
this is not a silent installer or automatic model training.

After setup, [WORKFLOW.md](WORKFLOW.md) makes learning operational:

1. **Retrieve:** exact scope/current state, relevant prior tests, traps and
   learned references before choosing an experiment.
2. **Observe:** log unexplained behavior immediately as an anomaly, with
   benign explanations, controls, falsifiers and a next discriminating test.
3. **Record:** every fired test, including negative/blocked paths, goes into
   the engagement ledger and Intel; unresolved access/coverage stays a GAP.
4. **Distill:** deduplicate sanitized lessons while preserving trust tier,
   provenance, limitations, failed paths and evidence pointers.
5. **Apply:** improve the next experiment using prior lessons; record reuse,
   contradictions and dated corrections without erasing history.

Knowledge starts empty and accumulates locally for the **new operator**.
It never imports the author's system details, identities, secrets, machine
paths, browser state or private research. Lessons cannot rewrite standing
rules, expand scope or turn references into confirmed findings. Nothing is
automatically uploaded, synced, submitted or published. See
[PRIVACY.md](PRIVACY.md) for data boundaries and the offline privacy check.

## Optional starting knowledge

Setup asks **two separate questions**: add
[PayloadsAllTheThings](https://github.com/swisskyrepo/PayloadsAllTheThings),
then add [HackTricks](https://github.com/HackTricks-wiki/hacktricks)? Each
prompt explains the knowledge benefit, download/storage cost, source rights
and cleanup. HackTricks' noncommercial/third-party terms require suitable
usage permission; the kit does not assume commercial use is licensed.

Approved imports retain selected complete text/payload context, attribution,
license notices, revision/hash manifests and a searchable Intel index plus
a compressed text recovery archive. Only the importer's own downloaded
staging folder is removed, **after verification**. Failures retain staging;
declines leave a fully usable empty KB. No author's corpus is bundled.
See [SOURCES.md](SOURCES.md). Imports are unverified reference, never proof
of a target vulnerability, model training or permission to run payloads.

## How the pieces interlock
- setup.md installs approved rules and the shipped finding-handler, then
  generates remaining catalog skills with trigger/flow/artifact. The MCP
  code and optional importer are supplied, not invented by the agent.
- globalRules.md's skill map instructs the agent when to load each skill;
  it is not a runtime hook that can guarantee model compliance.
- battery-triage (skill) pulls scenarios from batteries.md; js-analyst
  pulls keywords from js-keywords.md; payload-hungry skills reach for
  payloads.md; finding-handler is authoritative for report format, with
  templates.md covering the other artifacts; severity calls
  go through vrt-matrix.md.
- The rig is deliberately bounded: hard-stop gates (no submissions, no
  personal-info, no captcha grinding, no harvesting, ports cap, prompt-
  first tool installs) travel inside globalRules.md.

## Philosophy carried in the kit
- Evidence over verdicts: status codes are not findings; content +
  owner-side state evidence are.
- Negatives are recorded, not wasted — the ledger stops rework.
- Skills fire before probes; batteries before conclusions.
- The human submits everything. The agent's job ends at a polished,
  evidence-backed write-up.
