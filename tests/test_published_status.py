"""Keep Android, website and public status wired to the same project catalogue."""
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

    def test_android_home_links_to_shared_status_and_catalogue(self):
        app = (ROOT / "app" / "src" / "main" / "java" / "no" / "skynet" / "mobile" / "MainActivity.java").read_text(encoding="utf-8")
        self.assertIn('openProjectPage("status.html")', app)
        self.assertIn('openProjectPage("SKYNET_TOOL_CATALOGUE.md")', app)
        self.assertIn("https://fevi12.github.io/Skynet.mobile/", app)

    def test_web_home_links_to_same_status_and_catalogue(self):
        page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="./status.html"', page)
        self.assertIn('href="./SKYNET_TOOL_CATALOGUE.md"', page)
        self.assertIn('href="./skynet-unified.html"', page)

    def test_unified_page_matches_current_android_baseline(self):
        page = (ROOT / "docs" / "skynet-unified.html").read_text(encoding="utf-8")
        self.assertIn("UNIFIED PLATFORM · 3.10 BASELINE", page)
        self.assertNotIn("3.9 BASELINE", page)

    def test_android_home_links_to_current_maintenance_audit(self):
        app = (ROOT / "app" / "src" / "main" / "java" / "no" / "skynet" / "mobile" / "MainActivity.java").read_text(encoding="utf-8")
        self.assertIn('openProjectPage("SKYNET_MAINTENANCE_AUDIT_2026-12-09.md")', app)

    def test_aviation_lab_page_and_report_are_linked(self):
        page = (ROOT / "docs" / "aviation-lab.html").read_text(encoding="utf-8")
        report = (ROOT / "docs" / "SKYNET_AVIATION_RESPONSIBLE_AI.md").read_text(encoding="utf-8")
        homepage = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        status = (ROOT / "docs" / "status.html").read_text(encoding="utf-8")
        self.assertIn('href="./aviation-lab.html"', homepage)
        self.assertIn('href="./aviation-lab.html"', status)
        self.assertIn("Ingen live flykontroll", page)
        self.assertIn("emosjonsskanning", page.lower())
        self.assertIn("Norwegian drone", report.lower() if "norwegian drone" in report.lower() else "Norske drone")
        self.assertIn("no MAVLink command", report)
        self.assertIn("EU AI Act", report)

    def test_aviation_modules_match_public_snapshot(self):
        registry = json.loads((ROOT / "skynet_core" / "module_registry.json").read_text(encoding="utf-8"))
        public = json.loads((ROOT / "docs" / "skynet-status.json").read_text(encoding="utf-8"))
        for module_id in ("aviation-research", "responsible-ai-research", "drone-robotics-lab", "simulation-worker"):
            source = next(item for item in registry["modules"] if item["id"] == module_id)
            published = next(item for item in public["modules"] if item["id"] == module_id)
            self.assertEqual(source["status"], published["status"])
            self.assertEqual(source["scope"], published["scope"])

    def test_android_home_links_to_aviation_lab(self):
        app = (ROOT / "app" / "src" / "main" / "java" / "no" / "skynet" / "mobile" / "MainActivity.java").read_text(encoding="utf-8")
        self.assertIn('openProjectPage("aviation-lab.html")', app)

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
