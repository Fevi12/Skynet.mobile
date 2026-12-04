"""Local, consent-only registry for SKYNET pairing candidates.

This module records user decisions locally. It does not authenticate peers,
verify signatures, grant data scopes, or enable network transport.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import sqlite3
from typing import Any

from skynet_core.device_identity import validate_device_identity


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class PairingTrustRegistry:
    """SQLite register of pending, locally approved, and revoked identities."""

    def __init__(self, db: sqlite3.Connection | str = ":memory:") -> None:
        self._owns_db = not isinstance(db, sqlite3.Connection)
        self.db = sqlite3.connect(db) if self._owns_db else db
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS pairing_candidates (
                device_id TEXT PRIMARY KEY,
                identity_json TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending','locally_approved','revoked')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                revoked_at TEXT
            );
            CREATE TABLE IF NOT EXISTS pairing_audit (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                action TEXT NOT NULL CHECK(action IN ('candidate_registered','locally_approved','revoked')),
                fingerprint TEXT NOT NULL,
                occurred_at TEXT NOT NULL
            );
            CREATE TRIGGER IF NOT EXISTS pairing_audit_no_update
            BEFORE UPDATE ON pairing_audit BEGIN
                SELECT RAISE(ABORT, 'pairing audit is append-only');
            END;
            CREATE TRIGGER IF NOT EXISTS pairing_audit_no_delete
            BEFORE DELETE ON pairing_audit BEGIN
                SELECT RAISE(ABORT, 'pairing audit is append-only');
            END;
        """)
        self.db.commit()

    def register_pending(self, identity: Any) -> dict[str, str]:
        clean = validate_device_identity(identity)
        now = _now()
        encoded = json.dumps(clean, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        with self.db:
            self.db.execute("""
                INSERT INTO pairing_candidates
                  (device_id,identity_json,fingerprint,state,created_at,updated_at,revoked_at)
                VALUES (?,?,?,'pending',?,?,NULL)
            """, (clean["device_id"], encoded, clean["public_key_fingerprint"], now, now))
            self._audit(clean["device_id"], "candidate_registered", clean["public_key_fingerprint"], now)
        return {"device_id": clean["device_id"], "state": "pending"}

    def approve_local(self, device_id: str, fingerprint_confirmation: str) -> dict[str, str]:
        """Record local user approval after exact fingerprint comparison.

        This is a local acknowledgement only, never proof of peer possession.
        """
        row = self._candidate(device_id)
        if row["state"] == "revoked":
            raise ValueError("revoked identities cannot be re-approved")
        if not isinstance(fingerprint_confirmation, str) or fingerprint_confirmation != row["fingerprint"]:
            raise ValueError("fingerprint confirmation does not match")
        if row["state"] == "locally_approved":
            return {"device_id": device_id, "state": "locally_approved"}
        now = _now()
        with self.db:
            self.db.execute("""
                UPDATE pairing_candidates SET state='locally_approved',updated_at=?
                WHERE device_id=? AND state='pending'
            """, (now, device_id))
            self._audit(device_id, "locally_approved", row["fingerprint"], now)
        return {"device_id": device_id, "state": "locally_approved"}

    def revoke(self, device_id: str) -> dict[str, str]:
        row = self._candidate(device_id)
        if row["state"] == "revoked":
            return {"device_id": device_id, "state": "revoked"}
        now = _now()
        with self.db:
            self.db.execute("""
                UPDATE pairing_candidates SET state='revoked',updated_at=?,revoked_at=?
                WHERE device_id=? AND state != 'revoked'
            """, (now, now, device_id))
            self._audit(device_id, "revoked", row["fingerprint"], now)
        return {"device_id": device_id, "state": "revoked"}

    def get(self, device_id: str) -> dict[str, Any] | None:
        row = self.db.execute(
            "SELECT * FROM pairing_candidates WHERE device_id=?", (device_id,)
        ).fetchone()
        return self._public_row(row) if row else None

    def list_candidates(self, *, limit: int = 100) -> list[dict[str, Any]]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 500:
            raise ValueError("limit must be an integer from 1 to 500")
        rows = self.db.execute(
            "SELECT * FROM pairing_candidates ORDER BY created_at DESC,device_id LIMIT ?",
            (limit,),
        ).fetchall()
        return [self._public_row(row) for row in rows]

    def audit_events(self, *, limit: int = 200) -> list[dict[str, Any]]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("limit must be an integer from 1 to 1000")
        rows = self.db.execute(
            "SELECT device_id,action,fingerprint,occurred_at FROM pairing_audit "
            "ORDER BY audit_id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]

    def _candidate(self, device_id: str) -> sqlite3.Row:
        if not isinstance(device_id, str) or not device_id:
            raise ValueError("device_id must be a non-empty string")
        row = self.db.execute(
            "SELECT * FROM pairing_candidates WHERE device_id=?", (device_id,)
        ).fetchone()
        if row is None:
            raise ValueError("unknown pairing candidate")
        return row

    def _audit(self, device_id: str, action: str, fingerprint: str, occurred_at: str) -> None:
        self.db.execute(
            "INSERT INTO pairing_audit(device_id,action,fingerprint,occurred_at) VALUES (?,?,?,?)",
            (device_id, action, fingerprint, occurred_at),
        )

    @staticmethod
    def _public_row(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "device_id": row["device_id"],
            "identity": json.loads(row["identity_json"]),
            "fingerprint": row["fingerprint"],
            "state": row["state"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "revoked_at": row["revoked_at"],
        }

    def close(self) -> None:
        if self._owns_db:
            self.db.close()

    def __enter__(self) -> "PairingTrustRegistry":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()
