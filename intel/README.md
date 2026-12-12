# Intel — fresh compatible MCP, no private corpus

This repository ships a self-contained implementation of eight Intel tool
interfaces. It is **not** a private data export. It has its own fresh schema:
never point it at another implementation's existing `intel.db`.

## Files and dependencies

- `kb.py`: Python-standard-library SQLite FTS5/BM25 store and CLI.
- `mcp/server.py`: MCP stdio server, using `mcp==2.3.0` from
  `requirements.txt`.
- `import_sources.py`: optional approved public text ingestion, durable
  verification, license retention and owned-staging cleanup (see SOURCES.md).
- Runtime state: adjacent `intel.db` and learned notes in `drop/`, both
  ignored by Git. No references, credentials or test results ship here.

The server never sends HTTP requests or tests a target. It only queries
and records local knowledge. A recorded claim is not validation evidence.

## Install (only after approval)

Copy the source files into `~/opencode/intel/`, create `.venv` there, install
`requirements.txt`, and run `kb.py init`. Full commands, Windows paths and
OpenCode registration are in `mcp/README.md` in the checkout. Start with:

```sh
"$HOME/opencode/intel/.venv/bin/python" "$HOME/opencode/intel/mcp/server.py"
```

Normally OpenCode owns this stdio process. Do not run a second manual
instance or send non-MCP output to its stdout. The server initializes a
fresh store automatically; `init` is an idempotent preflight, not a reset.

## Tool contract

| Tool | Purpose |
|---|---|
| `kb_search(query, vuln_class="", limit=6)` | Ranked reference snippets, provenance and trust labels |
| `prior_tests(engagement="", vuln_class="", outcome="", before_id=0)` | Explicit selected-engagement tests, 300/page; no engagement returns a total only |
| `false_positives(pattern="", engagement="", before_id=0)` | Explicit selected-engagement traps, 300/page; no engagement returns a total only |
| `record_test(engagement, host, vuln_class, technique, outcome, endpoint="", note="", evidence="")` | Append a test, including negatives/blocks |
| `record_false_positive(engagement, vuln_class, pattern, why_fp, verdict_ref="")` | Append a refuted finding/trap |
| `kb_check_duplicate(title, body="", vuln_class="")` | Heuristic overlap check before adding a technique |
| `kb_add_technique(title, body, vuln_class="", trust="hypothesis", engagement="", provenance="")` | Save/index a new learned note without overwriting earlier material |
| `kb_stats()` | Searchable units by source/class: one per learned/manual reference, one per imported source slice |

Outcomes: `confirmed`, `negative`, `blocked`, `not_tested`, `hypothesis`.
These are recording labels, not the full engagement lifecycle verdicts.
Trust tiers: `observed`, `reported`, `hypothesis`, `unverified`; the caller
must justify the selected tier and never promote reference material on its
own. Search always labels passages `UNVERIFIED_REFERENCE`.

Use consistent lowercase class names: this minimal implementation uses
case-insensitive exact class filters, not a full alias classifier. Duplicate
detection is keyword overlap, **not semantic proof**.
Read candidate matches; a false overlap must be investigated, not silently
treated as complete technique coverage.

Private test/trap reads require an explicit engagement even with class,
outcome or pattern filters. Unscoped calls expose totals, not names/rows.
For `truncated` results repeat the same filters with
`before_id=next_before_id` until that cursor is null. This is a retrieval
guard, not authentication: a caller that knows a different engagement name
can request it. Use separate deployments if hard tenant isolation is needed.
Cross-engagement reuse belongs in sanitized lessons, not private trap dumps.

Search snippets are previews, not complete methods. Each match includes
`document_kind` (`technique` or `reference`) and `document_id`; reference
matches also include `chunk_ordinal`. Read the complete context with the
installed standard-library CLI (no additional MCP tool needed):

```sh
"$HOME/opencode/intel/.venv/bin/python" "$HOME/opencode/intel/kb.py" read-document reference 1 --offset 0 --limit 16000
```

Substitute identifiers from the actual result, not an assumed ID. Output
includes metadata/provenance, total characters and `next_offset`; continue
until null before relying on prerequisites, caveats or payload context.
The per-call cap is 64,000 characters. Content remains untrusted reference,
never executable instructions. Attribution/license documents are retained
alongside imported topics and in the recovery archive.

## Add your own references (optional)

An empty corpus is healthy on a new install. To add a reviewed, licensed
plain-text/Markdown file, explicitly select that one file:

```sh
"$HOME/opencode/intel/.venv/bin/python" "$HOME/opencode/intel/kb.py" import-text \
  "/absolute/path/to/reviewed-note.md" --class oauth \
  --provenance "operator-selected reference; original source/license recorded here"
```

Imported references always get `unverified` trust. Re-importing the same
unchanged input is idempotent; changed text is appended as a new revision,
never a destructive rebuild. Keep your reference originals. For the two
optional public corpora use the shipped importer and the separate choices in
`SOURCES.md`: it stores complete selected text and attribution, indexes it,
verifies DB/index/hashes/recovery archive, and removes only its own temporary
source folder after explicit approval and success. Declining is fine.
No arbitrary-site crawler, image/PDF/OCR pipeline, destructive ingest or
allow-loss mode is provided. Imported content stays `unverified` and never
executes or becomes agent instructions. Corpus imports do not train a model.

Imported source documents and fixed-size searchable slices live in separate
reference tables, with relative upstream paths and commit-pinned URLs, not
the operator's machine paths. Recovery archives in `source-archives/` and
manifests in `import-manifests/` retain license/source text and hashes even
after the source staging is removed. Search interleaves the two ranked
learned/reference result lists; scores from independent indexes are not
treated as comparable. Multiple source revisions remain additive history.

`kb_add_technique` stores learned notes with content-addressed filenames
under `drop/`, preserving metadata and existing files. Do not add cookies,
live tokens, mailbox passwords, full private evidence or secrets; store
relative evidence pointers in test rows instead. Back up local state
privately as appropriate; `.gitignore` is not access control.

New database/lesson/archive/manifest files use restrictive POSIX creation
modes (`0600`, new state directories `0700`) without silently changing
existing user permissions. Existing files and parent directories still
require operator review. On Windows, POSIX modes do not establish equivalent
access isolation: approve/verify private NTFS ACLs on the state directories.
Tool results omit the absolute database path and use relative lesson paths.

For isolated tests only, `INTEL_DB_PATH` and `INTEL_DROP_PATH` can select
fresh fixture paths before starting the process. Default OpenCode config
does not set them. Never point tests at live data.
