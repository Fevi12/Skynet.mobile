"""Local command-line interface for the SKYNET defensive indicator notebook."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys

from skynet_core.threat_intel import ThreatIntelStore

def default_database() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")).expanduser()
    return base / "skynet" / "threat_intel.sqlite3"

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=default_database())
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="add a reviewed indicator with source provenance")
    add.add_argument("--type", required=True, choices=("ipv4","ipv6","domain","sha256"))
    add.add_argument("--value", required=True)
    add.add_argument("--source", required=True)
    add.add_argument("--confidence", type=int, default=50)
    add.add_argument("--tlp", choices=("clear","green","amber","amber+strict","red"), default="amber")
    add.add_argument("--first-seen")
    add.add_argument("--expires-at")
    add.add_argument("--note", default="")
    search = commands.add_parser("search", help="search local indicators")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=50)
    commands.add_parser("stats", help="show local indicator counts")
    args = parser.parse_args(argv)
    args.db = args.db.expanduser()
    args.db.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with ThreatIntelStore(args.db) as store:
        try:
            if args.command == "add":
                result = store.add(args.type,args.value,source=args.source,
                    confidence=args.confidence,tlp=args.tlp,first_seen=args.first_seen,
                    expires_at=args.expires_at,note=args.note)
            elif args.command == "search":
                result = store.search(args.query,limit=args.limit)
            else:
                result = store.stats()
            print(json.dumps(result,ensure_ascii=False,indent=2))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
