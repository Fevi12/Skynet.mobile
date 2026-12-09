# SKYNET Self-Evaluating Runtime — Operational Design

Status: architecture and implementation contract. A capability is not operational merely because it is described here; each module must pass its verification gate before it is advertised as ready.

## 1. System awareness, not a claim of consciousness

SKYNET can maintain a structured, continuously refreshed model of its own software environment: installed version, build identity, available modules, granted permissions, connectivity, storage, service health, recent errors, and the provenance/freshness of its observations. This is operational self-observation and introspection. It is not proof of subjective experience, sentience, independent will, or human-like self-awareness.

The system must label facts, estimates, stale observations, and unknowns separately. It must never invent access to the host OS, private app data, sensors, networks, or other devices.

## 2. Runtime self-model

The runtime self-model should expose:
- Identity: product name SKYNET, package/application version, build commit, schema version, device/app instance identifier scoped to the installation.
- Environment: Android API level, app process state, available storage, battery/thermal state only when supported and permissioned.
- Capabilities: registered modules, declared permissions, runtime permission state, supported hardware, online/offline requirements.
- Connectivity: network transport and reachability status, not a claim that a reachable endpoint is trustworthy.
- Health: module heartbeat, last successful operation, error counters, latency bands, crash/restart signals.
- Data quality: source, timestamp, confidence, expiry, and whether values are measured, cached, inferred, or unknown.
- Safety state: permission boundaries, approval-required actions, audit status, and emergency stop state.

All observations must be collected through documented Android APIs and the app's own registries. No root, hidden API, silent sensor access, or covert monitoring.

## 3. Evaluation loop

A bounded evaluation cycle runs at app startup, on explicit refresh, and optionally at a conservative interval while the app is foregrounded:

1. Observe: collect only permitted, low-cost system and module signals.
2. Validate: schema-check values, freshness, source, and permission state.
3. Compare: evaluate against versioned health rules and expected capability contracts.
4. Diagnose: produce a reproducible finding with evidence, severity, and affected module.
5. Recommend: propose the smallest reversible remediation.
6. Approve: require explicit user confirmation for destructive, networked, privacy-sensitive, permission-changing, or device-affecting actions.
7. Apply: execute only allow-listed and bounded remediations.
8. Verify: rerun the relevant checks and compare before/after results.
9. Record: append a privacy-minimised audit event and retain rollback metadata.

No infinite loops, uncontrolled retries, or autonomous privilege escalation. Rate-limit checks and back off when the device is hot, low on battery, low on storage, or offline.

## 4. Continuous optimization

Optimization must be evidence-led:
- Establish a baseline before changing code or runtime configuration.
- Measure startup time, memory, CPU, battery impact, network use, crash rate, and feature success.
- Change one bounded variable at a time.
- Use staged rollout / feature flags and retain the previous known-good configuration.
- Run unit, integration, lint, security, and device compatibility tests.
- Roll back automatically when a regression threshold is crossed.
- Publish a new release only after CI passes and a human maintainer approves release.

The production app must not rewrite its own executable code, download and run arbitrary scripts, disable security checks, or silently change its permissions. Improvements to source code are proposed as reviewable Git commits and tested in CI.

## 5. Operating modes

- Offline: local UI, local diagnostics, cached knowledge clearly marked with age, no false claims of live data.
- Online: approved endpoints only; TLS validation; timeouts; bounded retries; clear source attribution.
- Degraded: core functions remain available when optional services fail; show exact unavailable capability.
- Maintenance: diagnostics and safe repair recommendations; no hidden background activity.

## 6. Safety and privacy invariants

- Camera and microphone are foreground-only and visibly active; no raw media retention or upload by default.
- No face recognition, identity matching, emotion inference, covert tracking, or private-person profiling.
- Location is one-shot or user-controlled, with clear permission and visible purpose.
- Bluetooth discovery is time-limited and user-started; no unauthorized pairing or exploitation.
- Network scanning and security tests require ownership/authorization and strict target allow-lists.
- Health data is optional, minimum-scope, read-only unless a separately reviewed feature requires otherwise.
- Secrets are stored using platform-backed secure storage; never log tokens or credentials.
- Every action has a least-privilege scope, timeout, cancellation path, and audit trail.

## 7. Readiness gates

A module is READY only when all relevant gates pass:
- Build and static analysis.
- Unit and integration tests.
- Permission-denial and offline-path tests.
- Lifecycle tests (rotation, background/foreground, process recreation).
- Resource and battery bounds.
- Security/privacy review.
- Real-device smoke test on supported Android versions.
- Documentation matches observed behavior.

A GitHub green build is necessary but not sufficient for real-device readiness. Hardware-dependent features must remain marked NOT DEVICE-VERIFIED until tested on actual hardware.

## 8. Implementation sequence

P0 — establish a single capability registry and typed health report; make all modules declare requirements, availability, health, and verification status.

P1 — add a foreground diagnostics dashboard with last-check time, app/build identity, storage, connectivity, permissions, module states, and actionable error details.

P2 — implement bounded evaluation scheduling, structured local audit events, and safe remediation suggestions.

P3 — add regression baselines, performance telemetry with opt-in/minimisation, staged feature flags, and rollback support.

P4 — add cross-device synchronization only after authenticated pairing, explicit consent, end-to-end transport security, conflict handling, and revocation are implemented.

## 9. Definition of done

The system is not "fully operational" until the code implements the contract, CI passes, the APK artifact is produced, and supported physical devices pass the smoke-test matrix. Website documentation, architecture diagrams, and planned integrations do not count as implemented functionality.
