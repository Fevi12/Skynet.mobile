# Local HIVE export and import

SKYNET now supports a local, user-driven export/import workflow for the Termux/Python HIVE SQLite store. This is **not** network synchronization and does not connect Android HIVE to Termux automatically.

## Export selected records

1. List sources and choose IDs:
   `python -m skynet_core.hive_cli sources`
2. Review each selected source locally.
3. Use a random per-install UUID (not an Android hardware ID):
   `python -c 'import uuid; print(uuid.uuid4())'`
4. Export only chosen IDs:
   `python -m skynet_core.hive_cli export --source-id SOURCE_ID --device-id DEVICE_UUID --out ~/skynet-selected-export.json --confirm-export`

The command refuses to overwrite an existing output file. The resulting JSON is limited to 1 MiB, 100 records, and 16 KiB UTF-8 per record. It contains selected text, title/type, source references, timestamps, and SHA-256 digests. Inspect the file before moving it.

## Import selected export

After reviewing the envelope and choosing a destination HIVE database:
`python -m skynet_core.hive_cli --db ~/destination-hive.db import-envelope ~/skynet-selected-export.json --confirm-import`

Import is transactional and copy-only. It verifies consent, strict fields, timestamp formats, size limits, and content hashes. Re-importing the same export ID is idempotent. Existing local records are not overwritten. Imported records retain source provenance in metadata.

## Boundaries

- This workflow currently supports Termux/Python HIVE exports only.
- Android HIVE and MIND are not automatically read or synchronized.
- No network transport or background service is enabled.
- Do not export secrets, credentials, private keys, sensitive personal data, or whole databases.
- A selected export is a plain-text file; protect it and delete it securely when no longer needed.
