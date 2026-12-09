"""Static regression checks for Android transport and observability claims."""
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
        self.assertIn("versionCode 13", gradle)
        self.assertIn("versionName '3.10'", gradle)
        self.assertIn("versionName '3.10'", gradle)
        self.assertIn("compileSdk 36", gradle)
        self.assertIn("targetSdk 35", gradle)

    def test_evidence_intake_is_user_selected_bounded_and_local(self):
        source = (ROOT / "app/src/main/java/no/skynet/mobile/EvidenceIntakeActivity.java").read_text(encoding="utf-8")
        manifest = (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        self.assertIn("Intent.ACTION_OPEN_DOCUMENT", source)
        self.assertIn("MAX_BYTES=2L*1024L*1024L*1024L", source)
        self.assertIn('MessageDigest.getInstance("SHA-256")', source)
        self.assertIn("skynet_evidence.db", source)
        self.assertNotIn("HttpURLConnection", source)
        self.assertIn('android:name=".EvidenceIntakeActivity"', manifest)

    def test_android_hive_has_pdf_extraction_and_page_provenance(self):
        gradle = (ROOT / "app/build.gradle").read_text(encoding="utf-8")
        source = (ROOT / "app/src/main/java/no/skynet/mobile/HiveActivity.java").read_text(encoding="utf-8")
        self.assertIn("pdfbox-android", gradle)
        self.assertIn("PDFTextStripper", source)
        self.assertIn('" · side " + page', source)
        self.assertIn("MAX_PDF_PAGES", source)
        self.assertIn('Authorization", "Bearer " + token', source)
        self.assertIn("http://localhost:8766", source)

    def test_local_hive_cleartext_is_restricted_to_localhost(self):
        config = (ROOT / "app/src/main/res/xml/network_security_config.xml").read_text(encoding="utf-8")
        self.assertIn('base-config cleartextTrafficPermitted="false"', config)
        self.assertIn('<domain includeSubdomains="false">localhost</domain>', config)
        self.assertIn('android:networkSecurityConfig="@xml/network_security_config"', (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8"))

    def test_android_12_backup_rules_exclude_private_app_data(self):
        manifest = (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        rules = (ROOT / "app/src/main/res/xml/data_extraction_rules.xml").read_text(encoding="utf-8")
        legacy_rules = (ROOT / "app/src/main/res/xml/backup_rules.xml").read_text(encoding="utf-8")
        self.assertIn('android:allowBackup="false"', manifest)
        self.assertIn('android:dataExtractionRules="@xml/data_extraction_rules"', manifest)
        self.assertIn('android:fullBackupContent="@xml/backup_rules"', manifest)
        for domain in ("root", "file", "database", "sharedpref", "external"):
            self.assertIn(f'domain="{domain}" path="."', rules)
            self.assertIn(f'domain="{domain}" path="."', legacy_rules)

    def test_storage_status_uses_allocatable_bytes_with_legacy_fallback(self):
        source = (ROOT / "app/src/main/java/no/skynet/mobile/runtime/SkynetToolRegistry.java").read_text(encoding="utf-8")
        self.assertIn("Build.VERSION.SDK_INT >= Build.VERSION_CODES.O", source)
        self.assertIn("getAllocatableBytes(StorageManager.UUID_DEFAULT)", source)
        self.assertIn("getFilesDir().getUsableSpace()", source)
        self.assertIn("catch (IOException ignored)", source)

    def test_mesh_publication_is_disabled_until_authenticated_pairing(self):
        source = (ROOT / "app/src/main/java/no/skynet/mobile/SkynetMeshAgent.java").read_text(encoding="utf-8")
        self.assertIn("return false;", source)
        self.assertNotIn("ServerSocket", source)
        self.assertNotIn("registerService", source)

    def test_webview_only_enables_scripts_for_the_trusted_dashboard(self):
        source = (ROOT / "app/src/main/java/no/skynet/mobile/MainActivity.java").read_text(encoding="utf-8")
        self.assertIn('"fevi12.github.io".equalsIgnoreCase(startHost)', source)
        self.assertIn("st.setJavaScriptEnabled(trustedDashboard)", source)
        self.assertIn("st.setDomStorageEnabled(trustedDashboard)", source)
        self.assertIn("WebSettings.MIXED_CONTENT_NEVER_ALLOW", source)
        self.assertIn('host.equalsIgnoreCase("google.com")', source)
        self.assertIn('host.toLowerCase(Locale.ROOT).endsWith(".google.com")', source)
        self.assertIn('"fevi12.github.io".equalsIgnoreCase(host)', source)
        self.assertIn("new Intent(Intent.ACTION_VIEW,uri)", source)
        self.assertIn("h.cancel()", source)

    def test_gods_eye_does_not_claim_to_scan_or_detect_nodes(self):
        source = (ROOT / "app/src/main/java/no/skynet/mobile/GodsEyeActivity.java").read_text(encoding="utf-8")
        resources = (ROOT / "app/src/main/res/values/strings.xml").read_text(encoding="utf-8")
        self.assertIn("VISUAL STATUS ONLY - NO SCANNING", source)
        self.assertIn("Lagrede nodeoppføringer", resources)
        self.assertNotIn("postDelayed", source)
        self.assertNotIn("LOCAL NETWORK RADAR", source)


if __name__ == "__main__":
    unittest.main()
