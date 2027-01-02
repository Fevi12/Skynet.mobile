# Skynet kopi fra Termux — samlet oversikt

Oppdatert 2027-01-02 på brukerens ordre: samle alt om Skynet fra Termux, gammelt og nytt, lagre i GitHub.

## Ærlig status
Termux på OnePlus var ikke nåbar via SSH/Tailscale ved denne kjøringen (proxy broken pipe).
Det som allerede er speilet og lagret i GitHub er listet under. Når Termux svarer igjen, kjøres full inventar og diff mot denne listen, og manglende filer kopieres inn. Private mapper (.skynet_private/.skynet_real) leses ikke og kopieres ikke.

## Gammelt (desember 2026, arkivert/omdøpt)
- SKYNET_ARCHIVE_2026-12-19 i Termux: gamle lag arkivert med manifester/backup, Sentinel omdøpt til Skynet.
- SKYNET_MOBILE / omega_skynet.py i Termux hjem: brukerens prosjekt, kjøres ikke uten spørsmål.
- skynet_hub.sh: nr.2-koordinator (status/claude/chatgpt/gemini/skynet).
- google-bro.sh: bro Hey Google ↔ Hey Skynet.
- collect.py: datasamling egne enheter til data/datasamling.jsonl.

## Nytt (Skynet OS / Meta-Neo-Skynet, i GitHub)
skynet-os/: KARAKTER.md, README.md, SKYNET-OS-V2.md, SKYNET-OS-V3-FREMTID.md, BEVISSTHET.md, IDEER-EKSPERIMENT-HJEMME-AI.md, kernel.py, modules.json, bibliotek_bot.py, godseye.py, state/state.json.
meta-neo-skynet/: README, APP, INDEX, HJERNE, META-SKYNET, HOMEDROID, SKYNET-OS, POLITI-ANALYSE, analyse/validate.py + eksempel, NETTVERK-SIKKERHET, STARLINK, OKONOMI, INNTEKT-2UKER, BIBLIOTEK-ORDTAK, BIBLIOTEK-STATISTIKK, INSPIRASJON-POLITI-AI, EKSPERIMENTELLE-OS, OPPDATERING-CHATBOT, SAMARBEID, SIKKERHETSLAB, UNIK-ARKITEKTUR, GITHUB-FUNN-2026-12-31, UAV-KONSEPT, chatbot.py, godseye.py, kernel.py, modules.json.

## Bibliotek
25 797 PDF-er indeksert (pdf-inventar.tsv). PDF-ene selv kopieres ikke til offentlig GitHub (33 GB, opphavsrett, ulovlige manualer katalogisert kun). Indeks, statistikk og kjernepensum er lagret.

## Neste steg når Termux svarer
1. Inventar: find ~ -maxdepth 2, størrelser, hash på skynet-filer.
2. Diff mot GitHub-listen over.
3. Kopier manglende lovlige filer inn, commit med bevis.

## Verifisert inne i Termux 2027-01-02 02:32
SSH innlogget som u0_a998 på OnePlus. Boot-skript på plass: ~/.termux/boot/skynet.sh + sshd.sh.
Kernel kjørt: Skynet OS cycle 12 complete 2027-01-02T02:32:47+01:00, focus=venn, weights trener 1.4 / stoette 1.3 / venn 1.1.
Termux hjem inneholder: SKYNET_ARCHIVE_2026-12-19 (4.2M), SKYNET_MOBILE, skynet-os (5.4M), skynet_hub.sh, skynet_one.sh, skynet_ultimate.py, hey_skynet.sh, freewill.sh, overvaker.sh, ultima.sh, skynet_core.json, brain_dump.log, network_intel.txt, vosk-models.
skynet-os inneholder: kernel.py, bibliotek_bot.py, godseye.py, collect.py, google-bro.sh, hash_verifiser.py, pdf-inventar.tsv, duplikat-verifisert.tsv, modules.json, state/.

## Synkronisert 2027-01-02 02:55
Offentlig side meta-skynet.html HTTP 200 live, hjemmeside 200. Termux kernel cycle 13, focus=venn, weights trener 1.4/stoette 1.3/venn 1.2. Skynet-rom v7 live med Karakter-fane. Delelenke viser fortsatt eldre versjon til bruker publiserer i Share link.
