# Skynet UAV-konsept — funksjonelt sinn rundt drone

Bygget 2027-01-01 fra brukerens 3 PDF-er, alle om Skywalker X8 flyvende vinge:
1. Lavkost aerogeofysisk VTOL-system (AviaENT 2019)
2. UAV for turbulensmåling i atmosfærisk grenselag (Atmosphere 2017, BLUECAT5)
3. Aerodynamisk modellering av Skywalker X8 (NTNU, ICUAS)

## Kjerneidé
Dronen er ikke et kamera med propeller. Den er en flygende sensor med sinn:
kropp (X8 vinge) → sanser (probe, GPS, INS, magnetometer, kamera, LiDAR) →
autopilot (Pixhawk/ArduPilot) → modell (6DOF aerodynamikk) →
beslutning (waypoints, failsafe, godkjenningsporter) → logg/bevis → læring.

Samme sløyfe som Skynet: sense → analyse → beslutt → handle → lær.

## Funksjonslag
1. **Kropp:** flyvende vinge 2,1–2,5 m, 5–6 kg, stor nyttelast, demonterbar. VTOL-variant: 4 løftemotorer + 1 marsjmotor, ingen rullebane.
2. **Sanser:** fem-hulls probe (vind), Pitot (fart), VN-300 INS (200 Hz, heading 0,3°), GPS, magnetometer 10 Hz, gamma 0,5 Hz, multispektral, LiDAR. Sensorer langt fra motorstøy (>1,5 m).
3. **Autopilot:** waypoint-flyging, Mission Planner bakkestasjon, 900 MHz telemetri, failsafe returner-hjem og loiter ved linktap.
4. **Modell:** 6DOF aerodynamikk, løft/drag/momenter vs angrepsvinkel/sideslip/ror. Vindtunnel + XFLR5, kalibrert mot virkelighet. Lavt Reynolds, drag vanskeligst.
5. **Oppdrag:** geofysikk (magnet/gamma, hundrevis km², 60–70 km/t, >1 time), turbulens (nederste 200–2000 m), kartlegging (LiDAR/multispektral, NDVI).
6. **Sinn/Skynet-lag:** oppdragsplan med godkjenningsporter, saksfil per flyging (mål, eier, tid, vær, resultat), bevis-kjede på sensordata, refleksjon etter flyging, vekter/state lærer, aldri kode/grenser alene.
7. **Sikkerhet/lov:** kun egne oppdrag og lovlig luftrom, registrering/operatørregler i Norge (Luftfartstilsynet), ingen flyging over folk/privat eiendom uten grunnlag, logg alt.

## Hva Skynet gjør automatisk / med ja
Automatisk: planutkast, værsjekk, sjekkliste, databehandling, rapport, varsel.
Med brukerens ja: start flyging, nytt område, aktiv testing, deling av data.

## Neste steg i praksis
1. Simulator først: ArduPlane SITL + X8-modell, ingen risiko.
2. Liten treningsdrone lovlig, registrert, åpent område.
3. Sensorpakke trinnvis: kamera → vind/probe → magnetometer.
4. Skynet som bakkestasjon-sinn: plan, logg, analyse, ordtak fra lufta.
