# SKYNET master implementation backlog

This backlog is the execution companion to `SKYNET_MASTER_ENGINEERING_AUDIT_2026-12-18.md`. It is intentionally ordered by dependencies, not visual novelty.

## Workstream 0 — baseline and repository safety
- [ ] Record current main SHA, release tag, workflow run IDs and open PR base/head relationships.
- [ ] Inventory every workflow and action permission.
- [ ] Verify branch protection/rulesets on main.
- [ ] Rebase or close stale proposals only after diff review; never overwrite user work.
- [ ] Verify secret scanning, ignored local databases and generated artifact exclusions.
- [ ] Run all repository tests and save actual logs/results.

## Workstream 1 — Android agent foundation (P0)
- [ ] Add an explicit permission/risk catalogue for every proposed action.
- [ ] Add a typed action interface: identifier, description, required permissions, risk, input schema, timeout, cancellation and audit event.
- [ ] Add default-deny authorization and user confirmation for consequential actions.
- [ ] Add Android VoiceInteractionService and VoiceInteractionSessionService with correct service metadata and exported/permission declarations.
- [ ] Add a small assistant session UI with text input, push-to-talk, TTS, cancel and visible state.
- [ ] Add onboarding for user-controlled default assistant selection.
- [ ] Test denied permission, unavailable recognizer/TTS, lifecycle recreation and Android 16 invocation.
- [ ] Keep arbitrary shell execution, hidden microphone, accessibility abuse and unrestricted app control out of scope.

## Workstream 2 — modular Android runtime (P1)
- [ ] Extract navigation from MainActivity into a small router.
- [ ] Extract speech, app discovery, network status, HIVE and AI provider entry points behind interfaces.
- [ ] Add lifecycle-aware state handling and avoid long work on the UI thread.
- [ ] Add unit tests for routing and permission policy.
- [ ] Add instrumentation tests for core navigation and recovery.

## Workstream 3 — provider gateway (P1)
- [ ] Define a provider-neutral schema with request IDs, bounded context, cancellation and normalized errors.
- [ ] Add Gemini and OpenAI adapters only with user-supplied credentials.
- [ ] Add connection timeout, total deadline, bounded retry with jitter, cancellation and safe fallback.
- [ ] Redact secrets from logs and exceptions.
- [ ] Expose provider, connectivity, token/cost estimate and offline limitations.
- [ ] Keep browser keys in browser-local storage only when the user explicitly opts in; never put server keys in static assets.

## Workstream 4 — Termux companion and sync (P1)
- [ ] Provide a loopback-only companion service with health/status and a narrow read-only action surface.
- [ ] Add one-time pairing, per-install identity, secure key storage and revocation.
- [ ] Add mutually authenticated TLS before any LAN listener.
- [ ] Add replay, expiry, rate-limit, payload-size and unauthorized-peer tests.
- [ ] Add consented sync scopes, durable outbox/inbox, conflict quarantine, backup and restore.
- [ ] Verify two-device operation before describing sync as active.

## Workstream 5 — website capability parity (P1/P2)
- [ ] Generate a capability matrix from the module registry.
- [ ] Clearly label browser-local, Android-only, Termux-local, shared and planned capabilities.
- [ ] Use shared API schemas for common features; do not claim browser has Android privileges.
- [ ] Add offline/error/permission states and accessible mobile layout tests.
- [ ] Keep all secrets and private knowledge out of GitHub Pages.

## Workstream 6 — HIVE, memory and evidence quality (P1)
- [ ] Add export/import preview and schema-version migration tests.
- [ ] Add backup/restore and crash-recovery tests before changing schemas.
- [ ] Add duplicate, malformed UTF-8, large-file and low-storage tests.
- [ ] Preserve source hash, filename, page/line/time and evidence class through retrieval.
- [ ] Add deletion and retention controls.
- [ ] Do not auto-apply remote inbox records.

## Workstream 7 — God's Eye, wearables and smart home (P2)
- [ ] Keep demo events distinct from live source feeds.
- [ ] Add source freshness and provenance to every feed.
- [ ] Add opt-in, revocable sensor/Health Connect adapters.
- [ ] Require confirmation for actuator/lock/alarm/security changes.
- [ ] Test physical hardware and vendor data attribution before claiming integration.

## Workstream 8 — release and supply chain (P1/P2)
- [ ] Verify current Android build/lint/test results on the target commit.
- [ ] Pin third-party GitHub Actions to immutable SHAs.
- [ ] Generate SBOM/dependency inventory and APK SHA-256.
- [ ] Record source SHA, build toolchain and signing type for each artifact.
- [ ] Keep debug testing prereleases distinct from production signing.
- [ ] Add upgrade/rollback and install smoke-test instructions.

## Definition of done for every work item
- Code merged through a reviewed change.
- Automated tests pass on the exact commit.
- Permission, privacy and security implications documented.
- Failure, timeout, cancellation and recovery behavior tested.
- Capability registry and public status updated.
- User-visible behavior tested on target platform where applicable.
- No secrets, local databases or private user data committed.
