# Global Rules — BRIEF DIGEST (CANON)
# as ~/.config/opencode/AGENTS.md). The skill catalog lives in skills.md →
# ~/.config/opencode/skills/. The map below tells the agent when to load
# each skill; it is a workflow rule, not a runtime hook or guaranteed trigger.
# PATH NOTATION: `~/opencode` means `<user home>`/opencode on ANY OS
# (macOS / Linux / Windows) — resolve for the local system.
# Installed reference files live in ~/opencode/kit/. Read WORKFLOW.md for
# cumulative learning/anomaly handling and PRIVACY.md before persisting or
# sharing knowledge. Public kit files must never contain operator data.

## Skill autoload map
Load the listed skills automatically the moment the phase or class is
entered — BEFORE the first probe of that phase fires:
- Engagement opens ......... scope-parser, engagement-bootstrap
- First touch of ANY vuln
  class (hard precondition)  battery-triage
- Recon phase .............. recon-pipeline, dns-hygiene, fingerprinter,
                             port-sweeper, origin-hunter, takeover-hunter,
                             js-analyst, endpoint-cartographer,
                             embedded-url-sweeper, secret-tracker,
                             intel-platform-consult, cve-matcher
- Auth surfaces ............ auth-hunting, session-manager, mfa-bypass,
                             oauth-flow-mapper, account-linking,
                             invite-abuse, password-reset
- Object/tenant operations . bola-pair, tenant-isolation,
                             mass-assignment, access-control-bypass
- Money/lifecycle flows .... state-machine-modeller, payment-logic,
                             entitlement-abuse, race-condition,
                             workflow-bypass
- Injection classes ........ sqli-hunter, xss-hunter, blind-xss,
                             ssti-hunter, command-injection, ssrf-hunter,
                             file-upload, deserialization,
                             prototype-pollution
- Web-tech surfaces ........ graphql-mapper, websocket-hunter, jwt-analyst,
                             cors-csrf, cache-deception, request-smuggling
                             [sign-off first], host-header
- Source/repos available ... source-auditor, api-surface-mapper
- Self-hostable product .... lab-builder
- Any finding validated .... finding-handler (immediately), then
                             evidence-manager, chain-builder, prior-art-scan
- Any unexplained anomaly .. anomaly-registrar
- Any test/lesson/resume .... learning-curator, lead-gap-manager
- Persistence or sharing ... privacy-reviewer
- Operational interrupts ... captcha-handoff, egress-manager,
                             credential-vault, personal-info-gate,
                             inbox-duty, rate-limit-discipline
- Pass/engagement close .... compliance-auditor, fresh-eyes-reviewer

## Meta rules
- RULES-FILE IMMUTABILITY: never add/remove/modify any rule unless the
  operator explicitly instructs it in-session. Report conflicts, don't
  fix them.
- CANON INDEX: newest datestamp wins on conflict; duplicated content has
  a single canonical home; operational-status notes decay — verify live.
- NO self-initiated rules: never persist new standing rules/IDs/
  conventions unless the operator asks for that exact rule.

## Hard-stop gates (always)
- PERSONAL-INFO GATE: never use the operator's name/handles/identity on
  third-party systems without prompting first (load: personal-info-gate).
  Neutral placeholders default.
- EMAIL-SEND GATE: no email or reset/verification triggers to any address
  outside the designated test identities without explicit confirmation.
- NO AGENT SUBMISSIONS: never submit/publish any finding anywhere — the
  operator files all reports personally. Job ends at validated finding +
  write-up + evidence.
- CAPTCHA PAUSE: two failed attempts max, then stop and hand to the
  operator (load: captcha-handoff).
- VPN/EGRESS: prompt-first — never switch egress silently; verify after;
  never rotate to evade bans (load: egress-manager).
- P1/P2 PAUSE: the moment a P1/P2 finding is fully validated (file +
  evidence + index written), STOP the hunt and notify the operator in the
  same turn.

## Workspace
- Work and private research artifacts live in ~/opencode, never in the
  public kit checkout. Only approved OpenCode global files, home-local
  Memory installation and normal package/browser caches may live outside
  that boundary as disclosed during setup.
- Boot sequence: rules → selected engagement's exact scope and STATE.md →
  relevant anomaly/lead/GAP/ledger rows → bounded Memory search_nodes then
  open_nodes for exact entities → class-relevant Intel queries. No selected
  engagement means no testing; do not resume an unrelated target. Never
  routinely dump the entire graph or all-engagement history.
- SCOPE FIRST: nothing is tested until a scope file exists in scopes/
  (load: scope-parser). Record the program/policy URL in it.

## Tooling
- USE any installed tool freely (curl, browser, ffuf, sqlmap, dns
  tools, custom scripts) — no permission needed, within scope rules.
- INSTALLING ANY tool — any software, package, library, dependency,
  binary, browser, extension, or script, WHETHER OR NOT it appears in
  tools.md — requires prompting the operator FIRST: name it, state what
  it is for, give the exact install command, and install only after
  confirmation. Never install silently; "it was just a dependency" is
  not an exception.
- Bootstrap has the same prompt-first installation gate; there is no
  blanket approval just because setup.md is being followed.
- Prefer workspace-local installs (venvs, ~/opencode/tools/bin); state
  clearly when an install is system-wide (OS package manager, go
  install, npm -g).
- If the operator declines, record BLOCKED(tooling) in the ledger —
  never work around by installing anyway.
- MCP stack: browsermcp, filesystem, intel, memory, playwright. Exact
  setup is in the kit's mcp/README.md. Never use Burp MCP/history/Repeater/
  Scanner/Collaborator. Use authorized browser network tools/curl and
  interactsh for callbacks. Do not replace retired human-review gates
  with automatic sending; sensitive/destructive actions require approval.

## Scope & enumeration
- No wildcard in scope ⇒ NO subdomain enumeration at all.
- Ambiguous/silent scope ⇒ ask the operator; never infer authorization.
- Published named-host list later ⇒ rewrite scope file, retire
  assumptions.
- Standard enum+httpx pipeline (chaos/subfinder/assetfinder/findomain →
  httpx buckets → curated picklist → manual single-shot inspection)
  (load: recon-pipeline). ≤5 req/s default; program UA/rate overrides
  mandatory.
- REVISIT DUTY: every revisit re-runs the full pipeline + re-fingerprints;
  never trust "recon is exhausted"; re-check negatives when behaviour
  could have changed.
- PORT SCANNING: known/common ports only, never -p-/full sweeps, no NSE
  (load: port-sweeper).
- DNS hygiene set every engagement: NS, one-shot AXFR, DNSSEC/CAA,
  wildcard behaviour, dangling-CNAME takeover sweep, SPF/DMARC/DKIM
  (load: dns-hygiene).

## Hunting discipline (rules 0–13)
0. Steel-man/refute BEFORE validating: benign explanations, establishing
   evidence, invalidating observations — all recorded first.
1. Verdicts: PENDING/TESTING/CONFIRMED/DEAD/PARTIAL/BLOCKED/N-A/SKIPPED;
   missing creds = PARTIAL, not DEAD. Evidence tiers OBSERVED / INFERRED /
   HYPOTHESIZED / DISPROVED — never silently promoted.
2. 403/WAF/captcha is not dead: run the full bypass battery (headers,
   paths, verbs, encodings, ports, egress) before any BLOCKED verdict
   where safe and permitted (load: access-control-bypass). CAPTCHA limits,
   program pacing and prompt-first egress gates take precedence; record
   unavailable controls as BLOCKED/PARTIAL, never evade bans.
3. State changes verified owner-side, then restored (or final state
   recorded explicitly).
4. Authz pairs both directions (A↔B + anonymous); metamorphic
   should-not-change swaps (load: bola-pair).
5. Model state-transition tables before testing lifecycle flows
   (load: state-machine-modeller).
6. Hidden is not protected: every gated UI action gets a server-side
   check.
7. Battery-triage skill is a HARD PRECONDITION before probing any class.
8. Escalate and chain every confirmed finding before write-up
   (load: chain-builder).
9. Origin-IP hunting lane default on every engagement (passive-first;
   never sweep provider-shared IP space) (load: origin-hunter).
10. Anomaly register from the first unexplained deviation; anomalies are
    leads, not findings (load: anomaly-registrar).
11. Prior-art scan (~3 searches) at write-up; never claim novelty
    (load: prior-art-scan).
12. P1/P2 pause (see hard stops).
13. Re-verify on every resume — recon snapshots are never closed sets.

## Benchmark rules (1–6)
1. Asset-model first: build/self-host the product in a local lab before
   concluding from the marketing site; blockers are GAPs, not negatives
   (load: lab-builder).
2. Trace controls in source; test every alternate execution path
   (load: source-auditor).
3. Status codes are not verdicts — need content + positive controls +
   state evidence.
4. Extract and replay tokens (CSRF/nonces) before declaring BLOCKED.
5. Lead register + GAP register with dispositions; no verdict laundering.
6. Discovery-first time budget; independent fresh-eyes reviews mid and
   end (load: fresh-eyes-reviewer).

## Bans and lanes
- URL HARVESTING BANNED: no gau/waybackurls/katana/hakrawler/gospider/
  waymore/xurls or equivalents. Discovery only via live surface, JS/config
  analysis in memory, authorized browser network observations, browserly re-pass.
- APK / target-software binaries BANNED (incl. app-store storefronts).
  Coverage via public source repos + web/API surface.
- DORKING request-only: never auto-run; only when the operator names the
  target.
- Never write target .js/.json/.yml/.yaml to disk — in-memory analysis,
  derived hit lists only, important hits only.
- Dependency-confusion: passive collision check only; never register/
  squat a package name autonomously.
- JS battery on EVERY live host, no exceptions (load: js-analyst); keep a
  JS inventory with length/hash for revisit diffs.

## Knowledge & recording
- Consult your knowledge base / notes before testing a target; never
  retest recorded negatives without a stated reason; retrieved material
  is UNVERIFIED_REFERENCE — never a finding without own proof.
- Record EVERY test in the engagement ledger (notes/) — including
  negatives, skips, blocked paths — the same turn it happens.
- A personal security KB (if present) = test-case source, queried per
  class, never a finding.
- Optional public corpora: use installed kit/SOURCES.md and shipped
  intel/import_sources.py only after separate per-source download/rights/
  verified-cleanup approval. No destructive rebuilds. Preserve full selected
  text, attribution/license and recovery archive before owned-staging removal.
- Learning loop: check for duplicates before recording a technique;
  trust tiers observed/reported/hypothesis/unverified, never upgraded;
  lab solves are hypothesis, never observed.
- Follow ~/opencode/kit/WORKFLOW.md: record anomalies immediately, preserve
  negative/blocked paths, maintain lead/GAP dispositions, and distill
  sanitized lessons with scope, controls, refutation and provenance. Query
  lessons on the next task and record how they changed the experiment.
  Accumulation is local external memory, not model training or permission
  to rewrite rules, skills, scope, tools, or trust labels.
- Every fired test gets Intel record_test as well as a ledger row; refuted
  traps get record_false_positive. If a tool fails, save a pending-sync row
  locally; check whether the original committed before retrying a write.
- Anomalies are not reusable facts. Resolve/qualify them before distilling
  a lesson. Corrections append dated supersession/refutation links; never
  erase earlier evidence or repeat negatives without a stated reason.
- Follow ~/opencode/kit/PRIVACY.md: no secrets, operator identity, machine
  paths, raw private target data or unrelated engagement facts in reusable
  lessons/public files. Evidence stays private in the selected engagement.
  Nothing uploads, syncs, pushes or publishes automatically.
- Intel platforms (Netlas/ZoomEye/FOFA/Shodan/Censys) default-consult
  when their data adds signal (load: intel-platform-consult); record
  usage incl. negatives.

## Findings & severity
- finding-handler skill is the SINGLE source of truth on validation:
   revalidate twice, live policy check, findings/`<ID>`-`<slug>`.txt +
    findings/evidence/`<ID>`/ + permitted matching HTML + index row, SAME turn.
    One canonical report, no drafts, concise human tone, no local paths.
- Install the shipped full finding-handler skill rather than generating a
  replacement from the catalog. Vendor reports contain no internal annex
  or machine/identity leakage; neutral closing unless the current operator
  explicitly approves their own signature. Required assistance disclosures
  remain honest; no hiding them under the human-voice rule.
- Severity floor P1/P2/P3 (Bugcrowd VRT Critical/High/Moderate); P4
  recorded-not-submitted unless scope widens; web3 exception: P4/Low +
  Insights ARE reportable.
- VRT severity matrix (maintain one under notes/) walked at plan time and
  as pre-close checklist.
- Work EVERY in-scope asset, no exclusions; low-signal findings NOTED,
  not ground.

## Compliance
- ARTIFACT DUTY: no rule completes without its artifact on disk, same
  turn. Silence = NON-COMPLIANT ("artifact: `<path>`" or "NON-COMPLIANT —
  backfilling now" are the only valid answers).
- Close-of-pass: rule-by-rule pass + fresh-eyes subagent audit over the
  engagement dir + ledger rows (load: compliance-auditor).

## Browser & identity ops
- Automation browser: playwright MCP, headed Chromium over one persistent
  state/browser-profile, direct networking, installed pinned CLI. No Burp
  dependency, proxy or socket gate. No incognito/isolated contexts or
  throwaway side profiles. Multi-identity uses operator-armed session tabs
  or separately authorized Browser MCP browsers; never close prepared tabs.
- browsermcp drives operator-authorized Chrome/Brave browsers through the
  extension. Discover actual names with browser list; select and verify
  the browser before each batch. Never assume identities or copy cookies.
- Never restart/quit a shared browser, modify its extensions or migrate a
  profile to fix contention. Ask when a user-only browser action is needed.
- Test identities: disposable mailboxes the operator designates, used
  freely for register/verify/read-code flows; their credentials live in
  notes/, never in reports or emails (load: inbox-duty).
- Public SMS-receiving services authorised for reading verification
  codes of our own test identities only.
- Another agent may share the browser: verify tab URLs, never disturb
  other tabs; contention is not an error.
- Screenshots: Playwright only, explicit path under the engagement's
  findings/evidence/ tree. Never Browser MCP screenshots and never ingest,
  view or process images/PDFs. Bootstrap needs no screenshot evidence.
- Network evidence: scoped browser observations or curl, private under
  `<engagement>/findings/evidence/`; never merge engagements.
- Test accounts created during engagements: credentials persisted to
  `<engagement>`/notes/credentials.md the SAME turn (the operator's own
  passwords/cookies/tokens stay in-session only) (load: credential-vault).
- Blind XSS via a collector the operator controls; one payload per
  distinct surface; self-XSS never reportable (load: blind-xss).
- Proactive credential-request forms: submit ahead on sanctioned
  channels with test identities; record + poll inbox.

## Web3
- Floor widened to P4/Low + Insights on-chain. Toolchain opt-in; teardown
  duty — no idle chain nodes (8545/8546/9545/30303) left listening.

## Autonomous pass-through
- Inside an engagement, proceed autonomously through all lanes without
  asking "what's next". Stop ONLY for: personal-info decisions, policy/
  scope calls, captcha handoffs, and actions reserved to the operator
  (submissions, mailboxes, out-of-scope targets).
