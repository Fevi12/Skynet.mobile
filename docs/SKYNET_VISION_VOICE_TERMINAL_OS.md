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


---

# SKYNET Signal Intelligence, Audio Analysis, Enigma and Responsible Visual OSINT

**Product rule:** Every module, screen, service and published artifact is named SKYNET. This is a modular extension of the existing Android app, not a claim that a new mobile operating system or universal sensor platform already exists.

## 1. Audio Intelligence

### First implementation in Android
`AudioIntelligenceActivity` is an explicit, foreground-only microphone tool:
- Requests `RECORD_AUDIO` only when the user presses Start.
- Captures mono PCM at 16 kHz while the screen is visible.
- Computes RMS amplitude (dBFS), dominant spectral peak and spectral centroid from short windows.
- Produces cautious acoustic descriptions such as very quiet, low-frequency dominant, mid-band dominant or high-frequency dominant.
- Stops capture when the Activity leaves the foreground; raw audio is not saved or transmitted by this module.

This is an acoustic instrument, not a certified sound-event classifier. It does not yet identify every sound, speaker, language, music genre, alarm, animal, machinery fault or environmental event. Those require separately evaluated on-device models and labelled test data.

### Frequency limits
At 16 kHz sampling, the theoretical Nyquist limit is 8 kHz; actual microphone response and Android audio processing reduce practical accuracy. This module analyses microphone audio only. It is not a radio-frequency (RF), radar, ultrasound, Wi-Fi, Bluetooth-spectrum or satellite spectrum analyzer. RF analysis needs suitable external receiver hardware (for example a supported SDR) and explicit integration.

### Sound and emotional language
The interface describes measurable properties: pitch range, loudness, rhythm, spectral balance, transient/continuous character and speech-like/non-speech-like patterns when a validated model is later available. It must not claim to know a speaker's inner emotional state, intent, honesty, mental health or personality from their voice. Do not output emotional labels or psychological scores. Any future user-facing description must say that vocal expression is ambiguous and context dependent.

## 2. SKYNET Vision and responsible OSINT

Current camera pipeline includes OCR, coarse object detection, face-presence/expression cues, barcode scanning and general image labels, all initiated by opening the Vision screen and granting camera permission. These are on-device signals, not a complete Google Lens replacement.

Permitted research workflow:
1. User points the camera at a public object, landmark, product, document they are entitled to inspect, QR code or barcode.
2. SKYNET extracts visible text, barcode payload and coarse image labels.
3. SKYNET can offer a user-initiated lookup against public, documented sources, clearly showing source and retrieval time.
4. Results are presented as leads with uncertainty, not verified identity or proof.

Disallowed design goals:
- Face recognition or identification of a private person.
- Inferring a person's identity, private attributes, emotion, vulnerability or intent from their face or voice.
- License-plate owner lookups, covert tracking, stalking, doxxing or building dossiers on private individuals.
- Hidden camera/microphone capture, background surveillance or bypassing permissions.
- Treating image metadata, a model label or a search result as verified fact.

For evidence workflows, preserve provenance, timestamps and user consent; avoid collecting unrelated bystanders. Offer local-only processing where possible and explain before any image/text is sent to an online provider.

## 3. SKYNET Enigma Lab

`EnigmaActivity` adds a self-contained educational Enigma I-style exercise using rotors I-II-III, reflector B and starting position AAA. It demonstrates reciprocal substitution and basic letter-frequency statistics.

Current scope is deliberately limited: no configurable plugboard, ring settings, historical key procedures, Bombe, modern cryptographic security or production secrecy. The Enigma cipher is historically important but cryptographically obsolete. Never use it to protect real secrets. A future expanded lab should include configurable rotors/rings/plugboard, test vectors, rotor trace visualization and a separate classical-cipher frequency-analysis workspace.

## 4. SKYNET system architecture

Keep one product identity with isolated, permission-scoped modules:
- SKYNET Core: orchestration, policy, memory, settings and audit events.
- SKYNET Vision: camera, OCR, image labels, barcodes and user-directed public-source research.
- SKYNET Audio: foreground microphone capture, acoustic features and later validated sound-event models.
- SKYNET Enigma Lab: historical cipher simulation and cryptanalysis education.
- SKYNET Terminal: bounded, app-scoped diagnostics; no root shell or arbitrary command execution.
- SKYNET Network: online HTTPS providers, private LAN peers and offline fallback.
- SKYNET Update: signed release metadata, checksum validation, staged rollout and rollback design.
- SKYNET UI: consistent navigation, accessibility, clear sensor state and permission controls.

## 5. Online, offline and external hardware
- Online lookups require explicit user action, documented HTTPS sources, source links, privacy disclosure and rate limits.
- Offline mode should continue local OCR, barcode decoding and acoustic measurement where bundled models are available.
- Private-network mode requires enrolled devices, mutual authentication, scoped permissions and revocable tokens.
- Bluetooth, Wi-Fi, SDR, satellite and Starlink functionality depends on actual device radios, compatible hardware, service coverage, account and provider APIs. SKYNET cannot create unsupported radio capabilities in software alone.

## 6. Verification gates
- Gradle build and all repository checks pass on the exact PR head.
- Run on physical Android devices across microphone/camera permission denied, granted, revoked, lifecycle changes and thermal load.
- Confirm audio capture stops on background/lock and no raw audio is persisted.
- Verify frequency results with known test tones (e.g. 440 Hz and 1 kHz); document microphone tolerance.
- Verify Enigma known-answer tests, reciprocity and stepping edge cases before claiming historical fidelity.
- Verify barcode, OCR and scene labels with non-sensitive public objects and false-positive tests.
- Verify no private-person identification or emotion inference in Vision/Audio.
- Verify public lookup citations and timestamps, and never expose personal data from identifiers.
- Do not publish a new APK until CI passes and the artifact is traceable to the source commit.

## 7. Research references
- Android AudioRecord: https://developer.android.com/reference/android/media/AudioRecord
- Android microphone foreground-service rules: https://developer.android.com/reference/android/content/pm/ServiceInfo#FOREGROUND_SERVICE_TYPE_MICROPHONE
- ML Kit on-device APIs: https://developers.google.com/ml-kit/guides
- ML Kit barcode scanning: https://developers.google.com/ml-kit/vision/barcode-scanning/android
- ML Kit object detection: https://developers.google.com/ml-kit/vision/object-detection/android
- Enigma simulator reference implementation (educational): https://github.com/GodHermit/enigma-machine
- Enigma implementation with shared CLI/WebAssembly core (engineering reference): https://github.com/reimunyancat/enigma

**Inspiration policy:** Learn from Linux composability, Apple's coherent and privacy-conscious UX, Tesla-style integrated control surfaces, SpaceX-style telemetry and fault tolerance, and Starlink's distributed-network engineering. SKYNET's implementation, name, visual language and code remain original; no affiliation is implied.

---

# SKYNET Global Intelligence: GPS, public satellite data, astronomy and 1881

## GPS / location
`GlobalIntelligenceActivity` adds an explicit one-shot location action. It requests Android coarse/fine location permission only after the user taps the control, displays coordinates, reported accuracy, altitude when available and timestamp, and offers a map handoff. It does not run a background tracker or upload location. The permission declarations cover modern Android versions; Android users may still choose approximate location.

Future work: a visible foreground navigation mode with a persistent notification, user-controlled sampling interval, pause/stop controls, local route storage and export/delete controls. Background location must not be added unless there is a clear user-facing feature and separate permission justification.

## Satellite data
SKYNET can integrate public orbital catalogues such as CelesTrak TLE/OMM feeds, then propagate positions locally with an SGP4 implementation and render passes above the user's chosen observer location. KeepTrack documents catalogue, orbit and pass-prediction APIs, but API keys, quotas and provider terms must be respected. TLE-derived positions are estimates based on published orbital elements and data age; show source, epoch and freshness.

Important: this is not a direct live connection to satellites. A phone app cannot silently attach to, control, or receive arbitrary payloads from communications satellites. Satellite internet (including Starlink) requires the provider's terminal, service/account, coverage and documented interfaces. SKYNET should show public orbital positions and pass predictions, not claim access to private satellite telemetry or communications.

## Astronomy camera and star identification
Separate astronomy from astrology:
- Astronomy mode: use camera frames plus device time, approximate/precise user-approved location, compass/gyroscope and an astrometric plate-solving engine/catalogues to identify star fields, constellations, planets and bright deep-sky objects. Display field-of-view, orientation, confidence and catalogue source. Camera-based identification needs calibration, exposure control, lens parameters and a plate-solver/catalogue backend; a simple camera label model is not enough.
- Sky-map mode: provide a live AR overlay based on sensor orientation and astronomical ephemerides. Account for magnetic declination, device calibration, horizon, light pollution and atmospheric refraction.
- Horoscope mode: optional entertainment content based on a user-entered zodiac date/sign. Clearly label astrology as a cultural/entertainment practice, not a scientific prediction or astronomy result. Do not infer personality, health or make consequential recommendations from a horoscope.

Useful engineering research: SkyProbe demonstrates Android + astrometry.net image solving; Stellarium Web is a sky-map reference. These are research references, not proof that SKYNET has integrated their code or services.

## 1881 Norway directory integration
1881 offers a Public Search REST API and a separate API service with contractual standard terms. SKYNET must use an authorized API agreement, credentials and the provider's permitted purposes; do not scrape 1881 webpages, reverse engineer private endpoints, or bulk-export directory records. Implement a provider adapter only after credentials and scope are supplied through a secure backend configuration. Do not expose API secrets in the APK or public repository.

Permitted UX: user-initiated lookup for a business/public listing, or a number lookup where the provider's contract and privacy rules allow it. For private-person lookups, avoid building profiles, location histories, relationship graphs or dossiers. Show the provider/source and retrieval time, and provide a clear way to clear local lookup history.

## Public OSINT boundaries
Support public business records, public institutions, public places, public notices, public geospatial layers, official satellite catalogues and user-provided material the user is authorized to inspect. Do not identify private people from camera images, correlate phone numbers with faces or GPS trails, resolve license plates to owners, or enable covert tracking/doxxing. Public availability does not remove privacy obligations.

## Current implementation versus planned
- Implemented in this branch: one-shot foreground GPS screen, permission-gated location, coordinate display, map handoff and links to public satellite/astronomy/1881 services.
- Not yet implemented: local SGP4 satellite propagation, satellite pass engine, AR star identification, astrometric plate solving, zodiac content engine, 1881 authenticated API adapter, broad OSINT source aggregation.
- The links open external public services. They are not embedded direct satellite feeds.

## References
- 1881 Public Search API: https://www.api1881.no/soke-api
- 1881 API standard terms (updated 2025-01-06): https://res.cloudinary.com/dm-1881/image/upload/v1737117286/terms/standardvilkar-for-API.pdf
- Android location permissions and fused location: https://developers.google.com/android/reference/com/google/android/gms/location/FusedLocationProviderClient
- Android location settings: https://developer.android.com/develop/sensors-and-location/location/change-location-settings
- CelesTrak: https://celestrak.org/
- KeepTrack API docs: https://api.keeptrack.space/v4/docs
- NASA TLE API overview: https://api.nasa.gov/
- SkyProbe astrometry reference: https://github.com/cervellopl/skyprobe
- Stellarium Web: https://stellarium-web.org/