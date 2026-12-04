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

    def test_rejects_oversized_or_non_text_search_queries(self):
        with self.assertRaisesRegex(ValueError, "query must be text"):
            self.hive.search(None)
        with self.assertRaisesRegex(ValueError, "4096 characters"):
            self.hive.search("x" * 4097)
        terms = " ".join(f"term{index}" for index in range(65))
        with self.assertRaisesRegex(ValueError, "64 unique"):
            self.hive.search(terms)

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

    def test_normalizes_observation_timestamp_to_utc(self):
        result = self.hive.add_document(
            "dated", "Dated source", "text",
            observed_at="2026-12-04T11:00:00+01:00",
        )
        self.assertEqual(
            self.hive.get_source(result["source_id"])["observed_at"],
            "2026-12-04T10:00:00Z",
        )

    def test_rejects_non_rfc3339_timestamp_forms(self):
        for value in ("2026-12-04 10:00:00+00:00", "20261204T100000Z",
                      "2026-12-04T10:00:00.1234567Z"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "RFC 3339"):
                self.hive.add_document("dated", "Dated source", "text", observed_at=value)

    def test_verify_rejects_non_finite_json_metadata(self):
        import sqlite3
        self.hive.add_document("nan-row", "NaN row", "text")
        with sqlite3.connect(self.db) as connection:
            connection.execute(
                "UPDATE hive_sources SET metadata_json = ? WHERE source_id = ?",
                ('{"score":NaN}', "nan-row"),
            )
        result = self.hive.verify()
        self.assertEqual(result["status"], "failed")
        self.assertIn("record_invariant", result["issues"])

    def test_rejects_timezone_naive_timestamp(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            self.hive.add_document("dated", "Dated source", "text",
                                   observed_at="2026-12-04T10:00:00")

    def test_rejects_oversized_content_and_metadata(self):
        with self.assertRaisesRegex(ValueError, "10 MiB"):
            self.hive.add_document("large", "Large", "x" * (10 * 1024 * 1024 + 1))
        with self.assertRaisesRegex(ValueError, "64 KiB"):
            self.hive.add_document("large-meta", "Metadata", "text",
                                   metadata={"blob": "x" * (64 * 1024)})

    def test_rejects_non_finite_metadata(self):
        with self.assertRaisesRegex(ValueError, "finite JSON"):
            self.hive.add_document("nan", "NaN", "text", metadata={"score": float("nan")})

    def test_rejects_overlong_identifiers_and_titles(self):
        with self.assertRaisesRegex(ValueError, "source_id"):
            self.hive.add_document("x" * 129, "Title", "text")
        with self.assertRaisesRegex(ValueError, "title"):
            self.hive.add_document("id", "x" * 201, "text")


if __name__ == "__main__":
    unittest.main()
