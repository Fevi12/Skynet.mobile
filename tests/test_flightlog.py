"""Tests for offline, bounded flight-log analysis."""
import unittest

from skynet_core.flightlog import MAX_FILE_BYTES, parse_flight_log_csv


CSV = """timestamp,latitude_deg,longitude_deg,altitude_m,battery_v,link_quality_pct
2026-12-09T10:00:00Z,59.91,10.75,120,12.1,90
2026-12-09T10:00:05Z,59.92,10.76,125,10.2,20
"""


class FlightLogTests(unittest.TestCase):
    def test_parses_log_and_reports_safety_indicators(self):
        report = parse_flight_log_csv(
            CSV,
            geofence={"min_lat": 59.90, "max_lat": 59.915, "min_lon": 10.74, "max_lon": 10.755},
        )
        self.assertEqual(report["analysis_mode"], "offline_read_only")
        self.assertFalse(report["control_commands_sent"])
        self.assertEqual(report["point_count"], 2)
        self.assertEqual(report["low_battery_points"], 1)
        self.assertEqual(report["low_link_quality_points"], 1)
        self.assertEqual(report["outside_geofence_points"], 1)

    def test_requires_timezone_aware_timestamps(self):
        invalid = CSV.replace("2026-12-09T10:00:00Z", "2026-12-09T10:00:00")
        with self.assertRaisesRegex(ValueError, "timezone"):
            parse_flight_log_csv(invalid)

    def test_rejects_invalid_coordinates(self):
        invalid = CSV.replace("59.91,10.75", "95,10.75")
        with self.assertRaisesRegex(ValueError, "Latitude"):
            parse_flight_log_csv(invalid)

    def test_rejects_non_finite_measurements(self):
        invalid = CSV.replace("12.1,90", "NaN,90")
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            parse_flight_log_csv(invalid)

    def test_rejects_missing_columns(self):
        with self.assertRaisesRegex(ValueError, "Missing required columns"):
            parse_flight_log_csv("timestamp,latitude_deg\n2026-12-09T10:00:00Z,59.9\n")

    def test_rejects_oversized_input(self):
        with self.assertRaisesRegex(ValueError, "2 MB"):
            parse_flight_log_csv("x" * (MAX_FILE_BYTES + 1))

    def test_rejects_empty_data_rows(self):
        with self.assertRaisesRegex(ValueError, "no telemetry rows"):
            parse_flight_log_csv("timestamp,latitude_deg,longitude_deg,altitude_m,battery_v,link_quality_pct\n")

    def test_warns_on_non_monotonic_timestamps(self):
        invalid_order = CSV.replace(
            "2026-12-09T10:00:05Z,59.92",
            "2026-12-09T09:59:55Z,59.92",
        )
        report = parse_flight_log_csv(invalid_order)
        self.assertEqual(len(report["warnings"]), 1)
        self.assertIn("Non-monotonic", report["warnings"][0])


if __name__ == "__main__":
    unittest.main()
