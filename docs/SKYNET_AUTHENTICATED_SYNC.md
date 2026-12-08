# SKYNET authenticated synchronization engine

## Implemented in this change

`app/src/main/java/no/skynet/mobile/security/SkynetPeerKeyStore.java` provides Android Keystore-backed pairwise HMAC key import, signing, verification and revocation by key ID. It never exports key material and refuses to overwrite an existing key ID. It is a native storage primitive, not yet connected to an Android pairing flow or the Python resolver.\n\n`skynet_core/sync_transport.py` provides a TLS 1.2+ HTTPS sender and TLS-only receiver. It rejects plaintext HTTP and redirects, verifies normal CA/hostname chains, supports optional mutual TLS, caps request/acknowledgement sizes, avoids logging payloads, and marks an outbox item delivered only after verifying the peer's signed acknowledgement.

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

1. A secure key resolver backed by platform secret storage. The Android Keystore helper is present, but host wiring and equivalent iOS/macOS/Windows/Linux adapters remain to be implemented. Resolve the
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

Create one engine per device using a private database and a platform-backed
peer-key resolver. The receiving device runs the TLS server under a supervised
service manager:

```python
from skynet_core.authenticated_sync import AuthenticatedSyncEngine
from skynet_core.sync_transport import create_tls_server

engine = AuthenticatedSyncEngine(
    database_path=private_app_data_path / "sync.sqlite3",
    key_resolver=secure_secret_store.read_peer_key,
)
server = create_tls_server(
    engine, ("0.0.0.0", 8765), server_certificate, server_private_key,
    local_peer_id="this-device",
    allowed_peers={"approved-peer-id"},
    client_ca_file=trusted_client_ca,  # enables mandatory mutual TLS
)
server.serve_forever()
```

The sender explicitly queues user-consented records, then delivers them over
verified HTTPS. The endpoint directory must map each approved peer ID to its
correct HTTPS endpoint:

```python
from skynet_core.sync_transport import SyncHTTPSClient

message_id = engine.queue_outbound(
    sender="this-device",
    recipient="approved-peer-id",
    payload=validated_consent_envelope,
    key_id="peer-key-v1",
)
client = SyncHTTPSClient(
    ca_file=trusted_ca,
    client_cert=client_certificate,
    client_key=client_private_key,
)
results = client.deliver_pending(
    engine, endpoint_for_peer, local_peer_id="this-device"
)
```

The receiver automatically authenticates and durably stores each message
before returning its signed acknowledgement. The sender verifies that receipt
before the existing outbox digest is marked acknowledged. No server starts
automatically; the host owns certificate issuance/rotation, endpoint discovery,
firewall policy and service supervision.

The sync payload is validated by `validate_sync_envelope` before it is signed
and again when received. The example is an integration contract; `secure_secret_store`,
`private_app_data_path`, Android-to-Python key bridging, iOS/macOS/Windows/Linux
key-store adapters, certificate issuance/rotation, endpoint discovery and the
HIVE/MIND domain handler are supplied by the host.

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
phones or computers, wire and test the Android Keystore helper, implement iOS/macOS/Windows/Linux key stores and peer enrollment,
production certificate provisioning/rotation, endpoint discovery, HIVE/MIND transactional adapter,
key rotation/revocation, cross-platform clients, and a two-physical-device
integration test. Do not enable automatic sync of private memory or smart-home
actuation before explicit per-category consent and policy checks exist.
