# SKYNET HIVE & SENTINEL Foundation

## Purpose

This release adds the first executable HIVE knowledge-index foundation. It is
deliberately small, local-first and auditable. It is not a trained model and
does not claim subjective consciousness or autonomous intelligence.

## HIVE knowledge flow

1. A user or trusted application supplies a document's text.
2. HIVE stores the text and its metadata in a local SQLite database.
3. Search ranks matching source lines and returns the source ID, title,
   document type, observation date, line number and excerpt.
4. The caller presents source text separately from any generated assessment.
5. Re-ingesting the same source ID updates that source rather than creating
   duplicates.

Example:

```python
from skynet_core.hive import HiveKnowledgeBase

with HiveKnowledgeBase("hive_knowledge.db") as hive:
    hive.add_document(
        source_id="manual-001",
        title="Operations Manual",
        content="Record observations before drawing conclusions.",
        source_type="pdf",
        observed_at="2026-12-01",
        metadata={"page": 12},
    )
    for hit in hive.search("observations conclusions"):
        print(hit["source_id"], hit["line"], hit["excerpt"])
```

The initial implementation accepts extracted text. PDF parsing, embeddings,
semantic search, forum connectors and cross-device synchronization are later
integration tasks; none is represented as already implemented.

## Evidence discipline

Every HIVE search hit is labelled `SOURCE_TEXT`. This means only that the
excerpt exists in the indexed source. It does not mean the excerpt is true.
Analysis layers should distinguish:

- **Source text:** directly retrieved wording with a traceable citation.
- **Observation:** a recorded measurement or event with time and origin.
- **Assessment:** an interpretation based on identified evidence.
- **Hypothesis:** a possible explanation that still needs testing.
- **Unknown:** information absent, contradictory or not independently checked.

For complex assessments, compare plausible alternatives and state what
evidence would support or weaken each one. Never silently convert an
assumption into a fact.

## SENTINEL boundaries

SENTINEL is a user-controlled client for local diagnostics and authorized
device status. Sensor access must be explicit, visible and revocable.

- Camera and microphone are off by default and require a clear user action.
- Do not implement covert recording, background surveillance or silent upload.
- Do not infer a person's internal emotional state from face or voice.
  If a user explicitly enables a camera feature, limit outputs to observable,
  non-sensitive scene descriptions and make uncertainty clear.
- Network discovery must remain scoped to authorized devices and platform
  permissions.
- Inactive mode means sensor processing is stopped, not hidden monitoring.

## Current implementation status

| Capability | Status |
|---|---|
| Local SQLite source catalogue | Implemented |
| Keyword search with line provenance | Implemented |
| Source metadata and re-ingestion | Implemented |
| PDF text extraction | Not yet implemented |
| Semantic/vector search | Planned |
| Forum/thread ingestion | Planned |
| Live model dialogue | Separate integration; not provided by this module |
| Cross-device sync | Planned; requires authenticated pairing and encryption |
| Camera emotion analysis | Not part of the implementation |

## Privacy and operations

The default database path is local to the process working directory. Choose a
private app-data directory in Android integrations. Do not commit database
files, private documents, API keys or personal device telemetry to Git.
