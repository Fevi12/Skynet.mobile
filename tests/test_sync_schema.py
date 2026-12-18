import json
import unittest
from pathlib import Path

from skynet_core import sync_contract


class SyncSchemaDriftTests(unittest.TestCase):
    def test_published_schema_matches_runtime_contract(self):
        path = Path(__file__).resolve().parents[1] / "schemas" / "sync-envelope-v1.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))

        self.assertEqual(schema["properties"]["schema_version"]["const"], 1)
        self.assertEqual(
            set(schema["required"]),
            {"schema_version", "sync_id", "origin_device_id", "created_at",
             "consent", "scopes", "records"},
        )
        self.assertEqual(
            set(schema["properties"]["scopes"]["items"]["enum"]),
            {"hive.records", "mind.records", "status.read"},
        )
        record = schema["$defs"]["record"]["properties"]
        self.assertEqual(
            set(record["record_type"]["enum"]),
            sync_contract.ALLOWED_TYPES,
        )
        self.assertEqual(record["revision"]["maximum"], 2**31 - 1)
        self.assertEqual(schema["properties"]["records"]["maxItems"],
                         sync_contract.MAX_RECORDS)
        self.assertEqual(schema["properties"]["records"]["minItems"], 1)
        self.assertEqual(schema["x-skynet-max-envelope-bytes"],
                         sync_contract.MAX_ENVELOPE_BYTES)
        self.assertEqual(schema["x-skynet-max-record-bytes"],
                         sync_contract.MAX_RECORD_BYTES)
        self.assertEqual(schema["x-skynet-max-payload-depth"],
                         sync_contract.MAX_PAYLOAD_DEPTH)

    def test_schema_is_strict_at_envelope_and_record_boundaries(self):
        path = Path(__file__).resolve().parents[1] / "schemas" / "sync-envelope-v1.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertFalse(schema["$defs"]["record"]["additionalProperties"])
        self.assertEqual(schema["properties"]["consent"]["const"], True)
        safe_key_pattern = schema["$defs"]["safeKey"]["not"]["pattern"]
        for marker in ("[Bb]earer", "[Ss]ession", "[Aa]uth", "[Ss]et"):
            self.assertIn(marker, safe_key_pattern)


if __name__ == "__main__":
    unittest.main()
