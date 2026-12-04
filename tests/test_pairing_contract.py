"""Regression checks for the documented, disabled-until-reviewed pairing contract."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PairingContractTests(unittest.TestCase):
    def test_identity_schema_is_strict_and_public_only(self):
        schema = json.loads((ROOT / "schemas/device-identity-v1.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["schema_version"]["const"], 1)
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(
            set(schema["required"]),
            {"schema_version", "device_id", "display_name", "platform", "protocol_version",
             "public_key_fingerprint", "created_at", "capabilities"},
        )
        self.assertEqual(schema["properties"]["platform"]["enum"], ["android", "termux"])
        self.assertEqual(schema["properties"]["public_key_fingerprint"]["pattern"], "^[a-f0-9]{64}$")

    def test_runtime_identity_validator_accepts_only_bounded_public_metadata(self):
        from skynet_core.device_identity import validate_device_identity
        identity = {
            "schema_version": 1,
            "device_id": "5e6a2b6d-79b6-4f9c-9cb2-37a4b7d5b31e",
            "display_name": "SKYNET Android",
            "platform": "android",
            "protocol_version": "skynet-device/1",
            "public_key_fingerprint": "a" * 64,
            "created_at": "2026-12-04T10:00:00+01:00",
            "capabilities": ["hive-export", "status"],
        }
        result = validate_device_identity(identity)
        self.assertEqual(result["created_at"], "2026-12-04T09:00:00Z")
        self.assertEqual(result["capabilities"], ["hive-export", "status"])
        with self.assertRaisesRegex(ValueError, "exactly"):
            validate_device_identity({**identity, "private_key": "never-allowed"})

    def test_runtime_identity_validator_rejects_malformed_and_ambiguous_values(self):
        from skynet_core.device_identity import validate_device_identity
        base = {
            "schema_version": 1,
            "device_id": "5e6a2b6d-79b6-4f9c-9cb2-37a4b7d5b31e",
            "display_name": "SKYNET",
            "platform": "termux",
            "protocol_version": "skynet-device/1",
            "public_key_fingerprint": "b" * 64,
            "created_at": "2026-12-04T10:00:00Z",
            "capabilities": ["hive-export"],
        }
        invalid_values = [
            {**base, "schema_version": True},
            {**base, "device_id": "not-a-uuid"},
            {**base, "public_key_fingerprint": "B" * 64},
            {**base, "created_at": "2026-12-04T10:00:00"},
            {**base, "capabilities": ["hive-export", "hive-export"]},
            {**base, "capabilities": ["../private"]},
            {**base, "platform": "unknown"},
        ]
        for candidate in invalid_values:
            with self.subTest(candidate=candidate):
                with self.assertRaises(ValueError):
                    validate_device_identity(candidate)

    def test_identity_timestamp_requires_rfc3339_and_platform_type(self):
        from skynet_core.device_identity import validate_device_identity
        base = {
            "schema_version": 1,
            "device_id": "5e6a2b6d-79b6-4f9c-9cb2-37a4b7d5b31e",
            "display_name": "SKYNET",
            "platform": "android",
            "protocol_version": "skynet-device/1",
            "public_key_fingerprint": "c" * 64,
            "created_at": "2026-12-04T10:00:00Z",
            "capabilities": [],
        }
        for changes in (
            {"created_at": "20261204T100000Z"},
            {"created_at": "2026-12-04 10:00:00+00:00"},
            {"created_at": "2026-12-04T10:00:00.1234567Z"},
            {"platform": []},
            {"display_name": "SKYNET" + chr(10) + "ADMIN"},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_device_identity({**base, **changes})

    def test_pairing_spec_keeps_network_disabled_until_all_gates_pass(self):
        spec = (ROOT / "docs/SKYNET_DEVICE_PAIRING_PROTOCOL.md").read_text(encoding="utf-8")
        for required in ("mutually authenticated", "replay", "revocation", "separate, visible scope",
                         "SkynetMeshAgent.start()", "must return false"):
            self.assertIn(required, spec)

    def test_distributed_docs_do_not_claim_active_mesh_publication(self):
        docs = (ROOT / "docs/DISTRIBUTED_SKYNET.md").read_text(encoding="utf-8")
        self.assertIn("publication is intentionally disabled", docs)
        self.assertIn("discovery results are untrusted hints only", docs)


if __name__ == "__main__":
    unittest.main()
