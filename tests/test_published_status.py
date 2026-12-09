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

    def test_status_page_explains_new_module_boundaries(self):
        page = (ROOT / "docs" / "status.html").read_text(encoding="utf-8")
        self.assertIn("SKYNET Drone &amp; Robotics Lab", page)
        self.assertIn("Defensive Penetration Testing Lab", page)
        self.assertIn("fysisk telefon-/klokketest", page)
        self.assertIn("skynet-status.json", page)

    def test_public_snapshot_is_not_live_device_telemetry(self):
        public = json.loads((ROOT / "docs" / "skynet-status.json").read_text(encoding="utf-8"))
        self.assertIs(public["live_device_telemetry"], False)
        forbidden_keys = {
            "api_key", "source_path", "private_path", "recording_path",
            "transcript_text", "document_text", "content",
        }

        def inspect_keys(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    self.assertNotIn(key.lower(), forbidden_keys)
                    inspect_keys(child)
            elif isinstance(value, list):
                for child in value:
                    inspect_keys(child)

        inspect_keys(public)


if __name__ == "__main__":
    unittest.main()
