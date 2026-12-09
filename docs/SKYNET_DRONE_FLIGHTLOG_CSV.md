# SKYNET Drone & Robotics Lab — Flight-log CSV adapter

## Implemented first slice

`skynet_core.flightlog.parse_flight_log_csv` is an offline, read-only parser for a deliberately small CSV export schema. It is not a MAVLink connection, autopilot, simulator or flight-control interface.

Required CSV columns:

- `timestamp` — ISO-8601 timestamp with timezone.
- `latitude_deg` and `longitude_deg` — decimal degrees.
- `altitude_m` — meters.
- `battery_v` — volts.
- `link_quality_pct` — percentage from 0 to 100.

## Safety and resource limits

- Maximum input: 2 MB UTF-8 text.
- Maximum records: 50,000.
- Rejects missing/duplicate columns, naive timestamps, non-finite numbers and out-of-range coordinates/measurements.
- Optional rectangular geofence produces an out-of-boundary point count; it does not command a vehicle or claim an official airspace boundary.
- Low-battery and low-link indicators are report-only thresholds, not flight-critical alerts.
- Output explicitly declares `analysis_mode=offline_read_only` and `control_commands_sent=false`.
- No network access, device connection, MAVLink command generation, arming, takeoff, waypoint upload, payload control or actuator output.

## Example

```python
from pathlib import Path
from skynet_core.flightlog import parse_flight_log_csv

csv_text = Path("flight-export.csv").read_text(encoding="utf-8")
report = parse_flight_log_csv(
    csv_text,
    geofence={
        "min_lat": 59.90,
        "max_lat": 59.95,
        "min_lon": 10.70,
        "max_lon": 10.80,
    },
)
print(report)
```

This is an initial CSV interchange format, not a claim of direct ArduPilot/PX4 DataFlash or telemetry-log compatibility. A future adapter must be added per format with fixtures and independent tests.
