import base64
import tempfile
import unittest
from pathlib import Path

from skynet_core.hive_server import initialize_token, _read_token, MAX_PDF_BYTES, extract_pdf_pages


class HiveServerSecurityTests(unittest.TestCase):
    def test_token_is_created_once_and_readable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private" / "token"
            token = initialize_token(path)
            self.assertGreaterEqual(len(token), 40)
            self.assertEqual(_read_token(path), token)
            with self.assertRaises(FileExistsError):
                initialize_token(path)

    def test_token_missing_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError):
                _read_token(Path(tmp) / "missing")

    def test_invalid_pdf_header_rejected(self):
        with self.assertRaises(ValueError):
            extract_pdf_pages(b"not a pdf")

    def test_oversized_pdf_rejected_before_parser(self):
        with self.assertRaises(ValueError):
            extract_pdf_pages(b"%PDF-" + (b"x" * MAX_PDF_BYTES))

    def test_bad_base64_is_not_silently_accepted(self):
        with self.assertRaises(Exception):
            base64.b64decode("%%%not-base64%%%", validate=True)


if __name__ == "__main__":
    unittest.main()
