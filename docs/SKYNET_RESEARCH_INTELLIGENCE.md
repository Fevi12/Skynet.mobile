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
