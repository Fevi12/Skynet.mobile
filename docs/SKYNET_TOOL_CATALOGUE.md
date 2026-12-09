# SKYNET — verktøykatalog og integrasjonskart

> Referansekatalog, ikke en installasjonsliste. At et prosjekt er åpent på GitHub betyr ikke at SKYNET har installert det, at en bestemt etat bruker det, eller at det passer på Android. Status må leses fra [modulregisteret](skynet-status.json). Bruk bare egne data/systemer eller skriftlig autoriserte mål.

## Prinsipper for integrasjon

- **Én kilde til status:** `skynet_core/module_registry.json` er utviklernes register; `docs/skynet-status.json` er den publiserte, lesbare kopien som testes mot registeret.
- **Android:** dashboard, godkjenning, lokale rapporter og brukerinitierte funksjoner. Tunge analyseverktøy hører hjemme i en isolert desktop/CI-worker.
- **Web:** status, dokumentasjon og rapportvisning. GitHub Pages er statisk og gir ikke automatisk tilgang til telefonen eller Termux.
- **Synk:** ingen automatisk deling av helseopplysninger, bevis, passord, nøkler, lokasjonsdata eller private databaser. Enhetsparing, nøkkelprovisjonering, kryptert transport, replay-beskyttelse, tilbakekalling og samtykke må være ferdig før aktiv synk.
- **Sporbarhet:** hver analyse skal registrere datakilde, samtykke/fullmakt, verktøyversjon, tidsstempel, SHA-256 der relevant, begrensninger og resultat.

## 1. Digital forensics og bevisanalyse

| Prosjekt | Egnet rolle i SKYNET | Integrasjonsstatus / grense |
|---|---|---|
| [ALEAPP](https://github.com/abrignoni/ALEAPP) | Parser av lovlig innhentede Android-artifakter | Planlagt desktop-worker; låser ikke opp telefoner |
| [iLEAPP](https://github.com/abrignoni/iLEAPP) | Parser av lovlig innhentede iOS-artifakter | Planlagt desktop-worker |
| [Autopsy](https://github.com/sleuthkit/autopsy) / [The Sleuth Kit](https://github.com/sleuthkit/sleuthkit) | Filsystem- og diskbildeanalyse | Desktop-worker; originalbevis bevares |
| [Volatility 3](https://github.com/volatilityfoundation/volatility3) | Analyse av autoriserte minnedumper | Desktop-worker; ingen innhenting av andres minne |
| [Plaso](https://github.com/log2timeline/plaso) | Tidslinjer fra innhentede artefakter | Desktop-worker; tidssone og proveniens må følge funn |

## 2. Nettverk og defensiv synlighet

| Prosjekt | Egnet rolle | Integrasjonsstatus / grense |
|---|---|---|
| [Wireshark](https://github.com/wireshark/wireshark) | Analyse av lovlig innsamlede pakkefiler | Offline analyse; ikke skjult avlytting |
| [Nmap](https://github.com/nmap/nmap) | Avgrenset tjenesteinventar på eksplisitt godkjente mål | Ikke koblet til kjørbar worker ennå |
| [Zeek](https://github.com/zeek/zeek) | Nettverksmetadata og hendelseslogger | Planlagt isolert defensiv analyse |
| [Suricata](https://github.com/OISF/suricata) / [Snort 3](https://github.com/snort3/snort3) | IDS/IPS og signaturbasert deteksjon | Planlagt; policy for scope og ressursgrenser kreves |
| [Kismet](https://www.kismetwireless.net/) | Passiv trådløs synlighet der lovlig | Ingen aktiv probing, deauth eller trafikkforstyrrelse |
| [Responder](https://github.com/lgandx/Responder) / [Ettercap](https://github.com/Ettercap/Ettercap) | Referanser for deteksjonsregler og syntetiske laboratorieeksempler | Ingen credential capture, poisoning eller MITM-kjøring |

## 3. Passord, identitet og kryptografi

| Prosjekt | Egnet rolle | Integrasjonsstatus / grense |
|---|---|---|
| [Hashcat](https://github.com/hashcat/hashcat) / [John the Ripper](https://github.com/openwall/john) | Kontroll av passordpolicy på syntetiske eller uttrykkelig autoriserte hash-sett | Ikke del av Android-appen; ingen tredjeparts passordknekking |
| Mimikatz | Deteksjonsregler og syntetiske testartefakter | Ingen credential/token-ekstraksjon |
| [GnuPG](https://github.com/gpg/gnupg) / [OpenSSL](https://github.com/openssl/openssl) | Signering, nøkkel- og TLS-bibliotek | Byggeklosser, ikke bevis på ferdig nøkkelutveksling |
| [CyberChef](https://github.com/gchq/CyberChef) | Lokal dekoding og dataformatanalyse | Brukerinitiert, lokal behandling |

## 4. OSINT og trusseletterretning

| Prosjekt | Egnet rolle | Integrasjonsstatus / grense |
|---|---|---|
| [theHarvester](https://github.com/laramies/theHarvester) | Offentlige domene-/organisasjonsdata innen godkjent scope | Planlagt; rate limits og personvern |
| [Sherlock](https://github.com/sherlock-project/sherlock) | Oppslag av offentlig brukernavn-tilstedeværelse | Manuell, lovlig OSINT; ingen profilering eller trakassering |
| [SpiderFoot](https://github.com/smicallef/spiderfoot) | Passiv OSINT for egne domener/organisasjoner | Ikke koblet til automatisk innsamling |
| [Recon-ng](https://github.com/lanmaster53/recon-ng) | Strukturert offentlig kildeinnsamling | Kun avgrensede organisasjons-/domeneomfang |
| [Shodan Python](https://github.com/achillean/shodan-python) | Oppslag via brukerens egen API-konto | Ingen automatisk skanning av funnede enheter |
| [MISP](https://github.com/MISP/MISP) | Deling og strukturering av trusselindikatorer | Krever kilde, tillitsnivå og TLP-håndtering |

## 5. Sikkerhetsverifikasjon og applikasjonstesting

| Prosjekt | Egnet rolle | Integrasjonsstatus / grense |
|---|---|---|
| [OWASP ZAP](https://github.com/zaproxy/zaproxy) | Passiv webkontroll og kontrollert lokal test | Aktiv test krever eksplisitt scope og godkjenning |
| [Burp Suite](https://portswigger.net/burp) | Manuell webtest i autorisert lab | Ekstern kommersiell komponent; ikke innebygd |
| [SQLmap](https://github.com/sqlmapproject/sqlmap) | Referanse/lab for SQL-injeksjonsforebygging | Kun egen, bevisst sårbar testapp; ingen datauttrekk |
| [Nikto](https://github.com/sullo/nikto) | Bounded konfigurasjonskontroll på egne webservere | Ikke koblet til worker |
| Metasploit / Empire / Covenant / BeEF / SET | Dokumentasjon, deteksjonsdekning og isolerte opplæringsscenarier | Ingen payloads, agents, C2, browser hooking eller fjernsesjoner |
| TheFatRat / msfvenom / AndroRAT / PhoneSploit | Ikke integrert | Ekskludert fra SKYNETs kjørbare funksjoner |

## 6. Drone, robotikk og simulering

| Prosjekt | Egnet rolle | Integrasjonsstatus / grense |
|---|---|---|
| [ArduPilot](https://github.com/ArduPilot/ardupilot) / [PX4](https://github.com/PX4/PX4-Autopilot) | Simulatorbasert sivil autopilotforskning | SITL er planlagt; ingen fysisk kontroll |
| [QGroundControl](https://github.com/mavlink/qgroundcontrol) / [MAVProxy](https://github.com/ArduPilot/MAVProxy) | Simulert bakkestasjon og testverktøy | Ikke koblet til SKYNETs app |
| [MAVLink](https://github.com/mavlink/mavlink) / [MAVSDK](https://github.com/mavlink/MAVSDK) | Skjema og read-only telemetri-modell | Adapter planlagt; ingen arming/takeoff/waypoint-kommandoer |
| [Gazebo](https://github.com/gazebosim/gz-sim) / [Webots](https://github.com/cyberbotics/webots) / [AirSim](https://github.com/microsoft/AirSim) | Isolert simulering med syntetiske data | Worker planlagt |
| [OpenCV](https://github.com/opencv/opencv) / YOLO | Generell bilde-/objektanalyse i godkjente datasett | Ingen personsporing, målutvelgelse eller våpenfunksjoner |
| [OpenHD](https://github.com/OpenHD/OpenHD) / DroneBridge | Teknologireferanse for egne sivile testoppsett | Ingen langdistanseoperativ kontroll eller avlytting |
| [gym-pybullet-drones](https://github.com/learnsyslab/gym-pybullet-drones) | Reproduserbare forskningssimuleringer | Kandidat for isolerte syntetiske tester |

## 7. Radio, mesh, GIS og maritim data

| Prosjekt | Egnet rolle | Integrasjonsstatus / grense |
|---|---|---|
| [GNU Radio](https://github.com/gnuradio/gnuradio) / [RTL-SDR](https://github.com/osmocom/rtl-sdr) | Signalbehandling og mottak av lovlige, åpne testsignaler | Ingen jamming, spoofing eller avlytting av beskyttet kommunikasjon |
| [Meshtastic](https://github.com/meshtastic/Meshtastic-device) | Frivillig, paret mesh-kommunikasjon | Separat adapter; kryptering og nøkkelstyring må verifiseres |
| [QGIS](https://github.com/qgis/QGIS) / [OSRM](https://github.com/Project-OSRM/osrm-backend) | GIS og generell ruteplanlegging | Ingen taktisk målplanlegging |
| [pyais](https://github.com/M0r13n/pyais) / [OpenCPN](https://github.com/OpenCPN/OpenCPN) | Dekoding av mottatte AIS-data og sivil navigasjon | Kun lovlig mottatte data; ingen målsporing |
| [PAMGuard](https://github.com/PAMGuard/PAMGuard) | Passiv akustikkforskning | Ingen militær sonar-/måloppdragsintegrasjon |
| [SatDump](https://github.com/SatDump/SatDump) / [GPredict](https://github.com/csete/gpredict) | Åpne satellittdata og amatørradio-planlegging | Ingen tilgang til beskyttede satellittkanaler |

## 8. Data, visualisering og hendelseshåndtering

| Prosjekt | Egnet rolle | Integrasjonsstatus / grense |
|---|---|---|
| [Elasticsearch](https://github.com/elastic/elasticsearch) / Kibana | Søk og visualisering av lokale logger | Mulig senere desktop-tjeneste; ikke Android-backend |
| [Apache NiFi](https://github.com/apache/nifi) | Kontrollert dataflyt mellom godkjente kilder | Ikke aktivert |
| [Gephi](https://github.com/gephi/gephi) | Visualisering av datasett/relasjoner | Ingen automatisk personprofilering |
| [TheHive](https://github.com/TheHive-Project/TheHive) | Saks- og hendelseskoordinering | Kandidat for senere integrasjon |
| [Joplin](https://github.com/laurent22/joplin) | Brukerstyrte notater og rapporter | Ekstern app; ingen automatisk import |

## Hva som faktisk er koblet til SKYNET nå

- Modulregisteret er den autoritative statuskilden; nettsidens JSON-status er en validert publisert kopi.
- PR #25 inneholder en begrenset offline CSV-flyloggparser og en validator for deklarert sikkerhetsscope. Ingen dronekontroll eller skannerkjøring er implementert.
- PR #24 inneholder BLE-annonseobservasjon og read-only Health Connect-grunnlag; fysisk test og faktisk klokkeattribusjon gjenstår.
- HIVE, evidensinntak, lokal trusselnotatbok, Android-app og web-dashboard har eksisterende lokale funksjoner, men er ikke én synkronisert backend.
- GitHub Pages publiserer bare endringer etter at de er integrert i `main` og Pages-arbeidsflyten lykkes. Android krever egen APK-bygging, kompatibilitetstest og signert release.

## Påstander som ikke skal brukes ukritisk

Denne katalogen dokumenterer prosjekter og tekniske roller. Den bekrefter **ikke** at politi, etterretning, spesialstyrker, NATO eller marinejegere bruker hvert enkelt verktøy. Prosjektenes eksistens på GitHub er heller ikke bevis for etatlig bruk, sikkerhet, lovlighet i enhver situasjon eller Android-kompatibilitet.


## 9. Research & Intelligence — safe, non-operational catalogue

The expanded research catalogue now covers lawful receive-only SDR and civilian satellite reception, generic radar/DSP education, privacy-conscious OSINT, digital forensics, defensive API testing, and civilian flight simulation. It explicitly excludes weapon guidance, missile/air-defence control, jamming, protected satellite access, unauthorized intrusion, credential theft, and covert profiling.

See [SKYNET Research & Intelligence](SKYNET_RESEARCH_INTELLIGENCE.md). This is a curated reference, not an installed or connected toolset. Every future adapter requires a verified source, license review, bounded scope, human approval, local test fixture, and evidence-backed module status.
