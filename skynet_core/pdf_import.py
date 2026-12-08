"""Bulk import local PDF files into the private SKYNET HIVE SQLite store.

Original PDFs are read-only. Each text-bearing page is stored separately with
its document title, page number, and SHA-256 digest for provenance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from skynet_core.hive import HiveKnowledgeBase

MAX_PDF_BYTES = 40 * 1024 * 1024
MAX_PDF_PAGES = 2500
MAX_EXTRACTED_CHARS = 50 * 1024 * 1024


def extract_pdf(path: Path) -> tuple[str, list[tuple[int, str]]]:
    if not path.is_file() or path.is_symlink():
        raise ValueError("not_a_regular_pdf")
    size = path.stat().st_size
    if size < 8 or size > MAX_PDF_BYTES:
        raise ValueError("pdf_size_out_of_bounds")
    raw = path.read_bytes()
    if not raw.startswith(b"%PDF-"):
        raise ValueError("invalid_pdf_header")
    digest = hashlib.sha256(raw).hexdigest()
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("pypdf is missing; install it with python -m pip install pypdf") from exc
    try:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            raise ValueError("encrypted_pdf")
        if len(reader.pages) > MAX_PDF_PAGES:
            raise ValueError("pdf_page_limit_exceeded")
        pages: list[tuple[int, str]] = []
        total_chars = 0
        for number, page in enumerate(reader.pages, 1):
            text = (page.extract_text() or "").strip()
            total_chars += len(text)
            if total_chars > MAX_EXTRACTED_CHARS:
                raise ValueError("extracted_text_limit_exceeded")
            if text:
                pages.append((number, text))
        if not pages:
            raise ValueError("no_selectable_text_ocr_required")
        return digest, pages
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("pdf_parse_failed") from exc


def import_folder(folder: Path, db_path: Path, recursive: bool = False) -> dict[str, Any]:
    if not folder.is_dir():
        raise ValueError("PDF folder does not exist")
    candidates = folder.rglob("*.pdf") if recursive else folder.glob("*.pdf")
    paths = sorted((p for p in candidates if p.is_file() and not p.is_symlink()),
                   key=lambda p: p.name.casefold())
    summary: dict[str, Any] = {
        "status": "ok", "files_seen": len(paths), "files_indexed": 0,
        "files_skipped": 0, "pages_added": 0, "pages_existing": 0,
        "issues": [],
    }
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with HiveKnowledgeBase(db_path) as hive:
        for path in paths:
            try:
                digest, pages = extract_pdf(path)
                added_for_file = 0
                title = path.name[:200]
                for page_number, text in pages:
                    source_id = f"pdf:{digest[:48]}:{page_number}"
                    if hive.get_source(source_id) is not None:
                        summary["pages_existing"] += 1
                        continue
                    hive.add_document(
                        source_id=source_id,
                        title=title,
                        content=text,
                        source_type="pdf_page",
                        metadata={"sha256": digest, "page": page_number, "format": "pdf"},
                    )
                    summary["pages_added"] += 1
                    added_for_file += 1
                if added_for_file:
                    summary["files_indexed"] += 1
                else:
                    summary["files_skipped"] += 1
            except (OSError, ValueError, RuntimeError) as exc:
                summary["files_skipped"] += 1
                summary["issues"].append({"file": path.name[:200], "reason": str(exc)[:120]})
    if summary["issues"]:
        summary["status"] = "partial"
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder containing the PDF files")
    parser.add_argument("--db", type=Path,
                        default=Path.home() / ".skynet_private" / "hive_knowledge.db")
    parser.add_argument("--recursive", action="store_true",
                        help="Also inspect PDF files in subfolders")
    return parser


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = import_folder(args.folder.expanduser(), args.db.expanduser(), args.recursive)
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(run())
