# SKYNET Wearable Bridge — architecture and delivery gates

**Status: partial / Android Health Connect reader and passive BLE advertisement screen implemented in source. A previous PR head passed Android APK build/lint/signature CI; latest hardening commits require a fresh CI run. Installation, runtime permissions and physical data flow remain unverified.** The current adapter reads consented Health Connect summaries only. It does not pair watches or prove which watch supplied a record.

## Goal

Make a paired smartwatch a first-class SKYNET device alongside Android phones and the Termux host. The implementation target is a **vendor-adapter bridge** for the user's confirmed devices: Xiaomi Smart Band 10 and Hama Fit Watch 5010 / Smartwatch 7010. These are not Wear OS watches. Wear OS remains a separate future adapter, not the transport for these devices.

## Confirmed device families and supported routes

| Device | Vendor app / pairing route | Candidate SKYNET data path | Current status |
|---|---|---|---|
| Xiaomi Smart Band 10 | Mi Fitness; pair inside the app (not Zepp Life) | Mi Fitness → Health Connect → SKYNET Android Health Connect adapter | Adapter source implemented; vendor export, granted permissions and actual records still need on-device verification |
| Hama Fit Watch 5010 (article 00178616 / 00178617) | Hama FIT Move; pair as Smart Watch 5010 in the app | Hama FIT Move → Health Connect → SKYNET Android Health Connect adapter, where the app exposes the relevant data types | Adapter source implemented; verify app version, granted permissions and actual records on-device |
| Hama Smartwatch 7010 (article 00178618) | Hama FIT Move; pair as Smartwatch 7010 in the app | Hama FIT Move → Health Connect → SKYNET Android Health Connect adapter, where the app exposes the relevant data types | Adapter source is generic; verify app version and granted Health Connect records on-device |

The vendor apps own Bluetooth pairing and device-specific protocols. SKYNET must not attempt to impersonate these apps or connect directly to undocumented BLE characteristics. The common integration point is Android Health Connect where the vendor app actually writes supported record types. Data availability, freshness and categories must be checked on-device; never infer that every sensor metric is available.

### Vendor-specific setup notes

- **Xiaomi Smart Band 10:** Xiaomi documents Android 8.0+ and Bluetooth 5.4 support, Mi Fitness-only pairing (not Zepp Life), and third-party data synchronization. Pair in Mi Fitness → Device → Add device, approve the checkmark on the band, then enable cloud sync and the Health Connect option under Profile → Third-party data if it is offered by the installed app/region. Keep Mi Fitness allowed to run in the background for reliable sync.
- **Hama Fit Watch 5010 and Smartwatch 7010:** Hama lists both models under Hama FIT Move. Pair from the app's device search and confirm the pairing prompt. Hama's documentation describes Health Connect integration for FIT Move; only ingest the categories actually exposed and authorized in Health Connect. Do not use the older Hama FIT app for these listed models.

## Implemented Android components (source-level)\n\nThe separate `BluetoothAuditActivity` provides a manual, foreground-only, 10-second low-power BLE advertisement scan. It filters likely name matches for Smart Band 10 and Hama model numbers, groups public advertised metadata, caps visible groups, and stops on timeout, explicit stop, pause and destroy. It does not establish device identity or pair/connect to a watch. Physical scanning has not been performed.

The Android app now includes a dedicated SKYNET Health Connect screen. It checks provider availability, requests read-only permissions for steps, heart rate, sleep sessions and exercise sessions, and displays a seven-day aggregate/record-count summary. It rechecks permissions before every read and does not write health data. The adapter deliberately labels Health Connect as the source and does not claim direct Bluetooth state or per-watch attribution. The earlier PR head compiled and passed Android lint/signature verification in GitHub Actions. Subsequent hardening commits require a fresh CI run. It is not yet installed on the user's phone, granted access, or confirmed to receive records.

**Compatibility change:** Health Connect SDK 1.1.0 requires Android API 26 or later, so this branch raises the app's minimum SDK from 23 to 26. Android 8 can run the SDK but Health Connect provider availability is generally Android 9+; the screen reports unavailable rather than pretending to connect. This drops support for Android 6/7 if the change is merged.

## Recommended upstream foundations

- [Android Wear OS samples](https://github.com/android/wear-os-samples): official Kotlin samples for the Wearable Data Layer, capability discovery, tiles, complications, watch faces and permissions.
- [Android Health samples](https://github.com/android/health-samples): official Health Connect and Wear OS Health Services examples.
- [Wearable Data Layer sample](https://github.com/android/wear-os-samples/tree/main/DataLayer): DataClient for durable state, MessageClient for transient messages/acknowledgements and CapabilityClient for discovering an installed companion app.

Use these as implementation references; do not copy large upstream projects into this repository. Verify each dependency's current API and license before adding it.

## Target architecture

```text
Xiaomi Mi Fitness / Hama FIT Move (vendor-owned BLE pairing)
           ⇅ Bluetooth (vendor app controls connection)
Android Health Connect (user-granted record permissions)
           ⇅ Android Health Connect API
SKYNET Android adapter (trusted consent and validation boundary)
  ├─ Wearable capability discovery and companion transport
  ├─ Android Keystore-backed device identity/key adapter
  ├─ consent and scope enforcement
  └─ authenticated SKYNET sync envelope / durable journal
           ⇅ TLS only; explicit peer approval
SKYNET host / other approved devices
```

For these confirmed devices, SKYNET does not own the Bluetooth link: Mi Fitness and Hama FIT Move do. Health Connect is a local Android data broker, not a device-pairing protocol or a replacement for SKYNET's peer authentication. The Android adapter must read only records the user has granted, record source package/type/time, apply bounded retention and deduplicate imports. It must not upload health data to the mesh by default. Cross-device export requires a separate explicit health-data scope and authenticated sync.

## First capabilities

1. Vendor-app pairing status and last successful Health Connect import, where observable.
2. User-approved Health Connect summaries such as steps, exercise sessions, sleep and heart-rate records only when those types are actually present and separately authorized.
3. SKYNET glance/status view and non-sensitive notification acknowledgements after a native companion UI exists.

Do not claim direct watch control, live sensor streaming or universal BLE support from this Health Connect path.

## Future Wear OS adapter

Wear OS devices can use Google's Wearable Data Layer (`DataClient`, `MessageClient`, `CapabilityClient`) in a separate companion module. This path does not apply to Xiaomi Smart Band 10 or the Hama 5010/7010 models above.

## First watch capabilities

1. **Device presence:** vendor-app/Health Connect availability and last successful import; watch battery or direct paired state only if a supported API exposes it.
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
| W0 | Implement Android Health Connect read adapter and permissions UX | Source added; earlier PR-head CI passed APK build/lint/signature checks; latest hardening commits need fresh CI; permission-denial and source/type provenance tests remain pending |
| W0b | Verify Mi Fitness + Hama FIT Move records on the actual phone | per-model sample records and supported data-type matrix |
| W0c | Add Wear OS module only for a confirmed Wear OS device | reproducible Gradle configuration and CI build |
| W1 | Phone/watch capability discovery and basic Data Layer message | paired emulator test, reconnect and offline behavior |
| W2 | Pairing approval, Keystore-backed identity and revocation | negative tests for unknown/revoked peers and key rotation |
| W3 | Route allowlisted watch events through authenticated sync journal | replay, expiry, recipient, scope and size-limit tests |
| W4 | Watch tile, notification and confirmed quick actions | UI tests and permission-denial tests |
| W5 | Optional Health Connect / Health Services adapter | per-data-type consent tests, no-data-without-permission tests |
| W6 | Physical watch + phone validation | recorded device/OS versions, battery and reconnect test results |

## Current integration blockers

The authenticated sync engine is being developed separately in [PR #22](https://github.com/Fevi12/Skynet.mobile/pull/22). Its current description explicitly leaves Android Keystore pairing/runtime wiring and physical-device deployment as release gates. The wearable bridge must not bypass those gates or claim production sync before they pass.

The Android app currently has one `:app` module, Java and Kotlin application code, compile SDK 36 and min SDK 26. The Health Connect dependency caused a deliberate min-SDK increase from 23 to 26, dropping Android 6/7 support; preserve this compatibility change in release notes and do not merge without accepting that impact. Add a Wear OS module only after selecting compatible Android Gradle Plugin, Kotlin, Wear OS and min-SDK versions and verifying the actual paired watch target. Do not blindly copy sample version numbers.

## Acceptance checklist

- [ ] Xiaomi Smart Band 10 is paired through Mi Fitness, not direct SKYNET BLE.
- [ ] Hama Fit Watch 5010 and Smartwatch 7010 are paired through Hama FIT Move.
- [x] Health Connect adapter source requests read-only, per-type permissions and rechecks them before reading.
- [x] Earlier PR-head Android APK build, lint and package/signature verification passed in GitHub Actions.\n- [ ] Fresh CI after latest hardening commits passes; adapter is installed and verified on the actual phone.
- [ ] Source attribution, timestamps, deduplication and local retention are tested.
- [ ] Health data is excluded from mesh sync unless a separate explicit scope is approved.
- [ ] Wear OS discovery is implemented only for a separate confirmed Wear OS companion.
- [ ] Pairing is explicitly approved and survives process restart safely.
- [ ] Unknown, expired, replayed and revoked watch messages are rejected.
- [ ] Phone and watch show consistent sync acknowledgement state.
- [ ] No health data is read or transferred before explicit per-type consent.
- [ ] Revocation stops transfer; queued data expires and is cleared according to policy.
- [ ] CI builds both phone and watch artifacts.
- [ ] Physical-device test is completed before describing the integration as operational.


### Data availability and fallback

- Hama FIT Move documents Android Health Connect synchronization. Its app also documents a user-initiated CSV export under User → Settings → Personal data management → Export personal data. CSV import may be offered as an explicit local fallback if a model's required record types are absent from Health Connect; it is not a live Bluetooth sync path.
- Xiaomi's Smart Band 10 FAQ documents third-party data synchronization, and the current Mi Fitness Android listing declares Health Connect synchronization. The user must enable cloud sync and select Health Connect in Third-party data if available for their account/region. SKYNET must inspect Health Connect permissions and actual records rather than assuming all Xiaomi metrics are exported.
- No vendor account credentials, session cookies, private cloud endpoints or reverse-engineered BLE commands may be collected by SKYNET.
