import contextlib
import io
import tempfile
import unittest
import uuid
from pathlib import Path

from skynet_core.hive import HiveKnowledgeBase
from skynet_core.hive_cli import run


class HiveExportCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "hive.db"
        with HiveKnowledgeBase(self.db) as hive:
            hive.add_document("cli-source", "CLI note", "A selected local record",
                              observed_at="2026-12-04T10:00:00+00:00")
        self.device_id = str(uuid.uuid4())

    def test_export_requires_confirmation(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                run(["--db", str(self.db), "export", "--source-id", "cli-source",
                     "--device-id", self.device_id, "--out", str(Path(self.tmp.name) / "x.json")])
        self.assertEqual(error.exception.code, 2)

    def test_inspect_rejects_duplicate_json_keys(self):
        envelope_path = Path(self.tmp.name) / "duplicate.json"
        envelope_path.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                run(["inspect-envelope", str(envelope_path)])
        self.assertEqual(error.exception.code, 2)

    def test_export_import_cli_round_trip(self):
        envelope_path = Path(self.tmp.name) / "selected.json"
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = run(["--db", str(self.db), "export", "--source-id", "cli-source",
                          "--device-id", self.device_id, "--out", str(envelope_path),
                          "--confirm-export"])
        self.assertEqual(result, 0)
        self.assertTrue(envelope_path.is_file())
        destination = Path(self.tmp.name) / "destination.db"
        with HiveKnowledgeBase(destination) as hive:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = run(["--db", str(destination), "import-envelope", str(envelope_path),
                              "--confirm-import"])
            self.assertEqual(result, 0)
            self.assertEqual(len(hive.list_sources()), 1)


if __name__ == "__main__":
    unittest.main()
