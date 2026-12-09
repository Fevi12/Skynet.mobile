"""Authorization-metadata validation for defensive asset assessments.

This module checks declared scope fields only. It does not authenticate the
approver, verify a cryptographic signature, scan networks, launch tools,
resolve targets or perform security testing. A valid result is not execution
permission.
"""
from __future__ import annotations

import ipaddress
import re
from datetime import datetime, timedelta, timezone
from typing import Any

ALLOWED_CHECKS = {
    "asset_inventory",
    "tls_configuration",
    "http_security_headers",
    "dependency_review",
}
MAX_SCOPE_HOURS = 24
MAX_TARGETS = 20
DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)(?:\.(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?))*$")


def _aware_time(value: Any, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _exact_target(value: Any) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("Each target must be an exact IP address or hostname")
    if any(token in value for token in ("*", "/", "://", ":", "@", " ")):
        raise ValueError("Wildcards, ranges, URLs, ports and paths are not allowed")
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        if not DOMAIN_RE.fullmatch(value) or "." not in value:
            raise ValueError("Target must be an exact IP address or fully qualified hostname")
        return value.lower()


def validate_assessment_scope(scope: dict[str, Any], *, now: datetime | None = None) -> dict[str, Any]:
    """Validate a signed-off, time-bounded defensive assessment scope."""
    if not isinstance(scope, dict):
        raise ValueError("Scope must be an object")
    scope_id = scope.get("scope_id")
    owner = scope.get("asset_owner")
    purpose = scope.get("purpose")
    if not isinstance(scope_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,63}", scope_id):
        raise ValueError("Invalid scope_id")
    for field, value in (("asset_owner", owner), ("purpose", purpose)):
        if not isinstance(value, str) or not value.strip() or len(value) > 300:
            raise ValueError(f"Invalid {field}")

    targets = scope.get("targets")
    if not isinstance(targets, list) or not 1 <= len(targets) <= MAX_TARGETS:
        raise ValueError("Scope must contain 1 to 20 exact targets")
    normalized_targets = [_exact_target(target) for target in targets]
    if len(set(normalized_targets)) != len(normalized_targets):
        raise ValueError("Duplicate targets are not allowed")

    checks = scope.get("allowed_checks")
    if not isinstance(checks, list) or not checks or any(not isinstance(check, str) for check in checks):
        raise ValueError("At least one allowed check is required")
    if len(set(checks)) != len(checks) or set(checks) - ALLOWED_CHECKS:
        raise ValueError("Scope contains an unsupported or duplicate check")

    approval = scope.get("approval")
    if not isinstance(approval, dict) or approval.get("approved") is not True:
        raise ValueError("Explicit operator approval is required")
    approver = approval.get("approved_by")
    if not isinstance(approver, str) or not approver.strip():
        raise ValueError("Approval must identify the approver")
    approved_at = _aware_time(approval.get("approved_at"), "approval.approved_at")
    starts_at = _aware_time(scope.get("starts_at"), "starts_at")
    expires_at = _aware_time(scope.get("expires_at"), "expires_at")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise ValueError("now must include a timezone")
    current = current.astimezone(timezone.utc)
    if not starts_at <= current < expires_at:
        raise ValueError("Scope is not currently active")
    if expires_at <= starts_at or expires_at - starts_at > timedelta(hours=MAX_SCOPE_HOURS):
        raise ValueError("Scope duration must be positive and no longer than 24 hours")
    if approved_at > current or approved_at > starts_at:
        raise ValueError("Approval timestamp cannot be in the future or after scope start")

    rate = scope.get("rate_limit_per_minute")
    if type(rate) is not int or not 1 <= rate <= 30:
        raise ValueError("Rate limit must be an integer from 1 to 30 per minute")
    stop_contact = scope.get("emergency_stop_contact")
    if not isinstance(stop_contact, str) or not stop_contact.strip() or len(stop_contact) > 200:
        raise ValueError("Emergency stop contact is required")

    return {
        "schema_version": 1,
        "scope_id": scope_id,
        "asset_owner": owner.strip(),
        "purpose": purpose.strip(),
        "targets": normalized_targets,
        "allowed_checks": sorted(checks),
        "starts_at": starts_at.isoformat(),
        "expires_at": expires_at.isoformat(),
        "approved_by": approver.strip(),
        "approved_at": approved_at.isoformat(),
        "approval_signature_verified": False,
        "rate_limit_per_minute": rate,
        "emergency_stop_contact": stop_contact.strip(),
        "execution_enabled": False,
    }


def authorize_check(scope: dict[str, Any], target: str, check: str, *, now: datetime | None = None) -> bool:
    """Confirm that a requested check is within a valid scope; never executes it."""
    validated = validate_assessment_scope(scope, now=now)
    normalized_target = _exact_target(target)
    if normalized_target not in validated["targets"]:
        raise PermissionError("Target is outside the approved exact allowlist")
    if check not in validated["allowed_checks"]:
        raise PermissionError("Check is outside the approved capability set")
    return True
