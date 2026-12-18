# SKYNET Completion Blueprint

**Status:** implementation and verification plan  
**Baseline:** SKYNET Android 3.10 / OS preview 3.10 / package `no.skynet.mobile` (versionCode 13; main baseline, 2026-12-18 review). This is a planning document; verify the exact source commit before using it as release evidence.  
**Rule:** a capability is complete only when implementation, automated tests, device tests, privacy review, failure handling, and user documentation all pass.

This document is an engineering control plan, not a claim that every item is already implemented.

## 1. Completion definition

A release is considered complete only when all applicable checks below are satisfied:

- [ ] Requirements and user-visible behavior are documented.
- [ ] Module has an explicit status: `planned`, `foundation`, `partial`, or `present`.
- [ ] Inputs, outputs, permissions, storage, network use, and data retention are documented.
- [ ] Failure modes are handled without data loss; operations are resumable where appropriate.
- [ ] Unit and integration tests cover normal, boundary, malformed, permission-denied, offline, and low-storage cases.
- [ ] Android behavior is tested on a real supported device and OS version.
- [ ] Accessibility, small-screen layout, lifecycle, battery, and performance are checked.
- [ ] Security and privacy review is complete; secrets and private user data are excluded from Git.
- [ ] God's Eye reports observed runtime state, source, and last-updated time; it never invents telemetry.
- [ ] Release artifact, package identity, signing, checksums, upgrade path, and rollback instructions are verified.
- [ ] Documentation and website status match the shipped implementation.

## 2. Current verified baseline

The repository currently provides (verified against the 2026-12-08 main revision):

- Native Android assistant shell, speech input/output building blocks, network/device status, and God's Eye local status view.
- Android HIVE for user-selected TXT/Markdown import with per-file size and count limits, private SQLite storage, and source-line search.
- Python HIVE knowledge storage and CLI with source provenance.
- Metadata-only PDF/audio inventory by default, plus bounded optional PDF text extraction into the local Python knowledge base.
- Functional self-model and a module registry with explicit capability states.\n- SKYNET AdaptivePolicy, a local Linux/Termux CLI, a local web OS console, an Android adaptive console, and a default-deny private-mesh message-verification foundation.
- Static website dashboard and release download flow.
- GitHub Actions for Android debug APK build/signature verification, core checks, website checks, Termux shell syntax checks, public support-page checks, and public module-status consistency checks. Core Verification runs on every main push and pull request; the scheduled health workflow runs every six hours.

The latest verified main revision (`ff4cea6fa0d8b06a04603411236c4733ad4564ad`) passed GitHub Actions Core Verification run #208: repository artifact and high-confidence credential-pattern checks, README local-link validation, module registry validation, and all 177 Python/core unit tests. Daily Health Check run #342 also passed compilation, Python tests, Termux shell syntax, website entry-point, public support-page presence/link/transparency, and required-documentation checks. CodeQL run #22 was still in progress when this baseline was refreshed and is not counted as a successful full scan. Separately, Android build run #205 passed APK compilation, Android lint, package identity verification and APK signature verification, then published the debug APK as a clearly labeled testing-only prerelease (`android-test-205`, `prerelease: true`, `make_latest: false`). It is not a production-signed release. Android lint reports **0 errors and 4 warnings**. The app compiles against Android 16 / API 36 with Build Tools 36.0.0 and Gradle 8.14.8, while `targetSdk 35` is deliberately retained until edge-to-edge and Android 16 runtime behavior are tested on physical devices. Android 12+ and legacy backup rules exclude all private app data; storage status uses Android's allocatable-space estimate; and the Android UI uses string resources and plural formatting. The four remaining warnings are one deliberate target-SDK compatibility warning and three warnings for an optional Bouncy Castle trust-manager class inside the PDF dependency. They are documented rather than silently suppressed. Physical-device installation and upgrade remain separate gates.

Known boundaries that must remain visible:

- The website's module registry is a published snapshot, not live device telemetry.
- Android HIVE and Termux HIVE are separate databases; there is no automatic sync.
- Audio files are catalogued, not transcribed by the current media-ingest module.
- Scanned PDF OCR is not implemented as a verified end-to-end feature.
- The local MIND runtime and older Termux projects have not been inspected or integrated by the remote repository workflow.
- The Android APK published by CI is a debug build, not a production-signed distribution build.
- The self-model is software observability; it does not establish subjective consciousness, feelings, or independent will.\n- Adaptive state is separate in Python, Android and the browser; it is not synchronized.\n- The mesh protocol authenticates messages but does not encrypt transport; no VPN, TLS listener, key provisioning or live device sync is enabled.\n- The Linux/Termux CLI is a one-shot local control plane, not a background service or daemon.

## 3. Workstreams and acceptance criteria

### A. Repository and release engineering

- [ ] Add reproducible dependency and toolchain checks.
- [ ] Add dependency vulnerability scanning and full Git-history secret scanning to CI.\n- [x] Add high-confidence credential-pattern and forbidden-artifact checks to Core Verification (preventative only; not a full secret-scanning service).
- [x] Add blocking Android lint to both APK CI workflows and upload the diagnostic report.
- [ ] Resolve the remaining 4 lint warnings: complete physical-device target-SDK review and assess the optional Bouncy Castle trust-manager class in the PDF dependency.
- [ ] Add release version/tag consistency checks.
- [ ] Establish production signing using a user-controlled secret or signing process; never store keystores in the repository.
- [ ] Document install, upgrade, backup, restore, and rollback.
- [ ] Verify clean install and upgrade from the previous release on real devices.

**Done when:** CI is reproducible, release provenance is recorded, and the production signing process is tested without exposing credentials.

### B. Android application

- [ ] Exercise every Activity and navigation path on small and large screens.
- [ ] Verify lifecycle handling, process recreation, configuration changes, and background/foreground transitions.
- [ ] Move potentially long file/database operations off the UI thread.
- [ ] Add user-visible progress, cancellation, and recoverable error reporting.
- [ ] Add accessibility labels, keyboard navigation, and scalable text.
- [ ] Test permission-denied and revoked-permission behavior.
- [ ] Add automated Android UI/instrumentation tests for critical flows.

**Done when:** core journeys pass on supported Android versions, including offline and constrained-storage conditions.

### C. HIVE knowledge system

- [ ] Define a versioned schema and safe migration/rollback tests.
- [ ] Define a consent-bound, bounded HIVE/MIND export envelope; keep transport disabled until authenticated pairing passes its release gate.
- [ ] Add deterministic chunking, Unicode normalization, duplicate handling, and bounded indexing.
- [ ] Add search ranking and filters while retaining source/page/line provenance.
- [ ] Add deletion and re-index controls that never delete original source files.
- [ ] Add import limits, cancellation, progress, and resumable checkpoints.
- [ ] Add export/backup with explicit user consent and private-data warnings.
- [ ] Define and test a deliberate, authenticated Android-to-Termux synchronization protocol; keep databases isolated until this is implemented.

**Done when:** imports are repeatable, searchable, auditable, recoverable, and tested against corrupted, duplicate, large, and partially readable sources.

### D. PDF, OCR, and audio pipeline

- [ ] Keep inventory metadata-only as the default.
- [ ] Add bounded PDF extraction with page-level provenance and encrypted/scanned-file handling.
- [ ] Add optional OCR for scanned PDFs, with confidence and page-level uncertainty labels.
- [ ] Add audio metadata inspection and local transcription as a separate opt-in stage.
- [ ] Preserve audio timestamps and transcript provenance; label unknown speakers neutrally.
- [ ] Add language selection, model availability checks, storage/battery checks, and cancellation.
- [ ] Do not infer identity, sensitive traits, emotion, credibility, or intent from voices.
- [ ] Keep source media local; do not upload recordings, PDFs, transcripts, paths, or private excerpts to public hosting.
- [ ] Add regression fixtures that contain synthetic, non-sensitive sample documents and audio.

**Done when:** a user can select a small batch, see progress, stop safely, resume, and search cited excerpts without modifying original media.

### E. MIND and local Termux integration

- [ ] Inventory actual installed paths, versions, databases, scripts, and service state on the target phone.
- [ ] Back up existing projects and databases before any migration.
- [ ] Map the current MIND engine, HIVE schema, and any existing API before designing adapters.
- [ ] Define one documented local API with authentication, bounded requests, and explicit permissions.
- [ ] Connect Android and Termux only through a user-enabled, authenticated local interface.
- [ ] Add health checks, timeouts, reconnect behavior, and clear disconnected/offline status.
- [ ] Preserve existing `core.py`, databases, user scripts, and project history.

**Done when:** the real phone-side installation is inspected, backed up, integrated, and tested on the user's device. Repository-only tests cannot satisfy this workstream.

### F. God's Eye and observability

- [ ] Separate local Android measurements, Termux service measurements, remote node reports, and published release metadata.
- [ ] Show source, timestamp, freshness, and confidence/unknown state for every live metric.
- [ ] Add authenticated node discovery/registration and explicit trust controls.
- [ ] Add heartbeat, stale-node detection, reconnect, and offline behavior.
- [ ] Never equate a registered node count with reachable devices.
- [ ] Never show a decorative radar animation as evidence of scanning or detection.
- [ ] Add integration tests for stale, spoofed, missing, and unavailable node data.

**Done when:** each displayed value is traceable to a real observation and stale or unavailable data is visibly identified.

### G. Security, privacy, and user control

- [ ] Threat-model local API, node registration, imported files, browser storage, and exported data.
- [ ] Store tokens with restrictive permissions; rotate and revoke them safely.
- [ ] Require confirmation for shell commands, file deletion, network changes, and other consequential actions.
- [ ] Use least-privilege Android permissions and explain each permission at point of use.
- [ ] Add backup/restore and data deletion controls for SKYNET-created indexes, never originals by default.
- [ ] Add secret scanning and checks preventing databases, media, logs, and credentials from entering Git.
- [ ] Document telemetry collection and provide a no-network local mode.

**Done when:** security tests and a privacy review pass, and users can inspect and control data and permissions.

### H. Website and dashboard

- [ ] Distinguish static release information from live authenticated device data.
- [ ] Make all dashboard status labels derive from verified data.
- [ ] Add accessible navigation and responsive tests.
- [ ] Document browser speech support and browser-local data behavior.
- [ ] Add explicit connection state and user-controlled pairing for any future live device link.
- [ ] Verify release links and checksum information after every release.

**Done when:** the website's claims match the deployed system and no private device data is exposed.

### I. Device identity and pairing

- [ ] Implement the reviewed protocol in `docs/SKYNET_DEVICE_PAIRING_PROTOCOL.md` only after cryptographic/platform compatibility review.
- [ ] Generate per-install device keys in platform-protected storage; never commit private keys.
- [ ] Add explicit QR/fingerprint verification and mutual authentication.
- [ ] Add one-time challenges, replay protection, rate limits, scoped consent, revocation, and audit events.
- [ ] Add cross-platform Android/Termux interoperability tests and negative tests before enabling publication.

**Done when:** two real devices complete verified mutual pairing, reject spoofed/replayed/expired requests, and can revoke trust without losing local knowledge stores.

## 4. Required phone-side evidence

The following cannot be completed from GitHub alone:

1. Read-only inventory of the target phone and available storage.
2. Backup verification for local SKYNET, MIND, HIVE, and SQLite data.
3. PDF/audio metadata inventory and permission-denied counts.
4. Small, user-approved sample processing tests.
5. Android install/upgrade and real-device UI tests.
6. Local network pairing and God's Eye live telemetry tests.

No mass import, deletion, project reset, or database migration should run before backups are verified.

## 5. Release gate

A release must not be labelled “complete” while any critical item in sections B–G is unverified. The release notes must list known limitations, supported Android versions, build type, and the exact test results. A green CI build proves only the checks that CI actually ran; it does not prove device integration or access to private phone files.

## 6. SKYNET OS and adaptive mesh preview (2026-12-08)

The preview branch adds:
- A local SKYNET OS web console at `docs/skynet-os.html`, linked from the main website. Its browser learning demo stores data only in browser local storage.
- An Android adaptive console in `SkynetEvolutionActivity`, linked from the home screen. It stores its independent policy in app-private SharedPreferences.
- A Python `AdaptivePolicy` reference engine with explicit feedback, bounded features, holdout-evaluated proposals, reviewer approval, immutable version history and rollback.
- A private-mesh message contract with HMAC-SHA256 authentication, approved-peer scope checks, timestamp limits and SQLite replay rejection.
- A default-deny private-mesh policy document and architecture guide.\n- A local Linux/Termux CLI for status, adaptive feedback, candidate review, history and rollback.

These are separate local implementations; browser, Android and Python state is not synchronized. The mesh verifier authenticates message content but does not encrypt transport. It opens no network listener. WireGuard setup, mutual TLS, Android Keystore keys, QR-based pairing, revocation across connected devices, live HIVE sync and real two-device interoperability remain incomplete. Do not advertise a connected mesh until those are implemented and verified.

The design draws on public GitHub patterns from LangGraph (durable stateful workflows), OpenClaw (personal assistant and tool ecosystem), LightAgent (guardrails and lifecycle hooks), and agent-infrastructure catalogs (sandboxing, memory, observability and evaluation). No external source code is copied into this preview. Verify each upstream license and dependency before adopting code.

## 7. Curated AI ecosystem roadmap

The curated GitHub research and prioritized adoption map is maintained in `docs/SKYNET_AI_FUTURE_ROADMAP.md`. It covers durable agent workflows, assistant tool ecosystems, lifecycle guardrails, local agent harnesses, retrieval, MCP, sandboxing, evaluation, voice and controlled self-improvement. These are design references, not dependencies already installed in SKYNET.

The next implementation order is: authenticated private device pairing and transport; durable orchestrator checkpoints; scoped MCP/tool adapters; sandboxed code evaluation; hybrid HIVE retrieval; user-triggered multimodal features; and offline regression/evaluation gates. Every capability must be marked in the module registry and pass its tests before the website or app presents it as active.



## Follow-up verification — 2026-12-08

- Main revision at refresh: `ff4cea6fa0d8b06a04603411236c4733ad4564ad`.
- Core Verification #208: success; 177 Python/core tests passed; artifact and high-confidence credential-pattern scan passed; README local links passed.
- Daily Health Check #342: success; 177 tests, Python compilation, Termux shell syntax, website entry point, support-page link/transparency and required documentation all passed.
- Android build #205: success; lint, package identity and APK signature checks passed; artifact uploaded and published as testing-only prerelease `android-test-205`, not latest stable.
- CodeQL #22: in progress at refresh; not counted as complete.
- Full dependency vulnerability scanning, full historical secret scanning, production APK signing, real-device tests and real two-device synchronization remain open release gates.
