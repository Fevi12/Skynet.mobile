import sqlite3
import tempfile
import unittest
from pathlib import Path

from skynet_core.godseye import GeoEvent, GodsEyeStore


class GeoEventTests(unittest.TestCase):
    def event(self, **overrides):
        values = {
            "event_id": "evt-1",
            "entity_id": "asset-1",
            "event_type": "event",
            "geometry": {"type": "Point", "coordinates": [10.75, 59.91]},
            "observed_at": "2026-12-04T10:00:00Z",
            "source_id": "source-1",
            "source_type": "public_feed",
            "evidence_class": "measurement",
            "confidence": 0.8,
            "sensitivity": "public",
        }
        values.update(overrides)
        return GeoEvent(**values)

    def test_normalizes_timestamps_to_utc(self):
        event = self.event(observed_at="2026-12-04T11:00:00+01:00")
        self.assertEqual(event.observed_at, "2026-12-04T10:00:00Z")

    def test_rejects_timezone_naive_timestamp(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            self.event(observed_at="2026-12-04T10:00:00")

    def test_rejects_out_of_range_coordinates(self):
        with self.assertRaisesRegex(ValueError, "WGS84"):
            self.event(geometry={"type": "Point", "coordinates": [181, 59]})

    def test_rejects_non_finite_coordinates(self):
        with self.assertRaises(ValueError):
            self.event(geometry={"type": "Point", "coordinates": [float("nan"), 59]})

    def test_preserves_valid_altitude_and_rejects_invalid_altitude(self):
        event = self.event(geometry={"type": "Point", "coordinates": [10.75, 59.91, 125.5]})
        self.assertEqual(event.geometry["coordinates"], [10.75, 59.91, 125.5])
        for altitude in (True, float("nan"), float("inf"), "high"):
            with self.subTest(altitude=altitude), self.assertRaises(ValueError):
                self.event(geometry={"type": "Point", "coordinates": [10.75, 59.91, altitude]})

    def test_rejects_invalid_confidence(self):
        with self.assertRaisesRegex(ValueError, "confidence"):
            self.event(confidence=1.1)

    def test_bounds_geojson_geometry_size_and_dimensions(self):
        with self.assertRaisesRegex(ValueError, "2D or 3D"):
            self.event(geometry={"type": "Point", "coordinates": [10, 59, 2, 100]})
        with self.assertRaisesRegex(ValueError, "2 to 1000"):
            self.event(geometry={"type": "LineString", "coordinates": [[10, 59]] * 1001})
        with self.assertRaisesRegex(ValueError, "strict GeoJSON"):
            self.event(geometry={"type": "Point", "coordinates": [10, 59], "private": "ignored"})

    def test_rejects_non_string_enum_values_and_non_finite_confidence(self):
        for overrides in (
            {"event_type": []},
            {"source_type": []},
            {"evidence_class": []},
            {"sensitivity": []},
            {"confidence": float("nan")},
            {"confidence": float("inf")},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                self.event(**overrides)

    def test_rejects_unsupported_geometry(self):
        with self.assertRaisesRegex(ValueError, "Point or LineString"):
            self.event(geometry={"type": "Polygon", "coordinates": []})


class GodsEyeStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "geo.sqlite3"
        self.store = GodsEyeStore(self.db)
        self.addCleanup(self.store.close)

    def event(self, event_id, entity_id, observed_at):
        return GeoEvent(
            event_id=event_id, entity_id=entity_id, event_type="event",
            geometry={"type": "Point", "coordinates": [10.75, 59.91]},
            observed_at=observed_at, source_id=f"source-{event_id}",
            source_type="demo", evidence_class="unknown", sensitivity="public",
        )

    def test_add_and_query_events_in_time_order(self):
        self.store.add_event(self.event("evt-2", "asset-1", "2026-12-04T12:00:00Z"))
        self.store.add_event(self.event("evt-1", "asset-1", "2026-12-04T10:00:00Z"))
        hits = self.store.query_events()
        self.assertEqual([item.event_id for item in hits], ["evt-1", "evt-2"])

    def test_filters_by_time_and_entity(self):
        self.store.add_event(self.event("evt-1", "asset-1", "2026-12-04T10:00:00Z"))
        self.store.add_event(self.event("evt-2", "asset-2", "2026-12-04T12:00:00Z"))
        hits = self.store.query_events(start="2026-12-04T11:00:00Z", entity_id="asset-2")
        self.assertEqual([item.event_id for item in hits], ["evt-2"])

    def test_event_ids_are_immutable_and_duplicates_are_rejected(self):
        self.store.add_event(self.event("evt-1", "asset-1", "2026-12-04T10:00:00Z"))
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.add_event(self.event("evt-1", "asset-2", "2026-12-04T11:00:00Z"))
        hits = self.store.query_events()
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].entity_id, "asset-1")
        self.assertEqual(hits[0].observed_at, "2026-12-04T10:00:00Z")

    def test_rejects_inverted_time_window(self):
        with self.assertRaisesRegex(ValueError, "start must not be later"):
            self.store.query_events(start="2026-12-05T00:00:00Z", end="2026-12-04T00:00:00Z")

    def test_rejects_invalid_query_limit(self):
        for value in (0, 5001, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.store.query_events(limit=value)


if __name__ == "__main__":
    unittest.main()
