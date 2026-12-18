# SKYNET master engineering audit — 2026-12-18

**Repository:** `Fevi12/Skynet.mobile`  
**Baseline reviewed:** current `main` content exposed by GitHub on 2026-12-18; Android app version 3.10 / versionCode 13 / applicationId `no.skynet.mobile`.  
**Working branch:** `feature/android-agent-integration`  
**Audit type:** remote source/configuration/documentation review.  
**Not performed:** no physical OnePlus device, local Termux filesystem, Android Studio build, full CI execution, private accounts, live sensors, or deployed browser session was accessed. Findings below distinguish direct repository evidence from items requiring runtime verification.

## Executive result

SKYNET has a substantial foundation: Android application, static web dashboard, Python/Termux core, HIVE knowledge storage, local event and diagnostic foundations, module registry, and CI workflows. It is **not yet one unified operating system or a continuously connected agent**. Android, browser and Termux retain separate state. Network transport and cross-device sync remain gated. The current Android app exposes the system assistant through an explicit intent; the inspected manifest does not register SKYNET as an Android `VoiceInteractionService`. The project should therefore not claim that SKYNET is already the phone's default system assistant or has unrestricted operating-system control.

The next engineering objective is to turn the existing foundations into a reliable, permission-scoped agent without breaking the working 3.10 baseline.

## Evidence-backed findings

### A. Android assistant integration

**Observed**
- `app/build.gradle`: application ID `no.skynet.mobile`, min SDK 26, target SDK 35, compile SDK 36, versionCode 13, versionName 3.10.
- `app/src/main/AndroidManifest.xml`: MainActivity is the launcher. The inspected manifest has no `VoiceInteractionService`, `VoiceInteractionSessionService`, or assistant metadata declaration.
- `GoogleAssistantBridge.java`: launches Android's configured assistant with `android.intent.action.ASSIST` and starts user-triggered speech recognition.
- `MainActivity.java`: contains explicit voice search, TTS, app discovery, network status, HIVE, God's Eye, wearable, diagnostics and other module entry points.
- MainActivity is a large Activity with navigation and feature wiring in one class; this raises regression and lifecycle-maintenance risk as capabilities grow.

**Blocker**
- SKYNET cannot be selected as the Android system assistant until the platform service, session service, metadata/XML resources, onboarding, user selection flow and Android 16 device tests exist.
- A normal app cannot silently grant itself system privileges or control arbitrary apps. Use Android intents and documented APIs; special access must be granted by the user.

**Required work**
1. Implement and test the Android assistant service/session components.
2. Add a clear setup flow that opens the relevant system settings; never silently change the default assistant.
3. Split feature routing from MainActivity into small, typed modules with lifecycle-safe ownership.
4. Add visible listening/processing/stop states; retain push-to-talk as the default.
5. Test default-assistant selection, invocation, cancellation, rotation/process recreation, denied permissions and fallback on the actual OnePlus CPH2663 / Android 16.

### B. AI provider and website parity

**Observed**
- README describes optional Gemini API integration in the browser. Without a user-supplied key, website chat is a limited local mode, not a full hosted language model.
- The web dashboard stores local conversation history in the browser. The Android and Termux data stores are separate.
- No evidence in the inspected baseline proves one shared provider gateway or synchronized conversation state across Android, web and Termux.

**Blockers**
- Provider configuration and secret handling differ by platform.
- Browser JavaScript must never contain a server-side secret. User-owned browser keys must be clearly disclosed as browser-local and revocable.
- Feature parity does not mean giving a browser the same privileged capabilities as Android.

**Required work**
1. Define a versioned provider-neutral request/response contract.
2. Implement independent provider adapters with timeouts, bounded retries, cancellation, error normalization and usage/cost visibility.
3. Keep API secrets out of Git and Pages. Use Android Keystore-backed storage for Android secrets; use a user-controlled local configuration for Termux; use a server-side secret store only if a backend is actually deployed.
4. Publish a capability matrix: Android-only, browser-only, Termux-local, shared API, planned.
5. Add parity tests for shared schemas and truthful unsupported-feature states.

### C. Local knowledge, HIVE and memory

**Observed**
- Python HIVE stores local knowledge in SQLite with source provenance and CLI search.
- Android HIVE imports user-selected TXT/Markdown through Android's document picker with bounded file count/size and stores content in private app storage.
- Android HIVE is explicitly separate from Termux HIVE. Android HIVE does not currently parse PDF/audio or perform semantic vector search.
- The sync architecture describes a consent-bound envelope and local journal foundation; it states that received inbox records are not automatically applied to HIVE/MIND.

**Blockers**
- A common product experience does not imply a shared database.
- Sync requires authenticated peer enrollment, protected keys, consent scopes, transport security, revocation, conflict handling, backup/restore and real two-device testing.
- PDF/audio ingestion must preserve page/time/source provenance and enforce size/resource limits.

**Required work**
1. Keep each local store usable offline.
2. Add tested export/import formats with source hashes, schema versions, size limits and dry-run preview.
3. Complete peer enrollment, key provisioning, revocation and mutually authenticated transport before enabling network sync.
4. Add migration, crash-recovery, backup/restore and conflict-quarantine tests.
5. Never commit HIVE/MIND databases, personal PDFs, exports or private telemetry.

### D. Private mesh and network

**Observed**
- Documentation describes HMAC-authenticated message envelopes, replay protection, and TLS/mTLS transport foundations.
- Documentation explicitly states that peer enrollment, cross-platform key stores, VPN provisioning and live multi-device deployment remain gates.
- Wi-Fi/Bluetooth visibility is not proof of trust or authorization.

**Blocker**
- Protocol validation code is not a deployed secure mesh. Do not start a listener or advertise live synchronization until authentication, authorization, TLS, revocation and negative interoperability tests pass.

**Required work**
1. Default-deny network policy and loopback-only local companion initially.
2. Explicit pairing with user-confirmed identity/fingerprint and narrow per-peer scopes.
3. Android Keystore-backed key material; no hard-coded shared secret.
4. TLS with peer authentication, replay protection, expiry, rate/size limits and revocation.
5. Two-device positive and negative tests before enabling any transport.

### E. God's Eye, sensors, wearable and smart home

**Observed**
- God's Eye web map uses synthetic demonstration GeoJSON and a local event-store foundation; it does not show live phone telemetry.
- Health Connect integration is partial and depends on individual user permissions and compatible upstream data.
- Smart Home is a device catalogue/action-intent foundation; no Home Assistant/Matter/MQTT controller or physical actuator is connected.
- README/status pages correctly state these boundaries.

**Blocker**
- UI mockups, demo events, device catalogues and permission declarations are not live data connections.

**Required work**
1. Show source, observed time, last update and stale/unknown state for every live feed.
2. Add explicit per-source consent, revocation and retention.
3. Use read-only integration first; require confirmation for physical actions.
4. Test Health Connect permissions and vendor-app data availability on actual hardware.
5. Keep synthetic/demo data visibly labelled.

### F. Build, release and supply chain

**Observed**
- Repository documentation reports GitHub Actions coverage for Python/core checks, docs, website and Android build/lint/signature verification.
- Android CI artifacts described in the audit are debug/testing prereleases, not production-signed releases.
- The 2026-12-09 audit reported main was unprotected at that time and identified an outstanding major Gradle/AGP migration requiring rebase and rerun. These are historical findings and must be rechecked against current repository settings before action.
- A successful documentation workflow is not evidence that an APK was rebuilt.

**Required work**
1. Re-read current workflow definitions and latest run results before every release decision.
2. Require PR-based changes and checks through GitHub rulesets/branch protection where supported; verify current configuration rather than assuming the historical finding persists.
3. Pin third-party Actions to immutable commit SHAs and retain Dependabot update flow.
4. Add SBOM/dependency inventory, APK SHA-256, source commit, reproducible build metadata and explicit debug/release signing labels.
5. Keep production signing separate and require explicit owner approval.
6. Do not merge a major toolchain migration based only on a green branch whose base is behind main.

### G. Documentation and status integrity

**Observed**
- `skynet_core/module_registry.json` is the machine-readable module status source; it distinguishes `present`, `partial`, `foundation`, and `planned`.
- Public status and architecture documents repeatedly state that the platform is not yet a unified live runtime.
- `docs/SKYNET_COMPLETION_BLUEPRINT.md` still describes a 3.9 baseline in its header while README and status pages identify 3.10. This is a stale-documentation defect.
- The prior Android-agent blueprint was committed on the feature branch, not on main at the time of this review.

**Required work**
1. Update stale baseline labels and dates only after checking the exact source revision.
2. Keep the module registry as the single source of truth; validate all public snapshots against it in CI.
3. Add a repository-wide local-link checker for Markdown/HTML and a scheduled external-link check with retries/timeouts.
4. Keep release notes, README, status page, app labels and module registry consistent.
5. Every capability claim must link to implementation and tests.

## Prioritized blockers

| Priority | Blocker | Exit evidence |
|---|---|---|
| P0 | No Android default-assistant service/session implementation | Android 16 install + user selection + invocation/cancel test |
| P0 | No end-to-end integration proof across Android/web/Termux | Versioned contracts + authenticated test + real device evidence |
| P0 | Device access and permissions are not fully mapped to actions | Permission/risk matrix + denial/revocation tests |
| P1 | MainActivity is a large feature hub | Extracted, tested action routing and lifecycle-safe modules |
| P1 | Provider gateway and secure configuration are not unified | Provider contract, secret-handling tests, timeout/cancel tests |
| P1 | Sync transport and peer enrollment remain gated | Authenticated pairing, revocation, replay and two-device tests |
| P1 | Physical OnePlus/Android 16 runtime is unverified | Signed test build installed and smoke-test report |
| P2 | Stale docs and link coverage gaps | Registry consistency + local/external link CI |
| P2 | Release evidence and supply-chain controls need verification | SBOM, hashes, pinned actions, branch rules and release provenance |
| P2 | UI accessibility/performance on small screens needs evidence | Accessibility and low-resource device test report |

## Execution order

1. Freeze and record the 3.10 baseline; preserve main and all existing branches.
2. Verify current CI, workflows, open PRs, branch protection and toolchain proposals.
3. Close P0 Android assistant and permission/action framework.
4. Extract and test the agent orchestrator and safe tool registry.
5. Implement provider gateway and user-controlled credential handling.
6. Harden local Termux companion and authenticated pairing; keep network off until gates pass.
7. Implement consent-bound HIVE/MIND sync with backup, conflict quarantine and rollback.
8. Align website and Android capability reporting with the registry.
9. Run device, lifecycle, accessibility, performance, security and recovery tests.
10. Publish a release only when the evidence bundle and acceptance checklist pass.

## Acceptance rule

A module is complete only when code, tests, documented permissions, error handling, privacy/security review and runtime evidence all exist. If physical-device evidence is unavailable, label the module `partial` or `foundation`. Never report a plan, prototype, CI build or design document as a working device capability.


## Branch follow-up — 2026-12-18

After the baseline review, PR #32 introduced the Android assistant entry points and a local DFIR evidence-integrity helper. CI exposed a concrete Android resource-linking defect: `skynet_voice_interaction.xml` referenced the nonexistent `android:supportsLaunchFromKeyguard` attribute. The attribute was removed in the branch. The same resource error caused CodeQL's Java/Kotlin autobuild to fail; the Python CodeQL analysis completed successfully on the earlier run.

The branch then added `SkynetAiActivity`: user-configured Gemini 2.5 Flash chat over HTTPS, AES/GCM encryption of the API key using Android Keystore, foreground speech recognition through Android's recognizer intent, and Android TextToSpeech. The key is sent in the `x-goog-api-key` header, not in the URL. The activity is exposed from the Android home screen and the `ACTION_ASSIST` route. This is a client-side personal integration, not a production server-side gateway. Google warns that client applications carry API-key exposure risk; restrict the key and monitor its quota. No key is committed.

**Verification boundary:** source changes are committed to `feature/android-agent-integration`; the latest CI run must pass on the final PR head. No APK is yet declared ready until build, lint, package/signature and artifact checks pass. No physical OnePlus test has been performed. Website Pages deploys from `main`, so branch-only changes are not live on the public website until reviewed and merged. Android, browser and Termux memory remain separate; no live cross-device sync is claimed.


### E. Why the Android app did not behave like a connected AI assistant

**Observed in source**
- The original home-screen search action opens Google Search inside a WebView. It is a web-search feature, not an AI chat route.
- The existing `SkynetAiEngine`, `IntelligenceAi` and `CognitivePsychologyAi` classes perform local, rule-based text analysis. They do not call a hosted language model. Labels that implied remote modules were changed to explicitly say `LOCAL`.
- The website's main chat uses a limited local fallback when no Gemini key is configured. Advanced answers require the user to configure a Gemini key in that browser.
- Android had no AI provider chat screen or provider credential setup in the reviewed source.

**Branch changes**
- Added `SkynetAiActivity` with Gemini 2.5 Flash `generateContent` calls over HTTPS.
- API key is encrypted at rest using an AES/GCM key generated in Android Keystore; requests send the key in the `x-goog-api-key` header rather than a URL query parameter.
- Added an explicit home-screen route and an `ACTION_ASSIST` route into the AI chat.
- Browser Gemini now sends the key in the `x-goog-api-key` header and keeps it in per-tab `sessionStorage`, not persistent `localStorage`.

**Remaining limitations**
- A user-supplied Gemini API key is still required. No key is bundled. Google warns that direct client-side API-key use carries exposure risk; restrict the key to the Gemini API and set usage limits.
- This is a personal client integration, not a protected server-side provider gateway. There is no shared backend for Android/web/Termux, no synchronized chat history and no centralized account or billing layer.
- Gemini requests have not been validated with a real user key in a live app session. Build/lint/CodeQL and physical-device checks remain release gates.
