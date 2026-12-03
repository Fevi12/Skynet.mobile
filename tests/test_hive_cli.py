import contextlib
import io
import tempfile
import unittest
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

    def test_missing_database_returns_actionable_status(self):
        output = io.StringIO()
        missing = Path(self.tmp.name) / "missing.sqlite3"
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(missing), "stats"])
        self.assertEqual(result, 2)
        self.assertIn("database not found", output.getvalue())


if __name__ == "__main__":
    unittest.main()
