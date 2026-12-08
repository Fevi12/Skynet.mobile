# SKYNET Synchronization Contract v1

**Status: local validation foundation only. No network transport is enabled.**

## Goal
Provide one consistent data contract for Android, Termux/Linux and the web console without merging their databases or weakening local privacy. The same versioned envelope can be implemented by each client. GitHub is the source of code, tests, schemas and release artifacts; it is not a data-sync server and must never receive private HIVE/MIND records.

## What is implemented
- `skynet_core.sync_contract` validates a strict version-1 JSON envelope.
- Explicit consent is required for every envelope.
- Each record has a stable UUID, type, monotonically increasing revision, timestamp and bounded JSON payload.
- Only `hive.note`, `mind.memory` and `status.snapshot` are currently allowed, each behind a named scope.
- Envelopes are limited to 100 records and 1 MB; individual records are limited to 64 KB.
- Sensitive field names (credentials, private keys, account numbers, phone numbers, precise location and absolute paths) are rejected recursively.
- SHA-256 fingerprints support duplicate detection.\n- `skynet_core.sync_journal` adds a durable local outbox/inbox journal, idempotent enqueue/receive, digest-checked acknowledgements and bounded retry counters. Inbox records are stored but never applied to HIVE/MIND.
- A higher revision can supersede a lower revision. Equal-revision records with different content are classified as conflicts and must be quarantined for user review; timestamps never silently decide a winner.

## Required end-to-end architecture
1. **Local-first stores:** Android, Termux and browser retain separate databases. A shared logical record ID and revision are used only for records explicitly selected for sync.
2. **Pairing:** mutual device authentication using reviewed platform TLS and per-install keys. Discovery and local fingerprint acknowledgement alone are not authentication.
3. **Scope consent:** pairing does not grant blanket access. The user selects data classes and can revoke each peer/scope.
4. **Outbox/inbox:** durable local outbox, idempotent inbox, bounded retries, acknowledgements and resumable checkpoints. Never delete the source record on send.
5. **Conflict quarantine:** same ID + same fingerprint is a duplicate; higher revision is eligible for import; equal revision + different fingerprint is a conflict. No last-write-wins based on device clocks.
6. **Integrity and recovery:** hash each envelope, audit import/export, retain rollback checkpoints, and keep user-controlled backups.
7. **Transport:** private overlay (for example, user-managed WireGuard) plus mutually authenticated TLS. No public listener, remote shell, arbitrary filesystem access or silent background transfer.
8. **Observability:** show each peer's authenticated identity, approved scopes, last successful sync, pending count, conflict count and error state. Stale discovery must never appear as online.

## GitHub automation
GitHub Actions should validate schemas, run unit and integration tests, scan for secrets/private artifacts, build Android and publish only software artifacts. CI must not upload local databases, HIVE/MIND contents, evidence files, phone backups, tokens or device telemetry. A successful CI run proves repository checks only; it does not prove two physical devices have synchronized.

## Not enabled yet
The validator and journal perform no network I/O and do not authenticate senders. Android/Termux mutual TLS, platform key provisioning, QR pairing, durable outbox/inbox, cross-platform integration, live website connection and real-device failure tests remain release gates. Keep `SkynetMeshAgent.start()` disabled until those gates pass.

## Safe rollout order
1. Freeze and test the schema.
2. Add durable outbox/inbox and migration/rollback tests locally.
3. Complete reviewed mutual authentication and key revocation.
4. Add one narrow status-only sync scope and test two real devices.
5. Add user-selected HIVE notes, then MIND records, one scope at a time.
6. Add conflict review, recovery drills and God’s Eye freshness indicators.
7. Enable background scheduling only after explicit user opt-in, with Android WorkManager and visible controls.

This is a staged implementation contract, not a claim that SKYNET devices are currently connected.
