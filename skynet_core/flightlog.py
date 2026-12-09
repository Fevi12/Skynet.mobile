"""Bounded, offline CSV flight-log analysis for SKYNET.

This module never connects to or controls a vehicle. It parses user-supplied
telemetry exports and returns safety-oriented summaries only.
"""
from __future__ import annotations

import csv
import io
import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any

MAX_FILE_BYTES = 2_000_000
MAX_ROWS = 50_000
REQUIRED_COLUMNS = {
    "timestamp",
    "latitude_deg",
    "longitude_deg",
    "altitude_m",
    "battery_v",
    "link_quality_pct",
}


@dataclass(frozen=True)
class FlightPoint:
    timestamp: datetime
    latitude_deg: float
    longitude_deg: float
    altitude_m: float
    battery_v: float
    link_quality_pct: float


def _number(value: str, field: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric value for {field}") from exc
    if not math.isfinite(result):
        raise ValueError(f"Non-finite numeric value for {field}")
    return result


def _timestamp(value: str) -> datetime:
    try:
        result = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError("Timestamp must be ISO-8601 with a timezone") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("Timestamp must include a timezone")
    return result


def _validate_geofence(geofence: dict[str, Any] | None) -> tuple[float, float, float, float] | None:
    if geofence is None:
        return None
    if not isinstance(geofence, dict):
        raise ValueError("Geofence must be an object")
    keys = ("min_lat", "max_lat", "min_lon", "max_lon")
    if any(key not in geofence for key in keys):
        raise ValueError("Geofence requires min_lat, max_lat, min_lon and max_lon")
    values = tuple(_number(str(geofence[key]), key) for key in keys)
    min_lat, max_lat, min_lon, max_lon = values
    if not (-90 <= min_lat < max_lat <= 90):
        raise ValueError("Invalid geofence latitude bounds")
    if not (-180 <= min_lon < max_lon <= 180):
        raise ValueError("Invalid geofence longitude bounds")
    return values


def parse_flight_log_csv(
    content: str,
    *,
    geofence: dict[str, Any] | None = None,
    low_battery_v: float = 10.5,
    low_link_quality_pct: float = 25.0,
) -> dict[str, Any]:
    """Parse a bounded CSV export and return a non-controlling safety summary."""
    if not isinstance(content, str):
        raise ValueError("Flight log content must be text")
    if len(content.encode("utf-8")) > MAX_FILE_BYTES:
        raise ValueError("Flight log exceeds the 2 MB limit")
    battery_threshold = _number(str(low_battery_v), "low_battery_v")
    link_threshold = _number(str(low_link_quality_pct), "low_link_quality_pct")
    if not 0 < battery_threshold <= 100:
        raise ValueError("Battery threshold must be between 0 and 100")
    if not 0 <= link_threshold <= 100:
        raise ValueError("Link threshold must be between 0 and 100")
    fence = _validate_geofence(geofence)

    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames:
        raise ValueError("Flight log CSV has no header")
    headers = [header.strip() if header else "" for header in reader.fieldnames]
    if len(headers) != len(set(headers)):
        raise ValueError("Flight log CSV contains duplicate columns")
    missing = REQUIRED_COLUMNS.difference(headers)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))

    points: list[FlightPoint] = []
    warnings: list[str] = []
    low_battery = 0
    low_link = 0
    outside_fence = 0
    previous_timestamp: datetime | None = None

    for row_number, raw in enumerate(reader, start=2):
        if row_number - 1 > MAX_ROWS:
            raise ValueError("Flight log exceeds the 50,000 row limit")
        row = {(key.strip() if key else ""): value for key, value in raw.items()}
        point = FlightPoint(
            timestamp=_timestamp(row.get("timestamp", "")),
            latitude_deg=_number(row.get("latitude_deg", ""), "latitude_deg"),
            longitude_deg=_number(row.get("longitude_deg", ""), "longitude_deg"),
            altitude_m=_number(row.get("altitude_m", ""), "altitude_m"),
            battery_v=_number(row.get("battery_v", ""), "battery_v"),
            link_quality_pct=_number(row.get("link_quality_pct", ""), "link_quality_pct"),
        )
        if not -90 <= point.latitude_deg <= 90:
            raise ValueError(f"Latitude out of range on CSV row {row_number}")
        if not -180 <= point.longitude_deg <= 180:
            raise ValueError(f"Longitude out of range on CSV row {row_number}")
        if not -1000 <= point.altitude_m <= 100_000:
            raise ValueError(f"Altitude out of supported range on CSV row {row_number}")
        if not 0 <= point.battery_v <= 100:
            raise ValueError(f"Battery value out of supported range on CSV row {row_number}")
        if not 0 <= point.link_quality_pct <= 100:
            raise ValueError(f"Link quality out of range on CSV row {row_number}")

        if previous_timestamp and point.timestamp < previous_timestamp:
            warnings.append(f"Non-monotonic timestamp at CSV row {row_number}")
        previous_timestamp = point.timestamp
        if point.battery_v < battery_threshold:
            low_battery += 1
        if point.link_quality_pct < link_threshold:
            low_link += 1
        if fence:
            min_lat, max_lat, min_lon, max_lon = fence
            if not (min_lat <= point.latitude_deg <= max_lat and min_lon <= point.longitude_deg <= max_lon):
                outside_fence += 1
        points.append(point)

    if not points:
        raise ValueError("Flight log contains no telemetry rows")

    return {
        "schema_version": 1,
        "analysis_mode": "offline_read_only",
        "control_commands_sent": False,
        "point_count": len(points),
        "time_start": points[0].timestamp.isoformat(),
        "time_end": points[-1].timestamp.isoformat(),
        "minimum_battery_v": min(point.battery_v for point in points),
        "low_battery_points": low_battery,
        "low_link_quality_points": low_link,
        "outside_geofence_points": outside_fence if fence else None,
        "warnings": warnings,
    }
