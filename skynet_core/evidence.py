"""Shared, append-only evidence ledger for HIVE, SENTINEL and God's Eye.

Local SQLite only. This module performs no network access, scraping, profiling,
or automated truth judgement. Records preserve provenance and review state.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
from typing import Any

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
HASH_RE = re.compile(r"^[a-f0-9]{64}$")
CLASSES = {"source_text", "measurement", "observation", "assessment", "hypothesis", "unknown"}
STATUSES = {"unreviewed", "reviewed", "rejected", "superseded"}
SENSITIVITY = {"public", "private", "restricted"}
MAX_TEXT = 64 * 1024
MAX_META = 16 * 1024


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def timestamp(value: str) -> str:
    if not isinstance(value, str) or len(value) > 40:
        raise ValueError("timestamp must be timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp must be timezone-aware ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def identifier(value: str, field: str) -> str:
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise ValueError(f"{field} must be a valid identifier")
    return value


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    source_id: str
    source_uri: str
    title: str
    excerpt: str
    evidence_class: str = "unknown"
    observed_at: str = ""
    confidence: float | None = None
    sensitivity: str = "private"
    metadata: dict[str, Any] | None = None

    def validated(self) -> "EvidenceRecord":
        identifier(self.evidence_id, "evidence_id")
        identifier(self.source_id, "source_id")
        if not isinstance(self.source_uri, str) or not self.source_uri.strip() or len(self.source_uri) > 2048:
            raise ValueError("source_uri is required and limited to 2048 characters")
        if not isinstance(self.title, str) or not self.title.strip() or len(self.title) > 240:
            raise ValueError("title is required and limited to 240 characters")
        if not isinstance(self.excerpt, str) or not self.excerpt.strip() or len(self.excerpt.encode("utf-8")) > MAX_TEXT:
            raise ValueError("excerpt is required and limited to 64 KiB UTF-8")
        if self.evidence_class not in CLASSES:
            raise ValueError("unsupported evidence_class")
        if self.sensitivity not in SENSITIVITY:
            raise ValueError("unsupported sensitivity")
        if self.confidence is not None and (
            isinstance(self.confidence, bool) or not isinstance(self.confidence, (int, float))
            or not math.isfinite(self.confidence) or not 0 <= self.confidence <= 1
        ):
            raise ValueError("confidence must be a finite number from 0 to 1")
        meta = self.metadata or {}
        if not isinstance(meta, dict):
            raise ValueError("metadata must be an object")
        encoded = json.dumps(meta, ensure_ascii=False, sort_keys=True, allow_nan=False)
        if len(encoded.encode("utf-8")) > MAX_META:
            raise ValueError("metadata exceeds 16 KiB UTF-8")
        return EvidenceRecord(
            evidence_id=self.evidence_id, source_id=self.source_id,
            source_uri=self.source_uri.strip(), title=self.title.strip(),
            excerpt=self.excerpt, evidence_class=self.evidence_class,
            observed_at=timestamp(self.observed_at or utc_now()),
            confidence=float(self.confidence) if self.confidence is not None else None,
            sensitivity=self.sensitivity, metadata=meta,
        )


class EvidenceLedger:
    """Append-only evidence and relation store with auditable review transitions."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).expanduser().parent.mkdir(parents=True, exist_ok=True)
            self.path = str(Path(self.path).expanduser())
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("""CREATE TABLE IF NOT EXISTS evidence (
            evidence_id TEXT PRIMARY KEY, source_id TEXT NOT NULL, source_uri TEXT NOT NULL,
            title TEXT NOT NULL, excerpt TEXT NOT NULL, evidence_class TEXT NOT NULL,
            observed_at TEXT NOT NULL, confidence REAL, sensitivity TEXT NOT NULL,
            metadata_json TEXT NOT NULL, content_sha256 TEXT NOT NULL,
            review_status TEXT NOT NULL, review_note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        )""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS evidence_relations (
            relation_id TEXT PRIMARY KEY, from_id TEXT NOT NULL REFERENCES evidence(evidence_id),
            to_id TEXT NOT NULL REFERENCES evidence(evidence_id), relation_type TEXT NOT NULL,
            evidence_class TEXT NOT NULL, source_id TEXT NOT NULL, confidence REAL,
            created_at TEXT NOT NULL, UNIQUE(from_id,to_id,relation_type,source_id)
        )""")
        self.db.execute("CREATE INDEX IF NOT EXISTS idx_evidence_source ON evidence(source_id)")
        self.db.execute("CREATE INDEX IF NOT EXISTS idx_evidence_review ON evidence(review_status, observed_at)")
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> "EvidenceLedger":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def add(self, record: EvidenceRecord) -> dict[str, Any]:
        if not isinstance(record, EvidenceRecord):
            raise TypeError("record must be an EvidenceRecord")
        item = record.validated()
        meta = json.dumps(item.metadata, ensure_ascii=False, sort_keys=True, allow_nan=False)
        digest = hashlib.sha256(item.excerpt.encode("utf-8")).hexdigest()
        self.db.execute("""INSERT INTO evidence VALUES
            (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            item.evidence_id, item.source_id, item.source_uri, item.title, item.excerpt,
            item.evidence_class, item.observed_at, item.confidence, item.sensitivity,
            meta, digest, "unreviewed", "", utc_now()))
        self.db.commit()
        return {"evidence_id": item.evidence_id, "content_sha256": digest,
                "review_status": "unreviewed"}

    def get(self, evidence_id: str, *, include_restricted: bool = False) -> dict[str, Any] | None:
        identifier(evidence_id, "evidence_id")
        if type(include_restricted) is not bool:
            raise ValueError("include_restricted must be boolean")
        row = self.db.execute("SELECT * FROM evidence WHERE evidence_id=?", (evidence_id,)).fetchone()
        if row is None or (row["sensitivity"] == "restricted" and not include_restricted):
            return None
        result = dict(row)
        result["metadata"] = json.loads(result.pop("metadata_json"))
        return result

    def search(self, query: str, *, limit: int = 100, include_restricted: bool = False) -> list[dict[str, Any]]:
        if not isinstance(query, str) or not query.strip() or len(query) > 256:
            raise ValueError("query must be 1 to 256 characters")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise ValueError("limit must be from 1 to 500")
        if type(include_restricted) is not bool:
            raise ValueError("include_restricted must be boolean")
        pattern = "%" + query.strip().replace("%", "\\%").replace("_", "\\_") + "%"
        sql = "SELECT evidence_id,source_id,title,evidence_class,observed_at,confidence,sensitivity,review_status,content_sha256 FROM evidence WHERE (title LIKE ? ESCAPE '\\' OR excerpt LIKE ? ESCAPE '\\')"
        params: list[Any] = [pattern, pattern]
        if not include_restricted:
            sql += " AND sensitivity != 'restricted'"
        sql += " ORDER BY observed_at DESC,evidence_id LIMIT ?"
        params.append(limit)
        return [dict(row) for row in self.db.execute(sql, params)]

    def review(self, evidence_id: str, status: str, note: str = "") -> None:
        identifier(evidence_id, "evidence_id")
        if status not in STATUSES - {"unreviewed"}:
            raise ValueError("review status must be reviewed, rejected or superseded")
        if not isinstance(note, str) or len(note) > 2000:
            raise ValueError("review note must be text up to 2000 characters")
        cur = self.db.execute(
            "UPDATE evidence SET review_status=?,review_note=? WHERE evidence_id=?",
            (status, note, evidence_id))
        if cur.rowcount != 1:
            self.db.rollback()
            raise KeyError(evidence_id)
        self.db.commit()

    def relate(self, relation_id: str, from_id: str, to_id: str, relation_type: str,
               source_id: str, evidence_class: str = "hypothesis",
               confidence: float | None = None) -> None:
        identifier(relation_id, "relation_id")
        identifier(from_id, "from_id")
        identifier(to_id, "to_id")
        identifier(source_id, "source_id")
        if from_id == to_id:
            raise ValueError("self-relations are not allowed")
        if not isinstance(relation_type, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{1,47}", relation_type):
            raise ValueError("relation_type must be a bounded lowercase identifier")
        if evidence_class not in CLASSES:
            raise ValueError("unsupported evidence_class")
        if confidence is not None and (isinstance(confidence, bool) or not isinstance(confidence, (int,float)) or not math.isfinite(confidence) or not 0 <= confidence <= 1):
            raise ValueError("confidence must be a finite number from 0 to 1")
        self.db.execute("INSERT INTO evidence_relations VALUES (?,?,?,?,?,?,?,?)",
            (relation_id, from_id, to_id, relation_type, evidence_class, source_id,
             float(confidence) if confidence is not None else None, utc_now()))
        self.db.commit()

    def relations(self, evidence_id: str) -> list[dict[str, Any]]:
        identifier(evidence_id, "evidence_id")
        rows = self.db.execute(
            "SELECT * FROM evidence_relations WHERE from_id=? OR to_id=? ORDER BY created_at,relation_id",
            (evidence_id, evidence_id))
        return [dict(row) for row in rows]

    def verify(self) -> dict[str, Any]:
        issues: list[str] = []
        if [row[0] for row in self.db.execute("PRAGMA quick_check")] != ["ok"]:
            issues.append("sqlite_integrity")
        count = 0
        for row in self.db.execute("SELECT evidence_id,excerpt,content_sha256,metadata_json,review_status FROM evidence"):
            count += 1
            if hashlib.sha256(row["excerpt"].encode("utf-8")).hexdigest() != row["content_sha256"]:
                issues.append("content_hash_mismatch")
                break
            try:
                meta = json.loads(row["metadata_json"])
                if not isinstance(meta, dict) or row["review_status"] not in STATUSES:
                    raise ValueError
            except (ValueError, TypeError, json.JSONDecodeError):
                issues.append("record_invariant")
                break
        return {"status": "failed" if issues else "ok", "records_checked": count,
                "issues": sorted(set(issues))}
