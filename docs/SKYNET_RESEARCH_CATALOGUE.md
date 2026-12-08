# SKYNET research catalogue — intelligence, defence, psychology and mobile OS

**Research date:** 2026-12-08  
**Product identity:** SKYNET / SKYNET OS. The word `avalon` is only an upstream hardware codename and must never appear as the product or distribution name.  
**Purpose:** evaluate public open-source projects for architecture lessons and optional integrations. This document is research, not an endorsement, security audit, licence clearance or claim that a project has been integrated.

## Selection rules

1. Inspect project purpose, current activity, licence, dependencies, data flows and security model before adopting code.
2. Prefer standards, documented APIs and small interoperable adapters over copying whole applications.
3. Keep private evidence, health-related notes, credentials, signing keys and local databases out of GitHub and public website builds.
4. Every imported finding must retain source URL, retrieval date, confidence, and review status.
5. Human approval is required before publishing findings, contacting third parties, sharing sensitive data or changing system security.
6. Do not build weapon targeting, autonomous engagement, battlefield attack planning, covert surveillance or systems that identify or track people without consent. Military-domain research is limited to defensive cyber resilience, safety, logistics, emergency response, training, and high-level decision support.

## 1. Intelligence and OSINT systems

| Project | Verified public description / useful pattern | SKYNET research decision |
|---|---|---|
| [OpenCTI](https://github.com/OpenCTI-Platform/opencti) | Open cyber-threat intelligence platform; STIX-oriented knowledge graph and connectors. | Study its graph model, connector boundaries, provenance and export formats for SENTINEL. Do not ingest untrusted feeds as facts. |
| [MISP](https://github.com/MISP/MISP) | Threat-intelligence sharing platform with structured events, correlation, taxonomies, APIs and sharing controls. | Study event schema, confidence, warning lists, RBAC and controlled sharing. Any integration must be opt-in and private by default. |
| [OpenOSINT](https://github.com/OpenOSINT/OpenOSINT) | Natural-language interface to public-source tools, MCP server, graph and passive-by-default investigation workflows. | Study tool registry and passive-source workflow. Require explicit scope, rate limits and source logging. |
| [Abster Intelligence](https://github.com/frangelbarrera/Abster-Intelligence) | Local-first OSINT workspace with relationship graph, timeline, case export and user-supplied model keys. | Study local data ownership, case portability and graph/timeline UI. Verify browser storage and key handling independently. |
| [Kipi](https://github.com/assafkip/kipi) | Self-hosted document-to-entity graph investigation with evidence grades and human review. | Study document extraction, evidence grades and analyst review queues. No autonomous publication of claims. |
| [TRACE](https://github.com/dlxarl/Trace) | Local-first graph workbench using Markdown case files, evidence links and read-only AI/MCP access. | Study portable case storage, provenance and read-only agent permissions. |
| [Flowsint](https://github.com/reconurge/flowsint) | Graph-based OSINT exploration with local storage and enrichers. | Study extensible enrichment interfaces; check maintainer activity and dependencies before adoption. |

**SKYNET implementation direction:** create one typed evidence model shared by HIVE, SENTINEL and God’s Eye: source, capture time, hash, excerpt, entity, relation, confidence, verification state, analyst note and retention class. A candidate relationship remains a hypothesis until reviewed. Distinguish public-source research from cyber telemetry and from user-provided private records.

## 2. Military-domain and defence software — safe research scope

The public GitHub search surfaced mature cyber-threat intelligence and exposure-management projects rather than a verified, general-purpose open military command system suitable for direct adoption. The relevant safe engineering lessons are:

- **Cyber defence:** OpenCTI and MISP provide structured threat knowledge, event correlation, controlled exchange and auditability. Study for defensive security operations only.
- **Defensive validation:** [OpenAEV](https://github.com/OpenAEV-Platform/openaev) is part of the OpenCTI ecosystem for exposure validation. Study only in isolated, authorized test environments.
- **Incident response:** case management, evidence preservation, timeline reconstruction, asset inventory and after-action review are appropriate reusable patterns.
- **Emergency and logistics support:** resilient status boards, resource inventory, route accessibility for civilian response, communications fallback, task ownership and uncertainty-aware planning are acceptable product areas.
- **Training and simulation:** use synthetic scenarios and aggregate outcomes; do not add real-world weapon employment, target selection or tactical attack optimization.

No military source code is being copied into SKYNET. The catalogue intentionally excludes weapon-control, targeting, autonomous engagement and covert person-surveillance functionality. A military label does not itself establish quality, safety, legality or suitability.

## 3. Psychology, wellbeing and behavioural-science software

| Project | Publicly described capabilities | SKYNET research decision |
|---|---|---|
| [CBT Assistant](https://github.com/KazKozDev/cbt-assistant) | Local-first CBT journal, thought records, mood/sleep logs, self-assessment questionnaires and guided exercises using a local model. | Study structured journaling and offline architecture. Treat scores as self-reflection only, never diagnosis or clinical triage. |
| [Tempo](https://github.com/agateblue/tempo) | Device-local diary, mood tracker and task board; browser/PWA and offline operation. | Study low-friction mood timelines and local-first storage. |
| [MoodHaven Journal](https://github.com/kenlacroix/moodhaven-journal) | Encrypted journaling, mood tracking, offline use and optional encrypted sync. | Study encryption-at-rest, recovery and user-controlled sync; independently review implementation and threat model. |
| [OpenGnothia](https://github.com/Lepuz-coder/opengnothia) | Privacy-focused desktop journaling and AI-assisted self-reflection. | Research interface patterns only; verify clinical claims, retention and model data flows before any adoption. |

**SKYNET wellbeing module proposal:** optional private journal, user-controlled mood and sleep notes, reflection prompts, simple trends, export/delete controls and local-only storage. It must be clearly labelled as a wellbeing/self-reflection feature, not a therapist, diagnostic tool or crisis service. No inferred mental-health profile, emotion surveillance, employee scoring or hidden behavioural manipulation. No wellbeing entries or questionnaire answers may be uploaded to the public repository or website analytics.

## 4. Complete mobile operating systems

| Project / ecosystem | What it contributes | SKYNET decision |
|---|---|---|
| [AOSP](https://android.googlesource.com/) | Android framework, HAL, SELinux, verified boot, compatibility and build system. | Primary foundation for a practical independent SKYNET OS distribution. |
| [LineageOS](https://github.com/LineageOS) | Device integration, device trees, recovery and community maintenance. | Reference for device bring-up and maintainable release engineering; SKYNET remains separately branded. |
| [postmarketOS](https://github.com/postmarketOS) | Alpine-based Linux phone distribution, device ports and mainline Linux work. | Separate Linux research track; hardware support must be checked per exact model. |
| [Mobian](https://mobian.org/) | Debian-based mobile Linux ecosystem, commonly paired with Phosh. | Study package management, Linux services and mobile shell integration. |
| [Ubuntu Touch](https://github.com/ubports/ubuntu-touch) | Linux-based mobile platform, device ports and installer/update experience. | Study installer, OTA and app lifecycle. |
| [Plasma Mobile](https://plasma-mobile.org/) | KDE mobile shell and convergent UX. | Study UI patterns and accessibility, not as the Android base. |
| [GrapheneOS](https://grapheneos.org/) | Hardened Android security and privacy architecture for supported devices. | Security design reference; do not assume its images or device support are portable. |
| [carlOS](https://github.com/trycarlos/carlos) | Experimental Linux phone/desktop distribution with web-first app shell and package/image workflow. | Study its separation of shell, phone build, packages and device support; experimental status means no production dependency. |

**Product decision:** SKYNET OS is an independently versioned AOSP-derived mobile distribution. Linux phone projects remain a separate research lane. Do not mix incompatible device stacks into one first release.

## 5. Integration roadmap

### Research-to-code gates

1. **Inventory:** record repository URL, upstream commit/release, licence, dependencies, maintainer activity, security advisories and data-flow map.
2. **Design:** write a SKYNET adapter specification and threat model before code is imported.
3. **Prototype:** implement a small isolated adapter using synthetic fixtures; never copy an entire upstream codebase by default.
4. **Verify:** add unit, integration, privacy, permission and failure-mode tests.
5. **Review:** human review of licence, security and user-visible behaviour.
6. **Release:** pin dependency versions, publish notices/SBOM, checksums and rollback instructions.

### Priority order

- **P0 — shared evidence schema:** source provenance, confidence, verification, retention and export used by HIVE/SENTINEL/God’s Eye.
- **P1 — intelligence adapters:** read-only MISP/STIX import and OpenCTI-compatible export prototype, behind explicit user configuration.
- **P1 — wellbeing privacy foundation:** local encrypted journal data model and explicit export/delete controls; no clinical inference.
- **P2 — mobile OS build system:** pinned upstream manifest, product configuration, reproducible build container/host, emulator boot and automated hardware acceptance checklist.
- **P3 — safe operations dashboard:** incident status, asset health, communications state, resource inventory and civilian emergency-response exercises using synthetic data.

## 6. Legal, privacy and clinical boundaries

- Open source does not mean public domain. Review the exact licence and notices for each version and transitive dependency.
- Do not put third-party source code, proprietary firmware, model weights, private documents or API credentials into SKYNET without explicit rights and security review.
- Public GitHub and GitHub Pages are not private storage. Do not publish case files, private community records, HIVE databases, device identifiers or wellbeing data.
- AI-generated summaries are leads, not verified facts. Preserve source passages and let a human accept or reject conclusions.
- Wellbeing tools are not medical devices or professional care. Provide a clear limitation notice and local emergency guidance appropriate to the user's country if a crisis feature is ever added.
- No feature may silently monitor a person's location, communications, microphone, camera or psychological state.

## Sources and research notes

Repository descriptions were reviewed from public GitHub pages on 2026-12-08. Useful source entry points:
- https://github.com/OpenCTI-Platform/opencti
- https://github.com/MISP/MISP
- https://github.com/OpenOSINT/OpenOSINT
- https://github.com/frangelbarrera/Abster-Intelligence
- https://github.com/assafkip/kipi
- https://github.com/dlxarl/Trace
- https://github.com/OpenAEV-Platform/openaev
- https://github.com/KazKozDev/cbt-assistant
- https://github.com/agateblue/tempo
- https://github.com/kenlacroix/moodhaven-journal
- https://github.com/Lepuz-coder/opengnothia
- https://github.com/LineageOS
- https://github.com/postmarketOS
- https://github.com/ubports/ubuntu-touch
- https://github.com/trycarlos/carlos

**Status:** research catalogue committed to the SKYNET development branch only. No external repository was forked, no third-party code was copied, no wellbeing data was collected, and no military operational capability was added.
