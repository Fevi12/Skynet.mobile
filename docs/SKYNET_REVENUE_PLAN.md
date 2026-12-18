# SKYNET – inntekts- og bærekraftsplan

**Status:** planlegging. Ingen verifisert offentlig betalingsleverandør er konfigurert, og den offentlige støttesiden tar ikke imot betaling.  
**Standard valuta for fremtidig visning/regnskap:** NOK.

## Mål

SKYNET skal kunne finansiere vedlikehold og gi utvikleren en bærekraftig mulighet til å få betalt for dokumentert arbeid. Inntekt skal komme fra reell verdi, tydelige vilkår og frivillige eller avtalte betalinger – ikke press eller villedende påstander.

## Nåværende betalingsstatus

- Ingen offentlig betalingskanal er aktivert.
- Ingen personlige bankoverføringsopplysninger eller betalingsidentifikatorer skal publiseres i kildekoden eller på nettsiden.
- Ikke send penger via uoffisielle meldinger eller lenker.
- En fremtidig betalingskanal skal først publiseres etter at mottaker, provider, NOK-støtte, gebyrer, vilkår, personvern og refusjonsflyt er kontrollert.

## Mulige inntektskanaler

1. **Frivillige bidrag:** Kan vurderes gjennom en verifisert betalingsleverandør. Bidrag gir ikke giveren eierskap, avkastning eller garantert særbehandling.
2. **Avgrensede betalte tjenester – mulig senere:** Installasjonshjelp, konfigurasjon, dokumentasjon, integrasjon eller teknisk støtte kan vurderes når leveransen kan beskrives, prises og faktisk gjennomføres. Ingen slik tjeneste skal markedsføres som tilgjengelig før kapasitet, pris, vilkår og kontaktkanal er etablert.
3. **Sponsing og samarbeid – mulig senere:** Eventuelle sponsorer skal identifiseres tydelig. Sponsing skal ikke gi skjult påvirkning på tekniske anbefalinger eller sikkerhetsvurderinger.
4. **Åpen kildekode og fellesskap:** Bidrag, feilrapporter og dokumentasjon kan øke prosjektets verdi og synlighet, men skal ikke presenteres som kontantinntekt.

## Prinsipper for tillit

- Skill tydelig mellom ferdige funksjoner, arbeid under utvikling og ideer.
- Ikke bruk falske brukertall, falske anbefalinger, kunstig knapphet eller garanterte resultater.
- Ikke lov skattefradrag, investering, avkastning eller eierskap.
- Før privat, tilgangsbegrenset oversikt over faktiske innbetalinger og prosjektkostnader. Publiser bare dokumenterbare, aggregerte tall.
- Ikke publiser giveres navn, adresser, transaksjonsreferanser eller personlige økonomiske opplysninger uten særskilt grunnlag og samtykke.
- Avtal pris og leveranse før betaling for en tjeneste. Skill tjenestebetaling fra frivillige bidrag.
- Sikre betalingsleverandørkonto med MFA. Bruk hosted checkout; SKYNET skal ikke håndtere rå kortdata.
- Oppbevar provider-hemmeligheter i providerens sikre dashboard eller server-side secret storage, aldri i Git.

## Norge – før betaling aktiveres

Før penger tas imot, må riktig mottakerstruktur, bokføring, skatt, merverdiavgift, forbrukerrettigheter, personvern og rapporteringsplikter undersøkes mot oppdatert norsk veiledning eller kvalifisert rådgiver. Kravene avhenger av faktisk aktivitet og mottaker. Dette dokumentet er ikke juridisk, skattefaglig eller finansiell rådgivning.

## Prioritert gjennomføring

### Nå
- Hold støttesiden informativ og tydelig på at betaling ikke er konfigurert.
- Del reelle utviklingsoppdateringer fra GitHub.
- Hold private betalingsopplysninger ute av nettsiden og kildekoden.

### Neste steg
- Velg én verifisert betalingsleverandør og bekreft mottakerstruktur.
- Test NOK-betaling, gebyrer, kvitteringer, refusjoner og webhook-signaturer.
- Etabler kontaktmåte, personverninformasjon og skriftlige vilkår før checkout publiseres.
- Før enkel inntekts- og kostnadslogg.

### Senere
- Vurder sponsing, partnerskap eller en formell virksomhetsstruktur dersom inntektene blir regelmessige.
- Publiser en betalingskanal først etter at hele sjekklisten er godkjent.

## Lanseringssjekkliste

- [ ] Mottaker og juridisk struktur bekreftet.
- [ ] Betalingsleverandør verifisert og sikret med MFA.
- [ ] NOK-checkout konfigurert og testet.
- [ ] Gebyrer, gjentakende betalinger og refusjonsvilkår dokumentert.
- [ ] Personverninformasjon og supportkontakt publisert.
- [ ] Bokføring og avstemming testet.
- [ ] Webhook-autentisering og duplikathåndtering verifisert.
- [ ] Offentlige lenker kontrollert på mobil og desktop.
- [ ] Ingen personlige betalingsopplysninger eller provider-hemmeligheter i kildekode eller Git-historikk.
- [ ] Prosjekteier har uttrykkelig godkjent lanseringen.

**Gjeldende beslutning:** støttesiden forblir informativ. Ingen betaling tas imot før alle lanseringspunkter er verifisert.
