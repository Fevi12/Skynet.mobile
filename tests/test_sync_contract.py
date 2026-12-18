import unittest

from skynet_core.sync_contract import (
    classify_record, record_fingerprint, validate_sync_envelope,
)


class SyncContractTests(unittest.TestCase):
    def setUp(self):
        self.record = {
            "record_id": "7d22a5f4-9c20-4df4-8a18-5e92e6a38d11",
            "record_type": "hive.note",
            "revision": 1,
            "updated_at": "2026-12-08T10:00:00Z",
            "payload": {"title": "Test note", "text": "Non-sensitive sample"},
        }
        self.envelope = {
            "schema_version": 1,
            "sync_id": "e1c2c7c9-0a8f-4f13-8c6b-b8a5a2e64e21",
            "origin_device_id": "5e6a2b6d-79b6-4f9c-9cb2-37a4b7d5b31e",
            "created_at": "2026-12-08T10:01:00Z",
            "consent": True,
            "scopes": ["hive.records"],
            "records": [self.record],
        }

    def test_valid_envelope_is_normalized(self):
        result = validate_sync_envelope(self.envelope)
        self.assertEqual(result["records"][0]["record_id"], self.record["record_id"])
        self.assertEqual(result["scopes"], ["hive.records"])

    def test_consent_is_mandatory(self):
        with self.assertRaisesRegex(ValueError, "consent"):
            validate_sync_envelope({**self.envelope, "consent": False})

    def test_unknown_fields_and_types_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_sync_envelope({**self.envelope, "private_key": "never"})
        bad = {**self.envelope, "records": [{**self.record, "record_type": "shell.command"}]}
        with self.assertRaisesRegex(ValueError, "scope"):
            validate_sync_envelope(bad)

    def test_private_fields_are_rejected_recursively(self):
        bad_record = {**self.record, "payload": {"nested": {"access_token": "x"}}}
        with self.assertRaisesRegex(ValueError, "prohibited"):
            validate_sync_envelope({**self.envelope, "records": [bad_record]})

    def test_credential_and_location_key_variants_are_rejected(self):
        forbidden_payloads = [
            {"apiKey": "x"},
            {"gemini_api_key": "x"},
            {"x-goog-api-key": "x"},
            {"refreshToken": "x"},
            {"client-secret": "x"},
            {"nested": {"privateKey": "x"}},
            {"gpsCoordinates": [1, 2]},
            {"latitude": 59.9, "longitude": 10.7},
            {"filePath": "/private/example"},
            {"sessionId": "x"},
            {"bearer": "x"},
            {"authHeader": "x"},
            {"setCookie": "x"},
            {"imei": "x"},
        ]
        for payload in forbidden_payloads:
            with self.subTest(payload=payload):
                bad_record = {**self.record, "payload": payload}
                with self.assertRaisesRegex(ValueError, "prohibited"):
                    validate_sync_envelope({
                        **self.envelope, "records": [bad_record],
                    })

    def test_unhashable_record_type_is_rejected_as_validation_error(self):
        for invalid_type in ([], {}):
            with self.subTest(record_type=invalid_type):
                bad_record = {**self.record, "record_type": invalid_type}
                with self.assertRaisesRegex(ValueError, "record type"):
                    validate_sync_envelope({
                        **self.envelope, "records": [bad_record],
                    })

    def test_duplicate_record_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_sync_envelope({**self.envelope, "records": [self.record, self.record]})

    def test_record_size_and_count_are_bounded(self):
        large = {**self.record, "payload": {"text": "x" * 9000}}
        with self.assertRaises(ValueError):
            validate_sync_envelope({**self.envelope, "records": [large]})
        too_many = {**self.envelope, "records": [self.record] * 101}
        with self.assertRaises(ValueError):
            validate_sync_envelope(too_many)

    def test_payload_nesting_depth_is_bounded(self):
        payload = {"value": "safe"}
        for _ in range(9):
            payload = {"nested": payload}
        bad_record = {**self.record, "payload": payload}
        with self.assertRaisesRegex(ValueError, "nesting"):
            validate_sync_envelope({
                **self.envelope, "records": [bad_record],
            })

    def test_naive_timestamps_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            validate_sync_envelope({**self.envelope, "created_at": "2026-12-08T10:01:00"})

    def test_fingerprint_is_stable(self):
        self.assertEqual(record_fingerprint(self.record), record_fingerprint(dict(self.record)))

    def test_conflicts_never_silently_overwrite_equal_revision(self):
        incoming = {**self.record, "payload": {"title": "Different"}}
        self.assertEqual(classify_record(self.record, self.record), "duplicate")
        self.assertEqual(classify_record(self.record, incoming), "conflict")
        self.assertEqual(classify_record(self.record, {**incoming, "revision": 2}),
                         "accept_incoming")
        self.assertEqual(classify_record({**self.record, "revision": 2}, incoming),
                         "keep_existing")


if __name__ == "__main__":
    unittest.main()
