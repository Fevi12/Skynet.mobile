# SKYNET Smart Home and Universal Environment Layer

**Status:** contract foundation only. No home controller connection or device actuation is enabled.

## Architecture
SKYNET is the user-facing operating layer and policy orchestrator, not a replacement for every underlying OS or device firmware.

- Home Assistant: preferred local integration hub for normalized entities, events and automations.
- ESPHome: preferred firmware route for user-owned ESP32/ESP8266/RP2040 sensors and actuator nodes.
- Matter: interoperability target for supported consumer devices, via a maintained controller.
- MQTT: optional local event bus with per-device credentials, ACLs and TLS where supported.
- HIVE/MIND: user-selected knowledge and preferences; device telemetry is a separate retention-controlled dataset.
- SENTINEL: freshness, availability, integration errors and battery/health status.

The initial Python smart-home contract validates catalogs and action intents. It has no network I/O and cannot control physical devices.

## Safety policy
1. Default deny. Discovery is not authorization.
2. Sensor ingestion is opt-in and entity-scoped.
3. Every actuator action requires a clear preview and explicit user confirmation at the time of action.
4. Locks, garage doors, alarms, smoke/CO detectors, medical equipment, gas valves and security systems are excluded from AI actuation.
5. Never bypass physical interlocks, manufacturer protections or emergency stops.
6. Manual control and safety functions must work when SKYNET, network or model is offline.
7. Do not expose controller, MQTT or device APIs to the public internet.
8. Store credentials in OS-protected secret stores; never in Git, static assets, logs or HIVE exports.
9. Audit requester, target, parameters, approval, outcome and timestamp.
10. Rate-limit repeated commands and require safe defaults.

## AI orchestration
AI may summarize state, explain automations, propose routines, detect anomalies and prepare action previews. Typed narrow adapters only; no arbitrary shell or raw service-call tool. A policy engine checks scope, allowlist, parameter bounds, safety class, current state and approval.

## Cross-platform
Android/iPhone/iPad: companion and explicit action approval. Windows/macOS/Linux: desktop control center. Web: responsive dashboard, read-only by default. Embedded nodes: ESPHome/Zephyr with declared capabilities.

## Operating-system assurance patterns\nFor future edge appliances, study Zephyr for resource-constrained devices, NixOS/Nix for declarative reproducible deployment and rollback, and seL4 for capability-based isolation and formal verification. These are architecture references, not drop-in dependencies or a claim that SKYNET has a new kernel.\n\n## Defensive and public-safety inspiration
Use auditable event timelines, offline-first operation, interoperable geospatial events, role-based permissions, signed updates and resilient edge computing. Civilian uses include emergency preparedness, household safety, search-and-rescue coordination and incident documentation. No weapon control, targeting, covert surveillance or offensive command-and-control.

## GitHub references
- Home Assistant Core: https://github.com/home-assistant/core — local-first device/entity/event model.
- ESPHome: https://github.com/esphome/esphome — reproducible firmware and constrained edge nodes.
- Zephyr RTOS: https://github.com/zephyrproject-rtos/zephyr — secure multi-architecture embedded runtime.
- FreeTAKServer: https://github.com/FreeTAKTeam/FreeTAKServer — interoperable situational-awareness and emergency-response event exchange; review its EPL license.
- LangGraph: https://github.com/langchain-ai/langgraph — durable stateful AI workflows.
- Haystack: https://github.com/deepset-ai/haystack — modular retrieval and AI pipelines.
- Ollama: https://github.com/ollama/ollama — optional local model runtime on supported desktop/server hardware.

No third-party source code is copied. Check exact versions, licenses, threat models, dependencies and update practices before adoption.

## Release gates
- [ ] Home Assistant adapter with least-privilege token handling in OS secret storage.
- [ ] Read-only entity discovery and freshness tests on a real test instance.
- [ ] MQTT/ESPHome adapter tests with ACL and TLS configuration.
- [ ] Matter controller integration through maintained implementation.
- [ ] Explicit approval, expiry, cancellation, idempotency and audit.
- [ ] Safety-critical deny tests and manual override drills.
- [ ] Offline, power-loss, network-partition and stale-state tests.
- [ ] Android/iOS/Desktop/Web accessibility and acceptance tests.
