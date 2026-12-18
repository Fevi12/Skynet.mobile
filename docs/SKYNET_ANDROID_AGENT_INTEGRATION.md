# SKYNET Android Agent Integration Plan

Status: partial implementation in branch `feature/android-agent-integration`; all device and release gates remain open.

## Objective
Make SKYNET the user's unified assistant across the Android app, SKYNET website and an optional local Termux companion. Use Android-supported APIs and explicit user-granted permissions. Do not attempt root access, hidden control, permission bypasses or persistent covert recording.

## Target device
OnePlus CPH2663, Android 16. Keep the existing application ID `no.skynet.mobile`, package identity and release pipeline intact. Do not assume files from an older Samsung device exist on this phone.

## Architecture
1. **Android Assistant Shell** — A user-selected `ACTION_ASSIST` activity entry point is present and routes into the online AI chat. An incomplete `VoiceInteractionService` scaffold was removed because its required recognition-service integration was not implemented. The chat uses explicit, user-triggered Android speech recognition and TextToSpeech. A true `VoiceInteractionService` with in-session recognition remains deferred until a valid recognition-service design and Android 16 device tests exist.
2. **Agent Orchestrator** — a permission-aware action registry. Every action declares required permission, risk level, input validation, timeout and audit event. Low-risk local actions may run directly; sensitive actions require a confirmation screen.
3. **Voice** — foreground, user-initiated speech capture and Android TextToSpeech. No always-on microphone by default. Clearly show microphone state and stop controls.
4. **Android bridges** — use supported intents, app discovery/package visibility, notification listener only with explicit special access, accessibility service only for a narrowly described user-enabled accessibility use case, and Health Connect only with individual permissions. Do not promise arbitrary app control.
5. **Local companion** — optional Termux Python service bound to loopback by default. If LAN pairing is later added, require authenticated pairing, TLS, replay protection, scoped capabilities and explicit consent. No unauthenticated open port.
6. **AI provider gateway** — Android now has a Gemini 3.8 Flash chat adapter with a user-supplied key encrypted at rest through Android Keystore. The website still uses a browser-local Gemini key and local history. There is no shared server-side gateway, centralized secret vault, cross-device memory or guaranteed free API quota. Do not commit secrets.
7. **HIVE / local knowledge** — retain source provenance and bounded imports. Treat imported documents as data, never executable instructions. Android and Termux databases remain separate until a reviewed, consent-based sync protocol is implemented.
8. **Website parity** — share API contracts, feature registry and status definitions, not privileged Android capabilities. Browser features must clearly label browser-only functions and require explicit user selection for file access.
9. **God's Eye** — distinguish real device telemetry from demo/synthetic data. Only display live location/sensors when the user explicitly enables the relevant permission and feed.
10. **Observability and repair** — health checks, structured logs with secret redaction, diagnostics export, tests and rollback. No autonomous destructive repairs.

## Permission and safety model
- Default deny. Ask only when a feature is first used.
- Explain purpose before Android runtime or special-access permission prompts.
- Confirm before sending messages, making purchases, sharing location/data, deleting files, installing packages, changing security settings or executing shell commands with side effects.
- Keep an audit trail that the user can inspect and clear.
- Never collect credentials, messages, contacts, health data or location without a feature-specific user action and permission.
- Provide immediate stop/revoke controls for background services and integrations.

## Delivery gates
### Gate 0 — Baseline and safety
- Inventory current Android activities, Gradle configuration, manifest, website modules and CI.
- Add tests for permission declarations, exported components, secret scanning and module capability claims.
- Preserve existing app identity and release workflows.

### Gate 1 — Assistant entry point
- Add assistant service classes, manifest metadata and session UI.
- Add onboarding explaining how to select SKYNET in Android's default digital assistant settings.
- Verify install, launch, selection, invocation, cancellation and fallback on Android 16.

### Gate 2 — Agent action framework
- Define typed action contracts, permission checks, risk classification, confirmation UI and audit log.
- Start with safe actions: open SKYNET screens, search local HIVE, show network status, start/stop an explicitly configured local companion.

### Gate 3 — Voice and provider gateway
- Add foreground speech-to-text and text-to-speech flows.
- Add provider abstraction, user-configured credentials and error/offline handling.
- Test key redaction and network failure paths.

### Gate 4 — Optional Termux bridge
- Define loopback protocol, pairing, authentication, request limits and revocation.
- Keep LAN transport disabled until TLS and device identity are verified.
- Add integration tests for replay, unauthorized peers and malformed requests.

### Gate 5 — Website parity and sync
- Publish shared capability registry and API schemas.
- Label capabilities as Android-only, browser-only, local companion or shared.
- Implement only consented, authenticated sync with conflict handling and export/delete controls.

### Gate 6 — Release verification
- Run unit tests, Android lint/build, APK identity/signature checks, web tests and security checks.
- Publish an evidence-based status report distinguishing implemented, partial, foundation and planned.
- Do not mark a gate complete without test or device evidence.

## Current known baseline
The repository README describes Android 3.10 / versionCode 13, app ID `no.skynet.mobile`, a website with browser speech and optional Gemini integration, and local HIVE foundations. It explicitly states that browser, Android and Python states are not synchronized; no always-on microphone or hidden device control exists; and network transport for the private mesh is disabled. The working branch now declares an `ACTION_ASSIST` activity route and an online AI chat activity. The incomplete VoiceInteractionService scaffold was removed; in-chat speech recognition is user-triggered. Physical-device verification and shared Android/web/Termux state remain incomplete.

## Definition of done
SKYNET is selectable as Android's assistant, opens a working session on invocation, supports user-initiated speech, executes only registered permission-scoped actions, provides confirmation for sensitive actions, can optionally communicate with a paired local companion, and reports truthful capability status consistently in Android and the website.
