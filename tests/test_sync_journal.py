import unittest

from skynet_core.sync_journal import SyncJournal


class SyncJournalTests(unittest.TestCase):
    def setUp(self):
        self.journal = SyncJournal()
        self.addCleanup(self.journal.close)
        self.envelope = {
            "schema_version": 1,
            "sync_id": "e1c2c7c9-0a8f-4f13-8c6b-b8a5a2e64e21",
            "origin_device_id": "5e6a2b6d-79b6-4f9c-9cb2-37a4b7d5b31e",
            "created_at": "2026-12-08T10:01:00Z",
            "consent": True,
            "scopes": ["hive.records"],
            "records": [{
                "record_id": "7d22a5f4-9c20-4df4-8a18-5e92e6a38d11",
                "record_type": "hive.note",
                "revision": 1,
                "updated_at": "2026-12-08T10:00:00Z",
                "payload": {"title": "Test note"},
            }],
        }

    def test_outbox_enqueue_is_idempotent(self):
        first = self.journal.enqueue(self.envelope)
        second = self.journal.enqueue(self.envelope)
        self.assertEqual(first["result"], "queued")
        self.assertEqual(second["result"], "duplicate")
        self.assertEqual(len(self.journal.pending()), 1)

    def test_outbox_rejects_sync_id_reuse_with_changed_content(self):
        self.journal.enqueue(self.envelope)
        changed = {**self.envelope, "records": [{
            **self.envelope["records"][0], "payload": {"title": "Changed"}
        }]}
        with self.assertRaisesRegex(ValueError, "different content"):
            self.journal.enqueue(changed)

    def test_retries_are_bounded(self):
        self.journal.enqueue(self.envelope)
        for expected in range(1, 4):
            self.assertEqual(self.journal.record_attempt(self.envelope["sync_id"],
                                                         maximum_attempts=3), expected)
        with self.assertRaisesRegex(ValueError, "retry limit"):
            self.journal.record_attempt(self.envelope["sync_id"], maximum_attempts=3)

    def test_ack_requires_matching_digest(self):
        self.journal.enqueue(self.envelope)
        item = self.journal.pending()[0]
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.journal.acknowledge(item["sync_id"], "0" * 64)
        self.journal.acknowledge(item["sync_id"], item["digest"])
        self.assertEqual(self.journal.pending(), [])

    def test_inbox_is_idempotent_and_never_applies_records(self):
        first = self.journal.accept_inbox(self.envelope)
        second = self.journal.accept_inbox(self.envelope)
        self.assertEqual(first["result"], "recorded_not_applied")
        self.assertEqual(second["result"], "duplicate")

    def test_inbox_rejects_sync_id_reuse_with_changed_content(self):
        self.journal.accept_inbox(self.envelope)
        changed = {**self.envelope, "records": [{
            **self.envelope["records"][0], "payload": {"title": "Changed"}
        }]}
        with self.assertRaisesRegex(ValueError, "different content"):
            self.journal.accept_inbox(changed)

    def test_queue_limits_are_validated(self):
        with self.assertRaises(ValueError):
            self.journal.pending(limit=0)
        with self.assertRaises(ValueError):
            self.journal.record_attempt(self.envelope["sync_id"])


if __name__ == "__main__":
    unittest.main()
