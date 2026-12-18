"""Validated, consent-bound sync envelopes; this module performs no network I/O.

The contract is deliberately transport-neutral. It validates bounded records and
provides deterministic duplicate/conflict classification before a future
authenticated transport is enabled.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
import uuid
from typing import Any

MAX_RECORDS = 100
MAX_ENVELOPE_BYTES = 1_000_000
MAX_RECORD_BYTES = 64_000
MAX_PAYLOAD_DEPTH = 8
ALLOWED_TYPES = {"hive.note", "mind.memory", "status.snapshot"}
REQUIRED_SCOPES = {
    "hive.note": "hive.records",
    "mind.memory": "mind.records",
    "status.snapshot": "status.read",
}
_FORBIDDEN_KEYS = {
    "password", "passwd", "secret", "token", "access_token", "refresh_token",
    "private_key", "seed", "account_number", "phone_number", "imei",
    "android_id", "precise_location", "gps_coordinates", "absolute_path",
    "api_key", "gemini_api_key", "openai_api_key", "authorization",
    "cookie", "client_secret", "credentials", "credential", "file_path",
    "latitude", "longitude", "coordinates", "geolocation", "imei",
    "session_id", "bearer", "auth_header", "set_cookie",
}
_FORBIDDEN_NORMALIZED_KEYS = {key.replace("_", "") for key in _FORBIDDEN_KEYS}


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _timestamp(value: Any, field: str) -> str:
    if not isinstance(value, str) or len(value) > 40:
        raise ValueError(f"{field} must be a bounded timezone-aware ISO timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return value


def _uuid(value: Any, field: str) -> str:
    try:
        return str(uuid.UUID(value))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError(f"{field} must be a UUID") from exc


def _check_payload(value: Any, depth: int = 0) -> None:
    if depth > MAX_PAYLOAD_DEPTH:
        raise ValueError("payload nesting exceeds 8 levels")
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str) or len(key) > 80:
                raise ValueError("payload keys must be bounded strings")
            normalized_key = "".join(char for char in key.lower() if char.isalnum())
            sensitive_name = (
                normalized_key in _FORBIDDEN_NORMALIZED_KEYS
                or any(marker in normalized_key for marker in (
                    "password", "passwd", "secret", "token", "apikey",
                    "privatekey", "credential", "accountnumber", "phonenumber",
                    "preciselocation", "gpscoordinates", "geolocation",
                    "latitude", "longitude", "coordinates", "androidid",
                ))
            )
            if sensitive_name:
                raise ValueError(f"payload contains prohibited field: {key}")
            _check_payload(child, depth + 1)
    elif isinstance(value, list):
        if len(value) > 500:
            raise ValueError("payload list exceeds 500 entries")
        for child in value:
            _check_payload(child, depth + 1)
    elif isinstance(value, str):
        if len(value) > 8192:
            raise ValueError("payload string exceeds 8192 characters")
    elif value is None or type(value) in (bool, int, float):
        if isinstance(value, float) and (value != value or abs(value) == float("inf")):
            raise ValueError("non-finite numbers are not allowed")
    else:
        raise ValueError("payload must contain JSON-compatible values")


def validate_sync_envelope(value: Any) -> dict[str, Any]:
    """Validate a user-consented envelope; does not authenticate or transmit it."""
    if not isinstance(value, dict) or set(value) != {
        "schema_version", "sync_id", "origin_device_id", "created_at",
        "consent", "scopes", "records",
    }:
        raise ValueError("envelope fields do not match sync schema v1")
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise ValueError("unsupported sync schema version")
    clean = dict(value)
    clean["sync_id"] = _uuid(value["sync_id"], "sync_id")
    clean["origin_device_id"] = _uuid(value["origin_device_id"], "origin_device_id")
    clean["created_at"] = _timestamp(value["created_at"], "created_at")
    if value["consent"] is not True:
        raise ValueError("explicit user consent is required")
    scopes = value["scopes"]
    if (not isinstance(scopes, list) or len(scopes) > 3
            or any(not isinstance(scope, str) for scope in scopes)
            or len(set(scopes)) != len(scopes)):
        raise ValueError("scopes must be a unique bounded list of strings")
    if any(scope not in {"hive.records", "mind.records", "status.read"} for scope in scopes):
        raise ValueError("unknown sync scope")
    records = value["records"]
    if not isinstance(records, list) or not 1 <= len(records) <= MAX_RECORDS:
        raise ValueError(f"records must contain 1 to {MAX_RECORDS} entries")
    seen = set()
    normalized = []
    for record in records:
        if not isinstance(record, dict) or set(record) != {
            "record_id", "record_type", "revision", "updated_at", "payload"
        }:
            raise ValueError("record fields do not match sync schema v1")
        record_id = _uuid(record["record_id"], "record_id")
        if record_id in seen:
            raise ValueError("duplicate record_id in envelope")
        seen.add(record_id)
        kind = record["record_type"]
        if not isinstance(kind, str) or kind not in ALLOWED_TYPES or REQUIRED_SCOPES[kind] not in scopes:
            raise ValueError("record type is not covered by an approved scope")
        revision = record["revision"]
        if type(revision) is not int or not 1 <= revision <= 2**31 - 1:
            raise ValueError("revision must be a positive bounded integer")
        updated_at = _timestamp(record["updated_at"], "updated_at")
        payload = record["payload"]
        if not isinstance(payload, dict):
            raise ValueError("record payload must be an object")
        _check_payload(payload)
        if len(_canonical(record)) > MAX_RECORD_BYTES:
            raise ValueError("record exceeds 64 KB")
        normalized.append({
            "record_id": record_id, "record_type": kind, "revision": revision,
            "updated_at": updated_at, "payload": payload,
        })
    clean["schema_version"] = 1
    clean["scopes"] = sorted(scopes)
    clean["records"] = normalized
    if len(_canonical(clean)) > MAX_ENVELOPE_BYTES:
        raise ValueError("envelope exceeds 1 MB")
    return clean


def record_fingerprint(record: dict[str, Any]) -> str:
    """Stable SHA-256 digest for a validated record."""
    return hashlib.sha256(_canonical(record)).hexdigest()


def classify_record(existing: dict[str, Any], incoming: dict[str, Any]) -> str:
    """Return duplicate, accept_incoming, keep_existing, or conflict.

    Revisions, not wall-clock timestamps, decide ordering. Equal revisions with
    different content are quarantined as conflicts instead of silently overwriting.
    """
    old_hash = record_fingerprint(existing)
    new_hash = record_fingerprint(incoming)
    if old_hash == new_hash:
        return "duplicate"
    old_revision = existing.get("revision")
    new_revision = incoming.get("revision")
    if type(old_revision) is not int or type(new_revision) is not int:
        raise ValueError("records must have integer revisions")
    if new_revision > old_revision:
        return "accept_incoming"
    if new_revision < old_revision:
        return "keep_existing"
    return "conflict"
