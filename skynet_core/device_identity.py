"""Strict validation for public SKYNET device identity metadata.

This validates the shape of an identity record only. It does not authenticate
keys, prove device ownership, or implement pairing or network transport.
"""
from __future__ import annotations

from datetime import datetime, timezone
import re
import uuid
from typing import Any

_IDENTITY_KEYS = {
    "schema_version", "device_id", "display_name", "platform",
    "protocol_version", "public_key_fingerprint", "created_at", "capabilities",
}
_PROTOCOL = re.compile(r"^skynet-device/[0-9]+$")
_FINGERPRINT = re.compile(r"^[a-f0-9]{64}$")
_CAPABILITY = re.compile(r"^[a-z][a-z0-9-]{0,31}$")
_RFC3339 = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"([.][0-9]{1,6})?(Z|[+-]([01][0-9]|2[0-3]):[0-5][0-9])$"
)

def validate_device_identity(value: Any) -> dict[str, Any]:
    """Validate and return a public identity record; reject all unknown fields."""
    if not isinstance(value, dict) or set(value) != _IDENTITY_KEYS:
        raise ValueError("identity must contain exactly the public v1 fields")
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise ValueError("unsupported identity schema version")
    try:
        device_id = str(uuid.UUID(value["device_id"]))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("device_id must be a UUID") from exc
    display_name = value["display_name"]
    if (not isinstance(display_name, str) or not display_name.strip()
            or len(display_name) > 48 or any(ord(char) < 32 or ord(char) == 127 for char in display_name)):
        raise ValueError("display_name must be 1 to 48 printable characters")
    if not isinstance(value["platform"], str) or value["platform"] not in {"android", "termux"}:
        raise ValueError("unsupported device platform")
    protocol = value["protocol_version"]
    if not isinstance(protocol, str) or len(protocol) > 32 or not _PROTOCOL.fullmatch(protocol):
        raise ValueError("invalid protocol_version")
    fingerprint = value["public_key_fingerprint"]
    if not isinstance(fingerprint, str) or not _FINGERPRINT.fullmatch(fingerprint):
        raise ValueError("public_key_fingerprint must be lowercase SHA-256 hex")
    timestamp = value["created_at"]
    if not isinstance(timestamp, str) or len(timestamp) > 40 or not _RFC3339.fullmatch(timestamp):
        raise ValueError("created_at must be a bounded RFC 3339 timestamp")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("created_at must be a valid RFC 3339 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("created_at must include a timezone")
    capabilities = value["capabilities"]
    if not isinstance(capabilities, list) or len(capabilities) > 16:
        raise ValueError("capabilities must be a list of at most 16 entries")
    if any(not isinstance(item, str) or not _CAPABILITY.fullmatch(item) for item in capabilities):
        raise ValueError("invalid capability identifier")
    if len(set(capabilities)) != len(capabilities):
        raise ValueError("capabilities must be unique")
    return {
        "schema_version": 1,
        "device_id": device_id,
        "display_name": display_name.strip(),
        "platform": value["platform"],
        "protocol_version": protocol,
        "public_key_fingerprint": fingerprint,
        "created_at": parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "capabilities": list(capabilities),
    }
