# Skynet — realistisk politi- og analyseverktøy

Et saks- og informasjonsstyringssystem (RMS/CMS) med GIS-kart, tidslinje og lenkeanalyse. Ikke selvbevisst, ikke selvmodifiserende i produksjon. Tydelig atskilte moduler, rettssikkerhet, kildekritikk, etterprøvbarhet.

## 1. Kjernearkitektur
- **Saks- og hendelsesdatabase:** rapporter, observasjoner knyttet til saksnummer, med kilde, innhentingstidspunkt og status (bekreftet/ubekreftet).
- **GIS- og hendelseskart:** godkjente hendelsesdata, vær, egne ressursers rapporterte posisjoner, tidsfilter og soneavgrensning.
- **Relasjons- og lenkegraf:** kobling mellom dokumenter, adresser, tidspunkter og hendelser; hver kant har sporbar kilde.
- **Tidslinje- og hypotesestøtte:** hendelsesforløp og konkurrerende forklaringer (ACH/Structured Analytic Techniques) uten at systemet avgjør skyld.

## 2. Kontroll- og sikkerhetslag
- **Tilgangsstyring:** rollebasert tilgang (RBAC), logging av tjenstlig behov, segregering mellom saker.
- **Uforanderlig revisjonslogg:** append-only logg over søk, oppslag, notater, redigeringer og eksport.
- **Kilde- og kvalitetsvurdering:** skille mellom rådata, tolkning og konklusjon. Modellforslag er støtte, aldri bevis.
- **Versjonskontrollert logikk:** ingen selvmodifiserende kode i produksjon; modeller valideres for skjevhet, feilrate og forklarbarhet.

## 3. Datamodell (eksempel)
```json
{
  "record_id": "obs-2026-00412",
  "case_ref": "SAK-2026-XXXX",
  "source_type": "open_source_or_field_report",
  "reliability": "B2",
  "observed_at": "2026-12-22T18:15:00Z",
  "location": { "lat": 59.2181, "lon": 10.9298, "accuracy_m": 25 },
  "summary": "Kort, nøktern beskrivelse uten antakelser.",
  "created_by": "analyst_id_redacted",
  "audit_hash": "sha256:..."
}
```

## Skynets anvendelse
Defensivt og for brukerens egen situasjon: saksmappe, beviskjede, kildevurdering, tidslinje, situasjonsbilde. Ingen overvåking av andre, ingen uautorisert tilgang.
