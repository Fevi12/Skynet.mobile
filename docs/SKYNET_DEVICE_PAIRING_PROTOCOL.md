# SKYNET Device Identity and Pairing Protocol

**Status:** design contract; authenticated pairing and network transport are not implemented. Network publication and data exchange must remain disabled until every enablement gate below passes.

## 1. Security objective

Establish explicit, mutually authenticated trust between a SKYNET Android installation and an independently installed companion (such as Termux). Discovery is never authentication. A visible node, IP address, service name, QR code, or saved history entry does not prove identity, reachability, or authorization.

## 2. Identity record (public data only)

A protocol-v1 identity record may contain:
- `schema_version`: integer, exactly 1.
- `device_id`: random per-install UUID; not derived from hardware identifiers.
- `display_name`: user-editable, non-sensitive label.
- `platform`: `android` or `termux`.
- `protocol_version`: supported protocol identifier.
- `public_key_fingerprint`: SHA-256 fingerprint of the public identity key, encoded as lowercase hexadecimal.
- `created_at`: RFC 3339 UTC timestamp.
- `capabilities`: bounded list of declared protocol features; declarations are not proof that a feature is available.

Private keys, access tokens, local paths, database contents, phone numbers, IMEI, Android ID, Wi-Fi credentials, and personal document metadata must never appear in this record.

## 3. Pairing ceremony

1. Both devices enter pairing only after a direct user action and show a clear pending state.
2. The initiator presents a short-lived QR payload containing protocol version, ephemeral session identifier, endpoint hint, and public-key fingerprint. It contains no bearer credential or private data.
3. The other device scans or enters the pairing information and independently displays the peer label and fingerprint.
4. Both users compare a short authentication string derived from the authenticated handshake transcript and confirm it on their own device. A one-sided confirmation is insufficient.
5. Each side signs a fresh challenge with its device identity key; both verify the peer key and transcript.
6. Pairing is committed only after both confirmations and successful mutual authentication. Any cancel, timeout, mismatch, or app interruption discards the pending session.

A QR code or numeric string alone is not authentication. The final cryptographic profile and Android/Termux library compatibility must be reviewed before implementation; do not invent cryptography or write a custom TLS stack.

## 4. Transport and session rules

- Use a maintained platform TLS implementation; prefer TLS 1.3 and allow TLS 1.2 only where platform compatibility requires it. Reject cleartext.
- Authenticate both peers against the explicitly paired public-key identity; ordinary certificate validity alone is not sufficient.
- Use fresh, unpredictable nonces and transcript-bound signatures to prevent replay and downgrade.
- Enforce request and response size limits, timeouts, rate limits, protocol version checks, and strict message schemas.
- Bind each session to one paired device and one explicit user-approved operation.
- No background listener, automatic connection, remote shell, arbitrary file access, or remote-control capability is permitted by this contract.

## 5. Consent and data scopes

Pairing grants identity trust, not blanket data access. Every data class requires a separate, visible scope and user approval, such as health/status metadata, selected HIVE records, selected MIND exports, or user-requested diagnostics. Never synchronize whole SQLite databases by default. Never transmit original PDFs, audio, private logs, credentials, or arbitrary filesystem paths. Use versioned, bounded export envelopes with source provenance, content hashes, timestamps, and explicit consent metadata. Local stores remain independent; import is a copy, not a destructive move.

## 6. Credential lifecycle

- Android private keys belong in Android Keystore where supported; Termux keys require restrictive file permissions and documented backup/recovery behavior.
- Never put private keys, pairing tokens, secrets, or personal records in Git, website assets, logs, or QR payloads.
- Support per-peer revocation, local unpair, key rotation, and loss/reinstall recovery.
- Revocation immediately blocks new sessions and invalidates stored session credentials.
- Do not silently restore trust from an ordinary backup.

## 7. Required tests before enabling the feature

Test mutual pairing, wrong fingerprints, one-sided approval, expired QR, replay, modified transcripts, downgrade, unknown/revoked keys, malformed/oversized messages, timeouts, offline peers, permission denial, low storage, process death, upgrades, no payload before consent, and revocation on real Android and Termux devices.

## 8. Enablement gate

The feature remains disabled until a reviewed cryptographic profile, maintained Android and Termux implementations, negative/interoperability tests, privacy/security review, user controls, and successful real-device tests all pass. Until then, `SkynetMeshAgent.start()` must return false and UI must state that publication and data exchange are unavailable. God's Eye must label discovery records as unverified and must not display them as online or trusted devices.

## 9. Implemented foundations (not pairing)

- `skynet_core.device_identity.validate_device_identity` validates public identity metadata only. It does not authenticate keys or prove ownership.
- `skynet_core.pairing_trust.PairingTrustRegistry` stores local pairing candidates in SQLite. It supports pending, locally approved, and revoked states and an append-only application audit table.
- Local approval requires an exact fingerprint comparison. It records only a local user decision; it is **not** a peer signature, mutual authentication, a trusted connection, a data permission, or authorization to connect.
- Revocation is terminal for that device ID in this registry. The registry opens no sockets and performs no discovery or data transfer.

Network publication and data exchange remain disabled until the full enablement gate passes.
