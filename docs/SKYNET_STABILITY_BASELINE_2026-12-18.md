# SKYNET Stability Baseline and Engineering Gates

**Audit date:** 18 December 2026  
**Audited baseline:** `main` at `cc118088445ab3963471e0bc13654cfe8b6f6844`  
**Purpose:** distinguish verified software behavior from UI scaffolding, local foundations, proposals and untested integrations.

## 1. The standard

A feature is not complete merely because a screen, button, class, endpoint or document exists.

A capability may be called **verified** only when all relevant evidence exists:
1. The implementation is present in the intended release branch.
2. Automated tests cover success, invalid input, failure and boundary conditions.
3. The target runtime has been exercised (browser, Android device, Termux node or deployed service as applicable).
4. Data flow, permissions, privacy and failure behavior are understood.
5. Documentation matches the implementation and states limitations.
6. A rollback or recovery path exists for consequential changes.

A green CI build proves only the checks that actually ran. It does not prove live provider access, production deployment, physical-device behavior or cross-device synchronization.

## 2. Verified baseline findings

### 2.1 Repository and release control

- The public repository is `Fevi12/Skynet.mobile`; `main` was at the audited commit above.
- GitHub reported `main` as **unprotected** with required status checks disabled.
- The current Android workflow builds a debug APK, verifies package identity and APK signature, and publishes a clearly labelled testing prerelease. It is not a production-signed stable release.
- The website previously pointed directly to a named debug APK asset. The hardening PR replaces that fragile route with the GitHub Releases page.
- Workflow files use version tags for third-party Actions. Full-SHA pinning or an approved dependency lockfile remains a supply-chain hardening task.
- The branch-protection endpoint could not be changed through the available GitHub connection. Repository-owner configuration is still required.

### 2.2 AI and provider architecture

- The main website used persistent browser storage for a user-provided Gemini key and put the key in the request URL.
- The website's previous default model choices included retired Gemini model IDs. Google's model lifecycle documentation lists Gemini 2.5 Flash retirement on 20 October 2026 and recommends newer models such as Gemini 3.8 Flash.
- Android's AI chat candidate in PR #32 stores the user-provided Gemini key encrypted with Android Keystore AES/GCM and sends it in the request header. It remains a separate client-side integration with its own conversation history.
- The Gemini/OpenAI bridge in PR #30 is a private Termux/HIVE endpoint. It is not a hosted multi-user API and does not provide unified accounts or cloud conversation storage.
- Client-side session storage is a reduction in persistence, not a secure server-side secret vault. A production provider gateway must hold provider credentials server-side.

### 2.3 Data and synchronization

- Android, browser, and Termux/HIVE retain separate local stores.
- The repository contains useful sync primitives (envelopes, replay checks, journals, consent fields and optional TLS transport), but no production device enrollment, shared identity service or verified cross-device sync deployment.
- Community UI/API foundations are local/private. They are not a public multi-user messaging service with production identity, moderation, attachment scanning and realtime delivery.
- God's Eye currently uses synthetic demonstration events; it is not a live phone/sensor telemetry system.
- Smart Home and wearable components have explicit integration limits. A catalogue or adapter does not mean a real controller or watch has been tested.

### 2.4 Android runtime evidence

- PR #32's observed head passed Android build, lint, package/signature verification, Core Verification, Documentation Validation, Daily Health Check and CodeQL.
- Those checks do not replace installing/upgrading the APK on the target OnePlus CPH2663 and testing permissions, navigation, speech, network failure, API-key handling and lifecycle behavior.
- PR #29 previously built successfully but Android lint failed because CameraX's experimental opt-in annotation covered the entire Vision activity. The fix scopes the opt-in to the method that uses the experimental image API; a fresh Android CI run is required on the corrected PR head.
- No physical OnePlus test or live Gemini/OpenAI credential test is claimed by this audit.

### 2.5 Public privacy

- The public support page contained personal bank-transfer details. The hardening PR removes those details from the current page and states that no verified public payment provider is configured.
- Removing a value from the latest page does **not** remove it from earlier Git commits, forks, caches or downloaded archives. A separate, carefully coordinated [history-redaction task (Issue #37)](https://github.com/Fevi12/Skynet.mobile/issues/37) is needed if the historical copies must be purged. Do not force-push a rewritten public history without a reviewed backup and repository-owner approval.

## 3. Changes prepared in hardening PR #36

- Scope the website Gemini key to tab-scoped `sessionStorage`.
- Send the Gemini key in the `x-goog-api-key` header rather than a URL query parameter.
- Remove any legacy persistent browser copy of that key on page load.
- Use the current reviewed Gemini model default and remove retired model choices.
- Replace the stale direct APK asset URL with the GitHub Releases page.
- Remove personal payment details from the current public support page; do not publish a payment route until a verified provider exists.
- Add `tools/verify_web_security.py` and a regression test.
- Add the website security contract and documentation validation to recurring health checks.

These changes remain on a pull-request branch until reviewed and merged. They are not yet deployed to GitHub Pages.

## 4. Open engineering gates

### P0 — Required before calling SKYNET a unified platform

1. **Shared API:** deploy an HTTPS service with versioned contracts, health/readiness, monitoring, backup/restore and a documented operator runbook.
2. **Identity and device trust:** individual user/device identities, pairing, scoped authorization, token rotation/revocation and audit history. A shared bearer token is not a public account system.
3. **Provider gateway:** provider keys only in server-side secret storage; per-request consent; no keys in APKs, browser storage, URLs, logs or Git.
4. **Shared data:** per-user conversations, access controls, export/deletion, offline mode and explicit conflict resolution.
5. **Integration verification:** contract tests shared by Android, web and Termux; tests for revoked devices, retries, provider outages, data deletion and recovery.
6. **Protected main:** pull-request-only changes, required checks, no force-push/deletion, resolved review conversations and minimal bypass access.
7. **Release integrity:** reviewed tags, production signing, SHA-256, SBOM/provenance, exact version/commit metadata, install/upgrade verification and rollback.

Tracked in [Issue #34](https://github.com/Fevi12/Skynet.mobile/issues/34), [Issue #35](https://github.com/Fevi12/Skynet.mobile/issues/35) and [Issue #38](https://github.com/Fevi12/Skynet.mobile/issues/38).

### P1 — Reliability and maintainability

- Add browser tests for chat, session expiry, storage migration, network errors and mobile layout.
- Add Android instrumentation/device smoke tests for first launch, permissions, encrypted-key lifecycle, speech, rotation/backgrounding and upgrade.
- Add schema migration tests and backup/restore drills for every SQLite store.
- Pin or lock every GitHub Action dependency to reviewed immutable revisions; set least-privilege workflow permissions.
- Add structured, redacted diagnostics with correlation IDs and clear offline/degraded states.
- Keep one machine-readable capability registry and validate all public status pages against it.

### P2 — Integrations after the platform gates

- Live God's Eye feeds only after authenticated, consented sources exist.
- Wearable validation on supported phone/watch combinations and correct source attribution.
- Smart Home controller integration with a strict default-deny policy and explicit confirmation for physical actions.
- Community accounts, realtime delivery, moderation and secure attachment storage only after identity, quotas, malware scanning and abuse controls exist.

## 5. Merge and release sequence

1. Review and pass PR #36; perform browser smoke tests before merge.
2. Resolve the PR #29 Android lint gate and rerun all Android checks on its final head.
3. Review PR #30 and #32 as separate integrations; keep them draft until their runtime/device gates are met.
4. Implement Issue #34 as a separately deployable service with a test environment before connecting production clients.
5. Implement Issue #35; protect `main` and establish a signed release pipeline before advertising automatic production updates.
6. Only then promote capabilities from `foundation` / `partial` to `present`, with evidence and a versioned release.

## 6. Operational rules going forward

- Inspect current branch and device state before every change.
- Back up persistent data before schema migrations.
- Prefer small pull requests over large feature bundles.
- Never silently grant new permissions or enable background collection.
- Treat model output as untrusted input; model text cannot directly execute device actions.
- Keep private HIVE/PDF data, credentials, personal payment details and device logs out of public Git.
- Report each task as **implemented**, **CI-verified**, **runtime-verified**, **deployed**, or **blocked**. Do not collapse these into one “done” status.

**Bottom line:** SKYNET has a substantial codebase and several useful local foundations. It is not yet one unified production platform. The path to stability is controlled integration, reliable contracts, verified runtime behavior, protected releases and honest capability reporting—not adding more visible buttons.
