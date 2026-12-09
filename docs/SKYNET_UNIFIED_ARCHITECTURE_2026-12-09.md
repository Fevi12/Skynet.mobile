# SKYNET Unified Architecture — 2026-12-09

## Purpose

This document defines a modular, consent-first architecture for bringing the existing Android app, evidence intake, wearable data, defensive security checks and knowledge workflows under one coherent SKYNET system. It is an architecture and implementation plan, not a claim that all modules are already operational.

## Executive architecture

SKYNET is split into five bounded engines behind a shared local event contract:

1. **Evidence Lab** — intake, hashing, parsing and reporting of user-selected or explicitly authorized evidence.
2. **Wearable Bridge** — vendor-app and Health Connect integrations, with narrowly scoped BLE advertisement diagnostics.
3. **Defensive Security Engine** — inventory and configuration assessment of systems the operator owns or is explicitly authorized to test.
4. **Knowledge Engine** — searchable project documentation, normalized findings, source references and operator notes.
5. **Audit and Policy Engine** — consent, provenance, access decisions, retention, action approvals and tamper-evident audit events.

A coordinator may present one dashboard and route events, but modules retain separate permissions, storage namespaces and failure boundaries. No engine silently inherits another engine's permissions.

## Core principles

- Local-first by default; network transfer is disabled until a separate authenticated sync release gate passes.
- Explicit, revocable consent for every sensitive data category.
- Least privilege, visible user actions and bounded resource use.
- Preserve originals; analyze copies or read-only views.
- Record provenance and uncertainty. A device-name match is not device identity; a parser result is not proof of authenticity.
- Every consequential action has an approval gate and an audit record.
- No hidden collection, stealth persistence, credential harvesting, pairing bypass, unrestricted remote shell or unauthorized access.
- Health records are isolated from general telemetry and excluded from cross-device sync by default.

## 1. Evidence Lab

### Intake

Accept only files or datasets selected by the user or acquired under documented authorization. The intake layer records:
- generated evidence ID;
- original filename (not an absolute path unless the operator explicitly chooses to retain it);
- byte size and media type;
- SHA-256 digest;
- acquisition timestamp and declared source;
- operator/authorization note;
- parser and tool versions used later.

The original is preserved. Parsing and carving operate on a working copy or read-only source. A hash mismatch creates a new evidence version and an audit event; it must never silently overwrite the original record.

### Parser adapters

Adapters are optional and capability-tested rather than assumed to run on Android:

| Adapter | Intended role | Execution target |
|---|---|---|
| ALEAPP / iLEAPP | Parse supported Android/iOS artifacts from acquired datasets | Desktop analysis worker |
| Autopsy / Sleuth Kit | Filesystem and disk-image examination | Desktop analysis worker |
| Plaso | Timeline extraction from supported sources | Desktop analysis worker |
| Volatility 3 | Analyze authorized memory images | Desktop analysis worker |
| Foremost | File carving from authorized raw images | Desktop analysis worker |

These tools do not unlock a phone or grant access to data that was not acquired. Android SKYNET should provide intake, hashing, case metadata and report viewing; heavy parsers belong in a separate desktop worker or isolated container with pinned versions and resource limits.

### Evidence outputs

- normalized artifact records with parser/source provenance;
- event timeline with timezone and timestamp confidence;
- duplicate and conflict indicators;
- parser warnings and unsupported-artifact notices;
- exportable case report with hashes, tool versions and chain-of-custody history.

Do not label a parser finding as verified fact without corroboration.

## 2. Wearable Bridge

### Supported data paths

- **Xiaomi Smart Band 10:** pairing remains in Mi Fitness. Health Connect is a candidate read path only for data types actually shared by the app and authorized by the user.
- **Hama Fit Watch 5010 / Hama Smartwatch 7010:** pairing remains in Hama FIT Move. Health Connect or an explicit user-exported file may be used only where the vendor app provides the relevant data.
- **Wear OS:** a separate companion adapter may use the Wearable Data Layer after a real Wear OS target is confirmed. It must not be presented as support for the Xiaomi or Hama devices above.

### Data contract

Wearable records carry source package, record type, source timestamp, import timestamp, unit, permission scope and a stable deduplication fingerprint. The UI distinguishes:
- no permission;
- permission granted but no records;
- records imported;
- source app not confirmed;
- source-device attribution unavailable.

Health Connect does not necessarily identify which physical watch produced a record. SKYNET must not infer per-watch attribution from proximity or a BLE name.

### BLE diagnostics

Keep the current BLE tool as a short, foreground-only diagnostic for public advertisement metadata. It is not a pairing mechanism. No GATT characteristic access, undocumented commands, pairing bypass, address harvesting, raw payload persistence or active probing.

## 3. Defensive Security Engine

The first release is an asset-owner toolkit, not an intrusion framework.

### Safe initial capabilities

- inventory explicitly supplied hosts and local interfaces;
- identify exposed services on an operator-approved target range;
- review local configuration and dependency versions;
- map findings to defensive guidance and MITRE ATT&CK technique references;
- create remediation tickets and verify fixes;
- maintain a signed/hashed report and audit trail.

Nmap may be used for bounded, explicitly authorized service discovery. Kismet may be used for passive wireless visibility where lawful and authorized. Recon-ng is limited to public-information collection for an approved scope. MITRE Caldera is a controlled adversary-emulation platform and must remain isolated to a lab with written authorization, explicit allowlists and a kill switch; it is not a production remote-control agent.

### Excluded capabilities

No credential theft, password spraying, exploit deployment against third parties, stealth persistence, covert command-and-control, destructive testing, unauthorized wireless interception or automatic lateral movement.

## 4. Knowledge Engine

- Index project documentation, module manifests, approved case reports and operator-authored notes.
- Preserve source links, document versions and evidence IDs.
- Separate observed facts, tool output, hypotheses and recommendations.
- Support full-text search and cross-module references without copying sensitive health/evidence payloads into general logs.
- Provide retention and deletion workflows that respect evidence preservation requirements.

## 5. Audit and Policy Engine

Every sensitive read or action records:
- actor and module;
- requested capability and declared purpose;
- consent/authorization reference;
- target or data category;
- decision (allowed, denied, expired, revoked);
- timestamp, outcome and correlation ID.

Use append-only event records with hash chaining for tamper evidence. Hash chaining alone is not a digital signature and does not prove who created an event. Key custody and signing must use Android Keystore or an equivalent protected key store when implemented.

## Shared event and module contract

Each module publishes versioned events with:
- schema version and event ID;
- module ID and capability version;
- creation time and expiry;
- data classification;
- consent scope reference where applicable;
- bounded payload and content digest;
- source/provenance metadata.

Reject unknown schema versions, expired events, oversized payloads and records without required provenance. Avoid putting raw evidence, health measurements, secrets or tokens into general application logs.

## Deployment topology

- **Android phone:** user interface, Health Connect read adapter, bounded BLE diagnostics, evidence intake and local encrypted metadata store.
- **Desktop analysis worker:** optional isolated forensic parsers and resource-intensive analysis.
- **Optional SKYNET hub:** authenticated event relay only after peer identity, key provisioning, replay protection, revocation and transport encryption are independently verified.
- **Website:** public documentation, release notes and status only; never expose case data, device identifiers, secrets or health information.

The Android app must remain useful when the hub, desktop worker or internet is unavailable.

## Storage separation

Use separate logical stores or namespaces:
- `evidence_cases` and `evidence_artifacts`;
- `wearable_consents` and `wearable_records`;
- `security_assets` and `security_findings`;
- `knowledge_documents`;
- `audit_events`.

Health data must have its own retention policy and explicit export scope. Evidence originals must not be deleted by generic cache cleanup. Secrets and cryptographic keys must never be stored in ordinary SQLite rows or logs.

## Delivery roadmap and exit gates

| Phase | Deliverable | Exit gate |
|---|---|---|
| A | Stabilize wearable PR #24 | Fresh CI green; privacy review; physical phone permission tests |
| B | Shared event schema, module registry and audit model | Schema tests, migration tests, denial/revocation tests |
| C | Evidence Lab intake hardening | Hash verification, provenance tests, safe export and chain-of-custody report |
| D | Desktop parser worker interface | Isolated execution, pinned parser versions, resource limits, fixture-based tests |
| E | Defensive Security Engine MVP | Explicit target allowlist, safe scan limits, authorization record, remediation report |
| F | Knowledge Engine | Source references, classification filters and retention tests |
| G | Authenticated hub integration | Peer enrollment, key rotation, TLS/mTLS validation, replay/expiry/revocation tests |
| H | Device and release validation | Physical device matrix, accessibility, backup/restore and upgrade tests |

No phase is considered complete merely because source files exist. Each requires the exit evidence listed above.

## Current known blockers

- Wearable PR #24 is still a draft and requires a fresh green build/lint/security run after its latest BLE permission fix.
- Xiaomi/Hama Health Connect data availability and per-watch attribution are not physically verified.
- The Health Connect dependency raises Android minSdk to 26, dropping Android 6/7; this compatibility change needs an explicit release decision.
- The authenticated sync foundation in PR #22 is not a production transport or complete peer-pairing implementation.
- Desktop forensic parsers are not integrated or verified on Android.
- No physical device test can be performed from GitHub Actions.

## Acceptance checklist

- [ ] Module permissions are independent and least-privilege.
- [ ] Sensitive data is local by default and never enters generic telemetry.
- [ ] Consent denial and revocation are tested for every module.
- [ ] Evidence originals, hashes and provenance survive export/import.
- [ ] Desktop parsers run in an isolated, version-pinned worker.
- [ ] Security checks require a recorded authorized scope and enforce bounded targets.
- [ ] Unknown, expired and replayed events are rejected.
- [ ] Audit records are append-only and integrity-checked.
- [ ] CI passes for every supported build target.
- [ ] Physical device and recovery tests pass before release claims are made.

## Status language

Use **implemented** only when code exists and is tested; **partial** when only part of the flow exists; **planned** when documented but not built; **verified** only when the stated acceptance evidence exists. Never describe a watch as connected, synchronized or supported based solely on a name match or an untested adapter.


## 6. Penetration Testing & Digital Access Lab

This lab extends the Defensive Security Engine with a curated tool registry, isolated training environments and evidence-aware reporting. Tool presence in the registry does not imply installation, authorization or permission to execute.

### Tool registry and intended safe role

| Tool | SKYNET role | Default execution policy |
|---|---|---|
| Metasploit Framework | Controlled vulnerability validation in a disposable lab | Lab-only; no payload generation or remote sessions in the Android app |
| Empire / Covenant | Study agent/C2 detection and defensive telemetry | Detection research only; no operational agents, persistence or data collection |
| Exploit-DB / SearchSploit | Identify public vulnerability references for patch triage | Offline/reference lookup; validate versions and applicability before reporting |
| BeEF | Understand browser security controls and indicators | Documentation and isolated training only; no real-user browser hooking |
| Social-Engineer Toolkit (SET) | Security-awareness planning | Approved tabletop or non-credential-collecting simulations only |
| Mimikatz | Understand credential-access threat indicators | Detection content and synthetic lab artifacts only; no credential extraction |
| Hashcat / John the Ripper | Assess password policy using synthetic or explicitly supplied hashes | Offline lab; require proof of ownership/authorization, resource caps and no default wordlist downloads |
| Aircrack-ng / Wifite2 | Assess wireless configuration | Passive inventory and isolated lab exercises; no capture/deauthentication or cracking workflow in SKYNET |
| Responder / Ettercap | Study name-resolution and traffic-manipulation risks | Detection rules and packet fixtures only; no live poisoning or interception |
| Burp Suite Community / OWASP ZAP | Web application security testing | ZAP passive scan by default; active tests only against an explicit allowlist and approved test window |
| SQLmap | Understand SQL injection risk | Static/reference analysis and intentionally vulnerable local lab only; no automated extraction |
| Nikto | Web-server configuration review | Bounded checks against approved assets; rate limits and explicit target allowlist |
| TheFatRat / msfvenom | Malware and payload threat research | Excluded from SKYNET execution and payload generation |
| Nishang / PowerSploit | PowerShell threat detection research | Static signatures, rule mapping and synthetic samples only |
| AndroRAT / PhoneSploit | Android remote-access threat research | No RAT builds, covert access or unauthorized ADB sessions; use Android platform diagnostics and authorized acquisition instead |
| APKTool | Android package inspection | Static analysis of user-provided or authorized APKs; preserve hashes and source provenance |

### Lab architecture

- Run training targets as disposable virtual machines or containers on a dedicated host, isolated from personal devices and production networks.
- Use intentionally vulnerable images with snapshots and no route to the public internet unless a specific update or test requires it.
- Maintain an explicit scope file: asset owner, exact IP/domain/package identifiers, allowed test types, time window, rate limits and emergency stop contact.
- Require a second confirmation for any active test. Reject wildcard or unspecified targets.
- Keep test credentials synthetic. Do not import personal passwords, browser profiles, tokens or watch/phone secrets.
- Capture only lab-generated logs and packet fixtures. Never silently collect data from other network participants.
- Produce remediation-first reports: affected asset, evidence, confidence, severity rationale, recommended patch/configuration and retest result.

### SKYNET integration boundary

The Android client is a dashboard and approval surface. It does not host exploit frameworks, C2 servers, password-dumping modules or payload generators. A future desktop lab worker may run narrowly scoped checks after validating the signed scope and operator approval. The worker must be isolated, version-pinned, resource-limited, logged and easy to stop.

### Release gates

- [ ] Tool registry includes version, license, source URL, supported platform and risk classification.
- [ ] Active tests require an exact target allowlist, expiry and operator approval.
- [ ] Denied, expired and revoked scopes are tested.
- [ ] No credentials, payloads or collected third-party data enter ordinary SKYNET storage.
- [ ] Lab worker has network isolation, resource limits, immutable run logs and a kill switch.
- [ ] Reports distinguish confirmed findings from scanner hints and include remediation.
- [ ] Android client contains no exploit execution, stealth agent, RAT or credential extraction feature.

### Accuracy and legal notes

These projects are not all law-enforcement tools, and their capabilities do not establish official police use. A public GitHub repository is not proof that a tool is safe, maintained, compatible with Android or lawful to use in a given situation. Applicable authorization and privacy rules depend on the target, data and jurisdiction. SKYNET must not imply that possession of a tool grants authority to access a system.


## 7. Drone, Aviation & Robotics Lab

This module provides a civil, safety-first integration path for drone and robotics ecosystems. It is a planning and simulation module, not a military mission system. A repository appearing here does not mean SKYNET has installed, tested, certified or connected the software.

### Tool registry

| Project | Intended SKYNET role | Default policy |
|---|---|---|
| ArduPilot | Study autopilot architecture and simulated vehicle telemetry | SITL/simulator first; no autonomous real-world mission execution through SKYNET |
| PX4 Autopilot | Flight-stack research and software-in-the-loop testing | Simulator and bench testing; hardware integration requires separate safety review |
| iNav | Reference for civilian fixed-wing/multirotor configuration concepts | Documentation and simulation only in the initial release |
| QGroundControl | Read-only dashboard concepts for authorized vehicle status | No mission upload or control commands in the initial SKYNET integration |
| Mission Planner | ArduPilot configuration and log-analysis reference | Offline log review and simulator use |
| MAVProxy | MAVLink log inspection and simulated telemetry tooling | No command relay to real vehicles |
| MAVLink | Versioned telemetry/message schema reference | Validate message origin, freshness and integrity; do not treat encryption as automatic |
| MAVSDK | Candidate SDK for a future simulator-only adapter | Simulator endpoint allowlist; control APIs disabled in SKYNET |
| Dronecode SDK | Historical/reference name; verify current project status before adoption | Do not assume it is a separate maintained SDK or install target |
| Gazebo / ROS 2 | Robotics simulation, sensor fixtures and integration tests | Isolated simulation networks only |
| Webots | Robotics and multirotor simulation | Simulation only |
| AirSim | Simulation research and sensor-data fixtures | Check upstream maintenance/status and supported versions before adoption |
| gym-pybullet-drones | Reproducible educational simulation and algorithm evaluation | Synthetic environments only; no real-world deployment pipeline |
| OpenCV | Image-quality, calibration and non-identifying scene analysis | No person identification, target classification or tracking |
| GStreamer | Local video decoding, recording and stream-health diagnostics | Authorized feeds only; visible recording state and retention controls |
| mavlink-router | Local routing in a simulator/test bench | No public relay or long-range control bridge |
| OpenSSL / platform TLS | Transport-security building blocks | Use reviewed TLS configurations; do not invent a custom MAVLink encryption scheme |
| DroneBridge / OpenHD | Study lawful local video-link and telemetry architectures | No range-extension or covert-link feature in SKYNET; verify security claims and regulatory limits |
| ROS trajectory-generation packages | Reference for motion planning in simulation | No GPS-denied autonomous navigation for real aircraft |
| Swarm research projects | Academic simulation and coordination concepts | No multi-vehicle operational control, attack coordination or autonomous swarm deployment |

### SKYNET capabilities — initial safe scope

- Import and inspect user-provided flight logs, with file hashes, source metadata and parser version.
- Display simulated vehicle state: position, altitude, velocity, battery, GPS quality, sensor health and link quality.
- Show geofence boundaries and warn when a simulated or imported track appears outside a declared safe area.
- Monitor failsafe state, low-battery events, lost-link events and sensor inconsistencies in simulator fixtures.
- Display map and telemetry data from an explicitly authorized, read-only source.
- Run repeatable software-in-the-loop scenarios for sensor faults, degraded GPS, low battery and lost communications.
- Generate maintenance-oriented reports and distinguish measured telemetry from estimates or simulator output.
- Keep video analysis limited to stream health, image quality, calibration and non-identifying environmental context.

### Explicitly out of scope

- Weapon integration, payload release, target selection, target recognition or human/person tracking.
- Attack, pursuit, interception, or tactical surveillance workflows.
- Autonomous real-world waypoint missions, beyond-visual-line-of-sight operation or flight-control command issuance from SKYNET.
- Swarm command, coordinated offensive maneuvers or multi-drone attack planning.
- GPS-denied autonomous navigation for real aircraft, evasion of airspace controls, or bypassing geofences.
- Covert long-range links, unauthorized interception, jamming, spoofing, command injection or takeover of a vehicle.
- Helicopter or military aircraft control. Open-source autopilot support for a vehicle class is not evidence of certification or suitability for manned aircraft.

### Integration and safety architecture

- **Android client:** status dashboard, simulator controls, log import and read-only telemetry presentation. No flight-critical control loop.
- **Simulation worker:** isolated desktop/CI environment running pinned simulator versions and synthetic sensor data.
- **Vehicle connection:** disabled by default. Any later civil integration requires a separate reviewed design, documented vehicle ownership/authorization, manufacturer-compatible interface, explicit operator confirmation and independent manual override.
- **Geospatial safety:** display applicable airspace restrictions and user-defined no-fly boundaries as warnings; never imply that a map overlay replaces official aviation information or operator responsibility.
- **Data handling:** store only the minimum required telemetry; make video recording explicit, visible and time-bounded; redact identifiers where possible.
- **Reliability:** loss of SKYNET, phone battery, network or hub must never affect the vehicle's own certified/manual failsafe behavior.

### Release gates

- [ ] Registry records upstream URL, license, release/version, maintenance status, platform and risk classification.
- [ ] Simulator runs are isolated and reproducible, with synthetic fixtures.
- [ ] MAVLink inputs are validated for schema, source, freshness, bounds and replay.
- [ ] Initial adapter is read-only and cannot transmit arming, takeoff, waypoint, payload or actuator commands.
- [ ] Geofence and failsafe warnings are tested against known fixtures.
- [ ] No video or telemetry is collected without an explicit source and retention policy.
- [ ] Flight-control and real-vehicle integration remain disabled until separate aviation, security and safety review.
- [ ] No claim of military use, NATO certification, range, encryption or regulatory approval is made without authoritative evidence.

### Naming and status

Call this module **SKYNET Drone & Robotics Lab**. Label each integration as **planned**, **simulator-tested**, **read-only verified** or **hardware-validated**. Never use “connected” or “flight-ready” based only on a repository, device advertisement or successful simulator build.


### Implemented first slices (2026-12-09)

- `skynet_core.flightlog.parse_flight_log_csv`: bounded offline CSV analysis (2 MB / 50,000 rows), timezone-aware timestamps, finite/range-checked measurements, optional rectangular geofence counts and report-only battery/link indicators. It sends no commands and does not connect to vehicles. See `docs/SKYNET_DRONE_FLIGHTLOG_CSV.md`.
- `skynet_core.security_scope.validate_assessment_scope` and `authorize_check`: authorization metadata validation only, exact targets, fixed defensive check names, expiry, explicit approver and bounded rate. The returned scope always has `execution_enabled=false`; no scanner or offensive tool is invoked.
- Unit tests cover malformed CSV, coordinate/time bounds, geofence reporting, scope expiry, wildcard/range rejection, unauthorized checks and missing approval.

These are limited Python foundations. They are not Android UI integrations, live telemetry, drone simulator connections or active security scanning.
