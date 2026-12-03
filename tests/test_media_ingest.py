import tempfile
import unittest
from pathlib import Path

from skynet_core.media_ingest import (
    AUDIO_EXTENSIONS, PDF_EXTENSIONS, iter_media, source_id_for,
)


class MediaIngestTests(unittest.TestCase):
    def test_known_extensions(self):
        self.assertIn(".pdf", PDF_EXTENSIONS)
        self.assertIn(".mp3", AUDIO_EXTENSIONS)
        self.assertIn(".m4a", AUDIO_EXTENSIONS)

    def test_iter_media_finds_pdf_and_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "paper.PDF").write_bytes(b"")
            (root / "recording.m4a").write_bytes(b"")
            (root / "notes.txt").write_text("not media")
            found = {p.name for p in iter_media([root])}
            self.assertEqual(found, {"paper.PDF", "recording.m4a"})

    def test_source_id_is_stable_for_same_file_metadata(self):
        p = Path("/tmp/sample.pdf")
        self.assertEqual(source_id_for(p, 123, 456), source_id_for(p, 123, 456))
        self.assertNotEqual(source_id_for(p, 123, 456), source_id_for(p, 124, 456))


if __name__ == "__main__":
    unittest.main()
