import sqlite3
import tempfile
import unittest
from pathlib import Path

from skynet_core.evidence import EvidenceLedger, EvidenceRecord


class EvidenceLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger = EvidenceLedger(Path(self.tmp.name) / "evidence.sqlite3")
        self.addCleanup(self.ledger.close)

    def record(self, evidence_id="ev-1", **overrides):
        values = dict(evidence_id=evidence_id, source_id="src-1",
            source_uri="https://example.org/report", title="Report excerpt",
            excerpt="A sourced statement for verification.",
            evidence_class="source_text", observed_at="2026-12-08T10:00:00Z",
            confidence=0.9, sensitivity="private", metadata={"page": 4})
        values.update(overrides)
        return EvidenceRecord(**values)

    def test_add_and_verify_hashes_source_excerpt(self):
        result = self.ledger.add(self.record())
        self.assertEqual(result["review_status"], "unreviewed")
        self.assertEqual(len(result["content_sha256"]), 64)
        self.assertEqual(self.ledger.verify()["status"], "ok")

    def test_records_are_immutable_and_duplicate_ids_rejected(self):
        self.ledger.add(self.record())
        with self.assertRaises(sqlite3.IntegrityError):
            self.ledger.add(self.record(excerpt="replacement"))

    def test_restricted_records_are_hidden_by_default(self):
        self.ledger.add(self.record(sensitivity="restricted"))
        self.assertIsNone(self.ledger.get("ev-1"))
        self.assertIsNotNone(self.ledger.get("ev-1", include_restricted=True))
        self.assertEqual(self.ledger.search("sourced"), [])
        self.assertEqual(len(self.ledger.search("sourced", include_restricted=True)), 1)

    def test_private_and_public_records_can_be_searched(self):
        self.ledger.add(self.record())
        self.assertEqual(self.ledger.search("Report")[0]["evidence_id"], "ev-1")

    def test_review_transition_is_explicit(self):
        self.ledger.add(self.record())
        self.ledger.review("ev-1", "reviewed", "Checked against page 4")
        self.assertEqual(self.ledger.get("ev-1")["review_status"], "reviewed")
        with self.assertRaises(ValueError):
            self.ledger.review("ev-1", "unreviewed")

    def test_review_unknown_record_fails(self):
        with self.assertRaises(KeyError):
            self.ledger.review("missing", "rejected")

    def test_relations_keep_hypotheses_separate_and_need_sources(self):
        self.ledger.add(self.record("ev-1"))
        self.ledger.add(self.record("ev-2", source_id="src-2"))
        self.ledger.relate("rel-1", "ev-1", "ev-2", "possibly_related", "src-1")
        relation = self.ledger.relations("ev-1")[0]
        self.assertEqual(relation["evidence_class"], "hypothesis")
        self.assertEqual(relation["source_id"], "src-1")

    def test_rejects_self_relation_and_invalid_confidence(self):
        with self.assertRaisesRegex(ValueError, "self-relations"):
            self.ledger.relate("rel-1", "ev-1", "ev-1", "related", "src-1")
        for confidence in (True, float("nan"), 1.1):
            with self.subTest(confidence=confidence), self.assertRaises(ValueError):
                self.ledger.relate("rel-1", "ev-1", "ev-2", "related", "src-1", confidence=confidence)

    def test_validates_timestamps_and_confidence(self):
        for overrides in ({"observed_at":"2026-12-08T10:00:00"},
                          {"confidence":True}, {"confidence":float("nan")},
                          {"evidence_class":"invented"}, {"sensitivity":"secret"}):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                self.record(**overrides).validated()

    def test_verification_detects_tampering(self):
        self.ledger.add(self.record())
        self.ledger.db.execute("UPDATE evidence SET excerpt='tampered' WHERE evidence_id='ev-1'")
        self.ledger.db.commit()
        self.assertIn("content_hash_mismatch", self.ledger.verify()["issues"])

    def test_search_and_metadata_are_bounded(self):
        with self.assertRaises(ValueError):
            self.ledger.search("x" * 257)
        with self.assertRaises(ValueError):
            self.ledger.search("x", limit=501)
        with self.assertRaises(ValueError):
            self.record(metadata={"blob":"x" * (16*1024)}).validated()


if __name__ == "__main__":
    unittest.main()
