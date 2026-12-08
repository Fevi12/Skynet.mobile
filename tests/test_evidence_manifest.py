import tempfile
import unittest
from pathlib import Path
from skynet_core.evidence_manifest import EvidenceStore, hash_file

class EvidenceManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.source=self.root/"sample.txt"
        self.source.write_text("SKYNET evidence sample",encoding="utf-8")
        self.store=EvidenceStore(self.root/"manifest.sqlite3")
        self.addCleanup(self.store.close)

    def test_hash_and_record_do_not_modify_source(self):
        before=self.source.read_bytes()
        record=self.store.add_file(self.source,case_id="SKY-TRAINING",label="Sample",acquired_by="analyst")
        self.assertEqual(record["sha256"],hash_file(self.source)["sha256"])
        self.assertEqual(self.source.read_bytes(),before)
        self.assertNotIn("source_path",record)

    def test_verification_detects_changed_file(self):
        record=self.store.add_file(self.source,case_id="SKY-TRAINING",label="Sample",acquired_by="analyst")
        self.assertTrue(self.store.verify_file(record["evidence_id"],self.source)["matches"])
        self.source.write_text("changed",encoding="utf-8")
        self.assertFalse(self.store.verify_file(record["evidence_id"],self.source)["matches"])

    def test_rejects_symlink_and_oversized_file(self):
        link=self.root/"link.txt"
        try: link.symlink_to(self.source)
        except (OSError,NotImplementedError): self.skipTest("symlinks unavailable")
        with self.assertRaises(ValueError): hash_file(link)
        with self.assertRaises(ValueError): hash_file(self.source,max_bytes=2)

    def test_requires_case_and_acquisition_provenance(self):
        with self.assertRaises(ValueError):
            self.store.add_file(self.source,case_id="",label="x",acquired_by="analyst")
        with self.assertRaises(ValueError):
            self.store.add_file(self.source,case_id="SKY-X",label="x",acquired_by="")

    def test_case_filter_and_limit(self):
        self.store.add_file(self.source,case_id="SKY-A",label="A",acquired_by="analyst")
        self.assertEqual(len(self.store.list_evidence(case_id="SKY-A")),1)
        with self.assertRaises(ValueError): self.store.list_evidence(limit=0)

if __name__=="__main__": unittest.main()
