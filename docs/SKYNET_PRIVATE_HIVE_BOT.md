# SKYNET private HIVE BOT — implementation boundary

## What this increment delivers
- A dedicated PDF question/search interface at `docs/hive-bot.html`.
- User-selected PDFs are parsed in the browser with PDF.js.
- Extracted page text is stored in browser IndexedDB, with document name and page number.
- Questions retrieve matching page excerpts and show source provenance.
- The original PDF files are not moved, modified, or uploaded.
- A JSON export is explicit and user initiated.

## Privacy boundary
GitHub Pages is a public static host. It is not a private server and must never contain the user's PDF files, extracted text, private index, credentials, or personal paths. The browser-local index stays in that browser profile. It does not automatically synchronize with Termux or Android.

## Next integration phase
1. Extend the existing Termux HIVE SQLite store with a read-only, authenticated question endpoint.
2. Bind that endpoint to loopback by default; enable LAN access only after explicit pairing, token rotation, and TLS/authentication configuration.
3. Add an Android HIVE PDF import path using Android's document picker and app-private storage.
4. Define a consent-based encrypted export/import envelope so the browser, Termux HIVE and Android HIVE can exchange selected records without exposing raw databases.
5. Add source-grounded answer generation. External model providers must remain opt-in because sending private excerpts to them is a data disclosure.
6. Add tests for PDF page provenance, duplicate imports, size limits, malformed PDFs, empty/scanned PDFs, and refusal when no source supports an answer.

## Known limitations
- The first browser implementation is extractive retrieval, not a locally hosted language model.
- Scanned/image-only PDF OCR is not included.
- IndexedDB is local to one browser profile and can be cleared by browser storage management.
- No private server or Android synchronization is claimed as complete by this increment.
- The Termux device must be identified before any device-side command is issued; preserve existing HIVE/MIND databases and source files.
