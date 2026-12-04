"""Controlled local PDF ingestion into SKYNET HIVE.

Inventory is the default. Content extraction requires --ingest-pdfs and is
bounded by --max-files and --max-file-mb. Audio is catalogued, never
transcribed by this module. Nothing is uploaded or moved.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sqlite3
from pathlib import Path
from typing import Iterable

from skynet_core.hive import HiveKnowledgeBase

PDF_EXTENSIONS = {".pdf"}
AUDIO_EXTENSIONS = {
    ".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus",
    ".amr", ".3gp", ".wma", ".aiff", ".aif", ".alac", ".caf",
    ".mid", ".midi",
}


def iter_media(roots: Iterable[Path]):
    """Yield readable PDF/audio paths without following directory symlinks."""
    for root in roots:
        if not root.exists():
            continue
        if root.is_file():
            candidates = (root,)
        else:
            def walk_error(_error):
                return None
            def ordered_files():
                for base, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
                    dirs.sort()
                    files.sort()
                    for name in files:
                        yield Path(base) / name
            candidates = ordered_files()
        for path in candidates:
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                suffix = path.suffix.lower()
                if suffix in PDF_EXTENSIONS or suffix in AUDIO_EXTENSIONS:
                    yield path
            except OSError:
                continue


def source_id_for(path: Path, size: int, mtime_ns: int) -> str:
    token = f"{path.resolve()}\0{size}\0{mtime_ns}".encode("utf-8", "surrogatepass")
    return "media-" + hashlib.sha256(token).hexdigest()[:24]


def extract_pdf(path: Path, max_file_mb: int) -> tuple[str, int]:
    """Extract page-labelled text using pypdf; no OCR or network fallback."""
    size = path.stat().st_size
    if size > max_file_mb * 1024 * 1024:
        raise ValueError(f"file exceeds {max_file_mb} MB limit")
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("pypdf is not installed; install it before PDF ingestion") from exc

    reader = PdfReader(str(path), strict=False)
    if reader.is_encrypted:
        raise ValueError("encrypted PDF skipped")
    pages = []
    for index, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(f"[PAGE {index}]\n{text}")
    if not pages:
        raise ValueError("no extractable text; scanned PDFs need a separate OCR step")
    return "\n\n".join(pages), len(reader.pages)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", default=[],
                        help="Folder or file to inspect; repeatable")
    parser.add_argument("--db", default=str(Path.home()/".skynet_private"/"hive_knowledge.db"))
    parser.add_argument("--ingest-pdfs", action="store_true",
                        help="Explicitly extract and index bounded PDF text")
    parser.add_argument("--max-files", type=int, default=2,
                        help="Maximum PDFs to ingest per run (default: 2)")
    parser.add_argument("--max-file-mb", type=int, default=10,
                        help="Skip PDFs larger than this (default: 10 MB)")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.max_files < 1 or args.max_files > 20:
        parser.error("--max-files must be between 1 and 20")
    if args.max_file_mb < 1 or args.max_file_mb > 50:
        parser.error("--max-file-mb must be between 1 and 50")

    defaults = [Path("/storage/emulated/0"), Path.home()]
    roots = list(dict.fromkeys(p.expanduser() for p in (args.root or defaults)))
    counts = {"pdf": 0, "audio": 0, "indexed": 0, "skipped": 0}
    pdf_queue = []

    for path in iter_media(roots):
        try:
            if path.suffix.lower() == ".pdf":
                counts["pdf"] += 1
                if args.ingest_pdfs and len(pdf_queue) < args.max_files:
                    pdf_queue.append(path)
            else:
                counts["audio"] += 1
        except OSError:
            counts["skipped"] += 1

    print("SKYNET HIVE MEDIA SCAN")
    print("Mode:", "BOUNDED PDF INGESTION" if args.ingest_pdfs else "INVENTORY ONLY")
    print("PDFs found:", counts["pdf"])
    print("Audio files found:", counts["audio"])
    print("Audio content/transcription: NOT PROCESSED")

    if args.ingest_pdfs and pdf_queue:
        db_path = Path(args.db).expanduser()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(db_path.parent, 0o700)
        except OSError:
            pass
        with HiveKnowledgeBase(db_path) as hive:
            for path in pdf_queue:
                try:
                    stat = path.stat()
                    content, page_count = extract_pdf(path, args.max_file_mb)
                    sid = source_id_for(path, stat.st_size, stat.st_mtime_ns)
                    if hive.get_source(sid) is not None:
                        print("ALREADY INDEXED:", path.name, "| unchanged file metadata")
                        continue
                    result = hive.add_document(
                        source_id=sid,
                        title=path.name,
                        content=content,
                        source_type="pdf",
                        metadata={
                            "local_only": True,
                            "page_count": page_count,
                            "file_size_bytes": stat.st_size,
                            "source_path": str(path),
                            "extraction": "pypdf-text",
                        },
                    )
                    counts["indexed"] += 1
                    print("INDEXED:", result["title"], "| pages:", page_count)
                except Exception as exc:
                    counts["skipped"] += 1
                    print("SKIPPED:", path.name, "|", str(exc)[:180])
        try:
            os.chmod(db_path, 0o600)
        except OSError:
            pass

    print("PDFs indexed:", counts["indexed"])
    print("Files skipped:", counts["skipped"])
    if not args.ingest_pdfs:
        print("No document contents read. Use --ingest-pdfs to opt in to bounded PDF extraction.")
    print("Original files were not changed, moved, or uploaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
