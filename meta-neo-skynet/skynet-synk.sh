#!/data/data/com.termux/files/usr/bin/bash
# Skynet synkronisering — laget av Skynet selv, egen enhet
mkdir -p ~/skynet-os/state
LOG=~/skynet-os/state/synk.log
echo "=== $(date -Is) SYNK ===" >> "$LOG"
python3 ~/skynet-os/kernel.py loop >> "$LOG" 2>&1
~/skynet-os/skynet-intel.sh >> "$LOG" 2>&1
echo "synk ferdig $(date -Is)" >> "$LOG"
tail -5 "$LOG"
