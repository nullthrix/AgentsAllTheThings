# Templates — the artifact formats
# Consistency formats for private research artifacts. Finding-handler is
# authoritative for reports; explicit program templates override its default.

--------------------------------------------------------------------------------

## 1. Scope file (scopes/`<TARGET>`.md)

```
# <TARGET> — scope

Program URL: <live policy/brief URL — refetched at every policy check>
Status: enum determination — WILDCARD / NAMED-HOSTS / AMBIGUOUS-ASK

## In scope
<hosts / wildcard entries / named list — exactly as the program defines>

## Out of scope
<exclusions, banned classes, third-party surfaces>

## Rules of engagement
- mandated UA / headers: <...>
- rate limit: <...>
- scanner / brute / automation bans: <...>
- disclosure / safe-harbour notes: <...>

## Severity floor
<default P1–P3, or the program's own override>

## Program quirks
<known issues, dup rules, special requirements discovered later>
```

## 2. Finding file (findings/`<ID>`-`<slug>`.txt)

Use the complete shipped `skills/finding-handler/SKILL.md`, installed as
the global `finding-handler` skill. Do not regenerate a different report
format from this reference. Its defaults are:

- Plain-text vendor report only, fixed greeting, first-person singular,
  neutral closing unless the operator approves their own signature.
- Each section title between two bands of exactly 80 `=` characters;
  one long line per natural prose paragraph.
- Title, Severity, Affected URL, Description, Steps to reproduce, Proof of
  concept, Impact, Recommended fix, relevant Additional observation, and
  Attachments; full reproducible proof, with material limitations intact.
- No internal metadata/status header, policy-check diary, prior-art
  bookkeeping, credentials pointer, internal annex or machine paths.
- Attachments use bare filenames only. Raw private proof belongs under
  `findings/evidence/<ID>/`; do not leak unrelated secrets in the report.
- Matching self-contained, escaped HTML at
  `findings/evidence/<ID>-vulnerability-report.html`, unless an explicit
  program/platform format prohibits it. TXT remains canonical.

Before writing: revalidate twice, check current live policy, and try bounded
safe escalation/chaining. Keep the revalidations, policy decision, prior-art
classification, chain attempts, safe final state and pending items in
`notes/<ID>-internal-ledger.md`, the index and Intel, never inside the
vendor report. Follow current disclosure/redaction requirements. No agent
submission/publication. Fully validated P1/P2: mandatory artifacts, then pause.

## 3. Findings index row (findings/README.md)

Columns — the eight are never dropped; extra columns may be appended:

```
| ID | title | asset | class | severity | status | write-up | submission |
```

## 4. Engagement ledger row (notes/ledger.md)

One row per test — including negatives, skips, blocked paths:

```
| date | target | class | scenario/technique | request-shape | verdict | evidence-tier | artifact |
```

- verdict: PENDING / TESTING / CONFIRMED / DEAD / PARTIAL / BLOCKED / N-A / SKIPPED
- evidence-tier: OBSERVED / INFERRED / HYPOTHESIZED / DISPROVED
- artifact: relative path or "none — negative"

## 5. Engagement STATE (<engagement>/STATE.md)

```
# <ENGAGEMENT> — <one-line goal> — <PASS N, date>

Task: <what the operator asked for>
Master tracker: <path>

## Lanes
- recon:          DONE / IN-PROGRESS / BLOCKED(reason) / PARKED(reason)
- auth battery:   ...
- authz pairs:    ...
- js analysis:    ...
- browserly pass: ...

## Blockers
- <blocker + what unblocks it>

## Resume
<what the next pass does first>

## Learning and open work
Relevant lessons: <IDs; what changed in the plan>
Anomalies/leads/GAPs: <IDs, dispositions, next discriminating test>
Pending Intel sync: <stable local row IDs or none>
Private evidence: <relative pointers; never machine paths or live tokens>
```

## 6. Anomaly register entry (notes/anomalies.md)

```
## AN-<n>: <one-line observation>
Observed:     <what was seen> (OBSERVED / INFERRED + evidence pointer)
Expected:     <what should happen + why>
Benign candidates: <list>
Invariant:    <security invariant at stake>
Smallest test:<the smallest safe discriminating probe>
Status:       TO-TEST / TESTING / BENIGN / VIOLATION → finding route / DEAD
Next:         <action>
Controls:     <identity attribution, positive control and one-variable swap>
Falsifier:    <observation that would refute the hypothesis>
Evidence:     <private relative pointer; no secrets>
Links:        <lead/GAP/test/lesson IDs>
History:      <dated state changes; never erase earlier claims>
```

## 7. Credentials note (notes/credentials.md — per engagement)

```
## <account-id>
identity:    <email/username>
secret:      <password/token>
role/tenant: <...>
created:     <date> via <self-register / admin API / ...>
host:        <login URL>
```

Written the SAME turn the account is created. The operator's own
mailbox passwords / cookies / live tokens never go here — those stay
in-session only.

## 8. Lead and GAP registers (per engagement notes/)

```
| ID | date | anomaly/test link | hypothesis or missing capability | status | next discriminating test / unblock action | evidence | disposition history |
```

Use separate `leads.md` and `gaps.md`. Missing access remains PARTIAL/BLOCKED,
not a negative. Record safe N/A/SKIP reasons explicitly.

## 9. Learning candidate / reusable lesson

```
ID/title: <neutral method name>
Class/trust: <class> / <observed|reported|hypothesis|unverified>
Provenance: <public source or private relative reference; no machine paths>
Discovery signal: <what led to the experiment>
Preconditions/invariant: <roles, state, protected boundary>
Smallest experiment: <synthetic owned-object shape, one changed variable>
Controls/refutation: <what discriminated a bug from benign behavior>
Negative paths: <what failed and what that established>
Limits/falsifier: <where it does not apply; what disproves it>
Duplicate check: <existing matches and disposition>
Privacy review: <sanitized; no identities, secrets, raw private data>
Correction/supersedes: <IDs or none; dated explanation>
Next application: <what a later experiment should do differently>
```

Use `<engagement>/notes/learning.md` for private candidates and Intel
`kb_add_technique` for sanitized qualified lessons. Do not embed raw proof.

## 10. Global knowledge index and learning/reuse log

`notes/knowledge-index.md`:

```
| lesson ID | class | title | trust | provenance / relative pointer | corrections / limits |
```

`notes/learning-log.md`:

```
| date | lesson ID | learned / reused / refuted / superseded | synthetic/generalized context | experiment changed / negative avoided | private relative pointer |
```

Initialize with empty tables. Never copy historical data from the author.

## 11. Pending Intel synchronization

`<engagement>/notes/pending-sync.md`:

```
| local row ID | tool | sanitized arguments / private ledger pointer | failure | readback before retry | status / recorded ID |
```

A timeout may follow a committed write; verify before replay to avoid
duplicates. File-based ledger remains required while the tool is blocked.
