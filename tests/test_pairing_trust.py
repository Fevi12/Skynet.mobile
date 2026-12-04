import sqlite3
import unittest

from skynet_core.pairing_trust import PairingTrustRegistry


class PairingTrustRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = PairingTrustRegistry()
        self.addCleanup(self.registry.close)
        self.identity = {
            "schema_version": 1,
            "device_id": "5e6a2b6d-79b6-4f9c-9cb2-37a4b7d5b31e",
            "display_name": "SKYNET Android",
            "platform": "android",
            "protocol_version": "skynet-device/1",
            "public_key_fingerprint": "a" * 64,
            "created_at": "2026-12-04T10:00:00Z",
            "capabilities": ["hive-export"],
        }

    def test_registration_starts_pending_and_records_audit(self):
        result = self.registry.register_pending(self.identity)
        self.assertEqual(result["state"], "pending")
        self.assertEqual(self.registry.get(self.identity["device_id"])["state"], "pending")
        self.assertEqual([e["action"] for e in self.registry.audit_events()],
                         ["candidate_registered"])

    def test_invalid_identity_is_not_registered(self):
        with self.assertRaises(ValueError):
            self.registry.register_pending({**self.identity, "private_key": "secret"})
        self.assertEqual(self.registry.list_candidates(), [])

    def test_duplicate_device_id_is_rejected(self):
        self.registry.register_pending(self.identity)
        with self.assertRaises(sqlite3.IntegrityError):
            self.registry.register_pending(self.identity)

    def test_local_approval_requires_exact_fingerprint(self):
        self.registry.register_pending(self.identity)
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.registry.approve_local(self.identity["device_id"], "b" * 64)
        self.assertEqual(self.registry.get(self.identity["device_id"])["state"], "pending")
        result = self.registry.approve_local(self.identity["device_id"], "a" * 64)
        self.assertEqual(result["state"], "locally_approved")

    def test_approval_is_idempotent_and_audited_once(self):
        self.registry.register_pending(self.identity)
        for _ in range(2):
            self.registry.approve_local(self.identity["device_id"], "a" * 64)
        self.assertEqual(len(self.registry.audit_events()), 2)

    def test_revocation_is_terminal_and_idempotent(self):
        device_id = self.identity["device_id"]
        self.registry.register_pending(self.identity)
        self.registry.approve_local(device_id, "a" * 64)
        self.registry.revoke(device_id)
        self.registry.revoke(device_id)
        with self.assertRaisesRegex(ValueError, "cannot be re-approved"):
            self.registry.approve_local(device_id, "a" * 64)
        self.assertEqual(self.registry.get(device_id)["state"], "revoked")
        self.assertEqual([e["action"] for e in self.registry.audit_events()],
                         ["revoked", "locally_approved", "candidate_registered"])

    def test_unknown_candidate_and_invalid_limits_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.registry.revoke("missing")
        for method, value in ((self.registry.list_candidates, 0),
                              (self.registry.audit_events, 1001)):
            with self.assertRaises(ValueError):
                method(limit=value)

    def test_audit_log_rejects_mutation(self):
        self.registry.register_pending(self.identity)
        with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
            self.registry.db.execute("DELETE FROM pairing_audit")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
            self.registry.db.execute("UPDATE pairing_audit SET action='revoked'")
        
    def test_local_approval_does_not_claim_authenticated_trust(self):
        self.registry.register_pending(self.identity)
        self.registry.approve_local(self.identity["device_id"], "a" * 64)
        self.assertEqual(self.registry.get(self.identity["device_id"])["state"],
                         "locally_approved")


if __name__ == "__main__":
    unittest.main()
