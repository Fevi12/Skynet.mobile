import copy
import hashlib
import hmac
import json
import tempfile
import unittest
from pathlib import Path

from skynet_core.authenticated_sync import (
    AuthenticatedSyncEngine,
    AuthenticationError,
    ReplayError,
    EnvelopeError,
    _canonical,
    _unsigned,
)


class AuthenticatedSyncEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.temp.name) / "sync.sqlite3")
        self.keys = {
            ("phone-a", "a-v1"): b"A" * 32,
            ("phone-b", "b-v1"): b"B" * 32,
        }
        self.engine = AuthenticatedSyncEngine(
            self.db, lambda peer, key_id: self.keys[(peer, key_id)]
        )

    def tearDown(self):
        self.engine.close()
        self.temp.cleanup()

    def envelope(self, payload=None, now=1_800_000_000):
        return self.engine.create_envelope(
            "phone-a", "phone-b", payload or {"kind": "memory", "value": 7},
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
        self.assertEqual(seen[0][1:], ("phone-a", {"kind": "memory", "value": 7}))
        self.assertEqual(self.engine.inbox_counts(), {"pending": 0, "applied": 1})

    def test_duplicate_message_is_idempotently_acknowledged(self):
        env = self.envelope()
        first = self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)
        second = self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)
        self.assertEqual(first.status, "accepted")
        self.assertEqual(second.status, "duplicate")

    def test_modified_payload_fails_authentication(self):
        env = self.envelope()
        env["payload"]["value"] = 999
        with self.assertRaises(AuthenticationError):
            self.engine.receive(env, "phone-b", {"phone-a"}, now=1_800_000_001)

    def test_unknown_peer_is_rejected(self):
        with self.assertRaises(AuthenticationError):
            self.engine.receive(self.envelope(), "phone-b", set(), now=1_800_000_001)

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

    def test_outbox_is_durable_until_transport_ack(self):
        message_id = self.engine.queue_outbound(
            "phone-a", "phone-b", {"kind": "state"}, "a-v1", now=1_800_000_000
        )
        pending = self.engine.pending_outbound()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["message_id"], message_id)
        self.assertTrue(self.engine.mark_sent(message_id, now=1_800_000_002))
        self.assertFalse(self.engine.mark_sent(message_id, now=1_800_000_003))
        self.assertEqual(self.engine.pending_outbound(), [])

    def test_short_key_is_rejected(self):
        engine = AuthenticatedSyncEngine(
            str(Path(self.temp.name) / "bad.sqlite3"),
            lambda _peer, _key_id: b"short",
        )
        try:
            with self.assertRaises(AuthenticationError):
                engine.create_envelope("phone-a", "phone-b", {}, "a-v1", now=10)
        finally:
            engine.close()


if __name__ == "__main__":
    unittest.main()
