# SKYNET Defensive Operations

SKYNET borrows architectural patterns from established security and investigation projects. It does not claim affiliation with police, military, intelligence agencies, or commercial vendors.

## Design inspirations

| Project | Reusable engineering idea | SKYNET implementation boundary |
|---|---|---|
| MISP | Structured indicators, provenance, confidence, TLP, correlation and controlled exchange | Local IOC notebook first; no automatic external feed ingestion or publication |
| TheHive | Case lifecycle, analyst notes, ownership and traceable timelines | Local case register and append-only audit events |
| Cortex / Cortex-Analyzers | Pluggable observable analysis | Future allow-listed, offline analyzers; no arbitrary command execution |
| Metasploit | Modular test plans and reproducible validation | Only authorized lab checks and defensive verification; no exploit delivery |
| MITRE ATT&CK | Shared vocabulary for tactics and techniques, STIX 2.1 data | Curated technique references and defensive coverage mapping |
| Autopsy / Sleuth Kit | Ingest modules, hashes, evidence metadata and reporting | User-selected files only; hash-first inventory, explicit consent and evidence provenance |
| OSINT Framework / Recon-ng | Categorized source discovery and repeatable research notes | Public-source catalogue with source URLs and collection scope; no person profiling or credential/leak harvesting |
| Nmap / Wireshark / Scapy | Network visibility and protocol diagnostics | Opt-in inspection of networks the operator owns or is authorized to assess |
| Whisper / Home Assistant Voice | Local speech pipeline with explicit activation | User-triggered speech only; no always-on microphone |
| Ollama / local model runtimes | Pluggable local inference | Optional adapter; model download, hardware cost and data flow must be explicit |

## Implemented in this release

- skynet_core/threat_intel.py: validated IP/domain/SHA-256 indicators with source, confidence, TLP and expiry metadata.
- skynet_core/case_manager.py: local cases, severity, lifecycle, notes and indicator links.
- Case events use a SHA-256 hash chain. This is tamper-evident when verified, not a substitute for a signed external evidence seal or write-once storage.
- Both stores are local SQLite databases with restrictive file permissions where supported.
- CLI commands are available through python -m skynet_core.ti_cli and python -m skynet_core.case_cli.

## Case CLI

~~~sh
python -m skynet_core.case_cli create --title "Training incident" --severity medium
python -m skynet_core.case_cli list
python -m skynet_core.case_cli show SKY-CASEID
python -m skynet_core.case_cli note SKY-CASEID "Reviewed approved training evidence."
python -m skynet_core.case_cli status SKY-CASEID investigating
python -m skynet_core.case_cli severity SKY-CASEID high
python -m skynet_core.case_cli link-indicator SKY-CASEID --type domain --value example.org --source-note "Training indicator"
python -m skynet_core.case_cli verify-audit
~~~

The create command returns a generated case ID; use that exact ID in later commands.

## Evidence handling

1. Work only on files and devices you own or have explicit authority to examine.
2. Preserve originals; analyze a copy and record acquisition context.
3. Calculate cryptographic hashes before and after processing.
4. Record who supplied the item, when it was received, the tool/version and each transformation.
5. Treat extracted metadata and automated matches as leads, not verified facts.
6. Do not upload private evidence, personal records, secrets or databases to the public repository.

The current case module stores analyst notes and references; it does not image disks, recover deleted files, extract mobile application data, or certify legal admissibility.

## Safety and privacy boundaries

- No covert surveillance, microphone activation, keylogging, credential theft, persistence, malware, jamming, unauthorized exploitation, or remote device control.
- No automated blocking, deletion, isolation or other destructive response.
- No collection of personal dossiers from social media, breached data or leaked credentials.
- Any future network diagnostics must be opt-in, bounded, visibly scoped to authorized assets and separately tested.
- Any future analyzer must declare inputs, outputs, network access, permissions, timeout and data-retention behavior.

## Planned integration gates

1. Connect case references to HIVE source IDs and IOC IDs without copying private source content into Git.
2. Add a read-only ATT&CK technique catalogue with version and source citation.
3. Add file-hash inventory and evidence manifests for user-selected files.
4. Add safe, allow-listed offline analyzers with deterministic tests.
5. Add Android case UI using private app storage; keep Android, browser and Termux databases separate until authenticated sync is implemented.
6. Publish only capability status that is verified by tests and device builds.

## Upstream references

- MISP: https://github.com/MISP/MISP
- TheHive (archived public repository): https://github.com/TheHive-Project/TheHive
- Cortex: https://github.com/TheHive-Project/Cortex
- Cortex analyzers: https://github.com/TheHive-Project/Cortex-Analyzers
- Metasploit: https://github.com/rapid7/metasploit-framework
- MITRE ATT&CK STIX 2.1: https://github.com/mitre-attack/attack-stix-data
- Autopsy: https://github.com/sleuthkit/autopsy
- OSINT Framework: https://github.com/lockfale/OSINT-Framework
- Recon-ng: https://github.com/lanmaster53/recon-ng
- Whisper: https://github.com/openai/whisper
- Home Assistant: https://github.com/home-assistant/core
