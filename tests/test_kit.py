"""Offline synthetic checks. No installs, live profiles, production DB or traffic."""
import contextlib
import gzip
import importlib.util
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "intel"))
import kb
import import_sources


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


renderer = load("kit_renderer", "mcp/render_config.py")
privacy = load("kit_privacy", "scripts/privacy_check.py")


class Fixture(unittest.TestCase):
    def setUp(self):
        state = ROOT / ".test-state"
        state.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="synthetic-", dir=state)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.patches = [patch.object(kb, "DB", self.root / "intel.db"),
                        patch.object(kb, "DROP", self.root / "drop")]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)
        kb.initialize()


class StoreTests(Fixture):
    def test_fresh_search_and_stats(self):
        self.assertEqual(kb.kb_stats()["by_source"], {})
        self.assertEqual(kb.kb_search("nonexistent marker")["count"], 0)
        self.assertIn("UNVERIFIED_REFERENCE", kb.kb_search("the")["trust"])

    def test_learning_duplicate_and_unverified_reference_label(self):
        first = kb.kb_add_technique("Synthetic nonce binding", "Nonce must bind the synthetic owner identity.",
                                    "authentication", "hypothesis", provenance="synthetic fixture")
        self.assertTrue(first["recorded"])
        self.assertTrue(kb.kb_check_duplicate("Synthetic nonce binding")["already_covered"])
        self.assertFalse(kb.kb_add_technique("Synthetic nonce binding", "Nonce must bind the synthetic owner identity.")["recorded"])
        result = kb.kb_search("nonce", "AUTHENTICATION")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["results"][0]["trust"], "hypothesis")
        self.assertIn("UNVERIFIED_REFERENCE", result["trust"])

    def test_reject_bad_tiers_and_outcomes(self):
        self.assertIn("error", kb.kb_add_technique("test", "body", trust="proven"))
        self.assertIn("error", kb.record_test("fixture", "example.invalid", "auth", "shape", "clean"))
        self.assertIn("error", kb.record_test("", "example.invalid", "auth", "shape", "negative"))

    def test_test_history_traps_and_caps(self):
        for _ in range(302):
            kb.record_test("fixture", "example.invalid", "Auth", "synthetic denied control", "negative")
        listed = kb.prior_tests("fixture", "auth")
        self.assertTrue(listed["truncated"])
        self.assertEqual(len(listed["tests"]), 300)
        self.assertNotIn("tests", kb.prior_tests())
        self.assertEqual(kb.prior_tests()["count"], 302)
        kb.record_false_positive("fixture", "auth", "public object", "positive control proved public")
        self.assertEqual(kb.false_positives("PUBLIC", "fixture")["count"], 1)

    def test_path_traversal_in_title_never_becomes_filename(self):
        result = kb.kb_add_technique("../../outside", "Synthetic traversal-safe lesson")
        self.assertEqual(Path(result["written"]).parent, Path("drop"))
        self.assertTrue((kb.DROP / Path(result["written"]).name).is_file())
        self.assertFalse((self.root / "outside").exists())

    def test_history_requires_engagement_and_pages_without_overlap(self):
        kb.record_test("private-fixture", "private.invalid", "auth", "synthetic control", "negative")
        kb.record_false_positive("private-fixture", "auth", "private trap", "synthetic refutation")
        for result in (kb.prior_tests(), kb.prior_tests(vuln_class="auth"), kb.false_positives("private")):
            self.assertEqual(result["count"], 1)
            self.assertNotIn("private-fixture", json.dumps(result))
            self.assertNotIn("private.invalid", json.dumps(result))
            self.assertNotIn("private trap", json.dumps(result))
        for _ in range(302):
            kb.record_test("fixture", "example.invalid", "auth", "synthetic control", "blocked")
            kb.record_false_positive("fixture", "auth", "public marker", "synthetic refutation")
        for query, key in ((lambda cursor=0: kb.prior_tests("fixture", before_id=cursor), "tests"),
                           (lambda cursor=0: kb.false_positives(engagement="fixture", before_id=cursor), "false_positives")):
            first = query()
            second = query(first["next_before_id"])
            self.assertEqual(len(first[key]), 300)
            self.assertEqual(len(second[key]), 2)
            self.assertFalse({row["id"] for row in first[key]} & {row["id"] for row in second[key]})
            self.assertIsNone(second["next_before_id"])

    def test_document_readback_and_no_absolute_path_in_tool_results(self):
        kb.kb_add_technique("Synthetic readback", "Synthetic canary body " * 10)
        match = kb.kb_search("canary")["results"][0]
        page = kb.read_document(match["document_kind"], match["document_id"], limit=7)
        self.assertEqual(page["body"], "Synthet")
        self.assertEqual(page["next_offset"], 7)
        self.assertNotIn(str(self.root), json.dumps(kb.kb_stats()))
        with self.assertRaises(ValueError):
            kb.read_document("invalid", 1)

    @unittest.skipIf(os.name == "nt", "POSIX modes; Windows requires operator-managed ACLs")
    def test_new_state_is_private_under_permissive_umask(self):
        old = os.umask(0)
        self.addCleanup(os.umask, old)
        with patch.object(kb, "DB", self.root / "private-state" / "new.db"):
            kb.initialize()
            self.assertEqual(kb.DB.stat().st_mode & 0o777, 0o600)
            self.assertEqual(kb.DB.parent.stat().st_mode & 0o777, 0o700)
        result = kb.kb_add_technique("Synthetic private mode", "Synthetic privacy canary")
        self.assertEqual((kb.DROP / Path(result["written"]).name).stat().st_mode & 0o777, 0o600)
        self.assertEqual(kb.DROP.stat().st_mode & 0o777, 0o700)

    def test_import_text_is_idempotent_and_has_no_machine_path(self):
        path = self.root / "synthetic.md"
        path.write_text("# Fixture\nSynthetic token controls are not real tokens.")
        self.assertTrue(kb.import_text(path, "authentication", "synthetic fixture"))
        self.assertFalse(kb.import_text(path, "authentication", "synthetic fixture"))
        result = kb.kb_search("synthetic")["results"][0]
        self.assertEqual(result["doc_key"], "synthetic.md")
        self.assertNotIn(str(self.root), json.dumps(result))
        bad = self.root / "unsupported.bin"
        bad.write_bytes(b"not text")
        with self.assertRaises(ValueError):
            kb.import_text(bad, "general", "fixture")

    def test_refuse_incompatible_existing_db(self):
        other = self.root / "other.db"
        with sqlite3.connect(other) as c:
            c.execute("CREATE TABLE private_other_schema(id INTEGER)")
        with patch.object(kb, "DB", other), self.assertRaises(ValueError):
            kb.initialize()
        with sqlite3.connect(other) as c:
            self.assertIsNone(c.execute("SELECT name FROM sqlite_master WHERE name='techniques'").fetchone())


class SourceTests(Fixture):
    def docs(self):
        return [{"path": "LICENSE", "body": "Synthetic fixture license notice for offline tests only."},
                {"path": "README.md", "body": "# Synthetic fixture attribution\nOffline test authors only."},
                {"path": "OAuth/README.md", "body": "# Synthetic noncebinding\n" + "A synthetic canary validates owner-bound noncebinding.\n" * 100}]

    def test_full_body_index_license_archive_and_reimport(self):
        docs = self.docs()
        manifest = import_sources.ingest_documents("patt", "a" * 40, docs, license_confirmed=True)
        self.assertEqual(manifest["added"], 3)
        self.assertTrue(import_sources.verify(manifest))
        self.assertEqual(manifest["chunks"], kb.kb_stats()["by_source"]["PATT"])
        self.assertGreater(kb.kb_stats()["by_source"]["PATT"], 2)
        match = kb.kb_search("noncebinding", "oauth")["results"][0]
        self.assertEqual(match["trust"], "unverified")
        parts, offset = [], 0
        while True:
            page = kb.read_document(match["document_kind"], match["document_id"], offset, 137)
            parts.append(page["body"])
            if page["next_offset"] is None:
                break
            offset = page["next_offset"]
        self.assertEqual("".join(parts), docs[-1]["body"])
        self.assertTrue(kb.kb_check_duplicate("Synthetic noncebinding")["already_covered"])
        archive = import_sources.write_archive(manifest, docs)
        self.assertTrue(archive.is_file())
        if os.name != "nt":
            self.assertEqual(archive.stat().st_mode & 0o777, 0o600)
            manifest_path = kb.DB.parent / "import-manifests" / (archive.name.removesuffix(".jsonl.gz") + ".json")
            self.assertEqual(manifest_path.stat().st_mode & 0o777, 0o600)
        with gzip.open(archive, "rt") as f:
            restored = [json.loads(line) for line in f]
        self.assertEqual(restored[1:], docs)
        second = import_sources.ingest_documents("patt", "a" * 40, docs, license_confirmed=True)
        self.assertEqual(second["added"], 0)
        import_sources.write_archive(second, docs)

    def test_missing_license_and_bad_rights_fail(self):
        with self.assertRaises(ValueError):
            import_sources.ingest_documents("patt", "a" * 40, self.docs()[1:], license_confirmed=True)
        with self.assertRaises(ValueError):
            import_sources.ingest_documents("patt", "a" * 40, self.docs(), license_confirmed=False)
        self.assertEqual(kb.kb_stats()["by_source"], {})

    def test_same_revision_changed_body_refuses_and_new_revision_adds(self):
        import_sources.ingest_documents("patt", "a" * 40, self.docs(), license_confirmed=True)
        changed = self.docs()
        changed[1]["body"] += "Changed synthetic text."
        with self.assertRaises(ValueError):
            import_sources.ingest_documents("patt", "a" * 40, changed, license_confirmed=True)
        self.assertEqual(import_sources.ingest_documents("patt", "b" * 40, changed, license_confirmed=True)["added"], 3)

    def test_corruption_blocks_verification(self):
        manifest = import_sources.ingest_documents("patt", "a" * 40, self.docs(), license_confirmed=True)
        with kb.connection() as c:
            c.execute("UPDATE reference_chunks SET body='corruption' WHERE id=1")
        with self.assertRaises(ValueError):
            import_sources.verify(manifest)

    def test_selection_rejects_traversal_media_and_out_of_lane(self):
        for name in ("../escape.md", "C:/escape.md", "..\\escape.md", "/escape.md", "image.png", ".git/config"):
            self.assertFalse(import_sources.selected("patt", name))
        self.assertTrue(import_sources.selected("hacktricks", "src/pentesting-web/README.md"))
        self.assertTrue(import_sources.selected("hacktricks", "src/LICENSE.md"))
        self.assertFalse(import_sources.selected("hacktricks", "src/mobile-pentesting/README.md"))
        self.assertFalse(import_sources.selected("hacktricks", "src/binary-exploitation/README.md"))

    def test_empty_notices_duplicate_paths_and_invalid_revision_block(self):
        for docs, revision in ((self.docs()[:2], "a" * 40),
                               (self.docs() + [self.docs()[0]], "a" * 40),
                               (self.docs(), "../bad"),
                               ([dict(doc, body="") if doc["path"] == "LICENSE" else doc for doc in self.docs()], "a" * 40)):
            with self.assertRaises(ValueError):
                import_sources.ingest_documents("patt", revision, docs, license_confirmed=True)
        self.assertEqual(kb.kb_stats()["by_source"], {})

    def test_hacktricks_needs_license_readme_faq_and_topic(self):
        docs = [{"path": name, "body": "# Synthetic notice\nOffline attribution and license fixture."}
                for name in sorted(import_sources.SOURCES["hacktricks"]["required"])]
        docs.append({"path": "src/pentesting-web/xss.md", "body": "# Synthetic XSS\nOffline controlled canary reference."})
        with self.assertRaises(ValueError):
            import_sources.ingest_documents("hacktricks", "c" * 40, docs[1:], license_confirmed=True)
        self.assertTrue(import_sources.verify(import_sources.ingest_documents("hacktricks", "c" * 40, docs, license_confirmed=True)))

    def test_archive_and_manifest_metadata_tampering_blocks_cleanup(self):
        docs = self.docs()
        manifest = import_sources.ingest_documents("patt", "a" * 40, docs, license_confirmed=True)
        archive = import_sources.write_archive(manifest, docs)
        with gzip.open(archive, "rt") as stream:
            rows = [json.loads(line) for line in stream]
        rows[0]["manifest"]["revision"] = "b" * 40
        with gzip.open(archive, "wt") as stream:
            stream.write("".join(json.dumps(row) + "\n" for row in rows))
        with self.assertRaises(ValueError):
            import_sources.write_archive(manifest, docs)
        rows[0]["manifest"] = manifest
        with gzip.open(archive, "wt") as stream:
            stream.write("".join(json.dumps(row) + "\n" for row in rows))
        path = next((self.root / "import-manifests").glob("*.json"))
        path.write_text("{}")
        with self.assertRaises(ValueError):
            import_sources.write_archive(manifest, docs)

    def test_index_metadata_and_batch_tampering_blocks_verification(self):
        manifest = import_sources.ingest_documents("patt", "a" * 40, self.docs(), license_confirmed=True)
        with kb.connection() as c:
            c.execute("UPDATE reference_fts SET source='wrong' WHERE rowid=1")
        with self.assertRaises(ValueError):
            import_sources.verify(manifest)
        with kb.connection() as c:
            c.execute("UPDATE reference_fts SET source='PATT' WHERE rowid=1")
            c.execute("UPDATE import_batches SET manifest='{}'")
        with self.assertRaises(ValueError):
            import_sources.verify(manifest)

    def test_owned_cleanup_only(self):
        stage = self.root / "import-synthetic"
        stage.mkdir()
        (stage / ".owned-by-importer").write_text("fixture")
        with self.assertRaises(ValueError):
            import_sources.cleanup_stage(stage, self.root, "wrong")
        self.assertTrue(stage.exists())
        import_sources.cleanup_stage(stage, self.root, "fixture")
        self.assertFalse(stage.exists())
        other = self.root / "not-owned"
        other.mkdir()
        with self.assertRaises(ValueError):
            import_sources.cleanup_stage(other, self.root, "fixture")
        self.assertTrue(other.exists())

    def test_source_main_default_no_does_not_download(self):
        with patch.object(sys, "argv", ["import_sources.py", "patt"]), patch("builtins.input", return_value="n"), \
                patch.object(import_sources, "download") as download, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(import_sources.main(), 0)
        download.assert_not_called()

    def test_failed_verification_keeps_staging(self):
        with patch.object(sys, "argv", ["import_sources.py", "patt", "--approve-download", "--accept-source-terms", "--approve-cleanup"]), \
                patch.object(import_sources, "download", return_value=("a" * 40, self.docs())), \
                patch.object(import_sources, "verify", side_effect=ValueError("synthetic failure")), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(import_sources.main(), 1)
        self.assertEqual(len(list((self.root / "source-downloads").glob("import-*"))), 1)

    def test_explicit_keep_staging_does_not_prompt_or_cleanup(self):
        with patch.object(sys, "argv", ["import_sources.py", "patt", "--approve-download", "--accept-source-terms", "--keep-staging"]), \
                patch("builtins.input", side_effect=AssertionError("unexpected prompt")), \
                patch.object(import_sources, "download", return_value=("a" * 40, self.docs())), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(import_sources.main(), 0)
        self.assertEqual(len(list((self.root / "source-downloads").glob("import-*"))), 1)

    def test_success_removes_staging_only_after_archive(self):
        with patch.object(sys, "argv", ["import_sources.py", "patt", "--approve-download", "--accept-source-terms", "--approve-cleanup"]), \
                patch.object(import_sources, "download", return_value=("a" * 40, self.docs())), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(import_sources.main(), 0)
        self.assertEqual(list((self.root / "source-downloads").glob("import-*")), [])
        self.assertEqual(len(list((self.root / "source-archives").glob("*.gz"))), 1)
        self.assertGreater(kb.kb_search("noncebinding")["count"], 0)

    def test_archive_stream_skips_unsafe_members_without_extracting(self):
        raw = io.BytesIO()
        with tarfile.open(fileobj=raw, mode="w:gz") as archive:
            for name, body in (("repo/LICENSE", b"Synthetic license text."),
                               ("repo/OAuth/README.md", b"# Synthetic OAuth controls"),
                               ("repo/../escape.md", b"escape"), ("/escape.md", b"escape"),
                               ("repo/image.png", b"not decoded")):
                info = tarfile.TarInfo(name)
                info.size = len(body)
                archive.addfile(info, io.BytesIO(body))
        raw.seek(0)
        stage = self.root / "download"
        stage.mkdir()
        with patch.object(import_sources, "get_json", return_value={"sha": "a" * 40}), \
                patch.object(import_sources, "urlopen", return_value=raw):
            revision, docs = import_sources.download("patt", stage)
        self.assertEqual(revision, "a" * 40)
        self.assertEqual({item["path"] for item in docs}, {"LICENSE", "OAuth/README.md"})
        self.assertFalse((stage / "escape.md").exists())
        self.assertFalse((stage / "text/image.png").exists())

    def test_archive_duplicate_member_blocks_instead_of_overwriting(self):
        raw = io.BytesIO()
        with tarfile.open(fileobj=raw, mode="w:gz") as archive:
            for body in (b"Synthetic first notice", b"Different synthetic notice"):
                info = tarfile.TarInfo("repo/LICENSE")
                info.size = len(body)
                archive.addfile(info, io.BytesIO(body))
        raw.seek(0)
        stage = self.root / "download"
        stage.mkdir()
        with patch.object(import_sources, "get_json", return_value={"sha": "a" * 40}), \
                patch.object(import_sources, "urlopen", return_value=raw), self.assertRaises(ValueError):
            import_sources.download("patt", stage)
        self.assertEqual((stage / "text/LICENSE").read_bytes(), b"Synthetic first notice")


class ConfigTests(unittest.TestCase):
    def test_render_posix_home_with_spaces(self):
        home = "/" + "/".join(("synthetic", "operator home"))
        result = renderer.render(home)
        self.assertEqual(set(result["mcp"]["servers"]), {"browsermcp", "filesystem", "intel", "memory", "playwright"})
        self.assertNotIn("<ABS_HOME>", json.dumps(result))
        self.assertEqual(result["mcp"]["servers"]["filesystem"]["command"][-1], home + "/opencode")
        self.assertNotIn("environment", result["mcp"]["servers"]["playwright"])

    def test_render_windows_venv_and_reject_relative(self):
        config = renderer.render("C:/" + "/".join(("Synthetic", "Operator")))
        self.assertTrue(config["mcp"]["servers"]["intel"]["command"][0].endswith(".venv/Scripts/python.exe"))
        with self.assertRaises(ValueError):
            renderer.render("relative/path")

    def test_windows_suffix_does_not_depend_on_host_path_class(self):
        # Native Windows also regards this path as absolute; that must not
        # make the renderer select a POSIX venv interpreter.
        with patch.object(renderer.Path, "is_absolute", return_value=True):
            config = renderer.render("C:/Synthetic/Operator")
        self.assertTrue(config["mcp"]["servers"]["intel"]["command"][0].endswith(".venv/Scripts/python.exe"))

    def test_shipped_skill_and_setup_inputs_exist(self):
        skill = (ROOT / "skills/finding-handler/SKILL.md").read_text()
        for required in ("Revalidate twice", "Check live policy", "80", "Never send, submit or publish", "findings/evidence/", "first-person"):
            self.assertIn(required, skill)
        for filename in ("WORKFLOW.md", "PRIVACY.md", "SOURCES.md", "mcp/BOOTSTRAP-REPORT.template.md"):
            self.assertTrue((ROOT / filename).is_file())
        templates = (ROOT / "templates.md").read_text()
        self.assertIn("skills/finding-handler/SKILL.md", templates)
        self.assertNotIn("Annex (internal)", templates)


class PrivacyTests(Fixture):
    def test_tree_mode_works_without_git_and_bounds_excluded_directories(self):
        (self.root / "plain.md").write_text("Synthetic portable text")
        result = privacy.scan(self.root, "tree")
        self.assertIn(("intel.db", 0, "runtime state/media/key file"), result)
        self.assertNotIn("Git inventory failed", json.dumps(result))
        (self.root / "node_modules").mkdir()
        (self.root / "node_modules" / "ignored.txt").write_text("synthetic")
        self.assertIn(("node_modules", 0, "excluded directory/symlink requires separate review"),
                      privacy.scan(self.root, "tree"))
        with patch.object(privacy, "MAX_FILES", 1):
            self.assertIn((".", 0, "file inventory limit reached; scan incomplete"),
                          privacy.scan(self.root, "tree"))

    def test_tree_inventory_bounds_directory_only_trees(self):
        directory = self.root / "directory-only"
        (directory / "one" / "two" / "three").mkdir(parents=True)
        with patch.object(privacy, "MAX_ENTRIES", 2):
            result = privacy.scan(directory, "tree")
        self.assertIn((".", 0, "entry inventory limit reached; scan incomplete"), result)

    def test_local_metadata_finds_ignored_files_and_never_reads_values(self):
        (self.root / ".DS_Store").write_bytes(b"synthetic fixture only")
        (self.root / "._synthetic").write_bytes(b"synthetic fixture only")
        with patch.object(privacy.sys, "platform", "linux"):
            result = privacy.scan_local_metadata(self.root)
        self.assertIn((".DS_Store", 0, "Finder/AppleDouble metadata file (including ignored)"), result)
        self.assertIn(("._synthetic", 0, "Finder/AppleDouble metadata file (including ignored)"), result)
        with patch.object(privacy.sys, "platform", "darwin"), patch.object(privacy.shutil, "which", return_value="xattr"), \
                patch.object(privacy.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "com.apple.macl\n", "")) as command:
            result = privacy.scan_local_metadata(self.root)
        self.assertIn((".", 0, "Apple extended metadata present"), result)
        for call in command.call_args_list:
            self.assertEqual(call.args[0][1], "-s")
            self.assertEqual(len(call.args[0]), 3)

    def test_local_metadata_reports_unavailable_and_failed_checks(self):
        with patch.object(privacy.sys, "platform", "darwin"), patch.object(privacy.shutil, "which", return_value=None):
            self.assertIn((".", 0, "Apple metadata check unavailable: xattr missing"),
                          privacy.scan_local_metadata(self.root))
        with patch.object(privacy.sys, "platform", "darwin"), patch.object(privacy.shutil, "which", return_value="xattr"), \
                patch.object(privacy.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "synthetic failure")):
            self.assertIn((".", 0, "extended-attribute listing failed"),
                          privacy.scan_local_metadata(self.root))

        def failed_walk(root, **kwargs):
            kwargs["onerror"](PermissionError(13, "synthetic denied", str(root / "unreadable")))
            return iter(())

        with patch.object(privacy.sys, "platform", "linux"), patch.object(privacy.os, "walk", side_effect=failed_walk):
            self.assertIn(("unreadable", 0, "directory inventory failed"),
                          privacy.scan_local_metadata(self.root))

    def test_flags_values_without_printing_them(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        value = "/" + "/".join(("Users", "synthetic-user", "private", "file"))
        (self.root / "leak.md").write_text(value)
        result = privacy.scan(self.root)
        self.assertIn(("leak.md", 1, "concrete home path"), result)
        self.assertNotIn(value, json.dumps(result))


if __name__ == "__main__":
    unittest.main()
