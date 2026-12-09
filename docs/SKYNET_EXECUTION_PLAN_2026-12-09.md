# SKYNET Execution Plan — 2026-12-09

## Objective

Move the existing SKYNET repository from overlapping feature ideas toward a testable, modular release. This plan is deliberately evidence-led: code, automated tests, physical-device tests and operational capability are reported separately. A GitHub commit is not proof of a working phone feature.

## Current verified repository position

- The Python module registry and test suite already exist; new domain modules are registered through that same contract.
- Wearable Bridge PR #24 has five successful GitHub Actions runs on head `5620479e68f5190ce2fb32cbcd17883904ddcfce`: Android PR verification, Android APK build, CodeQL, Core Verification and Daily Health Check.
- PR #24 remains a draft. Physical installation, runtime permission/revocation, BLE observation and actual Xiaomi/Hama Health Connect data flow remain unverified.
- The wearable branch raises Android minSdk from 23 to 26. That is a release compatibility decision and must not be silently merged.
- Unified architecture PR #25 is documentation plus registry/status/test planning. Its current CodeQL run must finish before a clean CI claim is made.
- Authenticated sync remains a foundation, not an operational cross-device transport. No watch or phone sync is claimed.
- Drone and penetration-testing modules are planned; neither tool installation nor hardware connection is implied.

## Workstreams and exit criteria

### A. Repository integrity and release hygiene

1. Keep feature work on dedicated branches and PRs.
2. Preserve existing user data and local databases; never add databases, APKs, keys, tokens or private device exports to Git.
3. Run JSON validation and the complete Python unittest suite.
4. Run Android build, lint, package checks and CodeQL for Android changes.
5. Require a clean diff review and explicit release notes before merge.

**Exit:** all applicable CI checks pass, no generated/private artifacts are committed, and each changed feature has a documented status.

### B. Wearable Bridge

1. Keep Xiaomi Smart Band 10 pairing in Mi Fitness and Hama pairing in Hama FIT Move.
2. Validate Health Connect availability, permissions and data types separately for each source app.
3. Test permission grant, denial, partial grant, revocation and app restart.
4. Test BLE scan start/stop, timeout, pause/destroy lifecycle and Android permission revocation.
5. Verify on actual supported hardware; record the model/OS test matrix without publishing personal identifiers.
6. Do not infer which watch generated a Health Connect record unless the source metadata proves it.

**Exit:** physical-device evidence and privacy review exist; minSdk 26 compatibility decision is explicit; CI is green.

### C. Shared module and audit contracts

1. Keep module IDs stable and reject duplicate IDs or unknown status values.
2. Every module declares scope, status and independent permissions.
3. Record purpose, consent reference, target/data category, decision, timestamp, outcome and correlation ID for sensitive actions.
4. Test denial, expiry, revocation, malformed records and oversized payloads.
5. Keep health, evidence, security and ordinary assistant data in separate stores or namespaces.

**Exit:** schema, migration, denial/revocation and integrity tests pass. Do not claim a signed audit log until protected signing keys are implemented and tested.

### D. Evidence Lab

1. Accept only user-selected or documented-authorized files.
2. Hash files incrementally with SHA-256; preserve original bytes and provenance.
3. Analyze copies or read-only views; record parser version and warnings.
4. Bound file sizes, CPU, memory and extraction depth.
5. Produce a report that separates observations, tool output, hypotheses and verified conclusions.

**Exit:** hash round-trip, tamper detection, provenance, export/import and resource-limit tests pass. Heavy forensic parsers remain in an isolated desktop worker, not the Android app.

### E. Defensive Security Lab

1. Implemented first slice: an authorization-metadata validator checks exact IP/hostname allowlists, a 24-hour maximum window, declared approver, bounded rate limit, emergency-stop contact and a fixed defensive-check capability set. It does not authenticate the approver, verify a signature or execute checks.
2. Require exact target allowlists, expiry, test window, rate limits and operator approval for active tests.
3. Use synthetic credentials and intentionally vulnerable local lab targets.
4. Default web checks to passive mode; make active tests a separate explicit action.
5. Store remediation-first reports and test logs, not credentials or collected third-party content.

**Out of scope:** credential extraction, password spraying, stealth persistence, RATs, covert C2, exploit deployment against third parties, traffic poisoning, unauthorized interception, payload generation and automatic lateral movement.

**Current foundation:** scope validation is implemented and tested; no scanner or external tool is wired to it. **Exit:** scope enforcement, stop control, denial/revocation, rate-limit and audit tests pass.

### F. Drone & Robotics Lab

1. Implemented first slice: bounded offline CSV flight-log parser with timezone, coordinate, range and size validation; optional rectangular geofence counts; report-only battery/link indicators. See `docs/SKYNET_DRONE_FLIGHTLOG_CSV.md`.
2. Build a read-only telemetry data model for battery, position, altitude, velocity, GPS quality, link quality and failsafe status.
3. Add geofence visualization and simulated low-battery/lost-link warnings.
4. Keep the simulation worker isolated, version-pinned, reproducible and resource-limited.
5. Validate MAVLink schema, source, freshness, bounds and replay before displaying imported telemetry.
6. Keep the Android client as a dashboard; no flight-critical control loop or real-vehicle command channel.

**Out of scope:** weapons, payload release, target selection/recognition, person tracking, offensive swarm control, autonomous real-world mission execution, GPS-denied aircraft navigation, jamming, spoofing, command injection, takeover and bypass of airspace restrictions. No manned helicopter or military-aircraft control.

**Current partial:** offline CSV analysis is implemented and covered by unit tests; no simulator, live telemetry, hardware adapter or flight-control code is connected. **Exit:** simulator-only fixtures and tests pass; read-only adapter is proven unable to transmit arming, takeoff, waypoint, payload or actuator commands. Any later civil hardware integration requires a separate aviation/safety review and is not authorized by this plan.

### G. Knowledge, dashboard and status accuracy

1. Generate status snapshots from the canonical module registry where practical.
2. Display `present`, `partial`, `foundation` and `planned` consistently.
3. Distinguish synthetic demo data from live telemetry.
4. Do not publish private paths, identifiers, health records, evidence or tokens.
5. Add source links and provenance to imported technical knowledge.

**Exit:** status tests prevent planned modules from being described as operational; public pages contain no private data.

### H. Authenticated synchronization

1. Complete peer enrollment and key provisioning before network transport.
2. Require authenticated TLS transport; HMAC alone does not encrypt.
3. Test replay, expiry, revocation, duplicate delivery, retries and conflict handling.
4. Apply incoming records only through module-specific consent and validation.
5. Keep health data excluded by default and provide per-category opt-in.

**Exit:** end-to-end tests on two controlled devices, key rotation and recovery tests pass. Until then, sync is local contract/journal only.

## Release gates

- [ ] Core Python tests pass.
- [ ] Android build and lint pass for Android changes.
- [ ] CodeQL passes.
- [ ] Public status snapshot matches the canonical registry.
- [ ] No secrets, private databases, APKs or user evidence are committed.
- [ ] Wearable physical tests and minSdk decision are recorded.
- [ ] Active security tests enforce explicit authorization and exact scope.
- [ ] Drone module is simulation-only and read-only by construction.
- [ ] Sync has peer/key/transport/replay/revocation evidence before being called operational.
- [ ] Backup, restore, upgrade and rollback are tested before release.

## Operating rule

Do not merge a PR, change a phone, pair a watch, launch a scan, connect a drone or enable network sync merely because the architecture says it is possible. Require a scoped action, visible approval, verified result and a rollback path. Report blockers plainly rather than masking them with optimistic status labels.
