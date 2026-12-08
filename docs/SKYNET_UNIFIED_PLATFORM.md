# SKYNET Unified Platform Architecture

**Baseline:** 2026-12-08 · Android 3.9 / versionCode 12 · Product name: SKYNET

## Product definition

SKYNET is one product identity with platform-specific clients and a shared, versioned core contract. It does not replace the protected kernels of Windows, macOS, Android or iOS.

| Platform | Client direction | Status |
|---|---|---|
| Android | Existing native Java app and local modules | Present; integration and device validation ongoing |
| Web | Static GitHub Pages dashboard | Present; browser-local state |
| Linux / Termux | Python core and one-shot CLI | Foundation / partial |
| Windows | Desktop shell over shared core APIs | Planned |
| macOS | SwiftUI client over shared core APIs | Planned |
| iPhone / iPad | SwiftUI client using App Sandbox and Keychain | Planned |

## Shared module contracts

- CORE: identity, module registry, routing and versioned contracts.
- HIVE: source-indexed local knowledge with provenance.
- MIND: local memory records with explicit export scopes.
- SENTINEL: visible health and integrity diagnostics.
- GOD'S EYE: sourced events and timelines; no fabricated live telemetry.
- DEFENSIVE OPERATIONS: local case records, indicator notebook and hash manifests.
- PRIVATE MESH: explicit pairing, peer scopes, authenticated encrypted transport and revocation.
- EVOLUTION LAB: bounded feedback-based proposals, review, immutable versions and rollback.

## Data and sync invariants

1. Local-first storage is the default. Each client remains usable offline.
2. GitHub is a code and build channel, never a personal-data synchronization backend.
3. Every synced record is explicitly selected and scope-authorized.
4. Peer identity is cryptographically authenticated; discovery alone is not trust.
5. Transport uses mutually authenticated TLS over a private network.
6. Durable outbox/inbox processing is idempotent and resumable.
7. Equal revision with different content is quarantined for review; never silently resolve by device clock.
8. Revoking a peer stops future exchange.
9. Backups, migrations and rollback are tested before cross-device writes are enabled.

## Release gates

- [ ] Versioned API schemas shared by Python, Android, web, desktop and iOS.
- [ ] Android Keystore, Apple Keychain and desktop OS key-store adapters.
- [ ] QR/fingerprint pairing and revocation tests.
- [ ] Mutual TLS interoperability tests.
- [ ] Status-only sync on two physical devices, including offline/retry/revoke cases.
- [ ] HIVE/MIND scoped sync with conflict review and recovery.
- [ ] Authenticated web-session design; no secrets embedded in static assets.
- [ ] Windows/macOS/iOS build pipelines, signing and distribution review.
- [ ] Accessibility, lifecycle, battery and constrained-storage testing.

## Current implementation boundary

The repository contains a sync envelope validator and local durable journal foundation. It does not yet authenticate remote peers, transfer records, apply inbox contents to HIVE/MIND, or provide live cross-device sync. Do not mark sync complete until end-to-end tests pass.

## Defensive tooling integration

TheHive/Cortex-inspired incident workflow, MISP/OpenCTI-inspired threat-intelligence structures, Autopsy/Sleuth Kit-inspired evidence provenance and Timesketch-inspired timelines are integrated as defensive, local-first modules. Third-party projects are references, not assumed dependencies. Verify license, maintenance, dependency risk, mobile compatibility and data handling before adding code.

## Entry points

- Web: docs/skynet-unified.html
- Android: main-screen shortcut opens the unified platform page in the system browser.
- Website deployment: GitHub Pages workflow runs on changes under docs/.
- Android CI: app source changes trigger APK build and verification.
