"""Command-line interface for SKYNET's local incident case register."""
from __future__ import annotations
import argparse, json, os
from pathlib import Path
from skynet_core.case_manager import CaseManager

def default_database() -> Path:
    base=Path(os.environ.get("XDG_DATA_HOME",Path.home()/".local"/"share")).expanduser()
    return base/"skynet"/"cases.sqlite3"

def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db",type=Path,default=default_database())
    commands=parser.add_subparsers(dest="command",required=True)
    create=commands.add_parser("create"); create.add_argument("--title",required=True)
    create.add_argument("--description",default="")
    create.add_argument("--severity",choices=("info","low","medium","high","critical"),default="medium")
    note=commands.add_parser("note"); note.add_argument("case_id"); note.add_argument("text")
    status=commands.add_parser("status"); status.add_argument("case_id")
    status.add_argument("value",choices=("new","triage","investigating","contained","resolved","closed"))
    show=commands.add_parser("show"); show.add_argument("case_id")
    severity=commands.add_parser("severity"); severity.add_argument("case_id"); severity.add_argument("value",choices=("info","low","medium","high","critical"))
    link=commands.add_parser("link-indicator"); link.add_argument("case_id"); link.add_argument("--type",required=True,choices=("ipv4","ipv6","domain","sha256")); link.add_argument("--value",required=True); link.add_argument("--source-note",default="")
    commands.add_parser("list"); commands.add_parser("verify-audit")
    args=parser.parse_args(argv); args.db=args.db.expanduser()
    args.db.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    try:
        with CaseManager(args.db) as cases:
            if args.command=="create": result=cases.create_case(args.title,description=args.description,severity=args.severity)
            elif args.command=="note": result=cases.add_note(args.case_id,args.text)
            elif args.command=="status": result=cases.set_status(args.case_id,args.value)
            elif args.command=="severity": result=cases.set_severity(args.case_id,args.value)
            elif args.command=="link-indicator": result=cases.link_indicator(args.case_id,args.type,args.value,source_note=args.source_note)
            elif args.command=="show": result=cases.get_case(args.case_id)
            elif args.command=="list": result=cases.list_cases()
            else: result=cases.verify_audit_chain()
            print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,OSError) as exc: parser.error(str(exc))
    return 0

if __name__=="__main__": raise SystemExit(main())
