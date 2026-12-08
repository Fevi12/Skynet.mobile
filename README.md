# SKYNET Mobile

SKYNET 3.8 is the current Android release baseline, with a SKYNET OS 3.9 preview layered into the repository: a native Android assistant shell, local adaptive-learning consoles, a Linux/Termux CLI, a private-mesh protocol foundation, the SKYNET web dashboard and a local Python knowledge core. The module registry is the source of truth for implementation status; not every roadmap component is complete.

## Strategic operating framework

[SKYNET Strategic Operating Doctrine](docs/SKYNET_STRATEGIC_OPERATING_DOCTRINE.md) defines the project's decision priorities, Bernays/Friedman strategy lenses, measurable outcome criteria, delivery loop and approval boundaries. It prioritises reliable user value, economic sustainability, transparent communication and reversible, evidence-based changes.

## Economic strategy

[SKYNET Economic Strategy and Revenue Plan](docs/SKYNET_ECONOMIC_STRATEGY.md) sets out a staged path from private project support to paid services, optional product tiers and disclosed partnerships, with spending gates, Norwegian compliance checks and measurable demand tests. No payment provider or paid service is activated by this plan.

## Funding and transparency

- [Public funding and donation preview](docs/donate.html) — voluntary project support by bank transfer is available on private request; account details are never published publicly. Automated checkout and charitable donation collection are not currently active.
- [Funding and ethical growth policy](docs/SKYNET_FUNDING_AND_ETHICAL_GROWTH.md) — transparent allocation, reporting, PR principles and measurable operating goals.

## Website

**SKYNET Research Lab:** [open the AI and mobile OS research portal](https://fevi12.github.io/Skynet.mobile/skynet-lab.html). It links the patent landscape, research papers, open mobile OS comparisons and the implementation strategy. Research material is not a claim that those capabilities are already shipped.
The GitHub Pages site in `docs/` includes a multi-chat interface, browser speech input/output, local conversation history, APK downloads, and optional Google Gemini API integration. A Gemini API key is created by the user and stored only in browser local storage. Google free-tier limits and availability may change. Without a key, the website runs in a limited local mode; it is not a full language model.

**God's Eye View:** open [the map and timeline](https://fevi12.github.io/Skynet.mobile/godseye.html). The current implementation provides a MapLibre map, GeoJSON demo events and route, a time filter, and a validated local event-store foundation. The visible map records are synthetic demonstration data. This page does not receive live phone location, sensor feeds, or remote device telemetry. See [the architecture and integration plan](docs/SKYNET_GODSEYE_ARCHITECTURE.md).

The God's Eye self-model panel displays the published module registry snapshot. This is release information, not live phone telemetry. The browser HIVE panel currently imports text/Markdown locally; it does not automatically access Android storage or the Termux HIVE database.

## Android
The current Android baseline is version 3.8 (versionCode 11; application ID `no.skynet.mobile`). Cleartext network traffic is disabled; a future Termux companion must use authenticated TLS and explicit device pairing.
The Android app includes native search, app discovery, manual speech input, text-to-speech, local AI modules, device/network status, optional local audit logs, and Android HIVE for user-selected bounded TXT/Markdown import and source-line search. Android HIVE uses a private app database separate from Termux HIVE. No always-on microphone or hidden device control.

## Local core
The Python core includes:
- **HIVE:** local SQLite knowledge storage with line-level source provenance and searchable excerpts.
- **HIVE CLI:** inspect local source counts and search indexed documents using `python -m skynet_core.hive_cli`.
- **Media ingestion:** metadata-only PDF/audio inventory by default; optional bounded PDF text extraction into HIVE. Audio content is not transcribed by this module.
- **God's Eye event foundation:** validated GeoJSON event records, UTC timestamps, source provenance, confidence bounds, and local SQLite filtering. This is a data foundation, not a live feed.
- **Functional self-model:** explicit module status, active inputs/outputs, limitations and evidence classification.

Useful commands:
```sh
python -m skynet_core.hive_cli stats
python -m skynet_core.hive_cli search "your search terms"
```

See `docs/SKYNET_EVIDENCE_LEDGER.md` for the shared local evidence ledger and integration gates.

See `docs/SKYNET_RESEARCH_CATALOGUE.md` for the GitHub review of intelligence/OSINT, safe defence and emergency-response software, psychology/wellbeing apps, and mobile operating systems. The catalogue is research only; external code is not copied or trusted without licence and security review.

See `docs/SKYNET_AI_FUTURE_ROADMAP.md` for curated GitHub AI architecture research, `docs/SKYNET_OS_ARCHITECTURE.md` for the private operating-layer design, `docs/SKYNET_OS_CLI.md` for Linux/Termux commands, and `docs/SKYNET_COMPLETION_BLUEPRINT.md` for verified completion gates and remaining work, `docs/SKYNET_HIVE_SEARCH.md` for local search commands, `docs/SKYNET_ANDROID_HIVE.md` for Android import boundaries, `docs/SKYNET_UNIFIED_3_3_MEDIA.md` for media ingestion boundaries, `docs/SKYNET_SELF_MODEL.md` for the functional self-model, and `docs/SKYNET_GODSEYE_ARCHITECTURE.md` for the God's Eye roadmap.

## SKYNET OS — independent distribution

The strategic direction is now an independently versioned AOSP-derived mobile OS distribution, with its own SKYNET product configuration, system UX, security defaults, services, update policy and release process. It reuses upstream Linux/AOSP foundations rather than claiming a new kernel or copying proprietary components.

- [SKYNET OS distribution plan](docs/SKYNET_OS_DISTRIBUTION.md)
- [OnePlus Nord 4 / CPH2663 (avalon) device profile and safety gates](docs/SKYNET_OS_DEVICE_ONEPLUS_NORD4.md)
- [Mobile OS research and upstream comparison](docs/SKYNET_MOBILE_OS_RESEARCH.md)

The OnePlus Nord 4 CPH2663 is the leading device candidate because an upstream LineageOS device definition lists the model under `avalon`. This is a development target only: no SKYNET image has been built or flashed. The daily-use phone remains untouched until a separate test and recovery plan is approved.

## SKYNET OS preview

Open the [SKYNET OS console](https://fevi12.github.io/Skynet.mobile/skynet-os.html) for the local adaptive-policy demo and the documented private-mesh trust boundary. The new Python core provides a SQLite-backed adaptive scorer that learns from explicit user ratings, evaluates proposed parameter changes on held-out feedback, requires reviewer approval, versions each change and supports rollback. The Android app has a separate local adaptive console. Browser, Android and Python states are not synchronized.

The private-mesh foundation validates HMAC-authenticated message envelopes, approved-peer scopes, timestamps and replay protection. It does not yet provide encrypted transport, WireGuard provisioning, Android Keystore-backed peer keys, mutual-TLS listeners or live device sync. Network transport remains disabled. See [SKYNET OS architecture](docs/SKYNET_OS_ARCHITECTURE.md) and [private mesh policy](docs/SKYNET_PRIVATE_MESH_POLICY.json).
A local Linux/Termux CLI is available with `python -m skynet_core.os_cli status`, adaptive-policy review/rollback commands and a default-deny mesh policy inspector; it does not start a network daemon. See [SKYNET OS CLI](docs/SKYNET_OS_CLI.md).

## Core and roadmap
The repository includes automated checks for the Python module registry and other core components. Registry status is explicit: `present`, `partial`, `foundation` and `planned` are distinct. Planned and foundation modules are not complete capabilities. The self-model reports software state; it does not claim subjective consciousness, feelings or independent will.

## Build
GitHub Actions builds the SKYNET Android debug APK, verifies its package identity and APK signature, uploads a workflow artifact, and publishes the APK as a GitHub Release. The APK is a debug build for testing, not a production-signed release. Download the [latest APK release](https://github.com/Fevi12/Skynet.mobile/releases/latest/download/SKYNET-debug.apk).


## Public mission, creator and expanded roadmap

SKYNET is developed under the project creator attribution **Omed Mushir Nadheer**. Read the bilingual [public mission and expanded system roadmap](docs/SKYNET_PUBLIC_MISSION_AND_SYSTEM_ROADMAP.md) for Norwegian Bokmål and English descriptions, transparent funding intentions, GitHub research references, knowledge architecture, emergency/guard workflows, GPS/Bluetooth permissions, satellite-data limitations, creative software ideas and SKYNET OS delivery gates.

Any future project income is intended first for operating costs, security, maintenance and reinvestment; remaining net funds are intended for documented donations to organisations supporting people experiencing poverty in Norway. This is a stated project intention, not a claim that funds have been received or donated. Private bank details and payment credentials are deliberately excluded from public files.

## Privacy
The static website does not send chat history to a SKYNET backend. If Gemini is configured, the current conversation context is sent directly from the browser to Google's API. Local media indexing is opt-in and bounded; source PDFs and recordings are not uploaded to GitHub or GitHub Pages. HIVE may contain private excerpts and must remain on the user's device.
