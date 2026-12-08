"""Authenticated, replay-resistant adapter for SKYNET's existing sync journal.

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
from .sync_journal import SyncJournal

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
    """HMAC peer-authentication adapter over the existing SyncJournal.

    SyncJournal remains the single source of truth for durable consent-bound
    inbox/outbox records, retries, digests and acknowledgements. This class
    adds authenticated outer envelopes and a separate replay/apply ledger.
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
        self._journal = SyncJournal(self._db)
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS auth_sync_outbound (
                sync_id TEXT PRIMARY KEY,
                message_id TEXT NOT NULL UNIQUE,
                recipient TEXT NOT NULL,
                envelope_json TEXT NOT NULL,
                created_at INTEGER NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('queued','sent')),
                sent_at INTEGER,
                acknowledgement_json TEXT
            );
            CREATE TABLE IF NOT EXISTS auth_sync_nonces (
                message_id TEXT PRIMARY KEY,
                sync_id TEXT NOT NULL,
                sender TEXT NOT NULL,
                nonce TEXT NOT NULL,
                envelope_json TEXT NOT NULL,
                received_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL DEFAULT 0,
                UNIQUE(sender, nonce)
            );
            CREATE TABLE IF NOT EXISTS auth_sync_apply (
                sync_id TEXT PRIMARY KEY,
                message_id TEXT NOT NULL,
                sender TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending','applied')),
                received_at INTEGER NOT NULL,
                applied_at INTEGER
            );
            CREATE INDEX IF NOT EXISTS auth_sync_apply_pending
                ON auth_sync_apply(state, received_at);
            """
        )
        outbound_columns = {
            row["name"] for row in self._db.execute("PRAGMA table_info(auth_sync_outbound)")
        }
        if "sent_at" not in outbound_columns:
            self._db.execute("ALTER TABLE auth_sync_outbound ADD COLUMN sent_at INTEGER")
        if "acknowledgement_json" not in outbound_columns:
            self._db.execute(
                "ALTER TABLE auth_sync_outbound ADD COLUMN acknowledgement_json TEXT"
            )
        nonce_columns = {
            row["name"] for row in self._db.execute("PRAGMA table_info(auth_sync_nonces)")
        }
        if "expires_at" not in nonce_columns:
            self._db.execute(
                "ALTER TABLE auth_sync_nonces ADD COLUMN expires_at INTEGER NOT NULL DEFAULT 0"
            )
            self._db.execute(
                "UPDATE auth_sync_nonces SET expires_at=received_at+? WHERE expires_at=0",
                (MAX_TTL_SECONDS,),
            )
        self._db.execute(
            "CREATE INDEX IF NOT EXISTS auth_sync_nonces_expiry ON auth_sync_nonces(expires_at)"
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
        envelope["signature"] = hmac.new(
            self._key(recipient, key_id), unsigned_bytes, hashlib.sha256
        ).hexdigest()
        return envelope

    def queue_outbound(
        self, sender: str, recipient: str, payload: Mapping[str, Any],
        key_id: str, ttl_seconds: int = 300, now: int | None = None,
    ) -> str:
        envelope = self.create_envelope(
            sender, recipient, payload, key_id, ttl_seconds, now
        )
        clean = envelope["payload"]
        # The existing journal enforces sync_id idempotency and owns retry state.
        journal_result = self._journal.enqueue(clean)
        sync_id = clean["sync_id"]
        existing = self._db.execute(
            "SELECT message_id,recipient,envelope_json FROM auth_sync_outbound WHERE sync_id=?",
            (sync_id,),
        ).fetchone()
        if existing:
            previous = json.loads(existing["envelope_json"])
            if (
                existing["recipient"] != recipient
                or previous["sender"] != sender
                or previous["key_id"] != key_id
            ):
                raise ReplayError("sync_id is already bound to a different peer or key")
            return existing["message_id"]
        encoded = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
        with self._db:
            self._db.execute(
                """INSERT INTO auth_sync_outbound
                   (sync_id,message_id,recipient,envelope_json,created_at,state)
                   VALUES (?,?,?,?,?,?)""",
                (sync_id, envelope["message_id"], recipient, encoded,
                 envelope["issued_at"],
                 "sent" if journal_result["state"] == "acknowledged" else "queued"),
            )
        return envelope["message_id"]

    def pending_outbound(self, limit: int = 100) -> list[dict[str, Any]]:
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        queued = self._journal.pending(limit=limit)
        result = []
        for item in queued:
            row = self._db.execute(
                "SELECT envelope_json FROM auth_sync_outbound WHERE sync_id=?",
                (item["sync_id"],),
            ).fetchone()
            # Legacy unsigned journal entries are never sent by this adapter.
            if row is not None:
                result.append(json.loads(row["envelope_json"]))
        return result

    def create_acknowledgement(
        self, received_envelope: Mapping[str, Any], local_peer_id: str,
        allowed_peers: Iterable[str], now: int | None = None,
    ) -> dict[str, Any]:
        """Create a signed receipt after receive() has accepted the envelope."""
        current = int(time.time()) if now is None else int(now)
        message_id, remote_sender, _nonce, payload = self._verify(
            received_envelope, local_peer_id, allowed_peers, current
        )
        encoded = json.dumps(received_envelope, sort_keys=True, separators=(",", ":"))
        stored = self._db.execute(
            "SELECT sender,envelope_json FROM auth_sync_nonces WHERE message_id=?",
            (message_id,),
        ).fetchone()
        if stored is None or stored["sender"] != remote_sender or stored["envelope_json"] != encoded:
            raise SyncError("cannot acknowledge a message before durable receive")
        key_id = received_envelope["key_id"]
        acknowledgement: dict[str, Any] = {
            "protocol": "skynet.sync.ack",
            "version": PROTOCOL_VERSION,
            "message_id": message_id,
            "sync_id": payload["sync_id"],
            "sender": local_peer_id,
            "recipient": remote_sender,
            "key_id": key_id,
            "accepted_at": current,
            "status": "accepted",
        }
        acknowledgement["signature"] = hmac.new(
            self._key(remote_sender, key_id), _canonical(acknowledgement),
            hashlib.sha256,
        ).hexdigest()
        return acknowledgement

    def mark_sent(
        self, message_id: str, acknowledgement: Mapping[str, Any],
        local_peer_id: str, now: int | None = None,
    ) -> bool:
        """Mark sent only after verifying the recipient's signed acknowledgement."""
        row = self._db.execute(
            "SELECT sync_id,state,envelope_json FROM auth_sync_outbound WHERE message_id=?",
            (message_id,),
        ).fetchone()
        if row is None or row["state"] != "queued":
            return False
        original = json.loads(row["envelope_json"])
        required = {
            "protocol", "version", "message_id", "sync_id", "sender",
            "recipient", "key_id", "accepted_at", "status", "signature",
        }
        if not isinstance(acknowledgement, Mapping) or set(acknowledgement) != required:
            raise AuthenticationError("acknowledgement fields are invalid")
        ack = dict(acknowledgement)
        if (
            ack["protocol"] != "skynet.sync.ack"
            or type(ack["version"]) is not int
            or ack["version"] != PROTOCOL_VERSION
            or ack["message_id"] != message_id
            or ack["sync_id"] != row["sync_id"]
            or ack["sender"] != original["recipient"]
            or ack["recipient"] != local_peer_id
            or ack["recipient"] != original["sender"]
            or ack["key_id"] != original["key_id"]
            or not isinstance(ack["status"], str)
            or ack["status"] not in {"accepted", "duplicate"}
        ):
            raise AuthenticationError("acknowledgement does not match the outbound peer/message")
        accepted_at = ack["accepted_at"]
        current = int(time.time()) if now is None else int(now)
        if (
            not isinstance(accepted_at, int) or isinstance(accepted_at, bool)
            or accepted_at < original["issued_at"]
            or accepted_at > original["expires_at"]
            or accepted_at > current + MAX_CLOCK_SKEW_SECONDS
        ):
            raise EnvelopeError("acknowledgement timestamp is outside message lifetime")
        signature = ack["signature"]
        if not isinstance(signature, str) or len(signature) != 64:
            raise AuthenticationError("acknowledgement signature format is invalid")
        try:
            acknowledgement_bytes = _canonical({
                key: value for key, value in ack.items() if key != "signature"
            })
        except (TypeError, ValueError) as exc:
            raise AuthenticationError("acknowledgement is not canonical JSON data") from exc
        expected = hmac.new(
            self._key(original["recipient"], original["key_id"]),
            acknowledgement_bytes, hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise AuthenticationError("acknowledgement signature is invalid")
        journal_row = self._db.execute(
            "SELECT digest,state FROM sync_outbox WHERE sync_id=?", (row["sync_id"],)
        ).fetchone()
        if journal_row is None:
            return False
        if journal_row["state"] == "pending":
            self._journal.acknowledge(row["sync_id"], journal_row["digest"])
        elif journal_row["state"] != "acknowledged":
            return False
        # Recover if the journal commit succeeded before the auth metadata write.
        with self._db:
            self._db.execute(
                """UPDATE auth_sync_outbound
                   SET state='sent',sent_at=?,acknowledgement_json=?
                   WHERE message_id=?""",
                (current, json.dumps(ack, sort_keys=True, separators=(",", ":")), message_id),
            )
        return True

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
        if isinstance(allowed_peers, (str, bytes)):
            raise AuthenticationError("peer allowlist must be a collection of peer IDs")
        try:
            approved_peers = set(allowed_peers)
        except TypeError as exc:
            raise AuthenticationError("peer allowlist is invalid") from exc
        if any(not isinstance(peer, str) or not peer for peer in approved_peers):
            raise AuthenticationError("peer allowlist contains an invalid identity")
        if sender not in approved_peers:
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
        expected = hmac.new(
            self._key(sender, key_id), _canonical(_unsigned(envelope)),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise AuthenticationError("message signature is invalid")
        return message_id, sender, nonce, payload

    def receive(
        self, envelope: Mapping[str, Any], local_peer_id: str,
        allowed_peers: Iterable[str], now: int | None = None,
    ) -> ReceiveResult:
        current = int(time.time()) if now is None else int(now)
        message_id, sender, nonce, payload = self._verify(
            envelope, local_peer_id, allowed_peers, current
        )
        encoded = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
        existing = self._db.execute(
            "SELECT sender,envelope_json FROM auth_sync_nonces WHERE message_id=?",
            (message_id,),
        ).fetchone()
        if existing:
            if existing["sender"] == sender and existing["envelope_json"] == encoded:
                return ReceiveResult("duplicate", message_id)
            raise ReplayError("message id was reused with different content or sender")
        nonce_row = self._db.execute(
            "SELECT message_id FROM auth_sync_nonces WHERE sender=? AND nonce=?",
            (sender, nonce),
        ).fetchone()
        if nonce_row:
            raise ReplayError("sender nonce has already been consumed")

        # Existing SyncJournal validates and durably records the inner envelope.
        self._journal.accept_inbox(payload)
        created_apply = False
        try:
            with self._db:
                self._db.execute(
                    """INSERT INTO auth_sync_nonces
                       (message_id,sync_id,sender,nonce,envelope_json,received_at,expires_at)
                       VALUES (?,?,?,?,?,?,?)""",
                    (message_id, payload["sync_id"], sender, nonce, encoded, current,
                     int(envelope["expires_at"])),
                )
                row = self._db.execute(
                    "SELECT sync_id FROM auth_sync_apply WHERE sync_id=?",
                    (payload["sync_id"],),
                ).fetchone()
                if row is None:
                    self._db.execute(
                        """INSERT INTO auth_sync_apply
                           (sync_id,message_id,sender,state,received_at)
                           VALUES (?,?,?,'pending',?)""",
                        (payload["sync_id"], message_id, sender, current),
                    )
                    created_apply = True
        except sqlite3.IntegrityError as exc:
            raise ReplayError("message or sender nonce has already been consumed") from exc
        return ReceiveResult("accepted" if created_apply else "duplicate", message_id)

    def apply_pending(self, handler: ApplyHandler, limit: int = 100) -> list[str]:
        """Apply journaled records; handler must be idempotent by message_id.

        A handler exception leaves the record pending for retry. The handler
        should atomically record message_id with its domain changes where
        possible, because process death can occur between handler success
        and the inbox acknowledgement.
        """
        if not callable(handler):
            raise TypeError("handler must be callable")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        rows = self._db.execute(
            """SELECT a.message_id,a.sender,i.envelope_json
               FROM auth_sync_apply a
               JOIN sync_inbox i ON i.sync_id=a.sync_id
               WHERE a.state='pending'
               ORDER BY a.received_at LIMIT ?""", (limit,)
        ).fetchall()
        applied: list[str] = []
        for row in rows:
            payload = json.loads(row["envelope_json"])
            handler(row["message_id"], row["sender"], payload)
            with self._db:
                self._db.execute(
                    "UPDATE auth_sync_apply SET state='applied',applied_at=? "
                    "WHERE message_id=? AND state='pending'",
                    (int(time.time()), row["message_id"]),
                )
            applied.append(row["message_id"])
        return applied

    def prune_expired_replay_records(self, now: int | None = None) -> int:
        """Bound replay-ledger growth after every stored message has expired."""
        current = int(time.time()) if now is None else int(now)
        cutoff = current - MAX_CLOCK_SKEW_SECONDS
        with self._db:
            cursor = self._db.execute(
                "DELETE FROM auth_sync_nonces WHERE expires_at < ?", (cutoff,)
            )
        return cursor.rowcount

    def record_delivery_attempt(self, sync_id: str, maximum_attempts: int = 8) -> int:
        """Increment the existing journal's bounded retry counter."""
        return self._journal.record_attempt(
            sync_id, maximum_attempts=maximum_attempts
        )

    def inbox_counts(self) -> dict[str, int]:
        rows = self._db.execute(
            "SELECT state,COUNT(*) AS amount FROM auth_sync_apply GROUP BY state"
        ).fetchall()
        counts = {"pending": 0, "applied": 0}
        counts.update({row["state"]: row["amount"] for row in rows})
        return counts
