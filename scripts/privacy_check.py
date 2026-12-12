#!/usr/bin/env python3
"""Best-effort offline checkout scan; report locations/categories, not values."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

PATTERNS = {
    "concrete home path": re.compile(r"/(?:Users|home)/[A-Za-z0-9_.-]+/|[A-Za-z]:[\\/]Users[\\/][A-Za-z0-9_.-]+[\\/]"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "credential-like literal": re.compile(r"(?i)(?:api[_-]?key|password|client[_-]?secret)\s*[:=]\s*['\"][A-Za-z0-9_+/=-]{16,}['\"]"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{25,}\b"),
}
STATE_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".jsonl", ".pem", ".key", ".png", ".jpg", ".pdf"}
SKIP_DIRECTORIES = {".git", "node_modules", ".venv", "__pycache__", ".test-state"}
MAX_FILES = 10000
MAX_ENTRIES = 20000
MAX_FILE_BYTES = 2 * 1024 * 1024


def scan(root, mode="git"):
    findings = []
    if mode == "git":
        result = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                                cwd=root, capture_output=True)
        if result.returncode:
            return [(".", 0, "Git inventory failed; use --mode tree --root for a non-Git copy")]
        names = sorted(set(result.stdout.decode().split("\0")) - {""})
    elif mode == "tree":
        names = []
        pending, visited, stopped = [root], 0, False
        while pending and not stopped:
            parent = pending.pop()
            try:
                with os.scandir(parent) as entries:
                    for entry in entries:
                        visited += 1
                        if visited > MAX_ENTRIES:
                            findings.append((".", 0, "entry inventory limit reached; scan incomplete"))
                            stopped = True
                            break
                        path = Path(entry.path)
                        if entry.is_symlink() or entry.name in SKIP_DIRECTORIES:
                            findings.append((path.relative_to(root).as_posix(), 0, "excluded directory/symlink requires separate review"))
                        elif entry.is_dir(follow_symlinks=False):
                            pending.append(path)
                        elif len(names) >= MAX_FILES:
                            findings.append((".", 0, "file inventory limit reached; scan incomplete"))
                            stopped = True
                            break
                        else:
                            names.append(path.relative_to(root).as_posix())
            except OSError:
                findings.append((parent.relative_to(root).as_posix(), 0, "directory inventory failed"))
    else:
        raise ValueError("unknown inventory mode")
    if len(names) > MAX_FILES and mode == "git":
        findings.append((".", 0, "file inventory limit reached; scan incomplete"))
    for name in names[:MAX_FILES]:
        path = root / name
        if not path.is_file() or path.is_symlink():
            if path.is_symlink():
                findings.append((name, 0, "symlink requires review"))
            continue
        if path.suffix.lower() in STATE_SUFFIXES or name.endswith((".db-wal", ".db-shm")):
            findings.append((name, 0, "runtime state/media/key file"))
            continue
        if path.name in {".env", "opencode.generated.json", "credentials.md"}:
            findings.append((name, 0, "private/generated file"))
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                findings.append((name, 0, "large file requires separate review"))
                continue
            text = path.read_text(encoding="utf-8")
        except UnicodeError:
            findings.append((name, 0, "non-text file requires manual review"))
            continue
        except OSError:
            findings.append((name, 0, "file read failed"))
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for category, pattern in PATTERNS.items():
                if pattern.search(line):
                    findings.append((name, number, category))
    return findings


def scan_local_metadata(root):
    """Inventory ignored metadata too; never read attribute values/media."""
    findings = []
    paths = [root]

    def unreadable(error):
        name = Path(error.filename).relative_to(root).as_posix() if error.filename else "."
        findings.append((name, 0, "directory inventory failed"))

    for parent, directories, files in os.walk(root, followlinks=False, onerror=unreadable):
        paths.extend(Path(parent) / name for name in directories + files)
    xattr = shutil.which("xattr") if sys.platform == "darwin" else None
    if sys.platform == "darwin" and not xattr:
        findings.append((".", 0, "Apple metadata check unavailable: xattr missing"))
    for path in paths:
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            findings.append((name, 0, "symlink requires review"))
            continue
        if path.name in {".DS_Store", "__MACOSX"} or path.name.startswith("._"):
            findings.append((name, 0, "Finder/AppleDouble metadata file (including ignored)"))
        if xattr:
            result = subprocess.run([xattr, "-s", str(path)], capture_output=True, text=True)
            if result.returncode:
                findings.append((name, 0, "extended-attribute listing failed"))
            elif any(attr.startswith("com.apple.") for attr in result.stdout.splitlines()):
                findings.append((name, 0, "Apple extended metadata present"))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="explicit bounded review root; required for tree mode")
    parser.add_argument("--mode", choices=("git", "tree"), default="git", help="Git candidate files, or bounded non-Git filesystem copy")
    parser.add_argument("--local-metadata", action="store_true", help="also inventory ignored Finder files and Apple attribute names, including Git internals")
    args = parser.parse_args()
    if args.mode == "tree" and args.root is None:
        parser.error("--mode tree requires an explicit --root")
    args.root = (args.root or Path(__file__).resolve().parent.parent).resolve()
    if not args.root.is_dir():
        parser.error("review root must be an existing directory")
    findings = scan(args.root, args.mode)
    if args.local_metadata:
        findings += scan_local_metadata(args.root)
    for name, line, category in findings:
        print(f"{name}:{line}: {category}")
    print(f"Privacy check: {len(findings)} candidate(s); manual review still required.")
    return bool(findings)


if __name__ == "__main__":
    raise SystemExit(main())
