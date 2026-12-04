import tempfile
import unittest
from pathlib import Path

from skynet_core.hive import HiveKnowledgeBase


class HiveKnowledgeBaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "hive.sqlite3"
        self.hive = HiveKnowledgeBase(self.db)
        self.addCleanup(self.hive.close)

    def test_add_and_search_preserves_line_provenance(self):
        self.hive.add_document(
            source_id="doc-1",
            title="Research.pdf",
            content="[PAGE 1]\nSKYNET evidence handling\n[PAGE 2]\nLocal privacy controls",
            source_type="pdf",
            metadata={"page_count": 2},
        )
        hits = self.hive.search("evidence handling")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["source_id"], "doc-1")
        self.assertEqual(hits[0]["line"], 2)
        self.assertEqual(hits[0]["evidence_class"], "SOURCE_TEXT")
        self.assertEqual(hits[0]["metadata"]["page_count"], 2)

    def test_search_is_case_insensitive_and_limited(self):
        for index in range(3):
            self.hive.add_document(
                source_id=f"doc-{index}",
                title=f"Doc {index}",
                content="SKYNET local knowledge",
            )
        self.assertEqual(len(self.hive.search("skynet", limit=2)), 2)
        self.assertEqual(self.hive.search("   "), [])

    def test_rejects_invalid_search_limit(self):
        for value in (0, True):
            with self.assertRaises(ValueError):
                self.hive.search("test", limit=value)

    def test_rejects_empty_document_fields(self):
        with self.assertRaises(ValueError):
            self.hive.add_document("id", "title", "  ")

    def test_duplicate_source_does_not_silently_overwrite_evidence(self):
        self.hive.add_document("same", "First", "old text")
        with self.assertRaises(FileExistsError):
            self.hive.add_document("same", "Updated", "new text")
        self.assertEqual(self.hive.search("old")[0]["title"], "First")
        self.assertEqual(self.hive.search("new"), [])

    def test_explicit_reindex_can_replace_existing_source(self):
        self.hive.add_document("same", "First", "old text")
        self.hive.add_document("same", "Updated", "new text", replace_existing=True)
        self.assertEqual(len(self.hive.list_sources()), 1)
        self.assertEqual(self.hive.search("old"), [])
        self.assertEqual(self.hive.search("new")[0]["title"], "Updated")


if __name__ == "__main__":
    unittest.main()
