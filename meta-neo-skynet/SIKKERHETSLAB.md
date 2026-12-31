# Skynet sikkerhetslab — lovlig versjon

Oppdatert 2026-12-31 på brukerens ordre. OnePlus Nord 4 er labtelefonen, TCL K70 SE er kroppen.

## Verktøy vurdert
- Kali Linux / NetHunter: krever root og spesialkjerne for full funksjon. Ikke installert på OnePlus uten root. Alternativ: Termux + proot-distro med Debian/Kali-verktøy i brukerrom, kun egne enheter.
- Nmap: nettverksdiagnostikk og inventar av eget nettverk. Tillatt mot egne adresser med logg.
- Wireshark/tshark: pakkeanalyse. Full fangst på Android krever root/VPN; bruk pcap-filer fra egne enheter og analyse i lab.
- Burp Suite: webtest av egne apper/tjenester. Desktop-verktøy, ikke praktisk i Termux; bruk på PC mot egne testmål.
- Hashcat: passordstyrke-test kun på egne hasher med samtykke. Tungt på telefon; PC/GPU er riktig sted.
- Metasploit: kun i isolert lab mot egne testmaskiner. Ingen autonom bruk, ingen mål utenfor egne enheter.

## Autonomi-grense
Skynet kan automatisk: inventar av egne enheter, helse/signal, logg, varsel ved ukjente enheter, rapport.
Skynet skal IKKE automatisk uten menneskelig godkjenning: aktiv skanning av andres nett, utnyttelse, passordknekking, trafikkavlytting, eller noe mot mål brukeren ikke eier.
Hver aktiv test: mål, eier, tid, metode og resultat logges i saksfil.

## Uavhengig AI / beslutninger
Eksperimentelle agentmønstre fra GitHub (AutoGPT, BabyAGI, Letta/MemGPT, Voyager, CrewAI, LangGraph, elizaOS, AIOS) brukes som før: sense → analyse → plan → handling innenfor mandat → refleksjon → læring i vekter/state.
Selvmodifisering kun i vekter/state, aldri kode, mandat eller sikkerhetsgrenser. Real AGI finnes ikke ennå; Skynet er en autonom agentkjerne med menneskelig godkjenning for konsekvensrike handlinger.

## Neste steg
1. Termux på OnePlus: grunnverktøy for egen diagnostikk (nmap, tshark-analyse av egne pcap, python).
2. Egen lab: isolert testnett med egne enheter, saksfil per test.
3. Rapport til bruker før/etter hver aktiv test.
