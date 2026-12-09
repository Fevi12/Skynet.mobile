# SKYNET Vision, Voice, Terminal and OS integration plan

**Baseline inspected:** Android app package no.skynet.mobile, version 3.10 / versionCode 13, compile SDK 36, target SDK 35, min SDK 26. MainActivity currently offers manual speech recognition, text-to-speech and a button that opens the current system assistant. It explicitly states that background listening is not enabled. The website already links to downloads.html; that page resolves the newest published prerelease APK through the GitHub Releases API.

## Vision / Lens-style camera

### Implementable in the Android app
- CameraX preview and image analysis with lifecycle-bound camera.
- On-device OCR, barcode reading, face detection and coarse object detection.
- Describe visible objects and scene content using a separately configured AI vision service when the user explicitly chooses online analysis.
- Show confidence/uncertainty, source mode (on-device/online), and when a model is unavailable.
- Optional capture, crop, copy OCR text, and user-initiated share/search.
- Camera permission requested only when entering Vision; visible preview and capture indicator; no hidden background capture.
- Process frames with STRATEGY_KEEP_ONLY_LATEST, close every ImageProxy and throttle inference to protect battery/heat.

### Expression cues, not an emotion detector
The app may report observable model outputs such as “smile detected” or “eyes appear closed” when the person knowingly opts into face analysis. It must not infer a person's true emotional state, intent, honesty, mental health, personality, vulnerability or consent from facial appearance. Do not assign emotion scores or label a person as angry, depressed, dangerous, attracted, deceptive or similar. Explain that expressions are ambiguous and culturally/contextually dependent. Do not identify a person.

### Current status
CameraX/ML Kit dependencies and a native camera pipeline are a proposed implementation step; semantic recognition of arbitrary objects, visual Q&A and live translation require separate model/API integration and device testing. ML Kit's general object detector gives coarse categories, not full Google Lens search coverage.

## Voice / Hey SKYNET
- Keep manual push-to-talk and TTS as the reliable baseline.
- Add an explicit request for Android's assistant role using RoleManager where available, with user confirmation.
- Handling ACTION_ASSIST does not itself create an always-on wake-word service.
- A real system hotword service requires a compliant VoiceInteractionService, user selection, microphone privacy disclosure, foreground/system lifecycle compliance and device/OEM validation. Never secretly listen or try to override Google's hotword.
- Hey Google remains controlled by Google and the device's selected assistant. SKYNET can offer a supported handoff, not hijack it.

## SKYNET Terminal
- Provide a local, clearly labelled app-scoped terminal for diagnostics and approved commands.
- Start unprivileged under the Android app UID; no root assumptions, no su, no bootloader/partition/SELinux changes.
- Commands must be allow-listed and bounded; display working directory, exit code and truncated output.
- No remote shell, arbitrary network command execution or automatic command execution by an AI agent.
- A full Linux shell requires an explicitly installed Termux/container/VM environment and is a separate integration.

## Universal Intelligence OS
“OS” has three layers:
1. SKYNET app/shell on stock Android today.
2. SKYNET Desktop environment as a user-space Linux shell and services.
3. SKYNET Mobile OS distribution only after a device-specific AOSP build, verified boot/signing, vendor drivers, OTA rollback and physical test programme.
An app cannot replace Android's kernel, system UI, permissions, or boot chain on an ordinary unrooted phone.

## Network and online intelligence
- Online mode: use documented HTTPS services with per-provider configuration, TLS, explicit data disclosure, quotas and timeouts.
- Offline mode: bundled/local OCR and approved local models remain available; clearly label features requiring internet.
- Private LAN mode: authenticated gateway, enrolled peers and scoped API access; never expose debug ports or an unauthenticated server.
- No universal connectivity promise: satellites, Starlink and cellular/Wi-Fi are external services and hardware/account dependent. SKYNET may integrate with documented APIs or network status where authorized; it cannot create Starlink service from an app.

## Inspiration and originality
Study Linux (shell, pipes, composability), Apple platforms (cohesive interaction, privacy and accessibility), Tesla (integrated control surfaces and OTA discipline), SpaceX (telemetry and fault-tolerant engineering), and Starlink (distributed connectivity concepts). Use these as engineering references, not as copied branding or claims of partnership.

## Acceptance gates
- Android build and unit tests pass.
- Camera permission denial, rotation, background/foreground, low-light, no-model and thermal-throttle cases tested.
- OCR/object/face processing verified on physical devices.
- Camera and microphone never activate without visible user action/consent.
- Terminal rejects unlisted commands and cannot access external devices as root.
- Assistant-role request is explicit and reversible; no wake word claimed without VoiceInteractionService.
- Online API has a privacy notice, data minimization and offline fallback.
- Website download points to a published signed artifact with checksum and source commit.
- OS image and OTA are not called ready until reproducible builds and boot/rollback tests pass.
