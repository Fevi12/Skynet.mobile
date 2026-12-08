# SKYNET OS — independent mobile distribution

**Product decision:** Build **SKYNET OS** as its own AOSP-derived mobile distribution, not as a new kernel written from scratch and not merely as an Android launcher.
**Engineering baseline:** Android Open Source Project (AOSP), with LineageOS device integration as the initial reference.
**Product name:** SKYNET OS only. Never use a device codename as the OS, product or release name.
**Hardware reference:** the currently evaluated OnePlus Nord 4 (model CPH2663). The upstream device codename may appear only in device-specific build paths and compatibility notes; it is not a product identity.
**Status:** architecture and hardware research documented; no production image has been built, boot-tested or flashed.

## Product definition

SKYNET OS is a separately branded and maintained operating-system distribution. It owns its system UI, default applications, product configuration, service integration, update policy, security defaults, release process and documentation. It reuses upstream AOSP/Linux components under their respective licences and keeps hardware-specific code in a separate device layer.

"Independent" means an independently versioned and reproducibly built distribution. It does not mean that SKYNET owns every upstream line of code or that it replaces the Linux kernel with a newly written kernel.

## Why AOSP-derived

AOSP offers the strongest route to a usable phone OS while retaining Android's application framework, hardware abstraction layers, security model and vendor integration. A Linux-phone port remains a separate research path; mixing two incompatible device stacks would make the first release harder to validate.

LineageOS is the initial device-support and build reference, not a claim that SKYNET is LineageOS or an official LineageOS product. SKYNET must keep attribution, notices and licence obligations for every upstream component.

## System layers

| Layer | SKYNET responsibility | Release requirement |
|---|---|---|
| Boot chain | Verified boot, signed images, rollback strategy | Device-specific boot and recovery tests |
| Linux kernel | Use compatible upstream device kernel and configuration | Exact source, config, modules and licence notices |
| Vendor / HAL | Reuse compatible device firmware and hardware interfaces | Camera, modem, GPU, audio, Wi-Fi, Bluetooth and sensors verified |
| Android framework | AOSP-compatible framework and system services | CTS/VTS and device integration checks where applicable |
| SKYNET system UX | Launcher, setup, settings entry points, status and accessibility | No hidden permissions or deceptive status indicators |
| SKYNET services | HIVE, MIND, HIVE search, SENTINEL, voice and orchestrator adapters | Least privilege, explicit consent, bounded local APIs |
| Security | SELinux enforcing, verified boot, encryption, permission dashboard | Threat model, security tests and recovery plan |
| Updates | Signed OTA metadata, staged update, rollback | Reproducible release and tested A/B or supported update path |
| Applications | Android app compatibility and curated defaults | Install, update, uninstall and permission tests |

## Product principles

1. **Local-first:** core notes, settings and supported AI features work offline.
2. **Privacy visible:** show sensor access, app permissions, network use and data export.
3. **User authority:** no silent microphone, location, camera, remote shell or device pairing.
4. **Least privilege:** system services use narrow permissions and authenticated interfaces.
5. **Recoverability:** every experimental update has a documented return-to-stock or known-good recovery path.
6. **Upstream first:** security fixes and device support should track maintainable upstream projects.
7. **Honest status:** planned, prototype, built, boot-tested and release-ready are separate states.

## Hardware evaluation

The OnePlus Nord 4 CPH2663 is a candidate development device, not the name or identity of SKYNET OS. Device support, firmware availability, bootloader policy and exact regional variant must be re-verified against current official instructions before any build or installation attempt.

This is a development target only. Before any installation, confirm the exact retail model, region, firmware build, bootloader state and the current official device instructions. Bootloader unlocking can erase user data. Do not unlock, wipe, flash or relock the user's daily-use phone as part of repository development.

See the device-specific acceptance checklist. Its codename, where present, is strictly an upstream technical identifier.

## Research integration

See [SKYNET Research Catalogue](SKYNET_RESEARCH_CATALOGUE.md) for the GitHub survey of intelligence/OSINT systems, safe military-domain software patterns, psychology/wellbeing apps and mobile operating systems. The catalogue is research only; no third-party code is copied or automatically trusted.

## Repository layout to grow into

```text
os/
  README.md                  # build entry point and safety contract
  manifests/                 # pinned upstream manifests and revisions
  product/                   # SKYNET product makefiles and overlays
  device/                    # device-specific integration notes and patches
  overlays/                  # SKYNET defaults and resource overlays
  security/                  # SELinux, permissions, hardening and threat model
  ota/                       # signed metadata, release and rollback tooling
  tests/                     # reproducibility and acceptance checks
  releases/                  # checksums, SBOM, provenance and release notes
```

The directories above are a target structure, not files that already contain a complete Android build system. Device trees, vendor blobs, proprietary firmware and signing keys must not be copied into the repository without verifying redistribution rights. Private signing material must never enter Git.

## Build and release gates

### Gate 0 — source and legal inventory
- Pin upstream AOSP/LineageOS revisions and toolchain versions.
- Record licences, notices, source obligations and proprietary binary boundaries.
- Confirm that the exact target device is supported by the selected upstream branch.
- Create a clean, isolated Linux build host with sufficient storage and RAM; do not use the phone's Termux storage as the Android OS build machine.

### Gate 1 — reproducible upstream build
- Build the unmodified upstream target image first.
- Record build commands, environment, source revisions and artifact hashes.
- Confirm the build can be repeated from a clean checkout.

### Gate 2 — SKYNET product integration
- Add SKYNET product identity, default UX and optional system packages.
- Keep SKYNET application services modular and removable where possible.
- Add no privileged permission merely for convenience.
- Run unit, integration, compatibility and security checks.

### Gate 3 — emulator and disposable-device validation
- Boot the product in a suitable emulator or disposable supported device.
- Test setup, reboot, encryption, app installation, network, audio, sensors, camera, calls, emergency behavior, thermal and battery.
- Test update interruption, recovery and rollback.

### Gate 4 — release candidate
- Produce a reproducible build, SBOM, checksums, source attribution, signing provenance and full install/restore instructions.
- Complete independent review and explicit owner approval.
- Publish a clearly labelled test build before any stable release.

## Non-goals for the first release

- Writing a new Linux kernel.
- Replacing Android's hardware abstraction stack.
- Enabling root access, remote shell or unrestricted agent execution.
- Automatically flashing the user's phone.
- Claiming that a dashboard, APK or emulator image is a complete mobile OS.
- Shipping AI models or proprietary firmware without licence, storage and security review.

## Definition of done

SKYNET OS 1.0 is not done until a named device boots the signed image, verified boot and encryption are validated, critical hardware and emergency calling work, OTA and rollback are tested, security review passes, source/licence obligations are met, and another developer can reproduce the build from documented pinned inputs.
