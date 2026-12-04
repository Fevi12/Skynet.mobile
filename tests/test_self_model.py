import unittest

from skynet_core.self_model import Evidence, assess_evidence, build_self_report


class SelfModelTests(unittest.TestCase):
    def test_report_distinguishes_partial_and_planned_modules(self):
        report = build_self_report([
            {"id": "hive", "name": "HIVE", "status": "foundation"},
            {"id": "voice", "status": "partial"},
            {"id": "nexus", "status": "planned"},
        ], active_inputs=["user_text"])
        self.assertFalse(report["subjective_consciousness"])
        self.assertEqual(report["module_counts"]["foundation"], 1)
        self.assertEqual(report["module_counts"]["planned"], 1)
        self.assertEqual(report["active_inputs"], ["user_text"])

    def test_invalid_module_status_is_rejected(self):
        with self.assertRaises(ValueError):
            build_self_report([{"id": "camera", "status": "working"}])

    def test_hypothesis_requires_confidence_and_stays_labelled(self):
        with self.assertRaises(ValueError):
            assess_evidence([Evidence("Person is upset", "HYPOTHESIS")])
        result = assess_evidence([
            Evidence("Person may be upset", "HYPOTHESIS", "visible posture", 0.35)
        ])
        self.assertEqual(result["items"][0]["evidence_class"], "HYPOTHESIS")
        self.assertEqual(result["counts"]["HYPOTHESIS"], 1)

    def test_rejects_invalid_evidence_types_and_boolean_confidence(self):
        for evidence in (
            Evidence(None, "SOURCE_TEXT"),
            Evidence("Claim", "SOURCE_TEXT", confidence=True),
            Evidence("Claim", "SOURCE_TEXT", confidence=float("nan")),
            Evidence("Claim", "SOURCE_TEXT", confidence=float("inf")),
            Evidence("Claim", "SOURCE_TEXT", source=None),
        ):
            with self.subTest(evidence=evidence):
                with self.assertRaises(ValueError):
                    assess_evidence([evidence])

    def test_self_report_normalizes_timestamp_and_rejects_duplicate_modules(self):
        report = build_self_report(
            [{"id": "hive", "status": "present"}],
            observed_at="2026-12-04T11:00:00+01:00",
        )
        self.assertEqual(report["observed_at"], "2026-12-04T10:00:00Z")
        with self.assertRaisesRegex(ValueError, "unique"):
            build_self_report([
                {"id": "hive", "status": "present"},
                {"id": "hive", "status": "partial"},
            ])

    def test_self_report_rejects_naive_timestamps_and_invalid_labels(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            build_self_report([], observed_at="2026-12-04T10:00:00")
        with self.assertRaisesRegex(ValueError, "active_inputs"):
            build_self_report([], active_inputs=["valid", None])

    def test_confidence_bounds(self):
        with self.assertRaises(ValueError):
            assess_evidence([Evidence("Measured value", "MEASUREMENT", confidence=1.5)])


if __name__ == "__main__":
    unittest.main()
