# SKYNET

SKYNET Android 3.10 (versionCode 13) is the current app baseline, with a SKYNET OS 3.10 preview layered into the repository: a native Android assistant shell, local adaptive-learning consoles, a Linux/Termux CLI, a private-mesh protocol foundation, the SKYNET web dashboard and a local Python knowledge core. The module registry is the source of truth for implementation status; not every roadmap component is complete.

## Website
The GitHub Pages site in `docs/` includes a multi-chat interface, browser speech input/output, local conversation history, APK downloads, and optional Google Gemini API integration. A Gemini API key is created by the user and stored only in browser local storage. Google free-tier limits and availability may change. Without a key, the website runs in a limited local mode; it is not a full language model.

**Project transparency:** see the [public project status](https://fevi12.github.io/Skynet.mobile/status.html) for implemented capabilities, partial foundations, limitations and priorities. The [14 December repository audit](docs/SKYNET_REPOSITORY_AUDIT_2026-12-14.md) records verified checks, security boundaries and release blockers. The [28-day execution plan](docs/SKYNET_28_DAY_EXECUTION_PLAN.md) defines verifiable work gates; it is a plan, not a claim that future work is already complete.

**God's Eye View:** open [the map and timeline](https://fevi12.github.io/Skynet.mobile/godseye.html). The current implementation provides a MapLibre map, GeoJSON demo events and route, a time filter, and a validated local event-store foundation. The visible map records are synthetic demonstration data. This page does not receive live phone location, sensor feeds, or remote device telemetry. See [the architecture and integration plan](docs/SKYNET_GODSEYE_ARCHITECTURE.md).

The God's Eye self-model panel displays the published module registry snapshot. This is release information, not live phone telemetry. The browser HIVE panel currently imports text/Markdown locally; it does not automatically access Android storage or the Termux HIVE database.

## Android
The current Android baseline is version 3.10 (versionCode 13; application ID `no.skynet.mobile`). Cleartext traffic is disabled except the explicit loopback `localhost` connection used by the optional local Termux HIVE service; LAN access requires TLS, an explicit origin allowlist and the private bearer token.
The Android app includes native search, app discovery, manual speech input, text-to-speech, local AI modules, device/network status, optional local audit logs, and Android HIVE for user-selected bounded TXT/Markdown and PDF import with source-line/page provenance. Android HIVE uses a private app database separate from Termux HIVE. No always-on microphone or hidden device control.

## Local core
The Python core includes:
- **HIVE:** local SQLite knowledge storage with line-level source provenance and searchable excerpts.
- **HIVE CLI:** inspect local source counts and search indexed documents using `python -m skynet_core.hive_cli`.
- **Media ingestion:** metadata-only PDF/audio inventory by default; optional bounded PDF text extraction into HIVE. Audio content is not transcribed by this module.
- **God's Eye event foundation:** validated GeoJSON event records, UTC timestamps, source provenance, confidence bounds, and local SQLite filtering. This is a data foundation, not a live feed.
- **Functional self-model:** explicit module status, active inputs/outputs, limitations and evidence classification.
- **Defensive threat intelligence:** local SQLite notebook for validated IP/domain/SHA-256 indicators, source provenance, confidence and TLP markings. Use `python -m skynet_core.ti_cli stats` or `python -m skynet_core.ti_cli search example.com`. It does not scan, fetch feeds or take automatic response actions. See [defensive intelligence design](docs/SKYNET_DEFENSIVE_INTELLIGENCE.md).

Useful commands:
```sh
python -m skynet_core.hive_cli stats
python -m skynet_core.hive_cli search "your search terms"
```

See `docs/SKYNET_AI_FUTURE_ROADMAP.md` for curated GitHub AI architecture research, `docs/SKYNET_OS_ARCHITECTURE.md` for the private operating-layer design, `docs/SKYNET_OS_CLI.md` for Linux/Termux commands, and `docs/SKYNET_COMPLETION_BLUEPRINT.md` for verified completion gates and remaining work, `docs/SKYNET_HIVE_SEARCH.md` for local search commands, `docs/SKYNET_ANDROID_HIVE.md` for Android import boundaries, `docs/SKYNET_UNIFIED_3_3_MEDIA.md` for media ingestion boundaries, `docs/SKYNET_SELF_MODEL.md` for the functional self-model, and `docs/SKYNET_GODSEYE_ARCHITECTURE.md` for the God's Eye roadmap.

## SKYNET 4.0 — Mobile + Desktop

The next architecture track defines SKYNET OS as a mobile + desktop platform family with a shared, local-first Core. It is a proposal, not a claim that an OS image or live cross-device runtime already exists.

- [SKYNET OS 4.0 architecture and milestone gates](docs/SKYNET_OS_V4_BLUEPRINT.md)
- [Open-source mobile and desktop OS research catalogue](docs/SKYNET_OS_RESEARCH_CATALOG_2026-12.md)
- [Automatic CI/CD, release and device-sync plan](docs/SKYNET_AUTOMATION_AND_SYNC_PLAN.md)
- [Closed-network, offline and trust architecture](docs/SKYNET_CLOSED_NETWORK_AND_TRUST_ARCHITECTURE.md)
- [SKYNET personality specification](identity/PERSONALITY.md)
- [Vision, voice, terminal and OS integration](docs/SKYNET_VISION_VOICE_TERMINAL_OS.md)
- [Public presence and distribution strategy](docs/SKYNET_PUBLIC_PRESENCE.md)

## SKYNET OS preview

Open the [SKYNET OS console](https://fevi12.github.io/Skynet.mobile/skynet-os.html) for the local adaptive-policy demo and the documented private-mesh trust boundary. The Python core provides a SQLite-backed adaptive scorer that learns from explicit user ratings, evaluates proposed parameter changes on held-out feedback, requires reviewer approval, versions each change and supports rollback. The Android app has a separate local adaptive console. Browser, Android and Python states are not synchronized.

The private-mesh foundation validates HMAC-authenticated message envelopes, approved-peer scopes, timestamps and replay protection. The unified sync contract validates bounded, explicitly consented HIVE/MIND/status records, stable fingerprints and conflict outcomes; a durable local journal adds idempotent outbox/inbox records and bounded retry counters. These foundations do not authenticate peers, apply remote records or transfer data. Neither feature provides encrypted transport, WireGuard provisioning, Android Keystore-backed peer keys, mutual-TLS listeners or live device sync. Network transport remains disabled. See [sync architecture](docs/SKYNET_SYNC_ARCHITECTURE.md), [SKYNET OS architecture](docs/SKYNET_OS_ARCHITECTURE.md) and [private mesh policy](docs/SKYNET_PRIVATE_MESH_POLICY.json).
A local Linux/Termux CLI is available with `python -m skynet_core.os_cli status`, adaptive-policy review/rollback commands and a default-deny mesh policy inspector; it does not start a network daemon. See [SKYNET OS CLI](docs/SKYNET_OS_CLI.md).

## Core and roadmap
The Python module registry is validated by automated tests in GitHub Actions. Registry status is explicit: `present`, `partial`, `foundation` and `planned` are distinct. Planned and foundation modules are not complete capabilities. The self-model reports software state; it does not claim subjective consciousness, feelings or independent will.

## Build
GitHub Actions builds the SKYNET Android debug APK, verifies its package identity and APK signature, uploads a workflow artifact, and publishes successful builds as clearly labeled **testing-only prereleases**. These APKs are debug builds, not production-signed releases, and are never marked as the latest stable release. Open the [GitHub Releases page](https://github.com/Fevi12/Skynet.mobile/releases) and choose the newest testing prerelease when you want to test the app. Production signing and physical-device install/upgrade validation remain release gates.

## Privacy
The static website does not send chat history to a SKYNET backend. If Gemini is configured, the current conversation context is sent directly from the browser to Google's API. Local media indexing is opt-in and bounded; source PDFs and recordings are not uploaded to GitHub or GitHub Pages. HIVE may contain private excerpts and must remain on the user's device; never commit its database. Do not paste secrets into public chats or commit them to Git.

## Smart Home and universal environment

The smart-home contract foundation validates normalized device catalogs and action intents with a default-deny policy. It does not connect to Home Assistant, Matter, MQTT or physical devices yet. Actuator intents remain approval-required; safety-critical domains are denied. See [SKYNET Smart Home architecture](docs/SKYNET_SMART_HOME_ARCHITECTURE.md) and the [Smart Home dashboard](https://fevi12.github.io/Skynet.mobile/smart-home.html).

## Defensive Operations
The [Defensive Operations page](https://fevi12.github.io/Skynet.mobile/defense.html) documents the MISP, TheHive/Cortex, MITRE ATT&CK and Autopsy-inspired architecture. The Python core includes local SQLite incident cases, analyst notes, indicator references and a verifiable SHA-256 hash-chained audit history. The evidence intake module hashes user-selected regular files in bounded streaming reads and stores a local metadata manifest; it does not modify originals, upload contents, image disks or recover deleted files. Use `python -m skynet_core.evidence_cli add FILE --case-id SKY-ID --label LABEL --acquired-by ANALYST`, `list` or `verify ID FILE`. Android includes a separate SAF-based SHA-256 intake screen. Use `python -m skynet_core.case_cli --help` for commands. The Android app has a separate private local case register; it is not synchronized with Termux or the website. See [technical design](docs/SKYNET_DEFENSIVE_OPERATIONS.md).

## Full project audit

See the [latest maintenance and release audit](docs/SKYNET_MAINTENANCE_AUDIT_2026-12-09.md) for current mainline checks, PR states, build configuration, release gates and verified fixes. The [historical full audit](docs/SKYNET_FULL_AUDIT_2026-12-08.md) preserves the earlier project timeline and architecture review.

## Repository health and audit
The [2026-12-08 repository audit](docs/SKYNET_REPOSITORY_AUDIT_2026-12-08.md) records the inspected branch inventory, open pull request, CI evidence, capability boundaries and remaining release gates. It is a point-in-time audit, not a claim that all historical code or physical devices have been exhaustively tested.

## Public project page
The [public project presentation](https://fevi12.github.io/Skynet.mobile/press.html) introduces SKYNET to visitors, testers and potential collaborators. A concise [public announcement and outreach brief](docs/PUBLIC_ANNOUNCEMENT.md) is available for sharing. Project capabilities and limitations are documented separately in the status page.

## Authenticated peer synchronization

The Python core now includes a durable authenticated peer-sync foundation in
`skynet_core/authenticated_sync.py`: canonical HMAC-SHA-256 envelopes,
per-peer injected key lookup, approved-sender and recipient checks, expiry and
nonce replay protection, Android Keystore-backed pairwise key storage, plus the existing SQLite `SyncJournal` inbox/outbox, retry and digest queue, peer-signed acknowledgements, and an opt-in TLS 1.2+ HTTPS transport with optional mutual TLS. See
[`docs/SKYNET_AUTHENTICATED_SYNC.md`](docs/SKYNET_AUTHENTICATED_SYNC.md).

**Status boundary:** this is not yet live device-to-device synchronization.
HMAC authenticates messages but does not encrypt them. Secure platform key
stores, explicit peer enrollment, deployment certificates and
the transactional HIVE/MIND adapter remain required before enabling sync
between phones or computers. No secrets or private memory records are stored
in the repository.

Wearable integration

The [SKYNET Wearable Bridge design](docs/SKYNET_WEARABLE_INTEGRATION.md) documents vendor-app integrations for Xiaomi Smart Band 10 (Mi Fitness) and Hama Fit Watch 5010 / Smartwatch 7010 (Hama FIT Move), using Android Health Connect where supported and explicitly authorized. The Android app now contains a read-only Health Connect screen for consented seven-day steps, heart-rate, sleep and exercise summaries. Xiaomi and Hama watches still pair through their vendor apps; Health Connect only exposes data those apps actually share. The rebased PR head passed the latest GitHub Actions checks: Android debug APK build, lint, package/signature verification, Android PR verification, core tests, documentation validation and CodeQL. The APK has not been installed or tested on the physical phone. The adapter does not prove per-watch attribution and does not sync health records across devices. Health records are excluded from cross-device sync by default.


## Aviation & Responsible AI

See [SKYNET Aviation Lab](docs/aviation-lab.html) and [technical research guide](docs/SKYNET_AVIATION_RESPONSIBLE_AI.md). Research documentation only; no live aircraft, autopilot or emotion-scanning integration.
