"""Keep the public website status snapshot aligned with the core registry."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PublishedStatusTests(unittest.TestCase):
    def test_public_snapshot_matches_registry(self):
        registry = json.loads((ROOT / "skynet_core" / "module_registry.json").read_text(encoding="utf-8"))
        public = json.loads((ROOT / "docs" / "skynet-status.json").read_text(encoding="utf-8"))
        expected = {item["id"]: item["status"] for item in registry["modules"]}
        actual = {item["id"]: item["status"] for item in public["modules"]}
        self.assertEqual(actual, expected)
        self.assertEqual(public["release"], registry["release"])

    def test_public_snapshot_is_not_live_device_telemetry(self):
        public = json.loads((ROOT / "docs" / "skynet-status.json").read_text(encoding="utf-8"))
        self.assertIs(public["live_device_telemetry"], False)
        serialized = json.dumps(public).lower()
        for forbidden in ("api_key", "transcript", "source_path", "private_path", "recording"):
            self.assertNotIn(forbidden, serialized)


if __name__ == "__main__":
    unittest.main()
