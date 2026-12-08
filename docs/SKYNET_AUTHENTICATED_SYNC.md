# SKYNET authenticated synchronization engine

## Implemented in this change

`skynet_core/sync_transport.py` now provides a TLS 1.2+ HTTPS sender and TLS-only receiver. It rejects plaintext HTTP and redirects, verifies normal CA/hostname chains, supports optional mutual TLS, caps request/acknowledgement sizes, avoids logging payloads, and marks an outbox item delivered only after verifying the peer's signed acknowledgement.

`skynet_core/authenticated_sync.py` adds an authenticated peer layer over the
existing `skynet_core.sync_journal.SyncJournal` (not a parallel replacement):

- HMAC-SHA-256 message authentication over canonical JSON.
- Per-peer, per-key-id key lookup through an injected key resolver.
- Explicit sender allowlist and recipient binding.
- Protocol version, timestamp, bounded TTL, nonce and message-id validation.
- Direct validation through the existing `skynet_core.sync_contract` schema,
  including explicit consent, approved record types/scopes, bounded fields and
  rejection of credentials or other prohibited private fields.
- Reuses the existing `SyncJournal` tables for consent-bound inbox/outbox,
  bounded retry counters, stable digests and acknowledgement state.
- Adds a separate authentication/replay ledger and signed-envelope mapping,
  without colliding with or replacing existing journal tables.
- Pending inbox rows survive process restarts; failed domain handlers can be
  retried through the existing durable journal plus an apply-state ledger.
- The receiver can create a peer-signed acknowledgement; the sender verifies
  its signature, peer identities, message/sync IDs and timestamp before
  `mark_sent` acknowledges the existing journal digest.

The authentication module has no default keys or secret-generation side effect. The transport module opens no sockets until the host explicitly creates a TLS server or invokes the HTTPS client. Received messages are never executed as commands.

## Integration boundary

The engine is a protocol and persistence layer, not yet the complete live
multi-device deployment. The host must provide:

1. A secure key resolver backed by platform secret storage. Resolve the
   pairwise key by the remote peer ID and key version: the sender signs with
   its recipient's peer key, while the receiver verifies against the sender's
   peer key. Use a distinct random key for each peer pair and version. Never
   commit keys, export them in backups, or store them in ordinary preferences.
2. Provisioned TLS server certificates and trusted CA roots. The HTTPS transport enforces TLS 1.2+ and normal certificate/hostname validation; configure mutual TLS with a client CA where possible. HMAC authenticates the message but does **not** encrypt its payload.
3. A peer enrollment flow that verifies both devices out-of-band and supports
   key rotation and revocation.
4. A domain handler that checks device ownership and current per-record consent,
   then applies the already schema-validated records transactionally to HIVE/MIND.
5. An idempotency record in the domain database keyed by `message_id`. The
   handler must be safe to retry after a process crash.
6. The host's peer-to-endpoint directory and supervised server lifecycle. `SyncHTTPSClient.deliver_pending` sends queued messages, validates signed receipts and only then acknowledges the journal. A plain HTTP 200 response is not proof that the intended peer accepted the message.

## Minimal host wiring

```python
from skynet_core.authenticated_sync import AuthenticatedSyncEngine
from skynet_core.sync_transport import SyncHTTPSClient, create_tls_server

# Implement this using Android Keystore, iOS Keychain, macOS Keychain,
# Windows DPAPI/Credential Manager, or a protected Linux secret service.
def resolve_peer_key(peer_id: str, key_id: str) -> bytes:
    return secure_secret_store.read(peer_id, key_id)

engine = AuthenticatedSyncEngine(
    database_path=private_app_data_path / "sync.sqlite3",
    key_resolver=resolve_peer_key,
)

# On receive: authenticate and durably enqueue first.
result = engine.receive(
    received_envelope,
    local_peer_id="this-device",
    allowed_peers={"approved-peer-id"},
)

# A host can expose the receiver with TLS (and mutual TLS when configured):
# server = create_tls_server(engine, ("0.0.0.0", 8765), cert, key,
#                            "this-device", {"approved-peer-id"}, client_ca_file=ca)
# server.serve_forever()  # run under a supervised service manager

# Send queued messages through verified HTTPS and signed receipts:
# client = SyncHTTPSClient(ca_file=ca, client_cert=cert, client_key=key)
# client.deliver_pending(engine, endpoint_for_peer, local_peer_id="this-device")

# Return a signed receipt only after receive() has durably stored the envelope.
ack = engine.create_acknowledgement(
    received_envelope,
    local_peer_id="this-device",
    allowed_peers={"approved-peer-id"},
)
# Send `ack` through the TLS transport. The sender passes the returned ack to
# mark_sent(message_id, ack, local_peer_id=...).

# Apply only after domain-level validation and idempotent commit:
engine.apply_pending(apply_validated_hive_mind_record)
```

The sync payload is validated by `validate_sync_envelope` before it is signed
and again when received. The example is an integration contract; `secure_secret_store`,
`private_app_data_path`, certificate issuance/rotation, endpoint discovery and
the HIVE/MIND handler are intentionally supplied by the platform host.

## Security and delivery semantics

- HMAC-SHA-256 provides integrity and peer authentication only when keys are
  provisioned securely. It does not provide confidentiality or forward secrecy.
- Signed acknowledgements are bound to the message ID, sync ID, peer identities,
  key ID and message lifetime. The sender verifies the receipt before the
  existing journal is marked acknowledged. The receipt means durable inbox
  acceptance, not that HIVE/MIND application has completed.
- The existing `SyncJournal` owns durable local queues, retry counters,
  digests and acknowledgement state; the auth layer adds message-level replay
  metadata. This is not a distributed consensus protocol.
- The inbox rejects a repeated sender nonce and treats an identical
  `message_id` as a harmless duplicate.
- A handler failure leaves the record pending. Because a process can stop after
  a handler commits but before the inbox acknowledgement is stored, domain
  writes must be idempotent using `message_id`.
- No automatic last-write-wins merge is performed. HIVE/MIND conflict policy
  must be domain-specific and auditable.
- Received payloads are data, never executable instructions. The domain layer
  must reject unknown fields and privileged actions.

## Verification

`tests/test_authenticated_sync.py` covers authentic delivery, signature
tampering, peer/recipient rejection, expiry, duplicate messages, nonce replay,
retry after handler failure, signed acknowledgement verification and tampering,
short-key rejection, and interoperability with the pre-existing `SyncJournal`.

## Release gates still open

This change does not claim live device-to-device sync. Before enabling it on
phones or computers, add and test the real platform key stores, peer enrollment,
production certificate provisioning/rotation, endpoint discovery, HIVE/MIND transactional adapter,
key rotation/revocation, cross-platform clients, and a two-physical-device
integration test. Do not enable automatic sync of private memory or smart-home
actuation before explicit per-category consent and policy checks exist.
