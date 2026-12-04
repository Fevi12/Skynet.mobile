import contextlib
import io
import os
import stat
import tempfile
import unittest
import uuid
from pathlib import Path

from skynet_core.hive import HiveKnowledgeBase
from skynet_core.hive_cli import run


class HiveCliTests(unittest.TestCase):
    """Verify local CLI output keeps source provenance and omits private paths."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "hive.sqlite3"
        with HiveKnowledgeBase(self.db) as hive:
            hive.add_document(
                source_id="source-1",
                title="Local guide.pdf",
                content="[PAGE 1]\nPrivacy and provenance matter.",
                source_type="pdf",
            )

    def test_search_prints_source_and_line_provenance(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(self.db), "search", "privacy"])
        self.assertEqual(result, 0)
        self.assertIn("Local guide.pdf", output.getvalue())
        self.assertIn("line 2", output.getvalue())
        self.assertIn("SOURCE_TEXT", output.getvalue())

    def test_stats_reports_source_counts_without_paths(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(self.db), "stats"])
        self.assertEqual(result, 0)
        self.assertIn('"source_count": 1', output.getvalue())
        self.assertIn('"pdf": 1', output.getvalue())
        self.assertNotIn(str(self.tmp.name), output.getvalue())

    def test_verify_reports_healthy_database_without_private_paths(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(self.db), "verify"])
        self.assertEqual(result, 0)
        self.assertIn('"status": "ok"', output.getvalue())
        self.assertIn('"source_count_checked": 1', output.getvalue())
        self.assertNotIn(str(self.tmp.name), output.getvalue())

    def test_verify_detects_invalid_metadata_json(self):
        import sqlite3
        with sqlite3.connect(self.db) as connection:
            connection.execute(
                "UPDATE hive_sources SET metadata_json = ? WHERE source_id = ?",
                ("not-json", "source-1"),
            )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(self.db), "verify"])
        self.assertEqual(result, 1)
        self.assertIn('"status": "failed"', output.getvalue())
        self.assertIn("record_invariant", output.getvalue())

    def test_export_creates_owner_only_file_and_does_not_overwrite(self):
        destination = Path(self.tmp.name) / "selected-export.json"
        device_id = str(uuid.uuid4())
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run([
                "--db", str(self.db), "export",
                "--source-id", "source-1",
                "--device-id", device_id,
                "--out", str(destination),
                "--confirm-export",
            ])
        self.assertEqual(result, 0)
        self.assertTrue(destination.is_file())
        self.assertEqual(stat.S_IMODE(destination.stat().st_mode), 0o600)
        original = destination.read_bytes()
        with self.assertRaises(FileExistsError):
            run([
                "--db", str(self.db), "export",
                "--source-id", "source-1",
                "--device-id", device_id,
                "--out", str(destination),
                "--confirm-export",
            ])
        self.assertEqual(destination.read_bytes(), original)

    def test_inspect_envelope_validates_and_previews_without_importing_content(self):
        from skynet_core.knowledge_export import create_hive_export
        envelope = create_hive_export(
            HiveKnowledgeBase(self.db), ["source-1"], str(uuid.uuid4()), consent_confirmed=True
        )
        path = Path(self.tmp.name) / "envelope.json"
        import json
        path.write_text(json.dumps(envelope), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(Path(self.tmp.name) / "not-created.db"),
                          "inspect-envelope", str(path)])
        self.assertEqual(result, 0)
        self.assertIn('"record_count": 1', output.getvalue())
        self.assertIn('"content_included": true', output.getvalue())
        self.assertNotIn("Privacy and provenance matter", output.getvalue())
        with HiveKnowledgeBase(self.db) as hive:
            self.assertEqual(len(hive.list_sources()), 1)

    def test_inspect_rejects_malformed_envelope_without_traceback(self):
        path = Path(self.tmp.name) / "malformed.json"
        path.write_text("{not-json", encoding="utf-8")
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                run(["--db", str(Path(self.tmp.name) / "missing.db"),
                     "inspect-envelope", str(path)])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("failed validation", stderr.getvalue())
        self.assertNotIn(str(self.tmp.name), stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_missing_database_returns_actionable_status(self):
        output = io.StringIO()
        missing = Path(self.tmp.name) / "missing.sqlite3"
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(missing), "stats"])
        self.assertEqual(result, 2)
        self.assertIn("database not found", output.getvalue())


if __name__ == "__main__":
    unittest.main()
