# SKYNET Audio + PDF Intelligence Pipeline

## Goal
Make locally stored PDFs and audio recordings searchable by SKYNET MIND, with traceable sources and explicit privacy boundaries. The phone remains the source of truth; original media is never moved or modified.

## Pipeline
1. Discover user-accessible storage for PDF and supported audio extensions.
2. Catalog local path, media type, extension, size and modification time in private SQLite.
3. Inspect text-based PDFs versus scanned PDFs; identify audio duration/codec when a local utility is available.
4. Extract PDF text page-by-page; use OCR for scanned pages only when required and resources permit.
5. Transcribe audio locally when a compatible speech-to-text engine is installed. Preserve timestamps and uncertainty.
6. Normalize into bounded passages with source path, page number or audio time range, extraction method and confidence.
7. Index approved passages in the private MIND knowledge database.
8. Retrieve short cited excerpts with document/page or audio time references.
9. Apply integrity checks: distinguish observed facts, source claims, interpretation and uncertainty.

## Local inventory tool
The utility at tools/skynet_media_catalog.py scans /storage/emulated/0 by default and accepts extra --root arguments. It reads filesystem metadata only. Its SQLite catalog is stored under ~/.skynet_private/ with restrictive permissions where Android permits.

Example:
    python tools/skynet_media_catalog.py
    python tools/skynet_media_catalog.py --root "$HOME"

It does not read media contents, copy files, calculate full-file hashes, transcribe, or upload. Permission-denied folders are counted as skipped, not falsely reported as scanned.

## Audio analysis rules
- Preserve timestamps and distinguish verbatim transcript from summary.
- Label turns Speaker 1/2 unless speakers explicitly identify themselves; do not infer identity from voice.
- Treat emotion, intent, credibility and personality as hypotheses, never facts derived from vocal tone alone.
- Do not profile people or infer sensitive traits from recordings.
- Keep original audio local; only explicitly approved, non-sensitive derived notes may be exported.

## PDF analysis rules
- Preserve page numbers and extraction provenance.
- Mark OCR output as OCR and retain uncertainty for poor scans.
- Treat document statements as source claims, not automatically verified facts.
- Keep personal, medical, legal, financial and other sensitive documents in the private local index.
- Never publish raw PDF text, filenames, paths, transcripts, credentials or private metadata to GitHub Pages.

## Resource and safety controls
- Inventory first; do not bulk-copy the library or process all files in one run.
- Check free storage, battery and thermal state before extraction or transcription.
- Process in small resumable batches and checkpoint after each batch.
- Preserve existing core.py, knowledge.db and source files; back up before schema changes.
- Never delete originals as part of indexing.
- No microphone/camera background capture. Recording or camera use must be visible and explicitly initiated.
- Dashboard may show counts, processing state and source references, but never private content or full local paths.

## Functional self-model
SKYNET may report configured identity, current mode, enabled modules, available knowledge sources, last successful indexing checkpoint and known limitations. This is a software self-model and audit state, not evidence of subjective consciousness or human feelings.

## Current status
This document defines the safe ingestion architecture. The inventory utility is implemented separately. Full PDF extraction, OCR, speech transcription and dashboard integration must be verified against the actual local MIND installation before being reported as active.
