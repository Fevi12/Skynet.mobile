import tempfile
import unittest
from pathlib import Path

from skynet_core.hive import HiveKnowledgeBase


class HiveKnowledgeBaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.db_path = Path(self.temp_dir.name) / "hive.db"
        self.hive = HiveKnowledgeBase(self.db_path)
        self.addCleanup(self.hive.close)

    def test_add_and_search_returns_exact_source_line(self):
        self.hive.add_document(
            "manual-01", "Field Manual", 
            "General introduction.\n\nVerify each source before assessment.",
            source_type="pdf",
            observed_at="2026-12-01",
            metadata={"page": 4},
        )
        hits = self.hive.search("verify source")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["source_id"], "manual-01")
        self.assertEqual(hits[0]["line"], 3)
        self.assertEqual(hits[0]["evidence_class"], "SOURCE_TEXT")
        self.assertEqual(hits[0]["metadata"]["page"], 4)

    def test_index_survives_reopen(self):
        self.hive.add_document("note-1", "Note", "Keep facts separate.")
        self.hive.close()
        with HiveKnowledgeBase(self.db_path) as reopened:
            self.assertEqual(reopened.get_source("note-1")["title"], "Note")

    def test_reingest_updates_existing_source(self):
        self.hive.add_document("same", "Old", "old content")
        self.hive.add_document("same", "New", "new content")
        self.assertEqual(len(self.hive.list_sources()), 1)
        self.assertEqual(self.hive.get_source("same")["title"], "New")

    def test_rejects_empty_required_fields(self):
        with self.assertRaises(ValueError):
            self.hive.add_document("", "Title", "Body")

    def test_empty_query_returns_no_hits(self):
        self.hive.add_document("one", "Title", "Any content")
        self.assertEqual(self.hive.search("   "), [])

    def test_limit_is_bounded(self):
        with self.assertRaises(ValueError):
            self.hive.search("content", limit=1000)


if __name__ == "__main__":
    unittest.main()
