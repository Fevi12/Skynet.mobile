# SKYNET Aviation, Drone Simulation & Responsible AI

**Status:** research and architecture documentation only.  
**Scope:** civilian learning, synthetic simulation, flight-log analysis, geospatial mapping, pilot familiarisation and responsible AI research.  
**Not connected:** no aircraft, drone, autopilot, radio, camera, flight controller, airspace feed or real-time telemetry endpoint is connected to SKYNET.

## 1. Executive decision

SKYNET already contains a partial Drone & Robotics Lab with bounded offline CSV flight-log analysis. The next safe increment is a desktop/CI simulation and data-analysis track—not an Android flight-control feature.

The recommended path is:

1. Keep SKYNET Android as a viewer for documentation, training progress and imported reports.
2. Run heavy simulators on a supported desktop/Linux machine or isolated CI runner, not on the user's Android/Termux installation.
3. Use synthetic scenarios and recorded, user-supplied logs. Keep simulation data clearly labelled and separate from real aircraft data.
4. Treat all outputs as advisory. Never issue arming, take-off, waypoint, payload, return-to-home or other flight commands from SKYNET.
5. Keep geofence/failsafe analysis offline and read-only. No live aircraft connection or command bridge.

## 2. Civil drone software landscape

| Project | Purpose | SKYNET assessment |
|---|---|---|
| [QGroundControl](https://github.com/mavlink/qgroundcontrol) | Cross-platform ground-control software for MAVLink aircraft | Reference UI and simulator-only learning; do not connect SKYNET to live vehicles |
| [ArduPilot](https://github.com/ArduPilot/ardupilot) | Open autopilot stack with software-in-the-loop testing | SITL may be studied in isolated simulation; no flight-control integration |
| [PX4 Autopilot](https://github.com/PX4/PX4-Autopilot) | Open autopilot stack and simulation ecosystem | Preferred research reference for current documented Gazebo/SIH simulation paths |
| [Gazebo Sim](https://github.com/gazebosim/gz-sim) | Physics, rendering and sensor simulation | Suitable candidate for a future isolated simulation worker |
| [MAVSDK](https://github.com/mavlink/MAVSDK) | MAVLink application SDK | Documentation reference only; no command-capable adapter in SKYNET |
| [MAVProxy](https://github.com/ArduPilot/MAVProxy) | MAVLink command-line ground station | Do not expose or embed a command console in SKYNET |
| [Mission Planner](https://github.com/ArduPilot/MissionPlanner) | ArduPilot ground station, primarily Windows | External reference only |
| [Betaflight](https://github.com/betaflight/betaflight) | FPV/racing flight-controller firmware | Not a SKYNET integration target |
| [INAV](https://github.com/iNavFlight/inav) | Navigation-oriented flight firmware | Not a SKYNET integration target |
| [Paparazzi UAV](https://github.com/paparazzi/paparazzi) | Open UAV research platform | Research reference only |

**Important:** a ground station, autopilot and SDK are not interchangeable. A ground station presents and configures vehicle information; an autopilot runs on a flight controller; an SDK exposes software interfaces. Their presence in a catalogue does not mean SKYNET is connected to any of them.

## 3. Simulation and flight training

### Recommended research stack

- **PX4 SITL + Gazebo Sim:** documented software-in-the-loop simulation; simulated aircraft run in a computer-generated world. PX4 now recommends modern Gazebo over Gazebo Classic for new projects.
- **ArduPilot SITL:** useful as a separate comparison target for synthetic log and scenario research.
- **JSBSim:** open flight-dynamics model suitable for aircraft physics and simulation research.
- **FlightGear:** open, cross-platform flight simulator for general pilot familiarisation.
- **Little Navmap:** flight-planning and navigation-map reference; use current authorised aeronautical data for any real operation.
- **QGIS:** geospatial visualisation and analysis of lawful, non-sensitive mapping data.

### Tools needing a status correction

- **Microsoft AirSim:** the original repository is archived/no longer maintained. Microsoft described Project AirSim as its successor direction; verify the current maintainer, licence and release status before selecting any fork or successor.
- **Gazebo Classic:** legacy simulator. Prefer current Gazebo Sim for new research unless a reproducible older project requires Classic.
- **jMAVSim:** treat as a legacy/maintenance-sensitive reference; verify compatibility with the exact PX4 version before use.
- **RealFlight / X-Plane:** commercial alternatives, not open-source dependencies.

No simulator has been installed or run as part of this update.

## 4. Mapping and photogrammetry

- [OpenDroneMap (ODM)](https://github.com/OpenDroneMap/ODM): command-line processing of aerial images into orthophotos, point clouds, elevation models and 3D models.
- [WebODM](https://github.com/OpenDroneMap/WebODM): historical product name/project lineage. OpenDroneMap announced in April 2026 that WebODM had become a separate project; check the current official WebODM site and repository before deployment.
- [OpenDroneMap WebUI](https://github.com/OpenDroneMap/WebUI): separate current web-interface stack announced by the ODM project.
- [QGIS](https://github.com/qgis/QGIS): open-source GIS for inspecting and analysing geospatial outputs.

Use only imagery that the operator is entitled to process. Strip unnecessary EXIF/location metadata before public sharing; blur or exclude private property, people, vehicle plates and sensitive sites.

## 5. Civil aviation and pilot learning

- [FlightGear](https://github.com/FlightGear/flightgear): open flight simulator.
- [JSBSim](https://github.com/JSBSim-Team/jsbsim): flight-dynamics engine.
- [Little Navmap](https://github.com/albar965/littlenavmap): moving map and flight-planning aid.
- [Avare](https://github.com/AvareProject/Avare): Android EFB project reference; verify current maintenance, chart coverage and local regulatory suitability.
- [OpenCPN](https://github.com/OpenCPN/OpenCPN): marine navigation, not an aviation navigation replacement.

A simulator is not a certified training device or a substitute for instructor-led training, current charts, NOTAMs, weather briefings, approved procedures or a qualified pilot. SKYNET will not generate operational flight plans or claim that simulated data is valid for real-world navigation.

## 6. Norwegian drone compliance

For ordinary low-risk operations, Norway follows the EASA open/specific/certified framework. The Norwegian Civil Aviation Authority's current guidance should be checked before each real flight.

Open-category baseline includes, subject to the applicable subcategory and geographical restrictions:

- Operator registration at Flydrone.no when required.
- Applicable A1/A3 or A2 competence requirements.
- Visual line of sight (VLOS), except for explicitly permitted cases.
- Maximum 120 m from the closest point of the earth's surface, subject to local zones and exceptions.
- No flight over assemblies of people; keep required distance from uninvolved people.
- Operator marking and required third-party liability insurance.
- No dangerous-goods carriage or dropping material.

Official starting points:
- [Luftfartstilsynet – drone rules (Norwegian)](https://www.luftfartstilsynet.no/droner/droneregler/droneregler)
- [Luftfartstilsynet – open category](https://www.luftfartstilsynet.no/en/drones/veiledning/open-category)
- [EASA – open category](https://www.easa.europa.eu/en/the-agency/faqs/open-category)
- [EASA – registration requirements](https://www.easa.europa.eu/en/the-agency/faqs/registration-requirements)

This summary is not legal advice or a live airspace check. SKYNET must not infer that a location is flyable from a static map.

## 7. AI agents, learning systems and self-modelling

| Research area | References | What it actually means |
|---|---|---|
| Task agents | [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT), [BabyAGI](https://github.com/yoheinakajima/babyagi) | Planning and tool orchestration; not consciousness or independent will |
| Neuroevolution | [neat-python](https://github.com/CodeReclaimers/neat-python) | Evolution of network topology/weights under a defined fitness function |
| Reinforcement-learning environments | [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) | Maintained successor to the unmaintained OpenAI Gym package |
| Robotics simulation | [Gazebo Sim](https://github.com/gazebosim/gz-sim) | Synthetic physics/sensor environment |
| Functional self-model | SKYNET Self-Model | Explicit inventory of capabilities, state, evidence and limitations—not subjective experience |

**SKYNET design principle:** agents may propose tasks, but deterministic policy checks, permission boundaries, human approval, logs, timeouts and rollback govern any consequential action. Self-modifying production code is not allowed. Improvements are proposed as versioned changes and evaluated against holdout tests before human approval.

No claim is made that current AI systems are conscious, sentient, alive or capable of subjective feelings.

## 8. Facial analysis and emotion inference: strict non-goal

SKYNET will not implement a camera-based emotion scanner, micro-expression detector, gaze/attention monitor, face identification system or hidden person-profiling feature.

Research tools such as [OpenFace](https://github.com/TadasBaltrusaitis/OpenFace) estimate facial landmarks, head pose, gaze and facial action units. These are observable visual measurements—not reliable access to a person's inner emotional state. An expression classifier's output must never be treated as ground truth about how a person feels.

The EU AI Act prohibits certain emotion-inference uses in workplaces and educational institutions, subject to narrow medical/safety exceptions. Other biometric processing may be high-risk or subject to data-protection and national rules. The EU regulation itself notes concerns about scientific basis, reliability, specificity and generalisability.

Safer alternatives for SKYNET:
- Ask the user how they feel; let them correct or decline.
- Offer explicit, user-controlled mood notes stored locally, with delete/export controls.
- For computer-vision learning, use synthetic images or non-identifiable public benchmark datasets, and report model uncertainty rather than assigning emotions to real people.
- No camera activation, face storage, identity matching, background capture or third-party emotion inference.

Official sources:
- [EU AI Act, Article 5](https://eur-lex.europa.eu/eli/reg/2024/1689)
- [European Commission – AI Act framework](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)
- [AI Act Service Desk – emotion recognition](https://ai-act-service-desk.ec.europa.eu/en/ai-act/high-risk-ai-systems)

## 9. Architecture proposal

```text
SKYNET Android / Web
  ├── Aviation learning pages
  ├── Imported synthetic flight-log reports (read-only)
  ├── Simulator result viewer
  └── Compliance / privacy checklist
             │
             ▼
SKYNET Core (policy-gated)
  ├── Schema validation + provenance
  ├── CSV/JSON offline analysis
  ├── Geofence/failsafe report (advisory only)
  ├── Simulation manifest + reproducibility hash
  └── Human-reviewed research notes
             │
             ▼
Isolated desktop / CI simulation worker (future)
  ├── Pinned PX4/ArduPilot simulator version
  ├── Gazebo / JSBSim synthetic worlds
  ├── No production network or real vehicle route
  ├── CPU / memory / runtime quotas
  └── Artifact output + test report
```

### Data and safety contract

- Default deny for network access and external control.
- No MAVLink command transmitter, RC override, arming, take-off, landing or payload API in SKYNET.
- Only synthetic fixtures or files explicitly selected by the user may be analysed.
- Clearly label simulated coordinates, timestamps, aircraft and sensor readings.
- Validate units, coordinate reference systems, missing values, timestamps and impossible jumps before analysis.
- Preserve original input files; write derived reports separately.
- No live camera feeds, face detection or occupant/person tracking.
- Require manual review for all interpretations and never use reports as flight clearance.

## 10. Phased roadmap and acceptance criteria

| Phase | Work | Acceptance evidence |
|---|---|---|
| 1 — Research catalogue | This document, public web page, links and module status | Links checked; no claims of installed/live integrations |
| 2 — Offline data quality | CSV/JSON schema, units, CRS, timestamps, missing-data checks | Synthetic fixtures, malformed-input tests and reproducible report |
| 3 — Simulation worker | Desktop/CI isolated runner, pinned versions, synthetic scenarios | Network isolation, quotas, deterministic run manifest and no hardware access |
| 4 — Learning dashboard | Import report, show route trace and health indicators as synthetic/advisory | Clear source labels, no command path and accessibility tests |
| 5 — Civil mapping | ODM/QGIS outputs from consented imagery | Metadata review, privacy review and output provenance |

**Current state:** Phase 1 is being documented. Existing offline flight-log analysis remains separate. Phases 2–5 are not claimed complete.

## 11. Source and maintenance notes

Repository links are upstream references, not dependencies installed in SKYNET. Before any future adoption, record the upstream commit/release, licence, supported OS/architecture, security advisories, dependency footprint and maintenance status. Never copy a random fork solely because its README advertises autonomy or emotion detection.

Last reviewed: 2026-12-09.
