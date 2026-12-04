"""Checks for bounded, explicit-consent HIVE/MIND export contract."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class KnowledgeExportContractTests(unittest.TestCase):
    def test_schema_is_bounded_and_rejects_unknown_properties(self):
        schema = json.loads((ROOT / "schemas/knowledge-export-v1.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["schema_version"]["const"], 1)
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(schema["properties"]["records"]["maxItems"], 100)
        self.assertEqual(schema["properties"]["records"]["items"]["properties"]["content"]["maxLength"], 16384)
        self.assertEqual(schema["properties"]["consent"]["properties"]["user_selected"]["const"], True)

    def test_contract_requires_review_and_copy_only_import(self):
        spec = (ROOT / "docs/SKYNET_HIVE_MIND_EXPORT_ENVELOPE.md").read_text(encoding="utf-8")
        for phrase in ("No automatic export", "user must review", "as a copy", "transactional import",
                       "Network transport remains disabled"):
            self.assertIn(phrase, spec)

    def test_private_payloads_are_excluded(self):
        spec = (ROOT / "docs/SKYNET_HIVE_MIND_EXPORT_ENVELOPE.md").read_text(encoding="utf-8")
        for phrase in ("API keys", "private keys", "PDF bytes", "audio bytes", "arbitrary file paths"):
            self.assertIn(phrase, spec)


if __name__ == "__main__":
    unittest.main()
