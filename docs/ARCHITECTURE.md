# SKYNET architecture
User interface (push-to-talk/text/dashboard) -> assistant core -> policy allowlist -> local tool router -> Android TTS -> optional local audit.

Current flow: explicit user action starts speech recognition; local commands are matched against an allowlist; unknown commands are informational only; no arbitrary shell execution; audit is stored in app-private storage.

Future: opt-in wake word in foreground service; local RAG with source references; Sentinel local diagnostics with consent and retention controls; signed update manager with verification and rollback; Termux/Linux companion. Preserve existing Termux data.

Security invariants: no covert microphone, no sensitive-data exfiltration, no arbitrary shell execution, human confirmation for consequential actions, verifiable/recoverable updates.

## Trust boundaries and transport

- Android, browser, and Termux knowledge stores remain separate until an explicit, authenticated sync protocol is implemented and tested.
- Android cleartext traffic is disabled. Any future companion API must use authenticated TLS, explicit pairing, revocable credentials, bounded requests, and visible connection state.
- A locally saved node entry is configuration, not proof that a device is online or reachable.
- The God's Eye Android status graphic is a static visualization of local status; it does not scan networks or detect devices.
- Published website status is a versioned repository snapshot, not live telemetry.
- Debug APKs are test artifacts. Production distribution requires a separately controlled signing and release process.
