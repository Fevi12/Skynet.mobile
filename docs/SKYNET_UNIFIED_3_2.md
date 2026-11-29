# SKYNET Unified 3.2 — Architecture and delivery plan

## Purpose
Unify the Android application, browser dashboard, local Python core, memory, voice entry points, diagnostics and explicitly paired devices under one documented architecture.

This release adds a documented module registry and a safe Android voice-assistant bridge. It does not claim that every planned module is implemented.

## System layers
1. **Experience:** Android app and GitHub Pages web UI.
2. **Assistant runtime:** local command router, optional model provider, speech input/output.
3. **Core services:** module registry, local memory, event/audit log, diagnostics.
4. **Device Nexus:** discovery, explicit pairing, authenticated sessions and revocation.
5. **Integrations:** Android Assistant intents, Google Assistant App Actions where approved, and optional Google Home APIs for supported devices.

## Current implementation boundaries
- The Android app and web dashboard are separate clients today.
- The web dashboard stores conversations in browser local storage. Gemini is optional and the key remains in that browser's local storage.
- Android has local assistant modules, speech features and network/device UI foundations.
- The current mesh agent advertises a service and exposes a health response. It is **not** a secure remote-control protocol and must not carry private memory or commands.
- The Python core exists, but it is not yet a single authenticated backend shared by every client.
- RuView is a separate research project. It is not silently merged into SKYNET and no room sensing or person tracking capability is claimed.

## Delivery sequence
### 3.2 foundation
- Preserve local databases, credentials, backups and legacy versions.
- Add a machine-readable module registry and architecture docs.
- Add an Android helper for invoking the system assistant and requesting speech recognition.
- Keep network discovery separate from authorization.
- Build and verify on GitHub Actions; deploy `docs/` through GitHub Pages.

### 3.3 secure device pairing
- Pair by user-approved one-time code or QR.
- Exchange per-device public keys; store private keys only in app-private storage.
- Require TLS and signed requests for any device-to-device data exchange.
- Provide visible connected-device list, last-seen time, revoke and forget controls.
- Default to status-only access; require separate consent for each higher-risk capability.

### 3.4 unified services
- Define versioned API contracts for memory, assistant requests and device status.
- Add migration and backup tests before any database schema change.
- Add optional local-first sync with conflict handling and explicit user-selected data categories.
- Add Wear OS / TV / desktop companion clients only where platform APIs permit.

## Security invariants
- Same Wi-Fi or Bluetooth visibility is not authorization.
- No arbitrary remote shell, hidden persistence, covert microphone, credential harvesting or bypass of platform security.
- No automatic transfer of contacts, messages, files, location or conversation history.
- Consequential actions require a visible confirmation.
- Users can stop discovery, revoke a paired device and export/delete local memory.
- Updates must preserve local data and create recoverable backups before replacing existing project files.

## What this release does not do
It does not install software on other devices, change their default assistant, activate always-on listening, root devices, bypass Android permissions or control Google Home devices without an official integration and user authorization.
