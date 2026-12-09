# SKYNET OS research catalogue — December 2026

This catalogue compares existing projects as engineering references. It does not recommend flashing any user's phone or copying source code without license and provenance review.

## Mobile OS references

| Project | Base / design | Useful patterns for SKYNET | Limitations / decision |
|---|---|---|---|
| Android Open Source Project (AOSP) | Android platform, Linux kernel, HAL and framework | Best practical base for Android app compatibility, device policy, verified boot and platform build | Device-specific vendor trees and signing/release infrastructure are substantial work |
| GrapheneOS | AOSP-derived security-focused OS | Hardening, source manifests, reproducible release discipline and security-first defaults | Not a generic turnkey base for every phone; use as design reference and only supported devices |
| LineageOS | AOSP-derived community distribution | Device trees, vendor blobs, recovery, build and porting practices | Device support varies; a successful build is not proof all hardware works |
| postmarketOS | Alpine Linux for phones | Long-lived Linux user space, upstream kernel work, device port model | Mainline kernel support and hardware availability vary by device |
| Mobian | Debian-based mobile Linux | Debian package ecosystem, mobile shell and Linux service model | Requires compatible device/kernel and mobile UX adaptation |
| Droidian | Debian/Mobian with Halium/libhybris | Reuse Android hardware interfaces on selected phones | Depends on Android kernel/vendor stack and supported device ports |
| Ubuntu Touch / UBports | Linux mobile OS | Mobile-first interaction, app confinement and OTA concepts | Hardware compatibility is device-specific |
| Plasma Mobile / Phosh | Mobile shells | Shell/UI separation and adaptive layouts | Shell is not a complete operating system |

## Desktop OS references

| Project | Base / design | Useful patterns for SKYNET | Limitations / decision |
|---|---|---|---|
| Fedora Atomic Desktops / Universal Blue | Image-based Linux | Atomic updates, rollback, reproducible images and layered applications | Requires learning immutable-system workflows and image build/release operations |
| NixOS | Declarative configuration and reproducible package graph | Declarative machine profiles, rollback and configuration as code | Learning curve and package/module maintenance costs |
| Debian | Stable Linux distribution | Broad hardware support, mature packaging and conservative base | Not immutable by default; needs a separate update/rollback design |
| Redox OS | Rust microkernel and user-space services | Long-term capability/security research and clean service boundaries | Experimental relative to mainstream desktop OS; not an initial production base |
| FreeBSD | BSD kernel and userland | Clear base-system/userland separation, jails and robust networking | Desktop/hardware ecosystem differs from Linux and Android |

## AI and service architecture references

- LangGraph — durable stateful agent workflows and explicit execution graphs: https://github.com/langchain-ai/langgraph
- OpenClaw — modular assistant/tool integration patterns: https://github.com/openclaw/openclaw
- Ollama — local model serving and model lifecycle: https://github.com/ollama/ollama
- llama.cpp — efficient local inference across CPU/GPU backends: https://github.com/ggml-org/llama.cpp
- SQLite — embedded local persistence: https://github.com/sqlite/sqlite
- Syncthing — conflict-aware peer-to-peer file synchronization patterns: https://github.com/syncthing/syncthing
- WireGuard — small, modern VPN tunnel design: https://www.wireguard.com/
- TUF — secure software update framework and metadata roles: https://theupdateframework.io/

These are not all direct dependencies. SKYNET should adopt stable protocols and patterns before adopting large frameworks.

## Practical architecture choice

**Mobile:** AOSP-compatible app/platform first. Consider a separate AOSP-derived distribution only after a specific device is supported and an emulator/CI build boots. Study GrapheneOS for hardening and LineageOS for device-port workflow.

**Desktop:** Linux VM-first preview. Compare Fedora Atomic/Universal Blue and NixOS with a small proof-of-concept. Do not create a new kernel in the first milestone. Redox remains a research track.

**Shared AI:** local-first modular orchestrator, HIVE retrieval, user-controlled MIND, explicit tool scopes, deterministic audit, and model adapters. Keep browser, Android and Python storage isolated until the sync contract is implemented and tested.

## Important current-project distinction

The repository currently has an Android app, static GitHub Pages UI and Python/Termux reference core. The current SKYNET OS preview is a cross-platform software layer, not a kernel, installable distribution, desktop image or live unified runtime. The mobile/desktop OS targets above are proposed engineering work only.
