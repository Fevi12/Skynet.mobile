# SKYNET Wearable Bridge — architecture and delivery gates

**Status: foundation / design specification.** This document defines the next integration boundary. It does not claim that a watch app, live pairing, sensor ingestion or physical-device test already exists.

## Goal

Make a paired smartwatch a first-class SKYNET device alongside Android phones and the Termux host. The first implementation target is **Wear OS**. Other watch platforms require separate adapters and must not be represented as supported until built and tested.

## Recommended upstream foundations

- [Android Wear OS samples](https://github.com/android/wear-os-samples): official Kotlin samples for the Wearable Data Layer, capability discovery, tiles, complications, watch faces and permissions.
- [Android Health samples](https://github.com/android/health-samples): official Health Connect and Wear OS Health Services examples.
- [Wearable Data Layer sample](https://github.com/android/wear-os-samples/tree/main/DataLayer): DataClient for durable state, MessageClient for transient messages/acknowledgements and CapabilityClient for discovering an installed companion app.

Use these as implementation references; do not copy large upstream projects into this repository. Verify each dependency's current API and license before adding it.

## Target architecture

```text
Wear OS SKYNET companion
  ├─ watch UI: glanceable status, notifications, approved quick actions
  ├─ local consent + runtime permission boundary
  └─ Wearable Data Layer
           ⇅
Android SKYNET phone (trusted pairing authority)
  ├─ Wearable capability discovery and companion transport
  ├─ Android Keystore-backed device identity/key adapter
  ├─ consent and scope enforcement
  └─ authenticated SKYNET sync envelope / durable journal
           ⇅ TLS only; explicit peer approval
SKYNET host / other approved devices
```

The Wearable Data Layer is the phone/watch transport, not a replacement for SKYNET's end-to-end peer authentication. The phone must validate every incoming event against the paired watch identity, protocol version, allowed scope, timestamp, size limits and replay state before it reaches the shared sync journal. Do not expose the host listener directly to the watch.

## First watch capabilities

1. **Device presence:** paired/available state, last-seen time, app version, battery percentage when exposed by supported APIs.
2. **SKYNET glance tile:** connection state, sync queue state and a small set of user-selected status indicators.
3. **Notifications:** phone-originated SKYNET notifications with an explicit, user-controlled watch display setting.
4. **Quick actions:** narrowly scoped commands such as acknowledge notification or request a status refresh. Sensitive or consequential actions require confirmation on the phone; no unrestricted remote shell, arbitrary app launch or home-device control.
5. **Optional activity summary:** user-selected Health Connect / Health Services data types only, with per-type runtime permissions, clear purpose and local retention controls. Health data is off by default and must not be added to general device telemetry.

## Message contract

Every watch event should be wrapped in the existing versioned SKYNET sync envelope and include:

- protocol and schema version;
- stable watch device ID and enrolled phone peer ID;
- message ID, nonce, creation time and bounded expiry;
- explicit event type and allowlisted scope;
- bounded payload and canonical digest;
- authenticated sender proof and receiver acknowledgement.

Initial allowlist: `presence`, `battery_summary`, `notification_ack`, `status_refresh_request`. Health/activity records must use a separately consented scope and separate retention policy. Reject unknown types, stale/replayed messages, oversized payloads, wrong recipients, revoked peers and missing consent. Never log health payloads or key material.

## Privacy and safety defaults

- Pairing is opt-in and requires a visible approval step on the phone.
- No silent enrollment, background microphone, continuous location, hidden sensor collection or unrestricted remote control.
- Health/fitness permissions are requested only when the user enables the corresponding feature; deny means the feature stays disabled.
- Prefer summaries and coarse event metadata over raw high-frequency sensor streams.
- Keep watch data local until the user enables a specific sync scope.
- Revocation must invalidate the watch's peer authorization and stop subsequent sync.
- Offline events are bounded, expire, and are deduplicated on reconnect.
- Battery-aware scheduling; do not keep a permanent high-rate sensor foreground service running for a dashboard.

## Implementation sequence

| Gate | Work | Exit evidence |
|---|---|---|
| W0 | Add Wear OS module and compatible Gradle/dependency setup | reproducible Gradle configuration and CI build |
| W1 | Phone/watch capability discovery and basic Data Layer message | paired emulator test, reconnect and offline behavior |
| W2 | Pairing approval, Keystore-backed identity and revocation | negative tests for unknown/revoked peers and key rotation |
| W3 | Route allowlisted watch events through authenticated sync journal | replay, expiry, recipient, scope and size-limit tests |
| W4 | Watch tile, notification and confirmed quick actions | UI tests and permission-denial tests |
| W5 | Optional Health Connect / Health Services adapter | per-data-type consent tests, no-data-without-permission tests |
| W6 | Physical watch + phone validation | recorded device/OS versions, battery and reconnect test results |

## Current integration blockers

The authenticated sync engine is being developed separately in [PR #22](https://github.com/Fevi12/Skynet.mobile/pull/22). Its current description explicitly leaves Android Keystore pairing/runtime wiring and physical-device deployment as release gates. The wearable bridge must not bypass those gates or claim production sync before they pass.

The Android app currently has one `:app` module, Java application code, compile SDK 36 and min SDK 23. Add a Wear OS module only after selecting compatible Android Gradle Plugin, Kotlin, Wear OS and min-SDK versions and verifying the actual paired watch target. Do not blindly copy sample version numbers.

## Acceptance checklist

- [ ] Watch is discovered only when the SKYNET companion capability is installed.
- [ ] Pairing is explicitly approved and survives process restart safely.
- [ ] Unknown, expired, replayed and revoked watch messages are rejected.
- [ ] Phone and watch show consistent sync acknowledgement state.
- [ ] No health data is read or transferred before explicit per-type consent.
- [ ] Revocation stops transfer; queued data expires and is cleared according to policy.
- [ ] CI builds both phone and watch artifacts.
- [ ] Physical-device test is completed before describing the integration as operational.
