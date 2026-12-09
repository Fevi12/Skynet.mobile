# SKYNET maintenance and release audit — 2026-12-09

**Repository:** `Fevi12/Skynet.mobile`  
**Audited branch:** `main` at `65821e83f68b208c7a631c910a6b8cd80c9e25c3` (before this audit update)  
**Audit scope:** current GitHub tree, README, Android Gradle configuration and manifest, main activity navigation, public status registry/snapshot, website pages, relevant tests, open/merged PR metadata, release metadata and GitHub Actions run records.  
**Limits:** remote repository review only. No physical phone, Termux filesystem, watch, Bluetooth radio, Health Connect account, iLands account or browser-rendered Pages deployment was accessed.

## Executive assessment

SKYNET Android 3.10 (versionCode 13) and the public web dashboard are present on `main`. The repository has useful local-first modules and a substantial test suite, but it is not a unified live service: Android, browser and Termux stores remain separate; peer-sync and smart-home work is not connected to physical devices.

The latest audited main commit had five successful checks: Core Verification, Documentation Validation, Daily Health Check, CodeQL and GitHub Pages deployment. The Android APK workflow is path-filtered and did not run for that documentation-only commit. The Wearable Bridge PR was merged and its final PR head had successful Android build, lint, package/signature, documentation, core and CodeQL runs. Neither CI nor a published debug APK proves installation or runtime behavior on a real phone.

## Verified current state

| Area | Verified state |
|---|---|
| Main branch | `65821e83f68b208c7a631c910a6b8cd80c9e25c3` |
| Android | 3.10 / versionCode 13 / package `no.skynet.mobile` |
| Android toolchain on main | AGP 8.11.1, Kotlin Android plugin 2.2.20, Gradle wrapper 8.14.8, JDK 17, compile SDK 36, target SDK 35, min SDK 26 |
| Website | Pages deployment workflow succeeded for the audited main commit |
| Main checks | 5/5 successful for the audited main commit |
| Wearable PR #24 | Merged; final PR head CI successful; physical-device and watch attribution tests remain outstanding |
| Unified architecture PR #25 | Merged |
| iLands BYOA documentation PR #26 | Merged; documentation only, no Runner, Passport, authorization or live connection |
| Research catalogue PR #27 | Merged; research references are not installed dependencies |
| Dependabot PR #28 | Open; AGP 9.5.3 / Gradle 9.9.3 migration; CI succeeded on its head, but its base predates the audited main commit. Rebase and rerun against current main before merge |
| PR #17 | Open draft research/mobile-OS proposal; not part of the current shipped baseline; keep separate until reviewed and checked against current main |
| Main protection | GitHub reports `main` as unprotected. Required review/check gates are not enforced by branch protection |

## Findings corrected in this update

1. **Stale platform version:** `docs/skynet-unified.html` still labelled the platform as a 3.9 baseline while Android and the registry were already at 3.10. Updated to 3.10.
2. **Stale public snapshot date and wearable note:** `docs/skynet-status.json` still showed 2026-12-08 and said the latest wearable hardening awaited CI, although PR #24 had since merged and its final checks passed. Updated the snapshot and matching source registry scope while preserving the unverified physical-device boundary.
3. **Outdated audit report:** the previous maintenance audit listed PRs #24–#27 as open drafts. GitHub now reports all four merged. Replaced that obsolete snapshot with this current review.
4. **App discoverability:** added a direct in-app shortcut to this maintenance audit so the Android client can open the current project review.
5. **Regression coverage:** extended published-status tests to check the 3.10 Unified label and the Android audit shortcut.

## Build and release findings

- Main Android baseline remains on AGP 8.11.1 / Gradle 8.14.8 / Kotlin 2.2.20. It is a conservative, previously verified toolchain.
- PR #28 proposes AGP 9.5.3 with Gradle 9.9.3 and removes the redundant Kotlin Android plugin in favour of AGP's built-in Kotlin support. Android's official migration guidance confirms that AGP 9 enables built-in Kotlin and requires migration of the old plugin/DSL. The PR's CI is green on its own head, but its base is behind current main; do not merge until rebased and all checks rerun.
- The Android workflow creates a debug APK and labels releases as testing-only prereleases. Package identity and APK signature verification are not production signing.
- Android build workflow path filters intentionally skip app builds when only documentation changes. A successful Pages deployment therefore does not imply a new APK was built.
- Main's current app version and code have not been physically installed or smoke-tested on the user's phones in this audit.

## Remaining release blockers and priorities

### P1 — protect the main branch
Enable branch protection or a ruleset requiring pull requests and the relevant checks, disallow force-push/deletion, and require review for changes to app/security/workflow files. The current GitHub connection could read that main is unprotected but could not read or change protection settings.

### P1 — rebase and verify the build-system migration
Ask Dependabot to rebase PR #28 onto current main. Re-run Android build, lint, package/signature checks, core tests, docs validation and CodeQL. Compare the resulting APK against the existing 3.10 baseline before merging. Do not combine unrelated dependency changes.

### P1 — physical Android validation
Install the candidate debug APK on the intended phone only after the user chooses to test it. Validate first launch, upgrade path, permissions, denied/revoked permissions, offline mode, low storage, app lifecycle, Health Connect availability and crash-free navigation. No device install was performed here.

### P1 — wearable evidence
Xiaomi Smart Band 10 and Hama 5010/7010 still depend on their vendor apps and any data those apps actually share with Health Connect. BLE advertisement names are hints, not authenticated device identity. Validate each watch manually; do not claim direct pairing or per-watch attribution.

### P1 — real synchronization
The HMAC envelope, local journal, TLS/mTLS transport helpers and sync contracts are foundations. Production peer enrollment, secure key/certificate provisioning, active listeners, revocation, Android/Termux adapters and transactional HIVE/MIND application remain disabled or incomplete. No cross-device sync is active.

### P2 — website and registry quality
Keep the registry as the single source of truth and validate the public snapshot against it. Add a future local-link checker for every HTML page and a scheduled external-link check with sensible timeouts/retries; current docs validation verifies registry/snapshot consistency, not every remote URL.

### P2 — supply-chain hardening
Review GitHub Actions permissions and pin third-party actions to immutable commit SHAs with Dependabot updates. Existing workflows declare limited permissions in several jobs, but version tags alone are not immutable references.

### P2 — release evidence
Attach reproducible build metadata, dependency/SBOM output, APK SHA-256 and clear source commit information to every testing prerelease. Keep production signing as a separate, explicitly approved release process.

## Explicit non-claims

- No live Android ↔ web ↔ Termux data synchronization.
- No Home Assistant, MQTT, Zigbee, Z-Wave, Matter or BLE smart-home controller connected.
- No physical actuator, lock, alarm, camera or microphone automation enabled.
- No wearable pairing or direct Bluetooth control.
- No iLands Runner installation, Passport or account authorization.
- No production-signed APK or physical phone installation verified.
- No full historical source-code proof or complete external-link audit claimed.

## Conclusion

The latest mainline CI and Pages deployment are healthy, and the 3.10 Android baseline is consistent with the registry. This update removes several stale public-status claims and makes the audit accessible from the app. The largest unresolved risks are unprotected main, a pending major Gradle migration that needs a fresh rebase, missing physical-device validation and the absence of live cross-device integration. These are explicit gates, not completed features.
