"""Offline evidence manifest helper for authorized, user-selected files.

This is a provenance and integrity helper, not a forensic imager. It never
recurses directories, modifies source files, extracts deleted data, or uploads
evidence. A manifest hash chain detects accidental or deliberate manifest edits.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
from typing import Any

GENESIS = "0" * 64
CHUNK_SIZE = 1024 * 1024
MAX_FILE_BYTES = 2 * 1024 * 1024 * 1024


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _clean(value: str, label: str, limit: int = 200, required: bool = False) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be text")
    value = value.strip()
    if required and not value:
        raise ValueError(f"{label} is required")
    if len(value) > limit:
        raise ValueError(f"{label} exceeds {limit} characters")
    return value


def sha256_file(path: str | Path, *, max_bytes: int = MAX_FILE_BYTES) -> tuple[str, int]:
    """Hash one regular file without following a final-component symlink."""
    source = Path(path).expanduser()
    info = source.lstat()
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise ValueError("evidence source must be a regular file, not a symlink")
    if info.st_size > max_bytes:
        raise ValueError(f"file exceeds configured limit of {max_bytes} bytes")
    digest = hashlib.sha256()
    total = 0
    with source.open("rb") as stream:
        while True:
            chunk = stream.read(CHUNK_SIZE)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError("file grew beyond configured size limit while hashing")
            digest.update(chunk)
    if total != info.st_size:
        raise ValueError("file size changed while hashing; retry with a stable copy")
    return digest.hexdigest(), total


def _record_hash(record: dict[str, Any]) -> str:
    payload = {key: value for key, value in record.items() if key != "record_hash"}
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def create_manifest(
    evidence_path: str | Path,
    manifest_path: str | Path,
    *,
    case_id: str,
    examiner: str,
    notes: str = "",
) -> dict[str, Any]:
    source = Path(evidence_path).expanduser()
    destination = Path(manifest_path).expanduser()
    if source.resolve() == destination.resolve():
        raise ValueError("manifest destination must not be the evidence source")
    case_id = _clean(case_id, "case_id", 80, True)
    examiner = _clean(examiner, "examiner", 120, True)
    notes = _clean(notes, "notes", 1000)
    if destination.exists():
        raise FileExistsError("refusing to overwrite an existing manifest")
    digest, size = sha256_file(source)
    record: dict[str, Any] = {
        "schema": "skynet-dfir-evidence-v1",
        "case_id": case_id,
        "examiner": examiner,
        "source_name": source.name,
        "size_bytes": size,
        "sha256": digest,
        "captured_at": _utc_now(),
        "notes": notes,
        "previous_hash": GENESIS,
    }
    record["record_hash"] = _record_hash(record)
    destination.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(destination, flags, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"records": [record]}, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        try:
            destination.unlink()
        except OSError:
            pass
        raise
    return record


def verify_manifest(manifest_path: str | Path, evidence_path: str | Path | None = None) -> dict[str, Any]:
    data = json.loads(Path(manifest_path).expanduser().read_text(encoding="utf-8"))
    records = data.get("records") if isinstance(data, dict) else None
    if not isinstance(records, list) or not records:
        raise ValueError("manifest must contain a non-empty records list")
    previous = GENESIS
    for index, record in enumerate(records):
        if not isinstance(record, dict) or record.get("schema") != "skynet-dfir-evidence-v1":
            return {"valid": False, "checked": index, "reason": "unsupported or malformed record"}
        if record.get("previous_hash") != previous or record.get("record_hash") != _record_hash(record):
            return {"valid": False, "checked": index, "reason": "manifest hash-chain mismatch"}
        previous = record["record_hash"]
    result: dict[str, Any] = {"valid": True, "checked": len(records), "head": previous}
    if evidence_path is not None:
        digest, size = sha256_file(evidence_path)
        last = records[-1]
        result["evidence_matches"] = digest == last.get("sha256") and size == last.get("size_bytes")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create/verify offline SKYNET evidence manifests.")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="hash one explicitly selected regular file")
    add.add_argument("evidence")
    add.add_argument("manifest")
    add.add_argument("--case", required=True)
    add.add_argument("--examiner", required=True)
    add.add_argument("--notes", default="")
    check = sub.add_parser("verify", help="verify manifest chain and optionally rehash evidence")
    check.add_argument("manifest")
    check.add_argument("--evidence")
    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            record = create_manifest(args.evidence, args.manifest, case_id=args.case,
                                     examiner=args.examiner, notes=args.notes)
            print(json.dumps({"created": True, "sha256": record["sha256"],
                              "size_bytes": record["size_bytes"], "manifest": args.manifest},
                             ensure_ascii=False))
        else:
            result = verify_manifest(args.manifest, args.evidence)
            print(json.dumps(result, ensure_ascii=False))
            if not result["valid"] or result.get("evidence_matches") is False:
                return 2
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
