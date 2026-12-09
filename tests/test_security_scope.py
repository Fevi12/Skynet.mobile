"""Tests for authorization-only defensive assessment scopes."""
import unittest
from datetime import datetime, timezone

from skynet_core.security_scope import authorize_check, validate_assessment_scope


NOW = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


def valid_scope():
    return {
        "scope_id": "case-2026-001",
        "asset_owner": "Example asset owner",
        "purpose": "Approved configuration review",
        "targets": ["192.0.2.10", "lab.example.org"],
        "allowed_checks": ["asset_inventory", "tls_configuration"],
        "starts_at": "2026-12-09T11:00:00Z",
        "expires_at": "2026-12-09T13:00:00Z",
        "approval": {
            "approved": True,
            "approved_by": "authorized operator",
            "approved_at": "2026-12-09T10:30:00Z",
        },
        "rate_limit_per_minute": 10,
        "emergency_stop_contact": "lab supervisor",
    }


class SecurityScopeTests(unittest.TestCase):
    def test_valid_scope_is_normalized_but_execution_stays_disabled(self):
        result = validate_assessment_scope(valid_scope(), now=NOW)
        self.assertEqual(result["targets"], ["192.0.2.10", "lab.example.org"])
        self.assertFalse(result["execution_enabled"])
        self.assertFalse(result["approval_signature_verified"])

    def test_exact_target_and_allowed_check_are_required(self):
        self.assertTrue(authorize_check(valid_scope(), "192.0.2.10", "tls_configuration", now=NOW))
        with self.assertRaises(PermissionError):
            authorize_check(valid_scope(), "192.0.2.11", "tls_configuration", now=NOW)
        with self.assertRaises(PermissionError):
            authorize_check(valid_scope(), "192.0.2.10", "exploit_execution", now=NOW)

    def test_rejects_wildcard_or_network_range(self):
        scope = valid_scope()
        scope["targets"] = ["192.0.2.0/24"]
        with self.assertRaisesRegex(ValueError, "Wildcards"):
            validate_assessment_scope(scope, now=NOW)
        scope["targets"] = ["*.example.org"]
        with self.assertRaises(ValueError):
            validate_assessment_scope(scope, now=NOW)

    def test_rejects_missing_approval(self):
        scope = valid_scope()
        scope["approval"]["approved"] = False
        with self.assertRaisesRegex(ValueError, "approval"):
            validate_assessment_scope(scope, now=NOW)

    def test_rejects_expired_scope(self):
        scope = valid_scope()
        scope["expires_at"] = "2026-12-09T11:59:00Z"
        with self.assertRaisesRegex(ValueError, "not currently active"):
            validate_assessment_scope(scope, now=NOW)

    def test_rejects_unsupported_capability(self):
        scope = valid_scope()
        scope["allowed_checks"].append("credential_dump")
        with self.assertRaisesRegex(ValueError, "unsupported"):
            validate_assessment_scope(scope, now=NOW)

    def test_rejects_scope_longer_than_24_hours(self):
        scope = valid_scope()
        scope["expires_at"] = "2026-12-10T12:00:01Z"
        with self.assertRaisesRegex(ValueError, "24 hours"):
            validate_assessment_scope(scope, now=NOW)

    def test_rejects_unbounded_rate_limit(self):
        scope = valid_scope()
        scope["rate_limit_per_minute"] = 1000
        with self.assertRaisesRegex(ValueError, "Rate limit"):
            validate_assessment_scope(scope, now=NOW)


if __name__ == "__main__":
    unittest.main()
