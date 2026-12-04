"""Command-line search and consent-bound local export/import for SKYNET HIVE."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import uuid

from skynet_core.hive import HiveKnowledgeBase
from skynet_core.knowledge_export import create_hive_export, import_hive_export, validate_envelope


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict:
    """Reject duplicate JSON keys instead of silently accepting the last value."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _load_envelope(path: str, parser: argparse.ArgumentParser) -> dict:
    try:
        envelope_path = Path(path).expanduser()
        raw = envelope_path.read_bytes()
        if len(raw) > 1024 * 1024:
            parser.error("envelope exceeds 1 MiB")
        return validate_envelope(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_json_object))
    except (OSError, UnicodeError, ValueError, TypeError):
        parser.error("envelope could not be read or failed validation")
    raise AssertionError("argparse.error must exit")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(Path.home() / ".skynet_private" / "hive_knowledge.db"),
                        help="Local HIVE SQLite database")
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search", help="Search indexed source text")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    commands.add_parser("sources", help="List indexed source titles and types")
    commands.add_parser("stats", help="Show local source counts")
    commands.add_parser("verify", help="Check local HIVE database integrity and record bounds")
    export = commands.add_parser("export", help="Export selected HIVE records to a local JSON file")
    export.add_argument("--source-id", action="append", required=True, help="Explicit source ID; repeat for multiple records")
    export.add_argument("--device-id", required=True, help="Random installation UUID (not a hardware identifier)")
    export.add_argument("--out", required=True, help="Destination JSON file")
    export.add_argument("--confirm-export", action="store_true", help="Confirm that selected content may be written to this file")
    inspect = commands.add_parser("inspect-envelope", help="Validate and preview a HIVE export without importing it")
    inspect.add_argument("envelope", help="Path to a local JSON envelope")
    imp = commands.add_parser("import-envelope", help="Import a reviewed local HIVE JSON envelope as a copy")
    imp.add_argument("envelope", help="Path to a reviewed JSON envelope")
    imp.add_argument("--confirm-import", action="store_true", help="Confirm the displayed source and record count")
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "search" and not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")
    if args.command == "export" and not args.confirm_export:
        parser.error("export requires --confirm-export after reviewing the selected records")
    if args.command == "import-envelope" and not args.confirm_import:
        parser.error("import requires --confirm-import after reviewing the envelope")

    envelope = None
    if args.command in {"inspect-envelope", "import-envelope"}:
        envelope = _load_envelope(args.envelope, parser)
        summary = {
            "export_id": envelope["export_id"],
            "source_system": envelope["source"]["system"],
            "source_device_id": envelope["source"]["device_id"],
            "record_count": len(envelope["records"]),
            "scope": envelope["consent"]["scope"],
            "content_included": True,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        if args.command == "inspect-envelope":
            return 0

    db_path = Path(args.db).expanduser()
    if not db_path.is_file():
        print("HIVE database not found. Index local documents first.")
        return 2

    with HiveKnowledgeBase(db_path) as hive:
        if args.command == "verify":
            report = hive.verify()
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report["status"] == "ok" else 1

        if args.command == "search":
            hits = hive.search(args.query, limit=args.limit)
            if not hits:
                print("No matching source lines.")
                return 0
            for hit in hits:
                print(f"[{hit['evidence_class']}] {hit['title']} | line {hit['line']} | score {hit['score']}")
                print("  " + hit["excerpt"])
                print(f"  source_id={hit['source_id']}")
            return 0

        sources = hive.list_sources()
        if args.command == "sources":
            if not sources:
                print("HIVE contains no indexed sources.")
            for source in sources:
                print(f"{source['title']} | {source['source_type']} | {source['source_id']}")
            return 0

        if args.command == "stats":
            counts: dict[str, int] = {}
            for source in sources:
                counts[source["source_type"]] = counts.get(source["source_type"], 0) + 1
            print(json.dumps({"database": "local", "source_count": len(sources),
                              "by_type": counts}, ensure_ascii=False, indent=2))
            return 0

        if args.command == "export":
            envelope = create_hive_export(hive, args.source_id, args.device_id, consent_confirmed=True)
            destination = Path(args.out).expanduser()
            destination.parent.mkdir(parents=True, exist_ok=True)
            encoded = json.dumps(envelope, ensure_ascii=False, indent=2) + "\n"
            if len(encoded.encode("utf-8")) > 1024 * 1024:
                parser.error("export exceeds 1 MiB")
            # Exported knowledge can contain private material: create it with
            # owner-only permissions and never overwrite an existing destination.
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
            if hasattr(os, "O_BINARY"):
                flags |= os.O_BINARY
            file_descriptor = os.open(destination, flags, 0o600)
            try:
                with os.fdopen(file_descriptor, "w", encoding="utf-8") as handle:
                    handle.write(encoded)
                    handle.flush()
                    os.fsync(handle.fileno())
                if hasattr(os, "chmod"):
                    os.chmod(destination, 0o600)
            except Exception:
                try:
                    os.close(file_descriptor)
                except OSError:
                    pass
                try:
                    destination.unlink()
                except OSError:
                    pass
                raise
            print(json.dumps({"status": "exported", "records": len(envelope["records"]),
                              "export_id": envelope["export_id"]},
                             ensure_ascii=False))
            return 0

        if args.command == "import-envelope":
            result = import_hive_export(hive, envelope, consent_confirmed=True)
            print(json.dumps(result, ensure_ascii=False))
            return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
