# SKYNET OS hardware profile — OnePlus Nord 4

**Candidate model:** OnePlus CPH2663  
**Upstream device identifier:** `avalon` (technical identifier only; not the OS name)  
**Status:** candidate target; no SKYNET image built, booted or installed.

## Evidence-based identification

The LineageOS device definition identifies the Nord 4 device family as `avalon` and lists model numbers CPH2661 and CPH2663. It records an ARM64 platform, Qualcomm SM7675-AB / Snapdragon 7+ Gen 3, Adreno 732, a device-specific kernel repository, and firmware requirements. See the [LineageOS device definition](https://github.com/LineageOS/lineage_wiki/blob/main/_data/devices/avalon.yml).

This is a useful upstream starting point, not permission to flash an image or proof that every regional variant has identical firmware. Re-check the official [LineageOS device page](https://wiki.lineageos.org/devices/avalon/) and its current installation instructions at the time of any test.

## Hard safety boundary

The user's phone is a daily-use device. Repository work must not:
- unlock its bootloader;
- erase, repartition or format it;
- flash boot, vendor_boot, dtbo, vbmeta, recovery or system partitions;
- disable verified boot or encryption;
- relock a bootloader after unofficial images;
- install an image intended for another model, region or firmware base.

Bootloader unlocking may wipe all user data. Any later device experiment requires a complete independent backup, exact firmware match, a verified recovery route, disposable test conditions and explicit approval immediately before the operation.

## Required inventory before porting

Record and review, without changing the phone:
- exact model number and region/SKU;
- full OxygenOS build fingerprint and security patch level;
- current bootloader lock state and OEM-unlock availability;
- current partition and A/B slot layout;
- exact upstream device branch and required firmware version;
- kernel source, configuration, modules and build toolchain;
- device tree, vendor blobs and redistribution/licence status;
- recovery and return-to-stock package availability.

Never publish serial numbers, IMEI, device identifiers, private logs or firmware dumps containing secrets.

## Hardware acceptance matrix

| Subsystem | Required test | Current SKYNET status |
|---|---|---|
| Boot / verified boot | Cold boot, reboot, integrity and rollback checks | Not tested |
| Display / touch | Resolution, refresh, rotation, touch and brightness | Not tested |
| Storage / encryption | Encryption, unlock, reboot and data integrity | Not tested |
| Cellular / emergency | SIM, voice, data, SMS and emergency calling | Not tested |
| Wi-Fi / Bluetooth | Association, throughput, pairing and reconnect | Not tested |
| Camera | Front/rear cameras, focus, flash, video and privacy indicator | Not tested |
| GPU / media | Acceleration, decode/encode and sustained load | Not tested |
| Audio | Earpiece, speaker, microphone, headset and calls | Not tested |
| Sensors | Proximity, light, rotation, compass, GNSS and fingerprint | Not tested |
| Power / thermal | Suspend/resume, idle drain, charging and thermal limits | Not tested |
| OTA / recovery | Signed update, interrupted update, rollback and restore | Not tested |

## Development order

1. Build the unmodified supported upstream image on a separate Linux workstation.
2. Verify source revision, artifact checksums and build reproducibility.
3. Boot only in an emulator if the target image supports it, otherwise use a separate test device.
4. Integrate SKYNET system UI and non-privileged services.
5. Repeat hardware, security, recovery and update acceptance tests on a disposable target.
6. Only after all gates pass, prepare a test release with exact model/firmware requirements and restore instructions.

## Current decision

`avalon / CPH2663` is the leading hardware candidate because an upstream device definition exists. It is not yet approved for flashing. Keep the current Android installation intact while SKYNET OS is developed in GitHub and on a dedicated Linux build machine.
