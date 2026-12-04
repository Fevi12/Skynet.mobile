# SKYNET HIVE/MIND Export Envelope v1

**Status:** data-format contract only. No automatic export, network transfer, or cross-device sync is implemented.

## Purpose

Provide a bounded, auditable format for records that a user deliberately selects for export from a local HIVE or MIND store. It is not a database backup format and does not authorize remote access.

## Envelope

The v1 JSON envelope contains:
- `schema_version`: exactly 1.
- `export_id`: random UUID unique to this export.
- `created_at`: RFC 3339 timestamp.
- `source`: source system (`android-hive`, `termux-hive`, or `mind`) and random device ID.
- `consent`: explicit user selection flag and one narrow scope (`hive-records` or `mind-records`).
- `records`: 1–100 individually selected records, each with a stable source record ID, source reference, SHA-256 digest, creation timestamp, and bounded plain-text content.

The JSON Schema in `schemas/knowledge-export-v1.schema.json` is the normative structural definition. An implementation must additionally validate UTF-8 byte length, each content digest, duplicate IDs, timestamp parsing, and all nested limits.

## Hard limits

- Maximum serialized envelope: 1 MiB.
- Maximum records: 100.
- Maximum record content: 16 KiB UTF-8 per record.
- Maximum source reference: 256 characters; it must not be an absolute filesystem path or URL containing credentials.
- No binary attachments, PDF bytes, audio bytes, transcripts, API keys, private keys, cookies, device hardware identifiers, or arbitrary file paths.
- The schema is not permission to export sensitive information. The user must review selected content before export.

## Import behavior

1. Parse with strict size and schema limits; reject unknown properties.
2. Verify consent, source metadata, record count, UTF-8 byte limits, and SHA-256 for every record.
3. Show the destination, source, record count, and scope before import.
4. Import as a copy into a separate local store; never overwrite originals or merge whole SQLite databases.
5. Treat duplicate `export_id` and record IDs idempotently; surface conflicts instead of silently replacing content.
6. Record provenance and import time. Preserve source references and hashes.
7. On cancellation, validation error, or low storage, leave the destination unchanged (transactional import).

## Security boundary

The envelope may be moved by a user-controlled local file workflow. Network transport remains disabled until the device-pairing protocol is implemented and passes its enablement gate. Pairing identity does not grant data scope; each export/import remains explicit and reviewable.
