"""Consent-bound, bounded local HIVE export/import envelopes.

This module never opens a network connection. It exports only explicitly selected
records and imports copies transactionally without overwriting existing records.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import hmac
import json
from pathlib import Path
import re
import uuid
from typing import Any

MAX_ENVELOPE_BYTES = 1024 * 1024
MAX_RECORDS = 100
MAX_CONTENT_BYTES = 16 * 1024
MAX_TITLE_CHARS = 200
MAX_SOURCE_TYPE_CHARS = 48
MAX_SOURCE_REF_CHARS = 256
_ALLOWED_SYSTEMS = {"termux-hive"}
_ALLOWED_SCOPES = {"hive-records"}
_TOP_KEYS = {"schema_version", "export_id", "created_at", "source", "consent", "records"}
_RECORD_KEYS = {"record_id", "title", "source_type", "source_ref", "content_sha256", "created_at", "content"}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _timestamp(value: Any, field: str) -> str:
    if (not isinstance(value, str) or len(value) > 40
            or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value)):
        raise ValueError(f"{field} must be an RFC 3339 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an RFC 3339 timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone")
    return value


def _sha256(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def _validate_source_ref(value: Any) -> str:
    if (not isinstance(value, str) or not re.fullmatch(r"hive-record:[A-Za-z0-9._:-]{1,128}", value)):
        raise ValueError("source_ref must be a bounded HIVE record reference")
    return value


def validate_envelope(envelope: Any) -> dict[str, Any]:
    """Validate structural, privacy, consent, size, and digest constraints."""
    if not isinstance(envelope, dict) or set(envelope) != _TOP_KEYS:
        raise ValueError("invalid envelope fields")
    if envelope["schema_version"] != 1 or type(envelope["schema_version"]) is not int:
        raise ValueError("unsupported schema_version")
    try:
        uuid.UUID(envelope["export_id"])
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("export_id must be a UUID") from exc
    _timestamp(envelope["created_at"], "created_at")

    source = envelope["source"]
    if not isinstance(source, dict) or set(source) != {"system", "device_id"}:
        raise ValueError("invalid source metadata")
    if not isinstance(source["system"], str) or source["system"] not in _ALLOWED_SYSTEMS:
        raise ValueError("unsupported source system")
    try:
        uuid.UUID(source["device_id"])
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("device_id must be a UUID") from exc

    consent = envelope["consent"]
    if (not isinstance(consent, dict) or set(consent) != {"user_selected", "scope"}
            or consent["user_selected"] is not True
            or not isinstance(consent["scope"], str)
            or consent["scope"] not in _ALLOWED_SCOPES):
        raise ValueError("explicit user consent for hive-records is required")

    records = envelope["records"]
    if not isinstance(records, list) or not 1 <= len(records) <= MAX_RECORDS:
        raise ValueError("records must contain between 1 and 100 entries")
    seen: set[str] = set()
    for record in records:
        if not isinstance(record, dict) or set(record) != _RECORD_KEYS:
            raise ValueError("invalid record fields")
        record_id = record["record_id"]
        if not isinstance(record_id, str) or not record_id.strip() or len(record_id) > 128:
            raise ValueError("invalid record_id")
        if record_id in seen:
            raise ValueError("duplicate record_id")
        seen.add(record_id)
        if not isinstance(record["title"], str) or not record["title"].strip() or len(record["title"]) > MAX_TITLE_CHARS:
            raise ValueError("invalid title")
        if not isinstance(record["source_type"], str) or not record["source_type"].strip() or len(record["source_type"]) > MAX_SOURCE_TYPE_CHARS:
            raise ValueError("invalid source_type")
        _validate_source_ref(record["source_ref"])
        _timestamp(record["created_at"], "record.created_at")
        content = record["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("record content must be non-empty text")
        if len(content.encode("utf-8")) > MAX_CONTENT_BYTES:
            raise ValueError("record content exceeds 16 KiB UTF-8")
        digest = record["content_sha256"]
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError("invalid content_sha256")
        if not hmac.compare_digest(digest, _sha256(content)):
            raise ValueError("content hash mismatch")

    encoded = json.dumps(envelope, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(encoded) > MAX_ENVELOPE_BYTES:
        raise ValueError("envelope exceeds 1 MiB")
    return envelope


def create_hive_export(hive: Any, source_ids: list[str], device_id: str,
                       consent_confirmed: bool = False) -> dict[str, Any]:
    """Build an export from an explicit list of source IDs after user confirmation."""
    if consent_confirmed is not True:
        raise ValueError("explicit export confirmation is required")
    if not isinstance(source_ids, list) or not 1 <= len(source_ids) <= MAX_RECORDS:
        raise ValueError("select between 1 and 100 source IDs")
    if any(not isinstance(item, str) or not item.strip() or len(item) > 128 for item in source_ids):
        raise ValueError("source IDs must be non-empty strings of at most 128 characters")
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("duplicate source IDs are not allowed")
    if not isinstance(device_id, str):
        raise ValueError("device_id must be a UUID")
    try:
        uuid.UUID(device_id)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("device_id must be a UUID") from exc

    records = []
    for source_id in source_ids:
        source = hive.get_source(source_id)
        if source is None:
            raise ValueError(f"selected source not found: {source_id}")
        content = source["content"]
        # Never serialize or hash a local source ID: it may be a private path,
        # and a digest of a predictable path can be guessed offline. Generate
        # an independent random reference for this export instead.
        opaque_id = uuid.uuid4().hex
        records.append({
            "record_id": "hive-" + opaque_id,
            "title": source["title"],
            "source_type": source["source_type"][:MAX_SOURCE_TYPE_CHARS],
            "source_ref": "hive-record:" + opaque_id,
            "content_sha256": _sha256(content),
            "created_at": _timestamp(source["observed_at"], "source.observed_at"),
            "content": content,
        })
    envelope = {
        "schema_version": 1,
        "export_id": str(uuid.uuid4()),
        "created_at": _utc_now(),
        "source": {"system": "termux-hive", "device_id": device_id},
        "consent": {"user_selected": True, "scope": "hive-records"},
        "records": records,
    }
    return validate_envelope(envelope)


def import_hive_export(hive: Any, envelope: Any,
                       consent_confirmed: bool = False) -> dict[str, Any]:
    """Import a verified export as a copy; repeated imports are idempotent."""
    if consent_confirmed is not True:
        raise ValueError("explicit import confirmation is required")
    payload = validate_envelope(envelope)
    db = hive.db
    db.execute("""
        CREATE TABLE IF NOT EXISTS hive_imports (
            export_id TEXT PRIMARY KEY,
            imported_at TEXT NOT NULL,
            source_device_id TEXT NOT NULL,
            record_count INTEGER NOT NULL
        )
    """)
    prior = db.execute("SELECT record_count FROM hive_imports WHERE export_id=?",
                       (payload["export_id"],)).fetchone()
    if prior is not None:
        return {"status": "already_imported", "imported": 0,
                "export_id": payload["export_id"]}

    now = _utc_now()
    imported_ids = []
    try:
        with db:
            for record in payload["records"]:
                source_id = "import-" + payload["export_id"] + "-" + hashlib.sha256(
                    record["record_id"].encode("utf-8")
                ).hexdigest()[:16]
                metadata = {
                    "imported": True,
                    "export_id": payload["export_id"],
                    "source_device_id": payload["source"]["device_id"],
                    "source_ref": record["source_ref"],
                    "content_sha256": record["content_sha256"],
                }
                db.execute("""
                    INSERT INTO hive_sources
                      (source_id,title,source_type,observed_at,content,metadata_json,ingested_at)
                    VALUES (?,?,?,?,?,?,?)
                """, (source_id, record["title"], ("imported-" + record["source_type"])[:MAX_SOURCE_TYPE_CHARS],
                      record["created_at"], record["content"],
                      json.dumps(metadata, ensure_ascii=False, sort_keys=True), now))
                imported_ids.append(source_id)
            db.execute("""
                INSERT INTO hive_imports(export_id,imported_at,source_device_id,record_count)
                VALUES (?,?,?,?)
            """, (payload["export_id"], now, payload["source"]["device_id"], len(imported_ids)))
    except Exception:
        raise
    return {"status": "imported", "imported": len(imported_ids),
            "export_id": payload["export_id"], "source_ids": imported_ids}
