# SKYNET HIVE/MIND Export Envelope v1

**Status:** data-format contract only. No automatic export, network transfer, or cross-device sync is implemented.

## Purpose

Provide a bounded, auditable format for records that a user deliberately selects for export from a local HIVE or MIND store. It is not a database backup format and does not authorize remote access.

## Envelope

The currently implemented Python exporter accepts only `termux-hive` as its source system and `hive-records` as its consent scope. Android HIVE and MIND are not yet supported by this implementation. The v1 JSON envelope contains:
- `schema_version`: exactly 1.
- `export_id`: random UUID unique to this export.
- `created_at`: RFC 3339 timestamp.
- `source`: `termux-hive` and a random installation UUID (not a hardware identifier).
- `consent`: explicit user selection flag and the narrow `hive-records` scope.
- `records`: 1–100 individually selected records, each with a random opaque record ID, random opaque source reference, SHA-256 digest, creation timestamp, and bounded plain-text content.

The JSON Schema in `schemas/knowledge-export-v1.schema.json` is the normative structural definition. An implementation must additionally validate UTF-8 byte length, each content digest, duplicate IDs, timestamp parsing, and all nested limits.

## Hard limits

- Maximum serialized envelope: 1 MiB.
- Maximum records: 100.
- Maximum record content: 16 KiB UTF-8 per record.
- Source references must match `hive-record:<record-id>` with a bounded identifier; arbitrary paths and URLs are rejected.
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


## Local export file permissions

The Python CLI creates a new export file exclusively (it refuses to overwrite an existing destination), applies owner-only permissions (`0600` on POSIX systems), flushes the completed file, and removes a partial destination if writing fails. Export files remain sensitive user data; do not place them in a public web root or commit them to Git.


## Review-before-import workflow

Use `python -m skynet_core.hive_cli inspect-envelope <file>` to validate an envelope and preview its export ID, source system, device ID, record count, and consent scope without displaying record text or changing the database. Only after reviewing that summary should the user run `import-envelope <file> --confirm-import`. The import command validates the full envelope again before writing any records.


## Export privacy and preview behavior

Portable record IDs and source references are independently generated random opaque identifiers; local source IDs are never serialized. Local HIVE source IDs are never serialized because a caller may have used a private filesystem path as an ID. The `inspect-envelope` command validates and previews an export without requiring a destination HIVE database. Invalid or unreadable files produce a bounded CLI error without printing document content or local paths. The export summary no longer prints the destination path.
