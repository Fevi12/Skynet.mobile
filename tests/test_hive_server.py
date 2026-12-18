import base64
import json
import tempfile
import threading
import unittest
from unittest.mock import patch
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from skynet_core.hive import HiveKnowledgeBase
from skynet_core.hive_server import (
    initialize_token, _read_token, MAX_PDF_BYTES, extract_pdf_pages,
    Handler, HiveHTTPServer,
)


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

    def test_api_requires_token_and_returns_source_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "hive.db"
            with HiveKnowledgeBase(db) as hive:
                hive.add_document("manual:1", "Manual.pdf", "HIVE stores private knowledge.\nUse source citations.")
            server = HiveHTTPServer(
                ("127.0.0.1", 0), Handler, token="t" * 60,
                db_path=db, allowed_origins={"https://fevi12.github.io"},
            )
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = "http://127.0.0.1:" + str(server.server_address[1])
                unauth = Request(base + "/api/sources", data=b"{}", headers={"Content-Type": "application/json"}, method="POST")
                with self.assertRaises(HTTPError) as caught:
                    urlopen(unauth, timeout=3)
                self.assertEqual(caught.exception.code, 401)

                payload = json.dumps({"question": "private knowledge"}).encode()
                request = Request(
                    base + "/api/ask", data=payload,
                    headers={"Content-Type": "application/json", "Authorization": "Bearer " + "t" * 60},
                    method="POST",
                )
                with urlopen(request, timeout=3) as response:
                    result = json.loads(response.read().decode())
                self.assertTrue(result["grounded"])
                self.assertEqual(result["evidence"][0]["title"], "Manual.pdf")
                self.assertEqual(result["evidence"][0]["source_id"], "manual:1")
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_private_network_preflight_is_limited_to_allowlisted_origin(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = HiveHTTPServer(
                ("127.0.0.1", 0), Handler, token="t" * 60,
                db_path=Path(tmp) / "hive.db",
                allowed_origins={"https://fevi12.github.io"},
            )
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = "http://127.0.0.1:" + str(server.server_address[1])
                request = Request(base + "/api/sources", method="OPTIONS", headers={
                    "Origin": "https://fevi12.github.io",
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Private-Network": "true",
                })
                with urlopen(request, timeout=3) as response:
                    self.assertEqual(response.status, 204)
                    self.assertEqual(response.read(), b"")
                    self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), "https://fevi12.github.io")
                    self.assertEqual(response.headers.get("Access-Control-Allow-Private-Network"), "true")
                denied = Request(base + "/api/sources", method="OPTIONS", headers={
                    "Origin": "https://attacker.invalid",
                    "Access-Control-Request-Method": "POST",
                })
                with self.assertRaises(HTTPError) as caught:
                    urlopen(denied, timeout=3)
                self.assertEqual(caught.exception.code, 403)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_ai_compare_requires_explicit_consent(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = HiveHTTPServer(
                ("127.0.0.1", 0), Handler, token="t" * 60,
                db_path=Path(tmp) / "hive.db", allowed_origins=set(),
            )
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = "http://127.0.0.1:" + str(server.server_address[1])
                payload = json.dumps({"question": "status"}).encode()
                request = Request(
                    base + "/api/ai/compare", data=payload,
                    headers={"Content-Type": "application/json", "Authorization": "Bearer " + "t" * 60},
                    method="POST",
                )
                with patch("skynet_core.hive_server.compare_providers") as mocked:
                    with self.assertRaises(HTTPError) as caught:
                        urlopen(request, timeout=3)
                    self.assertEqual(caught.exception.code, 403)
                    mocked.assert_not_called()
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_ai_compare_returns_independent_provider_results_after_consent(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = HiveHTTPServer(
                ("127.0.0.1", 0), Handler, token="t" * 60,
                db_path=Path(tmp) / "hive.db", allowed_origins=set(),
            )
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = "http://127.0.0.1:" + str(server.server_address[1])
                payload = json.dumps({
                    "question": "Gi meg status", "share_with_providers": True,
                }).encode()
                request = Request(
                    base + "/api/ai/compare", data=payload,
                    headers={"Content-Type": "application/json", "Authorization": "Bearer " + "t" * 60},
                    method="POST",
                )
                expected = {
                    "gemini": {"provider": "gemini", "text": "Gemini OK"},
                    "openai": {"provider": "openai", "text": "OpenAI OK"},
                }
                with patch("skynet_core.hive_server.compare_providers", return_value=expected) as mocked:
                    with urlopen(request, timeout=3) as response:
                        result = json.loads(response.read().decode())
                self.assertEqual(result["status"], "completed")
                self.assertEqual(result["providers"], expected)
                self.assertFalse(result["hive_context_shared"])
                mocked.assert_called_once()
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
