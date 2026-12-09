# SKYNET Research & Intelligence — safe integration catalogue

Status: research catalogue only. These links are references, not installed dependencies or active capabilities. No external system, radio, account, device, satellite, aircraft, or network is connected by this document.

## Mission and boundaries

This module organizes public research tools for education, defensive security, lawful signal reception, simulation, and digital evidence analysis. It does not provide operational military capability.

- Use only systems, datasets, frequencies, and accounts that you own or are explicitly authorized to use.
- Respect Norwegian law, radio licensing, privacy, copyright, platform terms, and data-retention requirements.
- No weapon guidance, missile seeker logic, target selection, fire-control, air-defense command-and-control, jamming, spoofing, protected satellite access, credential theft, malware deployment, or unauthorized intrusion.
- No covert collection or profiling of private individuals. OSINT examples should prioritize public organizational assets, owned domains, consented accounts, and source verification.
- Preserve evidence provenance, timestamps, hashes, confidence, and chain of custody. Keep sensitive evidence local and encrypted.
- All tool execution remains disabled until a separate, explicit scope, approval, resource limit, and test plan exist.

## 1. Radio, SDR, and non-operational radar research

| Project | Public repository | Appropriate SKYNET use | Boundary |
|---|---|---|---|
| GNU Radio | https://github.com/gnuradio/gnuradio | DSP education, synthetic signal generation, receive-only lab exercises | No jamming, spoofing, or interception of protected communications |
| RTL-SDR | https://github.com/osmocom/rtl-sdr | Receive-only experimentation with lawful, unencrypted broadcasts | Follow national frequency and equipment rules |
| SigMF | https://github.com/sigmf/SigMF | Metadata format for reproducible signal datasets | Use lawful recordings and remove personal data |
| OpenCV | https://github.com/opencv/opencv | General image processing, including user-supplied thermal-camera images | No person targeting or weapon cueing |
| RadarSimPy | https://github.com/radarsimx/radarsimpy | Academic radar signal-processing simulation using synthetic scenes | No operational target tracking or weapon integration |

Radar content is limited to generic DSP, synthetic scenes, calibration, and educational visualization. This catalogue intentionally excludes missile guidance, seeker optimization, target acquisition, and air-defense control systems.

## 2. Civilian satellite reception and orbital education

| Project | Public repository | Appropriate SKYNET use | Boundary |
|---|---|---|---|
| SatDump | https://github.com/SatDump/SatDump | Decode openly receivable weather and amateur-satellite datasets | No protected or encrypted satellite channels |
| GPredict | https://github.com/csete/gpredict | Predict amateur-satellite passes for educational reception | Tracking orbital passes is not satellite access |
| Skyfield | https://github.com/skyfielders/python-skyfield | Astronomy and public orbital-element calculations | Public data only; no command uplinks |
| GNU Radio | https://github.com/gnuradio/gnuradio | Receive-chain education and signal visualization | Receive-only, lawful frequencies |
| SatNOGS | https://gitlab.com/librespacefoundation/satnogs | Open ground-station network research | The project has moved to GitLab; check current project documentation and station rules |

The supported educational workflow is receive-only: public orbital elements → pass prediction → lawful open broadcast reception → local decoding → provenance-tagged image/data archive. No transmission, uplink, decryption, or control of spacecraft is included.

## 3. Defensive OSINT and threat intelligence

| Project | Public repository | Appropriate SKYNET use | Boundary |
|---|---|---|---|
| Sherlock | https://github.com/sherlock-project/sherlock | User-authorized username presence checks for account hygiene | No stalking, doxxing, or sensitive-trait inference |
| Maigret | https://github.com/soxoj/maigret | Controlled checks of one's own public account footprint | Respect rate limits and site terms; avoid private-person dossiers |
| SpiderFoot | https://github.com/smicallef/spiderfoot | Passive exposure review for owned domains and organizations | Disable intrusive modules; scope allowlist required |
| theHarvester | https://github.com/laramies/theHarvester | Public organizational domain/email exposure review | Organizational scope only; minimize personal data |
| Amass | https://github.com/owasp-amass/amass | Asset inventory for owned domains | Explicit domain allowlist; no unrelated targets |
| MISP | https://github.com/MISP/MISP | Structured defensive threat-intelligence records and sharing | Source, confidence, TLP, and sharing authorization required |
| Shodan Python | https://github.com/achillean/shodan-python | Look up assets belonging to the user's organization | Use the user's own account/API key; no probing discovered hosts |

OSINT results are leads, not facts. SKYNET must record the source, collection time, confidence, scope, and lawful purpose; deduplicate and expire stale personal data.

## 4. Digital forensics and incident response

| Project | Public repository | Appropriate SKYNET use | Boundary |
|---|---|---|---|
| Autopsy | https://github.com/sleuthkit/autopsy | Analyze lawfully acquired disk images and evidence copies | Preserve originals and chain of custody |
| The Sleuth Kit | https://github.com/sleuthkit/sleuthkit | Filesystem artifact analysis | No bypass of access controls |
| Volatility 3 | https://github.com/volatilityfoundation/volatility3 | Analyze memory images acquired with authority | No collection from third-party live systems |
| Wireshark | https://github.com/wireshark/wireshark | Offline analysis of authorized packet captures | No covert interception |
| Zeek | https://github.com/zeek/zeek | Defensive network metadata analysis on owned networks | No unauthorized monitoring |
| MISP | https://github.com/MISP/MISP | Case-linked indicators and threat sharing | TLP and source handling required |
| TheHive | https://github.com/TheHive-Project/TheHive | Incident case coordination | Separate deployment and access review required |

Evidence intake should be read-only, bounded, hashed, source-attributed, and auditable. The catalogue does not authorize acquisition of another person's phone, memory, traffic, or cloud account.

## 5. Safe application-security research

| Project | Public repository | Appropriate SKYNET use | Boundary |
|---|---|---|---|
| Microsoft RESTler | https://github.com/microsoft/restler-fuzzer | API schema-driven fuzzing against a local test service | Only isolated services owned by the operator |
| OWASP ZAP | https://github.com/zaproxy/zaproxy | Passive checks and controlled testing of a local demo app | Active scans require explicit target approval |
| Metasploit Framework | https://github.com/rapid7/metasploit-framework | Reference material and isolated training labs | No public-target exploitation or automated deployment |
| OWASP Juice Shop | https://github.com/juice-shop/juice-shop | Deliberately vulnerable local training application | Keep isolated; never expose it as a public service |

No autonomous exploitation, phishing, malware, credential capture, persistence, lateral movement, or command-and-control feature is proposed.

## 6. Flight dynamics and simulation — educational only

| Project | Public repository | Appropriate SKYNET use | Boundary |
|---|---|---|---|
| JSBSim | https://github.com/JSBSim-Team/jsbsim | General flight-dynamics education and synthetic aircraft simulation | No weapon models or operational targeting |
| FlightGear | https://github.com/FlightGear/flightgear | Civil flight simulation and visualization | No weapon-system integration |
| OpenRocket | https://github.com/openrocket/openrocket | Educational model-rocket design and safety learning | Not a missile design or guidance tool |

This area is limited to civilian flight simulation, model-rocket safety education, and generic physics. No missile trajectory optimization, intercept calculation, seeker modeling, or air-defense tactical planning.

## 7. Integration status and roadmap

| Capability | Status | Evidence required before activation |
|---|---|---|
| Curated research catalogue | Documented | Link and license review |
| Local evidence provenance | Existing project foundation | Regression tests and sample fixture |
| Defensive threat notebook | Existing local project module | Data-source and TLP validation |
| SDR / satellite receive adapter | Not implemented | Supported host, compliant receiver, permitted frequencies, receive-only test |
| OSINT connector | Not implemented | Written scope, privacy review, rate limits, deletion policy |
| Forensics worker | Not implemented | Isolated desktop worker, read-only input, hash manifest, audit log |
| Simulation viewer | Not implemented | Synthetic datasets and non-operational models only |
| Android integration | Not implemented | UI-only status/report view; no radio or privileged device access implied |
| Website integration | Catalogue link only | Static documentation publication; Pages deployment verification |

Never mark a tool as installed, connected, tested, or operational solely because its repository is listed here. The module registry and test evidence remain authoritative.

## Source validation notes

- The official SatDump project is published at https://github.com/SatDump/SatDump (not the older repository path sometimes repeated in third-party lists).
- SatNOGS states that its project moved to GitLab; use the current project home rather than assuming old GitHub mirrors are maintained.
- JSBSim describes itself as a general flight-dynamics model. This catalogue uses it only for civilian, non-weapon simulation.
- Repository existence does not establish government or military endorsement, certification, legal permission, or suitability for a specific device.


## 8. Thermal imaging, radar principles, and satellite context — non-operational overview

This section explains the broad scientific concepts behind the submitted material. It deliberately does not provide seeker design, weapon tracking, interception, fire-control, electronic attack, or target-cueing instructions.

### Thermal / infrared imaging

An infrared camera measures incoming radiation in the sensor's supported spectral band and converts it into image values. The displayed "hotter" pixel is not automatically a reliable temperature measurement or a valid object classification: emissivity, reflections, atmospheric conditions, sensor calibration, saturation, and background temperature all matter.

Safe SKYNET research tasks:
- Read and display user-supplied thermal images or recordings.
- Apply non-semantic image corrections such as bad-pixel handling, contrast normalization, and palette selection.
- Compare calibrated temperature regions in a controlled lab dataset.
- Evaluate image quality and uncertainty without identifying, following, or prioritizing people, vehicles, aircraft, or other targets.

OpenCV is a general computer-vision library, not a thermal sensor driver or a missile guidance system. YOLO/Darknet and generic object trackers should not be wired into weapon-like tracking workflows. The sample "warmest pixel → tracker → follow target" pattern in third-party material is intentionally not reproduced here.

### Radar — general physics

A radar system transmits electromagnetic energy and analyzes received echoes. At a high level, range estimation relates to propagation delay, while Doppler measurements relate to relative radial motion. Real-world measurements are affected by bandwidth, sampling, clutter, multipath, antenna behavior, noise, calibration, and processing assumptions.

Safe SKYNET research tasks:
- Generate synthetic, non-target-specific signals for DSP lessons.
- Visualize spectra, noise, filtering, and sampling effects.
- Compare synthetic signal processing results with documented expected values.
- Use offline sample files and simulated scenes that do not model an engagement or interception scenario.

This catalogue does not include pulse-Doppler radar parameter recipes, AESA beam scheduling, operational detection thresholds, multi-target fire-control tracking, or sensor-to-weapon handoff. GNU Radio is a general-purpose SDR/DSP framework; it is not automatically a radar implementation. RadarSimPy repository identity, licensing, current API, and suitability must be verified against its official project documentation before any use. Do not assume code snippets copied from third-party posts match the current API.

### Satellites — civilian data and public science

Satellite services have different roles: communications relay, navigation/timing, Earth observation, weather monitoring, and scientific measurement. Military payloads and protected services are outside this project scope.

SKYNET may support:
1. Public orbital-element visualization and educational pass prediction.
2. Receive-only decoding of open weather or amateur-radio broadcasts where lawful.
3. Local viewing of openly published Earth-observation and weather datasets.
4. Provenance records containing dataset source, acquisition time, processing version, and licensing terms.

No satellite uplink, command channel, protected/encrypted service access, SIGINT collection, navigation spoofing, or missile-warning integration is included. A pass predictor does not provide access to a satellite.

### Why a military sensor-to-weapon chain is not a SKYNET feature

The supplied conceptual chain — satellite warning, radar detection, command-and-control, interceptor — describes an operational engagement architecture. SKYNET will not implement or simulate the integration of sensors with weapon assignment, guidance, interception, or electronic warfare. Educational content remains separated into independent, non-operational topics: public satellite data, generic DSP, civilian thermal-image processing, and civilian flight simulation.

## 9. Source and API verification notes

Before adopting any project or code example:
- Confirm the canonical repository owner and current default branch.
- Read the project's own README, release notes, license, supported platforms, and security advisories.
- Verify the exact API against the installed version; never assume a class, method, CLI option, or frequency plan from an unverified snippet.
- Prefer pinned releases and reproducible builds; record version and source commit.
- Test offline with synthetic fixtures before considering any adapter.
- Keep SDR receive-only and within applicable Norwegian frequency, equipment, and privacy rules.
- Do not install hardware drivers or attempt radio operation from Android/Termux unless the hardware and OS path are explicitly supported and lawful.

### Current implementation status

This is documentation only. No thermal-video tracker, radar transmitter/receiver, target detector, satellite link, weapon model, or command-and-control service has been implemented or connected. Existing SKYNET modules must continue to report only capabilities backed by code and tests.

## Data provenance and retention guardrails

Every future research adapter must record the canonical source, license, exact version or commit, acquisition timestamp, processing version, and any consent or authorization basis. Store only the minimum data needed for the stated purpose, keep raw user-provided evidence separate from derived summaries, and provide an explicit retention/deletion path. Do not publish private records, device identifiers, credentials, health data, or location histories. A catalogue entry is not an installed dependency, an active feed, or evidence of operational capability.
