# SKYNET cross-device synchronization rollout

**Status:** implementation plan plus a hardened local contract. No shared production API is deployed and no client is currently synchronized with another.

## 1. Required product behavior

Android, the website and Termux/HIVE must present one consistent user workspace while keeping private device data local by default.

- A conversation explicitly saved for sync appears on the other enrolled clients.
- New messages are delivered through a durable outbox and become visible after acknowledgement.
- Offline edits remain local and are retried after connectivity returns.
- A device can be unpaired or revoked without deleting the user's other devices or local files.
- Users can inspect what is synchronized, which devices can access it, the last successful sync, pending items and conflicts.
- Data deletion creates a server tombstone so a deleted item does not reappear from an old offline device.
- A failed sync never deletes the source record.

## 2. Three distinct trust zones

| Client | Local data store | Credential storage | Sync responsibility |
|---|---|---|---|
| Android app | App-private Room/SQLite store | Android Keystore-backed device credential | UI, local outbox, pull/push, visible consent |
| Website | IndexedDB for local conversations/outbox | Secure same-site session cookie; no provider key in URL/local storage | Browser sync adapter and conflict UI |
| Termux/HIVE | Private SQLite/HIVE store | Owner-only device credential file or OS secret store | Background-capable node only after explicit opt-in |

The central service is the shared synchronization authority for user-approved records. It is not GitHub Pages, the user's public Git repository, or a shared Termux bearer token.

## 3. Protocol boundary

The existing `sync-envelope-v1` contract is a bounded, consent-bound data envelope. The authenticated peer engine and TLS transport are useful foundations for trusted private device links.

They are **not** a production user-account service:
- Pairwise HMAC keys and an allowlisted peer ID do not create a user identity or multi-tenant authorization.
- The current peer transport uses mTLS where configured; ordinary browser JavaScript cannot be assumed to present a managed client certificate.
- The HIVE server's single bearer token is for a private node and must not become the public account system.
- The current inbox records validated messages but does not automatically apply them to HIVE/MIND.

Therefore the central API must authenticate a user and a registered device independently, derive the user identity from the verified session, and authorize every operation against that user's device and data scopes. Do not accept a caller-supplied `user_id` as proof of ownership.

## 4. Central API contract to implement

All endpoints require HTTPS. All request and response bodies are bounded, versioned JSON. Error responses use stable machine-readable codes and never expose stack traces, credentials or stored content.

| Endpoint | Purpose | Required behavior |
|---|---|---|
| `GET /v1/health` | Liveness | No private data; process liveness only |
| `GET /v1/ready` | Readiness | Verify database and required dependencies |
| `POST /v1/devices/enroll` | Enroll device | Short-lived one-time pairing challenge, explicit confirmation, per-device credential |
| `GET /v1/devices` | List devices | Current user's devices only |
| `DELETE /v1/devices/{device_id}` | Revoke device | Immediately reject future requests and invalidate refresh credentials |
| `POST /v1/sync/push` | Upload approved changes | Idempotent message ID, server-derived user, scope authorization, transaction |
| `GET /v1/sync/pull?cursor=...` | Fetch changes | Stable opaque cursor, pagination, tombstones, per-device checkpoint |
| `POST /v1/sync/ack` | Acknowledge applied changes | Verify device ownership and checkpoint monotonicity |
| `GET /v1/conversations` | List synced conversations | Per-user access control and pagination |
| `POST /v1/conversations` | Create conversation | Idempotent client-generated ID |
| `GET /v1/conversations/{id}/messages` | Read messages | Verify conversation ownership on every request |
| `POST /v1/conversations/{id}/messages` | Append message | Idempotency key, bounded body, ordered server revision |
| `DELETE /v1/conversations/{id}` | Delete conversation | Tombstone, export/deletion policy and audit event |

The exact request/response schemas and authentication profile must be frozen before client implementation. Do not expose a generic arbitrary-record write endpoint.

## 5. Identity and session requirements

- Use a maintained identity provider or reviewed passkey/OIDC implementation; do not invent password cryptography.
- Browser sessions use Secure, HttpOnly, SameSite cookies and CSRF protection for state-changing requests.
- Android stores refresh/device credentials using Android Keystore-backed encryption.
- Termux stores its credential in a restrictive owner-only file or supported OS secret store; never in shell history or repository files.
- Access tokens are short-lived, scoped, audience-bound and revocable. Refresh tokens rotate and reuse detection revokes the affected token family.
- Device enrollment is a separate user-confirmed action. Pairing one device does not automatically approve HIVE, MIND, health, location or smart-home scopes.
- Provider API keys remain server-side and are never reused as account credentials.

## 6. Data and conflict policy

Initial sync scope:
1. User-approved conversation metadata and messages.
2. Explicitly selected plain-text HIVE notes, only after the user grants the `hive.records` scope.
3. Explicitly selected MIND records, only after the user grants the `mind.records` scope.
4. Minimal status snapshots only after separate consent.

Never synchronize by default:
- Original PDFs, full HIVE databases, audio/video, raw logs or arbitrary filesystem trees.
- API keys, passwords, tokens, private keys, phone/account identifiers or precise location.
- Health data, wearable data, camera images or smart-home commands.
- A whole device backup.

Conflict rules:
- Server assigns a monotonically increasing revision per logical record.
- Client operation IDs make retries idempotent.
- A stale update cannot overwrite a newer server revision silently.
- Equal-revision/different-content records are quarantined for explicit user resolution.
- Deletion uses tombstones and retention rules so offline clients cannot resurrect removed content.
- Each applied batch is transactional and has a recoverable checkpoint.

## 7. Client implementation sequence

### Phase A — contract and safety foundation
- Publish `schemas/sync-envelope-v1.schema.json`.
- Keep Python validation strict and add regression tests for credential and location field-name variants.
- Keep the existing peer transport disabled until mutual enrollment and revocation are tested.
- Publish one capability/status statement that says sync is not live.

### Phase B — central service and staging
- Build a separately deployable API service and database migration set.
- Add per-user/device identity, authorization, idempotency, cursors, tombstones, rate limits, quotas, audit events and request-size limits.
- Add backups, restore drills, metrics, redacted logs, SBOM, security review and rollback.
- Deploy to a private staging environment before any production URL is configured.

### Phase C — Termux/HIVE adapter
- Implement the API client and durable outbox against staging.
- Keep existing HIVE/PDF database private. Export only individually selected records.
- Verify restart recovery, offline retry, credential revocation and database restore.

### Phase D — website adapter
- Replace browser-only conversation persistence with IndexedDB local cache and a versioned sync adapter.
- Use a real authenticated session; never store account refresh tokens in localStorage.
- Add device/scope management, sync status, retry, conflict review and export/delete controls.
- Keep browser-only mode available if the API is unavailable.

### Phase E — Android adapter
- Add a versioned repository layer and durable local outbox/inbox.
- Use Android Keystore for credentials and WorkManager only after explicit background-sync opt-in.
- Add sync settings, device list, scope consent, pause/revoke and conflict review.
- Preserve existing local data through schema migration and rollback tests.

### Phase F — cross-client verification
- Test one account with one browser, one Android device and one Termux node in staging.
- Test offline changes on each client, retry after restart, duplicate delivery, stale revisions, equal-revision conflicts, tombstones, revoked device, expired session, API outage, low storage and restore from backup.
- Test that a scope denied on one device is never transmitted.
- Install and upgrade on the target OnePlus CPH2663 Android 16 device.
- Only after all checks pass, publish the service URL and enable production sync.

## 8. Current verified boundary

Already present in the repository:
- Strict Python envelope validation and record fingerprinting.
- Durable local SQLite outbox/inbox journal with bounded retry counters.
- Authenticated peer message/replay checks and signed acknowledgements.
- HTTPS transport with TLS validation and bounded payloads.
- Android Keystore peer-key storage primitive.
- Local Android, browser and Termux/HIVE stores.

Still missing:
- Production multi-user identity and central API.
- Device enrollment UI and end-to-end credential lifecycle.
- Shared server-side conversation store and deletion/tombstone workflow.
- Browser, Android and Termux production adapters.
- Deployed staging/production service and physical three-client integration tests.

**Release rule:** do not display “Synkronisert” or claim a shared workspace until a real server acknowledgement and a cross-client read-back have both been verified. Local queueing must be labelled “Venter på synkronisering”.


## Machine-readable shared API contract

The draft OpenAPI 3.1 contract is published at `schemas/skynet-api-v1.openapi.json`. It defines liveness/readiness, device enrollment and revocation, consent-bound sync push/pull, private conversation endpoints, and user export/deletion requests. It deliberately contains no deployment URL. Browser sessions use secure cookies plus CSRF protection; enrolled devices use short-lived device-scoped bearer tokens. The shared sync envelope is referenced from `schemas/sync-envelope-v1.schema.json`.

This is a design contract, not a running service. Before implementation, select and configure the OIDC identity provider and hosting/database environment, then implement server-side ownership checks, migrations, rate limits, audit-safe monitoring, backup/restore and end-to-end tests against this contract.
