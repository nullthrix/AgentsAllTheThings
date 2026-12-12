#!/usr/bin/env python3
"""Opt-in public text imports. Never execute source files or rebuild a corpus.

Downloads only from fixed public GitHub repositories; stores reviewed-category
Markdown/text, attribution and license notices. Removes only its own staging
tree after durable body/hash/index verification and explicit cleanup consent.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import tarfile
import tempfile
from urllib.parse import quote
from urllib.request import Request, urlopen
import uuid

import kb

SOURCES = {
    "patt": {"repo": "swisskyrepo/PayloadsAllTheThings", "source": "PATT", "branch": "master",
             "why": "Add searchable payload/context/bypass references for security test-case design.",
             "terms": "MIT at upstream; retain copyright/license and separately credited material's terms.",
             "notices": {"LICENSE", "LICENSE.md", "LICENSE.txt", "README.md"},
             "required": {"LICENSE", "README.md"}},
    "hacktricks": {"repo": "HackTricks-wiki/hacktricks", "source": "HACKTRICKS", "branch": "master",
                   "why": "Add searchable web, network, identity, privilege, crypto and related methodology references.",
                   "terms": "Original text: CC BY-NC 4.0 (noncommercial), with attribution; third-party content may differ. Paid/commercial use needs suitable permission. Do not assume bug bounty use is licensed.",
                   "notices": {"src/LICENSE.md", "src/README.md", "src/welcome/hacktricks-values-and-faq.md"},
                   "required": {"src/LICENSE.md", "src/README.md", "src/welcome/hacktricks-values-and-faq.md"}},
}
HT_TOPICS = {"pentesting-web", "network-services-pentesting", "windows-hardening", "linux-hardening",
             "generic-methodologies-and-resources", "generic-hacking", "crypto", "blockchain", "cloud",
             "ai", "pentesting-ai", "red-team"}
HT_SKIP = {"mobile-pentesting", "ios-exploiting", "pentesting-wifi", "basic-forensic-methodology"}
MAX_FILE = 12 * 1024 * 1024
MAX_TEXT = 600 * 1024 * 1024


def classify(path):
    text = path.lower().replace("-", " ").replace("_", " ")
    for pattern, label in (
        (r"sql|sqli", "sql injection"), (r"xss|cross site scripting", "xss"),
        (r"ssrf|server side request", "ssrf"), (r"oauth|openid", "oauth"),
        (r"jwt|json web token", "jwt"), (r"csrf", "csrf"), (r"cors", "cors"),
        (r"graphql", "graphql"), (r"ssti|template injection", "ssti"),
        (r"xxe|external entity", "xxe"), (r"deserializ", "deserialization"),
        (r"upload", "file upload"), (r"traversal|file inclusion", "path traversal"),
        (r"race condition", "race condition"), (r"prototype pollution", "prototype pollution"),
        (r"access control|idor|bola", "access control"),
        (r"auth|login|password|session|mfa", "authentication"),
        (r"active directory|kerberos|ntlm", "active directory"),
        (r"blockchain|solidity|smart contract", "blockchain"),
        (r"crypto", "crypto"), (r"cloud", "cloud"),
    ):
        if re.search(pattern, text):
            return label
    parts = PurePosixPath(path).parts
    return (parts[1] if parts and parts[0] == "src" and len(parts) > 1 else parts[0]).replace("-", " ").lower()


def selected(source, name):
    path = PurePosixPath(name)
    if (not name or any(ord(char) < 32 for char in name) or "\\" in name or ":" in name
            or path.is_absolute() or ".." in path.parts or any(part.startswith(".") for part in path.parts)):
        return False
    if source == "hacktricks":
        if name in SOURCES[source]["notices"]:
            return True
        if len(path.parts) < 3 or path.parts[0] != "src" or path.parts[1] not in HT_TOPICS:
            return False
        if any(part in HT_SKIP for part in path.parts):
            return False
    return path.suffix.lower() in {".md", ".txt", ".markdown"} or name in SOURCES[source]["notices"]


def get_json(url):
    with urlopen(Request(url, headers={"User-Agent": "AgentsAllTheThings-source-import", "Accept": "application/vnd.github+json"}), timeout=60) as response:
        return json.load(response)


def download(source, stage):
    info = SOURCES[source]
    revision = get_json(f"https://api.github.com/repos/{info['repo']}/commits/{info['branch']}")["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("unexpected upstream revision")
    url = f"https://codeload.github.com/{info['repo']}/tar.gz/{revision}"
    total, documents, seen = 0, [], set()
    # Stream archive members, never extract paths or read images/PDFs/binaries.
    # Archive transport may contain those bytes; only allowed text is decoded.
    with urlopen(Request(url, headers={"User-Agent": "AgentsAllTheThings-source-import"}), timeout=120) as response:
        with tarfile.open(fileobj=response, mode="r|gz") as archive:
            for member in archive:
                archive_path = PurePosixPath(member.name)
                if archive_path.is_absolute() or ".." in archive_path.parts:
                    continue
                relative = archive_path.parts[1:]
                name = PurePosixPath(*relative).as_posix() if relative else ""
                if not member.isfile() or not name or not selected(source, name):
                    continue
                if name in seen:
                    raise ValueError("duplicate archive path; source retained, no cleanup")
                seen.add(name)
                if member.size > MAX_FILE:
                    raise ValueError("selected text exceeds per-file bound; source retained, no cleanup")
                total += member.size
                if total > MAX_TEXT:
                    raise ValueError("selected text exceeds import bound; source retained, no cleanup")
                stream = archive.extractfile(member)
                raw = stream.read(MAX_FILE + 1)
                if b"\0" in raw:
                    raise ValueError("selected file appears binary; source retained, no cleanup")
                body = raw.decode("utf-8-sig")
                destination = stage / "text" / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(body, encoding="utf-8")
                if body.strip():
                    documents.append({"path": name, "body": body})
    if not documents:
        raise ValueError("upstream layout yielded zero text documents; refusing success")
    return revision, documents


def validate_documents(source, revision, documents):
    if source not in SOURCES or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("unknown source or non-pinned revision")
    info = SOURCES[source]
    paths = [doc["path"] for doc in documents]
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate upstream path; refusing ambiguous import")
    if not info["required"].issubset(paths):
        raise ValueError("required upstream license/attribution text missing; no cleanup")
    if not any(name not in info["notices"] for name in paths):
        raise ValueError("no topic text selected; upstream layout may have changed")
    for doc in documents:
        if not selected(source, doc["path"]) or not doc["body"].strip() or "\0" in doc["body"]:
            raise ValueError("unexpected, empty or non-text source document")


def ingest_documents(source, revision, documents, *, license_confirmed=False):
    """Offline ingestion core, also exercised with synthetic fixtures."""
    if not license_confirmed:
        raise ValueError("usage rights must be confirmed")
    validate_documents(source, revision, documents)
    info = SOURCES[source]
    manifest_docs, added = [], 0
    with kb.connection() as c:
        for doc in documents:
            name, body = doc["path"], doc["body"]
            if not selected(source, name):
                raise ValueError("unexpected unselected path")
            digest = hashlib.sha256(body.encode()).hexdigest()
            title = next((line.lstrip("# ").strip() for line in body.splitlines() if line.startswith("# ")), PurePosixPath(name).stem)
            url = f"https://github.com/{info['repo']}/blob/{revision}/{quote(name, safe='/')}"
            cls = "license" if name in info["notices"] else classify(name)
            old = c.execute("SELECT id,digest FROM reference_documents WHERE source=? AND revision=? AND path=?",
                            (info["source"], revision, name)).fetchone()
            if old:
                if old["digest"] != digest:
                    raise ValueError("same upstream revision/path has different body; refusing overwrite")
                document_id = old["id"]
            else:
                row = c.execute("INSERT INTO reference_documents(source,revision,path,title,vuln_class,body,digest,url) VALUES(?,?,?,?,?,?,?,?)",
                                (info["source"], revision, name, title, cls, body, digest, url))
                document_id = row.lastrowid
                # Character slices preserve ALL text, including code fences,
                # headings, payloads and source attribution, without truncation.
                for ordinal, offset in enumerate(range(0, len(body), 1800)):
                    piece = body[offset:offset + 1800]
                    chunk = c.execute("INSERT INTO reference_chunks(document_id,ordinal,body) VALUES(?,?,?)", (document_id, ordinal, piece))
                    c.execute("INSERT INTO reference_fts(rowid,body,title,vuln_class,source) VALUES(?,?,?,?,?)",
                              (chunk.lastrowid, piece, title, cls, info["source"]))
                added += 1
            manifest_docs.append({"path": name, "sha256": digest, "document_id": document_id,
                                  "chunks": (len(body) + 1799) // 1800})
        manifest = {"source": source, "repository": f"https://github.com/{info['repo']}", "revision": revision,
                    "trust": "unverified", "terms": info["terms"], "imported_at": kb.now(),
                    "documents": manifest_docs, "count": len(manifest_docs), "added": added,
                    "chunks": sum(doc["chunks"] for doc in manifest_docs),
                    "transform": "UTF-8 BOM normalization only; original text retained; fixed-size searchable slices"}
        old_batch = c.execute("SELECT manifest FROM import_batches WHERE source=? AND revision=?",
                              (source, revision)).fetchone()
        if old_batch and stable_manifest(json.loads(old_batch["manifest"])) != stable_manifest(manifest):
            raise ValueError("existing import manifest differs; refusing cleanup")
        c.execute("INSERT OR IGNORE INTO import_batches(source,revision,manifest) VALUES(?,?,?)",
                  (source, revision, json.dumps(manifest)))
    verify(manifest)
    return manifest


def stable_manifest(manifest):
    return {key: value for key, value in manifest.items() if key not in {"imported_at", "added"}}


def verify(manifest):
    """Durable proof before cleanup: complete bodies, hashes, chunks and FTS."""
    info = SOURCES[manifest["source"]]
    if (not manifest["documents"] or len(manifest["documents"]) != manifest["count"]
            or sum(doc["chunks"] for doc in manifest["documents"]) != manifest["chunks"]):
        raise ValueError("manifest counts differ")
    with kb.connection() as c:
        if c.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("SQLite integrity check failed")
        batch = c.execute("SELECT manifest FROM import_batches WHERE source=? AND revision=?",
                          (manifest["source"], manifest["revision"])).fetchone()
        if not batch or stable_manifest(json.loads(batch["manifest"])) != stable_manifest(manifest):
            raise ValueError("stored manifest verification failed")
        for item in manifest["documents"]:
            row = c.execute("SELECT * FROM reference_documents WHERE id=?", (item["document_id"],)).fetchone()
            url = f"https://github.com/{info['repo']}/blob/{manifest['revision']}/{quote(item['path'], safe='/')}"
            if (not row or hashlib.sha256(row["body"].encode()).hexdigest() != item["sha256"]
                    or (row["source"], row["revision"], row["path"], row["digest"], row["url"])
                    != (info["source"], manifest["revision"], item["path"], item["sha256"], url)):
                raise ValueError("stored body verification failed")
            chunks = c.execute("SELECT r.id,r.ordinal,r.body,f.body AS indexed,f.title,f.vuln_class,f.source FROM reference_chunks r "
                               "LEFT JOIN reference_fts f ON f.rowid=r.id WHERE document_id=? ORDER BY ordinal",
                               (row["id"],)).fetchall()
            if (len(chunks) != item["chunks"] or [chunk["ordinal"] for chunk in chunks] != list(range(len(chunks)))
                    or "".join(chunk["body"] for chunk in chunks) != row["body"]
                    or any((chunk["body"], row["title"], row["vuln_class"], row["source"])
                           != (chunk["indexed"], chunk["title"], chunk["vuln_class"], chunk["source"]) for chunk in chunks)):
                raise ValueError("full-text/index reconstruction mismatch")
        stored_docs = [{"path": item["path"], "body": c.execute("SELECT body FROM reference_documents WHERE id=?",
                       (item["document_id"],)).fetchone()[0]} for item in manifest["documents"]]
        validate_documents(manifest["source"], manifest["revision"], stored_docs)
        c.execute("INSERT INTO reference_fts(reference_fts) VALUES('integrity-check')")
        first = c.execute("SELECT r.id,r.body FROM reference_chunks r WHERE document_id=? ORDER BY ordinal LIMIT 1",
                          (manifest["documents"][0]["document_id"],)).fetchone()
        tokens = re.findall(r"[a-zA-Z]{4,}", first["body"])
        if not tokens or not c.execute("SELECT rowid FROM reference_fts WHERE reference_fts MATCH ? AND rowid=?",
                                      ('"' + tokens[0] + '"', first["id"])).fetchone():
            raise ValueError("search positive control failed")
    return True


def write_archive(manifest, documents):
    validate_documents(manifest["source"], manifest["revision"], documents)
    if [(doc["path"], hashlib.sha256(doc["body"].encode()).hexdigest()) for doc in documents] != [
            (doc["path"], doc["sha256"]) for doc in manifest["documents"]]:
        raise ValueError("archive input differs from verified manifest")
    folder = kb.DB.parent / "source-archives"
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    destination = folder / f"{manifest['source']}-{manifest['revision']}.jsonl.gz"
    encoded = [json.dumps({"manifest": manifest}, ensure_ascii=False) + "\n"]
    encoded += [json.dumps(doc, ensure_ascii=False) + "\n" for doc in documents]
    payload = "".join(encoded).encode()
    if destination.exists():
        with gzip.open(destination, "rb") as f:
            previous = [json.loads(line) for line in f]
        if (not previous or stable_manifest(previous[0].get("manifest", {})) != stable_manifest(manifest)
                or previous[1:] != documents):
            raise ValueError("existing source archive differs; refusing cleanup")
    else:
        # Exclusive output: a partial failed archive is never treated as proof.
        with kb.private_open(destination, binary=True) as raw:
            with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as zipped:
                zipped.write(payload)
    with gzip.open(destination, "rt", encoding="utf-8") as f:
        restored = [json.loads(line) for line in f]
    if (not restored or stable_manifest(restored[0].get("manifest", {})) != stable_manifest(manifest)
            or restored[1:] != documents):
        raise ValueError("archive readback failed")
    manifests = kb.DB.parent / "import-manifests"
    manifests.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = manifests / (destination.name.removesuffix(".jsonl.gz") + ".json")
    # This report is new local state; do not overwrite earlier reports.
    if not path.exists():
        with kb.private_open(path) as f:
            json.dump(manifest, f, indent=2)
    if stable_manifest(json.loads(path.read_text(encoding="utf-8"))) != stable_manifest(manifest):
        raise ValueError("manifest-file readback differs; refusing cleanup")
    return destination


def cleanup_stage(stage, root, marker):
    if stage.is_symlink() or stage.parent.resolve() != root.resolve() or not stage.name.startswith("import-"):
        raise ValueError("cleanup target is not this importer's staging directory")
    if (stage / ".owned-by-importer").read_text() != marker:
        raise ValueError("cleanup ownership check failed")
    shutil.rmtree(stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=SOURCES)
    parser.add_argument("--approve-download", action="store_true", help="only after the operator approved this source/command")
    cleanup = parser.add_mutually_exclusive_group()
    cleanup.add_argument("--approve-cleanup", action="store_true", help="remove this run's staging tree only after all verification")
    cleanup.add_argument("--keep-staging", action="store_true", help="explicitly retain staging; do not prompt for cleanup")
    parser.add_argument("--accept-source-terms", action="store_true", help="operator confirmed suitable source usage rights")
    args = parser.parse_args()
    info = SOURCES[args.source]
    print(info["why"] + "\n" + info["terms"])
    print("Stores unverified text/payload references and attribution locally, never executes examples or tests targets.")
    if not args.approve_download:
        args.approve_download = input(f"Download {info['repo']} into private import staging? [y/N] ").strip().lower() == "y"
    if not args.approve_download:
        print("NOT SELECTED: no download performed")
        return 0
    if not args.accept_source_terms:
        args.accept_source_terms = input("Have you reviewed the upstream terms and confirmed permission for your intended use (including commercial use where applicable)? [y/N] ").strip().lower() == "y"
    if not args.accept_source_terms:
        print("BLOCKED: source usage rights not confirmed; no download performed")
        return 1
    if not args.approve_cleanup and not args.keep_staging:
        args.approve_cleanup = input("Remove only this run's downloaded staging tree after verified DB + text archive ingestion? The indexed text/licenses stay. [y/N] ").strip().lower() == "y"
    kb.initialize()
    root = kb.DB.parent / "source-downloads"
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    stage = Path(tempfile.mkdtemp(prefix="import-", dir=root))
    marker = uuid.uuid4().hex
    (stage / ".owned-by-importer").write_text(marker)
    try:
        revision, documents = download(args.source, stage)
        manifest = ingest_documents(args.source, revision, documents, license_confirmed=args.accept_source_terms)
        archive = write_archive(manifest, documents)
        verify(manifest)
        if args.approve_cleanup:
            cleanup_stage(stage, root, marker)
        print(json.dumps({"status": "VERIFIED", "source": args.source, "revision": revision,
                           "documents": len(documents), "chunks": manifest["chunks"], "archive": str(archive),
                          "staging_removed": args.approve_cleanup, "trust": "unverified"}))
    except Exception as error:
        print(f"BLOCKED: {error}; staging retained at {stage}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
