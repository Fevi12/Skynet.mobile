"""Command-line search and inspection for the local SKYNET HIVE database.

This tool operates only on the explicitly selected local SQLite database.
It never contacts a network service or modifies source media.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from skynet_core.hive import HiveKnowledgeBase


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db",
        default=str(Path.home() / ".skynet_private" / "hive_knowledge.db"),
        help="Local HIVE SQLite database",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search", help="Search indexed source text")
    search.add_argument("query", help="Words or phrase to search")
    search.add_argument("--limit", type=int, default=10)
    commands.add_parser("sources", help="List indexed source titles and types")
    commands.add_parser("stats", help="Show local source counts")
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "search" and not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")

    db_path = Path(args.db).expanduser()
    if not db_path.is_file():
        print("HIVE database not found. Index local documents first.")
        return 2

    with HiveKnowledgeBase(db_path) as hive:
        if args.command == "search":
            hits = hive.search(args.query, limit=args.limit)
            if not hits:
                print("No matching source lines.")
                return 0
            for hit in hits:
                print(
                    f"[{hit['evidence_class']}] {hit['title']} "
                    f"| line {hit['line']} | score {hit['score']}"
                )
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
            print(json.dumps({
                "database": "local",
                "source_count": len(sources),
                "by_type": counts,
            }, ensure_ascii=False, indent=2))
            return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
