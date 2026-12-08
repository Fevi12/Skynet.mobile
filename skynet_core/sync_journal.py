"""Durable local sync outbox/inbox journal. No sockets, transport or auto-apply."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from typing import Any

from skynet_core.sync_contract import validate_sync_envelope


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


class SyncJournal:
    """Idempotent local queue for a future authenticated sync transport.

    The caller must authenticate remote acknowledgements before calling
    acknowledge(). Inbox entries are recorded, never applied to domain stores.
    """

    def __init__(self, db: sqlite3.Connection | str = ":memory:") -> None:
        self._owns_db = not isinstance(db, sqlite3.Connection)
        self.db = sqlite3.connect(db) if self._owns_db else db
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS sync_outbox (
                sync_id TEXT PRIMARY KEY,
                envelope_json TEXT NOT NULL,
                digest TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending','acknowledged')),
                attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts >= 0),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sync_inbox (
                sync_id TEXT PRIMARY KEY,
                envelope_json TEXT NOT NULL,
                digest TEXT NOT NULL,
                received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)
        self.db.commit()

    def enqueue(self, envelope: Any) -> dict[str, str]:
        clean = validate_sync_envelope(envelope)
        body = _canonical(clean)
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        sync_id = clean["sync_id"]
        existing = self.db.execute(
            "SELECT digest,state FROM sync_outbox WHERE sync_id=?", (sync_id,)
        ).fetchone()
        if existing:
            if existing["digest"] != digest:
                raise ValueError("sync_id already exists with different content")
            return {"sync_id": sync_id, "state": existing["state"], "result": "duplicate"}
        with self.db:
            self.db.execute(
                "INSERT INTO sync_outbox(sync_id,envelope_json,digest,state,created_at) "
                "VALUES(?,?,?,'pending',?)",
                (sync_id, body, digest, clean["created_at"]),
            )
        return {"sync_id": sync_id, "state": "pending", "result": "queued"}

    def pending(self, *, limit: int = 50) -> list[dict[str, Any]]:
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("limit must be an integer from 1 to 100")
        rows = self.db.execute(
            "SELECT sync_id,envelope_json,digest,attempts FROM sync_outbox "
            "WHERE state='pending' ORDER BY created_at,sync_id LIMIT ?", (limit,)
        ).fetchall()
        return [{
            "sync_id": row["sync_id"],
            "envelope": json.loads(row["envelope_json"]),
            "digest": row["digest"],
            "attempts": row["attempts"],
        } for row in rows]

    def record_attempt(self, sync_id: str, *, maximum_attempts: int = 8) -> int:
        if type(maximum_attempts) is not int or not 1 <= maximum_attempts <= 20:
            raise ValueError("maximum_attempts must be an integer from 1 to 20")
        with self.db:
            row = self.db.execute(
                "SELECT attempts,state FROM sync_outbox WHERE sync_id=?", (sync_id,)
            ).fetchone()
            if row is None:
                raise ValueError("unknown sync_id")
            if row["state"] != "pending":
                raise ValueError("only pending envelopes can be retried")
            if row["attempts"] >= maximum_attempts:
                raise ValueError("retry limit reached")
            attempts = row["attempts"] + 1
            self.db.execute(
                "UPDATE sync_outbox SET attempts=? WHERE sync_id=?", (attempts, sync_id)
            )
        return attempts

    def acknowledge(self, sync_id: str, digest: str) -> None:
        """Record an acknowledgement only after caller verifies peer authentication."""
        with self.db:
            row = self.db.execute(
                "SELECT digest,state FROM sync_outbox WHERE sync_id=?", (sync_id,)
            ).fetchone()
            if row is None:
                raise ValueError("unknown sync_id")
            if row["digest"] != digest:
                raise ValueError("acknowledgement digest mismatch")
            self.db.execute(
                "UPDATE sync_outbox SET state='acknowledged' WHERE sync_id=?", (sync_id,)
            )

    def accept_inbox(self, envelope: Any) -> dict[str, str]:
        """Record a validated incoming envelope; never apply its records."""
        clean = validate_sync_envelope(envelope)
        body = _canonical(clean)
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        sync_id = clean["sync_id"]
        existing = self.db.execute(
            "SELECT digest FROM sync_inbox WHERE sync_id=?", (sync_id,)
        ).fetchone()
        if existing:
            if existing["digest"] != digest:
                raise ValueError("inbox sync_id reused with different content")
            return {"sync_id": sync_id, "result": "duplicate"}
        with self.db:
            self.db.execute(
                "INSERT INTO sync_inbox(sync_id,envelope_json,digest) VALUES(?,?,?)",
                (sync_id, body, digest),
            )
        return {"sync_id": sync_id, "result": "recorded_not_applied"}

    def close(self) -> None:
        if self._owns_db:
            self.db.close()

    def __enter__(self) -> "SyncJournal":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()
