# SKYNET God's Eye View — foundation and integration plan

## Current implementation

The web prototype lives at docs/godseye.html and is linked from the main dashboard.

- MapLibre GL JS renders a map, a GeoJSON point source, a line source and labels.
- The time slider filters the visible synthetic events.
- The side panel shows a simple illustrative relation graph and source-quality notes.
- The page labels all records as demo data. It does not read GPS, phone telemetry, cameras, private messages or external tracking feeds.
- The demo map style is supplied by the public MapLibre demo endpoint. A production deployment should select a suitable, documented tile/style provider and observe its terms.

The prototype is a UI foundation, not a live operational picture.

## Shared event contract

Future web, Android and backend modules should exchange one versioned event shape:

| Field | Meaning |
|---|---|
| schema_version | Contract version |
| event_id | Stable, unique event identifier |
| entity_id | Stable identifier for a non-personal asset or event entity |
| event_type | event, infrastructure, route, status or another registered type |
| geometry | GeoJSON geometry in WGS84 coordinates |
| observed_at | When the source says the event occurred, UTC |
| ingested_at | When SKYNET received it, UTC |
| source_id | Identifier of the source record |
| source_type | public_feed, user_import, device_opt_in or demo |
| evidence_class | source_text, measurement, observation, assessment, hypothesis or unknown |
| confidence | Optional numeric confidence from 0 to 1; never a substitute for evidence |
| sensitivity | Data handling class and retention rule |

Every event must preserve provenance. A map marker must open its source details; proximity alone must never be described as proof of a relationship.

## Planned service boundaries

- Ingestion: validate schema, timestamp, coordinate range, source permission and size/rate limits.
- Event store: local-first SQLite for the initial release; later PostgreSQL/PostGIS only when a real server is deployed.
- Temporal queries: filter by observed time and ingestion time separately.
- Graph analysis: store explicit, sourced edges; distinguish observed links from analyst hypotheses.
- Streaming: authenticated WebSocket updates only after pairing, authorization, TLS and revocation are implemented.
- Android: adapt the supplied MapLibre Native sample to the existing no.skynet.mobile namespace and app lifecycle. Do not introduce the example com.jarvis.hive package or duplicate MainActivity classes.
- Web: consume the same event contract; show connection state and stale-data age rather than inventing live status.

## Safety, privacy and data quality

1. Use only public, licensed, or explicitly user-authorized sources.
2. Device location sharing must be opt-in, visible, revocable and limited to the user's own paired devices.
3. Do not build covert tracking, camera/phone intrusion, identity inference or hidden collection.
4. Keep API keys, private databases, raw documents, precise personal location and recordings out of GitHub and GitHub Pages.
5. Mark simulated data, stale data, unknown fields and failed feeds explicitly.
6. Retain original source references and timestamps; do not silently convert hypotheses into facts.

## Implementation status

| Capability | Status |
|---|---|
| Web map and GeoJSON demo markers | Foundation |
| Demo route and timeline filter | Foundation |
| Validated GeoEvent contract and local SQLite event store | Foundation |
| Illustrative relation graph | Foundation |
| Live public-feed adapters | Planned |
| Backend event API and WebSocket | Planned |
| Android MapLibre Native integration | Planned |
| Authenticated device pairing and cross-device sync | Planned |
| Production 3D terrain/building layers | Planned; requires a compatible vector style/source |

The module registry is the source of truth for capability status. Do not label a planned or foundation component as operational.


## Evidence integrity

God's Eye event IDs are immutable. The SQLite event store rejects a second
insert with an existing event ID instead of silently overwriting the earlier
record. A correction or later observation must use a new event ID and retain
its own source, observation time, evidence class and confidence. This provides
basic append-only behavior at the application layer; it is not a tamper-proof
audit log against someone with direct database write access.


## Geometry and input bounds

The local event validator accepts only strict Point and LineString geometry objects. Positions are limited to two or three numeric dimensions; finite altitude is preserved for 3D positions; LineStrings are limited to 2–1,000 positions. Time-window queries reject inverted start/end ranges. Event timestamps are bounded, enum values must be strings, and confidence must be a finite number in the 0–1 range. These are ingestion safeguards, not proof that an observation is accurate or that its source is trusted.
