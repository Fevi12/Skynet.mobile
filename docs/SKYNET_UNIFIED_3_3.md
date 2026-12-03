# SKYNET Unified 3.3 — Core integrity and secure pairing design

**Status:** design and verification foundation. This document does not claim that secure device pairing or a unified live backend is already implemented.

## 1. Goal

Make the module registry a dependable source of truth, add automated regression checks, and define a safe path toward connecting the Android app, SKYNET MIND and the God's Eye web dashboard.

## 2. Delivered in this milestone

- Validate registry structure, unique module IDs, module names/scopes and the supported implementation statuses.
- Add automated Python tests for valid registries and malformed input.
- Run core checks independently in GitHub Actions.
- Keep feature status honest: `present`, `partial`, `foundation` and `planned` are distinct states.
- Preserve the current local-first privacy model.

## 3. Device Nexus: required protocol before implementation

1. Pairing begins only after a user explicitly starts it on both devices.
2. Use a short-lived, single-use pairing code or QR challenge. Never treat network discovery as permission.
3. Establish device identity with platform-backed public/private key storage where available. Private keys never leave the device.
4. Authenticate subsequent requests with signed challenges and TLS. Reject replayed, expired and incorrectly signed requests.
5. Default a newly paired device to status-only access. Memory, files and assistant actions require separate, revocable permissions.
6. Show paired devices, last-seen state and granted scopes. Provide immediate revoke and forget controls.
7. Do not expose arbitrary shell execution, hidden microphone access, silent file transfer or background remote control.

## 4. SKYNET MIND and dashboard boundary

- Local knowledge ingestion must remain explicit and user-controlled.
- Store source references and provenance alongside extracted knowledge; distinguish source material from generated summaries.
- Never describe a local index or rule-based response as a conscious or independently reasoning system.
- The static GitHub Pages dashboard remains browser-local unless a separately deployed, authenticated backend is deliberately introduced.
- A future shared memory API must define authentication, authorization, export, deletion, retention and conflict handling before sync is enabled.

## 5. Verification

Run the core suite with:

```sh
python -m unittest discover -s tests -v
```

The Android APK workflow remains a separate build and package-verification gate. Passing core tests does not prove that the APK installs or that device pairing works.

## 6. Next implementation gate

Implement Device Nexus only after its threat model, key lifecycle, API contract and Android permission UX are reviewed. Until then, the registry must continue to report the module as `planned`.
