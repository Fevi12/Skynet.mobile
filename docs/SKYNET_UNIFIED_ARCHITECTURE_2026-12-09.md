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
