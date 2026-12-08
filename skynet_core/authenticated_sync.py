"""Authenticated, replay-resistant SKYNET peer synchronization primitives.

Keys are injected by the host application. This module deliberately does not
create, persist, transmit, or provision secrets. Use a TLS-protected transport
in addition to message authentication.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import sqlite3
import time
import uuid
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Mapping

from .sync_contract import validate_sync_envelope

PROTOCOL_VERSION = 1
MAX_ENVELOPE_BYTES = 256 * 1024
MAX_TTL_SECONDS = 24 * 60 * 60
MAX_CLOCK_SKEW_SECONDS = 5 * 60


class SyncError(ValueError):
    """Base class for rejected synchronization operations."""


class AuthenticationError(SyncError):
    """The peer or message could not be authenticated."""


class ReplayError(SyncError):
    """A nonce or message identifier has already been consumed."""


class EnvelopeError(SyncError):
    """The envelope is malformed, expired, or outside policy."""


@dataclass(frozen=True)
class ReceiveResult:
    status: str
    message_id: str


KeyResolver = Callable[[str, str], bytes]
ApplyHandler = Callable[[str, str, Mapping[str, Any]], None]


def _canonical(value: Mapping[str, Any]) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _unsigned(envelope: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in envelope.items() if key != "signature"}


def _validate_key(key: bytes) -> bytes:
    if not isinstance(key, bytes) or len(key) < 32:
        raise AuthenticationError("HMAC key must be at least 32 bytes")
    return key


class AuthenticatedSyncEngine:
    """Durable HMAC-authenticated inbox/outbox for explicitly trusted peers.

    The caller supplies a key resolver and an allowlist. The resolver must
    return a peer-specific key from secure platform storage. Never reuse one
    shared key across all devices.
    """

    def __init__(self, database_path: str, key_resolver: KeyResolver):
        if not callable(key_resolver):
            raise TypeError("key_resolver must be callable")
        self._key_resolver = key_resolver
        self._db = sqlite3.connect(
            database_path, timeout=10, isolation_level="IMMEDIATE",
            check_same_thread=False,
        )
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys=ON")
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS sync_inbox (
                message_id TEXT PRIMARY KEY,
                sender TEXT NOT NULL,
                recipient TEXT NOT NULL,
                nonce TEXT NOT NULL,
                envelope_json TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending','applied')),
                received_at INTEGER NOT NULL,
                applied_at INTEGER,
                UNIQUE(sender, nonce)
            );
            CREATE TABLE IF NOT EXISTS sync_outbox (
                message_id TEXT PRIMARY KEY,
                recipient TEXT NOT NULL,
                envelope_json TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('queued','sent')),
                created_at INTEGER NOT NULL,
                sent_at INTEGER
            );
            CREATE INDEX IF NOT EXISTS sync_inbox_pending
                ON sync_inbox(state, received_at);
            CREATE INDEX IF NOT EXISTS sync_outbox_queued
                ON sync_outbox(state, created_at);
            """
        )
        self._db.commit()

    def close(self) -> None:
        self._db.close()

    def _key(self, peer_id: str, key_id: str) -> bytes:
        try:
            return _validate_key(self._key_resolver(peer_id, key_id))
        except SyncError:
            raise
        except Exception as exc:
            raise AuthenticationError("No usable key for peer") from exc

    def create_envelope(
        self,
        sender: str,
        recipient: str,
        payload: Mapping[str, Any],
        key_id: str,
        ttl_seconds: int = 300,
        now: int | None = None,
    ) -> dict[str, Any]:
        if not all(isinstance(value, str) and 1 <= len(value) <= 128
                   for value in (sender, recipient, key_id)):
            raise EnvelopeError("sender, recipient and key_id must be bounded strings")
        if not isinstance(payload, Mapping):
            raise EnvelopeError("payload must be an object")
        try:
            validated_payload = validate_sync_envelope(dict(payload))
        except (TypeError, ValueError) as exc:
            raise EnvelopeError("payload fails the consent-bound SKYNET sync contract") from exc
        if not isinstance(ttl_seconds, int) or isinstance(ttl_seconds, bool):
            raise EnvelopeError("ttl_seconds must be an integer")
        if ttl_seconds < 1 or ttl_seconds > MAX_TTL_SECONDS:
            raise EnvelopeError("ttl_seconds outside allowed range")
        issued = int(time.time()) if now is None else int(now)
        envelope: dict[str, Any] = {
            "protocol": "skynet.sync",
            "version": PROTOCOL_VERSION,
            "message_id": str(uuid.uuid4()),
            "sender": sender,
            "recipient": recipient,
            "key_id": key_id,
            "issued_at": issued,
            "expires_at": issued + ttl_seconds,
            "nonce": secrets.token_urlsafe(24),
            "payload": validated_payload,
        }
        try:
            unsigned_bytes = _canonical(envelope)
        except (TypeError, ValueError) as exc:
            raise EnvelopeError("payload is not canonical JSON data") from exc
        if len(unsigned_bytes) + 80 > MAX_ENVELOPE_BYTES:
            raise EnvelopeError("envelope exceeds maximum size")
        key = self._key(sender, key_id)
        envelope["signature"] = hmac.new(
            key, unsigned_bytes, hashlib.sha256
        ).hexdigest()
        return envelope

    def queue_outbound(
        self, sender: str, recipient: str, payload: Mapping[str, Any],
        key_id: str, ttl_seconds: int = 300, now: int | None = None,
    ) -> str:
        envelope = self.create_envelope(
            sender, recipient, payload, key_id, ttl_seconds, now
        )
        message_id = envelope["message_id"]
        encoded = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
        with self._db:
            self._db.execute(
                """INSERT INTO sync_outbox
                   (message_id,recipient,envelope_json,state,created_at)
                   VALUES (?,?,?,'queued',?)""",
                (message_id, recipient, encoded, envelope["issued_at"]),
            )
        return message_id

    def pending_outbound(self, limit: int = 100) -> list[dict[str, Any]]:
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        rows = self._db.execute(
            "SELECT envelope_json FROM sync_outbox "
            "WHERE state='queued' ORDER BY created_at LIMIT ?", (limit,)
        ).fetchall()
        return [json.loads(row["envelope_json"]) for row in rows]

    def mark_sent(self, message_id: str, now: int | None = None) -> bool:
        sent_at = int(time.time()) if now is None else int(now)
        with self._db:
            cursor = self._db.execute(
                "UPDATE sync_outbox SET state='sent',sent_at=? "
                "WHERE message_id=? AND state='queued'",
                (sent_at, message_id),
            )
        return cursor.rowcount == 1

    def _verify(
        self, envelope: Mapping[str, Any], local_peer_id: str,
        allowed_peers: Iterable[str], now: int,
    ) -> tuple[str, str, str, Mapping[str, Any]]:
        if not isinstance(envelope, Mapping):
            raise EnvelopeError("envelope must be an object")
        try:
            encoded = _canonical(envelope)
        except (TypeError, ValueError) as exc:
            raise EnvelopeError("envelope is not valid canonical JSON data") from exc
        if len(encoded) > MAX_ENVELOPE_BYTES:
            raise EnvelopeError("envelope exceeds maximum size")
        required = {
            "protocol", "version", "message_id", "sender", "recipient",
            "key_id", "issued_at", "expires_at", "nonce", "payload", "signature",
        }
        if set(envelope) != required:
            raise EnvelopeError("unexpected or missing envelope fields")
        if envelope["protocol"] != "skynet.sync" or envelope["version"] != PROTOCOL_VERSION:
            raise EnvelopeError("unsupported protocol version")
        sender = envelope["sender"]
        recipient = envelope["recipient"]
        key_id = envelope["key_id"]
        message_id = envelope["message_id"]
        nonce = envelope["nonce"]
        if not all(isinstance(v, str) and 1 <= len(v) <= 128
                   for v in (sender, recipient, key_id, message_id, nonce)):
            raise EnvelopeError("invalid identity, key, message id or nonce")
        if sender not in set(allowed_peers):
            raise AuthenticationError("sender is not an approved peer")
        if recipient != local_peer_id:
            raise AuthenticationError("message is addressed to another device")
        issued = envelope["issued_at"]
        expires = envelope["expires_at"]
        if any(not isinstance(v, int) or isinstance(v, bool) for v in (issued, expires)):
            raise EnvelopeError("invalid timestamps")
        if expires <= issued or expires - issued > MAX_TTL_SECONDS:
            raise EnvelopeError("invalid message lifetime")
        if issued > now + MAX_CLOCK_SKEW_SECONDS:
            raise EnvelopeError("message timestamp is in the future")
        if expires <= now:
            raise EnvelopeError("message has expired")
        payload = envelope["payload"]
        if not isinstance(payload, Mapping):
            raise EnvelopeError("payload must be an object")
        try:
            payload = validate_sync_envelope(dict(payload))
        except (TypeError, ValueError) as exc:
            raise EnvelopeError("payload fails the consent-bound SKYNET sync contract") from exc
        signature = envelope["signature"]
        if not isinstance(signature, str) or len(signature) != 64:
            raise AuthenticationError("invalid signature format")
        key = self._key(sender, key_id)
        expected = hmac.new(key, _canonical(_unsigned(envelope)), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise AuthenticationError("message signature is invalid")
        return message_id, sender, nonce, payload

    def receive(
        self, envelope: Mapping[str, Any], local_peer_id: str,
        allowed_peers: Iterable[str], now: int | None = None,
    ) -> ReceiveResult:
        current = int(time.time()) if now is None else int(now)
        message_id, sender, nonce, _ = self._verify(
            envelope, local_peer_id, allowed_peers, current
        )
        encoded = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
        try:
            with self._db:
                self._db.execute(
                    """INSERT INTO sync_inbox
                       (message_id,sender,recipient,nonce,envelope_json,state,received_at)
                       VALUES (?,?,?,?,?,'pending',?)""",
                    (message_id, sender, local_peer_id, nonce, encoded, current),
                )
        except sqlite3.IntegrityError:
            existing = self._db.execute(
                "SELECT sender,envelope_json FROM sync_inbox WHERE message_id=?",
                (message_id,),
            ).fetchone()
            if existing:
                if existing["sender"] == sender and existing["envelope_json"] == encoded:
                    return ReceiveResult("duplicate", message_id)
                raise ReplayError("message id was reused with different content or sender")
            raise ReplayError("sender nonce has already been consumed")
        return ReceiveResult("accepted", message_id)

    def apply_pending(self, handler: ApplyHandler, limit: int = 100) -> list[str]:
        """Apply durable inbox rows; handler must be idempotent by message_id.

        A handler exception leaves the row pending for retry. The handler
        should atomically record message_id with its domain changes where
        possible, because process death can occur between handler success
        and the inbox acknowledgement.
        """
        if not callable(handler):
            raise TypeError("handler must be callable")
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        rows = self._db.execute(
            "SELECT message_id,sender,envelope_json FROM sync_inbox "
            "WHERE state='pending' ORDER BY received_at LIMIT ?", (limit,)
        ).fetchall()
        applied: list[str] = []
        for row in rows:
            envelope = json.loads(row["envelope_json"])
            handler(row["message_id"], row["sender"], envelope["payload"])
            with self._db:
                self._db.execute(
                    "UPDATE sync_inbox SET state='applied',applied_at=? "
                    "WHERE message_id=? AND state='pending'",
                    (int(time.time()), row["message_id"]),
                )
            applied.append(row["message_id"])
        return applied

    def inbox_counts(self) -> dict[str, int]:
        rows = self._db.execute(
            "SELECT state,COUNT(*) AS amount FROM sync_inbox GROUP BY state"
        ).fetchall()
        counts = {"pending": 0, "applied": 0}
        counts.update({row["state"]: row["amount"] for row in rows})
        return counts
