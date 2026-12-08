"""Local defensive indicator store with provenance; no scanning or network actions."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import sqlite3
from typing import Any

TLP_VALUES = {"clear", "green", "amber", "amber+strict", "red"}
INDICATOR_TYPES = {"ipv4", "ipv6", "domain", "sha256"}
MAX_SOURCE = 200
MAX_NOTE = 2000
_DOMAIN_LABEL = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


def normalize_indicator(kind: str, value: str) -> str:
    """Validate and normalize a supported indicator without resolving it."""
    if kind not in INDICATOR_TYPES or not isinstance(value, str):
        raise ValueError("unsupported indicator type or value")
    value = value.strip()
    if not value or len(value) > 253:
        raise ValueError("indicator value is empty or too long")
    if kind in {"ipv4", "ipv6"}:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise ValueError("invalid IP address") from exc
        if address.version != (4 if kind == "ipv4" else 6):
            raise ValueError("IP version does not match indicator type")
        return address.compressed
    if kind == "sha256":
        if not re.fullmatch(r"[0-9a-fA-F]{64}", value):
            raise ValueError("SHA-256 must contain exactly 64 hexadecimal characters")
        return value.lower()
    try:
        ascii_name = value.rstrip(".").encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise ValueError("invalid domain name") from exc
    if len(ascii_name) > 253 or "." not in ascii_name:
        raise ValueError("domain must be a fully qualified name")
    labels = ascii_name.split(".")
    if any(not _DOMAIN_LABEL.fullmatch(label) for label in labels):
        raise ValueError("invalid domain label")
    return ascii_name


def _timestamp(value: str | None) -> str:
    if value is None:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    if not isinstance(value, str) or len(value) > 40:
        raise ValueError("timestamp must be timezone-aware ISO-8601")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp must be timezone-aware ISO-8601") from exc
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


class ThreatIntelStore:
    """SQLite IOC notebook. Entries are analyst leads, never automatic verdicts."""

    def __init__(self, path: str | Path = "threat_intel.sqlite3") -> None:
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(str(self.path))
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS indicators (
                indicator_id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                value TEXT NOT NULL,
                source TEXT NOT NULL,
                confidence INTEGER NOT NULL CHECK(confidence BETWEEN 0 AND 100),
                tlp TEXT NOT NULL,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                expires_at TEXT,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(kind, value, source)
            )
        """)
        self.db.execute("CREATE INDEX IF NOT EXISTS idx_indicators_value ON indicators(kind, value)")
        self.db.commit()
        try:
            if self.path.exists():
                self.path.chmod(0o600)
        except OSError:
            pass

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> "ThreatIntelStore":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def add(
        self, kind: str, value: str, *, source: str, confidence: int = 50,
        tlp: str = "amber", first_seen: str | None = None,
        expires_at: str | None = None, note: str = "",
    ) -> dict[str, Any]:
        normalized = normalize_indicator(kind, value)
        if not isinstance(source, str) or not source.strip() or len(source.strip()) > MAX_SOURCE:
            raise ValueError("source must be 1–200 characters")
        if isinstance(confidence, bool) or not isinstance(confidence, int) or not 0 <= confidence <= 100:
            raise ValueError("confidence must be an integer from 0 to 100")
        if tlp not in TLP_VALUES:
            raise ValueError("unsupported TLP marking")
        if not isinstance(note, str) or len(note) > MAX_NOTE:
            raise ValueError("note must be text up to 2000 characters")
        observed = _timestamp(first_seen)
        expiry = _timestamp(expires_at) if expires_at is not None else None
        now = _timestamp(None)
        with self.db:
            self.db.execute("""
                INSERT INTO indicators
                (kind,value,source,confidence,tlp,first_seen,last_seen,expires_at,note,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(kind,value,source) DO UPDATE SET
                  confidence=excluded.confidence, tlp=excluded.tlp,
                  last_seen=excluded.last_seen, expires_at=excluded.expires_at,
                  note=excluded.note
            """, (kind, normalized, source.strip(), confidence, tlp, observed,
                  observed, expiry, note, now))
        row = self.db.execute(
            "SELECT * FROM indicators WHERE kind=? AND value=? AND source=?",
            (kind, normalized, source.strip())
        ).fetchone()
        return dict(row)

    def search(self, query: str, *, limit: int = 50) -> list[dict[str, Any]]:
        if not isinstance(query, str) or len(query) > 253:
            raise ValueError("query must be text up to 253 characters")
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 200:
            raise ValueError("limit must be between 1 and 200")
        needle = query.strip().lower()
        if not needle:
            return []
        rows = self.db.execute("""
            SELECT * FROM indicators
            WHERE lower(value) LIKE ? OR lower(source) LIKE ? OR lower(note) LIKE ?
            ORDER BY confidence DESC, last_seen DESC LIMIT ?
        """, (f"%{needle}%", f"%{needle}%", f"%{needle}%", limit)).fetchall()
        return [dict(row) for row in rows]

    def stats(self) -> dict[str, Any]:
        total = self.db.execute("SELECT COUNT(*) FROM indicators").fetchone()[0]
        by_type = {row["kind"]: row["count"] for row in self.db.execute(
            "SELECT kind,COUNT(*) AS count FROM indicators GROUP BY kind"
        )}
        return {"total": total, "by_type": by_type, "automatic_actions": False}
