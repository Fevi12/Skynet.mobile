# SKYNET Android HIVE

## What it does
The Android app includes a local text knowledge base at **SKYNET HIVE // ANDROID**.
Open it from the SKYNET home screen, choose text or Markdown files through Android's
Storage Access Framework, then search imported content by matching line.

## Import limits
- User must select the files; no broad storage scan or background access.
- Up to 8 files per import.
- Maximum 512 KiB per file.
- Accepted filename extensions: .txt, .md, .markdown.
- Source filename and line number are shown with each search hit.
- A SHA-256 content-derived ID prevents duplicate copies of the same named content.
- The imported text is stored in the app-private SQLite database.

## Separation and privacy
- Android HIVE uses `skynet_hive_android.db` in the app's private data directory.
- It is intentionally separate from the Termux HIVE database. Android app sandboxing
  prevents silent access to Termux's private files.
- The importer reads only files explicitly selected through Android's document picker.
- Original files are not moved, deleted, or modified.
- Imported text stays on the device unless the user explicitly exports or otherwise
  shares it through a separate feature.
- Android HIVE currently imports text/Markdown only. It does not parse PDFs or audio.
  Use the bounded Termux media/PDF pipeline for PDFs; audio is catalog-only.

## Search semantics
Search is literal, case-insensitive substring matching, limited to 50 matching lines.
Results preserve the imported filename and one-based source line number. This is a
small local retrieval tool, not a semantic language model or a claim that source text
has been independently verified.

## Known limitations
- No automatic synchronization with Termux HIVE, browser HIVE, or MIND.
- No OCR, PDF extraction, audio transcription, or embedding/vector search in this
  Android screen.
- No background indexing or microphone access.
