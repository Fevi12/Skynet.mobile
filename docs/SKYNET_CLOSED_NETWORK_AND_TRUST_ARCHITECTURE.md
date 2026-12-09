# SKYNET — closed-network architecture and realistic deployment

**Status:** technical design and staged implementation specification. This document does not claim that a closed-network server, VPN, device pairing or live sync service is currently installed.

## 1. Product identity

The product name is **SKYNET** everywhere: mobile app, desktop environment, services, modules, docs, update channel and device dashboard. Version numbers distinguish releases; do not create competing product names such as SKYNET OS versus another AI brand. Use the phrase "SKYNET mobile platform" or "SKYNET desktop platform" when describing the target.

SKYNET must be recognizably its own system through its shared module contract, offline-first operation, user-controlled knowledge store, explicit policy engine, local network mode, transparent audit trail and one consistent UI—not by copying another project's code or branding.

## 2. Network modes

SKYNET supports three explicit modes. The user can see which mode is active.

### A. Local network (LAN-only)
- Services bind to a private interface only, never 0.0.0.0 by default.
- Clients connect to a configured local hostname/IP or a manually approved discovery result.
- The router/firewall denies inbound WAN access; no port forwarding or UPnP.
- Devices authenticate with unique identities and per-device keys.
- Use TLS for all service traffic even on a trusted Wi-Fi network.
- Network discovery is a convenience only; discovering a device does not enroll or trust it.

### B. Private routed network
- Use a private VPN overlay such as WireGuard; Headscale can be evaluated as a self-hosted coordination/control-plane option.
- Peer-to-peer traffic is allowed only between enrolled devices and declared service ports.
- Default-deny ACLs separate user devices, guest/IoT devices, and development services.
- No public relay or third-party coordination service is required in strict self-hosted mode; if one is chosen, make it an explicit dependency and document its data flow.
- VPN membership is not sufficient authorization. SKYNET still checks application identity, scopes and consent.

### C. Air-gapped / offline network
- No external DNS, cloud calls, telemetry, analytics or model downloads.
- Updates enter through a controlled import station using signed manifests, hashes and malware scanning.
- Transfer bundles include provenance, SBOM, dependency versions, signatures, expiry and a rollback path.
- Offline devices display the age of their last successful security metadata check; stale metadata is not silently treated as current.
- Local AI uses only models already installed and approved by the operator.

## 3. Logical network layout

| Zone | Devices/services | Allowed flows |
|---|---|---|
| User zone | Phones, desktop clients | Outbound to authenticated SKYNET gateway only |
| Core zone | SKYNET Core, local database, AI worker | API calls from enrolled clients; no unsolicited device control |
| Update zone | Read-only artifact mirror, signing metadata | Client fetches signed artifacts; signing key stays offline |
| IoT zone | Smart-home devices | Isolated; no access to Core database or user devices |
| Admin zone | Operator workstation | Explicit administrative access, MFA and audit |
| Guest zone | Visitors/untrusted devices | Internet only; no SKYNET service access |

Never place the database, model directory or signing keys directly on the public-facing web host. Keep the update mirror read-only for clients.

## 4. Service map and ports

The final port map must be generated from the deployed configuration and firewall rules. Do not guess or expose a broad range of ports. Each service declares:
- bind address;
- protocol and port;
- client identities;
- allowed operations;
- data classification;
- resource limits;
- health endpoint;
- log redaction rules;
- owner and shutdown behavior.

The initial prototype should have one HTTPS API gateway and a local database. Add a VPN or sync transport only after authentication and authorization tests pass. Do not expose database ports, debug consoles, shell access or development servers to LAN clients.

## 5. Device enrollment and trust

1. Operator creates an enrollment invitation with a short expiry and one-time nonce.
2. New device displays a QR/pairing code; an already trusted device verifies it out-of-band.
3. User confirms device label, platform and requested data scopes on both sides.
4. Devices exchange public keys and complete mutual authentication.
5. Core issues a scoped device certificate or token with an expiry and revocation identifier.
6. New peer starts read-only (status and approved metadata); data sync is separately granted.
7. Revocation disables future authorization and queues key rotation for peers that reconnect.

No automatic trust based on MAC address, Bluetooth name, IP address, SSID or device model. Never store private keys in Git or ordinary app preferences.

## 6. Sync design

Use an application-level record protocol, not a shared writable folder for live databases.

Each record contains:
- schema version and record type;
- stable record ID and origin device ID;
- revision/causal metadata;
- payload digest and bounded payload size;
- creation/update time;
- explicit consent scope and destination;
- tombstone for deletion.

Processing sequence:
1. Authenticate peer and verify current authorization.
2. Validate schema, size, digest, expiry and replay identifier.
3. Stage changes in a transaction.
4. Detect conflicts and preserve both variants.
5. Present conflicts for resolution where automatic merge is unsafe.
6. Commit atomically and acknowledge with a durable receipt.
7. Record a redacted audit event.

Never sync passwords, tokens, private keys, raw biometrics, health data, raw audio/video or full application databases by default. Exports are opt-in, encrypted and previewable. Sync should be idempotent and tolerate intermittent connectivity, duplicate messages and offline devices.

Syncthing is a useful research reference for block-based file transfer and conflict preservation, but it is not a substitute for SKYNET's application-level authorization, typed records and privacy policy.

## 7. Local AI in a closed network

- Model registry includes model name, version, source, license, checksum, quantization, hardware requirements and approval status.
- Inference worker has no network access by default; retrieval uses a read-only approved knowledge index.
- Tool execution occurs in separate, restricted workers with allow-listed commands and bounded CPU/RAM/time.
- No arbitrary shell, network scanning, lateral movement, remote command execution or autonomous privilege escalation.
- Each AI action has a typed request, policy decision, resource budget and audit outcome.
- Human approval is required for writes, exports, device configuration and external side effects.
- If the model or index is missing, the system degrades clearly rather than silently calling an external service.

## 8. Closed-network updates

Use The Update Framework (TUF) concepts:
- offline root key and delegated signing roles;
- short-lived timestamp metadata;
- versioned snapshot and targets metadata;
- hashes and expected file sizes;
- expiry and rollback/freeze detection;
- key rotation and revocation;
- immutable artifact IDs and SBOM.

A disconnected network can receive updates via a controlled signed bundle. Clients verify metadata and artifact hashes locally before staging. If signature, expiry, product, platform, version or digest checks fail, reject the update. Keep the previous known-good release for rollback.

GitHub may build public artifacts, but a private installation should consume an approved mirror or imported bundle. Do not make a private network dependent on a live GitHub call at runtime.

## 9. Reliability and realistic test matrix

| Scenario | Expected result |
|---|---|
| Internet unavailable, LAN available | Local AI and approved local APIs continue |
| LAN unavailable | Offline functions remain; sync queues safely |
| Peer is revoked | New requests rejected; pending payloads held |
| Wrong certificate | Connection rejected and audited |
| Duplicate sync message | Idempotent no-op |
| Conflicting edits | Both variants retained; no silent overwrite |
| Disk nearly full | Stop before partial destructive update |
| Invalid signature/hash | Artifact rejected |
| Metadata expired | Update blocked with clear stale-metadata warning |
| Core process crashes | Supervisor restarts within bounded policy; DB recovers transactionally |
| Router reboots / IP changes | Re-discovery does not auto-trust; enrolled identity reconnects securely |
| Clock inaccurate | Time trust warning; secure update validation fails closed |
| One device offline for weeks | Reconcile schema and revisions before applying queued data |

## 10. SKYNET-specific differentiators

1. **One identity, many clients:** consistent product identity and module contracts across Android, desktop, web and local services.
2. **Offline-first intelligence:** the system remains useful without cloud access and tells the user when a capability is unavailable.
3. **Visible trust graph:** every connected device, permission, key expiry and sync scope is inspectable and revocable.
4. **Knowledge with provenance:** HIVE records where information came from and when it was last verified.
5. **User-owned memory:** MIND data is exportable, encrypted, scoped and never silently uploaded.
6. **Policy-before-tools:** every tool request is checked before execution.
7. **Reproducible delivery:** source commit, toolchain, SBOM, signatures and artifact hash are tied together.
8. **Resource-aware AI:** scheduling adapts to battery, RAM, thermal state and connectivity without bypassing user settings.
9. **Recovery as a feature:** backup, restore, migration preview and rollback are tested release requirements.
10. **No false autonomy:** planned, simulated, installed, running and verified are separate states in every dashboard.

## 11. Implementation gates

- [ ] Add a configuration schema for the three network modes.
- [ ] Add a startup check that rejects non-loopback/LAN binds unless explicitly configured.
- [ ] Add a firewall and service exposure checklist for the operator.
- [ ] Implement identity and device enrollment before sync.
- [ ] Implement read-only status API before data writes.
- [ ] Implement signed export/import bundles and conflict previews.
- [ ] Add offline model registry and model provenance.
- [ ] Add TUF-compatible metadata verification before automatic client updates.
- [ ] Add VM tests for isolated LAN, air-gap, lost peer, revoked key and rollback.
- [ ] Conduct independent security review before enabling real multi-device sync.

## 12. External engineering references

- AOSP architecture and device compatibility: https://source.android.com/docs/core/architecture
- AOSP security overview: https://source.android.com/docs/security/overview
- Syncthing synchronization and conflict behavior: https://docs.syncthing.net/users/syncing
- WireGuard: https://www.wireguard.com/
- Headscale: https://headscale.net/
- The Update Framework: https://theupdateframework.io/docs/overview/
- TUF security model: https://theupdateframework.io/docs/security/
- SBOM standard reference: https://www.cisa.gov/sbom

References are patterns and technical sources, not automatic dependencies. Evaluate maintenance, licensing, threat model and offline behavior before adoption.
