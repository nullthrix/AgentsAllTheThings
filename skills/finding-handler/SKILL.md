---
name: Finding Handler
description: Use immediately when an authorized live-target vulnerability validates, before writing a finding; revalidate twice, check policy, bound escalation, and produce private canonical submission text, matching HTML, evidence and index without submitting.
---

# Finding Handler

## Trigger and inputs

Load immediately when a live bug validates, before writing about it. Read
the selected engagement's scope/policy, installed
`~/opencode/kit/globalRules.md`, `~/opencode/kit/WORKFLOW.md`,
`~/opencode/kit/PRIVACY.md`, `~/opencode/kit/templates.md`, and any current
operator-approved program/platform report template. A lab result is a
hypothesis, not a live finding. No selected scope/authorization: stop.
Resolve these home-based paths for the current operator; they are not
relative to the global skill directory. Never put resolved paths in reports.

This is the portable report-handling workflow. It includes **no author's
identity/signature, private paths, credentials or historical environment**.
Use the new operator's approved program format. Do not import personal
details merely because an earlier report used them.

## Flow — run in order

### 1. Revalidate twice

Reproduce the proven minimal PoC two additional times with valid current
sessions/tokens where needed. Preserve identity attribution, positive
controls, response content and owner-side persisted state for writes.
Remain bounded, owned-object-only, reversible and within policy/pacing.
Fresh state cannot mean cloning a browser profile or copying credentials.

If either repetition fails, do not file a validated report. Downgrade to
hypothesis/PARTIAL as appropriate, record all attempts including negatives,
retain anomalies and tell the operator what discriminating test remains.
Never erase test history because the report cannot be filed.

### 2. Check live policy and reporting requirements

Re-fetch the program URL from the exact scope file. Check eligible asset/
feature, rewarded severity, exclusions, disqualifiers, channel, safe harbor,
disclosure restrictions, evidence redaction and the required report template.
Save the decision privately. A failed fetch may use the saved policy only
as an internal fallback; live eligibility remains an open pre-submission
item. Never represent a cached policy as live-verified or put internal
policy-fetch troubleshooting in the vendor report.

If the current platform/program requires a specific body, no greeting,
TXT-only, no HTML, required disclosure, or different severity scale, obey
that explicit requirement and record the override internally. Do not
silently expand a one-program exception into a global rule.

### 3. Bound escalation and chaining before writing

Ask what the demonstrated weakness unlocks: another protected action,
privilege/tenant boundary, token/state reuse or impact amplifier. Test only
the smallest policy-permitted end-to-end chain using owned identities and
objects. Third-party, other-user, destructive, payment or irreversible
steps require explicit sign-off; record the blocker instead of proceeding.

Leave a private chain record: attempted ladder, controls, outcome, limits
and safe final state/cleanup. A ladder is complete when tried to the safe
boundary or explicitly blocked, not when higher impact was imagined.
If a chain leg validates P1/P2, finish **only that new finding's required
report/evidence/index/learning artifacts**, then pause and notify the
operator; do not keep hunting to finish the original lower-priority file.

### 4. Write same-turn canonical artifacts

All paths below are **relative to the selected private engagement**, never
the public checkout:

- `findings/<ID>-<slug>.txt` — canonical vendor-facing plain-text report.
- `findings/evidence/<ID>/` — exact private captures and optional PNG proof.
- `findings/evidence/<ID>-vulnerability-report.html` — matching rendered
  HTML copy, unless the current explicit template prohibits it.
- `findings/README.md` — ID | title | asset | class | severity | status |
  write-up | submission (at least these eight columns).
- `notes/<ID>-internal-ledger.md` — revalidations, policy decision, chain
  ladder, cleanup, severity rationale, caveats and pending human actions.

Never create alternate report drafts or an engagement-root evidence folder.
The text file is **only the report**. No internal metadata banner, status
line, validation/revalidation diary, credentials record, scope/artifact
pointer, local filesystem path, internal annex, instructions to the operator
or unfinished question belongs in it. Facts needed for reproduction go in
the report itself; private bookkeeping goes in the ledger/index/chat.

### 5. Default plain-text format and voice

Unless the program template overrides it, start exactly:

```text
Hello team,

I would like to report this vulnerability:
```

For every titled section use a band of **exactly 80 `=` characters**, then
the title, then another 80-character band, then a blank line and the content.
Do not substitute title-length underlines. Use these sections in order:

1. Title
2. Severity (only supported level/vector/score; do not invent CVSS)
3. Affected URL
4. Description
5. Steps to reproduce (numbered, exact and self-contained)
6. Proof of concept (verbatim reproducing requests/responses and controls)
7. Impact (demonstrated unauthorized outcome, not hypothetical escalation)
8. Recommended fix
9. Additional observation (only a relevant factual caveat/control)
10. Attachments (only the proof set triage needs)

After the final content add an 80-character closing band and a neutral
`Regards,` closing. Do **not** copy an identity/signature from the skill's
source or invent one. Add a name/handle only with the operator's explicit
approval for that exact value and destination; otherwise leave it neutral.

Write in first-person singular or use impersonal technical statements:
"I observed" or "the server returns...", never "we/our/us" or third-person
self-references such as "the researcher/the reporter/the tester/the author".
Quoted vendor text, verbatim disclosure prompts and attachment filenames
are exceptions. No filler, bullet spam, automation meta-language or claims
of novelty from missing search results. Required AI-assistance disclosure
must be honest; never suppress it to sound human.

Each natural prose paragraph stays on **one long line**, not hard-wrapped.
Numbered steps, HTTP transcripts and commands retain natural line breaks.
Keep the narrative concise without trimming reproducible proof. Preserve
exact evidence privately; the submission copy follows program data-handling
and redaction requirements. Never expose operator mailbox credentials,
live personal tokens or unrelated private data as "proof". If secrets are
needed to reproduce, use controlled test material permitted for disclosure
or pause for approval; never invent redacted values and call them verbatim.

Recommended fix is mandatory by default. Tie it to the established defect;
when root cause is uncertain, label deeper vendor checks as suggestions.
An actually inapplicable remedy needs an explicit internal/chat reason.

### 6. Evidence and attachments

Preserve the exact request/response/control/state proof needed to reproduce,
plus discovery provenance and cleanup internally. Status codes alone are
not proof. Raw evidence stays in the selected engagement and is never
ingested wholesale into Memory, reusable lessons or public code.

For visible-state bugs, obtain appropriate Playwright PNG screenshots at
explicit paths under `findings/evidence/<ID>/`, if policy/access permits.
Verify nonzero file size only; never ingest/view/process images or PDFs,
never call Browser MCP screenshots, and never restart a shared browser for
evidence. If a screenshot is unsafe/unavailable, record the reason and
which text/state proof establishes the outcome instead.

List every attachment needed by triage in one short Attachments section,
using **bare filenames only**, no directory components or local paths.
Typically the reproducing transcript, observed effect and a control suffice;
do not pad a fixed quota or attach unrelated/internal/duplicate captures.
Include adverse evidence/limitations when material; never hide a result
that contradicts the finding. Such a contradiction may require downgrade.

### 7. Matching, self-contained HTML

The `.txt` remains canonical. HTML must contain the **same facts and wording**
and be regenerated in the same turn whenever the body changes. It must be
one self-contained file: inline CSS, no JavaScript, remote assets, trackers,
embedded screenshots, local-system links or machine metadata. Escape all
report text and HTTP payloads as data, never execute evidence markup.

Layout:

- Approximately 900px fluid reading column and responsive/print styles.
- Small TITLE kicker, `<h1>` prefixed `[Vulnerability Report] `, then wrapping
  metadata chips: severity (CVSS only if justified), category, target.
- Exact same greeting, followed by uppercase bold section headings with a
  2px rule. Same sections/content as text; numbered reproduction steps.
- Monospace request/response blocks scroll horizontally without widening
  the page; normal prose reflows. Attachments: one bare filename per line.
- Same neutral or explicitly approved closing in bold under a 2px rule.

Verify HTML renders with body text and styled headings using an authorized
text/DOM-only preview when possible, not an image/PDF ingestion workflow.
Do not start a server without approval; if one is approved, bind loopback
and stop only that temporary process afterward. If preview is unavailable,
record the limitation internally rather than pretending a render check ran.

### 8. Submission-ready, privacy and consistency checks

- Does every vendor-report line make sense when pasted into the submission
  form unchanged? Remove internal commentary; keep required disclosures.
- Facts, severity, reproduction, caveats, attachments and wording match
  across text/HTML; no claim exceeds the evidence.
- Inspect `we|our|us` and `reporter|researcher|tester|author` word hits in both
  files; allow only the quoted-text/prompt/filename exceptions above.
- Every attachment entry is a bare filename. No absolute/relative machine
  path, username, device detail, cookie or unrelated secret leaked.
- Check exactly 80-character text bands and paragraph wrapping; verify
  HTML is escaped, script-free and self-contained.
- A material correction edits the report **body in place** and regenerates
  HTML; never append a revalidation/update section. Preserve prior internal
  evidence/history and mark obsolete claims in the private ledger.
- Run bounded prior-art checking if required by policy; do not claim
  acceptance/novelty or mark a submission link without actual evidence.

### 9. Learning and close-out

Record all attempts with Intel `record_test` and the ledger. Run the
WORKFLOW.md discovery-path learning loop: sanitized method, discriminating
control, failed approaches, limits, trust and duplicate check. Keep secrets,
machine paths, operator identity and private target data out of lesson text.

Update the eight-column index with actual status/pending items. Tell the
operator the ID, supported severity, live-policy verdict, reproduction
result, cleanup/final state and relative report locations. Fully validated
P1/P2: pause after mandatory artifacts, no other hunting until explicit
resume. **Never send, submit or publish the report**; the operator does that.

## Artifact contract

Revalidation/control/chain/policy ledger + canonical TXT + permitted matching
HTML + scoped evidence + eight-column index + Intel rows + sanitized
discovery lesson (or existing lesson link/pending-sync blocker). Missing
required proof stays PARTIAL/BLOCKED, never silently complete.
