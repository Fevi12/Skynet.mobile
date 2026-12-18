import json
import tempfile
import unittest
from pathlib import Path

from skynet_core.dfir_evidence import create_manifest, sha256_file, verify_manifest


class DfirEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.evidence = self.root / "sample.bin"
        self.evidence.write_bytes(b"authorized training evidence\x00\x01")
        self.manifest = self.root / "case.json"

    def create(self):
        return create_manifest(self.evidence, self.manifest,
                               case_id="LAB-001", examiner="Analyst",
                               notes="Synthetic training fixture")

    def test_hash_and_manifest_round_trip(self):
        record = self.create()
        digest, size = sha256_file(self.evidence)
        self.assertEqual(record["sha256"], digest)
        self.assertEqual(record["size_bytes"], size)
        result = verify_manifest(self.manifest, self.evidence)
        self.assertTrue(result["valid"])
        self.assertTrue(result["evidence_matches"])

    def test_detects_manifest_tampering(self):
        self.create()
        data = json.loads(self.manifest.read_text())
        data["records"][0]["examiner"] = "Changed"
        self.manifest.write_text(json.dumps(data))
        self.assertFalse(verify_manifest(self.manifest)["valid"])

    def test_detects_evidence_change(self):
        self.create()
        self.evidence.write_bytes(b"changed")
        result = verify_manifest(self.manifest, self.evidence)
        self.assertTrue(result["valid"])
        self.assertFalse(result["evidence_matches"])

    def test_refuses_manifest_overwrite(self):
        self.create()
        with self.assertRaises(FileExistsError):
            self.create()

    def test_rejects_directory_and_symlink(self):
        with self.assertRaises(ValueError):
            sha256_file(self.root)
        link = self.root / "link.bin"
        try:
            link.symlink_to(self.evidence)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with self.assertRaises(ValueError):
            sha256_file(link)

    def test_rejects_missing_case_or_examiner(self):
        with self.assertRaises(ValueError):
            create_manifest(self.evidence, self.manifest, case_id=" ", examiner="Analyst")
        with self.assertRaises(ValueError):
            create_manifest(self.evidence, self.manifest, case_id="LAB", examiner=" ")


if __name__ == "__main__":
    unittest.main()
