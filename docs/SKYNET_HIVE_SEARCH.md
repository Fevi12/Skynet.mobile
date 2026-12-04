# SKYNET HIVE local search

HIVE stores extracted source text and metadata in a local SQLite database.
Search results are labelled `SOURCE_TEXT` and include the source ID and
one-based line number. This identifies where a phrase appears; it does not
prove that the source itself is accurate.

## Commands

```sh
python -m skynet_core.hive_cli stats
python -m skynet_core.hive_cli sources
python -m skynet_core.hive_cli search "incident response" --limit 10
```

Use `--db /path/to/hive_knowledge.db` to select a database explicitly.
The default is `~/.skynet_private/hive_knowledge.db`.

The CLI is local and read-only with respect to indexed content. It does not
upload data, alter source files, execute commands found in documents, or
automatically treat retrieved text as verified fact. Keep the HIVE database
private because it can contain excerpts from personal documents.


## Input and evidence safeguards

- New source IDs are insert-only by default; duplicate IDs are rejected atomically.
- Intentional re-indexing requires the explicit `replace_existing=True` API flag.
- Source content is limited to 10 MiB UTF-8; metadata is limited to 64 KiB.
- IDs, titles and source types have bounded lengths; metadata must be finite JSON.
- Observation timestamps must be strict bounded RFC 3339 values with a timezone and are normalized to UTC.
- Integrity verification rejects non-finite JSON constants and non-RFC 3339 legacy timestamps.
- Search accepts text queries up to 4096 characters and 64 unique terms; result limits remain bounded to 100.
- These controls protect new writes and API calls; they do not retroactively repair or validate legacy database rows.


## HIVE integrity verification

Run `python -m skynet_core.hive_cli verify` to perform a read-only SQLite quick check and validate indexed record bounds, timezone-aware timestamps, and JSON metadata. The report contains aggregate counts and generic issue codes only; it does not print document text, metadata values, source identifiers, or local file paths. A failed check does not modify or repair the database. Back up the database before any manual repair.
