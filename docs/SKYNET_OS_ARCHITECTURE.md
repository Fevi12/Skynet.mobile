# SKYNET OS — private mesh and adaptive intelligence

**Preview:** 2026-12-08. **Product identity:** SKYNET.

## Product shape
SKYNET OS is a cross-device application and service layer, not a replacement Android/Linux kernel or a macOS fork. It combines Linux-like inspectable services, local CLI, modular components, logs, health checks and reproducible builds with an Apple-like touch-first interface, accessible navigation and consistent state. The assistant experience includes conversational orchestration, contextual memory, explicit voice controls and specialist modules.

## Target architecture
| Layer | Responsibility | Current implementation |
|---|---|---|
| SKYNET Shell | Android and web dashboard | Existing app + OS preview |
| Orchestrator | Task routing and approvals | Existing event-driven runtime |
| HIVE | Local knowledge and provenance | SQLite knowledge base |
| MIND | Memory and retrieval | Separate local stores; sync gated |
| SENTINEL | Health and integrity | Local diagnostics |
| God's Eye | Maps and timelines | Demo/local event foundation |
| Adaptive Core | Feedback-based scoring | New Python reference engine |
| Private Mesh | Approved peer messages | Signed protocol foundation; transport off |
| Evolution Lab | Review, version, rollback | New adaptive proposal workflow |

## Linux and Termux control plane

The local CLI (`python -m skynet_core.os_cli`) provides system/module status, adaptive-policy scoring, explicit feedback, proposal review, version history and rollback. It runs as a one-shot process, stores its adaptive database in the user's data directory with restrictive permissions, and never starts a network daemon or executes arbitrary shell commands. Full usage is documented in `docs/SKYNET_OS_CLI.md`.

## Private network model
1. Default deny; Wi-Fi/Bluetooth visibility never grants trust.
2. Use a user-administered WireGuard overlay or equivalent private VPN. Do not publish mesh services to the public internet.
3. Production transport must use mutual TLS with per-install keys protected by Android Keystore or restrictive OS file permissions.
4. Pair peers only after explicit fingerprint verification; assign narrow scopes and support revocation.
5. Reject duplicate IDs, stale messages and unknown message types.
6. Initial scopes are read-only status and explicitly selected HIVE export. No remote shell, arbitrary file access, hidden sensors or silent location collection.
7. Keep HIVE and MIND usable offline.

The Python mesh protocol implements canonical JSON, HMAC-SHA256 message authentication, approved-peer and scope checks, timestamp bounds and SQLite replay rejection. HMAC authenticates content but does not encrypt it or replace TLS. No listener or transport is enabled. WireGuard provisioning, Android Keystore integration, mutual TLS, QR pairing and real Android/Termux interoperability remain future gates.

## Living and self-modifying algorithm
The AdaptivePolicy engine learns only from explicit ratings. It uses four bounded features (relevance, confidence, freshness, priority), a deterministic training/holdout split and bounded gradient updates. A proposal is created only when holdout loss improves. A reviewer must approve it; every parameter version is immutable and rollback creates a new version. The algorithm changes numerical scoring parameters only, never source code, security policy, permissions, tool handlers or its own approval requirements. It is controlled adaptation, not consciousness or independent will.

## Website and Android
The website skynet-os.html is a local-only visual console; its browser prototype stores ratings in browser local storage and sends no data to a server. Android's local adaptive console stores weights in app-private preferences. Neither is synced to the Python HIVE database. The Python implementation is the durable tested reference.

## Additional operating-system and assurance research\n- NixOS/Nix: declarative configuration, reproducible system state and rollback are useful patterns for desktop/server deployments; see https://github.com/NixOS/nix and https://wiki.nixos.org/wiki/NixOS_system_configuration.\n- seL4: capability-oriented isolation and formal verification are high-assurance design references for future embedded/edge products, not a drop-in Android or iOS kernel; see https://github.com/seL4/seL4 and https://docs.sel4.systems/projects/sel4/.\n- Zephyr RTOS: a secure multi-architecture runtime for constrained embedded nodes; see https://github.com/zephyrproject-rtos/zephyr.\n\n## External GitHub research incorporated as patterns
No external source code is copied. SKYNET adapts concepts from durable stateful workflows (LangGraph), modular personal assistants and tools (OpenClaw), guardrails/lifecycle hooks (LightAgent), and isolated execution, retrieval, observability and evaluation from agent-infrastructure catalogs. Verify exact release, license, maintenance, dependencies and mobile compatibility before adding libraries.
- https://github.com/langchain-ai/langgraph
- https://github.com/openclaw/openclaw
- https://github.com/wanxingai/LightAgent
- https://github.com/Amz34/awesome-agent-infrastructure
- https://github.com/awesome-llms-labs/awesome-ai-agents

## Not yet complete
This preview is not an OS kernel, VPN tunnel, mutual-TLS listener, production key provisioning, real device-to-device sync, hosted model, autonomous code editor, live sensor feed or production-signed APK. Those require separate implementation and physical-device verification.
