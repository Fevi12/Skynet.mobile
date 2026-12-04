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
