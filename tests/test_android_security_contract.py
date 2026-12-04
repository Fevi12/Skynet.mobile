"""Static regression checks for Android transport and observability claims."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AndroidSecurityContractTests(unittest.TestCase):
    def test_android_cleartext_traffic_is_disabled(self):
        manifest = (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        self.assertIn('android:usesCleartextTraffic="false"', manifest)
        self.assertNotIn('android:usesCleartextTraffic="true"', manifest)

    def test_android_version_is_the_published_baseline(self):
        gradle = (ROOT / "app/build.gradle").read_text(encoding="utf-8")
        self.assertRegex(gradle, r"versionCode\\s+8")
        self.assertRegex(gradle, r"versionName\\s+['\"]3\\.5['\"]")

    def test_gods_eye_does_not_claim_to_scan_or_detect_nodes(self):
        source = (ROOT / "app/src/main/java/no/skynet/mobile/GodsEyeActivity.java").read_text(encoding="utf-8")
        self.assertIn("VISUAL STATUS ONLY - NO SCANNING", source)
        self.assertIn("Lagrede nodeoppføringer", source)
        self.assertNotIn("postDelayed", source)
        self.assertNotIn("LOCAL NETWORK RADAR", source)


if __name__ == "__main__":
    unittest.main()
