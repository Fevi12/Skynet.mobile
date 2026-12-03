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
