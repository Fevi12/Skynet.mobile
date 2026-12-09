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

## Operating-system assurance patterns
For future edge appliances, study Zephyr for resource-constrained devices, NixOS/Nix for declarative reproducible deployment and rollback, and seL4 for capability-based isolation and formal verification. These are architecture references, not drop-in dependencies or a claim that SKYNET has a new kernel.

## Defensive and public-safety inspiration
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

## Expanded technology map (reviewed 2026-12-09)

This catalogue is a shortlist for integration research, not a statement that these projects are installed, audited, or connected to SKYNET. Prefer official upstream repositories and current project documentation over copied setup snippets.

### Hub and orchestration
- Home Assistant Core — https://github.com/home-assistant/core — preferred local-first entity, event and automation hub.
- openHAB Core — https://github.com/openhab/openhab-core — alternative Java-based automation platform.
- Domoticz — https://github.com/domoticz/domoticz — lightweight home automation alternative.
- Node-RED — https://github.com/node-red/node-red — visual event/flow orchestration; flows must be reviewed and bounded.
- AppDaemon — https://github.com/AppDaemon/appdaemon — Python automation alongside Home Assistant.
- HACS — https://github.com/hacs/integration — community integration distribution; third-party code requires provenance and review.

### Device connectivity
- Zigbee2MQTT — https://github.com/Koenkk/zigbee2mqtt — Zigbee coordinator integration through MQTT.
- zigpy / ZHA ecosystem — https://github.com/zigpy/zigpy — Python Zigbee stack used by ZHA.
- deCONZ — https://github.com/dresden-elektronik/deconz-rest-plugin — gateway integration for supported ConBee/RaspBee hardware.
- Z-Wave JS — https://github.com/zwave-js/node-zwave-js — Z-Wave driver stack; confirm controller and region compatibility.
- Z-Wave JS UI — https://github.com/zwave-js/zwave-js-ui — management UI and MQTT integration options.
- Eclipse Mosquitto — https://github.com/eclipse-mosquitto/mosquitto — MQTT broker.
- MQTT Explorer — https://github.com/thomasnordquist/MQTT-Explorer — inspect MQTT topics; avoid exposing sensitive payloads.
- ESPHome — https://github.com/esphome/esphome — supported ESP-based device firmware and integrations.
- Tasmota — https://github.com/arendst/Tasmota — alternative firmware for supported devices; verify exact hardware revision before flashing.
- Bluetooth / BLE — use Home Assistant's maintained Bluetooth integration or vendor-supported integrations; passive advertisement visibility does not imply pairing, control, or sensor decoding.

### Sensors, outputs and media
- Adafruit CircuitPython and Arduino libraries — https://github.com/adafruit — maintained component libraries; verify exact sensor driver and electrical limits.
- Adafruit BME280 — https://github.com/adafruit/Adafruit_BME280_Library — temperature, humidity and pressure sensor library.
- Adafruit DHT Sensor Library — https://github.com/adafruit/DHT-sensor-library — DHT-family sensor support. DHT signaling is single-wire, not the Dallas 1-Wire bus.
- Adafruit NeoPixel — https://github.com/adafruit/Adafruit_NeoPixel — addressable RGB LEDs.
- Arduino Servo — https://github.com/arduino-libraries/Servo — servo control library.
- Camera/NVR options: Frigate — https://github.com/blakeblackshear/frigate; ZoneMinder — https://github.com/ZoneMinder/zoneminder. MotionEye's original motioneyeos repository is archived; do not treat it as the default current deployment choice.

### AI and edge processing
- Frigate supports local object detection with supported detector/model combinations; do not assume a particular YOLO version or accelerator is supported without checking current documentation.
- TensorFlow Lite for Microcontrollers — https://github.com/tensorflow/tflite-micro — embedded inference on supported constrained hardware.
- LLM use should be advisory: summarize opted-in states, explain automations and draft proposals. Model output is untrusted input and must pass deterministic policy validation.

### Security and network operations
- OpenSSL — https://github.com/openssl/openssl — cryptographic toolkit; prefer maintained platform TLS libraries for application integration.
- AdGuard Home — https://github.com/AdguardTeam/AdGuardHome — local DNS filtering.
- Pi-hole — https://github.com/pi-hole/pi-hole — DNS sinkhole.
- Wireshark — https://github.com/wireshark/wireshark — packet analysis on networks the operator owns or administers.
- Nmap — https://github.com/nmap/nmap — authorized asset inventory only; discovery results are not permission to access a device.
- Fail2ban — https://github.com/fail2ban/fail2ban — log-based blocking for supported server environments.

### Protocol and hardware corrections
- Zigbee is a low-power mesh standard; device interoperability still depends on clusters, firmware and coordinator support.
- Z-Wave is a standardized ecosystem with region-specific radio requirements; use a compatible controller and region.
- MQTT is an application messaging protocol, not an encryption layer. Use TLS, unique identities, ACLs, topic scoping and broker isolation.
- Wi-Fi/Ethernet are IP transports, not proof that a device has a safe or documented API.
- BLE advertisements are broadcast observations; they are not authenticated pairing and must not be interpreted as permission to connect.
- DHT22 uses a proprietary single-wire signaling protocol; do not label it Dallas 1-Wire. BME280 commonly uses I2C or SPI.
- PIR modules generally provide a digital motion signal; wiring, voltage and timing depend on the module.
- HC-SR04 is a 5V-oriented ultrasonic module on many boards; check echo voltage before connecting to 3.3V GPIO.
- Relay, servo, stepper, valve and motor loads require correctly rated drivers, separate power where appropriate, flyback/protection and physical fail-safe design. Never drive mains voltage directly from a microcontroller GPIO.
- ESPHome YAML and platform keys evolve. Use the current device-specific ESPHome documentation rather than copying legacy examples verbatim.

## Reference topology
1. Put controllers and IoT devices on a dedicated VLAN/SSID with firewall rules.
2. Permit only the required local flows between the controller, broker and selected devices.
3. Keep administration interfaces off the public internet; use a properly secured VPN if remote access is needed.
4. Give every MQTT client a unique credential and least-privilege topic ACL. Disable anonymous access.
5. Keep secrets outside source control and static website assets.
6. Back up controller configuration and broker state; test restore before relying on it.
7. Log configuration changes and approved actions without retaining unnecessary raw camera/audio data.

## Privacy-by-design
- Camera streams and microphone audio are off by default until a user explicitly configures a lawful purpose, location, retention and access list.
- Prefer on-device detection and event summaries over continuous cloud upload.
- Use privacy masks, restricted camera zones, visible indicators and short retention periods where appropriate.
- Do not build face identification, covert tracking, occupant profiling or hidden recording into SKYNET.
- Sensor history should have per-entity opt-in, retention limits, export and deletion controls.

## Integration roadmap and acceptance criteria
**Phase 0 — research and inventory:** record make/model, firmware, protocol, power, location, owner, supported integration and safety class. No network probing outside an explicitly authorized local inventory.
**Phase 1 — read-only integration:** connect a user-selected Home Assistant instance with a scoped token stored outside the repo; import only selected entities; show freshness and source. Acceptance: revoke token, remove an entity and confirm no stale data remains.
**Phase 2 — event bus:** optional local MQTT with TLS, unique credentials and ACLs. Acceptance: anonymous and out-of-scope publish/subscribe attempts are denied.
**Phase 3 — proposal-only automation:** generate typed, bounded action previews. Acceptance: replay, unknown entity, invalid range, stale state and missing approval are rejected.
**Phase 4 — narrow low-risk controls:** only after explicit per-device opt-in and physical testing; manual override always available. Safety-critical devices remain excluded from AI actuation.
**Phase 5 — resilience:** backup/restore, offline behavior, audit export, key rotation and revocation tests.

No phase is complete merely because its documentation or module descriptor exists. Current SKYNET state remains: local catalog and action-intent validation only; no Home Assistant, Zigbee, Z-Wave, MQTT, Matter or BLE device controller is connected, and no physical actuator can be operated by this code.
