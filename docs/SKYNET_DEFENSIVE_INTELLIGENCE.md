# SKYNET Defensive Intelligence – architecture note

## Research inspiration

This design borrows concepts, not code, from public projects:

- [MISP](https://github.com/MISP/MISP): structured indicators, provenance, confidence/context, TLP markings, correlation and warning-list thinking. MISP 2.5 releases in 2026 highlight security hardening, AI-assisted analysis, workflow improvements and TAXII interoperability.
- [TheHive / StrangeBee](https://github.com/TheHive-Project/TheHive): case-oriented incident response, traceable tasks and controlled automation. The old public TheHive repository is archived; current TheHive 6 is commercially distributed. SKYNET therefore implements only small, local-first concepts and does not copy its code.
- [Metasploit Framework](https://github.com/rapid7/metasploit-framework): modularity and disciplined validation in an authorized lab. SKYNET does not embed exploit modules, payload delivery, credential attacks or arbitrary target scanning.
- [OSINT Framework](https://github.com/lockfale/OSINT-Framework): a categorized directory of public research resources. SKYNET should store source descriptions, access dates and collection boundaries, not scrape people or compile sensitive personal dossiers.

## Implemented in this increment

The local defensive indicator notebook is a standard-library Python module backed by SQLite:

- Supported indicator types: IPv4, IPv6, domain and SHA-256.
- Each record retains source, confidence, TLP marking, observation time, optional expiry and analyst note.
- Duplicate records from the same source are updated; independent sources remain separately attributable.
- Input validation and bounded search; database stored in the local SKYNET data directory with restrictive file permissions where supported.
- CLI: `python -m skynet_core.ti_cli stats`, `search example.com`, and `add --type domain --value example.com --source analyst-note`.

This is a notebook of analyst leads, not a verdict that a host is malicious. It performs no DNS lookup, network request, port scan, blocklist enforcement, endpoint isolation or automatic response. Analysts must verify context and false positives.

## Next integration stages

1. Add HIVE source links and evidence excerpts without duplicating private source documents.
2. Add case records with severity, owner, timeline, notes and immutable audit events.
3. Add safe feed import only from explicitly configured trusted sources, with size limits, signatures where available, licensing review and manual approval.
4. Add STIX/TAXII interoperability after schema and access-control tests.
5. Add a read-only SOC dashboard with clear provenance and confidence.
6. Add security regression tests and dependency review to CI.

## Handling rules

- Use only systems and data the operator is authorized to inspect.
- Public availability does not imply permission to collect, retain or republish personal data.
- Keep private indicators, incident notes, tokens and local databases out of public Git.
- No automatic blocking, exploitation, credential testing, persistence or remote control.
- Treat indicators as untrusted input; never execute content from feeds.
