# SKYNET Device Nexus — pairing and access rules

## Discovery is not pairing
Wi-Fi DNS-SD / mDNS and the Android paired-Bluetooth list may reveal that a device exists. They do not prove identity and do not authorize data exchange.

## Pairing flow
1. User opens Devices on both devices.
2. One device creates a short-lived pairing challenge (one-time code or QR).
3. The other device displays the identity and requests confirmation.
4. Both sides verify a key fingerprint and save a per-device key.
5. The owner chooses permitted capabilities (default: health/status only).
6. Either side can revoke the relationship. Revocation invalidates the device key.

## Transport
- TLS with certificate/public-key pinning or an equivalent authenticated channel.
- Versioned message envelope with request ID, timestamp, nonce and signature.
- Replay protection and strict size/time limits.
- No unauthenticated command endpoint.
- Never send raw database files or full chat history by default.

## Bluetooth
- Android 12+ requires runtime permission for connecting to paired Bluetooth devices.
- Request BLE scan permission only when a user explicitly starts a BLE scan and the feature genuinely needs it.
- Do not silently scan, pair or connect.

## Data categories
Each category is separately opt-in: device status, user-selected files, selected memory records, and app-specific actions. Contacts, messages, microphone, camera and location are off by default and require platform permission plus explicit feature consent.

## Existing mesh endpoint warning
The current `SkynetMeshAgent` is a discovery/health prototype. It has no authenticated pairing, TLS or signed command protocol. Keep it health-only on trusted local networks until the secure protocol is implemented and tested. Do not expose it to the public internet.
