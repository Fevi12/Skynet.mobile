"""Local-first incident case manager with an append-only, hash-chained audit trail.

This module stores analyst-created case records only. It performs no collection,
scanning, remote access, enrichment, or automated response.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any
from skynet_core.threat_intel import normalize_indicator

STATUSES = {"new", "triage", "investigating", "contained", "resolved", "closed"}
SEVERITIES = {"info", "low", "medium", "high", "critical"}
GENESIS = "0" * 64

def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

def _clean_text(value: str, limit: int, label: str, required: bool = False) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be text")
    value = value.strip()
    if required and not value:
        raise ValueError(f"{label} is required")
    if len(value) > limit:
        raise ValueError(f"{label} exceeds {limit} characters")
    return value

class CaseManager:
    """SQLite case register; audit events are append-only and hash chained."""
    def __init__(self, path: str | Path = "skynet_cases.sqlite3") -> None:
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(str(self.path))
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS cases (
                case_id TEXT PRIMARY KEY, title TEXT NOT NULL,
                description TEXT NOT NULL, severity TEXT NOT NULL,
                status TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS case_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id TEXT NOT NULL REFERENCES cases(case_id),
                event_type TEXT NOT NULL, detail TEXT NOT NULL,
                created_at TEXT NOT NULL, previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_case_events_case ON case_events(case_id,event_id);
            CREATE TABLE IF NOT EXISTS case_indicators (
                case_id TEXT NOT NULL REFERENCES cases(case_id),
                indicator_type TEXT NOT NULL, indicator_value TEXT NOT NULL,
                source_note TEXT NOT NULL, linked_at TEXT NOT NULL,
                PRIMARY KEY(case_id,indicator_type,indicator_value)
            );
        """)
        self.db.commit()
        try:
            self.path.chmod(0o600)
        except OSError:
            pass

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> "CaseManager":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _append_event(self, case_id: str, event_type: str, detail: str) -> dict[str, Any]:
        previous = self.db.execute("SELECT event_hash FROM case_events ORDER BY event_id DESC LIMIT 1").fetchone()
        previous_hash = previous["event_hash"] if previous else GENESIS
        created_at = _now()
        canonical = json.dumps([case_id,event_type,detail,created_at,previous_hash],
                               ensure_ascii=False,separators=(",",":"))
        event_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        cur = self.db.execute("""INSERT INTO case_events
            (case_id,event_type,detail,created_at,previous_hash,event_hash)
            VALUES(?,?,?,?,?,?)""",
            (case_id,event_type,detail,created_at,previous_hash,event_hash))
        return {"event_id":cur.lastrowid,"case_id":case_id,"event_type":event_type,
                "detail":detail,"created_at":created_at,"previous_hash":previous_hash,
                "event_hash":event_hash}

    def create_case(self, title: str, *, description: str = "", severity: str = "medium") -> dict[str, Any]:
        title = _clean_text(title,200,"title",True)
        description = _clean_text(description,4000,"description")
        if severity not in SEVERITIES:
            raise ValueError("unsupported severity")
        import uuid
        case_id = "SKY-" + uuid.uuid4().hex[:10].upper()
        created = _now()
        with self.db:
            self.db.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?)",
                (case_id,title,description,severity,"new",created,created))
            self._append_event(case_id,"case_created",
                json.dumps({"title":title,"severity":severity},ensure_ascii=False,sort_keys=True))
        return self.get_case(case_id)

    def _require_case(self, case_id: str) -> sqlite3.Row:
        row = self.db.execute("SELECT * FROM cases WHERE case_id=?",(case_id,)).fetchone()
        if row is None:
            raise ValueError("case not found")
        return row

    def add_note(self, case_id: str, note: str) -> dict[str, Any]:
        note = _clean_text(note,4000,"note",True)
        with self.db:
            self._require_case(case_id)
            event = self._append_event(case_id,"analyst_note",note)
            self.db.execute("UPDATE cases SET updated_at=? WHERE case_id=?",
                            (_now(),case_id))
        return event

    def set_status(self, case_id: str, status: str) -> dict[str, Any]:
        if status not in STATUSES:
            raise ValueError("unsupported status")
        with self.db:
            row = self._require_case(case_id)
            old = row["status"]
            if old == status:
                return self.get_case(case_id)
            self.db.execute("UPDATE cases SET status=?,updated_at=? WHERE case_id=?",
                            (status,_now(),case_id))
            self._append_event(case_id,"status_changed",
                json.dumps({"from":old,"to":status},sort_keys=True))
        return self.get_case(case_id)

    def set_severity(self, case_id: str, severity: str) -> dict[str, Any]:
        if severity not in SEVERITIES:
            raise ValueError("unsupported severity")
        with self.db:
            row = self._require_case(case_id)
            old = row["severity"]
            self.db.execute("UPDATE cases SET severity=?,updated_at=? WHERE case_id=?",
                            (severity,_now(),case_id))
            self._append_event(case_id,"severity_changed",
                json.dumps({"from":old,"to":severity},sort_keys=True))
        return self.get_case(case_id)

    def link_indicator(self, case_id: str, indicator_type: str, value: str,
                       *, source_note: str = "") -> dict[str, Any]:
        if indicator_type not in {"ipv4","ipv6","domain","sha256"}:
            raise ValueError("unsupported indicator type")
        value = normalize_indicator(indicator_type, value)
        source_note = _clean_text(source_note,500,"source note")
        with self.db:
            self._require_case(case_id)
            self.db.execute("""INSERT INTO case_indicators VALUES(?,?,?,?,?)
                ON CONFLICT(case_id,indicator_type,indicator_value)
                DO UPDATE SET source_note=excluded.source_note""",
                (case_id,indicator_type,value,source_note,_now()))
            self._append_event(case_id,"indicator_linked",
                json.dumps({"type":indicator_type,"value":value,"source_note":source_note},
                           ensure_ascii=False,sort_keys=True))
            self.db.execute("UPDATE cases SET updated_at=? WHERE case_id=?",(_now(),case_id))
        return {"case_id":case_id,"type":indicator_type,"value":value,"source_note":source_note}

    def get_case(self, case_id: str) -> dict[str, Any]:
        result = dict(self._require_case(case_id))
        result["events"] = [dict(x) for x in self.db.execute(
            "SELECT * FROM case_events WHERE case_id=? ORDER BY event_id",(case_id,))]
        result["indicators"] = [dict(x) for x in self.db.execute(
            "SELECT * FROM case_indicators WHERE case_id=? ORDER BY indicator_type,indicator_value",
            (case_id,))]
        return result

    def list_cases(self, *, limit: int = 100) -> list[dict[str, Any]]:
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        return [dict(x) for x in self.db.execute(
            "SELECT * FROM cases ORDER BY updated_at DESC LIMIT ?",(limit,))]

    def verify_audit_chain(self) -> dict[str, Any]:
        previous = GENESIS
        count = 0
        for row in self.db.execute("SELECT * FROM case_events ORDER BY event_id"):
            canonical = json.dumps([row["case_id"],row["event_type"],row["detail"],
                row["created_at"],row["previous_hash"]],ensure_ascii=False,separators=(",",":"))
            expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            if row["previous_hash"] != previous or row["event_hash"] != expected:
                return {"valid":False,"checked":count,"failed_event_id":row["event_id"]}
            previous = row["event_hash"]
            count += 1
        return {"valid":True,"checked":count,"head":previous}
