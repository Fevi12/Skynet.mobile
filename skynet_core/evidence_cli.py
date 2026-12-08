"""CLI for local, hash-first evidence manifests."""
from __future__ import annotations
import argparse, json, os
from pathlib import Path
from skynet_core.evidence_manifest import EvidenceStore

def default_database() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME",Path.home()/".local"/"share")).expanduser()/"skynet"/"evidence.sqlite3"

def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db",type=Path,default=default_database())
    commands=parser.add_subparsers(dest="command",required=True)
    add=commands.add_parser("add"); add.add_argument("path",type=Path); add.add_argument("--case-id",required=True)
    add.add_argument("--label",required=True); add.add_argument("--acquired-by",required=True); add.add_argument("--source-note",default="")
    listing=commands.add_parser("list"); listing.add_argument("--case-id")
    verify=commands.add_parser("verify"); verify.add_argument("evidence_id",type=int); verify.add_argument("path",type=Path)
    args=parser.parse_args(argv); args.db.expanduser().parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    try:
        with EvidenceStore(args.db) as store:
            if args.command=="add": result=store.add_file(args.path,case_id=args.case_id,label=args.label,acquired_by=args.acquired_by,source_note=args.source_note)
            elif args.command=="list": result=store.list_evidence(case_id=args.case_id)
            else: result=store.verify_file(args.evidence_id,args.path)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if not isinstance(result,dict) or result.get("matches",True) else 2
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    return 2

if __name__=="__main__": raise SystemExit(main())
