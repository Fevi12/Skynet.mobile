# SKYNET – 28-dagers gjennomføringsplan

**Formål:** En prioritert arbeidsplan for fire uker. Dette dokumentet er ikke en påstand om at arbeidet allerede er utført. Hver oppgave skal lukkes med kode, test eller dokumentert beslutning.

## Arbeidsregler

- Bevar eksisterende funksjoner og lokale data. Ta backup før migrering eller større endringer.
- Ikke commit databaser, API-nøkler, tokens, private nøkler eller personlige filer.
- Ikke marker en modul som ferdig før implementasjon og test finnes.
- Ingen skjult overvåking, mikrofon, fjernstyring eller sikkerhetsomgåelse.
- Bruk små, gjennomgåbare commits. Kjør relevante tester etter hver endring.
- Stopp og dokumenter blokkeringer i stedet for å late som de er løst.

## Uke 1 – kvalitet og reproduserbarhet

1. Kartlegg eksisterende CI-workflows, tester og modulregister.
2. Kjør hele testpakken og registrer baseline.
3. Legg til tester for modulregisterets tillatte statuser og obligatoriske felt.
4. Kontroller at hemmeligheter og lokale databaser er ignorert av Git.
5. Kontroller at Android APK-bygg identifiserer riktig package/applicationId og signaturtype.
6. Dokumenter reproduksjon av lokale Python-tester og Android-bygg.

**Godkjenningskriterium:** tester kan kjøres på nytt, baseline er lagret, og ingen lokale hemmeligheter eller databaser inngår i commit.

## Uke 2 – HIVE og databeskyttelse

1. Kartlegg HIVE-datamodell, kildeproveniens og søkegrensesnitt.
2. Test import av TXT/Markdown med tomme filer, store filer, ugyldig UTF-8 og duplikater.
3. Test at søkeresultater beholder kilde- og linjeinformasjon.
4. Definer backup-/restore-test før eventuell databaseskjemaendring.
5. Dokumenter sletting, eksport og lagringsgrenser.
6. Kontroller at media-inventar ikke transkriberer eller laster opp innhold uten uttrykkelig funksjon og samtykke.

**Godkjenningskriterium:** import, søk, kildehenvisning og backup kan verifiseres med automatiserte tester.

## Uke 3 – enhetsarkitektur og sikkerhetsdesign

1. Skriv versjonerte API-kontrakter for status, assistentforespørsler og HIVE.
2. Definer paringsflyt med engangskode/QR og brukerbekreftelse.
3. Definer nøkkelrotasjon, revokering, tidsstempler og replay-beskyttelse.
4. Beskriv TLS-krav og Android Keystore-lagring.
5. Lag negative tester for ukjent peer, utløpt kode, feil signatur og replay.
6. Hold nettverkstransport deaktivert til autentisering og tester er på plass.

**Godkjenningskriterium:** kontrakter og trusselmodell er gjennomgått; ingen usikret fjernkommando eller automatisk synkronisering introduseres.

## Uke 4 – brukeropplevelse, publisering og drift

1. Test installasjons- og oppgraderingsløp på støttede Android-versjoner.
2. Gjennomgå tilgjengelighet, tekststørrelse, tastaturnavigasjon og feilmeldinger på nettsiden.
3. Kontroller at GitHub Pages-lenker, APK-lenker og dokumentasjon fungerer.
4. Legg til en kort feilsøkingsguide for de vanligste installasjonsproblemene.
5. Publiser en statusrapport med ferdig/delvis/planlagt og lenker til tester.
6. Registrer faktiske prosjektkostnader og inntekter separat; aldri presenter forventede bidrag som mottatte penger.

**Godkjenningskriterium:** publisert versjon er testet, status er etterprøvbar, og kjente begrensninger er synlige.

## Prioritetsrekkefølge ved tidsmangel

1. Databeskyttelse og backup.
2. Testbarhet og byggbarhet.
3. HIVE-kvalitet.
4. Sikker enhetsparing.
5. Brukeropplevelse og dokumentasjon.
6. Nye funksjoner først når grunnmuren er verifisert.

## Leveranselog

| Område | Status |
|---|---|
| Plan opprettet | Dokumentert |
| Uke 1–4 gjennomført | Ikke gjennomført – krever faktisk kodearbeid og tester |
| Verifiserte resultater | Føres i commits og CI-rapporter |

Denne planen er en arbeidskø. Den endrer ikke modulstatus automatisk og gir ingen påstand om ferdigstillelse.
