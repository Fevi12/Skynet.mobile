"""SKYNET OS command-line control plane for Linux and Termux."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Sequence

from skynet_core.adaptive import AdaptivePolicy
from skynet_core.module_registry import load_registry

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "docs" / "SKYNET_PRIVATE_MESH_POLICY.json"


def default_database() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")).expanduser()
    directory = base / "skynet"
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        directory.chmod(0o700)
    except OSError:
        pass
    return directory / "adaptive.sqlite3"


def _emit(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def _features(raw: str) -> dict:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("features must be valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("features must be a JSON object")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="skynet-os", description="Local SKYNET OS control plane")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="show the declared local module baseline")
    commands.add_parser("mesh-policy", help="show the default-deny private mesh policy")
    adaptive = commands.add_parser("adaptive", help="manage local adaptive policy")
    actions = adaptive.add_subparsers(dest="action", required=True)

    status = actions.add_parser("status", help="show current policy and feedback count")
    status.add_argument("--db", type=Path, default=default_database())
    score = actions.add_parser("score", help="score a feature vector")
    score.add_argument("--features", required=True)
    score.add_argument("--db", type=Path, default=default_database())
    feedback = actions.add_parser("feedback", help="record an explicit user rating")
    feedback.add_argument("--features", required=True)
    feedback.add_argument("--rating", required=True, type=float)
    feedback.add_argument("--source", default="user")
    feedback.add_argument("--db", type=Path, default=default_database())
    propose = actions.add_parser("propose", help="evaluate a candidate policy without activating it")
    propose.add_argument("--min-samples", type=int, default=5)
    propose.add_argument("--db", type=Path, default=default_database())
    approve = actions.add_parser("approve", help="promote a reviewed candidate")
    approve.add_argument("proposal_id")
    approve.add_argument("--reviewer", required=True)
    approve.add_argument("--db", type=Path, default=default_database())
    reject = actions.add_parser("reject", help="reject a pending candidate")
    reject.add_argument("proposal_id")
    reject.add_argument("--reviewer", required=True)
    reject.add_argument("--db", type=Path, default=default_database())
    rollback = actions.add_parser("rollback", help="restore a previous parameter set as a new version")
    rollback.add_argument("version", type=int)
    rollback.add_argument("--reviewer", required=True)
    rollback.add_argument("--db", type=Path, default=default_database())
    history = actions.add_parser("history", help="show immutable policy history")
    history.add_argument("--limit", type=int, default=20)
    history.add_argument("--db", type=Path, default=default_database())
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "status":
        registry = load_registry()
        counts = {key: sum(m["status"] == key for m in registry["modules"])
                  for key in ("present", "partial", "foundation", "planned")}
        _emit({"product": "SKYNET", "release": registry["release"],
               "module_counts": counts, "modules": registry["modules"],
               "network_transport": "disabled"})
        return 0
    if args.command == "mesh-policy":
        _emit(json.loads(POLICY_PATH.read_text(encoding="utf-8")))
        return 0

    db_path = args.db.expanduser()
    db_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    policy = AdaptivePolicy(str(db_path))
    try:
        if args.action == "status":
            _emit(policy.status())
        elif args.action == "score":
            _emit(policy.score(_features(args.features)))
        elif args.action == "feedback":
            identifier = policy.record_feedback(_features(args.features), args.rating, source=args.source)
            _emit({"status": "recorded", "feedback_id": identifier, **policy.status()})
        elif args.action == "propose":
            _emit(policy.propose_update(min_samples=args.min_samples))
        elif args.action == "approve":
            _emit(policy.approve(args.proposal_id, reviewer=args.reviewer))
        elif args.action == "reject":
            policy.reject(args.proposal_id, reviewer=args.reviewer)
            _emit({"status": "rejected", "proposal_id": args.proposal_id})
        elif args.action == "rollback":
            _emit(policy.rollback(args.version, reviewer=args.reviewer))
        elif args.action == "history":
            _emit(policy.history(limit=args.limit))
        else:
            parser.error("unsupported adaptive action")
    finally:
        policy.close()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, PermissionError, OSError) as exc:
        print(f"SKYNET: {exc}", file=sys.stderr)
        raise SystemExit(2)
