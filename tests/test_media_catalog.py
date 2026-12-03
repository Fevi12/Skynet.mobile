import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "skynet_media_catalog.py"


class MediaCatalogTests(unittest.TestCase):
    """Ensure the catalog stores metadata only and avoids symlink traversal."""
    def test_catalog_indexes_metadata_only_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "media"
            root.mkdir()
            (root / "manual.pdf").write_bytes(b"%PDF-1.4 private document bytes")
            (root / "voice.m4a").write_bytes(b"private audio bytes")
            (root / "ordinary.txt").write_text("not media", encoding="utf-8")
            database = Path(tmp) / "private" / "catalog.sqlite3"

            command = [
                sys.executable, str(SCRIPT),
                "--root", str(root),
                "--database", str(database),
            ]
            first = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(first.returncode, 0, first.stderr)
            second = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(second.returncode, 0, second.stderr)

            with sqlite3.connect(database) as con:
                rows = con.execute(
                    "SELECT kind, extension, size_bytes FROM media_files ORDER BY kind"
                ).fetchall()
                columns = {
                    row[1] for row in con.execute("PRAGMA table_info(media_files)")
                }

            self.assertEqual(len(rows), 2)
            self.assertEqual({row[0] for row in rows}, {"audio", "pdf"})
            self.assertNotIn("content", columns)
            self.assertNotIn("transcript", columns)
            self.assertIn("No media contents were read", second.stdout)

    def test_catalog_does_not_follow_symlinked_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "media"
            root.mkdir()
            actual = root / "actual.pdf"
            actual.write_bytes(b"")
            alias = root / "alias.pdf"
            try:
                alias.symlink_to(actual)
            except (OSError, NotImplementedError):
                self.skipTest("Symlinks unavailable on this platform")
            database = Path(tmp) / "catalog.sqlite3"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--root", str(root), "--database", str(database)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            with sqlite3.connect(database) as con:
                count = con.execute("SELECT COUNT(*) FROM media_files").fetchone()[0]
            self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
