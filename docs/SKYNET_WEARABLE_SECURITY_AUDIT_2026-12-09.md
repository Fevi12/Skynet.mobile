# SKYNET wearable security and integration audit — 2026-12-09

## Scope

Static source and repository review of PR #24, covering:
- Xiaomi Smart Band 10 (Mi Fitness pairing path)
- Hama Fit Watch 5010 and Hama Smartwatch 7010 (Hama FIT Move pairing path)
- Android BLE advertisement metadata screen
- Android Health Connect read adapter
- Android manifest, Gradle configuration and pull-request verification workflow

This is not a physical penetration test. The GitHub environment cannot access the phone Bluetooth radio, nearby watches, Android runtime permissions, or vendor-app state.

## Findings and changes made

### BLE advertisement audit

The first implementation appended one line per callback. Because every line included a timestamp, its duplicate check could not suppress repeated advertisements. This could grow the screen output unnecessarily during a scan.

Changes made:
- Group observations by advertised public name and service UUID set.
- Track sighting count and strongest observed RSSI per group.
- Bound the display to 50 groups and the scan window to 10 seconds.
- Start the scan state before invoking the platform scanner, so early callbacks are not discarded.
- Stop scanning on timeout, user stop, activity pause and activity destruction.
- Keep Bluetooth addresses and raw advertisement bytes out of display and storage.
- Limit displayed results to advertised names matching Xiaomi / Mi Band / Smart Band 10 / Hama / 5010 / 7010.
- Do not connect over GATT, pair, read characteristics, write characteristics, issue device commands, or capture health values.

Limitations:
- A watch that does not advertise a recognizable name will not appear.
- A watch connected to its vendor app may not advertise in a way this screen can observe.
- Advertisement names and UUIDs are not proof of device identity; they can be absent or spoofed.
- Grouping by public name and UUIDs can combine multiple devices with identical advertisements.
- RSSI is approximate and does not establish distance or successful pairing.

### Health Connect adapter

The first version treated all four health permissions as all-or-nothing. That prevented a user from using steps if they declined heart-rate, sleep, or exercise access.

Changes made:
- Ask for Health Connect access only after the user presses the access button; opening the screen no longer launches a permission prompt automatically.
- Recheck current grants immediately before every read.
- Read each category only when that category's permission is currently granted.
- Display denied categories as not authorized rather than blocking all authorized categories.
- Label heart-rate, sleep and exercise counts as first-page counts so they are not mistaken for complete totals.
- Continue to disclose that Health Connect does not prove direct Bluetooth connectivity or identify which watch contributed each record.

No health records are written, and no health values are sent to the cross-device sync layer.

## Build and repository validation

A GitHub Actions Android PR verification run on the earlier implementation completed successfully:
- Debug APK build: passed.
- Android lint task: passed.
- APK package ID and signature verification: passed.
- Debug APK artifact uploaded by GitHub Actions.

That successful run predates the latest source hardening commits in this audit. The final updated head must receive its own green CI result before the changes are considered build-verified.

Core Verification and Daily Health Check also passed on the earlier PR head. CodeQL was still running at the time of the earlier status snapshot.

## Remaining release gates

- [ ] Confirm the latest PR head has a successful Android build and lint run.
- [ ] Install the resulting APK on the actual Android phone.
- [ ] Run the 10-second scan with each watch nearby, with vendor apps open and closed.
- [ ] Record only model, Android version, app version, permission outcome, advertised name/UUID and RSSI; do not collect health values or Bluetooth addresses in the audit report.
- [ ] Test Bluetooth disabled, permission denied, permission revoked, and activity background/close behavior.
- [ ] Confirm Mi Fitness and Hama FIT Move actually publish the expected data types to Health Connect on this account and region.
- [ ] Verify source attribution and pagination before presenting record counts as complete.
- [ ] Keep Health Connect data local; no cross-device health sync unless a separate, explicit scope is approved.

## Security boundary

This audit is limited to passive observation of public BLE advertisement metadata and consented, read-only Health Connect data. It does not attempt pairing bypass, spoofing, replay injection, disruption, credential capture, private characteristic access, or extraction of another device's data.

The PR must remain a draft until CI and physical-device acceptance gates pass.