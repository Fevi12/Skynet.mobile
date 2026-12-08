import copy
import hashlib
import hmac
import tempfile
import unittest
from pathlib import Path

from skynet_core.sync_journal import SyncJournal

from skynet_core.authenticated_sync import (
    AuthenticatedSyncEngine,
    AuthenticationError,
    ReplayError,
    EnvelopeError,
    SyncError,
    _canonical,
    _unsigned,
)


class AuthenticatedSyncEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.temp.name) / "sync.sqlite3")
        self.keys = {
            ("phone-a", "a-v1"): b"A" * 32,
            ("phone-b", "a-v1"): b"A" * 32,
            ("phone-b", "b-v1"): b"B" * 32,
        }
        self.engine = AuthenticatedSyncEngine(
            self.db, lambda peer, key_id: self.keys[(peer, key_id)]
        )

    def tearDown(self):
        self.engine.close()
        self.temp.cleanup()

    def sync_payload(self, value=7, consent=True):
        return {
            "schema_version": 1,
            "sync_id": "11111111-1111-4111-8111-111111111111",
            "origin_device_id": "22222222-2222-4222-8222-222222222222",
            "created_at": "2026-12-08T12:00:00Z",
            "consent": consent,
            "scopes": ["hive.records"],
            "records": [{
                "record_id": "33333333-3333-4333-8333-333333333333",
                "record_type": "hive.note",
                "revision": 1,
                "updated_at": "2026-12-08T12:00:00Z",
                "payload": {"value": value},
            }],
        }

    def envelope(self, payload=None, now=1_800_000_000):
        return self.engine.create_envelope(
            "phone-a", "phone-b", payload or self.sync_payload(),
            "a-v1", ttl_seconds=60, now=now,
        )

    def test_authentic_message_is_durably_accepted_and_applied(self):
        env = self.envelope()
        result = self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)
        self.assertEqual(result.status, "accepted")
        seen = []
        applied = self.engine.apply_pending(
            lambda message_id, sender, payload: seen.append((message_id, sender, payload))
        )
        self.assertEqual(applied, [env["message_id"]])
        self.assertEqual(seen[0][1], "phone-a")
        self.assertEqual(seen[0][2]["records"][0]["payload"], {"value": 7})
        self.assertEqual(self.engine.inbox_counts(), {"pending": 0, "applied": 1})

    def test_duplicate_message_is_idempotently_acknowledged(self):
        env = self.envelope()
        first = self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)
        second = self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)
        self.assertEqual(first.status, "accepted")
        self.assertEqual(second.status, "duplicate")

    def test_modified_payload_fails_authentication(self):
        env = self.envelope()
        env["payload"]["records"][0]["payload"]["value"] = 999
        with self.assertRaises(AuthenticationError):
            self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)

    def test_reused_message_id_with_different_content_is_rejected(self):
        original = self.envelope()
        altered = copy.deepcopy(original)
        altered["payload"]["records"][0]["payload"]["value"] = 999
        altered["signature"] = hmac.new(
            self.keys[("phone-a", "a-v1")],
            _canonical(_unsigned(altered)),
            hashlib.sha256,
        ).hexdigest()
        self.engine.receive(original, "phone-b", {"phone-a"}, now=1_800_000_001)
        with self.assertRaises(ReplayError):
            self.engine.receive(altered, "phone-b", {"phone-a"}, now=1_800_000_001)

    def test_unknown_peer_is_rejected(self):
        with self.assertRaises(AuthenticationError):
            self.engine.receive(self.envelope(), "phone-b", set(), now=1_800_000_001)

    def test_string_is_not_accepted_as_peer_allowlist(self):
        with self.assertRaises(AuthenticationError):
            self.engine.receive(self.envelope(), "phone-b", "phone-a", now=1_800_000_001)

    def test_wrong_recipient_is_rejected(self):
        with self.assertRaises(AuthenticationError):
            self.engine.receive(self.envelope(), "phone-c", {"phone-a"}, now=1_800_000_001)

    def test_expired_message_is_rejected(self):
        with self.assertRaises(EnvelopeError):
            self.engine.receive(self.envelope(), "phone-b", {"phone-a"}, now=1_800_000_061)

    def test_message_is_expired_at_exact_expiry_boundary(self):
        env = self.envelope()
        with self.assertRaises(EnvelopeError):
            self.engine.receive(env, "phone-b", {"phone-a"}, now=env["expires_at"])

    def test_reused_sender_nonce_is_rejected_even_with_new_message_id(self):
        original = self.envelope()
        replay = copy.deepcopy(original)
        replay["message_id"] = "different-message-id"
        replay["issued_at"] += 1
        replay["expires_at"] += 1
        replay["signature"] = hmac.new(
            self.keys[("phone-a", "a-v1")],
            _canonical(_unsigned(replay)),
            hashlib.sha256,
        ).hexdigest()
        self.engine.receive(original, "phone-b", {"phone-a"}, now=1_800_000_001)
        with self.assertRaises(ReplayError):
            self.engine.receive(replay, "phone-b", {"phone-a"}, now=1_800_000_002)

    def test_failed_domain_apply_remains_pending_for_retry(self):
        env = self.envelope()
        self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)

        def fail(*_args):
            raise RuntimeError("temporary database outage")

        with self.assertRaises(RuntimeError):
            self.engine.apply_pending(fail)
        self.assertEqual(self.engine.inbox_counts()["pending"], 1)
        applied = self.engine.apply_pending(lambda *_args: None)
        self.assertEqual(applied, [env["message_id"]])

    def test_authenticated_layer_reuses_existing_sync_journal(self):
        env = self.envelope()
        result = self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)
        self.assertEqual(result.status, "accepted")
        journal = SyncJournal(self.db)
        try:
            duplicate = journal.accept_inbox(env["payload"])
            self.assertEqual(duplicate["result"], "duplicate")
        finally:
            journal.close()

    def test_acknowledgement_requires_durable_receive(self):
        envelope = self.envelope()
        receiver = AuthenticatedSyncEngine(
            str(Path(self.temp.name) / "receiver-before-accept.sqlite3"),
            lambda peer, key_id: self.keys[(peer, key_id)],
        )
        try:
            with self.assertRaises(SyncError):
                receiver.create_acknowledgement(
                    envelope, "phone-b", {"phone-a"}, now=1_800_000_001
                )
        finally:
            receiver.close()

    def test_outbox_is_durable_until_peer_signed_acknowledgement(self):
        message_id = self.engine.queue_outbound(
            "phone-a", "phone-b", self.sync_payload(value=8), "a-v1",
            now=1_800_000_000,
        )
        pending = self.engine.pending_outbound()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["message_id"], message_id)

        receiver = AuthenticatedSyncEngine(
            str(Path(self.temp.name) / "receiver.sqlite3"),
            lambda peer, key_id: self.keys[(peer, key_id)],
        )
        try:
            received = receiver.receive(
                pending[0], "phone-b", {"phone-a"}, now=1_800_000_001
            )
            self.assertEqual(received.status, "accepted")
            ack = receiver.create_acknowledgement(
                pending[0], "phone-b", {"phone-a"}, now=1_800_000_001
            )
            self.assertTrue(self.engine.mark_sent(
                message_id, ack, local_peer_id="phone-a", now=1_800_000_002
            ))
            self.assertFalse(self.engine.mark_sent(
                message_id, ack, local_peer_id="phone-a", now=1_800_000_003
            ))
            self.assertEqual(self.engine.pending_outbound(), [])
        finally:
            receiver.close()

    def test_sync_id_cannot_be_retargeted_to_another_peer(self):
        payload = self.sync_payload(value=10)
        self.keys[("phone-c", "a-v1")] = b"A" * 32
        self.engine.queue_outbound(
            "phone-a", "phone-b", payload, "a-v1", now=1_800_000_000
        )
        with self.assertRaises(ReplayError):
            self.engine.queue_outbound(
                "phone-a", "phone-c", payload, "a-v1", now=1_800_000_001
            )

    def test_outbox_rejects_tampered_acknowledgement(self):
        message_id = self.engine.queue_outbound(
            "phone-a", "phone-b", self.sync_payload(value=9), "a-v1",
            now=1_800_000_000,
        )
        receiver = AuthenticatedSyncEngine(
            str(Path(self.temp.name) / "receiver-tamper.sqlite3"),
            lambda peer, key_id: self.keys[(peer, key_id)],
        )
        try:
            envelope = self.engine.pending_outbound()[0]
            receiver.receive(envelope, "phone-b", {"phone-a"}, now=1_800_000_001)
            ack = receiver.create_acknowledgement(
                envelope, "phone-b", {"phone-a"}, now=1_800_000_001
            )
            ack["status"] = "duplicate"
            with self.assertRaises(AuthenticationError):
                self.engine.mark_sent(
                    message_id, ack, local_peer_id="phone-a", now=1_800_000_002
                )
            self.assertEqual(len(self.engine.pending_outbound()), 1)
        finally:
            receiver.close()

    def test_consent_is_mandatory_in_domain_payload(self):
        with self.assertRaises(EnvelopeError):
            self.envelope(self.sync_payload(consent=False))

    def test_short_key_is_rejected(self):
        engine = AuthenticatedSyncEngine(
            str(Path(self.temp.name) / "bad.sqlite3"),
            lambda _peer, _key_id: b"short",
        )
        try:
            with self.assertRaises(AuthenticationError):
                engine.create_envelope(
                    "phone-a", "phone-b", self.sync_payload(), "a-v1", now=10
                )
        finally:
            engine.close()


if __name__ == "__main__":
    unittest.main()
