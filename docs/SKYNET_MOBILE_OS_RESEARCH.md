# SKYNET Mobile OS research and implementation strategy

**Research snapshot:** 2026-12-08  
**Current baseline:** SKYNET Android app + SKYNET OS userland/service preview.  
**Important:** this is not yet a bootable independent mobile operating system or a custom kernel.

## Executive recommendation

Do not replace Android on the current phone as the first step. Build SKYNET OS in layers:

1. **Now — SKYNET Shell:** a touch-first Android app/launcher-style experience with HIVE, MIND, SENTINEL, voice, settings, app links and local diagnostics.
2. **Next — SKYNET System Services:** optional Android companion services with explicit permissions, authenticated APIs, platform-protected keys and a modular update strategy.
3. **Later — SKYNET AOSP distribution:** a reproducible AOSP-based system image for a specifically supported device, only after bootloader, kernel, device tree, vendor blobs, radio, camera, verified boot and recovery compatibility are proven.
4. **Research track — Linux phone port:** maintain a separate experimental branch for postmarketOS/Mobian/Ubuntu Touch-style Linux mobile systems. Do not mix their kernel/device work into the Android app.

This keeps the existing app useful while creating a realistic path toward a complete system.

## Mobile operating-system projects to study

| Project | What to learn | Candidate SKYNET use | Risk / decision |
|---|---|---|---|
| [AOSP](https://android.googlesource.com/) | Android framework, HALs, system services, SELinux, build and compatibility model | Best foundation for an eventual Android-based SKYNET OS image | High build/device-maintenance cost; requires supported device source and vendor integration |
| [LineageOS](https://github.com/LineageOS) | Device trees, vendor integration, recovery, updater and long-lived community device support | Study device support and release engineering; use only compatible upstream components | Not a universal drop-in OS; each device has its own port and maintenance status |
| [postmarketOS](https://postmarketos.org/) / [pmbootstrap](https://github.com/postmarketOS/pmbootstrap) / [pmaports](https://gitlab.com/postmarketOS/pmaports) | Mainline Linux, Alpine packaging, device ports, boot flow and mobile UI options | Separate experimental Linux-phone research branch | Hardware support varies sharply; many devices lack full telephony/camera/GPU support |
| [Ubuntu Touch / UBports](https://github.com/ubports) | Image building, installer, Halium/device adaptation and mobile app lifecycle | Learn device-port and OTA distribution patterns | Port availability and hardware support are device-specific |
| [Mobian](https://mobian.org/) | Debian on phones, Phosh, Linux service management and packaging | Explore a Linux-first SKYNET shell and desktop/mobile convergence | Hardware and power management limitations vary by device |
| [Plasma Mobile](https://plasma-mobile.org/) | Convergent UI, mobile shell, widgets and application integration | UI/interaction inspiration for a larger SKYNET touch shell | Desktop Linux assumptions may not fit every phone |
| [GrapheneOS](https://grapheneos.org/) | Hardened Android, verified boot, permission controls and privacy architecture | Security design reference; do not transplant code without compatibility/licence review | Designed for supported Pixel hardware; not a generic base for arbitrary phones |
| [Sailfish OS](https://sailfishos.org/) | Gesture navigation, mobile UX and compatibility-layer concepts | UX research only | Parts are proprietary; distinguish open and closed components |

Repository starting points:
- [LineageOS/android](https://github.com/LineageOS/android)
- [LineageOS device trees](https://github.com/LineageOS)
- [postmarketOS pmbootstrap](https://github.com/postmarketOS/pmbootstrap)
- [postmarketOS pmaports](https://gitlab.com/postmarketOS/pmaports)
- [UBports/ubuntu-touch](https://github.com/ubports/ubuntu-touch)
- [GrapheneOS platform manifest](https://github.com/GrapheneOS/platform_manifest)

## Android architecture pattern to adopt

Android's Mainline model separates selected system components from the normal OS release cycle. Modules can be delivered as APEX or APK packages and communicate through stable interfaces. SKYNET can adopt the engineering principle without pretending an ordinary APK can update protected Android system components.

Proposed SKYNET modular boundaries:

- **SKYNET Core API:** stable versioned interfaces and capability discovery.
- **HIVE Service:** document indexing, provenance and search.
- **MIND Service:** scoped memory and retention.
- **SENTINEL Service:** health, integrity and audit.
- **Voice Service:** explicit user-triggered speech input/output.
- **Mesh Service:** disabled by default; paired peers, encrypted transport and revocation required before activation.
- **Update Manager:** signed manifest, compatibility checks, staged rollout and rollback.
- **UI Shell:** touch-first interface, accessibility, themes and app navigation.

Use stable AIDL/Android APIs where appropriate. Keep services least-privileged and avoid hidden accessibility control, background microphone capture, remote shell or broad file access.

Reference: [AOSP Mainline modular system](https://source.android.com/docs/core/ota/modular-system).

## New SKYNET phone concept

A future SKYNET-branded device could combine:
- AOSP-compatible base with a maintained device tree and reproducible build.
- Hardened boot chain, verified boot, encrypted storage and rollback protection.
- Local AI runtime with downloadable, user-selected model packs.
- Local-first HIVE and scoped MIND memory.
- A private device mesh with mutual authentication, end-to-end encryption, peer revocation and visible transfer logs.
- A consistent desktop/convergence mode using external display, keyboard and pointer.
- A privacy dashboard showing every permission, sensor access, data export and network connection.
- A modular update system with signed packages, staged deployment and recovery.

This is a long-term product architecture, not something that can be delivered safely by flashing an arbitrary ROM.

## Hardware and porting gate

Before attempting a custom ROM or Linux port, verify all of the following for the exact phone model and hardware revision:

- Bootloader unlock is officially or reliably supported.
- Exact kernel source and build configuration are available.
- Device tree, vendor blobs and firmware are available and redistributable.
- Display, touch, GPU, audio, camera, modem, Wi-Fi, Bluetooth, NFC and sensors have working drivers.
- Verified boot, encryption, recovery and OTA strategy are understood.
- A recovery image and tested restore path exist.
- Battery, thermal, suspend/resume and emergency calling are validated.
- All third-party licences and trademark requirements are respected.

If a gate fails, keep SKYNET as an app and userland service layer on stock Android. Never experiment with a boot image on the user's daily-use phone without a tested recovery route and explicit confirmation.

## Implementation phases

### Phase A — App and website (low risk)
- [ ] Make the Android app and website consume the same versioned capability registry.
- [ ] Add a unified SKYNET dashboard: system status, HIVE, memory, agent tasks, security, downloads and updates.
- [ ] Add accessible responsive navigation and offline fallback.
- [ ] Add module status labels: present, partial, foundation and planned.
- [ ] Keep all demo telemetry visibly synthetic.

### Phase B — Android service layer (medium risk)
- [ ] Define versioned local service APIs and explicit permission contracts.
- [ ] Add Android Keystore-backed device identity and user-visible pairing.
- [ ] Add authenticated local IPC first; network transport remains disabled until TLS and replay tests pass.
- [ ] Add safe background-work scheduling, cancellation and battery-aware execution.
- [ ] Add signed update manifests and rollback metadata.

### Phase C — Linux/Termux companion (medium risk)
- [ ] Share schemas and test vectors with Android, not private databases or secrets.
- [ ] Add a user-started service manager with status/stop controls.
- [ ] Add mutually authenticated transport only after physical two-device tests.
- [ ] Add encrypted, consent-bound, conflict-safe HIVE export/import.

### Phase D — Independent OS image (high risk)
- [ ] Select a supported reference device and create a separate build environment.
- [ ] Build AOSP/LineageOS-derived image with SKYNET modules as optional system packages.
- [ ] Verify boot, verified boot, recovery, radio, camera, GPU, sensors, power and OTA.
- [ ] Publish reproducible builds, SBOM, checksums, signing provenance and rollback instructions.
- [ ] Keep experimental Linux ports separate until the device has adequate upstream support.

## Definition of done

A mobile OS is not complete because a dashboard looks like an OS. It is complete only when the image boots on the named device, critical hardware works, verified boot and recovery are tested, OTA updates and rollback work, security review passes, and the full build can be reproduced. Until then, SKYNET OS must be labelled as an application/service-layer preview.
