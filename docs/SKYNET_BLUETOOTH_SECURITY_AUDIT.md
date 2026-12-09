# SKYNET Bluetooth Security Audit

**Status: passive BLE scanner implemented in Android source; no physical radio scan, pairing attempt, GATT session, or device test has been executed.**

## Authorized scope

This audit is limited to the owner's Xiaomi Smart Band 10, Hama Fit Watch 5010, Hama Smartwatch 7010, and the Android phone running SKYNET. Do not scan or interact with unrelated devices. Vendor applications remain responsible for pairing:
- Xiaomi Smart Band 10: Mi Fitness
- Hama Fit Watch 5010 / Smartwatch 7010: Hama FIT Move

## Current implementation boundary

`WearableHealthActivity` reads only user-authorized Health Connect records. `BluetoothAuditActivity` separately implements a manual, foreground-only, 10-second BLE advertisement scan using low-power scan settings. It filters possible model-name matches, displays advertised service UUIDs and RSSI, and does not use GATT, pair, write, retain addresses, or store results. Advertised names are unverified hints, not identity proof. A Health Connect record is not evidence of a live Bluetooth connection or proof of which watch produced it.

## Safe test stages

### B0 — Build and permission review
- Build the Android app and run lint before device testing.
- Review the manifest for least-privilege Bluetooth permissions.
- On Android 12+, request runtime Bluetooth scan/connect permissions only if a user-visible BLE feature is implemented.
- Do not request location permission for BLE scanning unless the platform/version and documented feature actually require it.
- Do not keep scanning in the background.

### B1 — Passive discovery (implemented in source; hardware validation pending)
- Start a short, user-initiated BLE scan while the audit screen is visible.
- Display only transient advertisement metadata: local name if broadcast, advertised service UUIDs, RSSI and observation count; the current screen does not persist scan results.
- Avoid persisting raw MAC addresses, stable identifiers, payload bytes, or nearby-device inventories.
- Never infer a model from a name alone. Mark matches as unverified until confirmed by the user.
- Stop the scan automatically after a short bounded window and on screen exit.

### B2 — Pairing and access-control checks (manual, vendor-app owned)
- Confirm each watch is paired through its vendor app.
- Observe whether the vendor app requires an explicit confirmation/PIN/passkey where applicable.
- Do not attempt pairing bypass, impersonation, PIN brute force, or credential extraction.
- Do not disconnect, reset, or alter a paired watch during testing.

### B3 — GATT security (only after a documented feature exists)
- Do not connect to arbitrary GATT services.
- Use only documented, user-approved characteristics and read-only operations.
- Verify that protected characteristics reject unauthenticated access through normal platform APIs.
- No writes, firmware updates, command injection, fuzzing, replay injection, or denial-of-service testing.

### B4 — Health Connect consent checks
- Deny each requested permission and verify the corresponding data remains unavailable.
- Grant one data type at a time and verify the app reads only that type.
- Revoke access and verify subsequent reads stop.
- Do not put raw health values in logs or cross-device sync by default.

## Acceptance evidence

For each model, record:
- watch model and firmware version (user-confirmed);
- Android version and SKYNET build SHA;
- vendor app name/version and pairing status (user-confirmed);
- scan start/end timestamps and advertised service UUIDs, if any;
- permission decisions and test outcome;
- whether the result is observed, user-confirmed, or inferred.

Redact personal identifiers and health values. A missing advertisement is inconclusive: watches may not advertise continuously or may use vendor-specific behavior.

## Stop conditions

Stop immediately if a test would affect another person's device, disrupt connectivity, alter watch state, expose personal data, or require bypassing authentication. Report unknowns as unknown; do not label a device vulnerable without reproducible evidence.

## Current result

**Not yet tested on hardware.** Source now contains a bounded, foreground-only BLE advertisement scanner and a separate Health Connect reader. No GATT client or pairing implementation exists. CI for the latest hardening commits is pending. The next gate is installing the fresh APK and exercising permission, timeout, background-stop and model-advertisement cases on the owner's phone.
