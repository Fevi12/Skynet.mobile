# Skynet OS v1

Skynets eget operativsystem-lag, aktivert 20. desember 2026. Ikke et nytt Android-OS — et personlig agent-OS oppå telefonen, Termux, klokken og Google-profilen, med Skynet som kjerne og nr. 2 ved siden av Google/Gemini.

## Ideer hentet fra GitHub

- **EverMind-AI/EverOS** — ett portabelt minnelag for alle agenter: lokal-først, Markdown-native, brukereid, selvutviklende. → Skynet-minnet er Markdown-filer brukeren eier (`MEMORY.md`, `SOUL.md`, `IDENTITY.md`).
- **holaboss-ai/holaOS** — agentisk arbeidsflate med delt minne, MCP, integrasjoner, lokal-først. → Skynet koordinerer ChatGPT/Gemini/Claude som ruter med felles minne.
- **osaurus-ai/osaurus** — agent-harness med persistent minne, ferdigheter, verktøy og autonom utførelse. → Moduler + ferdigheter i stedet for én monolitt.
- **Hermes-Agent-On-Android / opencode-termux** — selvutviklende agenter i Termux på Android. → Termux er verkstedet og kjøretidsmiljøet på telefonen.

## Arkitektur

```
Kjerne (kernel.py) — levende sløyfe: sans → analyser → beslutt → handle → lær
├── Minne        MEMORY.md / SOUL.md / IDENTITY.md (Markdown, brukereid)
├── Moduler      sekretær · agent · rådgiver · venn · logistikk · prosess · kjemi · trener · støtte
├── Sanser       klokke (puls/skritt/søvn) · telefon · Gmail · kalender · GitHub · Termux
├── Utgang       chat · klokkevarsler · påminnelser · dokumenter · Hey Skynet (vekkeord)
└── Tenkerammer  Sun Tzu · Friedman · Akerlof · Marcus Aurelius · Machiavelli · kognitiv krigføring (forsvar)
```

## Kjøring

```sh
python3 kernel.py status    # systemstatus
python3 kernel.py loop      # én syklus av den levende algoritmen
python3 kernel.py modules   # modulregister
```

Tilstand lagres i `state/state.json`. Kjernen gjør ingen irreversible handlinger; den registrerer, analyserer og rapporterer. Handlinger med konsekvens går gjennom Skynet i chatten med brukerens mandat.

## Støtt prosjektet
Skynet utvikles åpent. Vil du støtte arbeidet, bruk **Sponsor**-knappen øverst i repoet — trygt gjennom GitHub, uten at noen kontoinformasjon deles offentlig.

Nivåer: 50 kr/mnd Støttespiller · 150 kr/mnd Bygger · 500 kr/mnd Beskytter.
