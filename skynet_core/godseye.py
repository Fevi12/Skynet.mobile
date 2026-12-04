"""Validated, local-first spatiotemporal event storage for SKYNET."""
from __future__ import annotations

import json
import math
import re
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EVENT_TYPES = {"event", "infrastructure", "route", "status"}
SOURCE_TYPES = {"public_feed", "user_import", "device_opt_in", "demo"}
EVIDENCE_CLASSES = {"source_text", "measurement", "observation", "assessment", "hypothesis", "unknown"}
SENSITIVITY_LEVELS = {"public", "private", "restricted"}
MAX_LINESTRING_POSITIONS = 1000
_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


def _identifier(value: str, field: str) -> str:
    if not isinstance(value, str) or not _ID_RE.fullmatch(value):
        raise ValueError(f"{field} must be a non-empty identifier (max 128 characters)")
    return value


def _timestamp(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 40:
        raise ValueError(f"{field} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _position(value: Any) -> list[float]:
    if not isinstance(value, (list, tuple)) or len(value) not in {2, 3}:
        raise ValueError("Each GeoJSON position must contain 2D or 3D coordinates")
    lon, lat = value[0], value[1]
    if isinstance(lon, bool) or isinstance(lat, bool) or not isinstance(lon, (int, float)) or not isinstance(lat, (int, float)):
        raise ValueError("GeoJSON coordinates must be numeric")
    if not math.isfinite(lon) or not math.isfinite(lat) or not -180 <= lon <= 180 or not -90 <= lat <= 90:
        raise ValueError("GeoJSON coordinates are outside WGS84 bounds")
    clean = [float(lon), float(lat)]
    if len(value) == 3:
        altitude = value[2]
        if (isinstance(altitude, bool) or not isinstance(altitude, (int, float))
                or not math.isfinite(altitude)):
            raise ValueError("GeoJSON altitude must be a finite number")
        clean.append(float(altitude))
    return clean


def _geometry(value: Any) -> dict[str, Any]:
    if (not isinstance(value, dict) or set(value) != {"type", "coordinates"}
            or not isinstance(value.get("type"), str)
            or value["type"] not in {"Point", "LineString"}):
        raise ValueError("geometry must be a strict GeoJSON Point or LineString")
    coords = value.get("coordinates")
    if value["type"] == "Point":
        clean = _position(coords)
    else:
        if not isinstance(coords, (list, tuple)) or not 2 <= len(coords) <= MAX_LINESTRING_POSITIONS:
            raise ValueError("A GeoJSON LineString needs 2 to 1000 positions")
        clean = [_position(point) for point in coords]
    return {"type": value["type"], "coordinates": clean}


@dataclass(frozen=True)
class GeoEvent:
    """A source-attributed geographic event; proximity is not a relationship."""

    event_id: str
    entity_id: str
    event_type: str
    geometry: dict[str, Any]
    observed_at: str
    source_id: str
    source_type: str
    evidence_class: str
    ingested_at: str = ""
    confidence: float | None = None
    sensitivity: str = "private"

    def __post_init__(self) -> None:
        for field in ("event_id", "entity_id", "source_id"):
            object.__setattr__(self, field, _identifier(getattr(self, field), field))
        if not isinstance(self.event_type, str) or self.event_type not in EVENT_TYPES:
            raise ValueError(f"event_type must be one of: {sorted(EVENT_TYPES)}")
        if not isinstance(self.source_type, str) or self.source_type not in SOURCE_TYPES:
            raise ValueError(f"source_type must be one of: {sorted(SOURCE_TYPES)}")
        if not isinstance(self.evidence_class, str) or self.evidence_class not in EVIDENCE_CLASSES:
            raise ValueError(f"evidence_class must be one of: {sorted(EVIDENCE_CLASSES)}")
        if not isinstance(self.sensitivity, str) or self.sensitivity not in SENSITIVITY_LEVELS:
            raise ValueError(f"sensitivity must be one of: {sorted(SENSITIVITY_LEVELS)}")
        object.__setattr__(self, "observed_at", _timestamp(self.observed_at, "observed_at"))
        ingested = self.ingested_at or datetime.now(timezone.utc).isoformat()
        object.__setattr__(self, "ingested_at", _timestamp(ingested, "ingested_at"))
        object.__setattr__(self, "geometry", _geometry(self.geometry))
        if self.confidence is not None:
            if (isinstance(self.confidence, bool)
                    or not isinstance(self.confidence, (int, float))
                    or not math.isfinite(self.confidence)
                    or not 0 <= self.confidence <= 1):
                raise ValueError("confidence must be a number from 0 to 1")
            object.__setattr__(self, "confidence", float(self.confidence))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class GodsEyeStore:
    """SQLite event store. It performs no network access or background collection."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).expanduser().parent.mkdir(parents=True, exist_ok=True)
            self.db_path = str(Path(self.db_path).expanduser())
        self._db = sqlite3.connect(self.db_path)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute("""
            CREATE TABLE IF NOT EXISTS geo_events (
                event_id TEXT PRIMARY KEY, entity_id TEXT NOT NULL, event_type TEXT NOT NULL,
                geometry_json TEXT NOT NULL, observed_at TEXT NOT NULL, ingested_at TEXT NOT NULL,
                source_id TEXT NOT NULL, source_type TEXT NOT NULL, evidence_class TEXT NOT NULL,
                confidence REAL, sensitivity TEXT NOT NULL
            )
        """)
        self._db.execute("CREATE INDEX IF NOT EXISTS idx_geo_events_time ON geo_events(observed_at)")
        self._db.execute("CREATE INDEX IF NOT EXISTS idx_geo_events_entity_time ON geo_events(entity_id, observed_at)")
        self._db.commit()

    def add_event(self, event: GeoEvent) -> None:
        if not isinstance(event, GeoEvent):
            raise TypeError("event must be a validated GeoEvent")
        # Event IDs are immutable: corrections must arrive as a new event with
        # their own provenance rather than silently rewriting historical evidence.
        self._db.execute("""
            INSERT INTO geo_events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (event.event_id, event.entity_id, event.event_type, json.dumps(event.geometry),
              event.observed_at, event.ingested_at, event.source_id, event.source_type,
              event.evidence_class, event.confidence, event.sensitivity))
        self._db.commit()

    def query_events(self, *, start: str | None = None, end: str | None = None,
                     entity_id: str | None = None, limit: int = 500) -> list[GeoEvent]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 5000:
            raise ValueError("limit must be an integer from 1 to 5000")
        clauses: list[str] = []
        params: list[Any] = []
        start_at = _timestamp(start, "start") if start is not None else None
        end_at = _timestamp(end, "end") if end is not None else None
        if start_at is not None and end_at is not None and start_at > end_at:
            raise ValueError("start must not be later than end")
        if start_at is not None:
            clauses.append("observed_at >= ?")
            params.append(start_at)
        if end_at is not None:
            clauses.append("observed_at <= ?")
            params.append(end_at)
        if entity_id is not None:
            clauses.append("entity_id = ?")
            params.append(_identifier(entity_id, "entity_id"))
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        rows = self._db.execute(
            "SELECT * FROM geo_events" + where + " ORDER BY observed_at ASC LIMIT ?",
            (*params, limit),
        ).fetchall()
        return [GeoEvent(
            event_id=row["event_id"], entity_id=row["entity_id"], event_type=row["event_type"],
            geometry=json.loads(row["geometry_json"]), observed_at=row["observed_at"],
            ingested_at=row["ingested_at"], source_id=row["source_id"],
            source_type=row["source_type"], evidence_class=row["evidence_class"],
            confidence=row["confidence"], sensitivity=row["sensitivity"],
        ) for row in rows]

    def close(self) -> None:
        self._db.close()

    def __enter__(self) -> "GodsEyeStore":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()
