# SKYNET Unified 3.3 — Local Media Intelligence

## Delivered in this branch

- `skynet_core/media_ingest.py` discovers PDFs and common audio formats.
- Inventory mode is the default and does not read document or recording contents.
- Explicit `--ingest-pdfs` mode extracts text from a small bounded batch using optional `pypdf`, preserves page markers, and stores it in the existing HIVE source schema.
- Audio files are discovered and counted only. Audio transcription is not yet implemented.
- Media inventory and ingestion tests cover extension discovery and stable source identifiers.

## Android / Termux use

First ensure Termux has Android shared-storage permission:

```sh
termux-setup-storage
```

Run inventory only:

```sh
python -m skynet_core.media_ingest
```

To scan one selected folder:

```sh
python -m skynet_core.media_ingest --root "$HOME/storage/shared/Download"
```

PDF extraction requires `pypdf` to be installed and is deliberately opt-in:

```sh
python -m pip install pypdf
python -m skynet_core.media_ingest --ingest-pdfs --max-files 2 --max-file-mb 10
```

The default database is `~/.skynet_private/hive_knowledge.db`. Set `--db` to use a different private database path. The first run is limited to two PDFs, each at most 10 MB. The hard limits are 20 files and 50 MB per PDF. Encrypted files, oversized files and scanned PDFs without extractable text are skipped with a reason. OCR is not silently attempted.

## Audio status

Supported audio extensions are catalogued, but this release does not decode or transcribe audio. A future transcription adapter must use a model already present on the device, require explicit opt-in, preserve timestamps and confidence, and avoid automatic model downloads. Voice recordings may contain sensitive personal information and must remain local unless the user explicitly approves otherwise.

## Data handling

- Original files are read-only inputs and are never moved or deleted.
- No content is uploaded to GitHub or the web dashboard.
- Local HIVE records retain source filename, local path, page count and extraction method for traceability.
- Keep the HIVE database in app-private or Termux-private storage; do not commit it.
- Large libraries must be processed in small resumable batches. Inventory counts are not proof that every protected Android folder was accessible.

## Evidence and interpretation

Extracted PDF text is source material, not verified truth. HIVE search results are evidence pointers, not independent fact checks. SKYNET must distinguish source text, observed measurements, assessment, hypothesis and unknown information.

## Current implementation boundary

| Capability | Status |
|---|---|
| PDF/audio file discovery | Implemented |
| Local-only PDF text extraction | Implemented, opt-in, bounded |
| HIVE storage with page markers | Implemented |
| OCR for scanned PDFs | Not implemented |
| Audio transcription | Not implemented |
| Audio semantic analysis | Not implemented |
| Live God's Eye integration | Not yet connected |
| Cross-device media sync | Not implemented |

The module registry records this module as `foundation`; it must not be reported as a complete audio/PDF intelligence system yet.
