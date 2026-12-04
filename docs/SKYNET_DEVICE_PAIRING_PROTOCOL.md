# SKYNET Device Identity and Pairing Protocol

**Status:** design contract; not implemented. Network publication and data exchange must remain disabled until implementation and independent review pass every gate below.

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

Pairing grants identity trust, not blanket data access. Every data class requires a separate, visible scope and user approval, such as:
- health/status metadata (minimal, non-sensitive operational fields only);
- selected HIVE records explicitly chosen by the user;
- selected MIND exports explicitly chosen by the user;
- user-requested diagnostics.

Never synchronize whole SQLite databases by default. Never transmit original PDFs, audio, private logs, credentials, or arbitrary filesystem paths. Use versioned, bounded export envelopes with source provenance, content hashes, timestamps, and explicit consent metadata. Local stores remain independent; import is a copy, not a destructive move.

## 6. Credential lifecycle

- Android private keys belong in Android Keystore where supported; Termux keys require restrictive file permissions and documented backup/recovery behavior.
- Never put private keys, pairing tokens, secrets, or personal records in Git, website assets, logs, or QR payloads.
- Support per-peer revocation, local unpair, key rotation, and loss/reinstall recovery.
- Revocation immediately blocks new sessions and invalidates stored session credentials.
- Do not silently restore trust from an ordinary backup.

## 7. Required tests before enabling the feature

- Valid mutual pairing on supported Android and Termux versions.
- Wrong fingerprint, wrong authentication string, one-sided approval, expired QR, cancelled pairing, and interrupted handshake.
- Replayed nonce, modified transcript, downgraded protocol, unknown key, revoked key, and duplicate device ID.
- Oversized/malformed messages, rate-limit exhaustion, timeout, offline peer, and reconnect.
- Permission denial, low storage, process death, and app upgrade.
- Verify no payload is sent before pairing and per-scope consent.
- Verify revocation prevents reconnect and does not delete local HIVE/MIND data.

## 8. Enablement gate

The feature remains disabled until the protocol has:
1. a documented cryptographic profile selected after compatibility review;
2. Android and Termux implementations using maintained libraries;
3. passing automated negative and interoperability tests;
4. a privacy/security review and visible user controls;
5. successful real-device tests on both target devices.

Until then, `SkynetMeshAgent.start()` must return false, and the UI must state that publication and data exchange are unavailable. God's Eye must label discovery records as unverified and must not display them as online or trusted devices.


## Implemented metadata validator (not pairing)

The repository includes `skynet_core.device_identity.validate_device_identity`, a strict runtime validator for the public v1 identity record. It rejects unknown/private fields, malformed UUIDs and fingerprints, naive timestamps, duplicate or malformed capabilities, and unsupported platforms. This is schema-level input validation only: it does not generate or authenticate keys, prove device ownership, open sockets, or enable pairing. Network publication and data exchange remain disabled until the full enablement gate above passes.
