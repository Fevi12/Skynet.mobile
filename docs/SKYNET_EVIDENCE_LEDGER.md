# SKYNET shared evidence ledger

**Status:** implemented Python foundation with automated tests; not yet wired into Android or the web dashboard.

## Purpose

HIVE, SENTINEL and God’s Eye currently have domain-specific records. The shared evidence ledger provides a common, local-first record model so an observation can be referenced consistently without treating a correlation or AI-generated interpretation as a fact.

## Record model

Every evidence record stores stable evidence and source IDs; source URI, title and excerpt; evidence class; timezone-aware observation timestamp; optional confidence; sensitivity label; bounded JSON metadata; SHA-256 digest of the exact UTF-8 excerpt; review state and review note.

Evidence classes are source text, measurement, observation, assessment, hypothesis or unknown. Sensitivity labels are public, private or restricted. Review states are unreviewed, reviewed, rejected or superseded.

## API

```python
from skynet_core.evidence import EvidenceLedger, EvidenceRecord

with EvidenceLedger('private/skynet-evidence.sqlite3') as ledger:
    ledger.add(EvidenceRecord(
        evidence_id='ev-001', source_id='source-001',
        source_uri='https://example.org/source',
        title='Public source excerpt',
        excerpt='A short excerpt retained for verification.',
        evidence_class='source_text', sensitivity='private',
    ))
    results = ledger.search('verification')
    ledger.review('ev-001', 'reviewed', 'Compared with the cited source.')
    integrity = ledger.verify()
```

The ledger is local SQLite and performs no network requests. It does not scrape, infer identities, rank people, decide truth, or automatically publish conclusions. Restricted records are excluded from normal reads and searches unless explicitly requested.

## Relation semantics

Relations have their own ID, source ID, evidence class and optional confidence. The default relation class is hypothesis; proximity, shared wording or an AI suggestion is not proof of a relationship. Self-relations are rejected.

## Security and privacy

- Keep the SQLite database outside the public repository and GitHub Pages.
- Never put credentials, private case material, personal wellbeing entries or device identifiers in metadata.
- Do not expose restricted records to dashboards or exports by default.
- Require a separate authenticated adapter and explicit user consent before future cross-device transfer.
- SHA-256 detects changes relative to the stored digest; it is not a digital signature and does not prove source authenticity.
- Review status is a workflow marker, not a guarantee that a claim is true.

## Next integration gates

1. Add explicit adapters from HIVE source records and God’s Eye events without duplicating or deleting existing data.
2. Add SENTINEL adapters for defensive system-health findings only.
3. Add authenticated, read-only query endpoints with sensitivity filtering and bounded result sizes.
4. Add Android and web clients that display source provenance and review status.
5. Test migration, access control, export consent, deletion/retention and backup/restore before synchronization.

No automatic import, network listener or cross-device synchronization is enabled by this module.