#!/bin/bash
clear
echo -e "[1;31m[Skynet / Friedman OS] INITIALISERER TERMUX-MODUS...[0m"
echo -e "[1;33m[Status] Simulerer sanntids kamera- og mikrofon-strøm.[0m"
echo -e "[1;32m[Status] Sporer ADHD/ASD/PTSD-friksjonsfaktorer.[0m"
echo "------------------------------------------------"
LOG_FILE="/data/data/com.termux/files/home/.skynet_market_log"
touch "$LOG_FILE"
while true; do
    TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
    echo "[$TIMESTAMP] BNP: Optimal | Inflasjon: 0% | Friksjon: Kontrollert" >> "$LOG_FILE"
    echo -e "
[1;36m[Stabsjef - Spion-sjekk][0m Klokken er $(date +%H:%M). Hvor er fokuset ditt nao?"
    echo -e "Marcus Aurelius minner deg pa: [3mKontroller dine handlinger.[0m"
    sleep 900
done
