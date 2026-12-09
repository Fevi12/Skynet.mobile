# SKYNET OS 4.0 — cross-device operating platform blueprint

**Status:** architecture proposal / implementation plan  
**Repository baseline:** SKYNET Android 3.10, package `no.skynet.mobile`  
**Product:** SKYNET OS  
**Rule:** this blueprint does not claim that a new kernel, installable OS image, live sync service or PC client already exists.

## 1. Product definition

SKYNET OS is a product family with one shared software platform and two distinct operating-system targets:

1. **SKYNET Mobile** — an AOSP-derived Android distribution and companion application, designed around phone hardware, power management, radio permissions, secure boot and Android app compatibility.
2. **SKYNET Desktop** — a Linux-based desktop distribution/profile for x86-64 and later ARM64, with a SKYNET shell, local AI services, development tools, package management and recoverable system updates.
3. **SKYNET Core** — a portable, versioned service layer shared by Android, Linux, Windows/macOS clients and the website. It is not a kernel and must not be confused with an operating system image.

The current Android application, static website and Python/Termux core are the first clients of this platform. They are not yet one runtime and do not have live cross-device state synchronization.

## 2. Recommended build strategy

Do not write a new kernel first. It would multiply hardware, driver, security and maintenance work without delivering a usable product.

### Mobile foundation
- Start from AOSP-compatible Android source and build tooling.
- Study GrapheneOS for reproducible source manifests, hardening, verified boot and release discipline.
- Study LineageOS for device trees, vendor compatibility, recovery and the practical porting workflow.
- Study postmarketOS / Mobian / Droidian for Linux-on-phone architecture and hardware abstraction trade-offs.
- Keep the first SKYNET Mobile release as an app + managed system profile. Promote to a full AOSP-derived distribution only after an exact device is proven buildable and bootable.
- Never unlock, wipe, repartition or flash a daily-use phone as part of CI or an unattended update.

### Desktop foundation
- Start with Fedora Atomic / Universal Blue or NixOS as an immutable/reproducible base candidate; run a comparative proof-of-concept before choosing.
- Study Redox OS as long-term research into a Rust microkernel and capability-oriented design, not as the initial production base.
- Keep the first desktop deliverable a user-space shell, service manager integration, CLI, updater and local AI runtime on a supported Linux distribution.
- Use virtual machines for all image builds and boot tests. Do not target physical disks by default.

### Shared core
- Define stable, versioned contracts for identity, modules, tasks, memory export, status, policy, audit and sync.
- Keep platform adapters thin: Android/Kotlin, Linux/Python or Rust, browser/TypeScript.
- Use capability-based permissions and deny-by-default module registration.
- Store private data locally; cloud sync is optional and must be explicitly enabled per data class.
- Keep offline operation useful.

## 3. Target architecture

| Layer | Purpose | Primary implementation target |
|---|---|---|
| Boot and trust | Secure boot, verified images, signed updates, rollback | AOSP / Linux distribution mechanisms |
| Hardware abstraction | Sensors, power, storage, networking, display | Platform/vendor interfaces; no generic assumptions |
| SKYNET Shell | Launcher, dashboard, accessibility, voice controls | Kotlin/Compose; desktop shell |
| Identity and policy | Device identity, consent, scopes, revocation | Shared schema + platform secure storage |
| Core runtime | Task routing, module lifecycle, event bus | Portable service contracts |
| AI runtime | Local models, retrieval, tools, evaluation | Optional local inference worker |
| HIVE | Local knowledge with source provenance | SQLite first; encrypted backup |
| MIND | User-controlled memory and retrieval | Per-device local store |
| SENTINEL | Health, integrity and diagnostics | Read-only telemetry with visible permissions |
| Sync | Versioned records, conflict resolution, audit | Opt-in TLS/mTLS peer protocol |
| Update service | Signed manifests, staged rollout, rollback | GitHub Actions initially; signed updater later |
| Developer platform | SDK, module manifest, tests, docs | Python / Kotlin / Rust / TypeScript |

## 4. Device support matrix — no assumptions

| Device class | Intended path | Current status |
|---|---|---|
| Existing Android phone | Install SKYNET app only | Existing app baseline; physical validation still required |
| OnePlus CPH2663 (Android 16) | Research device compatibility first | No verified AOSP device tree, boot image or SKYNET OS build recorded |
| Samsung SM-A057G (Android 15) | Research separately; preserve existing data | No verified SKYNET OS build recorded |
| Desktop x86-64 | VM-first Linux profile | Planned |
| Desktop ARM64 | Later compatibility target | Planned |

A device is supported only after its exact codename, boot chain, kernel/vendor requirements, firmware, recovery path and hardware test matrix are recorded. Model-name similarity is not enough.

## 5. Shared synchronization model

Synchronization is a separate service, not a side effect of GitHub commits.

- Device enrollment: user scans/verifies a one-time pairing code and confirms the peer identity.
- Trust: unique per-device keys stored in Android Keystore or an OS-protected key store.
- Transport: TLS 1.3 preferred; mutual TLS for enrolled peers; no public unauthenticated listener.
- Authorization: explicit per-peer scopes; default read-only status; HIVE/MIND exports are separately opted in.
- Data model: schema version, record ID, origin device, monotonic revision, content digest, timestamp, consent scope and tombstone.
- Conflict handling: deterministic version-vector or revision comparison; unresolved conflicts are surfaced, not silently overwritten.
- Reliability: durable inbox/outbox, idempotency key, bounded retry with backoff, acknowledgement, replay protection and audit record.
- Revocation: immediate local deny-list and key rotation; disconnected peers cannot be assumed revoked until they reconnect.
- Safety: no remote shell, arbitrary file browsing, hidden microphone/camera, silent location collection or remote actuator control.

**Current state:** repository code contains protocol and journal foundations. This does not mean the Android, website, Termux and PC clients are currently synchronized.

## 6. AI architecture and efficiency

Use a small deterministic orchestrator around specialist modules rather than one unbounded autonomous agent.

1. Request classifier selects a task and allowed module.
2. Policy engine checks identity, consent, data scope and risk.
3. Planner emits a typed task plan with resource/time limits.
4. Tool adapters execute only allow-listed operations.
5. HIVE retrieval returns source-linked evidence.
6. Evaluator checks output completeness, source quality and constraints.
7. Audit journal records the action and result.
8. Human approval is required for external writes, device changes, publication, purchases, physical actuators and security-sensitive actions.

Efficiency controls:
- lazy-load modules and models;
- cache only non-sensitive, versioned artifacts;
- use incremental indexing and content hashes;
- prefer small local models for routing and larger models only when needed;
- set memory, CPU, battery and network budgets;
- cancel stale work and deduplicate jobs;
- use offline fallbacks;
- benchmark latency, memory, battery and answer quality before changing defaults.

Adaptive learning may tune bounded ranking/scoring parameters from explicit feedback. It must not rewrite its own code, grant permissions, disable review or alter safety policy.

## 7. Automatic updates — safe continuous delivery

### Already available in the repository
- GitHub Actions build/test workflows.
- GitHub Pages deployment on the configured branch workflow.
- Testing-only Android debug prereleases.
- Scheduled repository health checks.
- Dependabot update proposals (PR-based).

### Desired pipeline
1. Push or pull request triggers fast unit, schema, lint, secret-pattern and documentation checks.
2. Main branch builds the website and Android test artifact from the same source revision.
3. CI publishes immutable artifact checksums, commit SHA and build metadata.
4. A staging deployment is smoke-tested.
5. Dependency updates arrive as PRs; they are never blindly merged.
6. Release candidates require green checks, security review and an explicit release approval.
7. Signed production releases are rolled out gradually and can be rolled back.
8. Clients check for a signed update manifest; they never execute code downloaded from arbitrary URLs.

**Automation limit:** GitHub can continuously test and publish approved repository changes. It cannot update a disconnected phone, install an APK, flash an OS or sync local databases without a separately installed client, credentials, connectivity and user-granted permissions.

## 8. Security and privacy baseline

- No secrets, database files, private memory, personal media or device tokens in Git.
- No self-propagation, covert control, silent pairing or persistence outside normal app permissions.
- No privileged/root access assumed.
- No automatic firmware, bootloader, partition or recovery changes.
- No hidden camera/microphone or biometric emotion inference.
- Safety-critical home devices remain outside autonomous control.
- Every module declares permissions, data classes, network access, retention and failure behavior.
- Build artifacts are signed; release keys stay outside the repository.
- Dependency and action versions are pinned and reviewed.
- Backups and rollback are tested before schema or OS migrations.

## 9. Milestones and gates

### Phase 0 — platform contracts
- [ ] Define versioned module manifest and capability vocabulary.
- [ ] Define API and event schemas with compatibility tests.
- [ ] Establish one status registry and generated website snapshot.
- [ ] Add performance and resource-budget baselines.

### Phase 1 — desktop user-space preview
- [ ] Create Linux VM image build pipeline.
- [ ] Implement SKYNET desktop shell prototype.
- [ ] Add local Core service and CLI integration.
- [ ] Add signed, rollback-capable test updates.
- [ ] Run VM boot, upgrade, rollback and offline tests.

### Phase 2 — mobile app convergence
- [ ] Align Android app contracts with Core.
- [ ] Add export/import with explicit consent and conflict previews.
- [ ] Add device enrollment and revocation tests.
- [ ] Validate on a spare supported device.

### Phase 3 — mobile distribution feasibility
- [ ] Verify AOSP source and build environment.
- [ ] Select a supported device with documented device tree.
- [ ] Build in CI and boot in emulator.
- [ ] Complete recovery, verified boot and OTA rollback design.
- [ ] Only then consider a spare-device installation.

### Phase 4 — multi-device sync
- [ ] Provision platform keys and certificates.
- [ ] Complete peer enrollment, TLS/mTLS and revocation.
- [ ] Implement transactional adapters and schema migrations.
- [ ] Test offline, replay, duplicate, conflict, revoked peer and restore cases.
- [ ] Enable only after opt-in and security review.

### Phase 5 — production
- [ ] Independent security review.
- [ ] Reproducible signed releases and SBOM.
- [ ] Supported-device matrix and support policy.
- [ ] Staged rollout, monitoring and tested rollback.

## 10. Definition of done

A feature is not complete because a document, UI card or registry entry exists. It is complete only when code, automated tests, failure tests, privacy/security review, platform/device validation, user documentation and release evidence agree.

## 11. Research sources

- AOSP: https://source.android.com/
- GrapheneOS source architecture: https://grapheneos.org/source
- LineageOS: https://github.com/LineageOS
- postmarketOS: https://postmarketos.org/
- Mobian: https://mobian.org/
- Droidian: https://github.com/droidian/droidian
- Fedora Atomic Desktops: https://fedoraproject.org/atomic-desktops/
- NixOS: https://github.com/NixOS/nixpkgs
- Redox OS: https://github.com/redox-os/redox
- Android verified boot: https://source.android.com/docs/security/features/verifiedboot
- Android app signing: https://developer.android.com/studio/publish/app-signing
- GitHub Actions: https://docs.github.com/actions
- Dependabot: https://docs.github.com/code-security/dependabot

External projects are research references, not copied code or automatic dependencies. Check current support, license, maintenance, device compatibility and threat model before adoption.
