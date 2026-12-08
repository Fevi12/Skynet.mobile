"""Hash-first inventory for user-selected evidence files; never modifies source files."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import sqlite3
from typing import Any

MAX_FILE_BYTES = 2 * 1024 * 1024 * 1024
CHUNK_BYTES = 1024 * 1024

def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

def hash_file(path: str | Path, *, max_bytes: int = MAX_FILE_BYTES) -> dict[str, Any]:
    """Stream SHA-256 from a regular file, refusing symlinks and changing inputs."""
    target = Path(path).expanduser()
    if target.is_symlink():
        raise ValueError("symbolic links are not accepted; select the target file directly")
    try:
        with target.open("rb") as handle:
            before = os.fstat(handle.fileno())
            if not os.path.isfile(target) or before.st_size < 0:
                raise ValueError("selected item is not a regular file")
            if before.st_size > max_bytes:
                raise ValueError("file exceeds the configured size limit")
            digest = hashlib.sha256()
            total = 0
            while True:
                chunk = handle.read(CHUNK_BYTES)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise ValueError("file exceeds the configured size limit")
                digest.update(chunk)
            after = os.fstat(handle.fileno())
    except OSError as exc:
        raise ValueError("file could not be read") from exc
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino) or total != before.st_size:
        raise ValueError("file changed while it was being hashed")
    return {"sha256": digest.hexdigest(), "size_bytes": total,
            "modified_at_ns": before.st_mtime_ns, "file_name": target.name}

class EvidenceStore:
    """Private SQLite evidence manifest; stores metadata and hashes, not file contents."""
    def __init__(self, path: str | Path = "evidence_manifest.sqlite3") -> None:
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(str(self.path))
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS evidence (
            evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id TEXT NOT NULL, label TEXT NOT NULL, file_name TEXT NOT NULL,
            sha256 TEXT NOT NULL, size_bytes INTEGER NOT NULL,
            modified_at_ns INTEGER NOT NULL, acquired_at TEXT NOT NULL,
            acquired_by TEXT NOT NULL, source_note TEXT NOT NULL
        )""")
        self.db.execute("CREATE INDEX IF NOT EXISTS idx_evidence_case ON evidence(case_id,evidence_id)")
        self.db.commit()
        try: self.path.chmod(0o600)
        except OSError: pass

    def close(self) -> None: self.db.close()
    def __enter__(self) -> "EvidenceStore": return self
    def __exit__(self, *_: object) -> None: self.close()

    def add_file(self, path: str | Path, *, case_id: str, label: str,
                 acquired_by: str, source_note: str = "") -> dict[str, Any]:
        for value, name, limit, required in (
            (case_id,"case_id",80,True),(label,"label",200,True),
            (acquired_by,"acquired_by",120,True),(source_note,"source_note",1000,False)):
            if not isinstance(value,str): raise ValueError(f"{name} must be text")
            value=value.strip()
            if (required and not value) or len(value)>limit: raise ValueError(f"invalid {name}")
            if name=="case_id": case_id=value
            elif name=="label": label=value
            elif name=="acquired_by": acquired_by=value
            else: source_note=value
        details=hash_file(path)
        with self.db:
            cur=self.db.execute("""INSERT INTO evidence
              (case_id,label,file_name,sha256,size_bytes,modified_at_ns,acquired_at,acquired_by,source_note)
              VALUES(?,?,?,?,?,?,?,?,?)""",
              (case_id,label,details["file_name"],details["sha256"],details["size_bytes"],
               details["modified_at_ns"],_now(),acquired_by,source_note))
        row=self.db.execute("SELECT * FROM evidence WHERE evidence_id=?",(cur.lastrowid,)).fetchone()
        return dict(row)

    def list_evidence(self, *, case_id: str | None = None, limit: int = 100) -> list[dict[str,Any]]:
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=500:
            raise ValueError("limit must be between 1 and 500")
        if case_id:
            rows=self.db.execute("SELECT * FROM evidence WHERE case_id=? ORDER BY evidence_id DESC LIMIT ?",(case_id,limit))
        else:
            rows=self.db.execute("SELECT * FROM evidence ORDER BY evidence_id DESC LIMIT ?",(limit,))
        return [dict(row) for row in rows]

    def verify_file(self, evidence_id: int, path: str | Path) -> dict[str,Any]:
        row=self.db.execute("SELECT * FROM evidence WHERE evidence_id=?",(evidence_id,)).fetchone()
        if row is None: raise ValueError("evidence record not found")
        current=hash_file(path)
        return {"evidence_id":evidence_id,"matches":current["sha256"]==row["sha256"] and current["size_bytes"]==row["size_bytes"],
                "recorded_sha256":row["sha256"],"current_sha256":current["sha256"],
                "recorded_size_bytes":row["size_bytes"],"current_size_bytes":current["size_bytes"]}

