"""Crash/restart recovery tests for the local-only SKYNET sync journal."""
import tempfile
import unittest
from pathlib import Path

from skynet_core.sync_journal import SyncJournal


class SyncJournalRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.database = Path(self.temp_dir.name) / "sync-journal.sqlite3"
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
                "payload": {"title": "Recovery test"},
            }],
        }

    def test_outbox_and_retry_counter_survive_reopen(self):
        with SyncJournal(str(self.database)) as journal:
            journal.enqueue(self.envelope)
            journal.record_attempt(self.envelope["sync_id"], maximum_attempts=4)

        with SyncJournal(str(self.database)) as reopened:
            pending = reopened.pending()
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["attempts"], 1)
            self.assertEqual(pending[0]["envelope"], self.envelope)

    def test_acknowledged_state_survives_reopen(self):
        with SyncJournal(str(self.database)) as journal:
            journal.enqueue(self.envelope)
            digest = journal.pending()[0]["digest"]
            journal.acknowledge(self.envelope["sync_id"], digest)

        with SyncJournal(str(self.database)) as reopened:
            self.assertEqual(reopened.pending(), [])

    def test_inbox_duplicate_detection_survives_reopen(self):
        with SyncJournal(str(self.database)) as journal:
            first = journal.accept_inbox(self.envelope)
            self.assertEqual(first["result"], "recorded_not_applied")

        with SyncJournal(str(self.database)) as reopened:
            second = reopened.accept_inbox(self.envelope)
            self.assertEqual(second["result"], "duplicate")


if __name__ == "__main__":
    unittest.main()
