# SKYNET full repository and project audit — 2026-12-08

**Repository:** Fevi12/Skynet.mobile  
**Default branch audited:** main at a4d6d3f879fb667f7ef31a99a6248098e243fca5  
**Project created:** 2026-11-09  
**Audit method:** GitHub REST metadata, commit history pages, recursive repository tree, branch inventory, pull-request metadata, source-file review, workflow run records, and current tests. This is a remote repository audit; it cannot inspect unexported phone files, runtime state on physical devices, or private external services.

## Executive assessment

SKYNET has evolved from an Android assistant repository into a multi-client local-first platform preview. The repository contains 191 tracked tree entries on main and 246 commits in the visible history (three complete API pages; first commit dates to 2026-11-09). The current branch inventory contains 21 branches including main and the new smart-home review branch. Main has automated Python/core, website, Android and CodeQL workflows.

The project is substantial, but it is not yet one unified operating system or a fully synchronized universal AI. The most important incomplete boundary is still device-to-device transport and application of incoming data. The sync schema, local journal and HMAC message verifier are foundations; no mutually authenticated encrypted network transport, platform key provisioning, Android/Termux interoperability, or HIVE/MIND domain-store application is enabled.

## Historical development timeline

| Period | Verified repository milestone |
|---|---|
| 2026-11-09 | Repository created; Android app and initial project structure established. |
| 2026-11-20 | SKYNET OS preview, local SQLite memory and ARM64/Android architecture documented. A flashable OS image was not produced. |
| 2026-11-28 | Dual-device architecture explored; separate authenticated-pairing prototype discussed. Existing phone projects were to be preserved. |
| 2026-12-03 | HIVE evidence-first knowledge engine, source provenance, browser search, private PDF assistant, community/Matrix interface, local media catalogue and functional self-model added. |
| 2026-12-04 | God's Eye map/timeline foundation and architecture documentation added. Displayed map records remain synthetic demo events, not live device telemetry. |
| 2026-12-08 | Android 3.8/3.9 build hardening, Android API 36 toolchain, Linux/Termux OS CLI, adaptive policy, bounded mesh protocol, consent-bound sync envelope, durable local sync journal/recovery tests, defensive threat-intel notebook, case manager, evidence hash intake, public status and unified platform pages added. |
| 2026-12-08 | Smart Home foundation proposed on a separate review branch: normalized device catalog, safe action-intent policy, tests and public documentation. No live controller connection or physical actuation. |

## Current mainline capability map

- Android: native Java application, package no.skynet.mobile, Android 3.9 / versionCode 12. CI debug builds are testing artifacts, not production-signed distribution.
- Web: GitHub Pages dashboard, browser-local chat history and user-configured optional model integration.
- Python / Termux: HIVE SQLite knowledge store, local CLI, adaptive policy, threat-intel notebook, case manager, evidence manifests and mesh/sync validation foundations.
- God's Eye: map/timeline visualization and local event store; public demo events are synthetic.
- Defensive Operations: local cases, provenance, IOC notebook and SHA-256 evidence manifest.
- Sync: versioned consent-bound envelopes, bounded records, durable local outbox/inbox journal, retries, digests, duplicate detection and conflict classification.
- OS layer: cross-platform product architecture and local CLI; not a new kernel, bootable image or unified runtime.
- Smart Home: added as a separate review proposal in PR #21, not part of main until reviewed and merged.

## Repository and governance findings

- Main recursive tree: 191 entries at the audited main revision.
- Visible commit history: 246 commits across three API pages, beginning 2026-11-09.
- Branch inventory at follow-up: 21 branches including main and the new feature branch.
- Main branch is not protected. Listed branches report unprotected. This allows direct pushes and does not enforce review gates.
- Open pull requests observed: #17 OS/research catalogue (draft, 48 commits ahead and 95 behind main at comparison time); #18 Android Gradle/AGP major update (1 ahead, 23 behind); #20 GitHub Actions major update (1 ahead, 9 behind); #21 Smart Home foundation (new draft review branch).
- #17 should not be merged wholesale: it is stale/diverged and includes multiple unrelated feature areas. Review unique files and split implementation from research documentation.
- #18 upgrades AGP 8.11.1 to 9.5.3 and Gradle 8.14.8 to 9.9.3; these are major jumps and require isolated build/lint/device validation.
- #20 groups 11 major GitHub Actions upgrades; validate each action's Node/runtime, permissions and artifact behavior before merge.
- Do not delete historical branches or force-push over main to simplify the graph.

## Confirmed gaps and known failure domains

### Synchronization
- The current sync contract validates records but performs no network I/O.
- The local journal persists outbox/inbox and retries, but inbox records are not applied to HIVE/MIND.
- The HMAC mesh verifier authenticates a message envelope but does not encrypt transport.
- No mutual-TLS listener, VPN provisioning, secure device-key provisioning, QR pairing flow, revocation UI or physical two-device test is complete.
- Browser, Android and Python memory stores remain separate.
- GitHub is not a private-data sync backend and must never receive personal HIVE/MIND data.

### OS and platform coverage
- SKYNET is an application/service layer, not a replacement kernel for Windows, macOS, Android or iOS.
- No AOSP-derived flashable image has been built, booted or validated.
- Windows/macOS/iOS native clients are planned, not shipped.
- Device drivers, secure boot, OTA update signing, partition strategy, recovery and rollback require a dedicated supported hardware program.
- A universal system needs platform-specific key stores, permission models, lifecycle handling and accessibility tests.

### Smart Home
- No Home Assistant, Matter, ESPHome or MQTT adapter is connected.
- No physical device has been paired or controlled.
- Safety-critical controls must remain outside AI actuation.
- All future actuator commands require explicit user confirmation, scoped permissions, audit, expiry, cancellation and manual override.

### AI and data
- The local adaptive engine adjusts bounded numerical scoring parameters; it does not rewrite source code or security policy.
- Optional hosted model integration sends selected conversation context to the chosen provider; local mode is not equivalent to a full local LLM.
- Audio cataloguing is not transcription; OCR and scanned-PDF extraction need separate tested pipelines.
- God's Eye demo data must not be represented as live telemetry.
- Private HIVE data, databases, device credentials and personal phone backups must not be committed to public Git.

### Release and quality
- CI builds debug APKs and checks package identity/signature; production signing and physical installation/upgrade remain separate gates.
- Earlier completion documentation records four Android lint warnings at the 3.9 baseline; rerun current Android lint before release.
- Add full-history secret scanning and dependency vulnerability scanning; the existing high-confidence tracked-file check is preventative, not a complete historical scanner.
- Add release tag/version consistency, reproducible build metadata, SBOM and signed provenance.
- Add Android UI/instrumentation, migration/restore, low-storage, permission-denial, offline and lifecycle tests.
- Add backup/restore and deletion verification for HIVE/MIND and all private stores.
- Protect main with required checks, pull-request review, no force-push and no branch deletion.

## Safe GitHub research selected for SKYNET

| Project | Reusable engineering pattern | SKYNET use |
|---|---|---|
| Home Assistant Core | Local-first entity/state/event/automation model | Normalized smart-home entity layer and adapter hub |
| ESPHome | Reproducible firmware and explicit device capabilities | User-owned edge sensors/actuators |
| Matter / connectedhomeip | Interoperable device fabric | Integrate through a maintained controller, not a custom radio stack |
| Zephyr RTOS | Secure multi-architecture embedded runtime | Future constrained SKYNET nodes |
| NixOS / Nix | Declarative, reproducible configuration and rollback | Reproducible desktop/server deployments |
| seL4 | Small kernel and capability-based isolation with formal verification | Security design reference for future high-assurance edge products; not a drop-in mobile kernel |
| FreeTAKServer / OpenTAKServer | Interoperable geospatial event exchange and resilient situational awareness | Civilian emergency preparedness, search-and-rescue and incident coordination only |
| LangGraph | Durable stateful workflows and checkpoints | Resumable AI task orchestration |
| Haystack | Modular retrieval and source-grounded pipelines | HIVE retrieval adapters |
| Ollama / llama.cpp | Local model serving/inference options | Optional desktop/server local AI; mobile feasibility must be measured |

No third-party source code is copied by this audit. Review exact licenses, maintainers, dependency trees, threat models and supported versions before adopting any dependency. Military/defence-inspired work is restricted to defensive security, reliability, access control, emergency response and interoperability; no weapon targeting, autonomous engagement or covert surveillance.

## Immediate remediation order

1. Finish and review PR #21 Smart Home contract; pass CI and keep its status as foundation until an actual adapter is tested.
2. Reconcile the stale PR #17 and branch inventory file-by-file; preserve unique work and avoid bulk merges.
3. Test PR #18 and #20 in isolated branches before adopting major toolchain/action updates.
4. Add main branch protection and required status checks.
5. Design a single versioned sync API and implement authenticated TLS plus per-device platform key stores.
6. Test status-only sync between two physical devices, including revoke, offline/retry, replay, conflict and restore cases.
7. Add domain-specific HIVE/MIND import application only after sync tests pass.
8. Add Home Assistant read-only adapter; then controlled actions only after approval, expiry, audit and manual override tests.
9. Deliver desktop and iOS clients against the same API contract; do not claim universal OS parity before native builds and device tests.
10. Build a supported AOSP device image only after device tree/vendor/kernel, bootloader and recovery requirements are independently verified.

## Audit integrity

This audit does not claim every historical line has been proven bug-free. It records repository-level evidence and known gaps. It does not inspect private local phone folders, modify devices, merge stale PRs, enable network listeners, transfer private data, or certify a physical smart home. Feature PRs must pass CI and review before merge.
