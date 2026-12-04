import copy
import json
import tempfile
import unittest
import uuid
from pathlib import Path

from skynet_core.hive import HiveKnowledgeBase
from skynet_core.knowledge_export import (
    create_hive_export, import_hive_export, validate_envelope,
)


class KnowledgeExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = HiveKnowledgeBase(Path(self.tmp.name) / "source.db")
        self.destination = HiveKnowledgeBase(Path(self.tmp.name) / "destination.db")
        self.addCleanup(self.source.close)
        self.addCleanup(self.destination.close)
        self.device_id = str(uuid.uuid4())
        self.source.add_document("source-a", "Research notes", "Evidence line one\nEvidence line two",
                                 source_type="markdown", observed_at="2026-12-04T10:00:00+00:00")

    def envelope(self):
        return create_hive_export(self.source, ["source-a"], self.device_id, consent_confirmed=True)

    def test_requires_explicit_export_and_import_confirmation(self):
        with self.assertRaisesRegex(ValueError, "confirmation"):
            create_hive_export(self.source, ["source-a"], self.device_id)
        with self.assertRaisesRegex(ValueError, "confirmation"):
            import_hive_export(self.destination, self.envelope())

    def test_round_trip_preserves_content_and_provenance_as_copy(self):
        envelope = self.envelope()
        result = import_hive_export(self.destination, envelope, consent_confirmed=True)
        self.assertEqual(result["status"], "imported")
        self.assertEqual(result["imported"], 1)
        self.assertEqual(len(self.source.list_sources()), 1)
        self.assertEqual(len(self.destination.list_sources()), 1)
        imported = self.destination.get_source(result["source_ids"][0])
        self.assertEqual(imported["content"], "Evidence line one\nEvidence line two")
        self.assertTrue(imported["metadata"]["imported"])
        self.assertEqual(imported["metadata"]["export_id"], envelope["export_id"])

    def test_repeated_import_is_idempotent(self):
        envelope = self.envelope()
        first = import_hive_export(self.destination, envelope, consent_confirmed=True)
        second = import_hive_export(self.destination, envelope, consent_confirmed=True)
        self.assertEqual(first["imported"], 1)
        self.assertEqual(second["status"], "already_imported")
        self.assertEqual(len(self.destination.list_sources()), 1)

    def test_tampered_content_is_rejected_without_writes(self):
        envelope = copy.deepcopy(self.envelope())
        envelope["records"][0]["content"] = "tampered"
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            import_hive_export(self.destination, envelope, consent_confirmed=True)
        self.assertEqual(len(self.destination.list_sources()), 0)

    def test_unknown_fields_and_missing_consent_are_rejected(self):
        envelope = copy.deepcopy(self.envelope())
        envelope["unexpected"] = "private"
        with self.assertRaisesRegex(ValueError, "fields"):
            validate_envelope(envelope)
        envelope = self.envelope()
        envelope["consent"]["user_selected"] = False
        with self.assertRaisesRegex(ValueError, "consent"):
            validate_envelope(envelope)

    def test_duplicate_ids_and_oversized_content_are_rejected(self):
        envelope = self.envelope()
        envelope["records"].append(copy.deepcopy(envelope["records"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate record_id"):
            validate_envelope(envelope)
        envelope = self.envelope()
        envelope["records"][0]["content"] = "x" * (16 * 1024 + 1)
        with self.assertRaisesRegex(ValueError, "exceeds 16 KiB"):
            validate_envelope(envelope)

    def test_existing_local_sources_are_not_overwritten(self):
        self.destination.add_document("keep", "Local record", "do not replace")
        envelope = self.envelope()
        result = import_hive_export(self.destination, envelope, consent_confirmed=True)
        self.assertEqual(result["status"], "imported")
        self.assertEqual(self.destination.get_source("keep")["content"], "do not replace")


    def test_export_does_not_disclose_local_source_ids_or_paths(self):
        private_id = "/storage/emulated/0/Documents/private-notes.pdf"
        self.source.add_document(private_id, "Private notes", "Selected content")
        envelope = create_hive_export(
            self.source, [private_id], self.device_id, consent_confirmed=True
        )
        serialized = json.dumps(envelope)
        self.assertNotIn(private_id, serialized)
        self.assertNotIn("/storage/emulated/0", serialized)
        record = envelope["records"][0]
        self.assertRegex(record["record_id"], r"^hive-[a-f0-9]{32}$")
        self.assertRegex(record["source_ref"], r"^hive-record:[a-f0-9]{32}$")
        second = create_hive_export(
            self.source, [private_id], self.device_id, consent_confirmed=True
        )
        self.assertNotEqual(record["source_ref"], second["records"][0]["source_ref"])
        self.assertEqual(validate_envelope(envelope), envelope)

    def test_rejects_malformed_source_selection_and_untyped_envelope_fields(self):
        with self.assertRaisesRegex(ValueError, "source IDs"):
            create_hive_export(self.source, [None], self.device_id, consent_confirmed=True)
        envelope = self.envelope()
        envelope["source"]["system"] = []
        with self.assertRaisesRegex(ValueError, "source system"):
            validate_envelope(envelope)
        envelope = self.envelope()
        envelope["consent"]["scope"] = []
        with self.assertRaisesRegex(ValueError, "consent"):
            validate_envelope(envelope)

    def test_import_is_atomic_when_a_later_record_conflicts(self):
        envelope = self.envelope()
        envelope["records"].append(copy.deepcopy(envelope["records"][0]))
        envelope["records"][1]["record_id"] = "hive-" + "a" * 32
        envelope["records"][1]["source_ref"] = "hive-record:" + "a" * 32
        envelope["records"][1]["content_sha256"] = __import__("hashlib").sha256(
            envelope["records"][1]["content"].encode("utf-8")
        ).hexdigest()
        conflict_id = "import-" + envelope["export_id"] + "-" + __import__("hashlib").sha256(
            envelope["records"][1]["record_id"].encode("utf-8")
        ).hexdigest()[:16]
        self.destination.add_document(conflict_id, "Existing local record", "must remain unchanged")
        with self.assertRaises(Exception):
            import_hive_export(self.destination, envelope, consent_confirmed=True)
        self.assertEqual(len(self.destination.list_sources()), 1)
        self.assertEqual(self.destination.get_source(conflict_id)["content"], "must remain unchanged")
        imported_marker = self.destination.db.execute(
            "SELECT COUNT(*) FROM hive_imports WHERE export_id=?", (envelope["export_id"],)
        ).fetchone()[0]
        self.assertEqual(imported_marker, 0)

    def test_rejects_path_like_source_references(self):
        for unsafe in ("../private.txt", "hive-record:../private", "hive-record:C:\\private", "https://example.test/x"):
            envelope = copy.deepcopy(self.envelope())
            envelope["records"][0]["source_ref"] = unsafe
            with self.assertRaisesRegex(ValueError, "source_ref"):
                validate_envelope(envelope)

    def test_rejects_non_rfc3339_timestamps(self):
        for invalid in ("2026-12-04", "20261204T100000Z", "2026-12-04T10:00:00"):
            envelope = copy.deepcopy(self.envelope())
            envelope["created_at"] = invalid
            with self.assertRaisesRegex(ValueError, "RFC 3339"):
                validate_envelope(envelope)

    def test_schema_advertises_only_implemented_export_scope(self):
        schema = json.loads((Path(__file__).resolve().parents[1] / "schemas/knowledge-export-v1.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["source"]["properties"]["system"]["enum"], ["termux-hive"])
        self.assertEqual(schema["properties"]["consent"]["properties"]["scope"]["enum"], ["hive-records"])
        self.assertEqual(schema["properties"]["records"]["items"]["properties"]["source_ref"]["pattern"],
                         "^hive-record:[A-Za-z0-9._:-]{1,128}$")


if __name__ == "__main__":
    unittest.main()
