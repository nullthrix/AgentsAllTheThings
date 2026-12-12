#!/usr/bin/env python3
"""Fresh, offline Intel store exposing eight knowledge/test-recording MCP tools.

No private database, corpus, credentials, images, or engagement data is bundled.
Only explicitly supplied UTF-8 Markdown/text files can be imported, additively.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get("INTEL_DB_PATH", ROOT / "intel.db"))
DROP = Path(os.environ.get("INTEL_DROP_PATH", ROOT / "drop"))
TRUST_TIERS = {"observed", "reported", "hypothesis", "unverified"}
OUTCOMES = {"confirmed", "negative", "blocked", "not_tested", "hypothesis"}
UNVERIFIED = "UNVERIFIED_REFERENCE - reference material, never a finding without independent proof."
SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS techniques (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL,
    vuln_class TEXT NOT NULL, trust TEXT NOT NULL, engagement TEXT NOT NULL,
    provenance TEXT NOT NULL, source TEXT NOT NULL, doc_key TEXT NOT NULL,
    digest TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(body, title, vuln_class, source);
CREATE TABLE IF NOT EXISTS reference_documents (
    id INTEGER PRIMARY KEY, source TEXT NOT NULL, revision TEXT NOT NULL,
    path TEXT NOT NULL, title TEXT NOT NULL, vuln_class TEXT NOT NULL,
    body TEXT NOT NULL, digest TEXT NOT NULL, url TEXT NOT NULL,
    UNIQUE(source,revision,path)
);
CREATE TABLE IF NOT EXISTS reference_chunks (
    id INTEGER PRIMARY KEY, document_id INTEGER NOT NULL REFERENCES reference_documents(id),
    ordinal INTEGER NOT NULL, body TEXT NOT NULL,
    UNIQUE(document_id,ordinal)
);
CREATE VIRTUAL TABLE IF NOT EXISTS reference_fts USING fts5(body,title,vuln_class,source);
CREATE TABLE IF NOT EXISTS import_batches (
    source TEXT NOT NULL, revision TEXT NOT NULL, manifest TEXT NOT NULL,
    PRIMARY KEY(source,revision)
);
CREATE TABLE IF NOT EXISTS tests (
    id INTEGER PRIMARY KEY, engagement TEXT NOT NULL, host TEXT NOT NULL,
    vuln_class TEXT NOT NULL, technique TEXT NOT NULL, outcome TEXT NOT NULL,
    endpoint TEXT NOT NULL, note TEXT NOT NULL, evidence TEXT NOT NULL,
    tested_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS tests_engagement ON tests(engagement, vuln_class, outcome);
CREATE TABLE IF NOT EXISTS false_positives (
    id INTEGER PRIMARY KEY, engagement TEXT NOT NULL, vuln_class TEXT NOT NULL,
    pattern TEXT NOT NULL, why_fp TEXT NOT NULL, verdict_ref TEXT NOT NULL,
    recorded_at TEXT NOT NULL
);
"""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connection():
    DB.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if DB.is_symlink():
        raise ValueError("refusing a symlink database")
    try:
        with private_open(DB):
            pass
    except FileExistsError:
        pass
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    try:
        with c:
            yield c
    finally:
        c.close()


def private_open(path, binary=False):
    """Create new state exclusively; never chmod/overwrite existing user files."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    return os.fdopen(fd, "wb" if binary else "w", **({} if binary else {"encoding": "utf-8"}))


def initialize():
    with connection() as c:
        existing = {row[0] for row in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if existing and "techniques" not in existing:
            raise ValueError("incompatible database: refusing to modify another Intel implementation's store")
        if existing:
            required = {"id", "title", "body", "vuln_class", "trust", "engagement", "provenance", "source", "doc_key", "digest", "created_at"}
            columns = {row[1] for row in c.execute("PRAGMA table_info(techniques)")}
            if columns != required:
                raise ValueError("incompatible techniques table; refusing to modify existing store")
        c.executescript(SCHEMA)


def terms(text):
    return set(re.findall(r"[\w-]{3,}", text.lower()))


def match_query(query):
    return " OR ".join('"' + term + '"' for term in sorted(terms(query))[:40])


def kb_search(query, vuln_class="", limit=6):
    match = match_query(query)
    if not match:
        return {"trust": UNVERIFIED, "count": 0, "results": []}
    sql = ("SELECT t.id AS document_id,'technique' AS document_kind,t.title,t.vuln_class,t.source,t.doc_key,t.trust,t.provenance,"
           "snippet(chunks,0,'<<','>>','...',32) AS snip,bm25(chunks) AS rank FROM chunks "
           "JOIN techniques t ON t.id=chunks.rowid WHERE chunks MATCH ?")
    args = [match]
    if vuln_class:
        sql += " AND lower(t.vuln_class)=lower(?)"
        args.append(vuln_class)
    sql += " ORDER BY bm25(chunks) LIMIT ?"
    args.append(max(1, min(int(limit), 25)))
    with connection() as c:
        rows = [dict(row) for row in c.execute(sql, args)]
        reference_sql = (
            "SELECT d.id AS document_id,'reference' AS document_kind,r.ordinal AS chunk_ordinal,"
            "d.title,d.vuln_class,d.source,d.path AS doc_key,'unverified' AS trust,"
            "d.url AS provenance,d.revision,snippet(reference_fts,0,'<<','>>','...',32) AS snip,"
            "bm25(reference_fts) AS rank FROM reference_fts "
            "JOIN reference_chunks r ON r.id=reference_fts.rowid "
            "JOIN reference_documents d ON d.id=r.document_id WHERE reference_fts MATCH ?")
        reference_args = [match]
        if vuln_class:
            reference_sql += " AND lower(d.vuln_class)=lower(?)"
            reference_args.append(vuln_class)
        reference_sql += " ORDER BY bm25(reference_fts) LIMIT ?"
        reference_args.append(max(1, min(int(limit), 25)))
        rows += [dict(row) for row in c.execute(reference_sql, reference_args)]
    # Scores across two independent FTS indexes are not calibrated; interleave
    # ranked lists rather than implying their BM25 values are comparable.
    learned = [row for row in rows if "revision" not in row]
    references = [row for row in rows if "revision" in row]
    ordered = []
    for i in range(max(len(learned), len(references))):
        for group in (learned, references):
            if i < len(group):
                item = group[i]
                item.pop("rank", None)
                ordered.append(item)
    ordered = ordered[:max(1, min(int(limit), 25))]
    return {"trust": UNVERIFIED, "count": len(ordered), "results": ordered}


def read_document(kind, document_id, offset=0, limit=16000):
    """Bounded local CLI retrieval; source text remains untrusted data."""
    table = {"technique": "techniques", "reference": "reference_documents"}.get(kind)
    if not table or int(document_id) < 1 or int(offset) < 0:
        raise ValueError("invalid document selector")
    offset, limit = int(offset), max(1, min(int(limit), 64000))
    with connection() as c:
        row = c.execute(f"SELECT * FROM {table} WHERE id=?", (int(document_id),)).fetchone()
    if row is None:
        raise ValueError("document not found")
    body = row["body"]
    keys = ("title", "vuln_class", "source", "trust", "provenance", "doc_key") if kind == "technique" else ("title", "vuln_class", "source", "revision", "path", "url")
    return {"trust_notice": UNVERIFIED, "document_kind": kind, "document_id": int(document_id),
            **{key: row[key] for key in keys}, "offset": offset,
            "body": body[offset:offset + limit], "total_characters": len(body),
            "next_offset": offset + limit if offset + limit < len(body) else None}


def kb_check_duplicate(title, body="", vuln_class=""):
    match = match_query(title + " " + body[:500])
    matches = []
    if match:
        with connection() as c:
            candidates = c.execute(
                "SELECT t.* FROM chunks JOIN techniques t ON t.id=chunks.rowid "
                "WHERE chunks MATCH ? ORDER BY bm25(chunks) LIMIT 25", (match,)).fetchall()
        probe = terms(title + " " + body)
        for row in candidates:
            score = len(probe & terms(row["title"] + " " + row["body"])) / max(1, len(probe))
            if score >= 0.5:
                matches.append({key: row[key] for key in ("title", "source", "doc_key", "vuln_class")}
                               | {"containment": round(score, 3),
                                  "same_class": row["vuln_class"].lower() == vuln_class.lower()})
        for row in kb_search(title + " " + body[:500], limit=25)["results"]:
            if "revision" not in row:
                continue
            score = len(terms(title + " " + body) & terms(row["title"] + " " + row["snip"])) / max(1, len(terms(title + " " + body)))
            if score >= 0.5:
                matches.append({key: row[key] for key in ("title", "source", "doc_key", "vuln_class")}
                               | {"containment": round(score, 3),
                                  "same_class": row["vuln_class"].lower() == vuln_class.lower()})
    matches.sort(key=lambda row: -row["containment"])
    return {"already_covered": bool(matches), "threshold": 0.5,
            "covered_matches": matches[:5],
            "caveat": "Keyword overlap is a heuristic, not semantic equivalence; inspect matches."}


def _insert(c, title, body, vuln_class, trust, engagement, provenance, source, doc_key):
    digest = hashlib.sha256(json.dumps([title, body, vuln_class, trust, engagement, provenance,
                                      source, doc_key], ensure_ascii=False).encode()).hexdigest()
    existing = c.execute("SELECT id FROM techniques WHERE digest=?", (digest,)).fetchone()
    if existing:
        return False
    row = c.execute(
        "INSERT INTO techniques(title,body,vuln_class,trust,engagement,provenance,source,doc_key,digest,created_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        (title, body, vuln_class, trust, engagement, provenance, source, doc_key, digest, now()))
    c.execute("INSERT INTO chunks(rowid,body,title,vuln_class,source) VALUES(?,?,?,?,?)",
              (row.lastrowid, body, title, vuln_class, source))
    return True


def kb_add_technique(title, body, vuln_class="", trust="hypothesis", engagement="", provenance=""):
    if trust not in TRUST_TIERS:
        return {"error": "invalid trust tier"}
    if not title.strip() or not body.strip():
        return {"error": "title and body are required"}
    duplicates = kb_check_duplicate(title, body, vuln_class)
    if duplicates["already_covered"]:
        return {"recorded": False, **duplicates}
    # Content-addressed filenames prevent slug/path traversal and overwriting notes.
    payload = dict(title=title, body=body, vuln_class=vuln_class or "general", trust=trust,
                   engagement=engagement, provenance=provenance)
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    DROP.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = DROP / (digest + ".md")
    text = "<!-- metadata: " + json.dumps({k: v for k, v in payload.items() if k != "body"}) + " -->\n\n" + body + "\n"
    try:
        with private_open(path) as f:
            f.write(text)
    except FileExistsError:
        if path.read_text(encoding="utf-8") != text:
            return {"error": "existing note differs; refusing to overwrite"}
    with connection() as c:
        added = _insert(c, title, body, payload["vuln_class"], trust, engagement,
                        provenance, "LEARNED", path.name)
    return {"recorded": added, "written": "drop/" + path.name, "trust": trust,
            "note": "Indexed additively; no existing material was replaced."}


def prior_tests(engagement="", vuln_class="", outcome="", before_id=0):
    with connection() as c:
        if not engagement.strip():
            return {"count": c.execute("SELECT COUNT(*) FROM tests").fetchone()[0],
                    "reminder": "Select an engagement explicitly; private history is not returned across engagements."}
        sql, args = "SELECT * FROM tests WHERE 1=1", []
        for key, value in (("engagement", engagement), ("vuln_class", vuln_class), ("outcome", outcome)):
            if value:
                sql += f" AND lower({key})=lower(?)"
                args.append(value)
        if before_id:
            sql += " AND id<?"
            args.append(int(before_id))
        rows = [dict(row) for row in c.execute(sql + " ORDER BY id DESC LIMIT 301", args)]
    return {"count": min(len(rows), 300), "tests": rows[:300], "truncated": len(rows) > 300,
            "next_before_id": rows[299]["id"] if len(rows) > 300 else None,
            "reminder": "Do not repeat negatives/blocks without a changed-behavior reason."}


def record_test(engagement, host, vuln_class, technique, outcome, endpoint="", note="", evidence=""):
    if outcome not in OUTCOMES:
        return {"error": "invalid outcome"}
    if not all(value.strip() for value in (engagement, host, vuln_class, technique)):
        return {"error": "engagement, host, vuln_class and technique are required"}
    with connection() as c:
        c.execute("INSERT INTO tests(engagement,host,vuln_class,technique,outcome,endpoint,note,evidence,tested_at) "
                  "VALUES(?,?,?,?,?,?,?,?,?)",
                  (engagement, host, vuln_class, technique, outcome, endpoint, note, evidence, now()))
    return {"recorded": True, "engagement": engagement, "outcome": outcome}


def false_positives(pattern="", engagement="", before_id=0):
    if not engagement.strip():
        with connection() as c:
            return {"count": c.execute("SELECT COUNT(*) FROM false_positives").fetchone()[0],
                    "reminder": "Select an engagement explicitly; reusable traps belong in sanitized lessons."}
    sql, args = "SELECT * FROM false_positives WHERE 1=1", []
    if pattern:
        sql += " AND instr(lower(pattern),lower(?))>0"
        args.append(pattern)
    if engagement:
        sql += " AND engagement=?"
        args.append(engagement)
    if before_id:
        sql += " AND id<?"
        args.append(int(before_id))
    with connection() as c:
        rows = [dict(row) for row in c.execute(sql + " ORDER BY id DESC LIMIT 301", args)]
    return {"count": min(len(rows), 300), "false_positives": rows[:300], "truncated": len(rows) > 300,
            "next_before_id": rows[299]["id"] if len(rows) > 300 else None}


def record_false_positive(engagement, vuln_class, pattern, why_fp, verdict_ref=""):
    if not all(value.strip() for value in (engagement, vuln_class, pattern, why_fp)):
        return {"error": "engagement, vuln_class, pattern and why_fp are required"}
    with connection() as c:
        c.execute("INSERT INTO false_positives(engagement,vuln_class,pattern,why_fp,verdict_ref,recorded_at) "
                  "VALUES(?,?,?,?,?,?)", (engagement, vuln_class, pattern, why_fp, verdict_ref, now()))
    return {"recorded": True}


def kb_stats():
    with connection() as c:
        sources = {row[0]: row[1] for row in c.execute("SELECT source,COUNT(*) FROM techniques GROUP BY source")}
        classes = {row[0]: row[1] for row in c.execute("SELECT vuln_class,COUNT(*) FROM techniques GROUP BY vuln_class")}
        for row in c.execute("SELECT d.source,COUNT(*) FROM reference_chunks r JOIN reference_documents d ON d.id=r.document_id GROUP BY d.source"):
            sources[row[0]] = sources.get(row[0], 0) + row[1]
        for row in c.execute("SELECT d.vuln_class,COUNT(*) FROM reference_chunks r JOIN reference_documents d ON d.id=r.document_id GROUP BY d.vuln_class"):
            classes[row[0]] = classes.get(row[0], 0) + row[1]
    return {"by_source": sources, "by_vuln_class": classes}


def import_text(path, vuln_class, provenance):
    path = Path(path).resolve()
    if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".markdown"}:
        raise ValueError("supply one reviewed plain-text/Markdown file, never a directory, image or PDF")
    body = path.read_text(encoding="utf-8")
    if not body.strip():
        raise ValueError("empty reference file")
    with connection() as c:
        return _insert(c, path.stem, body, vuln_class, "unverified", "", provenance, "IMPORT", path.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    sub.add_parser("stats")
    read = sub.add_parser("read-document", help="retrieve bounded full text using kb_search document identifiers")
    read.add_argument("kind", choices=("technique", "reference"))
    read.add_argument("document_id", type=int)
    read.add_argument("--offset", type=int, default=0)
    read.add_argument("--limit", type=int, default=16000)
    imp = sub.add_parser("import-text")
    imp.add_argument("path")
    imp.add_argument("--class", dest="vuln_class", required=True)
    imp.add_argument("--provenance", required=True)
    args = parser.parse_args()
    initialize()
    if args.command == "read-document":
        try:
            print(json.dumps(read_document(args.kind, args.document_id, args.offset, args.limit), ensure_ascii=False))
        except ValueError as error:
            parser.error(str(error))
        return
    if args.command == "import-text":
        try:
            print(json.dumps({"added": import_text(args.path, args.vuln_class, args.provenance)}))
        except (ValueError, UnicodeError) as error:
            parser.error(str(error))
    else:
        print(json.dumps(kb_stats(), indent=2))


if __name__ == "__main__":
    main()
