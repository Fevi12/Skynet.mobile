import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from skynet_core.pdf_import import import_folder


class PdfImportTests(unittest.TestCase):
    def test_folder_import_is_idempotent_and_preserves_page_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "pdfs"
            folder.mkdir()
            pdf = folder / "guide.pdf"
            raw = b"%PDF-1.4 test fixture"
            pdf.write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            fake_pages = [(1, "SKYNET HIVE private knowledge"), (3, "Page three source text")]
            with patch("skynet_core.pdf_import.extract_pdf", return_value=(digest, fake_pages)):
                first = import_folder(folder, root / "private" / "hive.db")
                second = import_folder(folder, root / "private" / "hive.db")
            self.assertEqual(first["pages_added"], 2)
            self.assertEqual(first["files_indexed"], 1)
            self.assertEqual(second["pages_added"], 0)
            self.assertEqual(second["pages_existing"], 2)
            self.assertEqual(second["files_skipped"], 1)

    def test_missing_folder_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                import_folder(Path(tmp) / "missing", Path(tmp) / "hive.db")


if __name__ == "__main__":
    unittest.main()
